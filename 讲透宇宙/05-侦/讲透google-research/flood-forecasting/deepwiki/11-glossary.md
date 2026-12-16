<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/flood-forecasting · page 11 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/usage/config.rst](docs/source/usage/config.rst)
- [docs/source/usage/models.rst](docs/source/usage/models.rst)
- [docs/source/usage/quickstart.rst](docs/source/usage/quickstart.rst)
- [googlehydrology/datasetzoo/multimet.py](googlehydrology/datasetzoo/multimet.py)
- [googlehydrology/datautils/scaler.py](googlehydrology/datautils/scaler.py)
- [googlehydrology/evaluation/tester.py](googlehydrology/evaluation/tester.py)
- [googlehydrology/modelzoo/__init__.py](googlehydrology/modelzoo/__init__.py)
- [googlehydrology/modelzoo/basemodel.py](googlehydrology/modelzoo/basemodel.py)
- [googlehydrology/modelzoo/fc.py](googlehydrology/modelzoo/fc.py)
- [googlehydrology/modelzoo/handoff_forecast_lstm.py](googlehydrology/modelzoo/handoff_forecast_lstm.py)
- [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py](googlehydrology/modelzoo/mean_embedding_forecast_lstm.py)
- [googlehydrology/training/basetrainer.py](googlehydrology/training/basetrainer.py)
- [googlehydrology/utils/config.py](googlehydrology/utils/config.py)
- [googlehydrology/utils/samplingutils.py](googlehydrology/utils/samplingutils.py)
- [test/test_scaler.py](test/test_scaler.py)

</details>



This page provides definitions for codebase-specific terms, domain jargon, and key architectural concepts within the OpenHydroNet repository.

## Domain & Hydrological Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Basin** | A geographical area (catchment) where all surface water drains to a common point. Identified by a unique string ID. | [googlehydrology/datautils/utils.py:40-40]() |
| **Hindcast** | The historical period leading up to the forecast issue time. Used to establish the "state" of the basin. | [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:43-44]() |
| **Forecast** | The future period for which streamflow is predicted, typically driven by meteorological forcing forecasts. | [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:45-46]() |
| **Lead Time** | The number of time steps into the future for which a forecast is generated. | [googlehydrology/datasetzoo/multimet.py:61-61]() |
| **Issue Time** | The specific point in time when a forecast is generated (the boundary between hindcast and forecast). | [googlehydrology/modelzoo/handoff_forecast_lstm.py:33-33]() |
| **Static Attributes** | Time-invariant catchment characteristics (e.g., area, soil type, slope). | [googlehydrology/datasetzoo/multimet.py:162-162]() |
| **Dynamics** | Time-varying input features, such as precipitation or temperature (forcings). | [googlehydrology/datasetzoo/multimet.py:172-172]() |

Sources: [googlehydrology/datasetzoo/multimet.py:1-200](), [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:32-60](), [googlehydrology/modelzoo/handoff_forecast_lstm.py:27-53]()

---

## Codebase Entities & Abbreviations

### Data Pipeline Concepts

*   **`Caravan`**: A standardized dataset for hydrology. The codebase supports the NetCDF version (`Caravan-nc`). [googlehydrology/datasetzoo/multimet.py:34-37]()
*   **`MultiMet`**: The primary dataset class for handling forecast-specific data, including hindcast/forecast forcing splits. [googlehydrology/datasetzoo/multimet.py:119-123]()
*   **`Scaler`**: A utility class that calculates, saves, and applies normalization statistics (mean, std, min/max) for features. [googlehydrology/datautils/scaler.py:74-92]()
*   **`_obs` / `_sim`**: Suffixes used in the `Scaler` to distinguish between observed target variables and simulated model outputs. [googlehydrology/datautils/scaler.py:154-161]()

### Model Architecture Components

