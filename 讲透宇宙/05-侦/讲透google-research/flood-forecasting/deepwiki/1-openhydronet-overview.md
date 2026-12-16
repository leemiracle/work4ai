<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/flood-forecasting · page 1 OpenHydroNet Overview · fetched 2026-11-24 -->

# OpenHydroNet Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/source/usage/config.rst](docs/source/usage/config.rst)
- [docs/source/usage/models.rst](docs/source/usage/models.rst)
- [docs/source/usage/quickstart.rst](docs/source/usage/quickstart.rst)
- [googlehydrology/__about__.py](googlehydrology/__about__.py)

</details>



OpenHydroNet (the `googlehydrology` package) provides an open-source implementation of the state-of-the-art hydrological models powering **Google FloodHub** [README.md:1-3](). It is designed for riverine flood forecasting at a global scale, offering tools to train, evaluate, and deploy deep learning models for streamflow prediction [README.md:7-9]().

## Relationship to Google FloodHub and NeuralHydrology

OpenHydroNet is a heavily modified fork of the [NeuralHydrology](https://github.com/neuralhydrology/neuralhydrology) library [README.md:9-10](). While it retains the flexible configuration and training patterns of its predecessor, it introduces specialized architectures and data pipelines optimized for real-time forecasting:

*   **Production Lineage**: It includes the exact architectures used in Google's operational systems, such as the `MeanEmbeddingForecastLSTM` (current production) and the `HandoffForecastLSTM` (former production) [README.md:23-35]().
*   **Forecast Focus**: Unlike standard rainfall-runoff models that predict a single time step, OpenHydroNet is built to handle forecast sequences and "issue times," bridging the gap between historical hindcasts and future predictions [docs/source/usage/models.rst:29-35]().

### System Architecture Overview

The following diagram illustrates how the primary system components interact to transform raw hydrological data into flood forecasts.

**System Data Flow and Components**
```mermaid
graph TD
    subgraph "Input Space"
        ["Caravan NetCDF"] -- "Static/Target Data" --> [Loader]
        ["MultiMet GCS"] -- "Forcing Data" --> [Loader]
    end

    subgraph "Core Package (googlehydrology)"
        [Loader] --> ["BaseDataLoader"]
        ["BaseDataLoader"] -- "Batched Tensors" --> ["BaseTrainer"]
        ["BaseTrainer"] -- "Optimizes" --> ["BaseModel"]
        ["BaseModel"] -- "Inference" --> ["BaseTester"]
    end

    subgraph "Output Space"
        ["BaseTester"] -- "Metrics (NSE, KGE)" --> ["test_metrics.csv"]
        ["BaseTester"] -- "Predictions" --> ["test_results.zarr"]
    end

    ["YAML Config"] -- "Orchestrates" --> ["run.py"]
    ["run.py"] --> ["BaseTrainer"]
    ["run.py"] --> ["BaseTester"]
```
Sources: [README.md:95-119](), [docs/source/usage/quickstart.rst:131-143](), [docs/source/usage/models.rst:21-23]()

## Key Capabilities

*   **Global Scalability**: Utilizes the **Caravan** dataset and **MultiMet** forcing data (accessed via Google Cloud Storage) to support modeling across thousands of global basins [README.md:76-94]().
*   **Advanced Architectures**: Supports dual-LSTM setups with specialized embedding networks to handle missing input data and state transitions [README.md:23-35]().
*   **Probabilistic Forecasting**: Implements the **CMAL** (Countable Mixture of Asymmetric Laplacians) head for uncertainty estimation [docs/source/usage/models.rst:14-17]().
*   **Fine-Tuning**: Features built-in support for freezing specific `module_parts` to adapt global models to local basin characteristics [docs/source/usage/models.rst:54-57]().

## Major Subsystems

### 1. Configuration System
The entire lifecycle of an experiment—from data paths to model hyperparameters—is governed by YAML configuration files [docs/source/usage/config.rst:1-5](). The system supports dynamic interpolation (e.g., `{random_name}`) and comprehensive validation of hydrological parameters [docs/source/usage/config.rst:10-11]().

For details, see [Configuration System](#2).

### 2. Model Zoo
The `googlehydrology.modelzoo` contains the core neural network implementations. All models inherit from a common `BaseModel` and define `module_parts` to enable granular control during training and fine-tuning [docs/source/usage/models.rst:21-23, 54-57]().

| Model Entity | Description | Status |
| :--- | :--- | :--- |
| `MeanEmbeddingForecastLSTM` | Uses separate embeddings and masked means for hindcast/forecast inputs. | **Current Production** [README.md:23-27]() |
| `HandoffForecastLSTM` | Uses a non-linear handoff network to transfer state between LSTMs. | **Former Production** [README.md:30-34]() |
| `Regression` | Single-layer head for deterministic point predictions. | Supported [docs/source/usage/models.rst:10-12]() |
| `CMAL` | Mixture density head for probabilistic output. | Supported [docs/source/usage/models.rst:14-16]() |

For details, see [Model Zoo](#4).

### 3. Execution Entry Points
The package exposes a unified CLI via `run.py` to handle different stages of the machine learning workflow [README.md:97-98]().

**CLI Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Entry Point: run.py"
        ["run train"] -- "Calls" --> ["BaseTrainer.train()"]
        ["run evaluate"] -- "Calls" --> ["BaseTester.evaluate()"]
        ["run infer"] -- "Calls" --> ["BaseTester.evaluate(inference_mode=True)"]
    end

    subgraph "Execution Logic"
        ["BaseTrainer.train()"] --> ["Checkpoints (.pt)"]
        ["BaseTester.evaluate()"] --> ["Metrics & Zarr Storage"]
    end
```
Sources: [README.md:99-119](), [docs/source/usage/config.rst:37-38]()

## Navigation

*   **[Getting Started](#1.1)**: Step-by-step guide for installation, environment setup (Conda), and running your first model [docs/source/usage/quickstart.rst:1-5]().
*   **[Repository Layout](#1.2)**: A map of the codebase to help you find datasets, tools, and model implementations [README.md:123-132]().

Sources: [README.md:1-145](), [docs/source/usage/config.rst:1-103](), [docs/source/usage/quickstart.rst:1-172](), [docs/source/usage/models.rst:1-134]()

---

