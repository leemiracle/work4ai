<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · page 4 TimesFM 2.5 (Archived Current Package) · fetched 2026-11-24 -->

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

