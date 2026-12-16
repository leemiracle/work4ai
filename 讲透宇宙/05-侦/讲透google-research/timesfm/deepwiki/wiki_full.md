# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/manual_publish.yml](.github/workflows/manual_publish.yml)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/timesfm/__init__.py](src/timesfm/__init__.py)

</details>



This page documents the installation and environment setup for the TimesFM codebase. It covers Python version requirements, dependency management via `uv` or `pip`, optional extras (`torch`, `mlx`, `flax`, `xreg`), editable local installation workflows, and how different extras map to model versions and backends (TimesFM 3.0 PyTorch, TimesFM 3.0 MLX for Apple Silicon, TimesFM 2.5, and v1 archives).

## System Requirements

TimesFM is built for modern Python environments. The core requirements and environment parameters are defined in [pyproject.toml:15-20]():

*   **Python Version**: `>= 3.10` (enforced via `requires-python = ">=3.10"` [pyproject.toml:15]()).
*   **Operating System**: Linux (recommended for JAX/CUDA and PyTorch GPU acceleration), macOS with Apple Silicon (supported via the native MLX backend), or Windows.
*   **Package Manager**: `uv` or standard `pip`. The repository utilizes `uv` for fast dependency resolution and virtual environment handling.

Sources: [pyproject.toml:15-20]()

## Installation via `uv` or `pip`

The package uses optional dependency extras to isolate framework-specific requirements (PyTorch, MLX, Flax/JAX, or Exogenous Regressors).

### 1. Basic Installation
Installs core utilities (`numpy`, `huggingface_hub`, and `safetensors`) without any deep learning framework backend [pyproject.toml:16-20]().
```bash
pip install .
# Or using uv
uv pip install .
```

### 2. Backend-Specific Installation (Recommended)
Depending on whether you use TimesFM 3.0 (PyTorch or MLX) or TimesFM 2.5 (PyTorch/Flax), install the corresponding extra:

| Model Version / Backend | Command | Included Dependencies |
| :--- | :--- | :--- |
| **TimesFM 3.0 / 2.5 PyTorch** | `pip install ".[torch]"` | `torch>=2.0.0` [pyproject.toml:23-25]() |
| **TimesFM 3.0 MLX (Apple Silicon)** | `pip install ".[mlx]"` | `mlx>=0.32`, `safetensors>=0.4.0`, `huggingface-hub>=0.24.0` [pyproject.toml:26-30]() |
| **TimesFM 2.5 Flax/JAX** | `pip install ".[flax]"` | `flax`, `optax`, `einshape`, `orbax-checkpoint`, `jaxtyping`, `jax[cuda]` [pyproject.toml:31-38]() |
| **Exogenous Regressors (XReg)** | `pip install ".[xreg]"` | `jax[cuda]`, `scikit-learn` [pyproject.toml:39-42]() |

### 3. Editable Local Installation for Development
To clone the repository and install it in editable mode with PyTorch support:
```bash
git clone https://github.com/google-research/timesfm.git
cd timesfm

uv venv
source .venv/bin/activate
uv pip install -e .[torch]
```
Sources: [README.md:130-149](), [pyproject.toml:15-42]()

## Dependency Architecture

TimesFM organizes dependencies into core runtime requirements and optional extras. The root package initialization dynamically attempts to import backends based on installed extras [src/timesfm/__init__.py:19-34]().

```mermaid
graph TD
    subgraph CoreRequirements["Core Requirements"]
        TF["timesfm"] --> NP["numpy >= 1.26.4"]
        TF --> HF["huggingface_hub >= 0.28.0"]
        TF --> SF["safetensors >= 0.5.3"]
    end

    subgraph OptionalExtras["Optional Extras"]
        TF -.->|"[torch]"| PT["torch >= 2.0.0"]
        TF -.->|"[mlx]"| MLX["mlx >= 0.32"]
        TF -.->|"[flax]"| FLX["flax / optax / orbax-checkpoint / jax[cuda]"]
        TF -.->|"[xreg]"| SK["scikit-learn / jax[cuda]"]
    end

    HF -->|Used by| HFLoad["Hugging Face Hub Model Loading"]
    SF -->|Used by| SFLoad["safetensors Weight Loading"]
    NP -->|Used by| API["TimesFM3Evaluator / Forecast API"]
```
Sources: [pyproject.toml:15-42](), [src/timesfm/__init__.py:19-34]()

## Natural Language to Code Entity Mapping

