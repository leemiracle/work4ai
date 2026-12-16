<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/flood-forecasting · page 4 Model Zoo · fetched 2026-11-24 -->

# Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.modelzoo.rst](docs/source/api/googlehydrology.modelzoo.rst)
- [googlehydrology/modelzoo/__init__.py](googlehydrology/modelzoo/__init__.py)
- [googlehydrology/modelzoo/basemodel.py](googlehydrology/modelzoo/basemodel.py)
- [googlehydrology/utils/samplingutils.py](googlehydrology/utils/samplingutils.py)

</details>



The Model Zoo provides a collection of neural network architectures designed for hydrological forecasting. These models are built to handle the unique challenges of hydrology, such as integrating static catchment attributes with dynamic meteorological forcings, and managing both historical (hindcast) and future (forecast) time horizons.

The zoo is structured around a common base class to ensure consistency in data handling, probabilistic sampling, and fine-tuning capabilities across different architectures.

## Architecture Overview

All models in the zoo inherit from a common abstraction and are instantiated through a central factory function. This design allows the training and evaluation pipelines to remain model-agnostic.

### BaseModel Abstraction
The `BaseModel` class in [googlehydrology/modelzoo/basemodel.py:24-35]() serves as the foundation for all architectures. It provides:
*   **Standardized Initialization**: Automatically sets up output sizes based on target variables and the selected prediction head (e.g., CMAL requires 4 neurons per distribution per target) [googlehydrology/modelzoo/basemodel.py:43-45]().
*   **Integrated Scaler**: Maintains a `Scaler` instance to facilitate unscaling of predictions during inference [googlehydrology/modelzoo/basemodel.py:46-49]().
*   **Sampling Interface**: A unified `sample()` method that wraps probabilistic utilities for generating point predictions from uncertainty-aware heads [googlehydrology/modelzoo/basemodel.py:51-81]().
*   **Fine-tuning Hooks**: The `module_parts` attribute allows models to define specific sub-components (like the "head" or "embedding_net") that can be frozen or unfrozen during fine-tuning [googlehydrology/modelzoo/basemodel.py:37-38]().

### Model Factory
The `get_model` function in [googlehydrology/modelzoo/__init__.py:25-50]() acts as the entry point for model creation. It maps the `model` string in the `Config` to the corresponding class and optionally applies `torch.compile` for performance optimization.

### Code Entity Mapping: Model Factory and Base Class
The following diagram illustrates how the `get_model` factory produces concrete implementations of the `BaseModel` interface.

Title: Model Instantiation Flow
```mermaid
graph TD
    subgraph "Factory Layer"
        GET_MODEL["get_model(cfg: Config)"]
    end

    subgraph "Base Abstraction"
        BASE_MODEL["BaseModel (basemodel.py)"]
    end

    subgraph "Concrete Implementations"
        HANDOFF["HandoffForecastLSTM"]
        MEAN_EMB["MeanEmbeddingForecastLSTM"]
    end

    GET_MODEL -- "instantiates" --> HANDOFF
    GET_MODEL -- "instantiates" --> MEAN_EMB
    HANDOFF -- "inherits" --> BASE_MODEL
    MEAN_EMB -- "inherits" --> BASE_MODEL

    BASE_MODEL -- "uses" --> SCALER["Scaler (scaler.py)"]
    BASE_MODEL -- "calls" --> SAMPLE["sample_pointpredictions()"]
```
**Sources:** [googlehydrology/modelzoo/__init__.py:25-50](), [googlehydrology/modelzoo/basemodel.py:24-120]()

---

## Available Architectures

The repository currently supports two primary LSTM-based architectures optimized for forecast-based hydrological modeling.

### Mean-Embedding Forecast LSTM
This architecture focuses on robustly combining multiple meteorological forcing products. It utilizes separate embedding networks for hindcast and forecast features and employs a masked-mean aggregation strategy to handle missing or partially available input data.
*   **Key Feature**: Uses `torch.nanmean` to aggregate embeddings, making it resilient to missing forcing products.
*   **For details, see [Mean-Embedding Forecast LSTM](#4.1)**.

### Handoff Forecast LSTM
An encoder-decoder style architecture where one LSTM processes the historical hindcast period and "hands off" its hidden state to a second LSTM that generates the forecast.
*   **Key Feature**: Includes a `handoff_net` to transition states between the encoder and decoder, and supports `forecast_overlap` regularization to ensure continuity at the transition point.
*   **For details, see [Handoff Forecast LSTM](#4.2)**.

---

## Shared Components and Utilities

Models are composed of modular parts that handle specific tasks like output generation and probabilistic sampling.

### Prediction Heads
The "head" of the model determines the nature of the output (e.g., deterministic regression vs. probabilistic distribution). 
*   **Regression Head**: Standard linear layer with optional activations (ReLU/Softplus) [googlehydrology/modelzoo/head.py]().
*   **CMAL Head**: Implements Countable Mixture of Asymmetric Laplacians for complex, multi-modal uncertainty estimation [googlehydrology/modelzoo/head.py]().
*   **For details, see [Prediction Heads and Output Layers](#4.3)**.

### Probabilistic Sampling
For models using probabilistic heads, the `samplingutils.py` module provides the logic to convert distribution parameters into discrete point samples.
*   **Functionality**: Supports Monte-Carlo (MC) Dropout, CMAL inverse-transform sampling, and negative value handling (clipping or truncation) [googlehydrology/utils/samplingutils.py:24-74]().
*   **For details, see [Probabilistic Sampling Utilities](#4.4)**.

### Code Entity Mapping: Data Flow through Model Components
This diagram shows how data flows from the model's `forward` pass through the specialized heads and sampling utilities.

Title: Model Data Flow and Sampling
```mermaid
graph LR
    subgraph "Model Forward Pass"
        INPUT["Input Data Dict"] --> LSTM["LSTM Backbone"]
        LSTM --> HEAD_FC["Head FC Layers (fc.py)"]
    end

    subgraph "Output Processing"
        HEAD_FC --> HEAD_LOGITS["Head Output (head.py)"]
        HEAD_LOGITS --> SAMPLE_DISPATCH["sample_pointpredictions()"]
    end

    subgraph "Sampling Strategies (samplingutils.py)"
        SAMPLE_DISPATCH --> CMAL["sample_cmal()"]
        SAMPLE_DISPATCH --> MCD["sample_mcd()"]
        CMAL --> NEG_HANDLING["_handle_negative_values()"]
    end

    NEG_HANDLING --> FINAL["Final Predictions"]
```
**Sources:** [googlehydrology/modelzoo/basemodel.py:51-81](), [googlehydrology/utils/samplingutils.py:24-74](), [googlehydrology/modelzoo/head.py:1-50]()

---
**Sources:**
*   `googlehydrology/modelzoo/basemodel.py`: [24-120]()
*   `googlehydrology/modelzoo/__init__.py`: [25-50]()
*   `googlehydrology/utils/samplingutils.py`: [24-150]()
*   `docs/source/api/googlehydrology.modelzoo.rst`: [1-24]()

---