*   **`BaseModel`**: The abstract parent class for all neural network architectures in the repository. [googlehydrology/modelzoo/basemodel.py:1-50]()
*   **`FC`**: A multi-layer Fully Connected (dense) network utility used for embeddings and heads. [googlehydrology/modelzoo/fc.py:1-100]()
*   **`Head`**: The final output layer of the model (e.g., `Regression`, `CMAL`). [googlehydrology/modelzoo/head.py:1-50]()
*   **`CMAL`**: Countable Mixture of Asymmetric Laplacians. A probabilistic head used for uncertainty estimation. [googlehydrology/utils/samplingutils.py:62-63]()
*   **`MCD`**: Monte-Carlo Dropout. A technique for estimating uncertainty by keeping dropout active during inference. [googlehydrology/utils/samplingutils.py:68-68]()

### Natural Language to Code Entity Mapping

The following diagram maps high-level hydrological forecasting concepts to their specific class and file implementations.

**Forecasting Concept Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Hydrological Model"]
        B["Historical Inputs"]
        C["Future Forcings"]
        D["Uncertainty Estimation"]
    end

    subgraph "Code Entity Space"
        A --> E["BaseModel [googlehydrology/modelzoo/basemodel.py]"]
        B --> F["hindcast_inputs [googlehydrology/utils/config.py]"]
        C --> G["forecast_inputs [googlehydrology/utils/config.py]"]
        D --> H["CMALHead [googlehydrology/modelzoo/head.py]"]
        D --> I["sample_mcd [googlehydrology/utils/samplingutils.py]"]
    end
```
Sources: [googlehydrology/modelzoo/basemodel.py:1-30](), [googlehydrology/utils/config.py:1-100](), [googlehydrology/utils/samplingutils.py:62-74]()

---

## Configuration & Training Terms

*   **`Config`**: The central object that parses YAML files into typed attributes (e.g., converting strings to `Path` or `Timestamp`). [googlehydrology/utils/config.py:64-84]()
*   **`Run Directory (run_dir)`**: The filesystem location where model weights (`.pt`), logs (`output.log`), and configuration snapshots are stored. [googlehydrology/training/basetrainer.py:81-87]()
*   **`Handoff`**: The process of passing LSTM hidden/cell states from a hindcast encoder to a forecast decoder. [googlehydrology/modelzoo/handoff_forecast_lstm.py:31-35]()
*   **`Overlap`**: A period where both hindcast and forecast models produce outputs, often used for regularization. [googlehydrology/modelzoo/handoff_forecast_lstm.py:45-50]()
*   **`Finetuning`**: Training only specific sub-modules (e.g., `static_embedding_fc`) while keeping others frozen. [googlehydrology/training/basetrainer.py:149-165]()

**Training Workflow Mapping**
```mermaid
graph LR
    subgraph "Training Lifecycle"
        Step1["Initialization"]
        Step2["Optimization"]
        Step3["Checkpointing"]
    end

    subgraph "Code Implementation"
        Step1 --> J["BaseTrainer.initialize_training() [googlehydrology/training/basetrainer.py]"]
        Step2 --> K["get_optimizer() [googlehydrology/training/__init__.py]"]
        Step3 --> L["BaseTrainer.save_weights() [googlehydrology/training/basetrainer.py]"]
    end
```
Sources: [googlehydrology/training/basetrainer.py:49-190](), [googlehydrology/utils/config.py:104-131]()

---

## Evaluation & Metrics

*   **`Tester`**: Classes (`RegressionTester`, `UncertaintyTester`) responsible for running inference and calculating metrics. [googlehydrology/evaluation/tester.py:60-65]()
*   **`NSE`**: Nash-Sutcliffe Efficiency. A standard hydrological metric for predictive power. [googlehydrology/evaluation/metrics.py:1-50]()
*   **`KGE`**: Kling-Gupta Efficiency. A metric decomposing model performance into correlation, bias, and variability. [googlehydrology/evaluation/metrics.py:1-50]()
*   **`Sample Reduction`**: The method (`mean` or `median`) used to collapse multiple probabilistic samples into a single point prediction. [googlehydrology/utils/config.py:43-48]()

Sources: [googlehydrology/evaluation/tester.py:60-90](), [googlehydrology/utils/config.py:43-48]()