This diagram maps high-level user setup concepts to their underlying implementation files and classes in the codebase.

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Install["Install Package"]
        Configure["Define Configs"]
        LoadWeights["Load Weights from Hub"]
        ImportAPI["Import Model API"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Install --> PYP["pyproject.toml"]
        Configure --> MFC["ModelConfig (src/timesfm3/torch/configs.py)"]
        Configure --> FCF["ForecastConfig (src/timesfm/configs.py)"]
        LoadWeights --> EVI["TimesFM3Evaluator / from_pretrained"]
        ImportAPI --> INIT["src/timesfm/__init__.py"]
    end

    INIT -->|conditionally_imports| T3["timesfm3"]
    INIT -->|conditionally_imports| T25T["timesfm_2p5_torch"]
    INIT -->|conditionally_imports| T25F["timesfm_2p5_flax"]
```
Sources: [pyproject.toml:1-48](), [src/timesfm/__init__.py:1-34]()

## Data Flow: Installation to Model Instance

The sequence below illustrates how package installation connects the local environment to Hugging Face Hub checkpoint retrieval.

```mermaid
sequenceDiagram
    participant User as User / CLI
    participant UV as uv / pip
    participant HF as Hugging Face Hub
    participant Eval as TimesFM3Evaluator / TorchModule

    User->>UV: uv pip install -e .[torch]
    UV->>UV: Resolve dependencies (torch, numpy, safetensors)
    UV-->>User: Environment ready
    
    User->>Eval: TimesFM3Evaluator(ModelConfig(checkpoint_path="google/timesfm-3.0-pytorch"))
    Eval->>HF: huggingface_hub.hf_hub_download / snapshot_download
    HF-->>Eval: Return safetensors / model weights
    Eval->>Eval: Initialize TimesFM3Torch instance & load state dict
    Eval-->>User: Forecaster ready for batch prediction
```
Sources: [README.md:124-181](), [pyproject.toml:15-42]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/__init__.py](src/timesfm3/__init__.py)
- [src/timesfm3/configs.py](src/timesfm3/configs.py)
- [src/timesfm3/evaluator.py](src/timesfm3/evaluator.py)
- [src/timesfm3/mlx/__init__.py](src/timesfm3/mlx/__init__.py)
- [src/timesfm3/timesfm3_forecaster.py](src/timesfm3/timesfm3_forecaster.py)
- [src/timesfm3/util.py](src/timesfm3/util.py)

</details>



This page describes the physical layout of the `timesfm` repository: the directory tree, module organization across TimesFM 3.0 (`src/timesfm3` supporting both PyTorch and the new Apple Silicon MLX backends with compatibility shims), TimesFM 2.5 (`src/timesfm`), evaluation suites, agent skills, archives, and top-level configuration files. It focuses on *where* code and resources live.

---

## Top-Level Layout

The repository follows a standard Python `src`-layout with primary packages for TimesFM 3.0 (`src/timesfm3`) and TimesFM 2.5 (`src/timesfm`), an archived `v1/` directory for older model versions, agent skills, benchmarks, and test suites.

**Directory tree overview:**

```mermaid
graph TD
  root["timesfm/ (repo root)"]
  root --> pyproject["pyproject.toml"]
  root --> readme["README.md"]
  root --> gitignore[".gitignore"]
  root --> github[".github/workflows/"]
  root --> src["src/"]
  root --> tests["tests/"]
  root --> v1_dir["v1/ (archive)"]
  root --> agent_skill["timesfm-forecasting/ (agent skill)"]
  root --> usage_dir["timesfm3-usage/ (benchmarks & notebooks)"]
  
  src --> pkg_v3["timesfm3/ (TimesFM 3.0)"]
  src --> pkg_v2["timesfm/ (TimesFM 2.5)"]
  
  pkg_v3 --> init_v3["__init__.py"]
  pkg_v3 --> torch_backend["torch/"]
  pkg_v3 --> mlx_backend["mlx/"]
  pkg_v3 --> shims["Root-level shims (util.py, configs.py, model.py, etc.)"]
  
  torch_backend --> model_v3["model.py"]
  torch_backend --> evaluator_v3["evaluator.py"]
  torch_backend --> forecaster_v3["timesfm3_forecaster.py"]
  torch_backend --> transformer_v3["transformer.py"]
  torch_backend --> configs_v3["configs.py"]

  mlx_backend --> mlx_init["__init__.py"]
  mlx_backend --> mlx_model["model.py"]
  mlx_backend --> mlx_forecaster["timesfm3_forecaster.py"]
  
  pkg_v2 --> init_v2["__init__.py"]
  pkg_v2 --> configs_v2["configs.py"]
  pkg_v2 --> timesfm_2p5["timesfm_2p5/"]
  pkg_v2 --> utils_pkg["utils/"]
  
  timesfm_2p5 --> torch_impl["timesfm_2p5_torch.py"]
  timesfm_2p5 --> flax_impl["timesfm_2p5_flax.py"]
  utils_pkg --> xreg_lib["xreg_lib.py"]
  
  tests --> test_files["unit tests"]
  agent_skill --> skill_md["SKILL.md"]
  usage_dir --> benchmark_scripts["run_fev_bench.py, etc."]
  github --> main_yml["main.yml"]
  github --> publish_yml["manual_publish.yml"]
```

Sources: [pyproject.toml:1-45](), [src/timesfm/__init__.py:1-34](), [src/timesfm3/__init__.py:1-55](), [src/timesfm3/mlx/__init__.py:1-37](), [README.md:25-33]()

---

## Top-Level Configuration and Entry Points

| File / Directory | Purpose |
|---|---|
| `pyproject.toml` | Package metadata, version, build backend (`setuptools.build_meta`), Python requirement (`>=3.10`), and optional dependency groups (`torch`, `flax`, `mlx`, `xreg`). [pyproject.toml:1-48]() |
| `README.md` | Primary user-facing documentation, model update logs, installation instructions, and quickstart code examples for 3.0 and 2.5. [README.md:1-128]() |
| `timesfm-forecasting/` | **Agent Skill Directory**: Contains `SKILL.md` for tool discovery, `check_system.py` for environment validation, and fine-tuning examples. [README.md:76-89]() |
| `timesfm3-usage/` | **Benchmarks and Notebooks**: Evaluation runners (FEV bench, TIME benchmark) and usage examples for TimesFM 3.0. [README.md:51-56]() |
| `v1/` | **Archive Directory**: Contains legacy code for TimesFM 1.0 and 2.0. Users can install via `pip install timesfm==1.3.0`. [README.md:30-32]() |
| `tests/` | **Test Suite**: Unit tests covering 2.5 configs, core torch/flax layers, utilities, and TimesFM 3.0 primitives/forecaster. [README.md:78]() |
| `.gitignore` | Excludes virtual environments, distribution files, model weight caches, and experiment logs. [.gitignore:1-12]() |

Sources: [pyproject.toml:1-48](), [README.md:1-128]()

---

## The `src/timesfm3` Package (TimesFM 3.0 Layout)

The `src/timesfm3/` directory houses the implementation for TimesFM 3.0. It features a dual-backend organization (`torch/` and `mlx/`), compatibility shims at the package root, and explicit lazy loading via PEP 562 in `src/timesfm3/__init__.py` [src/timesfm3/__init__.py:50-55]().

**Submodule Map & Key Entities:**

| Directory / File | Key Entities / Purpose |
|---|---|
| `src/timesfm3/__init__.py` | Top-level API module exposing lazy imports via `__getattr__` and `_TORCH_EXPORTS` (`TimesFM3Forecaster`, `TimesFM3Evaluator`, `ModelConfig`, etc.) to prevent mandatory PyTorch loading when using MLX [src/timesfm3/__init__.py:23-55](). |
| `src/timesfm3/torch/` | PyTorch backend implementation containing `TimesFM3Torch`, `TimesFM3Forecaster`, `TimesFM3Evaluator`, mixing transformer stack, and modules. |
| `src/timesfm3/mlx/` | Apple Silicon MLX backend (`TimesFM3Mlx`, `TimesFM3Forecaster`) for PyTorch-free execution on macOS [src/timesfm3/mlx/__init__.py:15-37](). |
| Root shims (`util.py`, `configs.py`, `model.py`, `evaluator.py`, `timesfm3_forecaster.py`, `transformer.py`) | Backward-compatibility re-export shims that forward imports directly to `timesfm3.torch` [src/timesfm3/timesfm3_forecaster.py:15-22](), [src/timesfm3/util.py:15-22](), [src/timesfm3/evaluator.py:15-22](), [src/timesfm3/configs.py:15-22](). |

Sources: [src/timesfm3/__init__.py:1-55](), [src/timesfm3/mlx/__init__.py:1-37](), [src/timesfm3/timesfm3_forecaster.py:1-22]()

---

## The `src/timesfm` Package (TimesFM 2.5 and Utilities)

Everything importable under the legacy `timesfm` package root lives in `src/timesfm/`. It isolates backends while sharing common configuration schemas.

**Subpackage layout:**

```mermaid
graph LR
  init["src/timesfm/__init__.py"]
  configs["src/timesfm/configs.py"]
  sub_2p5["src/timesfm/timesfm_2p5/"]
  base["timesfm_2p5_base.py"]
  torch_mod["timesfm_2p5_torch.py"]
  flax_mod["timesfm_2p5_flax.py"]
  utils["src/timesfm/utils/"]
  xreg["xreg_lib.py"]

  init --> configs
  init --> sub_2p5
  sub_2p5 --> base
  sub_2p5 --> torch_mod
  sub_2p5 --> flax_mod
  init --> utils
  utils --> xreg
```

Sources: [src/timesfm/__init__.py:17-34]()

### Backend Initialization and Try-Import Safety

`src/timesfm/__init__.py` exposes configuration classes and conditionally imports framework backends using `try/except ImportError` blocks [src/timesfm/__init__.py:17-34](). This prevents import failures when optional dependencies (such as `flax` or `torch`) are not installed.

Sources: [src/timesfm/__init__.py:17-34]()

---

## Optional Dependency Groups

To avoid heavy framework installations, `pyproject.toml` defines optional dependency groups [pyproject.toml:22-37]():

| Extra | Purpose | Key Dependencies |
|---|---|---|
| `torch` | Enables PyTorch backend (`timesfm3` and 2.5 PyTorch) | `torch>=2.0.0` [pyproject.toml:23-25]() |
| `flax` | Enables Flax/JAX backend for 2.5 | `flax`, `optax`, `einshape`, `orbax-checkpoint`, `jaxtyping`, `jax[cuda]` [pyproject.toml:26-33]() |
| `mlx` | Enables Apple Silicon MLX native backend for 3.0 | `mlx>=0.20.0` [pyproject.toml:34-37]() |
| `xreg` | Enables External Regressors (XReg) for covariate workflows | `jax[cuda]`, `scikit-learn` [pyproject.toml:34-37]() |

Sources: [pyproject.toml:22-37]()

---

## Additional Directories

- **`tests/`**: Contains unit tests for 2.5 configurations, base utilities, torch/flax layers, TimesFM 3.0 modules (`primitives_test`, `transformer_test`, `model_test`, `cpm_revin_refine_test`), and backward-compatibility shim checks [README.md:78]().
- **`timesfm-forecasting/`**: Agent skill package containing `SKILL.md`, preflight checks (`check_system.py`), and fine-tuning examples using LoRA [README.md:76-90]().
- **`timesfm3-usage/`**: Benchmark evaluation scripts and interactive notebooks for TimesFM 3.0 performance verification.
- **`v1/`**: Archived codebase for TimesFM 1.0 and 2.0 models [README.md:30-32]().

Sources: [README.md:30-32](), [README.md:76-90]()

---

Sources: [src/timesfm3/__init__.py:1-55](), [src/timesfm3/mlx/__init__.py:1-37](), [src/timesfm3/timesfm3_forecaster.py:1-22](), [pyproject.toml:1-48](), [README.md:1-128]()

---

# Page: Package API and Backward-Compatibility Shims

# Package API and Backward-Compatibility Shims

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/__init__.py](src/timesfm3/__init__.py)
- [src/timesfm3/backward_compat_test.py](src/timesfm3/backward_compat_test.py)
- [src/timesfm3/configs.py](src/timesfm3/configs.py)
- [src/timesfm3/cpm_revin_refine.py](src/timesfm3/cpm_revin_refine.py)
- [src/timesfm3/dense.py](src/timesfm3/dense.py)
- [src/timesfm3/evaluator.py](src/timesfm3/evaluator.py)
- [src/timesfm3/mlx/__init__.py](src/timesfm3/mlx/__init__.py)
- [src/timesfm3/model.py](src/timesfm3/model.py)
- [src/timesfm3/normalization.py](src/timesfm3/normalization.py)
- [src/timesfm3/timesfm3_forecaster.py](src/timesfm3/timesfm3_forecaster.py)
- [src/timesfm3/transformations.py](src/timesfm3/transformations.py)
- [src/timesfm3/transformer.py](src/timesfm3/transformer.py)
- [src/timesfm3/util.py](src/timesfm3/util.py)

</details>



This page documents the API entry points, lazy loading mechanisms, conditional backend imports, and backward-compatibility shims implemented across the `timesfm3` package and its legacy counterparts. These mechanisms ensure that users can import lightweight components or backend-specific modules without forcing immediate evaluation or loading of heavy dependencies like PyTorch or Apple MLX unless explicitly requested.

---

## Top-Level Lazy Loading (`timesfm3/__init__.py`)

The top-level `timesfm3` package utilizes PEP 562 (`__getattr__`) to enable lazy loading of PyTorch-backed components [src/timesfm3/__init__.py:15-21](). By deferring the import of `.torch`, importing `timesfm3` or `timesfm3.mlx` does not unconditionally require PyTorch to be present in the Python environment.

The exports are controlled by a static frozenset `_TORCH_EXPORTS` which defines all names forwarded to the PyTorch backend [src/timesfm3/__init__.py:23-35]():

```python
_TORCH_EXPORTS = frozenset(
  {
    "ForecastOutput",
    "ModelConfig",
    "ResidualBlockConfig",
    "StackedTransformersConfig",
    "TimesFM3Evaluator",
    "TimesFM3Forecaster",
    "TimesFM3Torch",
    "TransformerConfig",
    "_ModelConfig",
  }
)
```

When an attribute from `_TORCH_EXPORTS` is accessed on the `timesfm3` module, PEP 562's `__getattr__` intercepts the call, imports `timesfm3.torch`, and retrieves the requested attribute [src/timesfm3/__init__.py:50-55]().

```mermaid
graph TD
    A["UserImport"] -->|"from timesfm3 import TimesFM3Forecaster"| B["timesfm3.__init__.py"]
    B --> C{{"Is name in _TORCH_EXPORTS?"}}
    C -->|"Yes"| D["Import src/timesfm3/torch as _torch_backend"]
    D --> E["Return getattr(_torch_backend, name)"]
    C -->|"No"| F["Raise AttributeError"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [src/timesfm3/__init__.py:1-55]()*

---

## MLX Backend Conditional Import (`timesfm3.mlx`)

The `timesfm3.mlx` backend provides a PyTorch-free, Apple Silicon-native implementation of TimesFM 3.0. Because `mlx` is only available on macOS systems with Apple Silicon, the initialization module wraps all MLX-specific imports inside a `try...except ImportError` block [src/timesfm3/mlx/__init__.py:17-37]().

If the `mlx` package is not installed or the architecture is unsupported, `__all__` is set to an empty list rather than throwing a hard import error during package initialization. When successfully loaded, it exposes `TimesFM3Mlx`, `TimesFM3MlxConfig`, and associated forecaster configuration classes [src/timesfm3/mlx/__init__.py:18-34]().

```mermaid
graph TD
    A["Import timesfm3.mlx"] --> B["Try importing mlx modules"]
    B --> C{{"ImportError caught?"}}
    C -->|"No (macOS + MLX)"| D["Expose TimesFM3Mlx, TimesFM3MlxConfig, TimesFM3Forecaster"]
    C -->|"Yes (Non-Apple / No MLX)"| E["Set __all__ = []"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [src/timesfm3/mlx/__init__.py:1-37]()*

---

## Root-Level Re-Export Shims (`timesfm3/*.py`)

To preserve backward compatibility for codebases importing directly from internal modules of `timesfm3` prior to the refactoring into `timesfm3.torch`, a set of forwarding shim files reside at the root of `src/timesfm3/`. 

Each shim module imports all symbols (`*`) from its corresponding `timesfm3.torch` sub-module [src/timesfm3/timesfm3_forecaster.py:22](), [src/timesfm3/util.py:22](), [src/timesfm3/model.py:22](), [src/timesfm3/transformer.py:22](), [src/timesfm3/evaluator.py:22](), [src/timesfm3/configs.py:22](), [src/timesfm3/cpm_revin_refine.py:22](), [src/timesfm3/dense.py:22](), [src/timesfm3/normalization.py:22](), [src/timesfm3/transformations.py:22]().

The following table summarizes the root-level shim modules and their underlying PyTorch targets:

| Shim Module Path | Target PyTorch Module Path | Primary Components / Roles |
| :--- | :--- | :--- |
| `src/timesfm3/timesfm3_forecaster.py` | `src/timesfm3/torch/timesfm3_forecaster.py` | `TimesFM3Forecaster`, `ForecastOutput`, `ModelConfig` |
| `src/timesfm3/evaluator.py` | `src/timesfm3/torch/evaluator.py` | `TimesFM3Evaluator` |
| `src/timesfm3/model.py` | `src/timesfm3/torch/model.py` | `TimesFM3Torch` model architecture |
| `src/timesfm3/transformer.py` | `src/timesfm3/torch/transformer.py` | `MixingTransformer`, `StackedMixingTransformer`, attention mechanisms |
| `src/timesfm3/configs.py` | `src/timesfm3/torch/configs.py` | `TransformerConfig`, `ResidualBlockConfig`, `StackedTransformersConfig` |
| `src/timesfm3/util.py` | `src/timesfm3/torch/util.py` | Utilities, decoding caches, statistics |
| `src/timesfm3/dense.py` | `src/timesfm3/torch/dense.py` | Dense layers, residual blocks |
| `src/timesfm3/normalization.py` | `src/timesfm3/torch/normalization.py` | Normalization layers |
| `src/timesfm3/transformations.py` | `src/timesfm3/torch/transformations.py` | Input transformations and patching helpers |
| `src/timesfm3/cpm_revin_refine.py` | `src/timesfm3/torch/cpm_revin_refine.py` | Iterative CPM RevIN refinement logic |

```mermaid
graph LR
    subgraph "Root Shims (src/timesfm3/)"
        A1["timesfm3_forecaster.py"]
        A2["evaluator.py"]
        A3["model.py"]
        A4["transformer.py"]
        A5["configs.py"]
        A6["util.py"]
        A7["dense.py"]
        A8["normalization.py"]
        A9["transformations.py"]
        A10["cpm_revin_refine.py"]
    end

    subgraph "PyTorch Backend (src/timesfm3/torch/)"
        B1["timesfm3_forecaster.py"]
        B2["evaluator.py"]
        B3["model.py"]
        B4["transformer.py"]
        B5["configs.py"]
        B6["util.py"]
        B7["dense.py"]
        B8["normalization.py"]
        B9["transformations.py"]
        B10["cpm_revin_refine.py"]
    end

    A1 ==>|Wildcard Forwarding| B1
    A2 ==>|Wildcard Forwarding| B2
    A3 ==>|Wildcard Forwarding| B3
    A4 ==>|Wildcard Forwarding| B4
    A5 ==>|Wildcard Forwarding| B5
    A6 ==>|Wildcard Forwarding| B6
    A7 ==>|Wildcard Forwarding| B7
    A8 ==>|Wildcard Forwarding| B8
    A9 ==>|Wildcard Forwarding| B9
    A10 ==>|Wildcard Forwarding| B10

    style A1 fill:#none,stroke:#333,stroke-width:2px
    style A2 fill:#none,stroke:#333,stroke-width:2px
    style A3 fill:#none,stroke:#333,stroke-width:2px
    style A4 fill:#none,stroke:#333,stroke-width:2px
    style A5 fill:#none,stroke:#333,stroke-width:2px
    style A6 fill:#none,stroke:#333,stroke-width:2px
    style A7 fill:#none,stroke:#333,stroke-width:2px
    style A8 fill:#none,stroke:#333,stroke-width:2px
    style A9 fill:#none,stroke:#333,stroke-width:2px
    style A10 fill:#none,stroke:#333,stroke-width:2px
    style B1 fill:#none,stroke:#333,stroke-width:2px
    style B2 fill:#none,stroke:#333,stroke-width:2px
    style B3 fill:#none,stroke://333,stroke-width:2px
    style B4 fill:#none,stroke:#333,stroke-width:2px
    style B5 fill:#none,stroke:#333,stroke-width:2px
    style B6 fill:#none,stroke:#333,stroke-width:2px
    style B7 fill:#none,stroke:#333,stroke-width:2px
    style B8 fill:#none,stroke:#333,stroke-width:2px
    style B9 fill:#none,stroke:#333,stroke-width:2px
    style B10 fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [src/timesfm3/timesfm3_forecaster.py:15-22](), [src/timesfm3/util.py:15-22](), [src/timesfm3/model.py:15-22](), [src/timesfm3/transformer.py:15-22](), [src/timesfm3/evaluator.py:15-22](), [src/timesfm3/configs.py:15-22](), [src/timesfm3/cpm_revin_refine.py:15-22](), [src/timesfm3/dense.py:15-22](), [src/timesfm3/normalization.py:15-22](), [src/timesfm3/transformations.py:15-22]()*

---

## Backward Compatibility Tests

The integrity of package shims and export structures is validated by test suites such as `src/timesfm3/backward_compat_test.py`. These tests verify that:
1. Importing from root-level shims (`timesfm3.model`, `timesfm3.configs`, etc.) successfully exposes identical objects to their `timesfm3.torch` equivalents.
2. PEP 562 lazy loading correctly resolves all attributes specified in `_TORCH_EXPORTS` [src/timesfm3/__init__.py:23-35]() without raising `AttributeError`.
3. Unavailability of backend packages (such as missing `mlx` on non-macOS systems) gracefully degrades without preventing access to PyTorch components.

*Sources: [src/timesfm3/__init__.py:23-55](), [src/timesfm3/mlx/__init__.py:17-37]()*

---

# Page: TimesFM 3.0 Architecture (PyTorch Backend)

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

# Page: Forecaster API (TimesFM3Forecaster)

# Forecaster API (TimesFM3Forecaster)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/evaluator.py](src/timesfm3/evaluator.py)
- [src/timesfm3/timesfm3_forecaster.py](src/timesfm3/timesfm3_forecaster.py)
- [src/timesfm3/torch/timesfm3_forecaster.py](src/timesfm3/torch/timesfm3_forecaster.py)

</details>



## Purpose and Scope
This page documents the high-level forecaster API for TimesFM 3.0, anchored by the `TimesFM3Forecaster` class, its configuration schema via `ModelConfig`, and structured outputs via `ForecastOutput` [src/timesfm3/torch/timesfm3_forecaster.py:37-118](). It covers core inference utilities including input cleaning, linear interpolation, z-normalization, padding modes, batching, symmetric averaging, quantile sorting, and positivity constraints. 

For specialized benchmark evaluation and variate chunking, see [Evaluator and Variate Chunking](#2.1.1). For multivariate ingestion, covariate contracts, and alignment rules, see [Multivariate and Covariate Inputs](#2.1.2).

Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:15-118]()`

---

## Core Data Structures: ModelConfig and ForecastOutput

The forecaster relies on dataclasses defined in `src/timesfm3/torch/timesfm3_forecaster.py` to control hyperparameters, checkpoint resolution, hardware allocation, and structured return types.

### ModelConfig (`_ModelConfig`)
`ModelConfig` (aliased publicly as `ModelConfig`) configures the runtime environment and model architecture parameters for `TimesFM3Forecaster` [src/timesfm3/torch/timesfm3_forecaster.py:37-105](). Key fields include:
- `checkpoint_path`: Path to local checkpoints (`.pth`, `.safetensors`) or Hugging Face repository IDs [src/timesfm3/torch/timesfm3_forecaster.py:41-42]().
- `per_core_batch_size`: Batch size allocated per device core during inference batches [src/timesfm3/torch/timesfm3_forecaster.py:44-45]().
- `input_patch_length` & `output_patch_length`: Patch size configurations for context and horizon processing [src/timesfm3/torch/timesfm3_forecaster.py:47-51]().
- `quantiles`: Target quantile probability levels to predict [src/timesfm3/torch/timesfm3_forecaster.py:53-56]().
- Feature flags: `use_stitching`, `use_linear_detrending`, `use_iterative_cpm_revin`, `use_variate_attention`, and `use_sdpa` [src/timesfm3/torch/timesfm3_forecaster.py:61-87]().

### ForecastOutput
`ForecastOutput` encapsulates the structured prediction results for individual time series items [src/timesfm3/torch/timesfm3_forecaster.py:107-118](). It contains:
- `ts_id`: Optional identifier string for the time series [src/timesfm3/torch/timesfm3_forecaster.py:111-112]().
- `forecast`: Point forecast array (derived from the designated median quantile) [src/timesfm3/torch/timesfm3_forecaster.py:113-114]().
- `quantiles`: Full quantile forecasts array, if requested [src/timesfm3/torch/timesfm3_forecaster.py:115-116]().

```mermaid
Title: "TimesFM3Forecaster Data Structures Namespace"
classDiagram
    class ModelConfig {
        +str checkpoint_path
        +int per_core_batch_size
        +int input_patch_length
        +int output_patch_length
        +list quantiles
        +bool use_stitching
        +bool use_linear_detrending
        +bool use_iterative_cpm_revin
        +bool use_variate_attention
    }
    class ForecastOutput {
        +str ts_id
        +ndarray forecast
        +ndarray quantiles
    }
    class TimesFM3Forecaster {
        +ModelConfig config
        +torch.nn.Module model
        +from_pretrained()
        +predict()
        +predict_batch()
    }
    TimesFM3Forecaster --> ModelConfig : "uses"
    TimesFM3Forecaster --> ForecastOutput : "yields"
```
Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:37-118]()`

---

## TimesFM3Forecaster API

`TimesFM3Forecaster` serves as the primary inference orchestrator for TimesFM 3.0 PyTorch models. 

### Model Initialization (`from_pretrained`)
The forecaster is typically instantiated via the `from_pretrained` class method, which handles loading model weights from local directories or the Hugging Face Hub, configuring torch devices, and wrapping the core `TimesFM3Torch` module `[src/timesfm3/torch/timesfm3_forecaster.py:155-195]()`.

### Single and Batched Prediction
- `predict(...)`: Accepts a single context vector or multi-variate matrix, cleans missing values, formats context queries, invokes the underlying transformer model, applies post-processing (symmetric averaging, sorting, non-negativity), and returns a single `ForecastOutput`.
- `predict_batch(...)`: Processes iterables of time series contexts and optional covariates in batches determined by `per_core_batch_size`, yielding an iterator of `ForecastOutput` instances.

```mermaid
Title: "Forecaster Execution Flow to Code Entities"
graph TD
    UserQuery["User Input Context & Covariates"] --> InitPredict["TimesFM3Forecaster.predict()"]
    InitPredict --> Interpolate["linear_interpolation()"]
    Interpolate --> Norm["_znorm_stats()"]
    Norm --> QueryFormat["_Query.format()"]
    QueryFormat --> ModelDecode["TimesFM3Torch.decode()"]
    ModelDecode --> PostProcess["Quantile Sorting & Positivity Constraints"]
    PostProcess --> Output["ForecastOutput"]
```
Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:37-225]()`

---

## Input Cleaning, Normalization, and Padding

Before feeding context data into the transformer backbone, `TimesFM3Forecaster` cleans and prepares raw numerical arrays:
- **Linear Interpolation**: `linear_interpolation()` fills missing (`NaN`) values along time series dimensions using linear approximation or fallback mean/zero values [src/timesfm3/torch/timesfm3_forecaster.py:136-163]().
- **Z-Normalization**: `_znorm_stats()` calculates robust mean and standard deviation statistics while handling edge cases where variance falls below `_SIGMA_THRESHOLD` [src/timesfm3/torch/timesfm3_forecaster.py:165-174]().
- **Padding and Truncating**: The internal `_Query` class manages left-padding or truncation of target and covariate arrays to match the model's required `context_len`, producing valid boolean attention masks for partial windows [src/timesfm3/torch/timesfm3_forecaster.py:189-225]().

Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:136-225]()`

---

## Post-Processing: Averaging, Sorting, and Positivity

Following model decoding, raw output tensors undergo strict post-processing constraints:
- **Symmetric Averaging**: Blends forward and time-reversed model predictions to enforce temporal symmetry when enabled.
- **Quantile Sorting**: Ensures predicted quantiles maintain monotonic ordering across probability thresholds (preventing quantile crossing).
- **Positivity Constraints**: Clamps or scales outputs to zero or positive values when `make_positive=True` and input series exhibit non-negative properties (`_is_nonnegative`) [src/timesfm3/torch/timesfm3_forecaster.py:176-187]().

Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:176-187]()`

---

## Child Pages Overview

For further technical depth on evaluation and ingestion contracts, refer to the following child sections:
- **[Evaluator and Variate Chunking](#2.1.1)**: Covers `TimesFM3Evaluator`, benchmark-locked defaults, univariate unrolling, covariate subsampling, and automatic variate chunking when inputs exceed `_MAX_VARIATES_PER_FORWARD`.
- **[Multivariate and Covariate Inputs](#2.1.2)**: Explains the TimesFM 3.0 input contract, distinguishing 1D vs `(num_variates, context)` layouts, `past_only_covariates` versus `past_future_covariates`, window alignment, and quantile output shapes.

---

# Page: Evaluator and Variate Chunking

# Evaluator and Variate Chunking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/evaluator.py](src/timesfm3/evaluator.py)
- [src/timesfm3/timesfm3_forecaster.py](src/timesfm3/timesfm3_forecaster.py)
- [src/timesfm3/torch/evaluator.py](src/timesfm3/torch/evaluator.py)

</details>



## Purpose and Scope
This section documents the `TimesFM3Evaluator` class defined in `[src/timesfm3/torch/evaluator.py:32-44]`, which extends `TimesFM3Forecaster` (`[src/timesfm3/torch/timesfm3_forecaster.py]()`) to specialize inference for zero-shot benchmark evaluations. It covers benchmark-locked defaults, univariate unrolling, covariate subsampling, variate chunking when inputs exceed `_MAX_VARIATES_PER_FORWARD` `[src/timesfm3/torch/evaluator.py:29-29]`, and result concatenation.

---

## Benchmark-Locked Defaults

`TimesFM3Evaluator` overrides `predict_batch` to lock down configurations typically required for standardized benchmark evaluation in TimesFM 3.0 `[src/timesfm3/torch/evaluator.py:46-60]`. Unlike general-purpose inference, the evaluator enforces specific parameter defaults to ensure reproducible comparison against benchmark suites:

*   `return_quantiles=True`: Always computes prediction intervals/quantiles `[src/timesfm3/torch/evaluator.py:53-53]`.
*   `use_symmetric_averaging=True`: Applies symmetric averaging across patch variants `[src/timesfm3/torch/evaluator.py:54-54]`.
*   `make_positive=True`: Clamps outputs to non-negative values when appropriate `[src/timesfm3/torch/evaluator.py:55-55]`.
*   `sort_quantiles=True`: Sorts predicted quantiles monotonically `[src/timesfm3/torch/evaluator.py:56-56]`.
*   `use_znorm=False`: Disables Z-normalization by default `[src/timesfm3/torch/evaluator.py:57-57]`.
*   `padding_mode="none"`: Disables padding manipulation in favor of explicit handling `[src/timesfm3/torch/evaluator.py:58-58]`.

```mermaid
graph TD
    UserCall["UserCall: predict_batch()"] --> TimesFM3Evaluator["TimesFM3Evaluator"]
    TimesFM3Evaluator --> Check{"univariate == True?"}
    Check -->|Yes| UnivariatePath["Univariate Unrolling Path"]
    Check -->|No| MultivariatePath["Multivariate / Covariate Path"]
    MultivariatePath --> CheckLimit["Check total_variates > _MAX_VARIATES_PER_FORWARD"]
    CheckLimit -->|Exceeds Limit| CovariateSubsampling["Covariate Subsampling"]
    CovariateSubsampling --> TargetChunking["Target Variate Chunking"]
    CheckLimit -->|Within Limit| DirectForward["Direct Forward Pass"]
    
    Sources: "[src/timesfm3/torch/evaluator.py:46-141]()"
```

Sources: `[src/timesfm3/torch/evaluator.py:46-141]()`

---

## Univariate Unrolling

When `univariate=True` is passed to `TimesFM3Evaluator.predict_batch()`, multi-channel inputs or batches of mixed dimensionality are unrolled into independent univariate series before forwarding `[src/timesfm3/torch/evaluator.py:70-122]`.

The unrolling procedure follows these steps:
1. Iterates through each context in `contexts` and converts it via `np.atleast_2d()` `[src/timesfm3/torch/evaluator.py:75-84]`.
2. Extracts each channel/variate as an independent 1D time series, appending them to a flattened `flat_contexts` list `[src/timesfm3/torch/evaluator.py:83-85]`.
3. Invokes the base `TimesFM3Forecaster.predict_batch()` on the flattened batch `[src/timesfm3/torch/evaluator.py:86-99]`.
4. Recombines the resulting univariate forecasts and quantiles back into their original container structure (preserving 1D vs 2D shapes per series item) `[src/timesfm3/torch/evaluator.py:100-121]`.

Sources: `[src/timesfm3/torch/evaluator.py:70-122]()`

---

## Covariate Subsampling and Variate Chunking

To handle high-dimensional multivariate datasets where the total number of variates exceeds the transformer model capacity, `TimesFM3Evaluator` enforces a strict variate upper bound defined by `_MAX_VARIATES_PER_FORWARD = 32` `[src/timesfm3/torch/evaluator.py:29-29]`.

### Total Variate Calculation
The total variate count is computed as the sum of target variates, past-future covariates (`pf`), and past-only covariates (`po`) `[src/timesfm3/torch/evaluator.py:136-139]`:
$$\text{total\_variates} = \text{num\_targets\_in} + \text{num\_pf} + \text{num\_po}$$

### Subsampling Strategy
If `total_variates > 32`, covariate subsampling is triggered using a deterministic random number generator (`np.random.default_rng(42)`) `[src/timesfm3/torch/evaluator.py:141-142]`:
1. **Future Covariates Subsampling**: Future covariates are subsampled first down to at most `_MAX_VARIATES_PER_FORWARD - 1` slots `[src/timesfm3/torch/evaluator.py:143-151]`.
2. **Past-Only Covariates Subsampling**: Past-only covariates are subsampled to fit the remaining available slots: `_MAX_VARIATES_PER_FORWARD - 1 - num_pf` `[src/timesfm3/torch/evaluator.py:152-160]`.

### Chunking Targets
Once covariates are capped, the remaining slots are allocated to target variates (`targets_per_chunk = _MAX_VARIATES_PER_FORWARD - num_pf - num_po`) `[src/timesfm3/torch/evaluator.py:161-162]`. Target inputs are then split into $N$ chunks where $N = \lceil \text{num\_targets\_in} / \text{targets\_per\_chunk} \rceil$ `[src/timesfm3/torch/evaluator.py:163-166]`. If a chunk is smaller than `targets_per_chunk`, it is padded by repeating rows to maintain a uniform shape across forward passes `[src/timesfm3/torch/evaluator.py:175-181]`.

```mermaid
graph TD
    InputVariates["Input Variates (Targets + Covariates)"] --> CheckTotal{"total_variates > 32?"}
    CheckTotal -->|Yes| SubsamplePf["Subsample pf covariates to max_pf"]
    SubsamplePf --> SubsamplePo["Subsample po covariates to max_po"]
    SubsamplePo --> ComputeChunkSize["Compute targets_per_chunk = 32 - num_pf - num_po"]
    ComputeChunkSize --> SplitTargets["Split targets into math.ceil(num / targets_per_chunk) chunks"]
    CheckTotal -->|No| ExecuteForward["Execute single forward pass via TimesFM3Forecaster"]
    SplitTargets --> IterateChunks["Iterate over chunks and pad short chunks if needed"]
    IterateChunks --> ExecuteForward
    
    Sources: "[src/timesfm3/torch/evaluator.py:136-181]()"
```

Sources: `[src/timesfm3/torch/evaluator.py:136-181]()`

---

## Result Concatenation

When variate chunking divides a multivariate query into multiple forward passes, `TimesFM3Evaluator` collects the partial `ForecastOutput` objects from each chunk and concatenates their predictions along the variate axis `[src/timesfm3/torch/evaluator.py:168-181]`. The concatenated forecasts and quantiles match the original input variate dimensions before being yielded back to the evaluation harness.

Sources: `[src/timesfm3/torch/evaluator.py:168-181]()`

---

# Page: Multivariate and Covariate Inputs

# Multivariate and Covariate Inputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/timesfm/__init__.py](src/timesfm/__init__.py)
- [src/timesfm3/torch/timesfm3_forecaster.py](src/timesfm3/torch/timesfm3_forecaster.py)

</details>



## Purpose and Scope
This section details the input contract for TimesFM 3.0 as implemented in `src/timesfm3/torch/timesfm3_forecaster.py`. TimesFM 3.0 natively supports both univariate (1D) and multivariate (`num_variates, context`) time series, alongside auxiliary dynamic covariates partitioned into past-only (`past_only_covariates`) and past-and-future (`past_future_covariates`) streams. We examine how these inputs are represented, aligned, truncated, padded, and mapped to structured quantile outputs via `ForecastOutput`.

Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:37-118]()`

---

## 1. Input Contract: 1D vs Multivariate `(num_variates, context)` Arrays
TimesFM 3.0 accepts time-series inputs dynamically depending on their dimensionality:
- **Univariate Inputs**: Represented as a 1D `np.ndarray` of shape `(context_length,)`. Internally, the forecaster promotes these to 2D using `np.atleast_2d` within the `_Query` representation class `[src/timesfm3/torch/timesfm3_forecaster.py:190-201]()`.
- **Multivariate Inputs**: Represented as a 2D `np.ndarray` of shape `(num_variates, context_length)`, where `num_variates` denotes the number of distinct channels or variates being forecasted jointly, and `context_length` is the historical lookback window.

```mermaid
graph TD
    subcode["User Input Space"]
    Input1["1D Univariate Array (context_length,)"]
    Input2["2D Multivariate Array (num_variates, context_length)"]

    subcode2["Code Entity Space: src/timesfm3/torch/timesfm3_forecaster.py"]
    QueryClass["_Query Dataclass"]
    AtLeast2D["np.atleast_2d()"]
    Evaluator["TimesFM3Evaluator.predict_batch()"]

    Input1 --> AtLeast2D
    Input2 --> AtLeast2D
    AtLeast2D --> QueryClass
    QueryClass --> Evaluator

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Input dimension mapping from user space to the `_Query` internal representation.*

Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:190-202]`, `[src/timesfm3/torch/timesfm3_forecaster.py:211-224]()`

---

## 2. Covariate Categories: `past_only_covariates` vs `past_future_covariates`
TimesFM 3.0 categorizes auxiliary covariates into two distinct types to handle scenarios where future exogenous variables are either unknown or known in advance:

1. **`past_only_covariates`**: Exogenous variables that are only observed during the historical context window. Their shape aligns with the context, typically `(num_variates, context_length)` or broadcastable. These are modeled as historical context features.
2. **`past_future_covariates`**: Exogenous variables that are known or forecasted across both the historical context and the future prediction horizon. Their shape extends across the entire timeline, spanning `(num_variates, context_length + horizon)`.

These arrays are encapsulated alongside target sequences inside the `_Query` dataclass structure before tensor conversion and forwarding to the transformer stack `[src/timesfm3/torch/timesfm3_forecaster.py:190-197]()`.

Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:190-197]()`

---

## 3. Alignment, Padding, and Truncation of Covariate Windows
When queries enter the forecaster, their dimensions must conform to the model's expected context constraints and patch configurations. The method `_Query.format()` handles alignment, left-padding, or right-truncation:

```mermaid
graph TD
    subcode["Covariate Alignment Pipeline"]
    RawQuery["_Query(targets, past_only_covariates, past_future_covariates)"]
    CheckLen{"context_length > context_len?"}
    Truncate["Truncate to context_len (Keep Rightmost)"]
    Pad["Left-Pad with Zeros/NaNs to context_len"]
    FormatOut["Formatted NumPy Tensors"]

    RawQuery --> CheckLen
    CheckLen -- "Yes" --> Truncate
    CheckLen -- "No" --> Pad
    Truncate --> FormatOut
    Pad --> FormatOut

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Covariate and target window adjustment workflow during `_Query.format()`.*

- If `self.context_length > context_len`, the sequence is truncated to retain the most recent history (`[src/timesfm3/torch/timesfm3_forecaster.py:225-]()`).
- If shorter than `context_len`, padding routines ensure uniform tensor shapes across batch dimensions.

Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:190-225]()`

---

## 4. Quantile Outputs and Structured Results
Model inference yields structured outputs encapsulated in the `ForecastOutput` dataclass `[src/timesfm3/torch/timesfm3_forecaster.py:107-118]()`. 

```python
@dataclasses.dataclass(frozen=True)
class ForecastOutput:
  ts_id: str | None = None
  forecast: np.ndarray | None = None
  quantiles: np.ndarray | None = None
```

- **`forecast`**: Point predictions corresponding to the median quantile index configured in `ModelConfig` (default index `4`, mapping to the 0.5 quantile), shaped as `(horizon,)` for univariate or `(num_variates, horizon)` for multivariate series.
- **`quantiles`**: Full probabilistic outputs containing predictions across all requested quantile levels (e.g., `[0.1, 0.2, ..., 0.9]`), shaped as `(horizon, num_quantiles)` or `(num_variates, horizon, num_quantiles)`.

Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:107-118]()`

---

# Page: TimesFM3Torch Model

# TimesFM3Torch Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/model.py](src/timesfm3/model.py)
- [src/timesfm3/torch/model.py](src/timesfm3/torch/model.py)

</details>



This wiki page documents the PyTorch implementation of the TimesFM 3.0 core model located at `src/timesfm3/torch/model.py`. It covers the construction of `TimesFM3Torch`, its architectural sub-components (pre-transformer residual block, mixing transformer stack, and output head), the full forward pass, non-autoregressive decoding, padding, stitching, linear detrending, and Hugging Face Hub integration via mixins.

Sources: [src/timesfm3/torch/model.py:15-35](), [src/timesfm3/model.py:1-22]()

---

## 1. Model Construction and Configuration

The `TimesFM3Torch` class is an inference-optimized PyTorch module that inherits from `torch.nn.Module` and Hugging Face's `PyTorchModelHubMixin`. It configures patch lengths, quantiles, sub-component configs (`ResidualBlockConfig`, `StackedTransformersConfig`), and architectural execution flags.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Model Construction"] --> B["Residual Block Config"]
    A --> C["Transformer Stack Config"]
    end
    subgraph "Code Entity Space"
    B -.-> B1["configs.ResidualBlockConfig"]
    C -.-> C1["configs.StackedTransformersConfig"]
    A --> D["TimesFM3Torch.__init__"]
    D --> E["dense.ResidualBlock"]
    D --> F["transformer.StackedMixingTransformer"]
    D --> G["nn.Linear"]
    end
```
*Figure 1: Architectural component mapping to code entities in `TimesFM3Torch` initialization.*

Sources: [src/timesfm3/torch/model.py:37-160]()

---

## 2. Pre-Transformer Residual Block and Transformer Stack

Input features are projected and processed through a pre-transformer residual block before entering the mixing transformer layers.

### Pre-Transformer Residual Block
- **Class**: `dense.ResidualBlock` initialized via `residual_block_config` [src/timesfm3/torch/model.py:146-149]().
- **Input Dimension Setup**: Dynamically configured to `2 * (input_patch_len + output_patch_len)` [src/timesfm3/torch/model.py:147-149]().
- **Validation**: Enforces that `residual_block_config.output_dims` matches `transformer_config.transformer.model_dims` [src/timesfm3/torch/model.py:122-123]().

### Transformer Stack
- **Class**: `transformer.StackedMixingTransformer` [src/timesfm3/torch/model.py:150-153]().
- **Parameters**: Instantiated using `transformer_config` and `use_variate_attention` flags [src/timesfm3/torch/model.py:150-153]().

Sources: [src/timesfm3/torch/model.py:117-154]()

---

## 3. Output Head and Forward Pass

The output head maps hidden representations from the transformer stack back to the forecast horizon and quantile space.

```mermaid
graph TD
    subgraph "Execution Pipeline"
    I["Input Tensors"] --> R["TimesFM3Torch.forward"]
    R --> S["dense.ResidualBlock"]
    S --> T["transformer.StackedMixingTransformer"]
    T --> H["nn.Linear (output_head)"]
    H --> O["Quantile Logits"]
    end
```
*Figure 2: Data flow through `TimesFM3Torch` forward pass.*

- **Output Head**: An `nn.Linear` layer mapping `transformer_config.transformer.model_dims` to `output_patch_len * self.num_quantiles` with bias enabled [src/timesfm3/torch/model.py:155-159]().
- **Forward Pass (`forward`)**: Accepts full-sequence input tensors equivalent to the Flax execution contract and produces quantile predictions [src/timesfm3/torch/model.py:15-21]().

Sources: [src/timesfm3/torch/model.py:15-21](), [src/timesfm3/torch/model.py:155-160]()

---

## 4. Non-Autoregressive Decode, Padding, Stitching, and Linear Detrending

`TimesFM3Torch` implements a `decode` method supporting univariate and multivariate time series with optional covariates.

- **Stitching (`use_stitching`)**: Requires `output_patch_len > input_patch_len` and extracts patches using a configurable stitching window (`_stitching_extract_len = min(2 * input_patch_len, output_patch_len)`) [src/timesfm3/torch/model.py:141-145]().
- **Linear Detrending (`use_linear_detrending`)**: Applied on context when enabled, governed by `linear_detrending_threshold` [src/timesfm3/torch/model.py:53-54]() [src/timesfm3/torch/model.py:135-136]().
- **Iterative CPM RevIN (`use_iterative_cpm_revin`)**: Refines reversible instance normalization statistics iteratively across masked patches [src/timesfm3/torch/model.py:55]() [src/timesfm3/torch/model.py:137]().

Sources: [src/timesfm3/torch/model.py:52-57](), [src/timesfm3/torch/model.py:135-145]()

---

## 5. Hugging Face Hub Save and Load

Integration with `PyTorchModelHubMixin` enables seamless serialization, saving, and loading of model checkpoints from local paths or the Hugging Face Hub.

- **Configuration Serialization (`to_dict`)**: Exports model hyperparameters and sub-component configs into a dictionary format [src/timesfm3/torch/model.py:161-175]().
- **Persistence**: `save_pretrained()` writes `config.json` and weight files, supporting reload via `TimesFM3Torch.from_pretrained()` [src/timesfm3/torch/model.py:37-41]().

Sources: [src/timesfm3/torch/model.py:37-41](), [src/timesfm3/torch/model.py:161-175]()

---

# Page: Mixing Transformer Stack

# Mixing Transformer Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/torch/transformer.py](src/timesfm3/torch/transformer.py)
- [src/timesfm3/transformer.py](src/timesfm3/transformer.py)

</details>



This page documents the PyTorch implementation of the TimesFM 3.0 transformer architecture located in `src/timesfm3/torch/transformer.py` [src/timesfm3/torch/transformer.py:1-603]() and related utility/normalization modules. It covers attention masking primitives, rotary positional embeddings, Multi-Head Attention (MHA) featuring QK-normalization, Pax-style per-dimension scaling (`PerDimScale`), key-value (KV) caching, sequence-variate attention mixing via `MixingTransformer`, multi-layer stacking via `StackedMixingTransformer`, and considerations around Scaled Dot-Product Attention (SDPA) versus manual attention implementations for Flax parity.

---

## 1. Attention Masks and Positional Embeddings

TimesFM 3.0 provides foundational masking and positional encoding utilities designed to support causal sequence processing, prefix masking for inference decoding, and variate grouping.

### `make_attn_mask` and `make_segment_mask`
The function `make_attn_mask` generates 4-dimensional boolean attention masks of shape `(b, 1, query_length, kv_length)` where `True` denotes positions allowed to attend, and `False` indicates masked positions [src/timesfm3/torch/transformer.py:35-53](). It handles leading masked key-value elements (`num_all_masked_kv`) and query offsets used during incremental autoregressive decoding [src/timesfm3/torch/transformer.py:35-65]().

Complementing this, `make_segment_mask` creates segment-based attention bounds from token segment IDs of shape `(b, seq_length)`, ensuring cross-segment attention isolation [src/timesfm3/torch/transformer.py:68-80]().

```mermaid
graph TD
    A["Input tensors"] --> B["make_attn_mask src/timesfm3/torch/transformer.py"]
    A --> C["make_segment_mask src/timesfm3/torch/transformer.py"]
    B --> D["Combined Attention Mask (b, 1, Q, KV)"]
    C --> D
```
*Sources: [src/timesfm3/torch/transformer.py:35-80]()*, [src/timesfm3/torch/transformer.py:35-80]()

### `RotaryPositionalEmbedding`
`RotaryPositionalEmbedding` is a stateless PyTorch module (`nn.Module`) implementing Rotary Position Embeddings (RoPE) [src/timesfm3/torch/transformer.py:82-148](). It supports both 3D `(b, n, d)` and 4D `(b, n, h, hd)` input tensors [src/timesfm3/torch/transformer.py:86](). Precomputed inverse timescales are registered as non-persistent buffers based on `min_timescale` and `max_timescale` parameters [src/timesfm3/torch/transformer.py:89-104](). During the forward pass, sinusoidal rotation components are applied chunk-wise to the query and key projections [src/timesfm3/torch/transformer.py:105-148]().

```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Query/Key Tensor"]
        B["Token Positions"]
    end
    subgraph Code_Entity_Space
        C["RotaryPositionalEmbedding.forward src/timesfm3/torch/transformer.py"]
        D["timescale Buffer src/timesfm3/torch/transformer.py"]
        E["torch.chunk src/timesfm3/torch/transformer.py"]
    end
    A --> C
    B --> C
    D --> C
    C --> E
```
*Sources: [src/timesfm3/torch/transformer.py:82-148]()*

---

## 2. Multi-Head Attention (MHA), QK-Norm, and PerDimScale

`MultiHeadAttention` implements multi-head scaled dot-product attention equipped with RMS normalization on queries and keys, per-dimension scaling, and KV-cache integration for efficient inference [src/timesfm3/torch/transformer.py:151-203]().

### Projections and Normalization
Queries, keys, and values are linearly projected from `in_features` to `num_heads * head_dim` [src/timesfm3/torch/transformer.py:188-190](). When configured with `qk_norm="rms"`, `nn.RMSNorm` is applied independently to the query and key representations per head, stabilizing attention logits across long context windows [src/timesfm3/torch/transformer.py:196-201]().

### `PerDimScale`
TimesFM 3.0 incorporates Pax-style per-dimension scaling via `PerDimScale` [src/timesfm3/torch/transformer.py:1-603](). Instead of a fixed $1/\sqrt{d}$ factor, scaling applies a learnable parameter vector initialized to zeros:

$$\text{Scale}(x) = x \times \frac{\text{RECIPROCAL\_OF\_SOFTPLUS\_0}}{\sqrt{d}} \times \text{softplus}(\text{per\_dim\_scale})$$

At initialization, $\text{softplus}(0) \approx 0.693$, yielding a net scaling factor close to standard $1/\sqrt{d}$ while allowing gradient-based adaptation [src/timesfm3/torch/transformer.py:1-603]().

### KV-Cache and Decoding
For incremental inference, `MultiHeadAttention` accepts a `DecodeCache` object [src/timesfm3/torch/transformer.py:1-603](). The cache stores pre-computed key and value tensors `(b, cache_len, heads, head_dim)`. During decode steps, incoming keys and values are written into the cache at indices dictated by `DecodeCache.next_index`, avoiding redundant computation [src/timesfm3/torch/transformer.py:1-603](). Heterogeneous sequence lengths within a batch are correctly handled via independent pointer indexing per batch element [src/timesfm3/torch/transformer.py:1-603]().

### SDPA vs. Manual Attention and Flax Parity Scaling
`MultiHeadAttention` supports both PyTorch's native Scaled Dot-Product Attention (`F.scaled_dot_product_attention`, enabled via `use_sdpa=True`) and a manual fallback [src/timesfm3/torch/transformer.py:151-203](). 

To achieve exact parity with Flax models, scaling behavior is controlled via the `rescale_logits` flag:
* `rescale_logits=False`: Matches memory-efficient attention behavior where queries are pre-multiplied by $\sqrt{d}$ and no internal division occurs [src/timesfm3/torch/transformer.py:178-180]().
* `rescale_logits=True`: Matches standard Flax `nn.dot_product_attention` where queries scaled by $\sqrt{d}$ are divided by $\sqrt{d}$ internally [src/timesfm3/torch/transformer.py:181-184]().

```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Attention Query Tensor"]
        B["Attention Key Tensor"]
        C["Attention Value Tensor"]
    end
    subgraph Code_Entity_Space
        D["MultiHeadAttention.forward src/timesfm3/torch/transformer.py"]
        E["PerDimScale src/timesfm3/torch/transformer.py"]
        F["nn.RMSNorm src/timesfm3/torch/transformer.py"]
        G["torch.nn.functional.scaled_dot_product_attention src/timesfm3/torch/transformer.py"]
    end
    A --> D
    B --> D
    C --> D
    D --> F
    F --> E
    E --> G
```
*Sources: [src/timesfm3/torch/transformer.py:151-203]()*

---

## 3. Mixing Transformer and Stacked Blocks

The transformer backbone alternates between temporal sequence attention and cross-variate mixing attention [src/timesfm3/torch/transformer.py:1-603]().

### `MixingTransformer`
`MixingTransformer` executes a dual-attention block structure:
1. **Sequence Attention**: Applies multi-head self-attention across the temporal time dimension (patches) with causal masking and sequence RoPE [src/timesfm3/torch/transformer.py:1-603]().
2. **Variate Attention**: When `use_variate_attention=True`, applies cross-variate multi-head attention across the multivariate variate dimension, allowing variates to share information at each time step.
3. **Feed-Forward Network (FFN)**: Standard two-layer MLP with normalization and configured activation functions.

### `StackedMixingTransformer`
`StackedMixingTransformer` wraps a sequence of `MixingTransformer` layers inside an `nn.ModuleList` [src/timesfm3/torch/transformer.py:1-603](). It coordinates the forward pass across all depth layers, passing intermediate hidden states, patch masks, and decoding caches through the stack [src/timesfm3/torch/transformer.py:1-603]().

```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Multivariate Patch Input (Batch, Variates, SeqLen, Dims)"]
    end
    subgraph Code_Entity_Space
        B["StackedMixingTransformer src/timesfm3/torch/transformer.py"]
        C["MixingTransformer.forward src/timesfm3/torch/transformer.py"]
        D["Sequence MultiHeadAttention src/timesfm3/torch/transformer.py"]
        E["Variate MultiHeadAttention src/timesfm3/torch/transformer.py"]
        F["FeedForward ResidualBlock src/timesfm3/torch/transformer.py"]
    end
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```
*Sources: [src/timesfm3/torch/transformer.py:1-603]()*

---

## Summary of Key Classes and Functions

| Component | Type | Location | Role |
| :--- | :--- | :--- | :--- |
| `make_attn_mask` | Function | `src/timesfm3/torch/transformer.py` | Generates causal / prefix boolean attention masks [src/timesfm3/torch/transformer.py:35](). |
| `RotaryPositionalEmbedding` | Module | `src/timesfm3/torch/transformer.py` | Applies RoPE to query and key tensors [src/timesfm3/torch/transformer.py:82](). |
| `MultiHeadAttention` | Module | `src/timesfm3/torch/transformer.py` | MHA with QK-norm, KV cache, and SDPA support [src/timesfm3/torch/transformer.py:151](). |
| `MixingTransformer` | Module | `src/timesfm3/torch/transformer.py` | Combines sequence attention, variate attention, and FFN [src/timesfm3/torch/transformer.py:1-603](). |
| `StackedMixingTransformer` | Module | `src/timesfm3/torch/transformer.py` | Stacks multiple `MixingTransformer` layers [src/timesfm3/torch/transformer.py:1-603](). |

*Sources: [src/timesfm3/torch/transformer.py:1-603]()*

---

# Page: Primitives, Utilities and Configs

# Primitives, Utilities and Configs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/torch/__init__.py](src/timesfm3/torch/__init__.py)
- [src/timesfm3/torch/configs.py](src/timesfm3/torch/configs.py)
- [src/timesfm3/torch/dense.py](src/timesfm3/torch/dense.py)
- [src/timesfm3/torch/normalization.py](src/timesfm3/torch/normalization.py)
- [src/timesfm3/torch/transformations.py](src/timesfm3/torch/transformations.py)
- [src/timesfm3/torch/util.py](src/timesfm3/torch/util.py)

</details>



## Purpose and Scope

This section documents the foundational building blocks, utilities, configuration dataclasses, and core primitives powering the TimesFM 3.0 PyTorch architecture. Specifically, this page covers `src/timesfm3/torch/configs.py` [src/timesfm3/torch/configs.py:1-66](), `src/timesfm3/torch/transformations.py` [src/timesfm3/torch/transformations.py:1-88](), `src/timesfm3/torch/normalization.py` [src/timesfm3/torch/normalization.py:1-49](), `src/timesfm3/torch/dense.py` [src/timesfm3/torch/dense.py:1-113](), and core components of `src/timesfm3/torch/util.py` [src/timesfm3/torch/util.py:1-216]() such as `DecodeCache` and running statistics tracking.

---

## 1. Natural-to-Code Mapping: Primitives and Configs

The following diagram bridges conceptual descriptions of TimesFM 3.0 utility components and configuration structures to their concrete code entities in `src/timesfm3/torch/`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Framework-Agnostic Configs"]
        B["Reversible Transformations"]
        C["Pax-Style Learnable Scaling"]
        D["Lazy Residual Blocks"]
        E["Autoregressive Decode State"]
    end

    subgraph "Code Entity Space"
        F["configs.py"] --> F1["ResidualBlockConfig"]
        F --> F2["TransformerConfig"]
        F --> F3["StackedTransformersConfig"]

        G["transformations.py"] --> G1["signed_log"]
        G --> G2["signed_sqrt"]
        G --> G3["identity"]

        H["normalization.py"] --> H1["PerDimScale"]

        I["dense.py"] --> I1["ResidualBlock"]

        J["util.py"] --> J1["DecodeCache"]
        J --> J2["update_running_stats"]
        J --> J3["get_running_stats"]
    end

    A === F
    B === G
    C === H
    D === I
    E === J

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/timesfm3/torch/configs.py:1-66](), [src/timesfm3/torch/transformations.py:1-88](), [src/timesfm3/torch/normalization.py:1-49](), [src/timesfm3/torch/dense.py:1-113](), [src/timesfm3/torch/util.py:1-100]()*

---

## 2. Configuration Dataclasses (`configs.py`)

TimesFM 3.0 defines framework-agnostic configuration dataclasses that specify network dimensions, normalization strategies, and attention flags. These are decorated with `@dataclasses.dataclass(frozen=True)` [src/timesfm3/torch/configs.py:21]().

### `ResidualBlockConfig`
Defines dimensions and operational switches for feedforward and residual dense components [src/timesfm3/torch/configs.py:22-32]():
* `hidden_dims`: Hidden layer dimension [src/timesfm3/torch/configs.py:25]().
* `output_dims`: Output layer dimension [src/timesfm3/torch/configs.py:26]().
* `use_bias`: Whether linear projections include bias [src/timesfm3/torch/configs.py:27]().
* `activation`: Activation function (`"relu"`, `"swish"`, or `"none"`) [src/timesfm3/torch/configs.py:28]().
* `dropout`: Dropout probability (default: `0.0`) [src/timesfm3/torch/configs.py:29]().
* `identity_skip`: Whether to use an identity residual connection rather than a linear projection skip [src/timesfm3/torch/configs.py:30]().
* `prenorm`: Optional pre-normalization type (`"rms"` or `"none"`) [src/timesfm3/torch/configs.py:31]().

### `TransformerConfig` & `StackedTransformersConfig`
`TransformerConfig` specifies multi-head attention options, rotary position embeddings (`use_rope_seq`, `use_rope_var`), QK-norm types, and Scaled Dot-Product Attention (`use_sdpa`) [src/timesfm3/torch/configs.py:35-58](). `StackedTransformersConfig` wraps multiple transformer layers with checkpointing flags (`use_remat`) [src/timesfm3/torch/configs.py:60-66]().

*Sources: [src/timesfm3/torch/configs.py:1-66]()*

---

## 3. Reversible Transformations (`transformations.py`)

TimesFM 3.0 supports reversible nonlinear preprocessing transforms to stabilize training and inference on heavy-tailed or unbounded time-series magnitudes [src/timesfm3/torch/transformations.py:15-19]().

Each transformation adheres to the `TransformFn` protocol, accepting an input tensor `x` and a boolean keyword argument `reverse` [src/timesfm3/torch/transformations.py:29-32]():

* **`signed_log`**: Computes $\operatorname{sign}(x) \ln(1 + |x|)$ in the forward pass and $\operatorname{sign}(x) (\exp(|x|) - 1)$ during reversal [src/timesfm3/torch/transformations.py:35-39]().
* **`signed_sqrt`**: Computes $\operatorname{sign}(x) \sqrt{|x|}$ forward and $\operatorname{sign}(x) x^2$ in reverse [src/timesfm3/torch/transformations.py:46-51]().
* **`identity`**: No-op transformation [src/timesfm3/torch/transformations.py:57-60]().

Transforms are looked up via `get_transform(name)` [src/timesfm3/torch/transformations.py:77-81](), and clipping bounds are queried via `max_output(name, value_clip)` [src/timesfm3/torch/transformations.py:84-88]().

*Sources: [src/timesfm3/torch/transformations.py:1-89]*

---

## 4. Normalization and Scaling (`normalization.py` & `dense.py`)

### `PerDimScale` (`normalization.py`)
TimesFM 3.0 replaces standard fixed query scaling ($\frac{1}{\sqrt{d}}$) with a Pax-style learnable per-dimension scale [src/timesfm3/torch/normalization.py:27-35]():

$$\text{output} = x \times \frac{\operatorname{RECIPROCAL\_OF\_SOFTPLUS\_0}}{\sqrt{d}} \times \operatorname{softplus}(\text{per\_dim\_scale})$$

The parameter `per_dim_scale` is initialized to zeros, ensuring initial scaling closely approximates $\frac{1}{\sqrt{d}}$ [src/timesfm3/torch/normalization.py:34-40]().

### Lazy `ResidualBlock` (`dense.py`)
The `ResidualBlock` class implements a two-layer feedforward block with pre-normalization and residual skips [src/timesfm3/torch/dense.py:25-32](). To simplify module instantiation before input shapes are fully resolved, layers are initialized as placeholders and instantiated lazily upon the first forward pass via `set_input_dims()` [src/timesfm3/torch/dense.py:75-96]().

*Sources: [src/timesfm3/torch/normalization.py:1-49](), [src/timesfm3/torch/dense.py:1-113]()*

---

## 5. Utilities and Autoregressive Decoding (`util.py`)

The `src/timesfm3/torch/util.py` module houses decoding structures, running normalization statistics updaters, activation loaders, and tensor utilities [src/timesfm3/torch/util.py:1-15]().

```mermaid
sequenceDiagram
    participant Model as TimesFM3Torch
    participant Cache as DecodeCache
    participant Stats as Running Stats

    Note over Model, Cache: Autoregressive Decode Step
    Model->>Cache: init_decode_cache(num_layers, batch_size, ...)
    Cache-->>Model: Returns list of DecodeCache per layer
    
    loop Each Decoding Step
        Model->>Cache: Read/Write key, value, next_index tensors
    end

    Note over Model, Stats: RevIN & Normalization Updates
    Model->>Stats: get_running_stats(values, masks)
    Stats->>Stats: update_running_stats(...)
    Stats-->>Model: Returns running (n, mu, sigma) tensors
```
*Sources: [src/timesfm3/torch/util.py:36-100](), [src/timesfm3/torch/util.py:102-216]*

### `DecodeCache`
The `DecodeCache` dataclass maintains key-value cache tensors and step trackers for fast autoregressive generation across layers [src/timesfm3/torch/util.py:35-52]():
* `next_index`: Tracks the next decoding token index for each batch element (shape: `(batch_leading,)`) [src/timesfm3/torch/util.py:40-41]().
* `num_front_masked`: Number of front-masked tokens per batch element (shape: `(batch_leading,)`) [src/timesfm3/torch/util.py:42-43]().
* `key` / `value`: Key and value caches of shape `(batch_leading, cache_len, num_heads, head_dim)` [src/timesfm3/torch/util.py:44-45]().

`DecodeCache.init_decode_cache()` instantiates a list of cache objects (one per transformer layer) on the designated device [src/timesfm3/torch/util.py:53-99]().

### Running Statistics (`update_running_stats` & `get_running_stats`)
To maintain mean and standard deviation updates across sequential input patches while honoring missing-value boolean masks (`True` = masked), TimesFM 3.0 provides parallelizable running statistic accumulation [src/timesfm3/torch/util.py:102-183](). `update_running_stats()` merges incremental batch statistics using parallel variance formulas [src/timesfm3/torch/util.py:102-160](), while `get_running_stats()` scans across patch dimensions, handling segment resets [src/timesfm3/torch/util.py:163-216]().

*Sources: [src/timesfm3/torch/util.py:35-216]*

---

# Page: RevIN and CPM Refinement

# RevIN and CPM Refinement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/cpm_revin_refine.py](src/timesfm3/cpm_revin_refine.py)
- [src/timesfm3/torch/cpm_revin_refine.py](src/timesfm3/torch/cpm_revin_refine.py)
- [src/timesfm3/torch/cpm_revin_refine_test.py](src/timesfm3/torch/cpm_revin_refine_test.py)

</details>



## Purpose and Scope

This page details the Reversible Instance Normalization (RevIN) mechanism and the iterative CPM (Continuous Patch Masking) RevIN refinement algorithm implemented in `src/timesfm3/cpm_revin_refine.py` [src/timesfm3/cpm_revin_refine.py:15-18](). It explains why standard frozen instance statistics fail on CPM-masked patches, how TimesFM 3.0 iteratively carries and updates running statistics across masked sequence blocks, and how numerical stability is maintained via value clipping.

Sources: `[src/timesfm3/cpm_revin_refine.py:15-18]()`

---

## 1. RevIN Fundamentals and Why Frozen Stats Fail on CPM-Masked Patches

Reversible Instance Normalization (RevIN) normalizes input patches using their mean and standard deviation before passing them through the transformer stack, then reverses the normalization on model outputs. 

In standard forecasting or non-masked contexts, instance statistics are computed directly from observed historical context windows. However, under Continuous Patch Masking (CPM)—where certain patches are masked out during training or evaluation—true target values are unavailable for the masked region. If the model relies entirely on frozen statistics derived solely from the last observed patch preceding the CPM region, it encounters a distribution shift:
* **Frozen statistics stale propagation:** The mean and standard deviation do not adapt to the predicted values unfolding across successive CPM patches.
* **Error accumulation:** Without updating running statistics using intermediate model estimates, errors in the unnormalized prediction space propagate and degrade multi-step forecasting accuracy.

Sources: `[src/timesfm3/cpm_revin_refine.py:22]()`

---

## 2. Iterative CPM RevIN Refinement Implementation

To solve the distribution mismatch on masked regions, TimesFM 3.0 uses an iterative refinement algorithm defined in `src/timesfm3/cpm_revin_refine.py` [src/timesfm3/cpm_revin_refine.py:22](). The function `cpm_iterative_revin_refine` processes logits sequentially across all patches.

```mermaid
graph TD
    subgraph "Code Entity Space"
      A["cpm_iterative_revin_refine"] --> B["median_logits"]
      B --> C["util.update_running_stats"]
      B --> D["util.revin"]
    end
    subgraph "Natural Language Flow"
      E["Extract median quantile via median_q_idx"] --> F["Loop over n_patches"]
      F --> G["Check patch_cpm_mask"]
      G --> H["Update running stats or use actuals"]
      H --> I["Compute reverse RevIN & apply clamping"]
    end
```

Sources: `[src/timesfm3/cpm_revin_refine.py:22]()`

---

## 3. Data Flow and The Iterative Statistics Carry Loop

The core execution path inside `cpm_iterative_revin_refine` maintains running statistics using specialized carry tensors (`carry_n`, `carry_mu`, `carry_sigma`) [src/timesfm3/cpm_revin_refine.py:22](). 

As the loop iterates over each patch index `i` [src/timesfm3/cpm_revin_refine.py:22](), it performs the following state transitions:
1. **Median Extraction:** Extracts point estimates from `raw_logits` using the median quantile index `median_q_idx` [src/timesfm3/cpm_revin_refine.py:22]().
2. **Conditional Selection:** Evaluates `patch_cpm_mask` [src/timesfm3/cpm_revin_refine.py:22]() to determine whether to use newly estimated running stats or actual pre-calculated instance stats (`actual_n`, `actual_mu`, `actual_sigma`) [src/timesfm3/cpm_revin_refine.py:22]().
3. **Block Offset Management:** Tracks `block_offset` modulo `rolls` to handle multi-patch output structures per input patch [src/timesfm3/cpm_revin_refine.py:22]().
4. **Anchor Updates:** Computes predicted values via `util.revin(..., reverse=True)` [src/timesfm3/cpm_revin_refine.py:22]() and updates anchor points when `should_update_anchor` evaluates to true [src/timesfm3/cpm_revin_refine.py:22]().

```mermaid
graph TD
    A["raw_logits"] --> B["median_logits"]
    B --> C["cpm_iterative_revin_refine"]
    C --> D["util.update_running_stats"]
    C --> E["util.revin"]
    D --> F["carry_mu / carry_sigma"]
    E --> G["anchor_predicted_values"]
    F --> H["refined_mu / refined_sigma"]
    G --> H
```

Sources: `[src/timesfm3/cpm_revin_refine.py:22]()`, `[src/timesfm3/torch/util.py]()`

---

## 4. Value Clipping and Numerical Stability

To prevent extreme outlier predictions from corrupting running statistics during iterative refinement, estimated values undergo strict clamping [src/timesfm3/cpm_revin_refine.py:22]().

* **Clamping Bounds:** The `value_clip` parameter (defaulting to `1e9`) bounds the absolute values of the inverse RevIN output [src/timesfm3/cpm_revin_refine.py:22]().
* **Equation Application:** 
  ```python
  step_predicted_values = torch.clamp(step_predicted_values, -value_clip, value_clip)
  ```
  [src/timesfm3/cpm_revin_refine.py:22]()
* **Finite Checks:** Unit tests in `src/timesfm3/cpm_revin_refine_test.py` explicitly validate that `refined_mu` and `refined_sigma` remain finite and that standard deviations stay strictly positive (`refined_sigma > 0`) across diverse batch and patch configurations [src/timesfm3/cpm_revin_refine_test.py:115-118]().

```mermaid
graph TD
    subgraph "Code Entity Space"
      I["step_predicted_values"] --> J["torch.clamp"]
      J --> K["new_anchor_predicted_values"]
      K --> L["CpmRevinRefineTest"]
      L --> M["test_shape"]
      L --> N["test_no_cpm_mask_identity"]
      L --> O["test_cpm_mask_modifies_cpm_positions_only"]
    end
```

Sources: `[src/timesfm3/cpm_revin_refine.py:22](), [src/timesfm3/torch/cpm_revin_refine_test.py:25-120]()`

---

# Page: MLX Backend (Apple Silicon)

# MLX Backend (Apple Silicon)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/timesfm/__init__.py](src/timesfm/__init__.py)
- [src/timesfm3/__init__.py](src/timesfm3/__init__.py)
- [src/timesfm3/mlx/__init__.py](src/timesfm3/mlx/__init__.py)
- [src/timesfm3/mlx/configs.py](src/timesfm3/mlx/configs.py)

</details>



The `src/timesfm3/mlx` backend provides a PyTorch-free, native Apple Silicon implementation of TimesFM 3.0 utilizing Apple's `mlx` framework [pyproject.toml:26-30, src/timesfm3/mlx/__init__.py:15-38](). It enables high-performance zero-shot time series forecasting and covariate handling directly on macOS hardware acceleration without requiring a PyTorch installation [README.md:127-129, src/timesfm3/mlx/__init__.py:15-21]().

For deep technical details, refer to the child pages:
- [MLX Forecaster and Execution Paths](#3.1)
- [MLX Model and Transformer Layers](#3.2)
- [Torch/MLX Parity Testing](#3.3)

---

## Architecture & Module Layout

The MLX backend mirrors the structural concepts of the PyTorch TimesFM 3.0 implementation while substituting MLX array operations, tensor manipulations, and module weight loading (`safetensors`) [src/timesfm3/mlx/configs.py:15-20](). 

```mermaid
graph TD
    sub-graph-mlx["Code Entity Space: src/timesfm3/mlx/"]
        A["TimesFM3Forecaster\n(timesfm3_forecaster.py)"] --> B["TimesFM3MlxConfig\n(configs.py)"]
        A --> C["TimesFM3Mlx\n(model.py)"]
        C --> D["StackedMixingTransformer\n(transformer.py)"]
        D --> E["ResidualBlock\n(dense.py)"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: High-level component hierarchy of the MLX backend.*

Sources: `src/timesfm3/mlx/__init__.py:17-34](), `src/timesfm3/mlx/configs.py:27-105]()

---

## 3.1. MLX Forecaster and Execution Paths

The MLX forecaster orchestrates input validation, normalization, sequence batching, and inference execution for Apple Silicon hardware [src/timesfm3/mlx/__init__.py:20-25](). It handles both a optimized univariate fast path and a general multi-channel pathway [src/timesfm3/mlx/timesfm3_forecaster.py]().

Configurations are mapped from checkpoint definitions using `TimesFM3MlxConfig.from_hf_config()`, capturing architecture parameters such as patch lengths, model dimensions, quantiles, and structural flags [src/timesfm3/mlx/configs.py:67-104]().

For detailed coverage of forecasting execution paths, input cleaning, z-normalization, padding modes, and batching logic, see [MLX Forecaster and Execution Paths](#3.1).

Sources: `src/timesfm3/mlx/configs.py:67-105](), `src/timesfm3/mlx/__init__.py:17-34]()

---

## 3.2. MLX Model and Transformer Layers

The neural network implementation (`TimesFM3Mlx`) handles patch tokenization, mixing transformer layers, stitching, and linear detrending natively in MLX [src/timesfm3/mlx/__init__.py:19](). 

```mermaid
graph TD
    InputData["Input Series"] --> Patching["Patch Tokenization"]
    Patching --> TransformerStack["StackedMixingTransformer"]
    TransformerStack --> OutputHead["Quantile / Point Head"]
    OutputHead --> Stitching["Patch Stitching & Detrending"]
    Stitching --> FinalOutput["ForecastOutput"]

    style InputData fill:#fff,stroke:#333,stroke-width:2px
    style Patching fill:#fff,stroke:#333,stroke-width:2px
    style TransformerStack fill:#fff,stroke:#333,stroke-width:2px
    style OutputHead fill:#fff,stroke:#333,stroke-width:2px
    style Stitching fill:#fff,stroke:#333,stroke-width:2px
    style FinalOutput fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Data flow through `TimesFM3Mlx` model execution.*

Core components include Rotary Positional Embeddings (RoPE), Multi-Head Attention with QK RMSNorm and PerDimScale, and mixing transformer blocks [src/timesfm3/mlx/configs.py:38-53]().

For detailed documentation on model architecture, weight loading from `safetensors`, and activation layers, see [MLX Model and Transformer Layers](#3.2).

Sources: `src/timesfm3/mlx/configs.py:27-105](), `src/timesfm3/mlx/__init__.py:17-34]()

---

## 3.3. Torch/MLX Parity Testing

To ensure that the MLX backend computes numerical outputs consistent with the reference PyTorch implementation, a specialized test and validation suite is provided [src/timesfm3/mlx/__init__.py:15-37](). Weight transplantation mechanisms allow direct comparison of internal activations and final forecasts under identical inputs.

For comprehensive details on validation scripts, parity expectations, shape verification, and known numerical divergence thresholds, see [Torch/MLX Parity Testing](#3.3).

Sources: `src/timesfm3/mlx/__init__.py:17-34]()

---

# Page: MLX Forecaster and Execution Paths

# MLX Forecaster and Execution Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/mlx/configs.py](src/timesfm3/mlx/configs.py)
- [src/timesfm3/mlx/timesfm3_forecaster.py](src/timesfm3/mlx/timesfm3_forecaster.py)
- [src/timesfm3/mlx/timesfm3_forecaster_test.py](src/timesfm3/mlx/timesfm3_forecaster_test.py)

</details>



## Purpose and Scope

This page documents the high-level MLX forecaster API implemented in `src/timesfm3/mlx/timesfm3_forecaster.py` and its supporting configuration module `src/timesfm3/mlx/configs.py`. It details the configuration classes (`_ModelConfig`/`ModelConfig`, `TimesFM3MlxConfig`), structured outputs (`ForecastOutput`), weight loading via `from_pretrained`, and the dual execution paths: the univariate fast path (featuring length grouping and batched decoding) and the general path (handling z-normalization, symmetric averaging, edge padding, covariate stacking, and context truncation to `global_context`).

Sources: `src/timesfm3/mlx/timesfm3_forecaster.py:15-188](), [src/timesfm3/mlx/configs.py:15-104]()`

---

## Configuration and Output Structures

The MLX backend mirrors the configuration and output contracts of the PyTorch backend while adapting to Apple Silicon execution primitives via MLX (`mlx.core`).

### Model Configuration

Configuration is split between high-level inference options (`_ModelConfig`) and core model architecture hyperparameters (`TimesFM3MlxConfig`).

* `_ModelConfig` (aliased as `ModelConfig`): Manages inference settings such as `checkpoint_path`, `per_core_batch_size`, `median_quantile_index`, `compile` (enabling kernel fusion via `mx.compile`), and `max_context_length` (which acts as the `global_context` boundary) [src/timesfm3/mlx/timesfm3_forecaster.py:56-82]().
* `TimesFM3MlxConfig`: Defines the neural network dimensions and flags (e.g., `input_patch_len`, `output_patch_len`, `model_dims`, `num_layers`, `num_heads`, `quantiles`, `use_variate_attention`, `use_stitching`, `use_linear_detrending`, `use_iterative_cpm_revin`). The method `TimesFM3MlxConfig.from_hf_config()` maps a Hugging Face checkpoint's `config.json` onto this dataclass, explicitly rejecting frozen running stats (`use_frozen_running_stats=True`) with a `NotImplementedError` to prevent silent numerical divergence [src/timesfm3/mlx/configs.py:27-104]().

### Forecast Output

The structured result of a prediction call is returned as a frozen `ForecastOutput` dataclass:

```python
@dataclasses.dataclass(frozen=True)
class ForecastOutput:
  ts_id: str | None = None
  forecast: np.ndarray | None = None
  quantiles: np.ndarray | None = None
```
*Sources: `src/timesfm3/mlx/timesfm3_forecaster.py:84-95](), [src/timesfm3/mlx/configs.py:27-104]()`*

---

## Forecaster Initialization and Weight Loading

`TimesFM3Forecaster` serves as the primary entry point for inference. Initialization triggers model construction and safetensors weight loading from local directories or Hugging Face repositories.

```mermaid
graph TD
    A["TimesFM3Forecaster.from_pretrained"] --> B["_ModelConfig"]
    B --> C["TimesFM3Forecaster.__init__"]
    C --> D["_init_model"]
    D --> E["mlx_model_lib.TimesFM3Mlx.from_pretrained"]
    E --> F["Load Safetensors & Compile Model"]

    sub-class["Code Entities"]
    style sub-class fill:none,stroke:none
```
*Figure 1: Forecaster initialization and model loading flow.*
Sources: `src/timesfm3/mlx/timesfm3_forecaster.py:96-126](), [src/timesfm3/mlx/timesfm3_forecaster_test.py:163-172]()`

The `from_pretrained` class method instantiates `_ModelConfig` and delegates to `_init_model()`, which loads weights into `TimesFM3Mlx` and resolves the median quantile index based on the model's loaded quantile configuration [src/timesfm3/mlx/timesfm3_forecaster.py:104-126]().

Sources: `src/timesfm3/mlx/timesfm3_forecaster.py:96-126]()`

---

## Execution Paths: Univariate Fast Path vs. General Path

`predict` and `predict_batch` route inference through either a specialized univariate fast path or a general execution path depending on the input dimensions and configuration flags (`use_znorm`, `use_symmetric_averaging`, `padding_mode`, and covariate presence).

```mermaid
graph TD
    Input["predict_batch(contexts, ...)"] --> Check{"Has Covariates / ZNorm / Padding / Multivariate?"}
    
    Check -- No --> FastPath["Univariate Fast Path: Length Grouping & Batched Decode"]
    Check -- Yes --> GeneralPath["General Path"]

    GeneralPath --> ZNorm["Z-Normalization (_znorm_rows)"]
    ZNorm --> SymAvg["Symmetric Averaging (Optional)"]
    SymAvg --> Padding["Edge Padding (padding_mode)"]
    Padding --> Covariates["Covariate Stacking & Context Truncation (global_context)"]
    Covariates --> Decode["Model Decode Pass"]

    FastPath --> Decode

    sub-entities["Code Entities: predict_batch, _znorm_rows"]
    style sub-entities fill:none,stroke:none
```
*Figure 2: Execution path routing in `TimesFM3Forecaster`.*
Sources: `src/timesfm3/mlx/timesfm3_forecaster.py:48-54](), [src/timesfm3/mlx/timesfm3_forecaster.py:168-188]()`

### 1. Univariate Fast Path
When inputs are strictly univariate target series without covariates, z-normalization, symmetric averaging, or edge padding, `predict_batch` groups series by length and executes batched decodes directly through the MLX model, minimizing dispatch overhead and memory allocations.

### 2. General Path
When advanced transformations are requested, inputs pass through the general execution pipeline:
* **Z-Normalization**: Rows are normalized using computed means and standard deviations via `_znorm_stats()` and `_znorm_rows()`, handling missing values (`NaN`) and protecting against division by zero via `_SIGMA_THRESHOLD` [src/timesfm3/mlx/timesfm3_forecaster.py:38-54]().
* **Symmetric Averaging**: Applied when `use_symmetric_averaging=True` to stabilize predictions across orientation flips.
* **Edge Padding**: Configured via `padding_mode` to handle boundary effects.
* **Covariate Stacking**: Combines target series with `past_only_covariates` and `past_future_covariates` along the variate axis [src/timesfm3/mlx/timesfm3_forecaster_test.py:108-121]().
* **Context Truncation**: Inputs exceeding `max_context_length` (governing `global_context`) are truncated to their most recent history points prior to decoding [src/timesfm3/mlx/timesfm3_forecaster.py:68-71]().

Sources: `src/timesfm3/mlx/timesfm3_forecaster.py:38-78](), [src/timesfm3/mlx/timesfm3_forecaster.py:168-188]()`

---

# Page: MLX Model and Transformer Layers

# MLX Model and Transformer Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/mlx/cpm_revin_refine.py](src/timesfm3/mlx/cpm_revin_refine.py)
- [src/timesfm3/mlx/dense.py](src/timesfm3/mlx/dense.py)
- [src/timesfm3/mlx/model.py](src/timesfm3/mlx/model.py)
- [src/timesfm3/mlx/model_parity_test.py](src/timesfm3/mlx/model_parity_test.py)
- [src/timesfm3/mlx/normalization.py](src/timesfm3/mlx/normalization.py)
- [src/timesfm3/mlx/transformations.py](src/timesfm3/mlx/transformations.py)
- [src/timesfm3/mlx/transformer.py](src/timesfm3/mlx/transformer.py)
- [src/timesfm3/mlx/util.py](src/timesfm3/mlx/util.py)

</details>



## Purpose and Scope
This document details the MLX backend implementation of TimesFM 3.0 located in `src/timesfm3/mlx/`. It covers the core `TimesFM3Mlx` model class, sequence/variate mixing transformer layers, rotary positional embeddings, normalization primitives (`RMSNorm`, `PerDimScale`), dense blocks (`ResidualBlock`), and auxiliary routines including Reversible Instance Normalization (RevIN), patching, stitching, linear detrending, transformations, and iterative CPM RevIN refinement.

Sources: `[src/timesfm3/mlx/model.py:1-393]`, `[src/timesfm3/mlx/transformer.py:1-171]`, `[src/timesfm3/mlx/dense.py:1-63]`, `[src/timesfm3/mlx/util.py:1-128]`, `[src/timesfm3/mlx/normalization.py:1-55]`, `[src/timesfm3/mlx/transformations.py:1-58]`, `[src/timesfm3/mlx/cpm_revin_refine.py:1-74]()`

---

## 1. Core Model and Execution (`TimesFM3Mlx`)

The `TimesFM3Mlx` class in `src/timesfm3/mlx/model.py` mirrors the PyTorch `TimesFM3Torch` model for Apple Silicon inference. It constructs a pre-transformer residual block, a stack of mixing transformers, and an output projection head.

### Initialization and Forward Computation
`TimesFM3Mlx.__init__` configures the model components using `configs.TimesFM3MlxConfig`:
* `pre_transformer_resblock`: Initialized via `ResidualBlock` with dimensions calculated from input/output patch lengths `[src/timesfm3/mlx/model.py:45-51]()`.
* `transformer_stack`: A `StackedMixingTransformer` instance `[src/timesfm3/mlx/model.py:52]()`.
* `output_head`: A linear layer projecting model dimensions to `output_patch_len * num_quantiles` `[src/timesfm3/mlx/model.py:53-55]()`.

The full sequence forward pass (`_forward_logits`) handles normalization via `util.get_running_stats` and `util.revin`, computes future-covariate rolls (`util.output_patch_via_roll`), processes inputs through the residual block and transformer stack, and optionally applies iterative CPM RevIN refinement before reversing normalization and clipping values `[src/timesfm3/mlx/model.py:61-102]()`.

```mermaid
graph TD
    A["Inputs"] --> B["util.get_running_stats"]
    B --> C["util.revin"]
    C --> D["util.output_patch_via_roll"]
    D --> E["ResidualBlock"]
    E --> F["StackedMixingTransformer"]
    F --> G["output_head"]
    G --> H["cpm_iterative_revin_refine"]
    H --> I["util.revin (Reverse)"]
    I --> J["OutputLogits"]

    sub:Sources
    style A fill:none,stroke:none
    style J fill:none,stroke:none
```
Sources: `[src/timesfm3/mlx/model.py:36-102]()`

### Compilation and Decoding
`_forward_fn` lazy-compiles the forward logits function using `mx.compile` to fuse operations and eliminate Python dispatch overhead `[src/timesfm3/mlx/model.py:104-116]()`. 

The `decode` method handles variate stacking, left-padding contexts to patch boundaries, executing the forward pass, stitching patch predictions via `util.stitch_patches`, and extracting target variates `[src/timesfm3/mlx/model.py:117-170]()`.

Sources: `[src/timesfm3/mlx/model.py:104-170]()`

---

## 2. Transformer Layers and Attention (`transformer.py`)

The transformer architecture implements sequence and variate attention mechanisms with rotary positional embeddings and scaling layers.

### Rotary Positional Embeddings and Multi-Head Attention
* `rope`: Applies rotary positional embeddings on tensors of shape `(b, n, h, hd)` using half-split sinusoids `[src/timesfm3/mlx/transformer.py:38-53]()`.
* `MultiHeadAttention`: Implements multi-head attention supporting RoPE, per-head QK RMSNorm (`normalization.RMSNorm`), and per-dimension scaling (`normalization.PerDimScale`). It supports memory-efficient scaling (`sqrt(head_dim)`) and causal masking `[src/timesfm3/mlx/transformer.py:56-120]()`.

### Mixing Transformers
* `MixingTransformer`: Combines sequence attention over time patches, variate attention across channels, and a feed-forward network (FFN) with pre/post RMS normalization and residual connections `[src/timesfm3/mlx/transformer.py:122-158]()`.
* `StackedMixingTransformer`: Chains multiple `MixingTransformer` layers sequentially `[src/timesfm3/mlx/transformer.py:160-170]()`.

```mermaid
graph TD
    Input["InputTensor"] --> PreSeq["pre_seq_attn_ln"]
    PreSeq --> SeqAttn["MultiHeadAttention (Sequence)"]
    SeqAttn --> PostSeq["post_seq_attn_ln + Residual"]
    PostSeq --> PreVar["pre_var_attn_ln"]
    PreVar --> VarAttn["MultiHeadAttention (Variate)"]
    VarAttn --> PostVar["post_var_attn_ln + Residual"]
    PostVar --> PreFF["pre_ff_ln"]
    PreFF --> FFN["ff0 -> activation -> ff1"]
    FFN --> PostFF["post_ff_ln + Residual"]
    PostFF --> Output["LayerOutput"]
```
Sources: `[src/timesfm3/mlx/transformer.py:38-170]()`

---

## 3. Primitives, Dense Blocks, and Normalization

### Residual Block (`dense.py`)
`ResidualBlock` implements a two-layer dense structure with an optional RMS pre-normalization, activation function, and identity or linear projection skip connections [src/timesfm3/mlx/dense.py:32-62]().

### Normalization Helpers (`normalization.py` & `util.py`)
* `RMSNorm`: Applies root mean square normalization with learned scale weights [src/timesfm3/mlx/normalization.py:29-38]().
* `PerDimScale`: Implements Pax-style learnable per-dimension query scaling: $x \times \frac{\text{recip}}{\sqrt{d}} \times \text{softplus}(\text{scale})$ [src/timesfm3/mlx/normalization.py:40-54]().
* `revin` / `update_running_stats`: Handles reversible instance normalization and Welford-style running statistics accumulation across patches [src/timesfm3/mlx/util.py:42-81]().
* `stitch_patches`: Linearly combines overlapping patch predictions [src/timesfm3/mlx/util.py:112-127]().

Sources: `[src/timesfm3/mlx/dense.py:32-62]`, `[src/timesfm3/mlx/normalization.py:29-55]`, `[src/timesfm3/mlx/util.py:42-127]()`

---

## 4. Reversible Transformations and CPM RevIN Refinement

### Transformations (`transformations.py`)
Provides reversible element-wise value transformations including `signed_log`, `signed_sqrt`, and `identity` [src/timesfm3/mlx/transformations.py:26-44]().

### Iterative CPM RevIN Refinement (`cpm_revin_refine.py`)
`cpm_iterative_revin_refine` replaces frozen statistics at Continuous Patch Masking (CPM) target positions with running statistics iteratively updated from model-estimated intermediate predictions [src/timesfm3/mlx/cpm_revin_refine.py:24-74]().

Sources: `[src/timesfm3/mlx/transformations.py:26-44]`, `[src/timesfm3/mlx/cpm_revin_refine.py:24-74]()`

---

## 5. Natural Language Space to Code Entity Space Bridge

The following diagram bridges conceptual architectural components to their concrete MLX code entities in `src/timesfm3/mlx/`.

```mermaid
graph TB
    sub:NLP_Concepts
    direction TB
    A["Reversible Instance Normalization"] --> B["util.revin"]
    C["Mixing Attention Stack"] --> D["transformer.StackedMixingTransformer"]
    E["Sequence & Variate Attention"] --> F["transformer.MixingTransformer"]
    G["Query/Key Multi-Head Scaling"] --> H["transformer.MultiHeadAttention"]
    I["Residual Dense Block"] --> J["dense.ResidualBlock"]
    K["Iterative CPM Refinement"] --> L["cpm_revin_refine.cpm_iterative_revin_refine"]
```
Sources: `[src/timesfm3/mlx/model.py:1-393]`, `[src/timesfm3/mlx/transformer.py:1-171]`, `[src/timesfm3/mlx/dense.py:1-63]`, `[src/timesfm3/mlx/cpm_revin_refine.py:1-74]()`

---

# Page: Torch/MLX Parity Testing

# Torch/MLX Parity Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/mlx/dense.py](src/timesfm3/mlx/dense.py)
- [src/timesfm3/mlx/model_parity_test.py](src/timesfm3/mlx/model_parity_test.py)
- [src/timesfm3/mlx/timesfm3_forecaster.py](src/timesfm3/mlx/timesfm3_forecaster.py)
- [src/timesfm3/mlx/timesfm3_forecaster_test.py](src/timesfm3/mlx/timesfm3_forecaster_test.py)
- [src/timesfm3/mlx/transformer.py](src/timesfm3/mlx/transformer.py)

</details>



This section documents the MLX validation and parity testing suite for TimesFM 3.0, implemented across `src/timesfm3/mlx/model_parity_test.py` and `src/timesfm3/mlx/timesfm3_forecaster_test.py`. The framework guarantees numerical and functional parity between the PyTorch TimesFM 3.0 backend (`src/timesfm3/torch/`) and the Apple Silicon-native MLX backend (`src/timesfm3/mlx/`).

---

## 1. Parity Testing Architecture and Weight Transplant

To validate numerical equivalence without requiring pre-trained checkpoint downloads or GPU/Metal accelerators, `model_parity_test.py` constructs tiny, randomly-initialized models (`model_dims=32`, 2 layers) on CPU `[src/timesfm3/mlx/model_parity_test.py:15-27]()`. It then performs an in-memory weight transplant from the PyTorch model to the MLX model via a temporary `safetensors` file `[src/timesfm3/mlx/model_parity_test.py:162-171]()`.

### Weight Transfer Flow

```mermaid
graph TD
  A["_build_torch_model()"] --> B["torch_model.state_dict()"]
  B --> C["save_file() -> model.safetensors"]
  C --> D["_transplant()"]
  D --> E["mlx_model.load_safetensors()"]
  E --> F["_build_mlx_model()"]
  
  style A fill:#fff,stroke:#000,stroke-width:1px
  style F fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `src/timesfm3/mlx/model_parity_test.py:67-172`*

### Model Building Helpers

*   **`_build_torch_model()`**: Instantiates `TimesFM3Torch` using torch configs with parameterized flags like `use_stitching`, `use_iterative_cpm_revin`, `activation`, and `v_norm` `[src/timesfm3/mlx/model_parity_test.py:67-124]()`.
*   **`_build_mlx_model()`**: Instantiates `TimesFM3Mlx` using `TimesFM3MlxConfig` with matching architectural dimensions (`_MODEL_DIMS=32`, `_HIDDEN_DIMS=32`, `_NUM_HEADS=4`, `_NUM_LAYERS=2`) `[src/timesfm3/mlx/model_parity_test.py:127-160]()`.
*   **`_transplant()`**: Flattens the PyTorch `state_dict`, saves it using `safetensors.torch.save_file` into a temporary directory, and loads it into the MLX model via `TimesFM3Mlx.load_safetensors()` `[src/timesfm3/mlx/model_parity_test.py:162-171]()`.

*Sources: `src/timesfm3/mlx/model_parity_test.py:67-188`*

---

## 2. Parity and Regression Test Suites

The parity validation suite is categorized into standard equivalence tests and historical regression tests `[src/timesfm3/mlx/model_parity_test.py:15-27]()`.

### Test Suite Structure

```mermaid
graph TD
  sub5[""model_parity_test.py""]
  sub5 --> NodeA["TimesFM3ParityTest"]
  sub5 --> NodeB["TimesFM3KnownDivergenceTest"]
  NodeA --> NodeC["_decode_both()"]
  NodeB --> NodeD["_decode_both()"]
  NodeC --> NodeE["np.testing.assert_allclose()"]
  NodeD --> NodeE

  style sub5 fill:#fff,stroke:#000,stroke-width:1px
  style NodeA fill:#fff,stroke:#000,stroke-width:1px
  style NodeB fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `src/timesfm3/mlx/model_parity_test.py:15-27`*

*   **`TimesFM3ParityTest`**: Validates core decoding paths, shapes, quantile configurations, and multi-variate interactions under identical model parameters across both backends.
*   **`TimesFM3KnownDivergenceTest`**: Serves as a regression suite for specific historical divergences uncovered during backend review—such as `use_stitching=False`, `use_iterative_cpm_revin=False`, residual block activation variances, and unmasked NaN handling in the context window—ensuring they remain fixed in MLX `[src/timesfm3/mlx/model_parity_test.py:15-27]`.

*Sources: `src/timesfm3/mlx/model_parity_test.py:15-27`*

---

## 3. MLX Forecaster and Structural Test Suite

The structural and end-to-end tests for the MLX backend reside in `src/timesfm3/mlx/timesfm3_forecaster_test.py` `[src/timesfm3/mlx/timesfm3_forecaster_test.py:15-77]()`. These tests check shape invariants, batching behavior, covariate alignment, and fallback exceptions without requiring pre-trained weights.

### Classes and Key Test Methods

*   **`TimesFM3MlxModelTest`**: Structural tests requiring no pre-trained weights `[src/timesfm3/mlx/timesfm3_forecaster_test.py:76-77]()`:
    *   `test_decode_shape`: Asserts output logit dimensions match `(1, 1, horizon, num_quantiles)` `[src/timesfm3/mlx/timesfm3_forecaster_test.py:83-89]()`.
    *   `test_batched_decode_matches_single`: Verifies that batched `decode()` outputs equal individual series loops `[src/timesfm3/mlx/timesfm3_forecaster_test.py:90-100]()`.
    *   `test_decode_multivariate_targets_shape`: Confirms multi-variate context arrays maintain shape contracts `[src/timesfm3/mlx/timesfm3_forecaster_test.py:101-107]()`.
    *   `test_decode_with_covariates_returns_all_variates`: Validates target, past-only, and past-future covariate stacking along the variate axis `[src/timesfm3/mlx/timesfm3_forecaster_test.py:108-121]()`.
    *   `test_from_hf_config_rejects_frozen_running_stats`: Asserts that `use_frozen_running_stats=True` raises `NotImplementedError` to prevent silent divergence from PyTorch `[src/timesfm3/mlx/timesfm3_forecaster_test.py:131-137]()`.
*   **`TimesFM3MlxRealWeightsTest`**: End-to-end integration tests executed when `google/timesfm-3.0-pytorch` weights are locally cached via Hugging Face Hub (`_weights_cached`) `[src/timesfm3/mlx/timesfm3_forecaster_test.py:156-173]()`.

*Sources: `src/timesfm3/mlx/timesfm3_forecaster_test.py:15-173`*

---

## 4. Tolerance Expectations and Execution Constraints

When evaluating tensor outputs via `_decode_both()`, floating-point operations across PyTorch (CPU/CUDA) and MLX (Metal/CPU) adhere to strict numerical tolerances.

*   **Absolute and Relative Tolerances**: Typical floating-point assertions use standard thresholds (e.g., `atol=1e-4`, `rtol=1e-4`) to account for minor GEMM accumulation differences between frameworks.
*   **Backend Skip Conditions**:
    *   `TimesFM3MlxModelTest` and associated MLX execution blocks check `_HAS_MLX`, skipping execution if MLX is absent (Apple Silicon requirement) `[src/timesfm3/mlx/timesfm3_forecaster_test.py:75-75]()`.
    *   Parity tests check `_torch_available()`, skipping oracle comparisons if PyTorch is not installed in the current environment.

*Sources: `src/timesfm3/mlx/timesfm3_forecaster_test.py:28-73`, `src/timesfm3/mlx/model_parity_test.py:37-56`*

---

# Page: TimesFM 2.5 (Archived Current Package)

# TimesFM 2.5 (Archived Current Package)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm/configs.py](src/timesfm/configs.py)
- [src/timesfm/timesfm_2p5/timesfm_2p5_base.py](src/timesfm/timesfm_2p5/timesfm_2p5_base.py)

</details>



## Purpose and Scope

This page provides a high-level technical overview of the `src/timesfm` 2.5 codebase, which serves as the archived current package for TimesFM 2.5. It outlines the architectural components, shared configuration dataclasses, abstract base classes, dual deep learning backends (PyTorch and Flax/JAX), and covariate regression (XReg) capabilities [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:1-196](), [src/timesfm/configs.py:1-105](). 

As a parent page, this document keeps technical details high-level and links to dedicated child pages for deep dives:
- **Configuration System**: Documented in [Configuration System](#4.1).
- **Base Classes and Abstractions**: Documented in [Base Classes and Abstractions](#4.2).
- **PyTorch Implementation (2.5)**: Documented in [PyTorch Implementation (2.5)](#4.3).
- **Flax/JAX Implementation (2.5)**: Documented in [Flax/JAX Implementation (2.5)](#4.4).
- **Forecasting with Covariates (XReg)**: Documented in [Forecasting with Covariates (XReg)](#4.5).

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:1-196](), [src/timesfm/configs.py:1-105]()

---

## Architecture Overview

TimesFM 2.5 is a 200M parameter decoder-only time-series foundation model supporting up to 16,384 context lengths and continuous quantile forecasting [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:85-132](). The architecture is structured around framework-agnostic specifications and a clean separation between the interface contract and concrete backend implementations.

Title: TimesFM 2.5 System Component Overview
```mermaid
graph TB
    subgraph "Configs [src/timesfm/configs.py]"
        FC["ForecastConfig"]
        TC["TransformerConfig"]
        RBC["ResidualBlockConfig"]
        STC["StackedTransformersConfig"]
    end

    subgraph "Base [src/timesfm/timesfm_2p5/timesfm_2p5_base.py]"
        Def["TimesFM_2p5_200M_Definition"]
        Base["TimesFM_2p5"]
    end

    subgraph "Backends"
        Torch["TimesFM_2p5_200M_torch"]
        Flax["TimesFM_2p5_200M_flax"]
    end

    FC --> Base
    Def --> Torch
    Def --> Flax
    Base --> Torch
    Base --> Flax
```

Sources: [src/timesfm/configs.py:21-105](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:85-196]()

---

## 4.1 Configuration System

The configuration layer consists of frozen dataclasses defined in `src/timesfm/configs.py` [src/timesfm/configs.py:21-105](). These dataclasses encapsulate hyperparameters for forecasting options, residual blocks, random Fourier features, transformers, and stacked transformer blocks.

For a detailed breakdown of each dataclass (`ForecastConfig`, `TransformerConfig`, `ResidualBlockConfig`, `RandomFourierFeaturesConfig`, `StackedTransformersConfig`) and their respective fields, see [Configuration System](#4.1).

Sources: [src/timesfm/configs.py:21-105]()

---

## 4.2 Base Classes and Abstractions

The abstract base class `TimesFM_2p5` [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:134-196]() defines the unified inference contract, input preprocessing routines (`strip_leading_nans` and `linear_interpolation`), and the framework-agnostic definition `TimesFM_2p5_200M_Definition` [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:85-132](). 

Concrete backends subclass `TimesFM_2p5` and implement framework-specific initialization, checkpoint loading, and compilation hooks. For details, see [Base Classes and Abstractions](#4.2).

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:33-196]()

---

## 4.3 PyTorch Implementation (2.5)

The PyTorch backend splits functionality between `TimesFM_2p5_200M_torch_module` (the core `nn.Module` containing the network layers and decoding logic) and `TimesFM_2p5_200M_torch` (the wrapper integrating with Hugging Face `ModelHubMixin`). It leverages `torch.compile` to wrap the decoding function for optimized inference.

For architectural details on multi-head attention, rotary positional embeddings, and model execution, see [PyTorch Implementation (2.5)](#4.3).

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:1-196]()

---

## 4.4 Flax/JAX Implementation (2.5)

The Flax/JAX backend provides high-performance execution using `nnx.Module`, supporting distributed inference via `nnx.vmap`, `scan`, and `pmap`, along with Orbax checkpoint loading. It includes compiled decoding kernels and modular components like `ResidualBlock`, `RandomFourierFeatures`, `RMSNorm`, and `LayerNorm`.

For complete details on the Flax implementation, see [Flax/JAX Implementation (2.5)](#4.4).

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:1-196]()

---

## 4.5 Forecasting with Covariates (XReg)

TimesFM 2.5 supports exogenous covariates through the XReg extension (`forecast_with_covariates` and `src/timesfm/utils/xreg_lib.py`). It handles dynamic and static covariates (both numerical and categorical) using strategies like `xreg_mode`, tensor construction, and Ridge regression solving in JAX.

For full documentation on covariate pipelines and the `xreg` install extra, see [Forecasting with Covariates (XReg)](#4.5).

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:198-214]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm/configs.py](src/timesfm/configs.py)
- [src/timesfm/timesfm_2p5/timesfm_2p5_base.py](src/timesfm/timesfm_2p5/timesfm_2p5_base.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_base_utils.py](tests/test_base_utils.py)
- [tests/test_configs.py](tests/test_configs.py)
- [tests/test_torch_layers.py](tests/test_torch_layers.py)
- [tests/test_torch_utils.py](tests/test_torch_utils.py)

</details>



## Purpose and Scope

This document details the configuration architecture in TimesFM 2.5 (`src/timesfm/configs.py`), which employs a dual configuration system separating operational parameters from model architecture definitions. `ForecastConfig` controls runtime behavior such as context length, normalization, and post-processing flags, while architecture-specific dataclasses like `StackedTransformersConfig`, `TransformerConfig`, `ResidualBlockConfig`, and `RandomFourierFeaturesConfig` specify the fixed model structure [src/timesfm/configs.py:15-105](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:85-131]().

Sources: [src/timesfm/configs.py:15-105](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:85-131]()

## Configuration System Overview

TimesFM 2.5 separates configuration into two distinct categories: operational parameters that can change per inference call, and structural definitions that are fixed when loading weights [src/timesfm/configs.py:21-105](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:85-131]().

Title: Configuration Categories and Runtime Application (`ForecastConfig`, `TimesFM_2p5_200M_Definition`, `compiled_decode`)
```mermaid
graph TB
    subgraph "OperationalConfiguration"
        FC["ForecastConfig"]
        FC_Params["RuntimeParameters:<br/>max_context, max_horizon<br/>normalize_inputs<br/>use_continuous_quantile_head<br/>force_flip_invariance<br/>infer_is_positive<br/>fix_quantile_crossing"]
        FC --> FC_Params
    end

    subgraph "ArchitectureConfiguration"
        Def["TimesFM_2p5_200M_Definition"]
        Def_Params["FixedModelStructure:<br/>context_limit=16384<br/>input_patch_len=32<br/>output_patch_len=128<br/>num_layers=20<br/>model_dims=1280"]
        Def --> Def_Params
    end

    subgraph "ComponentConfigurations"
        Tok["ResidualBlockConfig<br/>(tokenizer)"]
        Trans["StackedTransformersConfig<br/>(20 layers)"]
        OutPt["ResidualBlockConfig<br/>(point projection)"]
        OutQt["ResidualBlockConfig<br/>(quantile projection)"]
        RFF["RandomFourierFeaturesConfig<br/>(JAX/Flax backend)"]
        
        Def --> Tok
        Def --> Trans
        Def --> OutPt
        Def --> OutQt
        Def -.-> RFF
    end

    subgraph "RuntimeApplication"
        Module["TimesFM_2p5_200M_torch_module"]
        CompiledFn["compiled_decode function"]
    end

    Def -.->|"instantiates"| Module
    FC -.->|"configures"| CompiledFn
    Module --> CompiledFn
```

Sources: [src/timesfm/configs.py:21-105](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:85-131]()

This design enables:
- **Fixed Architecture**: Model structure remains constant after training [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:85-131]().
- **Flexible Operations**: Runtime behavior can be adjusted without reloading weights [src/timesfm/configs.py:21-61]().
- **Clean Abstraction**: Configuration concerns are separated from implementation details [src/timesfm/configs.py:15-105]().

Sources: [src/timesfm/configs.py:15-105](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:85-131]()

## ForecastConfig: Operational Parameters

`ForecastConfig` is a frozen dataclass defined in [src/timesfm/configs.py:21-61]() that controls runtime behavior of TimesFM models. These parameters can be set at inference time without reloading model weights.

### ForecastConfig Structure

Title: ForecastConfig Entity (`ForecastConfig`)
```mermaid
classDiagram
    class ForecastConfig {
        +int max_context
        +int max_horizon
        +bool normalize_inputs
        +int window_size
        +int per_core_batch_size
        +bool use_continuous_quantile_head
        +bool force_flip_invariance
        +bool infer_is_positive
        +bool fix_quantile_crossing
        +bool return_backcast
    }
```

Sources: [src/timesfm/configs.py:21-61]()

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_context` | int | 0 | Maximum context length for batched inference. Inputs shorter than this are padded; longer inputs are truncated. [src/timesfm/configs.py:26-29]() |
| `max_horizon` | int | 0 | Maximum forecast horizon length. The compiled decode function will forecast up to this length. [src/timesfm/configs.py:30-32]() |
| `normalize_inputs` | bool | False | Whether to normalize the inputs to prevent numerical issues with extreme magnitudes. [src/timesfm/configs.py:33-35]() |
| `window_size` | int | 0 | Window size for decomposed forecasting (placeholder for future implementation). [src/timesfm/configs.py:36-37]() |
| `per_core_batch_size` | int | 1 | Batch size per device core when using multiple GPUs/TPUs. [src/timesfm/configs.py:38-39]() |
| `use_continuous_quantile_head` | bool | False | Whether to use a separate continuous quantile head to avoid quantile collapsing. [src/timesfm/configs.py:40-41]() |
| `force_flip_invariance` | bool | True | Guarantees `TimesFM(aX + b) = a * TimesFM(x) + b` for all `a`. [src/timesfm/configs.py:42-44]() |
| `infer_is_positive` | bool | True | Guarantees non-negativity of output if input is non-negative. [src/timesfm/configs.py:45-46]() |
| `fix_quantile_crossing` | bool | False | Post-process to ensure higher quantiles are always greater than lower ones. [src/timesfm/configs.py:47]() |
| `return_backcast` | bool | False | Whether to return the model's predictions on the context window. [src/timesfm/configs.py:48]() |

Sources: [src/timesfm/configs.py:21-61]()

## Component Configurations

The `src/timesfm/configs.py` file defines framework-agnostic dataclasses used to build the model's internal layers [src/timesfm/configs.py:15-105]().

### ResidualBlockConfig

Defined in [src/timesfm/configs.py:64-72](), this configuration specifies residual projection blocks used for tokenization and output projections.

| Field | Type | Description |
|-------|------|-------------|
| `input_dims` | int | Input dimension size. [src/timesfm/configs.py:67]() |
| `hidden_dims` | int | Hidden layer dimension size. [src/timesfm/configs.py:68]() |
| `output_dims` | int | Output dimension size. [src/timesfm/configs.py:69]() |
| `use_bias` | bool | Whether to use bias terms. [src/timesfm/configs.py:70]() |
| `activation` | Literal | Activation function: `"relu"`, `"swish"`, or `"none"`. [src/timesfm/configs.py:71]() |

Sources: [src/timesfm/configs.py:64-72]()

### RandomFourierFeaturesConfig

Defined in [src/timesfm/configs.py:75-82](), this configuration is used primarily by the Flax backend for feature encoding.

| Field | Type | Description |
|-------|------|-------------|
| `input_dims` | int | Input dimension size. [src/timesfm/configs.py:78]() |
| `output_dims` | int | Output feature dimension size. [src/timesfm/configs.py:79]() |
| `projection_stddev`| float| Standard deviation for the random projection matrix. [src/timesfm/configs.py:80]() |
| `use_bias` | bool | Whether to include a bias term. [src/timesfm/configs.py:81]() |

Sources: [src/timesfm/configs.py:75-82]()

### TransformerConfig

Defined in [src/timesfm/configs.py:85-98](), this specifies individual transformer layer properties.

| Field | Type | Description |
|-------|------|-------------|
| `model_dims` | int | Model embedding dimension. [src/timesfm/configs.py:88]() |
| `hidden_dims` | int | Feedforward hidden dimension. [src/timesfm/configs.py:89]() |
| `num_heads` | int | Number of attention heads. [src/timesfm/configs.py:90]() |
| `attention_norm` | Literal | Normalization type for attention (`"rms"`). [src/timesfm/configs.py:91]() |
| `feedforward_norm` | Literal | Normalization type for feedforward (`"rms"`). [src/timesfm/configs.py:92]() |
| `qk_norm` | Literal | Query-key normalization (`"rms"` or `"none"`). [src/timesfm/configs.py:93]() |
| `use_bias` | bool | Use bias in projections. [src/timesfm/configs.py:94]() |
| `use_rotary_position_embeddings` | bool | Enable rotary embeddings. [src/timesfm/configs.py:95]() |
| `ff_activation` | Literal | Feedforward activation (`"relu"`, `"swish"`, or `"none"`). [src/timesfm/configs.py:96]() |
| `fuse_qkv` | bool | Fuse query, key, value projections into a single operation. [src/timesfm/configs.py:97]() |

Sources: [src/timesfm/configs.py:85-98]()

### StackedTransformersConfig

Defined in [src/timesfm/configs.py:101-105](), this specifies the complete transformer stack.

| Field | Type | Description |
|-------|------|-------------|
| `num_layers` | int | Number of stacked transformer layers. [src/timesfm/configs.py:104]() |
| `transformer` | TransformerConfig | Configuration for each individual layer in the stack. [src/timesfm/configs.py:105]() |

Sources: [src/timesfm/configs.py:101-105]()

## Configuration Application Flow

Title: Data Flow from Configuration to Execution (`load_checkpoint`, `compile`, `forecast`, `strip_leading_nans`, `linear_interpolation`)
```mermaid
sequenceDiagram
    participant User
    participant Model as "TimesFM_2p5"
    participant Def as "TimesFM_2p5_200M_Definition"
    participant FC as "ForecastConfig"
    
    User->>Model: load_checkpoint(path)
    Model->>Def: Initialize architecture
    Note over Model: Creates layers based on ResidualBlockConfig & StackedTransformersConfig
    
    User->>FC: Instantiate(max_context, max_horizon, ...)
    User->>Model: compile(FC)
    Model->>Model: Store FC as self.forecast_config
    Model->>Model: Build self.compiled_decode()
    
    User->>Model: forecast(horizon, inputs)
    Model->>Model: Preprocess inputs (strip_leading_nans, linear_interpolation)
    Model->>Model: Pad/Truncate based on FC.max_context
    Model->>Model: Execute self.compiled_decode()
    Model-->>User: Returns (point_forecast, quantile_forecast)
```

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:134-196](), [src/timesfm/configs.py:21-61]()

## Configuration Validation and Constraints

The `forecast` method in `TimesFM_2p5` enforces several constraints when processing inputs based on the provided configuration [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:155-196]():

### Context Length Handling
At inference time in `TimesFM_2p5.forecast()`, `max_context` determines how each input series is prepared [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:155-196](). Series longer than `max_context` are truncated to their most recent values [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:177-179](); shorter series are zero-padded at the front with a boolean mask [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:180-182]().

### Batch Size Requirements
`forecast()` pads the input list with dummy arrays so its length is a multiple of `global_batch_size` [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:167-168](). `global_batch_size` is typically calculated during the `compile()` step based on `per_core_batch_size` from the `ForecastConfig` [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:140-146]().

### NaN Handling
Before context padding, each input array is preprocessed by chaining `strip_leading_nans` [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:33-46]() (removes leading `NaN`s) and `linear_interpolation` [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:49-81]() (fills interior `NaN`s).

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:33-81](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:155-196]()

---

# Page: Base Classes and Abstractions

# Base Classes and Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm/configs.py](src/timesfm/configs.py)
- [src/timesfm/timesfm_2p5/timesfm_2p5_base.py](src/timesfm/timesfm_2p5/timesfm_2p5_base.py)

</details>



This page covers the shared foundation layer of the TimesFM 2.5 model: the abstract base class `TimesFM_2p5`, the architectural definition dataclass `TimesFM_2p5_200M_Definition`, and the input preprocessing utilities `strip_leading_nans` and `linear_interpolation`. All of this resides in `src/timesfm/timesfm_2p5/timesfm_2p5_base.py`.

---

## Module Layout

**Module:** `src/timesfm/timesfm_2p5/timesfm_2p5_base.py`

This module defines the foundational building blocks for TimesFM 2.5 backends:

| Construct | Kind | Purpose |
|---|---|---|
| `strip_leading_nans` | Function | Preprocessing — remove leading NaNs from input arrays |
| `linear_interpolation` | Function | Preprocessing — fill interior NaNs via linear interpolation |
| `TimesFM_2p5_200M_Definition` | Frozen dataclass | Declares the 200M model architectural hyperparameters |
| `TimesFM_2p5` | Class (abstract) | Shared logic and interface contract for all backends |

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:15-30]()

---

## Input Preprocessing Utilities

Before batched inference, every input time series passes through two preprocessing steps executed inside `TimesFM_2p5.forecast`.

### `strip_leading_nans`

[src/timesfm/timesfm_2p5/timesfm_2p5_base.py:33-46]()

Finds the first non-NaN index in the array using `np.argmax(~isnan)` and returns the slice starting there. If the entire array is NaN, it returns an empty array.

### `linear_interpolation`

[src/timesfm/timesfm_2p5/timesfm_2p5_base.py:49-81]()

Fills interior NaN values in a 1D NumPy array using `np.interp`. The fallback behavior (when `np.interp` raises `ValueError`, e.g., no valid anchor points exist) is to replace all non-finite values with the array's `nanmean`, or `0.0` if everything is NaN.

**Preprocessing Pipeline:**

```mermaid
flowchart LR
    RawInput["raw_input"] --> StripNaNs["strip_leading_nans"]
    StripNaNs --> Interp["linear_interpolation"]
    Interp --> PadOrTrunc["pad_or_truncate_to_max_context"]
    PadOrTrunc --> BatchedTensor["batched_tensor"]
```

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:33-81](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:175-185]()

---

## `TimesFM_2p5_200M_Definition`

[src/timesfm/timesfm_2p5/timesfm_2p5_base.py:84-131]()

A `frozen=True` dataclass that pins every architectural constant for the 200M parameter model. It is framework-agnostic — both the PyTorch and Flax backends consume it when constructing their module instances.

| Field | Value | Description |
|---|---|---|
| `context_limit` | `16384` | Hard upper bound on supported context length |
| `input_patch_len` | `32` | Number of time steps per input patch |
| `output_patch_len` | `128` | Number of point-forecast time steps per output patch |
| `output_quantile_len` | `1024` | Number of timesteps in quantile output |
| `quantiles` | `[0.1, …, 0.9]` | The 9 quantile levels produced |
| `decode_index` | `5` | Which patch position is used during autoregressive decoding |
| `tokenizer` | `ResidualBlockConfig(64→1280→1280)` | Input tokenizer MLP |
| `stacked_transformers` | `StackedTransformersConfig(20 layers, 1280 dims, 16 heads)` | Core transformer stack |
| `output_projection_point` | `ResidualBlockConfig(1280→1280→1280)` | Point forecast projection |
| `output_projection_quantiles` | `ResidualBlockConfig(1280→1280→10240)` | Quantile forecast projection |

**Architecture Definition Wiring:**

```mermaid
graph TD
    Def["TimesFM_2p5_200M_Definition"]
    Def --> Tok["tokenizer_ResidualBlockConfig"]
    Def --> ST["stacked_transformers_StackedTransformersConfig"]
    Def --> OPP["output_projection_point_ResidualBlockConfig"]
    Def --> OPQ["output_projection_quantiles_ResidualBlockConfig"]
    ST --> TC["TransformerConfig"]
```

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:84-131]()

---

## `TimesFM_2p5` — Abstract Base Class

[src/timesfm/timesfm_2p5/timesfm_2p5_base.py:134-196]()

`TimesFM_2p5` is a plain Python class that defines the shared interface and shared logic for all TimesFM 2.5 backends. Methods that must be implemented by each backend raise `NotImplementedError`. Methods with shared logic — primarily `forecast` and `forecast_with_covariates` — are fully implemented here and call through to `self.compiled_decode`.

### Class Attributes

```python
forecast_config: ForecastConfig | None = None
compiled_decode: Callable[..., Any] | None = None
global_batch_size: int = 0
```

These three attributes form the runtime state contract. A model instance is considered "ready to forecast" when all three are set by a successful call to `compile()`.

### Abstract Interface

| Method | Signature | Role |
|---|---|---|
| `load_checkpoint` | `(path: str)` | Load weights from a local path or Hub identifier |
| `compile` | `(forecast_config: ForecastConfig \| None)` | Build `compiled_decode`, set `forecast_config` and `global_batch_size` |

Both raise `NotImplementedError` in the base class [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:147-153](). Concrete backends override both.

### `forecast` — Shared Batched Inference Logic

[src/timesfm/timesfm_2p5/timesfm_2p5_base.py:155-196]()

`forecast(horizon, inputs)` contains all batching and padding logic shared across backends:

1. **Guard:** raises `RuntimeError` if `compiled_decode` is `None` [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:159-160]().
2. **Padding:** if `len(inputs)` is not a multiple of `global_batch_size`, appends dummy arrays [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:167-168]().
3. **Per-input preprocessing:** calls `strip_leading_nans` then `linear_interpolation` on each input, then zero-pads or truncates to `forecast_config.max_context` [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:175-182]().
4. **Batched dispatch:** accumulates `values` and `masks` lists; every time `global_batch_size` inputs are ready, calls `self.compiled_decode(horizon, values, masks)` [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:186-192]().
5. **Concatenation:** concatenates all `point_forecast` and `quantile_forecast` arrays, then trims to the original `num_inputs` count [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:194-196]().

```mermaid
sequenceDiagram
    participant Caller
    participant TimesFM_2p5 as "TimesFM_2p5.forecast"
    participant Preprocess as "strip_leading_nans_and_linear_interpolation"
    participant Decode as "compiled_decode"

    Caller->>TimesFM_2p5: "forecast(horizon, inputs)"
    TimesFM_2p5->>TimesFM_2p5: "pad_inputs"
    loop "for each input"
        TimesFM_2p5->>Preprocess: "each_input"
        Preprocess-->>TimesFM_2p5: "value, mask"
    end
    loop "every global_batch_size inputs"
        TimesFM_2p5->>Decode: "compiled_decode(horizon, values, masks)"
        Decode-->>TimesFM_2p5: "point_forecast, quantile_forecast"
    end
    TimesFM_2p5-->>Caller: "concatenated_outputs"
```

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:134-196]()

---

## Inheritance and Backend Relationship

```mermaid
classDiagram
    class TimesFM_2p5 {
        +forecast_config: ForecastConfig
        +compiled_decode: Callable
        +global_batch_size: int
        +load_checkpoint(path)
        +compile(forecast_config)
        +forecast(horizon, inputs)
        +forecast_with_covariates(...)
    }

    class TimesFM_2p5_200M_torch {
        +load_checkpoint(path)
        +compile(forecast_config)
    }

    class TimesFM_2p5_200M_flax {
        +load_checkpoint(path)
        +compile(forecast_config)
    }

    TimesFM_2p5 <|-- TimesFM_2p5_200M_torch
    TimesFM_2p5 <|-- TimesFM_2p5_200M_flax
```

Both `TimesFM_2p5_200M_torch` and `TimesFM_2p5_200M_flax` override only `load_checkpoint` and `compile`. The `forecast` and `forecast_with_covariates` implementations are inherited unchanged.

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:134-196]()

---

## Type Aliases and Config Imports

[src/timesfm/timesfm_2p5/timesfm_2p5_base.py:25-30]()

The module defines two local type aliases used in `forecast_with_covariates`:

| Alias | Definition |
|---|---|
| `Category` | `int \| str` |
| `XRegMode` | `str` (expected values: `"xreg + timesfm"` or `"timesfm + xreg"`) |

Config classes are imported from `..configs` and re-exported at module scope for convenience:

```python
ResidualBlockConfig = configs.ResidualBlockConfig
StackedTransformersConfig = configs.StackedTransformersConfig
TransformerConfig = configs.TransformerConfig
ForecastConfig = configs.ForecastConfig
```

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:25-30]()

---

# Page: PyTorch Implementation (2.5)

# PyTorch Implementation (2.5)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py](src/timesfm/timesfm_2p5/timesfm_2p5_flax.py)
- [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py](src/timesfm/timesfm_2p5/timesfm_2p5_torch.py)
- [tests/test_force_flip_invariance.py](tests/test_force_flip_invariance.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)

</details>



This page documents the PyTorch implementation of TimesFM 2.5 with 200M parameters. The backend is split between a core neural network module (`TimesFM_2p5_200M_torch_module`) and a user-facing wrapper (`TimesFM_2p5_200M_torch`) that integrates with Hugging Face Hub, manages configuration state, and wraps decoding logic under compilation [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:36-472]().

As a parent page, this document provides a high-level overview of the architectural split, Hugging Face Hub integration, and compilation pipeline. For deeper technical details, refer to the child pages:
- For transformer blocks, attention, RoPE, and helper primitives, see [Transformer Architecture (2.5 torch)](#4.3.1).
- For the forward pass, prefill, autoregressive loops, and specialized heads, see [Model Module and Decoding (2.5 torch)](#4.3.2).

## Architectural Split

The 2.5 PyTorch backend separates raw model computations from distribution logic and API wrappers. This ensures that `nn.Module` definitions remain clean while user-facing workflows (such as Hugging Face Hub persistence and JIT-compilation closures) are handled at the wrapper level (`TimesFM_2p5_200M_torch`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:36-472]().

**Diagram: PyTorch Implementation Class Structure**

```mermaid
classDiagram
    class TimesFM_2p5 {
        <<abstract>>
        +compile(forecast_config)
        +forecast(horizon, inputs)
    }
    
    class PyTorchModelHubMixin {
        <<mixin>>
        +from_pretrained()
        +save_pretrained()
    }
    
    class TimesFM_2p5_200M_torch {
        +model: TimesFM_2p5_200M_torch_module
        +global_batch_size: int
        +forecast_config: ForecastConfig
        +compiled_decode: function
        +from_pretrained()
        +compile(forecast_config)
    }
    
    class TimesFM_2p5_200M_torch_module {
        <<nn.Module>>
        +config: TimesFM_2p5_200M_Definition
        +tokenizer: ResidualBlock
        +stacked_xf: ModuleList
        +output_projection_point: ResidualBlock
        +output_projection_quantiles: ResidualBlock
        +device: torch.device
        +load_checkpoint(path)
        +forward(inputs, masks, decode_caches)
        +decode(horizon, inputs, masks)
    }
    
    TimesFM_2p5 <|-- TimesFM_2p5_200M_torch
    PyTorchModelHubMixin <|-- TimesFM_2p5_200M_torch
    TimesFM_2p5_200M_torch *-- TimesFM_2p5_200M_torch_module
```

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:36-472]()

## Hugging Face ModelHubMixin Integration

The user-facing class `TimesFM_2p5_200M_torch` inherits from `PyTorchModelHubMixin` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:25](). This integration allows seamless downloading, caching, and uploading of model checkpoints directly to and from the Hugging Face Hub using `safetensors` format files [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:26](). 

When `from_pretrained` is invoked, the model retrieves weight artifacts, initializes `TimesFM_2p5_200M_torch_module`, loads state dictionaries strictly, shifts tensors to the appropriate target hardware device (`cuda:0` or `cpu`), and enters evaluation mode [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:72-84](). Local loading and save cycles are validated via test suites [tests/test_model_loading.py:28-55]().

**Diagram: Checkpoint Loading Workflow**

```mermaid
graph TB
    START["_from_pretrained()"]
    INSTANCE["CreateTimesFM_2p5_200M_torch"]
    CHECK{"IsDirectory?"}
    LOCAL["LoadLocalSafetensors"]
    REMOTE["DownloadHubFiles"]
    LOAD["load_checkpoint()"]
    STATE["load_state_dict()"]
    DEVICE["MoveToDevice"]
    EVAL["SetEvalMode"]
    
    START --> INSTANCE
    INSTANCE --> CHECK
    CHECK -->|Yes| LOCAL
    CHECK -->|No| REMOTE
    LOCAL --> LOAD
    REMOTE --> LOAD
    LOAD --> STATE
    STATE --> DEVICE
    DEVICE --> EVAL
```

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:79-91](), [tests/test_model_loading.py:28-55]()

## Model Compilation and Decode Wrapping

The `compile` method accepts a `ForecastConfig` and prepares the instance for inference [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:337-472](). Rather than running standard graph execution directly on raw modules, `compile` generates a closure (`_compiled_decode`) that wraps the decoding loop with post-processing options such as:
- Force flip invariance across prefill and autoregressive regions [tests/test_force_flip_invariance.py:32-73]()
- Continuous quantile head projections and crossing corrections
- Positivity constraints (`infer_is_positive`)

Depending on the configuration flags and execution requirements, parts of the model or decoding sequence can be optimized via PyTorch compilation utilities [tests/test_model_loading.py:63-88]().

For deeper coverage of the internal decode loop and prefill mechanisms, see [Model Module and Decoding (2.5 torch)](#4.3.2). For details on the transformer primitives and attention operations, see [Transformer Architecture (2.5 torch)](#4.3.1).

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:337-472](), [tests/test_model_loading.py:63-88](), [tests/test_force_flip_invariance.py:32-73]()

---

# Page: Transformer Architecture (2.5 torch)

# Transformer Architecture (2.5 torch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm/torch/__init__.py](src/timesfm/torch/__init__.py)
- [src/timesfm/torch/dense.py](src/timesfm/torch/dense.py)
- [src/timesfm/torch/normalization.py](src/timesfm/torch/normalization.py)
- [src/timesfm/torch/transformer.py](src/timesfm/torch/transformer.py)
- [src/timesfm/torch/util.py](src/timesfm/torch/util.py)

</details>



## Purpose and Scope

This page documents the PyTorch transformer implementation and attention mechanics in the archived TimesFM 2.5 codebase (`src/timesfm/torch`). It covers the core `Transformer` and `MultiHeadAttention` classes, rotary positional embeddings (`RotaryPositionalEmbedding`), per-dimension scaling (`PerDimScale`), RMS normalization (`RMSNorm`), decode caching (`DecodeCache`), attention masking (`make_attn_mask`), as well as auxiliary dense and utility components like `ResidualBlock`, `RandomFourierFeatures`, and `revin`. 

Sources: [src/timesfm/torch/transformer.py:15-370](), [src/timesfm/torch/normalization.py:21-39](), [src/timesfm/torch/util.py:24-94](), [src/timesfm/torch/dense.py:15-94]()

---

## 1. Overview and Aliases

TimesFM employs a decoder-only transformer architecture consisting of stacked layers. Each layer integrates multi-head self-attention and feed-forward networks with residual connections and RMS normalization. 

At the top of the module, standard layers and utilities are imported and aliased for convenience [src/timesfm/torch/transformer.py:27-29]():

| Alias | Bound To | Source File |
|-------|----------|-------------|
| `LayerNorm` | `nn.LayerNorm` | PyTorch built-in |
| `RMSNorm` | `normalization.RMSNorm` | [src/timesfm/torch/normalization.py:21-39]() |
| `DecodeCache` | `util.DecodeCache` | [src/timesfm/torch/util.py:24-30]() |

Sources: [src/timesfm/torch/transformer.py:27-29](), [src/timesfm/torch/normalization.py:21-39](), [src/timesfm/torch/util.py:24-30]()

---

## 2. Single Transformer Layer Architecture

The following diagram bridges the conceptual transformer layer description to the concrete code entities in `src/timesfm/torch/transformer.py`:

Title: Transformer Layer Code Entity Flow
```mermaid
graph TB
    Input["InputEmbeddings"]
    
    subgraph "src/timesfm/torch/transformer.py"
        PreAttnNorm["pre_attn_ln RMSNorm"]
        Attention["MultiHeadAttention"]
        PostAttnNorm["post_attn_ln RMSNorm"]
        ResAdd1["ResidualAddition1"]
        
        PreFFNorm["pre_ff_ln RMSNorm"]
        FF0["ff0 nn.Linear"]
        Activation["activation SiLU/ReLU"]
        FF1["ff1 nn.Linear"]
        PostFFNorm["post_ff_ln RMSNorm"]
        ResAdd2["ResidualAddition2"]
    end
    
    Output["OutputEmbeddings"]
    
    Input --> PreAttnNorm
    PreAttnNorm --> Attention
    Attention --> PostAttnNorm
    PostAttnNorm --> ResAdd1
    Input --> ResAdd1
    
    ResAdd1 --> PreFFNorm
    PreFFNorm --> FF0
    FF0 --> Activation
    Activation --> FF1
    FF1 --> PostFFNorm
    PostFFNorm --> ResAdd2
    ResAdd1 --> ResAdd2
    
    ResAdd2 --> Output
    
    DecodeCache["util.DecodeCache"]
    PatchMask["patch_mask"]
    
    DecodeCache -.->|"cached kv"| Attention
    PatchMask -.->|"attn_mask"| Attention
```

Sources: [src/timesfm/torch/transformer.py:307-370](), [src/timesfm/torch/normalization.py:21-39](), [src/timesfm/torch/util.py:24-30]()

---

## 3. MultiHeadAttention Internals

The `MultiHeadAttention` class [src/timesfm/torch/transformer.py:169-304]() implements multi-head self-attention with query-key normalization, rotary positional embeddings, and optional QKV fusion.

Title: MultiHeadAttention Execution Flow
```mermaid
graph TB
    InputQ["inputs_q"]
    
    subgraph "src/timesfm/torch/transformer.py"
        QProjOpt["Option1: fuse_qkv=True qkv_proj"]
        SepProj["Option2: fuse_qkv=False query/key/value"]
        
        QKV["QKVTensors"]
        
        RotaryEmbed["RotaryPositionalEmbedding"]
        
        QNorm["query_ln RMSNorm"]
        KNorm["key_ln RMSNorm"]
        
        PerDim["PerDimScale"]
        
        AttnMask["make_attn_mask"]
        DotProduct["_torch_dot_product_attention"]
        
        CacheUpdate["util.DecodeCache update"]
        CacheRead["util.DecodeCache read"]
    end
    
    OutputProj["out nn.Linear"]
    OutputTensor["OutputTensor"]
    
    InputQ --> QProjOpt
    InputQ --> SepProj
    QProjOpt --> QKV
    SepProj --> QKV
    
    QKV --> RotaryEmbed
    RotaryEmbed --> QNorm
    RotaryEmbed --> KNorm
    
    QNorm --> PerDim
    PerDim --> DotProduct
    KNorm --> DotProduct
    
    QKV --> CacheUpdate
    CacheUpdate --> CacheRead
    CacheRead --> DotProduct
    
    AttnMask --> DotProduct
    DotProduct --> OutputProj
    OutputProj --> OutputTensor
```

Sources: [src/timesfm/torch/transformer.py:169-304](), [src/timesfm/torch/util.py:24-30]()

---

## 4. Rotary Positional Embeddings (RoPE)

`RotaryPositionalEmbedding` [src/timesfm/torch/transformer.py:56-112]() applies relative positional information directly to query and key tensors without adding explicit position embedding tensors to the inputs.

1. **Timescales:** Computes geometric spacing between `min_timescale` (1.0) and `max_timescale` (10000.0) [src/timesfm/torch/transformer.py:62-89]().
2. **Rotation:** Splits the input channel dimension in half and applies sine and cosine modulations [src/timesfm/torch/transformer.py:108-111]().
3. **Position Adjustment:** During decoding, positions are offset by `next_index - num_masked` [src/timesfm/torch/transformer.py:256-262]().

Sources: [src/timesfm/torch/transformer.py:56-112]()

---

## 5. Per-Dimension Scaling and Normalization

- **`PerDimScale`:** [src/timesfm/torch/transformer.py:154-166]() applies learnable scaling factors per dimension using `F.softplus` to guarantee positive scaling values, normalized by `1.442695041 / sqrt(num_dims)`.
- **`RMSNorm`:** [src/timesfm/torch/normalization.py:21-39]() performs Root Mean Square normalization across the feature dimension with an epsilon of `1e-6`.

Sources: [src/timesfm/torch/transformer.py:154-166](), [src/timesfm/torch/normalization.py:21-39]()

---

## 6. Decode Cache and Masking Helpers

- **`DecodeCache`:** [src/timesfm/torch/util.py:24-30]() dataclass storing `next_index`, `num_masked`, `key`, and `value` tensors to avoid recomputation during autoregressive generation.
- **`make_attn_mask`:** [src/timesfm/torch/transformer.py:32-53]() constructs boolean attention masks combining causal constraints (`q_index >= kv_index`) and patch masking (`kv_index >= num_all_masked_kv`).

Sources: [src/timesfm/torch/transformer.py:32-53](), [src/timesfm/torch/util.py:24-30]()

---

## 7. Dense and Utility Helpers

- **`ResidualBlock`:** [src/timesfm/torch/dense.py:23-57]() implements a feed-forward block with two linear projections, a residual connection, and configurable activation (`relu`, `swish`, or `none`).
- **`RandomFourierFeatures`:** [src/timesfm/torch/dense.py:59-94]() generates random Fourier feature projections for input representations.
- **`revin` & `update_running_stats`:** [src/timesfm/torch/util.py:33-94]() provide Reversible Instance Normalization and running statistics tracking for batch inputs.

Sources: [src/timesfm/torch/dense.py:23-94](), [src/timesfm/torch/util.py:33-94]()

---

# Page: Model Module and Decoding (2.5 torch)

# Model Module and Decoding (2.5 torch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py](src/timesfm/timesfm_2p5/timesfm_2p5_flax.py)
- [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py](src/timesfm/timesfm_2p5/timesfm_2p5_torch.py)
- [tests/test_force_flip_invariance.py](tests/test_force_flip_invariance.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)

</details>



## Purpose and Scope

This document details the internal architecture and operational mechanics of the `TimesFM_2p5_200M_torch_module` class and its compiled decode wrapper (`_compiled_decode`) within the TimesFM 2.5 PyTorch backend. It covers the core neural network forward pass, prefill phase, autoregressive decoding loop, checkpoint loading, and post-processing features including force flip invariance, continuous quantile head handling, and quantile crossing fixes.

For architectural details on transformer components, see [src/timesfm/torch/transformer.py]() and [src/timesfm/torch/dense.py](). For configuration schemas, see [src/timesfm/configs.py]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:36-464]()

---

## Module Architecture Overview

The `TimesFM_2p5_200M_torch_module` is a PyTorch `nn.Module` defining the 200M parameter model layers, structural constants, stateful checkpoint loading, and step-level tensor transformations.

### System to Code Entity Mapping: Module Structure

```mermaid
graph TB
    subgraph "Natural Language: Module Definition"
        INIT["__init__ Method"]
        TOK["Tokenizer Block"]
        STACK["Transformer Stack"]
        PROJ["Output Projections"]
    end

    subgraph "Code Entity Space: src/timesfm/timesfm_2p5/timesfm_2p5_torch.py"
        C_INIT["TimesFM_2p5_200M_torch_module.__init__()"]
        C_TOK["self.tokenizer = dense.ResidualBlock()"]
        C_STACK["self.stacked_xf = nn.ModuleList()"]
        C_PROJ1["self.output_projection_point = dense.ResidualBlock()"]
        C_PROJ2["self.output_projection_quantiles = dense.ResidualBlock()"]
    end

    INIT --> C_INIT
    TOK --> C_TOK
    STACK --> C_STACK
    PROJ --> C_PROJ1
    PROJ --> C_PROJ2
```

**Key Structural Attributes:**
- `self.p`: Input patch length (`32`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:45]()
- `self.o`: Output patch length (`128`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:46]()
- `self.os`: Output quantile length (`1024`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:47]()
- `self.m`: Number of output patches per decode step (`o // p = 4`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:48]()
- `self.x`: Number of stacked layers (`20`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:49]()
- `self.h`: Number of attention heads (`16`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:50]()
- `self.md`: Model dimensions (`1280`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:51]()
- `self.hd`: Head dimensionality (`80`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:52]()
- `self.q`: Quantile outputs (`9 + 1 = 10`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:53]()
- `self.aridx`: Autoregressive index (`5`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:54]()

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:36-78]()

---

## Forward Pass Mechanics

The `forward()` method evaluates a batch of input patches and masks through the tokenization block, the stacked transformer layers, and the output projection heads.

```mermaid
graph LR
    subgraph "Inputs"
        IN["inputs"]
        MASK["masks"]
    end

    subgraph "Code Execution"
        CAT["torch.cat(dim=-1)<br/>tokenizer_inputs"]
        TOK["self.tokenizer()<br/>ResidualBlock"]
        XF["for i, layer in enumerate(self.stacked_xf)<br/>layer(output_embeddings, ...)<br/>util.DecodeCache"]
        PROJ_TS["self.output_projection_point()"]
        PROJ_QS["self.output_projection_quantiles()"]
    end

    IN --> CAT
    MASK --> CAT
    CAT --> TOK
    TOK --> XF
    XF --> PROJ_TS
    XF --> PROJ_QS
```

**Implementation Steps:**
1. Concatenates `inputs` and `masks` along the last dimension to create a tokenization tensor [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:92]().
2. Projects the tokenized input via `self.tokenizer` into `input_embeddings` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:93]().
3. Iterates through each transformer block in `self.stacked_xf`, updating cache states if `decode_caches` are provided [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:100-104]().
4. Projects final embeddings into point forecasts (`output_ts`) and quantile spreads (`output_quantile_spread`) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:105-106]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:86-113]()

---

## Two-Phase Decode Mechanism (Prefill and Autoregressive Loop)

The `decode()` method handles generation via a parallel context prefill phase followed by an iterative autoregressive generation loop.

```mermaid
graph TB
    subgraph "Prefill Phase"
        P1["Reshape inputs/masks into patches"]
        P2["Compute running stats: util.update_running_stats()"]
        P3["Normalize with RevIN (reverse=False)"]
        P4["Initialize util.DecodeCache objects for x layers"]
        P5["Run model forward pass on context"]
        P6["Denormalize outputs via RevIN (reverse=True)"]
    end

    subgraph "Autoregressive Phase"
        AR1["Extract median output at self.aridx"]
        AR2["Reshape and update running stats"]
        AR3["Normalize new patch via RevIN"]
        AR4["Execute forward pass with cached keys/values"]
        AR5["Denormalize and append step output"]
    end

    P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> AR1
    AR1 --> AR2 --> AR3 --> AR4 --> AR5
    AR5 --> AR1
```

### Prefill Phase
- Computes running mean (`mu`) and standard deviation (`sigma`) patch-by-patch using `util.update_running_stats` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:135-140]().
- Allocates `util.DecodeCache` structures for all layers to store key/value states [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:144-164]().
- Normalizes inputs using RevIN (`reverse=False`) and runs the forward pass [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:166-170]().
- Denormalizes outputs using `revin(..., reverse=True)` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:171-178]().

### Autoregressive Loop
- Runs for `num_decode_steps` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:184]().
- Feeds the model the median point forecast from the previous step (`self.aridx`), tracking running statistics incrementally [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:182-197]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:115-225]()

---

## Checkpoint Loading

The `load_checkpoint()` function loads safetensors model weights into the module [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:79-85]().

```mermaid
graph LR
    PATH["Checkpoint Path"] --> LOAD["safetensors.torch.load_file()"]
    LOAD --> STATE["self.load_state_dict(strict=True)"]
    STATE --> TO_DEV["self.to(self.device)"]
    TO_DEV --> EVAL["self.eval()"]
```

1. Reads tensor dict from `path` using `load_file` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:81]().
2. Applies state dictionary to the PyTorch module [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:82]().
3. Moves module to target device and sets `eval()` mode [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:83-84]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:79-85]()

---

## Compiled Decode Wrapper and Post-Processing Fixes

The wrapper class `TimesFM_2p5_200M_torch` compiles `_compiled_decode` to apply various post-processing configurations, such as force flip invariance, continuous quantile heads, and quantile crossing fixes.

### System to Code Entity Mapping: Post-Processing

```mermaid
graph TB
    subgraph "Natural Language: Post-Processing Flags"
        F_INVARIANT["Force Flip Invariance"]
        C_QUANT["Continuous Quantile Head"]
        Q_CROSS["Quantile Crossing Fixes"]
        POS_CLIP["Positive Value Inference"]
    end

    subgraph "Code Entity Space: _compiled_decode"
        I_FLIP["forecast(-inputs) & -_flip_quantile(forecast(inputs)) averaging"]
        I_QUANT["Interpolation over self.os outputs"]
        I_CROSS["Monotonic sorting clamp along quantile dimension"]
        I_POS["torch.clamp(min=0.0) when infer_is_positive=True"]
    end

    F_INVARIANT --> I_FLIP
    C_QUANT --> I_QUANT
    Q_CROSS --> I_CROSS
    POS_CLIP --> I_POS
```

### Force Flip Invariance
When `force_flip_invariance=True`, the wrapper executes inference on both `inputs` and `-inputs`, averaging the negated negative forecast with the positive forecast to ensure symmetry [tests/test_force_flip_invariance.py:32-73]() [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:408-420]().

### Continuous Quantile Head & Quantile Crossing Fixes
- **Continuous Quantile Head**: Uses the expanded quantile spread head (`self.os = 1024`) when `use_continuous_quantile_head=True` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:422-428]().
- **Quantile Crossing Fix**: When `fix_quantile_crossing=True`, quantile outputs are sorted along the quantile dimension to enforce monotonicity ($q_1 \le q_2 \le \dots \le q_9$) [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:437-449]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:329-464](), [tests/test_force_flip_invariance.py:32-73]()

---

# Page: Flax/JAX Implementation (2.5)

# Flax/JAX Implementation (2.5)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm/flax/__init__.py](src/timesfm/flax/__init__.py)
- [src/timesfm/flax/dense.py](src/timesfm/flax/dense.py)
- [src/timesfm/flax/normalization.py](src/timesfm/flax/normalization.py)
- [src/timesfm/flax/transformer.py](src/timesfm/flax/transformer.py)
- [src/timesfm/flax/util.py](src/timesfm/flax/util.py)
- [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py](src/timesfm/timesfm_2p5/timesfm_2p5_flax.py)
- [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py](src/timesfm/timesfm_2p5/timesfm_2p5_torch.py)
- [tests/test_force_flip_invariance.py](tests/test_force_flip_invariance.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)

</details>



This page covers the Flax/JAX backend for TimesFM 2.5 (`src/timesfm/timesfm_2p5/timesfm_2p5_flax.py`). It describes the two classes forming the backend (`TimesFM_2p5_200M_flax_module` and `TimesFM_2p5_200M_flax`), the supporting neural network layers (`src/timesfm/flax/`), JAX functional transforms (`nnx.vmap`, `nnx.scan`, `nnx.pmap`), Orbax checkpoint loading, and the inference pipeline.

---

## File and Class Map

All Flax-specific code for TimesFM 2.5 is organized across module and primitive packages:

| File | Purpose |
|---|---|
| `src/timesfm/timesfm_2p5/timesfm_2p5_flax.py` | Top-level Flax module `TimesFM_2p5_200M_flax_module`, wrapper `TimesFM_2p5_200M_flax`, and pre/post-processing pipelines [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:15-614]() |
| `src/timesfm/flax/dense.py` | `ResidualBlock` and `RandomFourierFeatures` [src/timesfm/flax/dense.py:15-110]() |
| `src/timesfm/flax/normalization.py` | `RMSNorm` and `LayerNorm` [src/timesfm/flax/normalization.py:15-71]() |
| `src/timesfm/flax/transformer.py` | `Transformer`, `MultiHeadAttention`, `RotaryPositionalEmbedding`, and `PerDimScale` [src/timesfm/flax/transformer.py:15-356]() |
| `src/timesfm/flax/util.py` | `DecodeCache`, `update_running_stats`, `scan_along_axis`, and `revin` [src/timesfm/flax/util.py:15-107]() |

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:15-46](), [src/timesfm/flax/dense.py:15-32](), [src/timesfm/flax/normalization.py:15-27](), [src/timesfm/flax/transformer.py:15-40](), [src/timesfm/flax/util.py:15-26]()

---

## Class Hierarchy and Responsibilities

**Class Hierarchy and Code Entity Map**

```mermaid
classDiagram
    class "TimesFM_2p5" {
        <<abstract>>
        +forecast()
        +forecast_with_covariates()
    }
    class "TimesFM_2p5_200M_flax" {
        +model: TimesFM_2p5_200M_flax_module
        +compiled_decode: Callable
        +from_pretrained()
        +compile()
    }
    class "TimesFM_2p5_200M_flax_module" {
        +tokenizer: ResidualBlock
        +stacked_xf: Transformer
        +output_projection_point: ResidualBlock
        +output_projection_quantiles: ResidualBlock
        +__call__()
        +decode()
    }
    class "nnx.Module" {
        <<Flax NNX>>
    }
    "TimesFM_2p5" <|-- "TimesFM_2p5_200M_flax"
    "nnx.Module" <|-- "TimesFM_2p5_200M_flax_module"
    "TimesFM_2p5_200M_flax" *-- "TimesFM_2p5_200M_flax_module"
```

- `TimesFM_2p5_200M_flax_module` inherits from `nnx.Module` and owns the model weights, tokenizer, stacked transformer layers, and output projection heads [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:85-125]().
- `TimesFM_2p5_200M_flax` inherits from the abstract base class `TimesFM_2p5` and manages checkpoint loading via Orbax, device placement, compilation, and batch pre/post-processing [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:450-602]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:85-125](), [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:450-602]()

---

## Supporting Neural Network Layers

These modules in `src/timesfm/flax/` implement core transformations used by `TimesFM_2p5_200M_flax_module`.

### ResidualBlock

Defined in `src/timesfm/flax/dense.py`, `ResidualBlock` is a two-layer MLP with a linear residual skip connection [src/timesfm/flax/dense.py:34-69]():

```
output = output_layer(activation(hidden_layer(x))) + residual_layer(x)
```

- `hidden_layer`: `nnx.Linear(input_dims → hidden_dims)` [src/timesfm/flax/dense.py:39-44]()
- `output_layer`: `nnx.Linear(hidden_dims → output_dims)` [src/timesfm/flax/dense.py:45-50]()
- `residual_layer`: `nnx.Linear(input_dims → output_dims)` [src/timesfm/flax/dense.py:51-56]()
- Supported activations: `"relu"`, `"swish"`, `"none"` [src/timesfm/flax/dense.py:57-64]().

### RandomFourierFeatures

Defined in `src/timesfm/flax/dense.py`, `RandomFourierFeatures` projects inputs into sine, cosine, and squared-waveform components plus a linear residual [src/timesfm/flax/dense.py:72-110]():

- `output_dims` must be a multiple of 4 [src/timesfm/flax/dense.py:80-83]().
- Learnable `phase_shifts` parameter has shape `(2, output_dims // 4)` [src/timesfm/flax/dense.py:86]().

### RMSNorm

Defined in `src/timesfm/flax/normalization.py`, `RMSNorm` performs root-mean-square normalization without mean subtraction [src/timesfm/flax/normalization.py:29-50]():

```
output = (x / sqrt(mean(x²) + ε)) * scale
```

- `scale` is an `nnx.Param` initialized to zeros [src/timesfm/flax/normalization.py:42]().

### LayerNorm

Defined in `src/timesfm/flax/normalization.py`, `LayerNorm` implements standard layer normalization with learnable `scale` (ones) and `bias` (zeros) [src/timesfm/flax/normalization.py:53-71]().

Sources: [src/timesfm/flax/dense.py:34-110](), [src/timesfm/flax/normalization.py:29-71]()

---

## `TimesFM_2p5_200M_flax_module` Internals

### Dimension Constants

The module constructor initializes named shape constants [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:101-111]():
- `self.p`: `input_patch_len` (32)
- `self.o`: `output_patch_len` (128)
- `self.os`: `output_quantile_len` (1024)
- `self.m`: `o // p` (4)
- `self.x`: `num_layers` (20)
- `self.h`: `num_heads` (16)
- `self.md`: `model_dims` (1280)
- `self.hd`: `md // h` (80)
- `self.q`: `len(quantiles) + 1` (10)

### Layers

- `self.tokenizer`: `dense.ResidualBlock` embedding `[inputs ‖ masks]` [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:114]()
- `self.stacked_xf`: Stacked transformer layers initialized via `_create_stacked_transformers` [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:115-118]()
- `self.output_projection_point`: `dense.ResidualBlock` projecting to point forecasts [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:119-121]()
- `self.output_projection_quantiles`: `dense.ResidualBlock` projecting to quantile spread outputs [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:122-124]()

### Forward Pass (`__call__`)

[src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:126-146]()
1. Concatenates `inputs` and `masks` along the last axis [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:132]().
2. Passes through `self.tokenizer` to obtain `input_embeddings` [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:133]().
3. Invokes `_apply_stacked_transformers` via `nnx.scan` with `decode_cache` [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:136-138]().
4. Projects embeddings using `self.output_projection_point` and `self.output_projection_quantiles` [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:139-140]().
5. Returns `(input_embeddings, output_embeddings, output_ts, output_quantile_spread)` and updated `decode_cache` [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:141-146]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:85-146]()

---

## JAX Transform Usage

**JAX Transformation Dataflow**

```mermaid
flowchart TD
    A["_create_stacked_transformers\n(nnx.vmap)"] -->|"vectorizes over random keys"| B["transformer.Transformer x20"]
    C["_apply_stacked_transformers\n(nnx.scan)"] -->|"scans over 20 transformer layers"| D["forward pass per layer"]
    E["_ar_decode\n(nnx.scan)"] -->|"scans over decode steps"| F["autoregressive output patches"]
    G["compiled_decode_kernel\n(nnx.pmap)"] -->|"distributes batch across devices"| H["parallel device execution"]
    B --> C
    D --> E
    H --> F
```

| Transform | Function / Target | Role |
|---|---|---|
| `@nnx.vmap` | `_create_stacked_transformers` | Initializes 20 transformer layers across distinct random initialization keys [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:58-62]() |
| `@nnx.scan` | `_apply_stacked_transformers` | Iterates over the 20 stacked transformer layers, threading `decode_cache` as carry [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:75-83]() |
| `@nnx.scan` | `_ar_decode` | Implements autoregressive decoding steps inside `decode()` [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:189-216]() |
| `@nnx.jit` | `decode` | Compiles the prefill and autoregressive loop [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:148]() |
| `@nnx.pmap` | `compiled_decode_kernel` | Shards inference batches across available hardware devices (CPU/GPU/TPU) [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:246-271]() |

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:58-83](), [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:148-271]()

---

## Decode Method: Prefill and Autoregressive Steps

`TimesFM_2p5_200M_flax_module.decode` handles context prefill and multi-step decoding [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:148-235]().

1. **Prefill**: Reshapes inputs into patches, computes running statistics using `util.update_running_stats`, applies reversible instance normalization (`util.revin`), and populates `DecodeCache` across all context patches [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:156-186]().
2. **Autoregressive Decode**: Uses `nnx.scan` on `_ar_decode` to generate subsequent output patches step-by-step, updating running statistics and feeding outputs back into the cached transformer stack [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:188-216]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:148-235](), [src/timesfm/flax/util.py:43-107]()

---

## Compilation and Pre/Post-Processing Pipeline

The wrapper `TimesFM_2p5_200M_flax.compile` builds a compiled kernel (`compiled_decode_kernel`) that wraps input normalization, parallel execution (`pmap`), and post-processing steps [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:494-602]().

- **`_before_model_decode`**: Normalizes inputs using `revin` [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:356-374]().
- **`_after_model_decode`**: Applies `force_flip_invariance`, `fix_quantile_crossing`, and `infer_is_positive` on model outputs [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:377-442]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:276-442](), [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:494-602]()

---

## Checkpoint Loading via Orbax

`TimesFM_2p5_200M_flax.from_pretrained` loads checkpoints using `orbax.checkpoint.StandardCheckpointer` [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:450-492]().

**Checkpoint Loading Flow**

```mermaid
flowchart LR
    A["from_pretrained(model_id)"] --> B{"Local path?"}
    B -->|Yes| C["Use local directory"]
    B -->|No| D["huggingface_hub.snapshot_download()\n-> local cache path"]
    C --> E["ocp.StandardCheckpointer()"]
    D --> E
    E --> F["nnx.split(model)\n-> graph, state"]
    F --> G["checkpointer.restore()\n-> restored state"]
    G --> H["nnx.merge(graph, state)\n-> initialized model"]
    H --> I["Return wrapper instance"]
```

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:450-492]()

---

## Memory Management

`try_gc` inspects local device memory usage after inference batches [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:48-56](). If `bytes_in_use / bytes_limit > 0.75`, it triggers `gc.collect()` to prevent memory fragmentation on accelerators [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:48-56]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:48-56]()

---

# Page: Forecasting with Covariates (XReg)

# Forecasting with Covariates (XReg)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/timesfm/configs.py](src/timesfm/configs.py)
- [src/timesfm/timesfm_2p5/timesfm_2p5_base.py](src/timesfm/timesfm_2p5/timesfm_2p5_base.py)
- [src/timesfm/utils/xreg_lib.py](src/timesfm/utils/xreg_lib.py)
- [v1/src/timesfm/xreg_lib.py](v1/src/timesfm/xreg_lib.py)

</details>



## Purpose and Scope

The `forecast_with_covariates` method extends TimesFM's core forecasting capabilities by incorporating exogenous variables (covariates). This feature allows the model to utilize additional information—such as weather data, holidays, or static item attributes—to improve forecast accuracy. The implementation relies on the `xreg` optional dependency package, which provides the `BatchedInContextXRegBase` helper and associated ridge regression logic in JAX.

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:198-214](), [src/timesfm/utils/xreg_lib.py:20-29]()

## XReg Architecture and Data Flow

The covariate forecasting system bridges the foundation model (`TimesFM_2p5`) with a ridge regression component (`BatchedInContextXRegBase`). It supports two primary strategies for combining the base forecast with exogenous information, controlled by the `xreg_mode` parameter.

### System Components and Code Entities

The following diagram maps the high-level covariate concepts to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputTS["Input Time Series"]
        ExoVars["Exogenous Covariates"]
        Strategy["Integration Strategy"]
    end

    subgraph "Code Entity Space (src/timesfm/...)"
        BaseClass["timesfm_2p5_base.py:<br/>TimesFM_2p5.forecast_with_covariates"]
        XRegLib["utils/xreg_lib.py:<br/>BatchedInContextXRegBase"]
        XRegMode["utils/xreg_lib.py:<br/>XRegMode ('xreg + timesfm' | 'timesfm + xreg')"]
        Normalize["utils/xreg_lib.py:<br/>normalize() / renormalize()"]
    end

    InputTS --> BaseClass
    ExoVars --> XRegLib
    Strategy --> XRegMode
    BaseClass --> XRegLib
    XRegLib --> Normalize
```

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:198-212](), [src/timesfm/utils/xreg_lib.py:33-116]()

## Supported Covariate Types

TimesFM supports four categories of covariates, which are passed as dictionaries where keys are covariate names and values are sequences of data:

| Type | Code Parameter | Description |
| :--- | :--- | :--- |
| **Dynamic Numerical** | `dynamic_numerical_covariates` | Time-varying floats (e.g., temperature, price) provided for both context and horizon. |
| **Dynamic Categorical** | `dynamic_categorical_covariates` | Time-varying labels (e.g., day of week, holiday status). |
| **Static Numerical** | `static_numerical_covariates` | Fixed floats per series (e.g., store square footage). |
| **Static Categorical** | `static_categorical_covariates` | Fixed labels per series (e.g., product category, city name). |

To optimize inference speed and compatibility with the `xreg` module, categorical features are processed via one-hot encoding or integer representations [src/timesfm/utils/xreg_lib.py:24-25]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:200-206](), [src/timesfm/utils/xreg_lib.py:102-115]()

## XReg Strategies (xreg_mode)

The `xreg_mode` parameter accepts two literal values defined in `src/timesfm/utils/xreg_lib.py` which determine the order of operations between the TimesFM foundation model and the exogenous regression:

1. **`'xreg + timesfm'` (Residual Forecasting):** A ridge regression model is first fit to the covariates against the target signal on the context window. TimesFM is then used to forecast the residuals (the remaining signal unexplained by the covariates). The final forecast adds the covariate linear projection back to the residual forecast.
2. **`'timesfm + xreg'` (Feature Augmentation):** TimesFM first generates a base forecast from the input time series. A linear model is then used to adjust or blend this forecast using the exogenous variables on the horizon.

Sources: [src/timesfm/utils/xreg_lib.py:33-34](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:207]()

## Implementation Details

The core logic for formatting and processing covariates resides in `BatchedInContextXRegBase` inside `src/timesfm/utils/xreg_lib.py`.

### Data Flow for forecast_with_covariates

```mermaid
sequenceDiagram
    participant User
    participant TFM as TimesFM_2p5
    participant XReg as BatchedInContextXRegBase
    participant SKL as sklearn.preprocessing

    User->>TFM: forecast_with_covariates(inputs, covariates, xreg_mode)
    TFM->>XReg: Initialize(targets, train_lens, test_lens, covariates)
    
    activate XReg
    XReg->>SKL: OneHotEncoder / StandardScaler
    Note over XReg: Transform Categorical & Numerical Features
    XReg->>XReg: _to_padded_jax_array()
    XReg-->>TFM: Processed Covariate Matrices (X_train, X_test)
    deactivate XReg

    alt xreg_mode == 'xreg + timesfm'
        TFM->>TFM: Solve Ridge Regression on Context (JAX)
        TFM->>TFM: TimesFM.forecast(residuals)
    else xreg_mode == 'timesfm + xreg'
        TFM->>TFM: TimesFM.forecast(inputs)
        TFM->>TFM: Adjust forecast with X_test
    end

    TFM-->>User: (point_forecast, quantile_forecast)
```

### Dependency Requirement
This feature is gated behind the `xreg` optional extra. If a user attempts to call `forecast_with_covariates` or import `BatchedInContextXRegBase` without installing `timesfm[xreg]`, an `ImportError` is raised with installation instructions [src/timesfm/utils/xreg_lib.py:26-28]().

### Normalization and Ridge Solving in JAX
The `normalize_xreg_target_per_input` flag (default `True`) ensures that target series are scaled before regression. This is handled by `normalize` and `renormalize` helper functions, which compute per-series mean and standard deviation [src/timesfm/utils/xreg_lib.py:61-69](). Ridge regression solving utilizes JAX arrays (`jnp`) optimized via `_to_padded_jax_array` to pad matrices to the next power of 2, facilitating efficient JAX execution [src/timesfm/utils/xreg_lib.py:46-57]().

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:198-212](), [src/timesfm/utils/xreg_lib.py:20-72](), [src/timesfm/utils/xreg_lib.py:117-175]()

---

# Page: Using TimesFM

# Using TimesFM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/timesfm/__init__.py](src/timesfm/__init__.py)

</details>



This top-level section provides a practical guide to using TimesFM for time-series forecasting across versions, highlighting the current **TimesFM 3.0** (native multivariate and covariates) and the archived current **TimesFM 2.5** (200M parameters, 16k context, continuous quantile head).

For detailed deep-dives into specific topics, see the following child pages:
- [Basic Forecasting Workflow](#5.1) — End-to-end usage for TimesFM 3.0 (`ModelConfig` + `TimesFM3Evaluator.predict_batch`, MLX `TimesFM3Forecaster`) and for 2.5 (`from_pretrained`, `compile`, `forecast`), output shapes, and examples.
- [Model Loading and Compilation](#5.2) — Backend paths for timesfm3 and 2.5 torch/flax backends (HF Hub vs local, safetensors vs orbax), state dict loading, device selection, and compilation behavior for 2.5.
- [Forecasting Configuration and Flags](#5.3) — Practical meaning of `ForecastConfig` fields and `ModelConfig` flags (`use_stitching`, `use_linear_detrending`, `use_iterative_cpm_revin`, etc.).
- [Agent Skill (timesfm-forecasting)](#5.4) — The `timesfm-forecasting/` agent skill, references, `check_system.py` preflight checker, `forecast_csv.py`, and `AGENTS.md` integration.
- [Fine-Tuning with LoRA](#5.5) — LoRA fine-tuning workflow for TimesFM 2.5 with HuggingFace Transformers + PEFT (`finetune_lora.py`, random window sampling, RevIN caveat).

## User Workflow Overview

TimesFM provides distinct entry points depending on the model version and backend. The workflow generally spans initialization, configuration/compilation, and inference.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL1["Load Pretrained Model"]
        NL2["Configure & Compile"]
        NL3["Generate Forecasts"]
    end

    subgraph "Code_Entity_Space"
        CE1["TimesFM3Evaluator() / TimesFM_2p5_200M_torch.from_pretrained()"]
        CE2["ModelConfig() / compile(ForecastConfig())"]
        CE3["predict_batch() / forecast()"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
Sources: [README.md:158-180](), [src/timesfm/__init__.py:17-34]()

## Basic Forecasting Summary

TimesFM 3.0 uses `TimesFM3Evaluator` and `ModelConfig` to process batches of univariate or multivariate time series with optional covariates. TimesFM 2.5 uses `TimesFM_2p5_200M_torch` or `flax` with `compile()` and `forecast()`.

For details, see [Basic Forecasting Workflow](#5.1).
Sources: [README.md:158-184](), [src/timesfm/__init__.py:1-34]()

## Model Loading and Compilation

Models can be loaded from Hugging Face Hub repositories or local directories using `from_pretrained`. Checkpoints are stored in `safetensors` or `orbax` formats. For TimesFM 2.5, an explicit `compile()` step binds the `ForecastConfig`.

For details, see [Model Loading and Compilation](#5.2).
Sources: [README.md:10-12](), [pyproject.toml:16-37]()

## Configuration Flags

TimesFM uses two sets of configurations: `ModelConfig` for TimesFM 3.0 (managing stitching, detrending, CPM RevIN, variate attention) and `ForecastConfig` for 2.5 (managing context/horizon limits, normalization, quantile heads, positivity constraints).

For details, see [Forecasting Configuration and Flags](#5.3).
Sources: [README.md:162-166]()

## Agent Skill (`timesfm-forecasting`)

The repository includes a standalone agent skill (`timesfm-forecasting/`) designed to assist AI coding agents (`AGENTS.md`) with preflight checks (`check_system.py`), dataset preparation, and automated CSV forecasting (`forecast_csv.py`).

For details, see [Agent Skill (timesfm-forecasting)](#5.4).
Sources: [README.md:83-90]()

## Fine-Tuning with LoRA

TimesFM 2.5 supports Parameter-Efficient Fine-Tuning (PEFT) using HuggingFace Transformers and LoRA adapters via scripts in `timesfm-forecasting/examples/finetuning/`.

For details, see [Fine-Tuning with LoRA](#5.5).
Sources: [README.md:74-78]()

```mermaid
graph TD
    subgraph "Hardware_Entity_Space"
        T1["Tier_1: Minimal_CPU (4-8GB RAM)"]
        T2["Tier_2: Standard_GPU (4-8GB VRAM)"]
        T3["Tier_3: Production_GPU (16GB+ VRAM)"]
    end

    subgraph "Code_Config_Space"
        C1["ForecastConfig(max_context=512, per_core_batch_size=4)"]
        C2["ForecastConfig(max_context=1024, per_core_batch_size=64)"]
        C3["ForecastConfig(max_context=4096, per_core_batch_size=128)"]
    end

    T1 --> C1
    T2 --> C2
    T3 --> C3
```
Sources: [README.md:164-164]()

---

# Page: Basic Forecasting Workflow

# Basic Forecasting Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/timesfm/__init__.py](src/timesfm/__init__.py)
- [src/timesfm3/mlx/timesfm3_forecaster.py](src/timesfm3/mlx/timesfm3_forecaster.py)
- [src/timesfm3/mlx/timesfm3_forecaster_test.py](src/timesfm3/mlx/timesfm3_forecaster_test.py)

</details>



## Purpose and Scope

This document provides a step-by-step guide to the core forecasting workflows for TimesFM. It covers end-to-end usage across three primary backends:
1. **TimesFM 3.0 PyTorch Evaluator** (`ModelConfig` and `TimesFM3Evaluator.predict_batch`).
2. **TimesFM 3.0 MLX Forecaster** (`TimesFM3Forecaster.from_pretrained` and `predict` for Apple Silicon).
3. **TimesFM 2.5** (`from_pretrained`, `compile`, and `forecast`).

Each workflow section includes data flow descriptions, code examples, output shapes, and natural language-to-code mapping diagrams.

Sources: [README.md:150-185](), [src/timesfm3/mlx/timesfm3_forecaster.py:56-167]()

---

## 1. TimesFM 3.0 Torch Forecasting Workflow

The TimesFM 3.0 PyTorch implementation uses `TimesFM3Evaluator` configured via `ModelConfig` [src/timesfm3/torch/evaluator.py](). It accepts variable-length univariate or multivariate inputs and automatically handles z-normalization, padding, variate chunking, and quantile generation.

### Diagram: Torch Evaluator Code Entity Mapping

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Config["Model Configuration"]
        Eval["Batch Evaluator"]
        Predict["Batch Prediction Execution"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        MC["ModelConfig<br/>\"src/timesfm3/torch/configs.py\""]
        EVAL["TimesFM3Evaluator<br/>\"src/timesfm3/torch/evaluator.py\""]
        PB["predict_batch()<br/>\"TimesFM3Evaluator.predict_batch\""]
        FO["ForecastOutput<br/>\"ForecastOutput\""]
    end

    Config --> MC
    Eval --> EVAL
    Predict --> PB
    PB --> FO
```

Sources: [src/timesfm3/torch/evaluator.py](), [src/timesfm3/torch/configs.py]()

### Code Example: Univariate Forecasting (TimesFM 3.0 Torch)

```python
import numpy as np
from timesfm3 import TimesFM3Evaluator, ModelConfig

# Initialize TimesFM 3.0 configuration
config = ModelConfig(
    checkpoint_path="google/timesfm-3.0-pytorch",
    per_core_batch_size=32,
    device="cuda"
)
forecaster = TimesFM3Evaluator(config)

# Two univariate series of different lengths (100 and 72 steps)
ts1 = np.linspace(0, 1, 100).astype(np.float32)
ts2 = np.sin(np.linspace(0, 24, 72)).astype(np.float32)

# Generate forecast (point predictions + quantiles: 0.1 to 0.9)
outputs = list(forecaster.predict_batch(
    [ts1, ts2], 
    horizon=12, 
    return_quantiles=True, 
    use_symmetric_averaging=False
))

print("Series 1 forecast shape:", outputs[0].forecast.shape)   # (12,)
print("Series 1 quantiles shape:", outputs[0].quantiles.shape) # (12, 9)
```

Sources: [README.md:158-184](), [src/timesfm3/torch/evaluator.py]()

---

## 2. TimesFM 3.0 MLX Forecasting Workflow (Apple Silicon)

The MLX backend (`src/timesfm3/mlx`) provides a PyTorch-free execution path optimized for Apple Silicon [src/timesfm3/mlx/timesfm3_forecaster.py:15-20](). It mirrors the interface of the PyTorch forecaster using `TimesFM3Forecaster` and `_ModelConfig` (exposed as `ModelConfig`) [src/timesfm3/mlx/timesfm3_forecaster.py:56-82]().

### Diagram: MLX Forecaster Code Entity Mapping

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        MLXConfig["MLX Model Configuration"]
        MLXForecaster["MLX Forecaster Instance"]
        Inference["Single Series Inference"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        MC["_ModelConfig<br/>\"src/timesfm3/mlx/timesfm3_forecaster.py\""]
        FC["TimesFM3Forecaster<br/>\"TimesFM3Forecaster.from_pretrained\""]
        PRED["predict()<br/>\"TimesFM3Forecaster.predict\""]
        MODEL["TimesFM3Mlx<br/>\"src/timesfm3/mlx/model.py\""]
    end

    MLXConfig --> MC
    MLXForecaster --> FC
    Inference --> PRED
    FC --> MODEL
```

Sources: [src/timesfm3/mlx/timesfm3_forecaster.py:56-167](), [src/timesfm3/mlx/model.py]()

### Code Example: Forecasting with MLX Backend

```python
import numpy as np
from timesfm3.mlx import TimesFM3Forecaster, ModelConfig

# Initialize MLX Forecaster for Apple Silicon
forecaster = TimesFM3Forecaster.from_pretrained(
    "google/timesfm-3.0-pytorch",
    compile=True
)

# Single univariate time series input
context = np.sin(np.linspace(0, 40, 512)).astype(np.float32)

# Generate forecast
output = forecaster.predict(
    context=context,
    horizon=64,
    return_quantiles=True
)

print("Forecast shape:", output.forecast.shape)     # (64,)
print("Quantiles shape:", output.quantiles.shape)   # (64, 9)
```

Sources: [src/timesfm3/mlx/timesfm3_forecaster.py:96-173]()

---

## 3. TimesFM 2.5 Forecasting Workflow

For TimesFM 2.5, the forecasting workflow is a three-phase process separating loading, compilation, and execution [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:134-196]().

### Three-Phase Workflow Diagram (2.5)

```mermaid
graph TB
    subgraph Phase1["Phase 1: Model Loading"]
        LOAD["TimesFM_2p5_200M_torch.from_pretrained()"]
        HF["Hugging Face Hub<br/>google/timesfm-2.5-200m-pytorch"]
        INIT["Initialize Module<br/>TimesFM_2p5_200M_torch_module"]
    end
    
    subgraph Phase2["Phase 2: Model Compilation"]
        CONFIG["ForecastConfig<br/>Operational Parameters"]
        COMPILE["model.compile()"]
        BAKE["Create _compiled_decode closure"]
    end
    
    subgraph Phase3["Phase 3: Forecasting"]
        INPUT["Time Series Input<br/>list[np.ndarray]"]
        FORECAST["model.forecast()"]
        DECODE["_compiled_decode()"]
        OUTPUT["Point & Quantile<br/>Forecasts"]
    end
    
    LOAD --> HF --> INIT --> MODEL["TimesFM_2p5_200M_torch Instance"]
    CONFIG --> COMPILE --> MODEL --> BAKE --> READY["Compiled Model"]
    INPUT --> FORECAST --> READY --> DECODE --> OUTPUT
```

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:134-196](), [src/timesfm/configs.py:22-60]()

### Code Example: Forecasting (TimesFM 2.5)

```python
import torch
import numpy as np
import timesfm

# Phase 1: Load pretrained model
model = timesfm.TimesFM_2p5_200M_torch.from_pretrained("google/timesfm-2.5-200m-pytorch")

# Phase 2: Compile with operational configuration
model.compile(
    timesfm.ForecastConfig(
        max_context=1024,
        max_horizon=256,
        normalize_inputs=True,
        use_continuous_quantile_head=True,
        force_flip_invariance=True,
        infer_is_positive=True,
        fix_quantile_crossing=True,
    )
)

# Phase 3: Generate forecasts
point_forecast, quantile_forecast = model.forecast(
    horizon=12,
    inputs=[
        np.linspace(0, 1, 100),
        np.sin(np.linspace(0, 20, 67)),
    ],
)
```

Sources: [README.md:98-127](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:134-196]()

---

## 4. Output Shapes and Comparison

Depending on the backend and version used, outputs differ in structure and tensor dimensions:

| Version / Backend | Output Structure | Shape | Description |
| :--- | :--- | :--- | :--- |
| **3.0 (Torch/MLX)** | `ForecastOutput.forecast` | `(horizon,)` or `(num_variates, horizon)` | Median (point) forecast per series item. |
| **3.0 (Torch/MLX)** | `ForecastOutput.quantiles` | `(horizon, num_quantiles)` or `(num_variates, horizon, num_quantiles)` | Quantile forecasts (e.g., 9 deciles from 0.1 to 0.9). |
| **2.5 (PyTorch)** | `point_forecast` | `(batch_size, horizon)` | Median (0.5 quantile) prediction for each series. |
| **2.5 (PyTorch)** | `quantile_forecast` | `(batch_size, horizon, 10)` | Mean prediction followed by 9 quantiles (10th to 90th percentiles). |

Sources: [README.md:125-126](), [src/timesfm3/torch/evaluator.py](), [src/timesfm3/mlx/timesfm3_forecaster.py:84-95](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:92-95]()

---

# Page: Model Loading and Compilation

# Model Loading and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py](src/timesfm/timesfm_2p5/timesfm_2p5_flax.py)
- [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py](src/timesfm/timesfm_2p5/timesfm_2p5_torch.py)
- [src/timesfm3/mlx/model.py](src/timesfm3/mlx/model.py)
- [src/timesfm3/torch/timesfm3_forecaster.py](src/timesfm3/torch/timesfm3_forecaster.py)
- [tests/test_force_flip_invariance.py](tests/test_force_flip_invariance.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)

</details>



## Purpose and Scope

This page details the initialization, weight loading, device placement, and compilation lifecycles across the TimesFM model family. It covers the `from_pretrained` pathways for TimesFM 3.0 PyTorch (`src/timesfm3/torch/timesfm3_forecaster.py`), TimesFM 3.0 MLX (`src/timesfm3/mlx/model.py`), TimesFM 2.5 PyTorch (`src/timesfm/timesfm_2p5/timesfm_2p5_torch.py`), and TimesFM 2.5 Flax (`src/timesfm/timesfm_2p5/timesfm_2p5_flax.py`). It also explains state dict handling, checkpoint file formats (`.safetensors` vs. Orbax directories), hardware device selection, and the role of PyTorch, MLX, and JAX compilation in optimizing inference pipelines.

---

## Overview: Loading & Compilation Across Backends

TimesFM employs distinct initialization patterns depending on the model version and backend framework. The loading phase resolves model weights from Hugging Face Hub or local storage, while the compilation phase builds optimized execution closures and fused computational graphs.

| Feature / Backend | TimesFM 3.0 (PyTorch) | TimesFM 3.0 (MLX) | TimesFM 2.5 (PyTorch) | TimesFM 2.5 (Flax) |
| :--- | :--- | :--- | :--- | :--- |
| **Forecaster / Wrapper Class** | `TimesFM3Evaluator` / `ModelConfig` | `TimesFM3Mlx` / `_ModelConfig` | `TimesFM_2p5_200M_torch` | `TimesFM_2p5_200M_flax` |
| **Code Entity Path** | `src/timesfm3/torch/timesfm3_forecaster.py` | `src/timesfm3/mlx/model.py` | `src/timesfm/timesfm_2p5/timesfm_2p5_torch.py` | `src/timesfm/timesfm_2.5/timesfm_2p5_flax.py` |
| **Weight Format** | PyTorch state dict (`.pth` / `.safetensors`) | Safetensors (`model.safetensors`) | Hugging Face `model.safetensors` | Orbax Checkpoint Directory (`ocp`) |
| **Hub Integration** | Custom download / HF Hub | HF Hub / Local Directory | `PyTorchModelHubMixin` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:266]() | `snapshot_download` [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:465]() |
| **Compilation Mechanism** | PyTorch SDPA / `torch.compile` | `mx.compile` (`_forward_fn`) | `_compiled_decode` closure [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:381]() | `nnx.pmap` / `compiled_decode_kernel` [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:237]() |

**Diagram: Natural Language Space to Code Entity Space - Loading Routing**
```mermaid
graph TD
    A["User Forecast Request"] --> B{"Model Version & Backend"}
    B -->|"TimesFM 3.0 Torch"| C["TimesFM3Evaluator src/timesfm3/torch/timesfm3_forecaster.py"]
    B -->|"TimesFM 3.0 MLX"| D["TimesFM3Mlx src/timesfm3/mlx/model.py"]
    B -->|"TimesFM 2.5 Torch"| E["TimesFM_2p5_200M_torch src/timesfm/timesfm_2p5/timesfm_2p5_torch.py"]
    B -->|"TimesFM 2.5 Flax"| F["TimesFM_2p5_200M_flax src/timesfm/timesfm_2p5/timesfm_2p5_flax.py"]
    
    C --> G["ModelConfig src/timesfm3/torch/timesfm3_forecaster.py:38"]
    D --> H["from_pretrained src/timesfm3/mlx/model.py:36"]
    E --> I["_from_pretrained src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:271"]
    F --> J["snapshot_download src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:465"]
```
Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:38](), [src/timesfm3/mlx/model.py:36](), [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:266-271](), [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:465]()`

---

## TimesFM 3.0 Loading and Device Selection

TimesFM 3.0 provides both PyTorch and MLX backends configured via `ModelConfig` / `_ModelConfig` dataclasses [src/timesfm3/torch/timesfm3_forecaster.py:38-104](). The configuration specifies checkpoint locations, batching parameters, attention optimization flags, and Hugging Face Hub download parameters.

### Checkpoint Sources and State Dict Loading
The `checkpoint_path` field accepts either a Hugging Face repository ID (defaulting to `"google/timesfm-3.0-pytorch"`) or a local path pointing to a checkpoint file (`.pth` or `.safetensors`) [src/timesfm3/torch/timesfm3_forecaster.py:41](). During forecaster initialization, weights are loaded into `TimesFM3Torch` or `TimesFM3Mlx` using safetensors state dict loading utilities (`load_file`), ensuring efficient memory mapping and exact tensor name matching.

### Device Selection and Memory Management
Device placement is controlled via the `device` attribute in `ModelConfig` [src/timesfm3/torch/timesfm3_forecaster.py:89](). If left as `None`, the model inspects available hardware (`torch.cuda.is_available()`) to assign tensors to GPU or CPU automatically. Memory management routines such as `try_gc` monitor allocation thresholds (`_GC_MEMORY_THRESHOLD = 0.9`) to trigger garbage collection and empty CUDA caches during heavy forecasting workloads [src/timesfm3/torch/timesfm3_forecaster.py:34-134](). For MLX on Apple Silicon, execution automatically targets unified memory through MLX core primitives (`mx.compile`) [src/timesfm3/mlx/model.py:104-116]().

**Diagram: TimesFM 3.0 Configuration and Initialization Flow**
```mermaid
sequenceDiagram
    participant User
    participant ModelConfig["ModelConfig src/timesfm3/torch/timesfm3_forecaster.py:38"]
    participant Forecaster["TimesFM3Evaluator"]
    participant TorchModel["TimesFM3Torch src/timesfm3/torch/model.py"]

    User->>ModelConfig: instantiate config(checkpoint_path, device)
    User->>Forecaster: init with ModelConfig
    Forecaster->>TorchModel: build model architecture
    TorchModel->>TorchModel: load state dict from checkpoint_path / HF Hub
    TorchModel->>TorchModel: tensor.to(device)
    TorchModel-->>Forecaster: ready model instance
    Forecaster-->>User: return evaluator
```
Sources: `[src/timesfm3/torch/timesfm3_forecaster.py:38-134](), [src/timesfm3/mlx/model.py:104-116]()`

---

## TimesFM 2.5 PyTorch Loading and Compilation

The TimesFM 2.5 PyTorch backend (`TimesFM_2p5_200M_torch`) integrates with Hugging Face Hub via `PyTorchModelHubMixin` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:266]().

### Checkpoint Loading via `_from_pretrained`
When calling `from_pretrained()`, the mixin delegates to `_from_pretrained()`, which resolves local directories or downloads `model.safetensors` from Hugging Face Hub using `huggingface_hub.hf_hub_download` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:271-297](). The module then loads weights via `safetensors.torch.load_file()` and applies them to `TimesFM_2p5_200M_torch_module` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:81]().

```python
# Conceptual initialization flow for PyTorch 2.5
tfm = TimesFM_2p5_200M_torch.from_pretrained(
    "google/timesfm-2.5-200m-pytorch",
    torch_compile=True
)
```
Sources: `[src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:79-91](), [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:266-324]()`

### What `compile()` Does for PyTorch 2.5
The `compile()` method validates context and horizon lengths against architecture bounds, then constructs an optimized execution closure named `_compiled_decode` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:337-381](). 
1. **Torch Compile Integration**: If `torch_compile=True` is set during initialization, `model.forward` is wrapped with `torch.compile()` [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:315]().
2. **Execution Closure**: `_compiled_decode` captures input scaling (`revin`), autoregressive decoding loops, force flip invariance averaging, and continuous quantile head post-processing into a single compiled call path [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:381-431]().

**Diagram: Natural Language Space to Code Entity Space - PyTorch Compilation**
```mermaid
graph TD
    A["User compile() call"] --> B["TimesFM_2p5_200M_torch.compile src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:337"]
    B --> C["Validate max_context & max_horizon src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:343"]
    C --> D["Build _compiled_decode closure src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:381"]
    D --> E["Apply revin & force_flip_invariance src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:397"]
    E --> F["Invoke torch.compile model.forward src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:315"]
```
Sources: `[src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:315](), [src/timesfm/timesfm_2p5/timesfm_2p5_torch.py:337-431]()`

---

## TimesFM 2.5 Flax Loading and Compilation

The Flax/JAX backend (`TimesFM_2p5_200M_flax`) uses Orbax checkpointers and `flax.nnx` modules (`src/timesfm/timesfm_2p5/timesfm_2p5_flax.py`).

### Checkpoint Loading via Orbax
The custom `from_pretrained` method invokes `huggingface_hub.snapshot_download` to fetch the model directory, and then uses `ocp.StandardCheckpointer()` to restore model states into the `nnx.Module` graph (`src/timesfm/timesfm_2p5/timesfm_2p5_flax.py`) [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:451-492]().

### Compilation and Parallelization with `nnx.pmap`
The Flax compilation pipeline prepares execution kernels for hardware accelerators:
1. **Kernel Compilation**: `TimesFM_2p5_200M_flax_module.compile` builds a `compiled_decode_kernel` using `nnx.pmap(self.decode)` to distribute execution across available JAX local devices [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:237-273]().
2. **Wrapper Pre/Post-processing**: `TimesFM_2p5_200M_flax.compile` wraps the kernel with JIT-compiled normalization and quantile mapping functions [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:533-588]().
3. **Dry Run Trigger**: A dry-run execution with zero-padded tensors is executed immediately upon compilation to force XLA graph tracing and compilation before user inference [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:592-602]().

Sources: `[src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:237-273](), [src/timesfm/timesfm_2p5/timesfm_2p5_flax.py:451-602]()`

---

# Page: Forecasting Configuration and Flags

# Forecasting Configuration and Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm/configs.py](src/timesfm/configs.py)
- [src/timesfm/timesfm_2p5/timesfm_2p5_base.py](src/timesfm/timesfm_2p5/timesfm_2p5_base.py)
- [src/timesfm3/mlx/configs.py](src/timesfm3/mlx/configs.py)
- [src/timesfm3/torch/__init__.py](src/timesfm3/torch/__init__.py)
- [src/timesfm3/torch/configs.py](src/timesfm3/torch/configs.py)

</details>



This page details the configuration systems governing operational behavior, inference parameters, normalization strategies, and post-processing flags across TimesFM versions. Specifically, it covers the `ForecastConfig` dataclass used in TimesFM 2.5 [src/timesfm/configs.py:21-61]() and the `ModelConfig` / `_ModelConfig` flags utilized in the TimesFM 3.0 implementations [src/timesfm3/timesfm3_forecaster.py:22](), [src/timesfm3/mlx/configs.py:27-104]().

---

## 1. TimesFM 2.5 `ForecastConfig` Parameters

The `ForecastConfig` class encapsulates operational parameters for TimesFM 2.5 inference. These flags alter preprocessing, execution, and post-processing without requiring weight reloading.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        CONFIG_USER["User Forecast Options"]
        COMPILE_PHASE["Model Compilation"]
        INFERENCE_PHASE["Batch Inference Execution"]
    end
    
    subgraph "Code_Entity_Space"
        CONFIG_CLASS["ForecastConfig<br/>src/timesfm/configs.py"]
        COMPILE_METHOD["TimesFM_2p5.compile()<br/>src/timesfm/timesfm_2p5/timesfm_2p5_base.py"]
        PREPROCESS_FN["linear_interpolation()<br/>strip_leading_nans()"]
        DECODE_FN["compiled_decode()"]
    end
    
    CONFIG_USER --> CONFIG_CLASS
    COMPILE_PHASE --> COMPILE_METHOD
    INFERENCE_PHASE --> PREPROCESS_FN
    INFERENCE_PHASE --> DECODE_FN
    
    CONFIG_CLASS -.-> COMPILE_METHOD
    COMPILE_METHOD -.-> DECODE_FN
    PREPROCESS_FN -.-> DECODE_FN
```
**Diagram: Bridging User Configuration Space to TimesFM 2.5 Code Entities**

Sources: [src/timesfm/configs.py:21-61](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:134-197]()

### Field Descriptions

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_context` | `int` | `0` | Maximum context length used by the compiled decode function. Inputs are padded or truncated to this length [src/timesfm/configs.py:26-29](). |
| `max_horizon` | `int` | `0` | Upper bound for the forecast horizon generated by the compiled decoding kernel [src/timesfm/configs.py:30-32](). |
| `normalize_inputs` | `bool` | `False` | Whether to apply Reversible Instance Normalization (RevIN) to raw inputs [src/timesfm/configs.py:33-35](). |
| `window_size` | `int` | `0` | Window size for decomposed forecasting [src/timesfm/configs.py:36-37](). |
| `per_core_batch_size` | `int` | `1` | Batch size per device core during batched inference [src/timesfm/configs.py:38-39](). |
| `use_continuous_quantile_head` | `bool` | `False` | Whether to use a separate continuous quantile head to mitigate quantile collapsing [src/timesfm/configs.py:40-41](). |
| `force_flip_invariance` | `bool` | `True` | Ensures affine invariance extends to negative scaling (`f(-x) = -f(x)`) [src/timesfm/configs.py:42-44](). |
| `infer_is_positive` | `bool` | `True` | Guarantees nonnegativity of output forecasts if the input sequence is non-negative [src/timesfm/configs.py:45-46](). |
| `fix_quantile_crossing` | `bool` | `False` | Post-processes quantile outputs to enforce monotonic ordering [src/timesfm/configs.py:47-47](). |
| `return_backcast` | `bool` | `False` | Whether to return the model's reconstruction of the input context [src/timesfm/configs.py:48-48](). |

Sources: [src/timesfm/configs.py:21-61]()

---

## 2. TimesFM 3.0 `ModelConfig` and `_ModelConfig` Flags

TimesFM 3.0 introduces a revised configuration dataclass (`_ModelConfig`, publicly aliased as `ModelConfig`) that manages advanced sequence processing, normalization, and stitching behaviors [src/timesfm3/timesfm3_forecaster.py:22](), alongside the MLX counterpart `TimesFM3MlxConfig` [src/timesfm3/mlx/configs.py:27-104]().

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        FEATURE_CONTROL["Model Architecture & Behavior Controls"]
        EXECUTION_BACKEND["Torch / MLX Backends"]
    end
    
    subgraph "Code_Entity_Space"
        MODEL_CONFIG["ModelConfig / _ModelConfig<br/>src/timesfm3/timesfm3_forecaster.py"]
        MLX_CONFIG["TimesFM3MlxConfig<br/>src/timesfm3/mlx/configs.py"]
        TORCH_MODEL["TimesFM3Torch<br/>src/timesfm3/torch/model.py"]
        MLX_MODEL["TimesFM3Mlx<br/>src/timesfm3/mlx/model.py"]
    end
    
    FEATURE_CONTROL --> MODEL_CONFIG
    FEATURE_CONTROL --> MLX_CONFIG
    MODEL_CONFIG -.-> TORCH_MODEL
    MLX_CONFIG -.-> MLX_MODEL
    EXECUTION_BACKEND --> TORCH_MODEL
    EXECUTION_BACKEND --> MLX_MODEL
```
**Diagram: TimesFM 3.0 ModelConfig Architecture Mapping**

Sources: [src/timesfm3/timesfm3_forecaster.py:22](), [src/timesfm3/mlx/configs.py:27-104]()

### Key 3.0 Configuration Flags

*   `use_stitching`: Controls patch stitching behavior to smoothly blend predictions across patch boundaries [src/timesfm3/mlx/configs.py:39-39]().
*   `use_linear_detrending`: Enables linear trend removal prior to transformer encoding [src/timesfm3/mlx/configs.py:40-40]().
*   `linear_detrending_threshold`: Float threshold determining when linear detrending is applied [src/timesfm3/mlx/configs.py:41-41]().
*   `use_iterative_cpm_revin`: Enables iterative Context Patch Masking (CPM) Reversible Instance Normalization refinement to prevent stats leakage on masked patches [src/timesfm3/mlx/configs.py:43-43]().
*   `use_frozen_running_stats`: Determines whether running normalization statistics freeze at the context boundary [src/timesfm3/mlx/configs.py:69-77]().
*   `use_variate_attention`: Enables mixing attention across variates for native multivariate support [src/timesfm3/mlx/configs.py:38-38]().
*   `use_znorm`: Toggles z-normalization processing stages on input time series.
*   `padding_mode`: Controls how missing or variable-length contexts are padded (e.g., zero-padding or constant edge filling).
*   `max_context_length` / `max_context`: Defines the maximum historical window accepted by the model.
*   `value_clip`: Numeric bound used to clip extreme values during inference [src/timesfm3/mlx/configs.py:42-42]().

Sources: [src/timesfm3/mlx/configs.py:27-104]()

---

## 3. Configuration Validation and Pipeline Integration

Both configuration structures are validated at runtime during compilation, forecaster initialization, or checkpoint loading.

```mermaid
sequenceDiagram
    participant User
    participant Config as ForecastConfig / ModelConfig
    participant Evaluator as TimesFM3Evaluator / TimesFM_2p5
    participant Engine as Compiled Decode / Torch / MLX Module
    
    User->>Config: Define parameters (max_context, normalize_inputs, etc.)
    User->>Evaluator: Initialize with Config
    Evaluator->>Config: Validate constraints & bounds
    Evaluator->>Engine: Compile/setup execution graph with flags
    User->>Evaluator: predict_batch() / forecast()
    Evaluator->>Engine: Run inference with active flags
    Engine-->>User: Return ForecastOutput / arrays
```
**Diagram: Configuration Lifecycle Sequence**

Sources: [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:151-197](), [src/timesfm3/timesfm3_forecaster.py:22]()

Sources: [src/timesfm/configs.py:21-61](), [src/timesfm/timesfm_2p5/timesfm_2p5_base.py:134-197](), [src/timesfm3/timesfm3_forecaster.py:22](), [src/timesfm3/mlx/configs.py:27-104]()

---

# Page: Agent Skill (timesfm-forecasting)

# Agent Skill (timesfm-forecasting)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [AGENTS.md](AGENTS.md)
- [timesfm-forecasting/SKILL.md](timesfm-forecasting/SKILL.md)
- [timesfm-forecasting/references/api_reference.md](timesfm-forecasting/references/api_reference.md)
- [timesfm-forecasting/references/data_preparation.md](timesfm-forecasting/references/data_preparation.md)
- [timesfm-forecasting/references/system_requirements.md](timesfm-forecasting/references/system_requirements.md)
- [timesfm-forecasting/scripts/check_system.py](timesfm-forecasting/scripts/check_system.py)
- [timesfm-forecasting/scripts/forecast_csv.py](timesfm-forecasting/scripts/forecast_csv.py)

</details>



The `timesfm-forecasting/` directory contains a first-party **Agent Skill** designed for seamless integration into AI agent environments such as Cursor, Claude Code, and OpenCode [AGENTS.md:1-21](). This skill provides a standardized interface for zero-shot univariate and covariate time series forecasting using the TimesFM foundation model, incorporating mandatory system preflight validation checks to guarantee hardware compatibility prior to model weight downloads [timesfm-forecasting/SKILL.md:28-33]().

Sources: [AGENTS.md:1-21](), [timesfm-forecasting/SKILL.md:28-33]()

---

## AGENTS.md Integration and SKILL.md Specification

The agent skill conforms to the open Agent Skills standard via `SKILL.md` [timesfm-forecasting/SKILL.md:1-17](), allowing agents to discover it automatically when placed within target skills directories [AGENTS.md:10-23](). It defines explicit zero-shot use cases—such as sales, sensor readings, and energy demand forecasting—while listing strict non-goals (e.g., classical vector autoregression or tabular machine learning) [timesfm-forecasting/SKILL.md:23-56]().

```bash
# Global installation in agent skills directory
cp -r timesfm-forecasting/ ~/.cursor/skills/
cp -r timesfm-forecasting/ ~/.claude/skills/
```

Sources: [AGENTS.md:10-23](), [timesfm-forecasting/SKILL.md:1-56]()

---

## System Preflight Check (`check_system.py`)

Before loading large model weights (~800 MB for TimesFM 2.5), agents execute the preflight checker script to prevent out-of-memory crashes [timesfm-forecasting/scripts/check_system.py:2-6](). The script evaluates available RAM, GPU VRAM, disk space, Python version, and package availability against model profiles [timesfm-forecasting/scripts/check_system.py:35-76]().

### Preflight Validation Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["UserRequest: 'Forecast CSV dataset'"]
    end

    subgraph "Code Entity Space"
        RC["check_system.py: run_checks()"]
        RAM["check_system.py: _get_available_ram_gb()"]
        GPU["check_system.py: _check_gpu()"]
        Report["check_system.py: SystemReport"]
    end

    User --> RC
    RC --> RAM
    RC --> GPU
    RAM & GPU --> Report
    Report --> Load["forecast_csv.py: load_model()"]
```
Title: Preflight Validation Flow
Sources: [timesfm-forecasting/scripts/check_system.py:2-120](), [timesfm-forecasting/scripts/forecast_csv.py:32-46]()

Sources: [timesfm-forecasting/scripts/check_system.py:2-120](), [timesfm-forecasting/scripts/forecast_csv.py:32-46]()

---

## End-to-End Execution (`forecast_csv.py`)

The `forecast_csv.py` script serves as a complete command-line runner [timesfm-forecasting/scripts/forecast_csv.py:2-19](). It integrates system preflight validation [timesfm-forecasting/scripts/forecast_csv.py:32-46](), model initialization via `TimesFM_2p5_200M_torch` [timesfm-forecasting/scripts/forecast_csv.py:57-73](), CSV parsing and cleaning via `pandas` [timesfm-forecasting/scripts/forecast_csv.py:78-115](), and batch inference returning point and quantile forecasts [timesfm-forecasting/scripts/forecast_csv.py:118-141]().

### CSV Forecasting Pipeline

```mermaid
graph LR
    subgraph "Natural Language Space"
        Prompt["UserPrompt: 'Process input.csv'"]
    end

    subgraph "Code Entity Space"
        LC["forecast_csv.py: load_csv()"]
        FS["forecast_csv.py: forecast_series()"]
        Model["timesfm: TimesFM_2p5_200M_torch"]
        WC["forecast_csv.py: write_csv_output()"]
    end

    Prompt --> LC
    LC --> FS
    FS --> Model
    Model --> FS
    FS --> WC
```
Title: CSV Forecasting Pipeline
Sources: [timesfm-forecasting/scripts/forecast_csv.py:78-141](), [timesfm-forecasting/references/api_reference.md:54-58]()

Sources: [timesfm-forecasting/scripts/forecast_csv.py:78-141](), [timesfm-forecasting/references/api_reference.md:54-58]()

---

## Reference Documentation Overview

The skill bundles comprehensive Markdown reference guides under `references/`:
- **`api_reference.md`**: Details model classes, `from_pretrained()`, `compile()`, `forecast()`, `forecast_with_covariates()`, and `ForecastConfig` parameters [timesfm-forecasting/references/api_reference.md:3-124]().
- **`system_requirements.md`**: Hardware tiers, memory formulas, and batch size recommendations across CPU, GPU, and Apple Silicon [timesfm-forecasting/references/system_requirements.md:3-160]().
- **`data_preparation.md`**: Input formats (numpy arrays, pandas DataFrames, CSV), leading/internal NaN handling, and exogenous covariate arrangements [timesfm-forecasting/references/data_preparation.md:3-210]().

Sources: [timesfm-forecasting/references/api_reference.md:3-124](), [timesfm-forecasting/references/system_requirements.md:3-160](), [timesfm-forecasting/references/data_preparation.md:3-210]()

---

## Skill Examples

The agent skill includes bundled reference implementations demonstrating advanced model applications. For detailed walkthroughs of anomaly detection, covariate forecasting, and global temperature modeling, see [Skill Examples](#5.4.1).

Sources: [timesfm-forecasting/SKILL.md:213-228]()

---

# Page: Skill Examples

# Skill Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py](timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py)
- [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py](timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py)
- [timesfm-forecasting/examples/global-temperature/generate_gif.py](timesfm-forecasting/examples/global-temperature/generate_gif.py)
- [timesfm-forecasting/examples/global-temperature/output/forecast_output.csv](timesfm-forecasting/examples/global-temperature/output/forecast_output.csv)
- [timesfm-forecasting/examples/global-temperature/output/forecast_output.json](timesfm-forecasting/examples/global-temperature/output/forecast_output.json)
- [timesfm-forecasting/examples/global-temperature/output/forecast_visualization.png](timesfm-forecasting/examples/global-temperature/output/forecast_visualization.png)
- [timesfm-forecasting/examples/global-temperature/run_forecast.py](timesfm-forecasting/examples/global-temperature/run_forecast.py)
- [timesfm-forecasting/examples/global-temperature/visualize_forecast.py](timesfm-forecasting/examples/global-temperature/visualize_forecast.py)

</details>



## Purpose and Scope

This page provides full technical documentation for the bundled example pipelines provided in the `timesfm-forecasting` agent skill package (`timesfm-forecasting/examples/`). These examples demonstrate real-world zero-shot forecasting, anomaly detection, and exogenous covariate modeling using TimesFM. Specifically, we examine three core examples:
1. **Global Temperature Anomaly Forecasting** (`global-temperature/`) — End-to-end point and quantile forecasting using NOAA GISTEMP data, including visualization and animated GIF generation [timesfm-forecasting/examples/global-temperature/run_forecast.py:1-168](), [timesfm-forecasting/examples/global-temperature/visualize_forecast.py:1-125](), [timesfm-forecasting/examples/global-temperature/generate_gif.py:1-248]().
2. **Two-Phase Anomaly Detection** (`anomaly-detection/`) — Combining historical context Z-score analysis with TimesFM forecast prediction intervals [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:1-164]().
3. **Retail Covariates / XReg Forecasting** (`covariates-forecasting/`) — Multi-store synthetic retail sales forecasting incorporating pricing, promotions, and holidays [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:1-129]().

---

## 1. Global Temperature Anomaly Forecasting (`global-temperature`)

The global temperature example forecasts monthly land-ocean temperature anomalies using historical NOAA GISTEMP observations [timesfm-forecasting/examples/global-temperature/run_forecast.py:1-168](). It executes an inference run via `run_forecast.py`, writes structured CSV and JSON outputs [timesfm-forecasting/examples/global-temperature/output/forecast_output.csv:1-13](), [timesfm-forecasting/examples/global-temperature/output/forecast_output.json:1-188](), generates a publication-quality fan chart via `visualize_forecast.py` [timesfm-forecasting/examples/global-temperature/visualize_forecast.py:1-125](), and produces an animated evolution GIF via `generate_gif.py` [timesfm-forecasting/examples/global-temperature/generate_gif.py:1-248]().

### Pipeline Execution Flow

```mermaid
graph TD
    DataSource["NOAA GISTEMP Data Source"] --> CSVFile["temperature_anomaly.csv"]
    CSVFile --> RunForecastPy["run_forecast.py"]
    RunForecastPy -->| "timesfm.TimesFM_2p5_200M_torch.from_pretrained()" | ModelInst["TimesFM Model Instance"]
    ModelInst -->| "model.compile()" | ForecastCfg["ForecastConfig Execution Context"]
    ForecastCfg -->| "model.forecast()" | ForecastArrays["Point and Quantile Arrays"]
    ForecastArrays --> OutputFiles["forecast_output.csv & forecast_output.json"]
    OutputFiles --> VizPy["visualize_forecast.py"]
    VizPy --> VizPng["forecast_visualization.png"]
    OutputFiles --> GifPy["generate_gif.py"]
    GifPy --> GifOut["forecast_animation.gif"]

    classDef default stroke:#000,fill:none;
```
*Sources: [timesfm-forecasting/examples/global-temperature/run_forecast.py:21-131](), [timesfm-forecasting/examples/global-temperature/visualize_forecast.py:32-118](), [timesfm-forecasting/examples/global-temperature/generate_gif.py:157-234]()*

### Implementation Details

1. **Data Ingestion & Preparation**: `run_forecast.py` loads `temperature_anomaly.csv`, parses date columns, and extracts the target series into a 1D `numpy.float32` array (`anomaly_c`) representing 36 months of historical observations [timesfm-forecasting/examples/global-temperature/run_forecast.py:21-37]().
2. **Model Loading & Compilation**: The script initializes `timesfm.TimesFM_2p5_200M_torch` from Hugging Face weights and compiles the graph using a `timesfm.ForecastConfig` object specifying a context length of `512`, a horizon of `12`, input normalization (`normalize_inputs=True`), continuous quantiles (`use_continuous_quantile_head=True`), and quantile crossing corrections (`fix_quantile_crossing=True`) [timesfm-forecasting/examples/global-temperature/run_forecast.py:42-52]().
3. **Inference**: Calling `model.forecast(horizon=12, inputs=[input_series])` yields point forecasts and experimental quantile tensors of shapes `(1, horizon)` and `(1, horizon, num_quantiles)` respectively [timesfm-forecasting/examples/global-temperature/run_forecast.py:58-64]().
4. **Visualization & Animation**: 
   - `visualize_forecast.py` reads `forecast_output.json` and plots historical data alongside 60% and 80% confidence interval bands (`fill_between` using quantiles `q10`, `q20`, `q80`, and `q90`), outputting `forecast_visualization.png` [timesfm-forecasting/examples/global-temperature/visualize_forecast.py:33-118]().
   - `generate_gif.py` creates multi-step frame captures showing how forecasts evolve over expanding historical windows, compiling them into `forecast_animation.gif` using `PIL.Image` [timesfm-forecasting/examples/global-temperature/generate_gif.py:26-234]().

Sources: [timesfm-forecasting/examples/global-temperature/run_forecast.py:1-168](), [timesfm-forecasting/examples/global-temperature/visualize_forecast.py:1-125](), [timesfm-forecasting/examples/global-temperature/generate_gif.py:1-248]()

---

## 2. Two-Phase Anomaly Detection (`anomaly-detection`)

The anomaly detection example (`detect_anomalies.py`) implements a hybrid methodology separating historical context evaluation from future horizon anomaly classification [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:1-15]().

### Anomaly Detection Architecture

```mermaid
graph TD
    subgraph Phase1 ["Phase 1: Context Anomaly Detection"]
        CtxVals["Historical Context Values"] --> PolyFit["detect_context_anomalies() np.polyfit"]
        PolyFit --> ResComp["Compute Residuals & Residual StdDev"]
        ResComp --> ZCalc["Calculate Z-Scores"]
        ZCalc --> Classify1["Classify: CRITICAL >= 3.0, WARNING >= 2.0"]
    end

    subgraph Phase2 ["Phase 2: Forecast Horizon Anomaly Detection"]
        SynFut["build_synthetic_future()"] --> InjectAnom["Inject Anomalies at Indices 3, 8, 11"]
        InjectAnom --> QuantPI["detect_forecast_anomalies() TimesFM Quantiles"]
        QuantPI --> Classify2["Check against q10-q90 (CRITICAL) & q20-q80 (WARNING)"]
    end

    Phase1 --> Phase2

    classDef default stroke:#000,fill:none;
```
*Sources: [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:50-164]()*

### Technical Implementation

- **Phase 1 (`detect_context_anomalies`)**: Fits a 1D linear regression via `np.polyfit` over context observations, calculates residuals (`values - trend_line`), and derives standard deviation `res_std`. Absolute Z-scores exceeding `CRITICAL_Z = 3.0` or `WARNING_Z = 2.0` flag severe historical anomalies (e.g., the September 2023 spike) [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:50-90]().
- **Phase 2 (`detect_forecast_anomalies`)**: Generates a synthetic 12-month future series with injected anomalies at indices `3` (+0.7 spike), `8` (-0.65 dip), and `11` (+0.45 spike) [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:98-119](). It classifies each forecast point based on whether actual values fall outside the model's 80% prediction interval (`q10` to `q90` for `CRITICAL`) or 60% interval (`q20` to `q80` for `WARNING`) [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:121-164]().

Sources: [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:1-164]()

---

## 3. Retail Covariates / XReg Forecasting (`covariates-forecasting`)

The covariates example (`demo_covariates.py`) demonstrates exogenous variable integration across multiple entities (stores) using synthetic weekly retail sales data [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:1-26]().

### Covariate Data Flow & Decomposition

```mermaid
graph TD
    GenSales["generate_sales_data()"] --> BaseTrend["Base Sales Trend & Seasonality"]
    GenSales --> ExogCov["Exogenous Covariates: Price, Promotion, Holiday, DOW"]
    BaseTrend --> CombinedSales["Combined Store Sales (Base + Covariate Effects)"]
    ExogCov --> CombinedSales
    CombinedSales --> VisGrid["create_visualization() 2x2 Grid"]
    VisGrid --> ExportData["Compact CSV (108 rows) & Metadata JSON"]

    classDef default stroke:#000,fill:none;
```
*Sources: [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:49-129]()*

### Key Design Aspects

- **Component Decomp**: Generates baseline sales alongside additive price, promotion, and holiday effects, enabling isolated visibility into what sales would look like without exogenous regressors [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:49-114]().
- **Variable Shadowing Prevention**: Employs per-store array accumulation (`prices_by_store`, `promos_by_store`, etc.) prior to assembling the final covariates dictionary to prevent bugs where loop variables overwrite shared references across stores [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:76-128]().
- **Multi-Panel Visualization**: Generates a 2x2 layout sharing a common week x-axis (weeks 0–23 for context, weeks 24–35 for forecast horizon) to illustrate store sales curves, price covariate trajectories, and stacked covariate effect decompositions [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:132-142]().

Sources: [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:1-129]()

---

# Page: Fine-Tuning with LoRA

# Fine-Tuning with LoRA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [timesfm-forecasting/examples/finetuning/README.md](timesfm-forecasting/examples/finetuning/README.md)
- [timesfm-forecasting/examples/finetuning/finetune_lora.py](timesfm-forecasting/examples/finetuning/finetune_lora.py)

</details>



The TimesFM 2.5 architecture supports parameter-efficient fine-tuning (PEFT) using Low-Rank Adaptation (LoRA). This workflow leverages the `TimesFm2_5ModelForPrediction` implementation, which is fully integrated with the HuggingFace Transformers and PEFT ecosystems. Fine-tuning allows the foundation model to adapt to specific domain distributions, such as retail sales or industrial sensor data, with minimal computational overhead.

## Implementation Overview

TimesFM 2.5 is exposed as a standard Transformers model, enabling features like `from_pretrained`, `save_pretrained`, and native training loss computation when `future_values` are provided to the forward pass [timesfm-forecasting/examples/finetuning/README.md:13-25]().

The fine-tuning process typically targets all linear layers within the model to maximize adaptation surface while maintaining a low parameter count. For example, using a LoRA rank ($r$) of 4 adds approximately 1.4M trainable parameters, representing only ~0.6% of the total 232M parameters [timesfm-forecasting/examples/finetuning/README.md:74-78]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level fine-tuning concepts map to specific classes and scripts within the repository.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Fine-Tuning Workflow"
        "LoRA Adaptation" --> "finetune_lora.py"
        "Dataset Management" --> "TimeSeriesRandomWindowDataset"
        "Model Interface" --> "TimesFm2_5ModelForPrediction"
    end

    subgraph "Code Entities"
        "finetune_lora.py"["finetune_lora.py"]
        "TimeSeriesRandomWindowDataset"["TimeSeriesRandomWindowDataset"]
        "TimesFm2_5ModelForPrediction"["TimesFm2_5ModelForPrediction"]
        "PEFT_Lib"["peft.LoraConfig"]
    end

    "finetune_lora.py" -- "instantiates" --> "TimeSeriesRandomWindowDataset"
    "finetune_lora.py" -- "configures" --> "PEFT_Lib"
    "PEFT_Lib" -- "wraps" --> "TimesFm2_5ModelForPrediction"
```
Sources: [timesfm-forecasting/examples/finetuning/finetune_lora.py:56-112](), [timesfm-forecasting/examples/finetuning/finetune_lora.py:187-190]()

## Training Strategy

### Random Window Sampling
To improve data efficiency, the fine-tuning script employs a random window sampling strategy [timesfm-forecasting/examples/finetuning/README.md:67-72](). Instead of using fixed windows for each time series, the `TimeSeriesRandomWindowDataset` slices random `(context, horizon)` pairs from the input series during each epoch [timesfm-forecasting/examples/finetuning/finetune_lora.py:56-66]().

### Internal Normalization (RevIN)
TimesFM 2.5 applies internal **Reversible Instance Normalization (RevIN)**. It is critical that users **do not** normalize data externally before feeding it to the model, as this would interfere with the model's internal statistics [timesfm-forecasting/examples/finetuning/README.md:62-65]().

### Data Flow for Fine-Tuning
The diagram below describes the flow of data from raw time series to the loss computation.

**Data Flow Diagram**
```mermaid
sequenceDiagram
    participant D as Raw Data (CSV/Parquet)
    participant DS as TimeSeriesRandomWindowDataset
    participant M as TimesFm2_5ModelForPrediction
    participant L as LoRA Adapter (PEFT)

    D->>DS: "Load series_list"
    DS->>DS: "Sample random (start, end)"
    DS->>M: "Provide (context, future_values)"
    M->>M: "Internal RevIN Normalization"
    M->>L: "Forward pass through LoRA layers"
    L->>M: "Compute MSE Loss"
    M->>DS: "Return Loss for Backprop"
```
Sources: [timesfm-forecasting/examples/finetuning/finetune_lora.py:56-112](), [timesfm-forecasting/examples/finetuning/README.md:62-65]()

## Script Configuration

The `finetune_lora.py` script provides a CLI interface for controlling the fine-tuning process.

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `epochs` | `10` | Number of full passes over the sampled windows. |
| `batch_size` | `32` | Number of windows per training step. |
| `lora_r` | `4` | The rank of the LoRA update matrices. |
| `lora_alpha` | `8` | Scaling factor for LoRA weights. |
| `context_len` | `64` | Number of historical time steps (must be a multiple of 32). |
| `horizon_len` | `13` | Number of future time steps to predict and calculate loss against. |

Sources: [timesfm-forecasting/examples/finetuning/finetune_lora.py:21-34](), [timesfm-forecasting/examples/finetuning/README.md:80-97]()

## Evaluation and Deployment

Once training is complete, the LoRA adapter is saved to the directory specified by `--output_dir`. This adapter contains only the incremental weights, not the full model.

### Evaluating a Saved Adapter
To evaluate an existing adapter without re-running the training loop, use the `--eval_only` flag:
```bash
python finetune_lora.py --eval_only --output_dir ./my-retail-adapter
```
Sources: [timesfm-forecasting/examples/finetuning/README.md:53-58](), [timesfm-forecasting/examples/finetuning/finetune_lora.py:32]()

### Integration with Inference
The saved adapter can be loaded back into the model using the standard PEFT `load_adapter` or by passing the adapter path to `from_pretrained` if using the Transformers `AutoModel` interface.

Sources: [timesfm-forecasting/examples/finetuning/README.md:13-21]()

---

# Page: Benchmarks and Evaluation

# Benchmarks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [timesfm3-usage/benchmarks/README.md](timesfm3-usage/benchmarks/README.md)

</details>



The `timesfm3-usage/` directory provides the official benchmarking suite, runner scripts, evaluation notebooks, and reproducible test cases for validating TimesFM 3.0 performance across prominent zero-shot time series forecasting benchmarks [timesfm3-usage/benchmarks/README.md:1-7](). 

This page serves as a high-level overview of the evaluation infrastructure, result storage, demo notebooks, and test suites. For deeper technical specifications, see the child pages:
- [Benchmark Runners and Results](#6.1)
- [Test Suite](#6.2)

---

## Evaluation Suite Overview

TimesFM 3.0 evaluates zero-shot generalization across diverse forecasting tasks using structured runner scripts and interactive notebooks [timesfm3-usage/benchmarks/README.md:1-7](). The evaluation suite is organized around three primary benchmark suites:
1. **FEV-Bench**: AutoGluon FEV-Bench (100 tasks) located in `timesfm3-usage/benchmarks/fev_bench/` [timesfm3-usage/benchmarks/README.md:1-5]().
2. **TIME Benchmark**: ICML TIME Benchmark (98 tasks) located in `timesfm3-usage/benchmarks/time_bench/` [timesfm3-usage/benchmarks/README.md:1-6]().
3. **GIFT-Eval**: Salesforce GIFT-Eval located in `timesfm3-usage/benchmarks/gift_eval/` [timesfm3-usage/benchmarks/README.md:1-7]().

```mermaid
graph TD
    ParentPage["BenchmarksAndEvaluation"] --> Child1["BenchmarkRunnersAndResults (6.1)"]
    ParentPage --> Child2["TestSuite (6.2)"]
    ParentPage --> Notebooks["promotion_and_synthetic_parity_demo.ipynb"]
    Notebooks --> Eval["TimesFM3Evaluator"]
    Child1 --> FEV["run_fev_bench.py"]
    Child1 --> TIME["run_time_bench.py"]
    Child1 --> GIFT["evaluate_all_gift.py"]
    Child1 --> CSV["fev_bench_results.csv / all_results.csv"]

    style ParentPage fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `timesfm3-usage/benchmarks/README.md:1-8`, `timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:1-44`*

---

## Benchmark Runners and Results Summary

Benchmark runners systematically execute evaluation tasks, serialize error metrics into CSV files (such as `fev_bench_results.csv` and `all_results.csv`), and configure `TimesFM3Evaluator` with task-locked defaults, univariate unrolling, and covariate subsampling.

For complete details on execution scripts, command-line arguments, result schemas, and evaluator settings, see [Benchmark Runners and Results](#6.1).

```mermaid
graph LR
    User["UserOrCIScript"] --> |"Executes"| Runner["run_fev_bench.py / run_time_bench.py / evaluate_all_gift.py"]
    Runner --> |"Configures"| Evaluator["TimesFM3Evaluator"]
    Evaluator --> |"Infers"| Model["TimesFM3Forecaster"]
    Model --> |"Writes"| Storage["ResultCSVs: fev_bench_results.csv / all_results.csv"]

    style Runner fill:#fff,stroke:#333,stroke-width:1px
    style Evaluator fill:#fff,stroke:#333,stroke-width:1px
```
*Sources: `timesfm3-usage/benchmarks/README.md:1-8`*

---

## Test Suite Summary

The repository maintains an extensive test suite verifying mathematical correctness, tensor shapes, gradient propagation, and numerical invariants across both TimesFM 2.5 and TimesFM 3.0 packages. This includes root-level `tests/` utilities and in-package `src/timesfm3` component tests.

For details on individual test files, unit test execution instructions, and test assertions, see [Test Suite](#6.2).

*Sources: `timesfm3-usage/benchmarks/README.md:1-8`*

---

## Interactive Demo Notebooks

Interactive notebooks under `timesfm3-usage/notebooks/` provide end-to-end demonstrations of zero-shot inference, dynamic past-future covariate handling, and long-horizon synthetic evaluation [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:1-15]().

For instance, `promotion_and_synthetic_parity_demo.ipynb` demonstrates:
- Instantiating `TimesFM3Forecaster.from_pretrained("google/timesfm-3.0-pytorch")` [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:35-67]().
- Running zero-shot forecasting with context length 2048 and horizon 512 using binary promotion past-future covariates [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:73-132]().
- Evaluating long-horizon rolling patch autoregressive decoding across sine waves and linear trends [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:179-190]().

*Sources: `timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:1-190`*

---

# Page: Benchmark Runners and Results

# Benchmark Runners and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [timesfm3-usage/benchmarks/fev_bench/fev_bench_results.csv](timesfm3-usage/benchmarks/fev_bench/fev_bench_results.csv)
- [timesfm3-usage/benchmarks/fev_bench/run_fev_bench.py](timesfm3-usage/benchmarks/fev_bench/run_fev_bench.py)
- [timesfm3-usage/benchmarks/gift_eval/README.md](timesfm3-usage/benchmarks/gift_eval/README.md)
- [timesfm3-usage/benchmarks/gift_eval/all_results.csv](timesfm3-usage/benchmarks/gift_eval/all_results.csv)
- [timesfm3-usage/benchmarks/gift_eval/evaluate_all_gift.py](timesfm3-usage/benchmarks/gift_eval/evaluate_all_gift.py)
- [timesfm3-usage/benchmarks/time_bench/README.md](timesfm3-usage/benchmarks/time_bench/README.md)
- [timesfm3-usage/benchmarks/time_bench/run_time_bench.py](timesfm3-usage/benchmarks/time_bench/run_time_bench.py)
- [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb](timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb)

</details>



## Purpose and Scope
This page documents the evaluation and benchmarking infrastructure located in `timesfm3-usage/benchmarks/` and `timesfm3-usage/notebooks/` for TimesFM 3.0. It covers the direct execution runners (`run_fev_bench.py`, `run_time_bench.py`), the full GIFT-Eval benchmark evaluator (`evaluate_all_gift.py`), their associated Jupyter notebooks, the resulting performance data (`fev_bench_results.csv`, `all_results.csv`), the promotion/synthetic parity demo notebook (`promotion_and_synthetic_parity_demo.ipynb`), and how `TimesFM3Evaluator` is configured for each benchmark suite.

Sources: 
- `timesfm3-usage/benchmarks/fev_bench/run_fev_bench.py:1-44` [timesfm3-usage/benchmarks/fev_bench/run_fev_bench.py:1-43]()
- `timesfm3-usage/benchmarks/gift_eval/evaluate_all_gift.py:1-191` [timesfm3-usage/benchmarks/gift_eval/evaluate_all_gift.py:1-191]()
- `timesfm3-usage/benchmarks/time_bench/run_time_bench.py:1-44` [timesfm3-usage/benchmarks/time_bench/run_time_bench.py:1-43]()
- `timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:1-190` [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:1-190]()

---

## 1. Benchmark Suite Architecture

The TimesFM 3.0 benchmarking ecosystem bridges high-level evaluation definitions and interactive demos to concrete Python code execution scripts and data exporters. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["FEV Benchmark Runner"]
        B["TIME Benchmark Runner"]
        C["GIFT-Eval Evaluator"]
        D["Promotion and Parity Demo"]
    end

    subgraph "Code Entity Space"
        E["run_fev_bench.py"] --> F["fev_bench_timesfm3.ipynb"]
        G["run_time_bench.py"] --> H["time_bench_timesfm3.ipynb"]
        I["evaluate_all_gift.py"] --> J["TimesFm3Predictor"]
        K["promotion_and_synthetic_parity_demo.ipynb"] --> L["TimesFM3Forecaster"]
        F --> M["fev_bench_results.csv"]
        J --> N["all_results.csv"]
    end

    A --> E
    B --> G
    C --> I
    D --> K
```
*Figure 1: Mapping benchmark evaluation entry points and demo notebooks to code modules and output artifacts.*

Sources:
- `timesfm3-usage/benchmarks/fev_bench/run_fev_bench.py:1-44` [timesfm3-usage/benchmarks/fev_bench/run_fev_bench.py:1-43]()
- `timesfm3-usage/benchmarks/gift_eval/evaluate_all_gift.py:1-191` [timesfm3-usage/benchmarks/gift_eval/evaluate_all_gift.py:1-191]()
- `timesfm3-usage/benchmarks/time_bench/run_time_bench.py:1-44` [timesfm3-usage/benchmarks/time_bench/run_time_bench.py:1-43]()
- `timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:1-190` [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:1-190]()

---

## 2. FEV Benchmark Runners (`run_fev_bench.py`)

The FEV (Forecasting Evaluation) benchmark suite is executed via a dedicated runner script `run_fev_bench.py`, which programmatically loads and executes `fev_bench_timesfm3.ipynb`.

### Implementation Details
`run_fev_bench.py` reads the target Jupyter notebook using the `nbformat` library, iterates over its code cells, and evaluates them sequentially within a shared global namespace (`global_ns`). Any unhandled exceptions during execution are caught, logged, and re-raised to halt CI/CD or manual evaluation runs on failure.

```python
notebook_path = Path(__file__).parent / "fev_bench_timesfm3.ipynb"
with open(notebook_path, "r", encoding="utf-8") as f:
    nb = nbformat.read(f, as_version=4)
```
*Reference: [timesfm3-usage/benchmarks/fev_bench/run_fev_bench.py:20-27]()*

Sources:
- `timesfm3-usage/benchmarks/fev_bench/run_fev_bench.py:15-44` [timesfm3-usage/benchmarks/fev_bench/run_fev_bench.py:15-43]()

---

## 3. TIME Benchmark Runners (`run_time_bench.py`)

Similar to the FEV runner, the TIME benchmark suite uses `run_time_bench.py` to drive execution of `time_bench_timesfm3.ipynb`.

### Implementation Details
The script establishes an isolated execution namespace (`global_ns`) with `__name__` set to `__main__` and streams cell execution logs directly to `stdout`.

```python
global_ns = {"__name__": "__main__", "__file__": str(notebook_path)}
for idx, cell in enumerate(nb.cells):
    if cell.cell_type == "code":
        code = "".join(cell.source)
        exec(code, global_ns)
```
*Reference: [timesfm3-usage/benchmarks/time_bench/run_time_bench.py:29-38]()*

Sources:
- `timesfm3-usage/benchmarks/time_bench/run_time_bench.py:15-44` [timesfm3-usage/benchmarks/time_bench/run_time_bench.py:15-43]()

---

## 4. GIFT-Eval Full Benchmark Evaluator (`evaluate_all_gift.py`)

`evaluate_all_gift.py` is the official evaluator for TimesFM 3.0 across all 97 configurations of the GIFT-Eval benchmark.

### Evaluator Configuration and Glue Logic
The script initializes environment paths for `GIFT_EVAL`, creates output directories under `results/TimesFM-3_multivariate`, and configures custom logging filters (`SuppressGluonTSWarningFilter`) to discard redundant GluonTS mean-to-median fallback warnings [timesfm3-usage/benchmarks/gift_eval/evaluate_all_gift.py:52-87]().

```mermaid
graph TD
    subgraph "Evaluation Pipeline"
        A["evaluate_all_gift.py"] --> B["TimesFm3Predictor"]
        B --> C["TimesFM3Evaluator"]
        C --> D["GluonTS Metrics Engine"]
        D --> E["all_results.csv"]
    end
```
*Figure 2: GIFT-Eval execution flow linking TimesFM 3.0 forecaster to GluonTS evaluation metrics.*

### `TimesFm3Predictor` Class
The wrapper class `TimesFm3Predictor` adapts `TimesFM3Evaluator` to the GluonTS prediction interface by managing adaptive batching, quantile configurations, and input processing [timesfm3-usage/benchmarks/gift_eval/evaluate_all_gift.py:166-174]().

```python
class TimesFm3Predictor:
    """GluonTS Predictor wrapper for TimesFM 3.0 with adaptive batching."""
    def __init__(self, forecaster: TimesFM3Evaluator, prediction_length: int, batch_size: int = 64):
        self.forecaster = forecaster
        self.prediction_length = prediction_length
        self.batch_size = batch_size
        self.quantiles = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
```
*Reference: [timesfm3-usage/benchmarks/gift_eval/evaluate_all_gift.py:166-174]()*

Sources:
- `timesfm3-usage/benchmarks/gift_eval/evaluate_all_gift.py:15-191` [timesfm3-usage/benchmarks/gift_eval/evaluate_all_gift.py:15-191]()

---

## 5. Promotion and Synthetic Parity Demo Notebook (`promotion_and_synthetic_parity_demo.ipynb`)

The interactive notebook `promotion_and_synthetic_parity_demo.ipynb` illustrates zero-shot forecasting capabilities of TimesFM 3.0 using the PyTorch backend (`TimesFM3Forecaster`).

### Key Scenarios Highlighted
1. **Promotion Example with Dynamic Covariates**: Demonstrates a context length of 2048, a forecast horizon of 512, and a binary past-future promotion indicator spanning 2560 steps where target values receive a 5x boost during active promotions [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:7-114]().
2. **Synthetic Curves (Horizon > 64)**: Evaluates long horizons across periodic sine curves and linear trend extrapolation using rolling patch autoregressive decoding [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:7-190]().

### Initialization and Execution Pattern
```python
forecaster = TimesFM3Forecaster.from_pretrained(
    "google/timesfm-3.0-pytorch",
    per_core_batch_size=4,
)

torch_out = forecaster.predict(
    context=context,
    horizon=horizon_len,
    past_future_covariates=pfc_np,
    return_quantiles=True,
)
```
*Reference: [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:60-127]()*

Sources:
- `timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:1-190` [timesfm3-usage/notebooks/promotion_and_synthetic_parity_demo.ipynb:1-190]()

---

## 6. Benchmark Result Artifacts

Benchmark evaluations output structured CSV files capturing quantitative performance metrics, runtime statistics, and model hyperparameters.

### FEV Benchmark Results (`fev_bench_results.csv`)
The FEV results file stores metrics per dataset configuration, including scale-dependent metrics (`SQL`, `MASE`) and weighted evaluation losses (`WAPE`, `WQL`).

| Column Name | Description | Example Value |
| :--- | :--- | :--- |
| `model_name` | Identifier of the evaluated model architecture | `TimesFM-3` |
| `dataset_config` | Specific dataset split or variant evaluated | `proenfo_gfc12` |
| `horizon` | Forecasting horizon length | `168` |
| `test_error` | Primary evaluation error metric (`SQL`) | `0.556778` |
| `inference_time_s` | Total inference duration in seconds | `23.894550` |
| `model_kwargs` | JSON-serialized model initialization arguments | `{"device": "cuda", "max_context_length": 15360, "use_variate_attention": true}` |
| `framework_version` | Underlying PyTorch and CUDA runtime versions | `torch==2.9.1+cu129` |

*Reference: [timesfm3-usage/benchmarks/fev_bench/fev_bench_results.csv:1-12]()*

### GIFT-Eval Results (`all_results.csv`)
The GIFT-Eval results store comprehensive error distributions across domains (Energy, Econ/Fin, Healthcare, Transport, Nature, Sales) and varying variate counts.

| Column Name | Description | Example Value |
| :--- | :--- | :--- |
| `dataset` | Dataset partition and horizon tier | `m4_yearly/A/short` |
| `model` | Model name string | `TimesFM-3` |
| `eval_metrics/MSE[mean]` | Mean Squared Error on mean prediction | `3503688.76` |
| `eval_metrics/MASE[0.5]` | Mean Absolute Scaled Error at median | `3.146219` |
| `eval_metrics/mean_weighted_sum_quantile_loss` | Quantile loss across configured levels | `0.113664` |
| `domain` | Application domain category | `Econ/Fin` |
| `num_variates` | Number of variates in the input series | `1` |

*Reference: [timesfm3-usage/benchmarks/gift_eval/all_results.csv:1-31]()*

Sources:
- `timesfm3-usage/benchmarks/fev_bench/fev_bench_results.csv:1-12` [timesfm3-usage/benchmarks/fev_bench/fev_bench_results.csv:1-12]()
- `timesfm3-usage/benchmarks/gift_eval/all_results.csv:1-31` [timesfm3-usage/benchmarks/gift_eval/all_results.csv:1-31]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/timesfm3/backward_compat_test.py](src/timesfm3/backward_compat_test.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_base_utils.py](tests/test_base_utils.py)
- [tests/test_configs.py](tests/test_configs.py)
- [tests/test_torch_layers.py](tests/test_torch_layers.py)
- [tests/test_torch_utils.py](tests/test_torch_utils.py)

</details>



The TimesFM test suite verifies numerical stability, architectural integrity, and correct preprocessing across both the archived 2.5 backend and the TimesFM 3.0 PyTorch implementation. Because TimesFM is a foundation model where small errors in normalization, NaN handling, or attention masking can compound into catastrophic failures during long-horizon autoregressive decoding, the testing philosophy relies on precise atomic checks for individual layers, utility functions, and model modules.

For details on specific test suites, see the child pages:
- [Unit Tests: 2.5 Utilities and Layers](#6.2.1) — Covers `tests/test_base_utils.py`, `tests/test_configs.py`, `tests/test_torch_layers.py`, `tests/test_torch_utils.py`, `tests/test_model_loading.py`, and `tests/test_force_flip_invariance.py` [tests/test_base_utils.py:15-22](), [tests/test_configs.py:15-22]().
- [Unit Tests: TimesFM 3.0](#6.2.2) — Covers `timesfm3.torch` test suites (`primitives_test`, `transformer_test`, `model_test`, `cpm_revin_refine_test`), regression tests with `FakeModel`, and `backward_compat_test.py` [src/timesfm3/backward_compat_test.py:15-18](), [tests/test_torch_utils.py:15-21]().

Sources: [tests/test_base_utils.py:15-22](), [tests/test_configs.py:15-22](), [src/timesfm3/backward_compat_test.py:15-18]()

## Test Execution

Tests are distributed across the root `tests/` directory (for 2.5) and within the `src/timesfm3/` package (for 3.0). All unit tests are lightweight, use small dimensions, and run on CPU without requiring pre-trained weights or GPUs [tests/test_torch_layers.py:18-21]().

You can execute the test suites using `pytest`:

```bash
# Run all 2.5 unit tests
pytest tests/

# Run TimesFM 3.0 package tests
pytest src/timesfm3/*_test.py

# Run backward-compatibility shim tests
python src/timesfm3/backward_compat_test.py
```

Sources: [tests/test_torch_layers.py:18-21](), [src/timesfm3/backward_compat_test.py:34-69]()

## System Overview: Test to Code Mapping

The following diagram maps the test files to the specific codebase entities they validate across both versions, bridging natural language testing concepts to concrete code entities.

**Test Suite Architecture**
```mermaid
graph TD
    subgraph "Test Suite Space"
        TU["tests/test_base_utils.py"]
        TC["tests/test_configs.py"]
        TL["tests/test_torch_layers.py"]
        TR["tests/test_torch_utils.py"]
        TB["src/timesfm3/backward_compat_test.py"]
    end

    subgraph "Code Entity Space"
        BASE["timesfm_2p5_base.py"]
        CONF["configs.py"]
        LAYERS["torch/dense.py & normalization.py"]
        UTILS["torch/util.py"]
        SHIMS["timesfm3/ __init__.py & shims"]
    end

    TU -- "validates" --> BASE
    TC -- "validates" --> CONF
    TL -- "validates" --> LAYERS
    TR -- "validates" --> UTILS
    TB -- "validates" --> SHIMS

    style TU stroke-dasharray: 5 5
    style TC stroke-dasharray: 5 5
    style TL stroke-dasharray: 5 5
    style TR stroke-dasharray: 5 5
    style TB stroke-dasharray: 5 5
```
Sources: [tests/test_base_utils.py:26-29](), [tests/test_configs.py:28-34](), [tests/test_torch_layers.py:27-29](), [tests/test_torch_utils.py:27-32](), [src/timesfm3/backward_compat_test.py:34-67]()

## Summary of Test Categories

### 1. 2.5 Utilities, Layers, and Configurations
The `tests/` directory contains validation suites ensuring that user inputs are safely preprocessed, immutable configurations remain protected against runtime mutation, and atomic PyTorch layers maintain correct shapes and gradients [tests/test_base_utils.py:15-22](), [tests/test_configs.py:15-22](), [tests/test_torch_layers.py:15-22](). 

For full details, see [Unit Tests: 2.5 Utilities and Layers](#6.2.1).

Sources: [tests/test_base_utils.py:15-22](), [tests/test_configs.py:15-22](), [tests/test_torch_layers.py:15-22]()

### 2. TimesFM 3.0 Primitives, Architecture, and Backward Compatibility Tests
The package test suite in `src/timesfm3/` validates the native PyTorch implementation introduced in TimesFM 3.0, along with regression tests and import shims [src/timesfm3/backward_compat_test.py:15-18](). These tests cover:
*   **Primitives and RevIN**: Running statistics, reversible instance normalization, and residual blocks (`primitives_test.py`) [tests/test_torch_utils.py:15-21]().
*   **Transformer Stack & Model**: Causal masks, segment masks, rotary positional embeddings, decode caches, and full model forward/decode passes.
*   **Backward Compatibility**: `backward_compat_test.py` ensures that legacy top-level import paths (e.g., `from timesfm3.model import TimesFM3Torch`) continue to forward correctly to `timesfm3.torch` [src/timesfm3/backward_compat_test.py:34-51]().

For full details, see [Unit Tests: TimesFM 3.0](#6.2.2).

Sources: [src/timesfm3/backward_compat_test.py:15-67](), [tests/test_torch_utils.py:15-21]()

---

# Page: Unit Tests: 2.5 Utilities and Layers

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

# Page: Unit Tests: TimesFM 3.0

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

# Page: CI/CD and Deployment

# CI/CD and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/manual_publish.yml](.github/workflows/manual_publish.yml)
- [requirements.txt](requirements.txt)

</details>



This page documents the automated build, packaging, and deployment infrastructure for the TimesFM project. The project utilizes a modern Python toolchain centered around `uv` for dependency management and GitHub Actions for continuous integration and distribution.

## Overview

The TimesFM deployment infrastructure manages the transition from source code to a consumable library. It handles automated testing of framework-specific extras (PyTorch and Flax), pins reproducible dependency trees, and automates the release process to PyPI.

The pipeline consists of three primary stages:
1.  **Dependency Management**: Using `uv` to install high-level requirements and build dependencies.
2.  **Continuous Integration (CI)**: Automated builds triggered on every push and pull request to ensure the package can be built with all optional dependencies.
3.  **Package Distribution**: Manual workflows to build artifacts and upload them to the Python Package Index (PyPI).

### CI/CD System Architecture

The following diagram maps the CI/CD conceptual flow to the specific workflow files and tools used in the repository.

```mermaid
graph TD
    subgraph "Triggers"
        PushPR["Push / PR to master"]
        Manual["Manual Dispatch"]
    end

    subgraph "GitHub Actions Workflows"
        MainWF[".github/workflows/main.yml"]
        PublishWF[".github/workflows/manual_publish.yml"]
    end

    subgraph "Toolchain & Code Entities"
        UV["uv (Astral)"]
        BuildModule["python -m build"]
        Twine["twine"]
        PyProject["pyproject.toml"]
    end

    PushPR --> MainWF
    Manual --> PublishWF

    MainWF -->|"uv venv"| UV
    MainWF -->|"uv pip install build \".[torch,flax]\""| BuildModule
    
    PublishWF -->|"uv pip install build twine"| UV
    PublishWF --> BuildModule
    BuildModule -->|"dist/*"| Twine
    Twine -->|"PYPI_API_TOKEN"| PyPI["PyPI Registry"]

    style MainWF stroke-dasharray: 5 5
    style PublishWF stroke-dasharray: 5 5
```

Sources: [.github/workflows/main.yml:1-28](), [.github/workflows/manual_publish.yml:1-29]()

## GitHub Actions Workflows

TimesFM utilizes two distinct GitHub Action workflows to manage the lifecycle of the codebase, standardizing on Python 3.11 and the `uv` tool for high-performance package installation and environment management.

For details on each workflow step, uv bootstrapping, and how torch/flax extras are installed, see [GitHub Actions Workflows](#7.1).

Sources: [.github/workflows/main.yml:1-28](), [.github/workflows/manual_publish.yml:1-29]()

## Package Distribution

TimesFM is distributed as a standard Python wheel and source distribution. The project uses the `build` module (via `python -m build`) alongside `pyproject.toml` configurations and locked dependencies in `requirements.txt`.

For details on packaging, extras definitions, `uv pip compile` pinning, twine uploads, and licensing files, see [Package Distribution](#7.2).

Sources: [.github/workflows/main.yml:24-28](), [.github/workflows/manual_publish.yml:21-29](), [requirements.txt:1-2]()

## Version Control and Artifacts

The repository maintains a strict separation between source code and generated artifacts.

### Build Artifact Mapping

The following diagram bridges the file system structure to the build artifacts generated during the CI/CD process.

```mermaid
graph LR
    subgraph "Source Space"
        SRC["src/timesfm/"]
        CFG["pyproject.toml"]
    end

    subgraph "Build Space (Local/CI)"
        VENV[".venv/"]
        DIST["dist/"]
        ReqTxt["requirements.txt"]
    end

    subgraph "Release Space"
        WHL["timesfm-*.whl"]
        TAR["timesfm-*.tar.gz"]
    end

    SRC -->|"python -m build"| DIST
    CFG -->|"python -m build"| DIST
    CFG -->|"uv pip compile"| ReqTxt
    DIST --> WHL
    DIST --> TAR
```

Sources: [.github/workflows/main.yml:27-28](), [.github/workflows/manual_publish.yml:23-24](), [requirements.txt:1-2]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/manual_publish.yml](.github/workflows/manual_publish.yml)
- [requirements.txt](requirements.txt)

</details>





This page documents the two GitHub Actions workflow files that automate building and publishing the `timesfm` package. It covers trigger conditions, job steps, and the role of `uv` in the pipeline.

---

## Overview

The repository defines two workflows under `.github/workflows/`:

| File | Name | Trigger | Purpose |
|---|---|---|---|
| `[.github/workflows/main.yml:1-8]()` | `Python package build` | Push or PR to `master` | CI: install extras, build package |
| `[.github/workflows/manual_publish.yml:1-6]()` | `Manual PyPI Publish` | `workflow_dispatch` (manual) | Build package and upload to PyPI |

Both workflows run on `ubuntu-latest` with Python `3.11` and use [`uv`](https://github.com/astral.sh/uv) as the package installer and virtual environment manager.

Sources: [.github/workflows/main.yml:1-8](), [.github/workflows/manual_publish.yml:1-6]()

---

## Continuous Integration: `main.yml`

This workflow runs automatically on every push and pull request targeting the `master` branch. Its primary goal is to verify that the package installs correctly with both optional extras (`torch` and `flax`) and that `python -m build` completes without errors.

**Trigger:**

```yaml
on:
  push:
    branches: [ "master" ]
  pull_request:
    branches: [ "master" ]
```
[ .github/workflows/main.yml:3-7 ]()

**Job: `build`**

The single job, `build`, runs all steps sequentially on `ubuntu-latest`.

| Step | Action / Command | Purpose |
|---|---|---|
| Checkout | `actions/checkout@v6` | Clone the repository |
| Set up Python | `actions/setup-python@v6` with `3.11` | Pin Python version |
| Install `uv` | `curl -LsSf https://astral.sh/uv/install.sh \| sh` | Install `uv` from Astral |
| Add `uv` to PATH | `echo "$HOME/.cargo/bin" >> $GITHUB_PATH` | Make `uv` available in subsequent steps |
| Create venv | `uv venv` | Create isolated virtual environment |
| Install dependencies | `uv pip install build ".[torch,flax]"` | Install `build` tool and both optional extras |
| Build package | `uv run python -m build` | Produce `sdist` and `wheel` artifacts |

The `".[torch,flax]"` install target ensures that both framework backends are exercised during CI. This verifies that the dependencies for both `timesfm.pytorch` and `timesfm.flax` are resolvable.

Sources: [.github/workflows/main.yml:9-28]()

**CI workflow diagram:**

```mermaid
flowchart TD
  trigger["\"Push or PR to master in .github/workflows/main.yml\""]
  checkout["actions/checkout@v6"]
  setup_python["actions/setup-python@v6\n(python 3.11)"]
  install_uv["curl astral.sh/uv/install.sh\nadd to GITHUB_PATH"]
  create_venv["uv venv"]
  install_deps["uv pip install build\n'.[torch,flax]'"]
  build["uv run python -m build"]

  trigger --> checkout
  checkout --> setup_python
  setup_python --> install_uv
  install_uv --> create_venv
  create_venv --> install_deps
  install_deps --> build
```

Sources: [.github/workflows/main.yml:1-28]()

---

## Manual PyPI Publish: `manual_publish.yml`

This workflow is triggered exclusively via the GitHub UI using `workflow_dispatch`. It is intended to be run by a maintainer when a release is ready to be published to PyPI.

**Trigger:**

```yaml
on:
  workflow_dispatch:
```
[ .github/workflows/manual_publish.yml:3-4 ]()

**Job: `build-and-publish`**

| Step | Action / Command | Purpose |
|---|---|---|
| Checkout | `actions/checkout@v6` | Clone the repository |
| Set up Python | `actions/setup-python@v6` with `3.11` | Pin Python version |
| Install `uv` | `curl -LsSf https://astral.sh/uv/install.sh \| sh` | Install `uv` from Astral |
| Add `uv` to PATH | `echo "$HOME/.cargo/bin" >> $GITHUB_PATH` | Make `uv` available in subsequent steps |
| Create venv | `uv venv` | Create isolated virtual environment |
| Install build/publish tools | `uv pip install build twine` | Install `build` and `twine` (no extras needed for building) |
| Build package | `uv run python -m build` | Produce `sdist` and `wheel` under `dist/` |
| Publish to PyPI | `uv run twine upload dist/*` | Upload all artifacts to PyPI |

**PyPI Authentication:**

`twine` is configured via environment variables injected into the publish step:

```yaml
env:
  TWINE_USERNAME: __token__
  TWINE_PASSWORD: ${{ secrets.PYPI_API_TOKEN }}
```
[ .github/workflows/manual_publish.yml:26-28 ]()

The `PYPI_API_TOKEN` must be stored as a repository secret. `TWINE_USERNAME` is always the literal string `__token__` when using a PyPI API token.

Sources: [.github/workflows/manual_publish.yml:1-29]()

**Publish workflow diagram:**

```mermaid
flowchart TD
  trigger["\"workflow_dispatch in .github/workflows/manual_publish.yml\""]
  checkout["actions/checkout@v6"]
  setup_python["actions/setup-python@v6\n(python 3.11)"]
  install_uv["curl astral.sh/uv/install.sh\nadd to GITHUB_PATH"]
  create_venv["uv venv"]
  install_deps["uv pip install build twine"]
  build["uv run python -m build\n-> dist/"]
  publish["uv run twine upload dist/*\nTWINE_USERNAME=__token__\nTWINE_PASSWORD=secrets.PYPI_API_TOKEN"]
  pypi["PyPI"]

  trigger --> checkout
  checkout --> setup_python
  setup_python --> install_uv
  install_uv --> create_venv
  create_venv --> install_deps
  install_deps --> build
  build --> publish
  publish --> pypi
```

Sources: [.github/workflows/manual_publish.yml:1-29]()

---

## Shared Infrastructure: `uv`

Both workflows use `uv` as a high-performance replacement for `pip` and `venv`. The installation and PATH-wiring steps are identical across both files.

**Install sequence (shared):**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
echo "$HOME/.cargo/bin" >> $GITHUB_PATH
uv venv
```
[ .github/workflows/main.yml:19-23 ](), [ .github/workflows/manual_publish.yml:17-21 ]()

`uv` is installed into `$HOME/.cargo/bin` by its installer script. This directory is appended to `$GITHUB_PATH` to make `uv` available in all subsequent runner steps.

`uv run` is used to invoke `python -m build` and `twine upload`. This ensures that these tools execute within the context of the managed virtual environment created by `uv venv`.

Sources: [.github/workflows/main.yml:19-23](), [.github/workflows/manual_publish.yml:17-21]()

---

## Workflow Comparison Summary

```mermaid
flowchart LR
  subgraph "main.yml"
    A["\"trigger: push/PR to master\""]
    B["\"install extras: torch, flax\""]
    C["\"uv run python -m build\""]
    A --> B --> C
  end

  subgraph "manual_publish.yml"
    D["\"trigger: workflow_dispatch\""]
    E["\"install: build, twine\""]
    F["\"uv run python -m build\""]
    G["\"uv run twine upload dist/*\""]
    D --> E --> F --> G
  end
```

| Attribute | `main.yml` | `manual_publish.yml` |
|---|---|---|
| Trigger | Automatic (push / PR to `master`) | Manual (`workflow_dispatch`) |
| Extras installed | `torch`, `flax` | None |
| `twine` | Not installed | Installed and run |
| Publishes to PyPI | No | Yes |
| PyPI secret required | No | Yes (`PYPI_API_TOKEN`) |
| Primary purpose | Validate installability and build | Release and distribute |

Sources: [.github/workflows/main.yml:1-28](), [.github/workflows/manual_publish.yml:1-29]()

---

# Page: Package Distribution

# Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/manual_publish.yml](.github/workflows/manual_publish.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/timesfm/__init__.py](src/timesfm/__init__.py)

</details>



This document describes how the TimesFM package is built, managed, and distributed. It covers packaging via `pyproject.toml` and `setuptools`, optional dependency extras, dependency pinning via `uv pip compile`, publishing via `twine`, and licensing structures.

---

## Distribution Architecture

TimesFM employs a dual distribution model separating the Python codebase from the model weights:

1.  **PyPI Distribution**: The `timesfm` Python package containing model architectures, inference logic, evaluation harnesses, and utilities.
2.  **Hugging Face Hub Distribution**: Pretrained model checkpoints stored as `model.safetensors` or Orbax checkpointer format.

```mermaid
graph TD
    subgraph "SourceCodeSpace"
        PYPROJ["pyproject.toml"]
        REQ["requirements.txt"]
        SRC["src/timesfm/"]
        SRC3["src/timesfm3/"]
    end

    subgraph "BuildEngine"
        UV_C["uv pip compile"]
        UV_B["uv run python -m build"]
    end

    subgraph "DistributionArtifacts"
        WHL["dist/*.whl"]
        SDIST["dist/*.tar.gz"]
    end

    subgraph "PublishTargets"
        PYPI["PyPI Registry"]
        HF["Hugging Face Hub"]
    end

    PYPROJ -->|Input| UV_C
    UV_C -->|Output| REQ
    PYPROJ -->|Config| UV_B
    SRC -->|Package| UV_B
    SRC3 -->|Package| UV_B
    UV_B --> WHL
    UV_B --> SDIST
    WHL --> PYPI
    SDIST --> PYPI
    HF -.->|Checkpoints| SRC
    
    style UV_B stroke-dasharray: 5 5
```

Sources: [.github/workflows/manual_publish.yml:23-24](), [pyproject.toml:1-48](), [requirements.txt:1-2]()

---

## Build System and Dependency Management

TimesFM utilizes `setuptools` as its build backend, configured inside `pyproject.toml`. Environment setup and dependency locking are managed via `uv`.

### Build Configuration and Extras

The project metadata and optional dependencies are declared in `pyproject.toml`:

| Configuration Parameter | Value / Scope | File:Line |
| :--- | :--- | :--- |
| **Package Name** | `timesfm` | [pyproject.toml:2-2]() |
| **Current Version** | `3.0.2` | [pyproject.toml:3-3]() |
| **Build Backend** | `setuptools.build_meta` | [pyproject.toml:53-53]() |
| **Python Requirement** | `>=3.10` | [pyproject.toml:15-15]() |
| **Core Dependencies** | `numpy>=1.26.4`, `huggingface_hub>=0.28.0`, `safetensors>=0.5.3` | [pyproject.toml:16-20]() |
| **Torch Extra** | `torch>=2.0.0` | [pyproject.toml:23-25]() |
| **MLX Extra** | `mlx>=0.32`, `safetensors>=0.4.0`, `huggingface-hub>=0.24.0` | [pyproject.toml:26-30]() |
| **Flax Extra** | `flax`, `optax`, `einshape`, `orbax-checkpoint`, `jaxtyping`, `jax[cuda]` | [pyproject.toml:31-38]() |
| **XReg Extra** | `jax[cuda]`, `scikit-learn` | [pyproject.toml:39-42]() |

### Dependency Pinning

Pinning of the dependency tree into `requirements.txt` is executed using `uv pip compile`:

```shell
uv pip compile pyproject.toml -o requirements.txt
```

This locks exact versions for sub-dependencies like `huggingface-hub==1.0.1`, `numpy==2.2.6`, and `safetensors==0.6.2`.

Sources: [pyproject.toml:1-48](), [requirements.txt:1-49]()

---

## Automated Release Pipeline

GitHub Actions automates the verification and publishing lifecycles.

### CI Validation Workflow (`main.yml`)
Triggers on pushes and pull requests to `master`. It executes the following pipeline:
1.  Sets up Python 3.11 [.github/workflows/main.yml:14-17]().
2.  Bootstraps `uv` via installation script [.github/workflows/main.yml:18-21]().
3.  Creates a virtual environment and installs build dependencies along with `torch` and `flax` extras: `uv pip install build ".[torch,flax]"` [.github/workflows/main.yml:22-26]().
4.  Builds the package wheels using `uv run python -m build` [.github/workflows/main.yml:27-28]().

### Manual Publication Workflow (`manual_publish.yml`)
Triggered via `workflow_dispatch` for maintainers publishing to PyPI:
1.  Sets up Python 3.11 and bootstraps `uv` [.github/workflows/manual_publish.yml:11-19]().
2.  Installs `build` and `twine` [.github/workflows/manual_publish.yml:21-22]().
3.  Builds distribution archives [.github/workflows/manual_publish.yml:23-24]().
4.  Uploads packages to PyPI via `twine upload dist/*` using stored repository tokens (`TWINE_PASSWORD`) [.github/workflows/manual_publish.yml:25-29]().

Sources: [.github/workflows/main.yml:1-28](), [.github/workflows/manual_publish.yml:1-29]()

---

## Natural Language to Code Mapping

The following diagram maps high-level packaging concepts to their concrete code entities and configuration files within the repository.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_PYPROJECT["Project Metadata & Build Backend"]
        NL_REQ["Locked Dependency Tree"]
        NL_CI["CI Build Workflow"]
        NL_PUB["PyPI Publishing Pipeline"]
    end

    subgraph "CodeEntitySpace"
        CE_PYPROJ["pyproject.toml"]
        CE_REQ["requirements.txt"]
        CE_CI[".github/workflows/main.yml"]
        CE_PUB[".github/workflows/manual_publish.yml"]
    end

    NL_PYPROJECT --> CE_PYPROJ
    NL_REQ --> CE_REQ
    NL_CI --> CE_CI
    NL_PUB --> CE_PUB

    style CE_PYPROJ fill:#none,stroke:#000,stroke-width:1px
    style CE_REQ fill:#none,stroke:#000,stroke-width:1px
    style CE_CI fill:#none,stroke:#000,stroke-width:1px
    style CE_PUB fill:#none,stroke:#000,stroke-width:1px
```

Sources: [pyproject.toml:1-48](), [requirements.txt:1-49](), [.github/workflows/main.yml:1-28](), [.github/workflows/manual_publish.yml:1-29]()

---

## Licensing Structure

TimesFM separates source code licensing from model weight restrictions:

*   **Source Code License**: Licensed under the Apache-2.0 license, located in the root `LICENSE` file and specified in `pyproject.toml` (`license = {text = "Apache-2.0"}`) [pyproject.toml:13-13](), [LICENSE:1-126]().
*   **Model Weights License**: While checkpoints up to version 2.5 are Apache-2.0, TimesFM 3.0 pretrained weights are distributed under `timesfm-non-commercial-license-v1.0`, restricting commercial and production use [README.md:58-66]().

Sources: [README.md:58-66](), [pyproject.toml:13-13](), [LICENSE:1-126]()

---

# Page: Model Versions and Evolution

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

# Page: v1 Archive (TimesFM 1.0 and 2.0)

# v1 Archive (TimesFM 1.0 and 2.0)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [v1/README.md](v1/README.md)
- [v1/experiments/extended_benchmarks/run_timesfm.py](v1/experiments/extended_benchmarks/run_timesfm.py)
- [v1/peft/finetune.py](v1/peft/finetune.py)
- [v1/pyproject.toml](v1/pyproject.toml)
- [v1/src/timesfm/data_loader.py](v1/src/timesfm/data_loader.py)
- [v1/src/timesfm/patched_decoder.py](v1/src/timesfm/patched_decoder.py)
- [v1/src/timesfm/pytorch_patched_decoder.py](v1/src/timesfm/pytorch_patched_decoder.py)
- [v1/tests/test_data_loader.py](v1/tests/test_data_loader.py)

</details>



The `v1/` subdirectory serves as the archived codebase for the first two major iterations of the TimesFM foundation model. This includes **TimesFM 1.0** (200M parameters, 512 context length) and **TimesFM 2.0** (500M parameters, 2048 context length). Unlike the unified structure of version 2.5 and 3.0, the v1 archive maintains distinct implementations for JAX (via PAX ML) and PyTorch, along with legacy data loaders, time features, xreg libraries, fine-tuning utilities, and experiment scripts.

## Overview of v1 Models

TimesFM v1 models are decoder-only transformers designed for univariate time-series forecasting. They utilize a "patching" mechanism where input time series are broken into non-overlapping patches before being processed by the transformer layers.

| Feature | TimesFM 1.0 | TimesFM 2.0 |
| :--- | :--- | :--- |
| **Parameters** | 200M | 500M |
| **Max Context** | 512 | 2048 |
| **Patch Length** | 32 | 32 |
| **Output Patch** | 128 | 128 |
| **Architecture** | Patched Decoder | Patched Decoder |
| **Quantile Support** | Experimental (9 heads) | Experimental (10 heads) |

Sources: [v1/src/timesfm/pytorch_patched_decoder.py:29-60](), [v1/README.md:30-43]()

## Installation of Archived Versions

The archived version can be installed directly from PyPI. Note that version `1.3.0` corresponds to the final stable release of the v1 architecture before the transition to v2.5.

```bash
# For PyTorch (Python 3.11 recommended)
pip install timesfm==1.3.0[torch]

# For JAX/PAX (Python 3.10 required)
pip install timesfm==1.3.0[pax]
```

**Key Differences between v1 and later versions:**
*   **Frequency Indicator:** v1 models utilize a frequency indicator (0 for High, 1 for Medium, 2 for Low) passed as an input to the decoder [v1/README.md:121-122](). Later versions remove this in favor of a frequency-agnostic approach.
*   **Quantile Heads:** v1 uses a fixed set of quantile heads defined by `create_quantiles` [v1/src/timesfm/pytorch_patched_decoder.py:24-25]().
*   **Code Structure:** v1 relies on `patched_decoder.py` (JAX/PAX) and `pytorch_patched_decoder.py` (Torch) as separate implementations [v1/src/timesfm/patched_decoder.py:14-17](), [v1/src/timesfm/pytorch_patched_decoder.py:14]() while later versions use unified packages.
*   **Normalization:** v1 applies RevIN-style normalization via `_masked_mean_std` during the forward pass [v1/src/timesfm/pytorch_patched_decoder.py:62-109]().

Sources: [v1/pyproject.toml:8-51](), [v1/README.md:103-110]()

## Core Architecture: Patched Decoder

The v1 architecture is centered around the `PatchedTimeSeriesDecoder` and its PyTorch equivalent. It processes input sequences by normalizing them, patching them, and passing them through a transformer backbone.

### JAX Implementation (PAX ML)
The JAX version uses the `praxis` library to define layers. The primary model module is defined in `patched_decoder.py` [v1/src/timesfm/patched_decoder.py:14-17]().

**Key Components:**
*   **`ResidualBlock`**: A feedforward block with a residual connection used for input projection and output heads [v1/src/timesfm/patched_decoder.py:84-105]().
*   **`_masked_mean_std`**: Calculates statistics for input normalization while respecting padding masks [v1/src/timesfm/patched_decoder.py:157-170](). It specifically returns the statistics of the first patch with more than three non-padded values [v1/src/timesfm/patched_decoder.py:175-182]().
*   **`_shift_padded_seq`**: Aligns sequences by shifting rows based on the first zero in the mask, ensuring the transformer sees the most recent context at the end of the sequence [v1/src/timesfm/patched_decoder.py:61-81]().

### PyTorch Implementation
The PyTorch version provides a functionally equivalent implementation using standard `torch.nn` modules in `pytorch_patched_decoder.py` [v1/src/timesfm/pytorch_patched_decoder.py:14]().

**Key Components:**
*   **`TimesFMConfig`**: A dataclass containing hyperparameters like `num_layers`, `hidden_size`, and `patch_len` [v1/src/timesfm/pytorch_patched_decoder.py:29-60]().
*   **`_masked_mean_std`**: PyTorch equivalent for computing masked mean and standard deviation across patches [v1/src/timesfm/pytorch_patched_decoder.py:62-109]().
*   **`_shift_padded_seq`**: PyTorch tensor gathering based shift implementation [v1/src/timesfm/pytorch_patched_decoder.py:112-143]().

Sources: [v1/src/timesfm/patched_decoder.py:84-215](), [v1/src/timesfm/pytorch_patched_decoder.py:29-143]()

## Data Loader and Time Features

The v1 archive includes robust data loading utilities tailored for time series datasets stored in CSV format with datetime indices.

*   **`TimeSeriesdata`**: Implemented in `v1/src/timesfm/data_loader.py` [v1/src/timesfm/data_loader.py:27](), this class handles data ingestion, standardization via `StandardScaler` [v1/src/timesfm/data_loader.py:131-136](), categorical/numerical covariate extraction [v1/src/timesfm/data_loader.py:120-129](), and generates training/validation/test generators (`train_gen`, `test_val_gen`) [v1/src/timesfm/data_loader.py:137-200]().
*   **`TimeCovariates`**: Located in `v1/src/timesfm/time_features.py`, it computes calendar and holiday features corresponding to the time indices for alignment with sequence models [v1/src/timesfm/data_loader.py:95-96]().

Sources: [v1/src/timesfm/data_loader.py:27-200](), [v1/tests/test_data_loader.py:9-50]()

## Covariates and External Regressors (xreg)

The v1 archive includes `xreg_lib.py` for handling external regressors (covariates). This library supports two modes:
1.  **xreg + timesfm**: Covariates are processed by a separate model and added to the TimesFM output.
2.  **timesfm + xreg**: TimesFM features are used as inputs to a covariate-aware model.

The `BatchedInContextXRegBase` class handles the formatting of dynamic numerical, dynamic categorical, and static covariates for both training (context) and testing (horizon) periods.

Sources: [v1/src/timesfm/xreg_lib.py:15-96]()

## Fine-Tuning and Adapters

The `v1/` directory contains the original infrastructure for model adaptation and evaluation.

### Fine-Tuning (PEFT)
Archived in `v1/peft/`, the fine-tuning pipeline supports several strategies:
*   **Full Fine-Tuning**: Adjusts all model parameters.
*   **Linear Probing**: Fine-tunes only the residual blocks and embedding layer while freezing the transformer stack [v1/peft/finetune.py:140-144]().
*   **LoRA (Low-Rank Adaptation)**: Injects low-rank matrices (`lora_a` and `lora_b`) into the transformer weights via custom layers in `v1/src/adapter/lora_layers.py` [v1/src/adapter/lora_layers.py:74-166]().
*   **DoRA (Directional LoRA)**: Decomposes weights into magnitude and direction components [v1/peft/finetune.py:133-137]().

Sources: [v1/peft/finetune.py:63-151](), [v1/src/adapter/lora_layers.py:74-166]()

## Experiments and Notebooks

The `v1/experiments/` directory contains scripts for reproducing the results in the original TimesFM paper:
*   **Extended Benchmarks**: Evaluation against statistical ensembles and models across diverse datasets (e.g., M1, M3, M4, Tourism, Traffic, Weather) [v1/experiments/extended_benchmarks/run_timesfm.py:27-55]().
*   **Long Horizon Benchmarks**: Evaluation on ETT datasets with extended prediction horizons [v1/experiments/extended_benchmarks/run_timesfm.py:77-111]().

Sources: [v1/experiments/extended_benchmarks/run_timesfm.py:27-147]()

## Code Entity Map

The following diagrams bridge natural language system concepts to their concrete code entities within the `v1/` archive.

### Diagram 1: Core Model and Configuration Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        Model["TimesFM 1.0/2.0 Model"]
        Config["Model Configuration"]
        Norm["Input Normalization"]
        Shift["Padding Handling"]
    end

    subgraph "Code Entity Space (v1/src/timesfm/)"
        Model --- M1["patched_decoder.py: PatchedTimeSeriesDecoder"]
        Model --- M2["pytorch_patched_decoder.py: PatchedTimeSeriesDecoder"]
        Config --- C1["pytorch_patched_decoder.py: TimesFMConfig"]
        Config --- C2["README.md: TimesFmHparams"]
        Norm --- N1["pytorch_patched_decoder.py: _masked_mean_std"]
        Shift --- S1["pytorch_patched_decoder.py: _shift_padded_seq"]
    end
```
Sources: [v1/src/timesfm/patched_decoder.py:211](), [v1/src/timesfm/pytorch_patched_decoder.py:29](), [v1/README.md:121-122](), [v1/src/timesfm/pytorch_patched_decoder.py:62-143]()

### Diagram 2: Data Loading, Covariates, and Fine-Tuning Entities

```mermaid
graph LR
    subgraph "Natural Language Space"
        Loader["TimeSeries Data Loader"]
        XReg["External Regressors"]
        Adapter["LoRA Fine-Tuning"]
    end

    subgraph "Code Entity Space (v1/)"
        Loader --- L1["src/timesfm/data_loader.py: TimeSeriesdata"]
        Loader --- L2["src/timesfm/time_features.py: TimeCovariates"]
        XReg --- X1["src/timesfm/xreg_lib.py: BatchedInContextXRegBase"]
        Adapter --- A1["src/adapter/lora_layers.py: LoraLinear"]
        Adapter --- A2["peft/finetune.py: finetune"]
    end
```
Sources: [v1/src/timesfm/data_loader.py:27](), [v1/src/timesfm/xreg_lib.py:56](), [v1/src/adapter/lora_layers.py:74](), [v1/peft/finetune.py:63]()

---

# Page: Migration Guide

# Migration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/timesfm/__init__.py](src/timesfm/__init__.py)
- [src/timesfm3/configs.py](src/timesfm3/configs.py)
- [src/timesfm3/evaluator.py](src/timesfm3/evaluator.py)
- [src/timesfm3/timesfm3_forecaster.py](src/timesfm3/timesfm3_forecaster.py)
- [src/timesfm3/util.py](src/timesfm3/util.py)
- [v1/TROUBLESHOOTING.md](v1/TROUBLESHOOTING.md)

</details>



## Purpose and Scope
This page provides practical migration guidance for moving between major versions of TimesFM:
1. **v1.0 / v2.0 to 2.5**: Architectural refactoring, removal of frequency indicator, transition to `ForecastConfig`, and standardizing on `safetensors` (PyTorch) and `orbax` (Flax).
2. **2.5 to 3.0**: Transition to the `timesfm3` package, adopting the `ModelConfig` and `TimesFM3Evaluator` API, moving to native multivariate and covariate support, non-autoregressive decoding, and noting the 3.0 weight license change (`timesfm-non-commercial-license-v1.0`).
3. **`timesfm3` root-module to `timesfm3.torch` import move**: Guidance on updating import paths for the PyTorch backend.

Sources: [README.md:27-65]()

---

## 1. Migrating from v1/v2 to TimesFM 2.5

The transition from v1/v2 to 2.5 represents a major refactoring from a "patched decoder" approach to a modular structure housed in the `timesfm` package (`src/timesfm`).

### Key Differences at a Glance

| Feature | TimesFM 1.0 / 2.0 | TimesFM 2.5 |
| :--- | :--- | :--- |
| **Parameters** | 200M (v1) / 500M (v2) | 200M |
| **Max Context** | 512 (v1) / 2048 (v2) | 16,384 |
| **Frequency Input** | Required (categorical indicator) | **Removed** |
| **Quantile Head** | Experimental (10 heads) | Continuous (30M params) |
| **Config Class** | `TimesFmHparams` | `ForecastConfig` |
| **Checkpoint Format** | Pax/Custom | Safetensors (Torch) / Orbax (Flax) |

Sources: [README.md:102-108]()

### API and Class Name Changes
*   **Legacy JAX/Pax:** `PatchedTimeSeriesDecoder`
*   **Legacy PyTorch:** `TimesFMConfig`
*   **New (v2.5 Base):** `TimesFM_2p5`
*   **New (v2.5 Torch):** `TimesFM_2p5_200M_torch` [src/timesfm/__init__.py:20-21]()
*   **New (v2.5 Flax):** `TimesFM_2p5_200M_flax` [src/timesfm/__init__.py:25-27]()

### Removal of Frequency Parameter
In v1 and v2, users were required to provide a `freq` indicator. In 2.5, this parameter has been entirely removed. The model uses a unified preprocessing pipeline (`strip_leading_nans` and `linear_interpolation`) before padding.

Sources: [README.md:107]()

### Configuration System Migration
The configuration has been decoupled into architecture definitions (`TimesFM_2p5_200M_Definition`) and runtime forecasting flags (`ForecastConfig`) [src/timesfm/configs.py]().

```python
from timesfm import ForecastConfig

config = ForecastConfig(
    max_context=16384,
    max_horizon=512,
    use_continuous_quantile_head=True,
    normalize_inputs=True,
)
```

**Architecture Migration Map**
```mermaid
graph TD
    subgraph "Legacy_Space"
        V1_CORE["v1/patched_decoder.py"]
        V1_PT_CORE["v1/pytorch_patched_decoder.py"]
        V1_HPARAM["TimesFMConfig"]
        V1_FREQ["_FREQ / freq indicator"]
    end

    subgraph "Code_Entity_Space_2p5"
        V25_BASE["TimesFM_2p5_base"]
        V25_DEF["TimesFM_2p5_200M_Definition"]
        V25_CFG["ForecastConfig"]
        V25_UTILS["strip_leading_nans / linear_interpolation"]
    end

    V1_CORE -->|Refactored into| V25_BASE
    V1_PT_CORE -->|Refactored into| V25_BASE
    V1_HPARAM -->|Split into| V25_DEF
    V1_HPARAM -->|Split into| V25_CFG
    V1_FREQ -->|Replaced by| V25_UTILS
```
Sources: [src/timesfm/configs.py]()

---

## 2. Migrating from TimesFM 2.5 to TimesFM 3.0

TimesFM 3.0 introduces a dedicated PyTorch package (`src/timesfm3`), native multivariate and covariate support, non-autoregressive decoding, and a streamlined forecaster API (`TimesFM3Evaluator`).

### Key Differences between 2.5 and 3.0

| Feature | TimesFM 2.5 | TimesFM 3.0 |
| :--- | :--- | :--- |
| **Primary Package** | `timesfm` (`src/timesfm`) | `timesfm3` (`src/timesfm3`) |
| **Evaluator API** | Backend-specific methods (`forecast`) | `TimesFM3Evaluator` with `predict_batch` |
| **Config Class** | `ForecastConfig` | `ModelConfig` (`_ModelConfig`) |
| **Multivariate** | Univariate only (or external wrapping) | **Native multivariate** variate attention |
| **Covariates** | Optional via external XReg (`src/timesfm/utils/xreg_lib.py`) | **Native** past-only & past-future covariates |
| **Decoding** | Autoregressive chunked decode loop | Non-autoregressive / mixing transformer stack |
| **Weight License** | Apache-2.0 | `timesfm-non-commercial-license-v1.0` (for default 3.0 weights) |

Sources: [README.md:36-65]()

### API and Class Name Changes

Users migrating from 2.5 to 3.0 must update their imports and configuration classes:

*   **2.5 PyTorch:** `from timesfm import TimesFM_2p5_200M_torch, ForecastConfig`
*   **3.0 PyTorch:** `from timesfm3 import TimesFM3Evaluator, ModelConfig` [README.md:162]()

### Migration Code Example

**TimesFM 2.5 Style:**
```python
import timesfm

tfm = timesfm.TimesFM_2p5_200M_torch(
    checkpoint_path="google/timesfm-2.5-200m-pytorch",
    hparams=timesfm.ForecastConfig(max_context=2048, max_horizon=128),
)
forecasts = tfm.forecast(inputs=[...])
```

**TimesFM 3.0 Style:**
```python
import numpy as np
from timesfm3 import TimesFM3Evaluator, ModelConfig

config = ModelConfig(
    checkpoint_path="google/timesfm-3.0-pytorch",
    per_core_batch_size=32,
    device="cuda",
)
forecaster = TimesFM3Evaluator(config)
outputs = list(forecaster.predict_batch([ts1, ts2], horizon=12, return_quantiles=True))
```
Sources: [README.md:162-174]()

### Architectural and Data Flow Evolution (3.0 Migration Map)

```mermaid
graph TD
    subgraph "Code_Entity_Space_2.5"
        TF25_CLS["TimesFM_2p5_200M_torch"]
        TF25_CFG["ForecastConfig"]
        TF25_MTH["forecast()"]
    end

    subgraph "Code_Entity_Space_3.0"
        TF30_CLS["TimesFM3Evaluator"]
        TF30_CFG["ModelConfig"]
        TF30_MTH["predict_batch()"]
        TF30_MOD["TimesFM3Torch"]
    end

    TF25_CLS -->|Replaced by| TF30_CLS
    TF25_CFG -->|Replaced by| TF30_CFG
    TF25_MTH -->|Replaced by| TF30_MTH
    TF30_CLS -->|Delegates to| TF30_MOD
```
Sources: [README.md:162-174]()

### Weight License Change Notice
When migrating to TimesFM 3.0, note that while the source code remains under `Apache-2.0`, the default pretrained weights (`google/timesfm-3.0-pytorch`) are distributed under `timesfm-non-commercial-license-v1.0`. Commercial or production use of these default 3.0 weights is restricted; users requiring commercial deployment should review licensing terms or utilize version 2.5 weights under Apache-2.0.

Sources: [README.md:58-65]()

---

## 3. Migrating `timesfm3` root-module imports to `timesfm3.torch`

With the introduction of the MLX backend, the PyTorch-specific implementations within `timesfm3` have been moved to a dedicated `timesfm3.torch` submodule. Backward-compatibility shims are provided at the root `timesfm3` level to ensure existing code continues to function, but new code should explicitly import from `timesfm3.torch`.

### Impacted Modules

The following modules have been moved from `timesfm3.<module_name>` to `timesfm3.torch.<module_name>`:

*   `timesfm3.configs` -> `timesfm3.torch.configs` [src/timesfm3/configs.py:17-22]()
*   `timesfm3.evaluator` -> `timesfm3.torch.evaluator` [src/timesfm3/evaluator.py:17-22]()
*   `timesfm3.timesfm3_forecaster` -> `timesfm3.torch.timesfm3_forecaster` [src/timesfm3/timesfm3_forecaster.py:17-22]()
*   `timesfm3.util` -> `timesfm3.torch.util` [src/timesfm3/util.py:17-22]()

Other modules like `model.py`, `transformer.py`, `dense.py`, `normalization.py`, `transformations.py`, and `cpm_revin_refine.py` also follow this pattern.

### Migration Example

**Old Import (still works due to shims):**
```python
from timesfm3 import ModelConfig, TimesFM3Evaluator
# ... or ...
from timesfm3.configs import ModelConfig
from timesfm3.evaluator import TimesFM3Evaluator
```

**Recommended New Import:**
```python
from timesfm3.torch.configs import ModelConfig
from timesfm3.torch.evaluator import TimesFM3Evaluator
# ... or for the top-level forecaster ...
from timesfm3.torch.timesfm3_forecaster import TimesFM3Forecaster
```

### Import Resolution Diagram

```mermaid
graph TD
    subgraph "User_Code"
        A["from timesfm3 import ModelConfig"]
        B["from timesfm3.configs import ModelConfig"]
        C["from timesfm3.torch.configs import ModelConfig"]
    end

    subgraph "Package_Structure"
        P1["timesfm3/__init__.py"]
        P2["timesfm3/configs.py (shim)"]
        P3["timesfm3/torch/configs.py (actual)"]
    end

    A -->|Lazy loads via __getattr__| P1
    P1 -->|Re-exports from| P2
    B -->|Directly imports from| P2
    P2 -->|Imports from| P3
    C -->|Directly imports from| P3

    style P2 fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [src/timesfm3/configs.py:17-22](), [src/timesfm3/evaluator.py:17-22](), [src/timesfm3/timesfm3_forecaster.py:17-22](), [src/timesfm3/util.py:17-22]()

---
Sources: [README.md](), [pyproject.toml:2-3](), [src/timesfm/__init__.py:17-29](), [src/timesfm3/configs.py:17-22](), [src/timesfm3/evaluator.py:17-22](), [src/timesfm3/timesfm3_forecaster.py:17-22](), [src/timesfm3/util.py:17-22]()

---

# Page: Glossary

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