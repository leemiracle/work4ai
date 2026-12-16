<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/flood-forecasting · page 2 Configuration System · fetched 2026-11-24 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/usage/config.rst](docs/source/usage/config.rst)
- [docs/source/usage/models.rst](docs/source/usage/models.rst)
- [googlehydrology/utils/config.py](googlehydrology/utils/config.py)

</details>



The **Configuration System** is the central nervous system of the OpenHydroNet repository. It manages experiment parameters, model architectures, and data paths through a combination of YAML files and a robust `Config` class. This system ensures reproducibility by capturing the exact state of an experiment and allows for dynamic parameter interpolation.

### Configuration Lifecycle

Experiments are defined in YAML files and processed into a `Config` object. This object is then passed to every major component (Trainer, Model, Dataset, Tester) to govern their behavior.

1.  **Definition**: A user creates a `.yml` file (e.g., `tutorial/config.yml`) [docs/source/usage/config.rst:5]().
2.  **Parsing**: The `Config` class reads the file, converts paths to `pathlib.Path` objects, and dates to `pd.Timestamp` [googlehydrology/utils/config.py:64-69]().
3.  **Validation**: Unless `dev_mode` is enabled, the system validates that all keys in the YAML correspond to known parameters [googlehydrology/utils/config.py:100-101]().
4.  **Interpolation**: Placeholders like `{batch_size}` or `{random_name}` in the `experiment_name` are resolved into actual values [googlehydrology/utils/config.py:104-118]().
5.  **Persistence**: The finalized configuration is dumped into the experiment's run directory as `config.yml` for future reference and evaluation [googlehydrology/utils/config.py:143-158]().

### System Architecture

The following diagram illustrates how the YAML configuration maps to internal code entities and how it flows through the system.

**Configuration Data Flow**
```mermaid
graph TD
    YAML["YAML File (e.g. tutorial/config.yml)"] -->|Load| C["Config Class (utils/config.py)"]
    C -->|Instantiate| BT["BaseTrainer (training/basetrainer.py)"]
    C -->|Instantiate| GM["get_model (modelzoo/__init__.py)"]
    C -->|Instantiate| DS["Dataset (datasetzoo/multimet.py)"]
    
    subgraph "Internal Entities"
        C -.-> ES["EmbeddingSpec (Dataclass)"]
        C -.-> WI["WeightInitOpt (Enum)"]
        C -.-> TSR["TesterSamplesReduction (Enum)"]
    end

    BT -->|Saves| DUMP["config.yml (Run Directory)"]
```
*Sources: [googlehydrology/utils/config.py:50-64](), [googlehydrology/utils/config.py:143-158](), [docs/source/usage/models.rst:58-59]()*

### Key Components

The configuration system relies on several specialized structures to handle complex hydrological modeling parameters:

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Parsing Engine** | `Config` class | Main entry point for loading, validating, and interpolating configurations [googlehydrology/utils/config.py:64](). |
| **Network Specs** | `EmbeddingSpec` | Dataclass defining layers, activations, and dropout for embedding sub-networks [googlehydrology/utils/config.py:50-55](). |
| **Initialization** | `WeightInitOpt` | Enum for selecting initialization strategies like `lstm-ih-xavier` or `fc-xavier` [googlehydrology/utils/config.py:34-40](). |
| **Caching** | `Cache` | Dataclass for managing opportunistic data caching and byte limits [googlehydrology/utils/config.py:58-62](). |
| **Reduction** | `TesterSamplesReduction` | Enum for reducing probabilistic samples (e.g., `mean`, `median`) during evaluation [googlehydrology/utils/config.py:43-48](). |

### Configuration Mapping

The configuration system bridges the gap between high-level user intentions (Natural Language Space) and specific code implementations (Code Entity Space).

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (YAML Keys)"
        model["'model'"]
        head["'head'"]
        reg["'regularization'"]
        opt["'optimizer'"]
    end

    subgraph "Code Entity Space"
        model --> HFL["HandoffForecastLSTM (modelzoo/handoff_forecast_lstm.py)"]
        model --> MEF["MeanEmbeddingForecastLSTM (modelzoo/mean_embedding_forecast_lstm.py)"]
        head --> CMAL["CMAL Head (modelzoo/head.py)"]
        reg --> FOR["ForecastOverlapMSERegularization (training/regularization.py)"]
        opt --> ADW["torch.optim.AdamW"]
    end
```
*Sources: [docs/source/usage/config.rst:43-48](), [docs/source/usage/config.rst:85-88](), [docs/source/usage/models.rst:25-49]()*

### Detailed Documentation

For deeper technical details, refer to the following child pages:

*   **[Config Class Internals](#2.1)**: Explains the internal logic of `googlehydrology/utils/config.py`, including the parsing lifecycle, type conversions for paths and timestamps, and the experiment name interpolation logic.
*   **[YAML Configuration Reference](#2.2)**: A comprehensive guide to every available YAML parameter, including training hyperparameters, model architecture settings, and data period definitions.

*Sources: [googlehydrology/utils/config.py:1-141](), [docs/source/usage/config.rst:1-105]()*

---

