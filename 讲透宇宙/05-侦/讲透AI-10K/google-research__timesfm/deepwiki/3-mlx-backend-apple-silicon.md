<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · page 3 MLX Backend (Apple Silicon) · fetched 2026-11-19 -->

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

