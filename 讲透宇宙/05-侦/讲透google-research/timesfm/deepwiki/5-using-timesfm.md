<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · page 5 Using TimesFM · fetched 2026-11-24 -->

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

