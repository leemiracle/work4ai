# Page: OpenHydroNet Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-ci.yml](.github/workflows/docs-ci.yml)
- [.github/workflows/package-install.yml](.github/workflows/package-install.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/pytest-ci.yml](.github/workflows/pytest-ci.yml)
- [README.md](README.md)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/tutorial/tutorial.rst](docs/source/tutorial/tutorial.rst)
- [docs/source/usage/quickstart.rst](docs/source/usage/quickstart.rst)
- [environments/conda.yml](environments/conda.yml)
- [environments/rtd_requirements.txt](environments/rtd_requirements.txt)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tutorial/OpenHydroNet_Tutorial.ipynb](tutorial/OpenHydroNet_Tutorial.ipynb)
- [tutorial/backend.py](tutorial/backend.py)
- [tutorial/configs/finetune-config.yml](tutorial/configs/finetune-config.yml)
- [tutorial/configs/train-config.yml](tutorial/configs/train-config.yml)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/config.yml](tutorial/model-runs/5-basin-example/finetune-camels_13235000/config.yml)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/events.out.tfevents.1770201457.googlehydrology-tutorial.289774.0](tutorial/model-runs/5-basin-example/finetune-camels_13235000/events.out.tfevents.1770201457.googlehydrology-tutorial.289774.0)

</details>



This page provides a step-by-step guide for new users to set up the OpenHydroNet environment, obtain necessary hydrological datasets, and execute the primary workflows for training and evaluating flood forecasting models.

## Installation and Environment Setup

OpenHydroNet requires a Python environment with specific dependencies, including PyTorch and CUDA for GPU acceleration. The recommended approach is using **Conda** to ensure dependency versions match the development environment [README.md:37-39](), [docs/source/usage/quickstart.rst:43-43]().

### 1. Create the Conda Environment
The repository includes a `conda.yml` file that specifies all required packages, including `pytorch`, `xarray`, `dask`, and `gcsfs` [environments/conda.yml:18-63]().

```bash
# From the repository root
conda env create -f environments/conda.yml
conda activate googlehydrology
```

### 2. Install the Package
To ensure the `run` command is available globally and that local code changes are reflected immediately, install the package in **editable mode** [README.md:52-59](), [docs/source/usage/quickstart.rst:64-73]().

```bash
pip install -e .
```

The installation registers two primary console scripts: `run` and `schedule-runs` [setup.py:51-56]().

### System Environment to Code Entity Mapping

The following diagram maps the installation components to the underlying configuration and entry points.

**Installation Data Flow**
```mermaid
graph TD
    subgraph "Local Environment"
        ENV["conda activate googlehydrology"]
        PIP["pip install -e ."]
    end

    subgraph "Repository Entities"
        CONDA_YML["environments/conda.yml"]
        SETUP_PY["setup.py"]
        RUN_PY["googlehydrology/run.py"]
        SCHED_PY["googlehydrology/run_scheduler.py"]
    end

    CONDA_YML --> ENV
    SETUP_PY --> PIP
    PIP -->|Registers| RUN_CMD["run CLI"]
    PIP -->|Registers| SCHED_CMD["schedule-runs CLI"]
    RUN_CMD -->|Calls| RUN_PY
    SCHED_CMD -->|Calls| SCHED_PY
```
Sources: [environments/conda.yml:18-18](), [setup.py:51-56](), [docs/source/usage/quickstart.rst:52-56]().

---

## Data Acquisition

OpenHydroNet relies on two main data sources: **Caravan** (for streamflow and catchment attributes) and **MultiMet** (for meteorological forcings).

### Caravan Dataset (NetCDF)
The model logic is optimized for the NetCDF version of Caravan. The CSV version is significantly slower and not recommended for standard training [docs/source/usage/quickstart.rst:88-89]().

1. Download `Caravan-nc.tar.gz` from the [Zenodo repository](https://doi.org/10.5281/zenodo.6522634) [README.md:82-83]().
2. Unpack it to a local directory:
   ```bash
   mkdir -p ~/data/
   tar -xvzf Caravan-nc.tar.gz -C ~/data/
   ```

### MultiMet Forcing Data
MultiMet data contains multiple meteorological products (e.g., HRES, IMERG, CPC). This data is hosted on **Google Cloud Storage** and accessed lazily during runtime via `gcsfs` [README.md:91-94](), [docs/source/usage/quickstart.rst:99-102]().

*   **GCS Path:** `gs://caravan-multimet/v1.1`
*   **Requirement:** Ensure your environment has network access to GCS.

---

## The `run` CLI Entry Points

The `run` command is the central interface for the repository. It supports several execution modes defined in `googlehydrology/run.py` [README.md:97-98]().

| Mode | Description | Key Argument |
| :--- | :--- | :--- |
| `train` | Starts a new training run from scratch using a YAML config. | `--config-file` |
| `evaluate` | Calculates metrics (NSE, KGE) on a test set using a trained model. | `--run-dir` |
| `infer` | Generates predictions (hydrographs) without skipping NaN observations. | `--run-dir` |
| `finetune` | Loads a pre-trained model and continues training on a specific subset. | `--config-file` |

### Data Flow for CLI Operations

This diagram illustrates how the `run` CLI interacts with configuration files and the data directories.

**CLI Execution Flow**
```mermaid
graph LR
    subgraph "CLI Entry"
        CLI["run [mode]"]
    end

    subgraph "Configuration & Data"
        YAML["tutorial/configs/train-config.yml"]
        CARAVAN["Local Caravan NetCDF"]
        MULTIMET["GCS: gs://caravan-multimet/"]
    end

    subgraph "Output"
        RUN_DIR["run_dir/ (Weights, Logs, Metrics)"]
    end

    CLI -->|Parses| YAML
    YAML -->|Points to| CARAVAN
    YAML -->|Points to| MULTIMET
    CLI -->|Executes| MODE{"Mode?"}
    MODE -->|train| TRAIN["BaseTrainer.train()"]
    MODE -->|evaluate| TEST["BaseTester.evaluate()"]
    TRAIN --> RUN_DIR
    TEST --> RUN_DIR
```
Sources: [googlehydrology/run.py](), [tutorial/configs/train-config.yml:21-62](), [README.md:99-119]().

---

## Quickstart Tutorial

For a hands-on introduction, a tutorial notebook is provided in `tutorial/OpenHydroNet_Tutorial.ipynb`. It uses a "toy" dataset of 5 basins to demonstrate the full pipeline [README.md:61-69](), [docs/source/tutorial/tutorial.rst:42-43]().

### Steps to Run the Tutorial Locally:
1.  **Configure Paths:** Open `tutorial/configs/train-config.yml` and update `run_dir`, `targets_data_dir`, and `statics_data_dir` to point to your local paths [tutorial/configs/train-config.yml:29-62]().
2.  **Train:** Run the initial training:
    ```bash
    run train --config-file tutorial/configs/train-config.yml
    ```
3.  **Evaluate:** Generate performance metrics:
    ```bash
    run evaluate --run-dir tutorial/model-runs/5-basin-example/
    ```
4.  **Fine-Tune:** Adapt the model to a specific basin (e.g., for outlier basins) [README.md:68-69]():
    ```bash
    run finetune --config-file tutorial/configs/finetune-config.yml
    ```

### Key Concepts in the Tutorial
*   **Dataset Splits:** The tutorial uses a 5-basin training set and an 8-basin test set (including 3 "ungauged" basins) [docs/source/usage/quickstart.rst:110-117]().
*   **Static Attributes:** It explores how `static_attributes_fc` layers can be fine-tuned to improve performance on basins with unique characteristics [docs/source/tutorial/tutorial.rst:39-41]().
*   **Forcing Diversity:** The configuration demonstrates using `union_mapping` to fill gaps in meteorological products using ERA5-Land as a fallback [tutorial/configs/train-config.yml:110-120]().

Sources: [README.md:61-72](), [docs/source/usage/quickstart.rst:108-173](), [tutorial/configs/train-config.yml:1-174]().

---

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/docs-ci.yml](.github/workflows/docs-ci.yml)
- [.github/workflows/package-install.yml](.github/workflows/package-install.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/pytest-ci.yml](.github/workflows/pytest-ci.yml)
- [.gitignore](.gitignore)
- [CODEOWNERS](CODEOWNERS)
- [README.md](README.md)
- [docs/source/usage/quickstart.rst](docs/source/usage/quickstart.rst)
- [setup.py](setup.py)

</details>



This page provides a comprehensive map of the OpenHydroNet repository. It details the organization of source code, configuration files, environment definitions, and developer tools, helping contributors navigate the codebase and understand the relationship between different subsystems.

## High-Level Directory Structure

The repository is organized into functional blocks that separate the core library logic from experiment configurations, documentation, and testing infrastructure.

| Directory | Purpose |
| :--- | :--- |
| `googlehydrology/` | The core Python package containing the library source code. |
| `test/` | Integration and unit tests for verifying model logic and data pipelines. |
| `example-configs/` | Reference YAML files for replicating FloodHub models and benchmarks. |
| `tutorial/` | Interactive Jupyter notebooks and sample data for onboarding. |
| `environments/` | Conda and Pip dependency specifications for different platforms. |
| `docs/` | Sphinx source files for the official documentation. |
| `tools/` | Utility scripts for profiling, cross-validation, and basin list management. |

Sources: [README.md:123-145](), [setup.py:31-39]()

## Core Library (`googlehydrology/`)

The `googlehydrology/` directory contains the primary implementation of the flood forecasting system. It is structured to follow the data flow from raw inputs to trained model outputs.

### Codebase Organization Diagram
The following diagram maps the logical subsystems to their physical locations within the `googlehydrology/` package.

```mermaid
graph TD
    subgraph "googlehydrology/ Package"
        RUN["run.py (CLI Entry)"]
        SCHED["run_scheduler.py (Multi-GPU)"]
        
        subgraph "Data Pipeline"
            DZ["datasetzoo/ (Caravan/MultiMet)"]
            DU["datautils/ (Scaler/Validation)"]
        end
        
        subgraph "Model Architecture"
            MZ["modelzoo/ (LSTMs/Heads)"]
        end
        
        subgraph "Training & Evaluation"
            TR["training/ (Trainer/Loss)"]
            EV["evaluation/ (Tester/Metrics)"]
        end
        
        subgraph "Support"
            UT["utils/ (Config/Memory)"]
        end
    end

    RUN --> UT
    RUN --> TR
    RUN --> EV
    TR --> DZ
    TR --> MZ
    EV --> DZ
    EV --> MZ
    DZ --> DU
```
Sources: [setup.py:31-39](), [googlehydrology/run.py:1-56](), [googlehydrology/run_scheduler.py:1-53]()

### Key Subpackages
*   **`datasetzoo/`**: Contains specialized loaders for the Caravan dataset and MultiMet forcing data. [setup.py:33]().
*   **`datautils/`**: Implements feature normalization (`scaler.py`) and data integrity checks. [setup.py:34]().
*   **`modelzoo/`**: Houses the core architectures, including `MeanEmbeddingForecastLSTM` and `HandoffForecastLSTM`. [setup.py:36]().
*   **`training/`**: Contains the `BaseTrainer`, loss functions, and experiment logging utilities. [setup.py:37]().
*   **`evaluation/`**: Implements the `BaseTester` and the hydrological metrics suite. [setup.py:38]().
*   **`utils/`**: Core utilities for YAML configuration parsing and system-level helpers. [setup.py:35]().

## Configuration and Tutorials

The repository provides extensive resources for running experiments and learning the system.

*   **`example-configs/`**: Contains pre-defined YAML files such as `floodhub-settings-config.yml` (replicating the 2025 operational model) and `handoff-forecast-lstm-config.yml` (replicating the 2024 *Nature* paper). [README.md:130-145]().
*   **`tutorial/`**: Provides the `OpenHydroNet_Tutorial.ipynb` and a small sample of the Caravan dataset in NetCDF format (`tutorial/data/Caravan-nc`) to allow users to run models immediately without downloading the full multi-GB dataset. [README.md:61-83]().

## Environment and Infrastructure

OpenHydroNet uses several files to manage dependencies and automation.

### Dependency Management
The `environments/` directory contains:
*   `conda.yml`: The primary environment definition for GPU-enabled training. [README.md:46]().
*   `environment_cpu.yml`: A lightweight version used for CI/CD testing on GitHub Actions. [.github/workflows/pytest-ci.yml:42]().
*   `rtd_requirements.txt`: Minimal requirements for building documentation on ReadTheDocs. [docs/source/usage/quickstart.rst:61]().

### CI/CD Workflows
The `.github/workflows/` directory automates the development lifecycle:
*   `pytest-ci.yml`: Runs the test suite on Ubuntu, macOS, and Windows. [.github/workflows/pytest-ci.yml:33]().
*   `docs-ci.yml`: Validates Sphinx documentation builds. [.github/workflows/docs-ci.yml:15]().
*   `package-install.yml`: Verifies that the package can be installed via `pip`. [.github/workflows/package-install.yml:15]().
*   `publish-pypi.yml`: Automates releases to PyPI when a new tag is created. [.github/workflows/publish-pypi.yml:16]().

## Data Flow and Execution Mapping

The following diagram bridges the high-level user commands to the specific code entities that handle the data flow.

```mermaid
sequenceDiagram
    participant CLI as "run.py (CLI)"
    participant CFG as "utils/config.py"
    participant DL as "datasetzoo/multimet.py"
    participant MD as "modelzoo/base.py"
    participant TR as "training/basetrainer.py"

    Note over CLI, TR: Execution Flow for 'run train'
    CLI->>CFG: "Config(yml_path)"
    CFG-->>CLI: "config_object"
    CLI->>DL: "get_dataset(config)"
    DL-->>CLI: "torch.utils.data.DataLoader"
    CLI->>MD: "get_model(config)"
    MD-->>CLI: "model_instance"
    CLI->>TR: "BaseTrainer(model, config)"
    TR->>TR: "initialize_training()"
    TR->>TR: "train_and_validate()"
```
Sources: [googlehydrology/run.py:54](), [setup.py:51-56](), [docs/source/usage/quickstart.rst:149-155]()

## Repository Metadata
*   **`setup.py`**: Defines the package name `googlehydrology`, versioning, and console script entry points (`run` and `schedule-runs`). [setup.py:28-56]().
*   **`CODEOWNERS`**: Lists the primary maintainers for the repository. [CODEOWNERS:1-5]().
*   **`.gitignore`**: Excludes build artifacts (`dist/`, `build/`), Python bytecode (`.pyc`), and IDE settings (`.vscode/`). [.gitignore:1-17]().

---

# Page: Configuration System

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

# Page: Config Class Internals

# Config Class Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.utils.config.rst](docs/source/api/googlehydrology.utils.config.rst)
- [docs/source/api/googlehydrology.utils.configutils.rst](docs/source/api/googlehydrology.utils.configutils.rst)
- [googlehydrology/utils/config.py](googlehydrology/utils/config.py)
- [googlehydrology/utils/configutils.py](googlehydrology/utils/configutils.py)
- [test/test_configutils.py](test/test_configutils.py)
- [test/test_datautils.py](test/test_datautils.py)

</details>



This page provides a deep dive into the `Config` class and its supporting structures located in `googlehydrology/utils/config.py`. The configuration system is responsible for parsing YAML files, validating experiment parameters, handling type conversions, and interpolating dynamic experiment names.

## YAML Parsing Lifecycle

The `Config` class serves as the central hub for experiment parameters. It supports initialization from both file paths and dictionaries.

### Initialization and Flow
When a `Config` object is instantiated, it follows a strict sequence to ensure data integrity:
1.  **Input Resolution**: Detects if the input is a `pathlib.Path` or a `dict` [[googlehydrology/utils/config.py:90-98]]().
2.  **Parsing**: If a path is provided, it uses `ruamel.yaml` to load the file [[googlehydrology/utils/config.py:214-220]]().
3.  **Type Conversion**: Iterates through keys to convert strings to specific Python types (Paths, Timestamps) based on naming conventions [[googlehydrology/utils/config.py:228-258]]().
4.  **Validation**: Unless `dev_mode` is enabled, it validates that all keys in the YAML correspond to known properties of the `Config` class [[googlehydrology/utils/config.py:100-101]]().
5.  **Name Interpolation**: Dynamically generates the `experiment_name` by replacing placeholders [[googlehydrology/utils/config.py:104-131]]().

### Data Flow Diagram: YAML to Config Object
This diagram illustrates how raw YAML data is transformed into the structured `Config` entity used by the trainers and testers.

```mermaid
graph TD
    subgraph "Natural Language / File Space"
        YAML["config.yml"]
        DictInput["Python Dictionary"]
    end

    subgraph "Code Entity Space (googlehydrology/utils/config.py)"
        ConfigClass["class Config"]
        ReadParse["_read_and_parse_config()"]
        ParseCfg["_parse_config()"]
        CheckKeys["_check_cfg_keys()"]
        Interp["Experiment Name Interpolation"]
    end

    YAML --> ReadParse
    DictInput --> ParseCfg
    ReadParse --> ParseCfg
    ParseCfg --> CheckKeys
    CheckKeys --> Interp
    Interp --> ConfigClass
```
Sources: [[googlehydrology/utils/config.py:64-131]](), [[googlehydrology/utils/config.py:214-261]]()

## Type Conversion and Dataclasses

The `Config` class automatically handles type casting for specific key patterns to simplify downstream usage.

### Automatic Type Conversion Rules
| Key Pattern | Target Type | Implementation Detail |
| :--- | :--- | :--- |
| Ends with `_dir`, `_path`, `_file`, `_files` | `pathlib.Path` | Converted via `Path(val).expanduser()` [[googlehydrology/utils/config.py:230-244]]() |
| Ends with `_date` | `pd.Timestamp` | Expected format `DD/MM/YYYY` [[googlehydrology/utils/config.py:246-258]]() |

### Helper Dataclasses and Enums
The module defines several `pydantic` dataclasses and enums to enforce structure on complex configuration blocks:

*   **`EmbeddingSpec`**: Defines the architecture for feature embeddings, including hidden layers, activation functions, and dropout rates [[googlehydrology/utils/config.py:50-56]]().
*   **`Cache`**: Configures data caching settings, including a default `byte_limit` of 2GB [[googlehydrology/utils/config.py:58-62]]().
*   **`WeightInitOpt`**: Enum for weight initialization strategies like `LSTM_IH_XAVIER` or `FC_XAVIER` [[googlehydrology/utils/config.py:33-40]]().
*   **`TesterSamplesReduction`**: Enum for reducing probabilistic samples during evaluation, supporting `MEAN` and `MEDIAN` [[googlehydrology/utils/config.py:42-48]]().

Sources: [[googlehydrology/utils/config.py:33-62]](), [[googlehydrology/utils/config.py:228-258]]()

## Experiment Name Interpolation

The `experiment_name` parameter in the YAML can contain dynamic placeholders. The `Config` class resolves these during initialization.

### Placeholder Resolution Logic
1.  **Config Keys**: Any key ending in `_date` is formatted as `YYYY-MM-DD` and injected into the name [[googlehydrology/utils/config.py:108-115]]().
2.  **Random Names**: The placeholder `{random_name}` is replaced by a string generated by `create_random_name()`, which combines a random adjective and a random noun (e.g., "gentle_otter") [[googlehydrology/utils/config.py:116]](), [[googlehydrology/utils/config.py:289-325]]().
3.  **Sanitization**: To ensure cross-platform compatibility (Windows/Linux), special characters like `< > : " / \ | ? *` are replaced with underscores, and spaces are removed [[googlehydrology/utils/config.py:124-129]]().

Sources: [[googlehydrology/utils/config.py:104-131]](), [[googlehydrology/utils/config.py:289-325]]()

## Key Validation and Utilities

### Validation Mechanism
The `_check_cfg_keys` method ensures that the YAML does not contain typos or unsupported parameters. It compares the keys in the provided dictionary against:
1.  The properties defined in the `Config` class.
2.  A list of `_metadata_keys` (e.g., `package_version`, `commit_hash`) [[googlehydrology/utils/config.py:88]]().
3.  Internal `_cfg` storage.

If an unknown key is found and `dev_mode` is False, a `ValueError` is raised [[googlehydrology/utils/config.py:263-286]]().

### Feature List Utilities
In `googlehydrology/utils/configutils.py`, helper functions manage the complex lists of input features often found in hydrological configurations:

*   **`flatten_feature_list()`**: Flattens nested lists or dictionaries of features into a single list of strings [[googlehydrology/utils/configutils.py:20-29]]().
*   **`group_features_list()`**: Groups features by their prefix (the string before the first underscore). For example, `temp_max` and `temp_min` are grouped under the key `temp` [[googlehydrology/utils/configutils.py:32-53]]().

### Code Relationship: Validation and Utility Flow
This diagram shows how the `Config` class interacts with validation logic and external utility functions.

```mermaid
graph LR
    subgraph "Config Lifecycle"
        Init["Config.__init__"]
        Check["_check_cfg_keys()"]
        Interp["Interpolation Logic"]
    end

    subgraph "Utility Entities"
        Rand["create_random_name()"]
        Flatten["flatten_feature_list()"]
        Group["group_features_list()"]
    end

    Init --> Check
    Init --> Interp
    Interp -.-> Rand
    
    style Flatten stroke-dasharray: 5 5
    style Group stroke-dasharray: 5 5
```
Sources: [[googlehydrology/utils/config.py:101-116]](), [[googlehydrology/utils/config.py:263-286]](), [[googlehydrology/utils/configutils.py:20-53]]()

---

# Page: YAML Configuration Reference

# YAML Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/usage/config.rst](docs/source/usage/config.rst)
- [docs/source/usage/models.rst](docs/source/usage/models.rst)
- [example-configs/camels-multimet-handoff-forecast-lstm-config.yml](example-configs/camels-multimet-handoff-forecast-lstm-config.yml)
- [example-configs/camels-multimet-mean-embedding-forecast-lstm-config.yml](example-configs/camels-multimet-mean-embedding-forecast-lstm-config.yml)
- [example-configs/camels-us-531-basins-list.txt](example-configs/camels-us-531-basins-list.txt)
- [example-configs/floodhub-settings-config.yml](example-configs/floodhub-settings-config.yml)
- [example-configs/handoff-forecast-lstm-config.yml](example-configs/handoff-forecast-lstm-config.yml)
- [example-configs/multimet-basins-list-with-chirps.txt](example-configs/multimet-basins-list-with-chirps.txt)
- [example-configs/multimet-basins-list-without-chirps.txt](example-configs/multimet-basins-list-without-chirps.txt)
- [test/test_configs/forecast.test.yml](test/test_configs/forecast.test.yml)

</details>



This page provides a comprehensive technical reference for the YAML configuration parameters used to define experiments in the OpenHydroNet (googlehydrology) codebase. The configuration system allows for precise control over data sourcing, model architecture, training protocols, and evaluation metrics.

## Configuration Lifecycle and Structure

The configuration is parsed by the `Config` class, which handles type conversion (e.g., converting date strings to `pd.Timestamp` objects), path resolution, and parameter validation.

### Data Flow and Code Entity Association

The following diagram illustrates how YAML parameters map to specific code entities and control the execution flow.

**Diagram: Config-to-Code Mapping**
```mermaid
graph TD
    YAML["experiment_name: {random_name}"] --> Config["Config Class (googlehydrology/utils/config.py)"]
    Config --> |"Instantiates"| Model["BaseModel Factory (googlehydrology/modelzoo/__init__.py)"]
    Config --> |"Configures"| Dataset["Dataset Loader (googlehydrology/datasetzoo/multimet.py)"]
    Config --> |"Drives"| Trainer["BaseTrainer (googlehydrology/training/basetrainer.py)"]
    
    subgraph "Natural Language Space (YAML Keys)"
        model["'model'"]
        dataset["'dataset'"]
        loss["'loss'"]
        metrics["'metrics'"]
    end

    subgraph "Code Entity Space"
        M_Class["MeanEmbeddingForecastLSTM"]
        D_Class["MultimetDataset"]
        L_Class["CMALLoss"]
        Met_Func["calculate_metrics"]
    end

    model -.-> M_Class
    dataset -.-> D_Class
    loss -.-> L_Class
    metrics -.-> Met_Func
```
Sources: [docs/source/usage/config.rst:1-10](), [docs/source/usage/models.rst:50-59]()

---

## 1. General Experiment Settings

These settings define the identity and basic infrastructure of the run.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `experiment_name` | `str` | Unique identifier. Supports interpolation (e.g., `{batch_size}`) and `{random_name}` [docs/source/usage/config.rst:10-10](). |
| `run_dir` | `Path` | Output directory for weights and logs. Defaults to `./runs/` [docs/source/usage/config.rst:11-11](). |
| `seed` | `int` | Random seed for reproducibility [docs/source/usage/config.rst:21-21](). |
| `device` | `str` | Execution device: `cuda:0`, `cpu`, or `mps` [docs/source/usage/config.rst:22-22](). |
| `logging_level` | `str` | `DEBUG`, `INFO`, `WARNING`, `ERROR` [example-configs/floodhub-settings-config.yml:43-45](). |

Sources: [docs/source/usage/config.rst:7-24](), [example-configs/floodhub-settings-config.yml:33-53]()

---

## 2. Data Paths and Periods

Parameters defining where the Caravan/MultiMet data resides and which temporal windows are used for different experiment phases.

### File and Directory Paths
- `train_basin_file`: Path to a `.txt` file with one basin ID per line [docs/source/usage/config.rst:12-12]().
- `targets_data_dir`: Directory for streamflow observations [example-configs/camels-multimet-mean-embedding-forecast-lstm-config.yml:55-56]().
- `dynamics_data_dir`: Directory for meteorological forcings (supports `gs://` for GCS) [example-configs/floodhub-settings-config.yml:72-74]().
- `statics_data_dir`: Directory for static catchment attributes [example-configs/camels-multimet-mean-embedding-forecast-lstm-config.yml:57-58]().

### Temporal Settings
Dates must be provided in `DD/MM/YYYY` format [docs/source/usage/config.rst:15-15]().
- `train_start_date` / `train_end_date`: Learning window.
- `validation_start_date` / `validation_end_date`: Hyperparameter tuning window.
- `test_start_date` / `test_end_date`: Final evaluation window.

Sources: [docs/source/usage/config.rst:12-20](), [example-configs/floodhub-settings-config.yml:55-94]()

---

## 3. Model Architecture

Configuration for the neural network structure, including embeddings and prediction heads.

### Core Model Parameters
- `model`: Model class (e.g., `mean_embedding_forecast_lstm`, `handoff_forecast_lstm`) [docs/source/usage/config.rst:43-43]().
- `hidden_size`: Dimension of LSTM hidden states [docs/source/usage/config.rst:45-45]().
- `seq_length`: Historical lookback window in days [example-configs/handoff-forecast-lstm-config.yml:154-154]().
- `lead_time`: Number of future days to predict [example-configs/handoff-forecast-lstm-config.yml:157-157]().

### Embedding Network Settings
Defined as a dictionary for `statics_embedding`, `hindcast_embedding`, etc. [docs/source/usage/config.rst:71-80]().
- `type`: Only `fc` (fully-connected) is currently supported [docs/source/usage/config.rst:75-75]().
- `hiddens`: List of neurons per layer (e.g., `[100, 20]`) [docs/source/usage/config.rst:76-76]().
- `activation`: `tanh`, `sigmoid`, `linear`, or `relu` [docs/source/usage/config.rst:77-77]().

### Prediction Heads
- `head`: `regression` or `cmal` [docs/source/usage/config.rst:44-44]().
- **CMAL specific**: `n_distributions` (components), `n_samples` (MC samples), `negative_sample_handling` (`clip`, `truncate`, `none`) [docs/source/usage/config.rst:56-62]().

Sources: [docs/source/usage/config.rst:40-80](), [docs/source/usage/models.rst:6-49]()

---

## 4. Training Hyperparameters

Settings governing the optimization process.

**Diagram: Training Loop Interaction**
```mermaid
graph LR
    subgraph "Optimization Control"
        opt["'optimizer' (Adam/AdamW)"]
        lr["'initial_learning_rate'"]
        sched["'learning_rate_strategy'"]
    end
    
    subgraph "BaseTrainer Logic"
        loop["train_and_validate()"]
        grad["clip_gradient_norm"]
        noise["target_noise_std"]
    end

    opt --> loop
    lr --> loop
    sched --> loop
    grad --> loop
    noise --> loop
```
Sources: [docs/source/usage/config.rst:82-103](), [example-configs/camels-multimet-mean-embedding-forecast-lstm-config.yml:196-216]()

### Optimization Settings
- `optimizer`: PyTorch optimizer name (e.g., `Adam`) [docs/source/usage/config.rst:85-85]().
- `loss`: Primary objective (e.g., `MSE`, `NSE`, `CMALLoss`) [docs/source/usage/config.rst:86-86]().
- `learning_rate_strategy`: `ConstantLR`, `StepLR`, or `ReduceLROnPlateau` [docs/source/usage/config.rst:89-89]().
- `batch_size`: Number of samples per update [docs/source/usage/config.rst:93-93]().
- `clip_gradient_norm`: Max norm for gradient clipping [docs/source/usage/config.rst:97-97]().
- `target_noise_std`: Std dev for Gaussian noise augmentation on targets [docs/source/usage/config.rst:98-99]().

Sources: [docs/source/usage/config.rst:82-103](), [test/test_configs/forecast.test.yml:71-88]()

---

## 5. Validation and Evaluation

Settings for performance monitoring and final inference.

- `validate_every`: Epoch interval between validation runs [docs/source/usage/config.rst:29-29]().
- `validate_n_random_basins`: Subset of basins to validate on to save time; set to `-1` for all [docs/source/usage/config.rst:30-30]().
- `metrics`: List of strings (e.g., `NSE`, `KGE`, `Peak-Timing`) to calculate [docs/source/usage/config.rst:31-31]().
- `inference_mode`: If `True`, saves full model outputs and observations to disk [docs/source/usage/config.rst:37-37]().
- `tester_sample_reduction`: `mean` or `median` for reducing probabilistic samples [docs/source/usage/config.rst:38-38]().

Sources: [docs/source/usage/config.rst:26-38](), [example-configs/camels-multimet-mean-embedding-forecast-lstm-config.yml:218-234]()

---

## 6. Annotated Example Config

Below is a partial example for the `MeanEmbeddingForecastLSTM` used in FloodHub operations.

```yaml
# experiment-configs/floodhub-settings-config.yml
experiment_name: google-floodhub-settings
dataset: multimet

# Data Sourcing
dynamics_data_dir: gs://caravan-multimet/v1.1
target_variables: [streamflow]

# Model
model: mean_embedding_forecast_lstm
head: cmal
n_distributions: 3
hidden_size: 512

# Training
optimizer: Adam
loss: CMALLoss
initial_learning_rate: 0.0005
learning_rate_strategy: ReduceLROnPlateau

# Features
hindcast_inputs:
  hres: [hres_total_precipitation, hres_temperature_2m]
  imerg: [imerg_precipitation]
union_mapping:
  hres_total_precipitation: era5land_total_precipitation
```
Sources: [example-configs/floodhub-settings-config.yml:33-138]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [googlehydrology/datasetzoo/caravan.py](googlehydrology/datasetzoo/caravan.py)
- [googlehydrology/datasetzoo/mfdata_loader.py](googlehydrology/datasetzoo/mfdata_loader.py)
- [googlehydrology/datasetzoo/multimet.py](googlehydrology/datasetzoo/multimet.py)
- [googlehydrology/run.py](googlehydrology/run.py)
- [googlehydrology/utils/logging_utils.py](googlehydrology/utils/logging_utils.py)
- [googlehydrology/utils/tqdm.py](googlehydrology/utils/tqdm.py)

</details>



The data pipeline in `googlehydrology` is designed to ingest large-scale hydrological datasets, such as **Caravan** (NetCDF/CSV) and **MultiMet** (Zarr/GCS), and transform them into normalized PyTorch tensors suitable for training and inference. The pipeline emphasizes lazy loading via `dask` and `xarray` to manage memory when handling thousands of basins simultaneously [googlehydrology/run.py:95-104]().

### Data Flow Overview

The following diagram illustrates the lifecycle of data as it moves from raw storage into the model.

**Data Ingestion and Transformation Flow**
```mermaid
graph TD
    subgraph "Raw Storage"
        A1["Caravan NetCDF/CSV"]
        A2["MultiMet Zarr/GCS"]
    end

    subgraph "Dataset Loading (Code Space)"
        B1["caravan.py: load_caravan_timeseries_together"]
        B2["multimet.py: Multimet(Dataset)"]
        B3["mfdata_loader.py (Subprocess)"]
    end

    subgraph "Processing & Validation"
        C1["validate_samples.py"]
        C2["scaler.py: Scaler"]
        C3["union_features.py"]
    end

    subgraph "Batching"
        D1["multimet.py: MultimetDataLoader"]
        D2["collate_fn"]
    end

    A1 --> B1
    A1 --> B3
    B3 --> B1
    A2 --> B2
    B1 --> B2
    B2 --> C1
    B2 --> C2
    C1 --> D1
    C2 --> D1
    C3 -.-> B2
    D1 --> D2
    D2 --> E["PyTorch Tensors (x_s, x_d, y)"]
```
**Sources:** [googlehydrology/datasetzoo/multimet.py:63-119](), [googlehydrology/datasetzoo/caravan.py:153-160](), [googlehydrology/datasetzoo/mfdata_loader.py:39-47]()

---

### Caravan Dataset Loader
The Caravan loader handles the ingestion of static attributes and dynamic timeseries data. It supports loading from both CSV and NetCDF formats [googlehydrology/datasetzoo/caravan.py:153-176](). To optimize memory during the concatenation of thousands of basin files, it uses a batched loading strategy [googlehydrology/datasetzoo/caravan.py:177-180]().

Key functions include:
*   `load_caravan_attributes`: Loads basin-indexed static features [googlehydrology/datasetzoo/caravan.py:34-39]().
*   `load_caravan_timeseries_together`: Aggregates timeseries data across multiple basins into a single `xarray.Dataset` [googlehydrology/datasetzoo/caravan.py:153-160]().

For details, see [Caravan Dataset Loader](#3.1).

**Sources:** [googlehydrology/datasetzoo/caravan.py:34-129](), [googlehydrology/datasetzoo/caravan.py:153-210]()

---

### Multimet Dataset and DataLoader
The `Multimet` class is the primary `torch.utils.data.Dataset` implementation for forecast models [googlehydrology/datasetzoo/multimet.py:119-124](). It coordinates the loading of hindcast inputs, forecast inputs, and target variables. The `MultimetDataLoader` is a specialized wrapper that manages `dask` compute graphs to trigger data fetching only when a batch is requested, preventing memory overflow during large-scale training [googlehydrology/datasetzoo/multimet.py:63-86]().

**System Component Mapping**
```mermaid
graph LR
    subgraph "multimet.py Entities"
        M1["Multimet(Dataset)"]
        M2["MultimetDataLoader"]
        M3["SampleIndexer"]
    end

    subgraph "Data Structures"
        S1["x_s (Static)"]
        S2["x_d_hindcast"]
        S3["x_d_forecast"]
        S4["y (Target)"]
    end

    M1 -- "Provides" --> M3
    M2 -- "Triggers" --> M1
    M1 -- "Returns Dict of" --> S1
    M1 -- "Returns Dict of" --> S2
    M1 -- "Returns Dict of" --> S3
    M1 -- "Returns Dict of" --> S4
```
**Sources:** [googlehydrology/datasetzoo/multimet.py:51-60](), [googlehydrology/datasetzoo/multimet.py:119-150]()

For details, see [Multimet Dataset and DataLoader](#3.2).

---

### Sample Validation and Data Utilities
Before data enters the model, it undergoes rigorous validation. The `validate_samples.py` utility checks for:
*   **NaN Handling**: Strategies like `masked_mean` or `unioning` for missing data [googlehydrology/datasetzoo/multimet.py:176-188]().
*   **Lead-time Availability**: Ensuring forecast products cover the required `lead_time` [googlehydrology/datasetzoo/multimet.py:155]().
*   **All-zero Detection**: Optionally filtering out basins or time periods with invalid zero-values [googlehydrology/datasetzoo/multimet.py:159]().

For details, see [Sample Validation and Data Utilities](#3.3).

**Sources:** [googlehydrology/datasetzoo/multimet.py:41-41](), [googlehydrology/datasetzoo/multimet.py:176-192]()

---

### Feature Normalization (Scaler)
The `Scaler` class in `googlehydrology/datautils/scaler.py` manages the normalization lifecycle. It calculates means and standard deviations during the training phase and saves them to a `scaler.nc` NetCDF file in the run directory [googlehydrology/datasetzoo/multimet.py:130-132](). This ensures that validation and inference use the exact same transformation parameters as training.

Key features:
*   Supports `mean_std`, `minmax`, and `none` normalization types.
*   Dask-aware computation for large datasets.
*   Handles different feature groups (statics vs. dynamics) [googlehydrology/datasetzoo/multimet.py:177-180]().

For details, see [Feature Normalization (Scaler)](#3.4).

**Sources:** [googlehydrology/datasetzoo/multimet.py:38-38](), [googlehydrology/datasetzoo/multimet.py:143-150]()

---

# Page: Caravan Dataset Loader

# Caravan Dataset Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.datasetzoo.caravan.rst](docs/source/api/googlehydrology.datasetzoo.caravan.rst)
- [docs/source/api/googlehydrology.datasetzoo.mfdata_loader.rst](docs/source/api/googlehydrology.datasetzoo.mfdata_loader.rst)
- [docs/source/api/googlehydrology.datasetzoo.rst](docs/source/api/googlehydrology.datasetzoo.rst)
- [googlehydrology/datasetzoo/__init__.py](googlehydrology/datasetzoo/__init__.py)
- [googlehydrology/datasetzoo/caravan.py](googlehydrology/datasetzoo/caravan.py)
- [googlehydrology/datasetzoo/datasetregistry.py](googlehydrology/datasetzoo/datasetregistry.py)
- [googlehydrology/datasetzoo/mfdata_loader.py](googlehydrology/datasetzoo/mfdata_loader.py)
- [googlehydrology/run.py](googlehydrology/run.py)
- [googlehydrology/utils/logging_utils.py](googlehydrology/utils/logging_utils.py)
- [googlehydrology/utils/tqdm.py](googlehydrology/utils/tqdm.py)

</details>



The Caravan dataset loader provides high-performance utilities for ingesting large-scale hydrological data. It handles both static attributes (basin characteristics) and dynamic timeseries data, supporting NetCDF and CSV formats. The loader is designed to manage the scale of the global Caravan dataset by using batched concatenation and parallel I/O to minimize memory overhead when processing thousands of basins.

## Core Implementation Details

The primary logic resides in `googlehydrology/datasetzoo/caravan.py`. The loader uses `xarray` and `dask` to provide lazy loading capabilities and efficient data manipulation.

### Static Attribute Loading
The function `load_caravan_attributes` [googlehydrology/datasetzoo/caravan.py:34-68]() is responsible for reading basin-specific static features.
- **Directory Structure**: It expects a root directory with an `attributes` subdirectory. Each subdataset (e.g., `camels_us`, `lamah_ce`) has its own folder within `attributes` [googlehydrology/datasetzoo/caravan.py:71-82]().
- **Filtering**: It supports filtering by specific basin IDs or entire subdatasets [googlehydrology/datasetzoo/caravan.py:83-111]().
- **Return Type**: It returns an `xarray.Dataset` where the `basin` dimension serves as the primary coordinate [googlehydrology/datasetzoo/caravan.py:64-67]().

### Timeseries Data Loading
Timeseries loading is handled by `load_caravan_timeseries_together` [googlehydrology/datasetzoo/caravan.py:153-160](), which implements several optimizations for scale:
- **Batching**: To prevent memory exhaustion when loading thousands of basins (e.g., 16k basins over 46 years), the loader processes basins in batches (default `batch_size=500`) [googlehydrology/datasetzoo/caravan.py:159-179]().
- **File Formats**: Supports both `.nc` (NetCDF) and `.csv` file types [googlehydrology/datasetzoo/caravan.py:190-193]().
- **Concatenation**: It uses `xarray.concat` or `dask.dataframe.concat` to merge individual basin files into a unified dataset [googlehydrology/datasetzoo/caravan.py:150-150]().

**Sources:** [googlehydrology/datasetzoo/caravan.py:34-196]()

---

## Data Flow and Parallel I/O

The system utilizes a helper script, `mfdata_loader.py`, to parallelize the loading of multiple files (Multi-File Dataset). This script is often invoked as a subprocess to isolate heavy I/O and serialization tasks from the main training process.

### Implementation of mfdata_loader.py
The script `googlehydrology/datasetzoo/mfdata_loader.py` acts as a standalone CLI for the Caravan loader:
1. It parses arguments for `data_dir`, `basins`, and `target_features` using `absl.flags` [googlehydrology/datasetzoo/mfdata_loader.py:11-30]().
2. It calls `load_caravan_timeseries_together` [googlehydrology/datasetzoo/mfdata_loader.py:40-45]().
3. It serializes the resulting `xarray.Dataset` using `pickle` and writes the binary stream to `stdout` [googlehydrology/datasetzoo/mfdata_loader.py:46-47]().

### System Architecture: Data Loading Pipeline
The following diagram illustrates how the Caravan loader interacts with the filesystem and the parallel loading helper.

**Caravan Data Ingestion Pipeline**
```mermaid
graph TD
    subgraph "Filesystem"
        ATTR["/attributes/{subdataset}/*.csv"]
        TS_NC["/timeseries/netcdf/{subdataset}/*.nc"]
        TS_CSV["/timeseries/csv/{subdataset}/*.csv"]
    end

    subgraph "Caravan Module (caravan.py)"
        ATTR_LD["load_caravan_attributes()"]
        TS_LD["load_caravan_timeseries_together()"]
        CSV_LD["load_csvs_as_ds()"]
    end

    subgraph "Parallel Helper (mfdata_loader.py)"
        CLI["Main Entry (absl.flags)"]
        PKL["pickle.dumps(dataset)"]
    end

    ATTR --> ATTR_LD
    TS_NC --> TS_LD
    TS_CSV --> CSV_LD
    CSV_LD --> TS_LD
    
    TS_LD --> CLI
    CLI --> PKL
    PKL -->|stdout| MainProcess["Main Training Process"]
```
**Sources:** [googlehydrology/datasetzoo/caravan.py:132-160](), [googlehydrology/datasetzoo/mfdata_loader.py:39-51]()

---

## Xarray and Dask Integration

The loader relies heavily on the `xarray` and `dask` ecosystems to manage memory-efficient computations.

| Feature | Implementation | Code Reference |
|:---|:---|:---|
| **Lazy Loading** | Uses `dask.dataframe` for CSV parsing and `xarray` with Dask chunks for NetCDF. | [googlehydrology/datasetzoo/caravan.py:145-150]() |
| **Batched Concatenation** | Merges basins in chunks to maintain a peak memory footprint (e.g., ~1GB for 500 basins). | [googlehydrology/datasetzoo/caravan.py:177-179]() |
| **Dask Configuration** | The main run script configures Dask to use the 'threads' scheduler and enables disk swap if configured. | [googlehydrology/run.py:95-101]() |
| **Caching** | Integrates with `cachey` to provide a byte-limited cache for Dask tasks. | [googlehydrology/run.py:103-104]() |

### Code Entity Relationship
This diagram maps the logical data loading concepts to the specific Python entities in the codebase.

**Entity Mapping: Loading Logic**
```mermaid
classDiagram
    class "load_caravan_attributes" {
        +data_dir: Path
        +basins: list
        +subdataset: str
        +features: list
    }
    class "load_caravan_timeseries_together" {
        +batch_size: int
        +csv: bool
        +target_features: list
    }
    class "mfdata_loader.py" {
        +main()
        +DATA_DIR: Flag
        +BASINS: Flag
    }
    class "DatasetRegistry" {
        +register_dataset_class()
        +instantiate_dataset()
    }

    "load_caravan_timeseries_together" <.. "mfdata_loader.py" : invokes
    "DatasetRegistry" ..> "Multimet" : manages
    "load_caravan_attributes" -- "xarray.Dataset" : returns
```
**Sources:** [googlehydrology/datasetzoo/caravan.py:34-39](), [googlehydrology/datasetzoo/caravan.py:153-160](), [googlehydrology/datasetzoo/mfdata_loader.py:11-30](), [googlehydrology/datasetzoo/datasetregistry.py:22-52]()

## Error Handling and Validation

The loader includes strict validation to ensure dataset integrity:
- **Missing Subdatasets**: If a basin ID is requested but its parent subdataset directory is missing, a `FileNotFoundError` is raised [googlehydrology/datasetzoo/caravan.py:102-105]().
- **Basin Consistency**: It verifies that all requested basins exist within the loaded attribute files [googlehydrology/datasetzoo/caravan.py:120-124]().
- **File Existence**: Before attempting to load a timeseries file, it checks for the existence of the specific `.nc` or `.csv` path [googlehydrology/datasetzoo/caravan.py:189-196]().

**Sources:** [googlehydrology/datasetzoo/caravan.py:83-129](), [googlehydrology/datasetzoo/caravan.py:189-196]()

---

# Page: Multimet Dataset and DataLoader

# Multimet Dataset and DataLoader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.datasetzoo.multimet.rst](docs/source/api/googlehydrology.datasetzoo.multimet.rst)
- [googlehydrology/datasetzoo/multimet.py](googlehydrology/datasetzoo/multimet.py)

</details>



The `Multimet` module provides the data loading infrastructure for hydrological forecasting models that utilize both historical observations (hindcast) and future meteorological forcings (forecast). It is specifically designed to handle the **MultiMet** dataset, integrating static attributes, dynamic forcing data, and target variables (e.g., streamflow) into a unified temporal structure.

The module implements lazy loading via **Dask** to manage large-scale hydrological data without exhausting system memory, and it includes specialized logic for aligning sequence lengths, lead times, and forecast overlaps.

## Multimet Dataset Class

The `Multimet` class [googlehydrology/datasetzoo/multimet.py:119-141]() is the core PyTorch `Dataset` implementation for forecast models. It manages the lifecycle of data loading, scaling, and sample indexing.

### Data Flow and Lifecycle
The dataset initializes by loading three distinct data components and aligning them temporally:

1.  **Static Attributes**: Time-invariant catchment characteristics (e.g., area, soil type) loaded via `load_caravan_attributes` [googlehydrology/datasetzoo/multimet.py:236-241]().
2.  **Dynamic Hindcast**: Historical meteorological inputs (e.g., precipitation, temperature) for the lookback period `seq_length` [googlehydrology/datasetzoo/multimet.py:246-261]().
3.  **Dynamic Forecast**: Future meteorological forcings for the `lead_time` period [googlehydrology/datasetzoo/multimet.py:246-261]().
4.  **Targets**: The observed values to be predicted (e.g., streamflow) [googlehydrology/datasetzoo/multimet.py:263-278]().

### Sequence Logic
The class uses several configuration parameters to define the temporal window of a single sample:
*   `seq_length`: The number of historical timesteps (hindcast).
*   `lead_time`: The number of future timesteps to predict.
*   `forecast_overlap`: An optional period where hindcast and forecast overlap for model state handoff [googlehydrology/datasetzoo/multimet.py:158]().

### Sample Indexer
To efficiently access data, the `Multimet` class uses a `SampleIndexer` [googlehydrology/datasetzoo/multimet.py:613-640](). This helper maps a flat integer index (0 to $N-1$) to a specific `(basin, date)` pair. It calculates the valid date range for each basin based on the available time series and the required sequence lengths.

### Data Loading Lifecycle Diagram
The following diagram illustrates how different data sources are processed into a single sample.

**Data Component Integration**
```mermaid
graph TD
    subgraph "Data Sources"
        A["Static Attributes (NetCDF)"]
        B["Dynamic Hindcast (Zarr/Dask)"]
        C["Dynamic Forecast (Zarr/Dask)"]
        D["Targets (NetCDF/Zarr)"]
    end

    subgraph "Multimet Class Initialization"
        E["load_caravan_attributes"]
        F["load_caravan_timeseries_together"]
        G["union_features (Optional)"]
        H["Scaler.calculate / Scaler.load"]
    end

    subgraph "Sample Generation (__getitem__)"
        I["SampleIndexer.get_basin_and_date"]
        J["Temporal Slicing"]
        K["Normalization (Scaler.scale)"]
    end

    A --> E
    B --> F
    C --> F
    D --> F
    F --> G
    E & G --> H
    H --> I
    I --> J
    J --> K
    K --> L["Sample Dictionary"]
```
Sources: [googlehydrology/datasetzoo/multimet.py:143-345](), [googlehydrology/datasetzoo/multimet.py:461-558]()

---

## MultimetDataLoader and Lazy Loading

The `MultimetDataLoader` [googlehydrology/datasetzoo/multimet.py:63-79]() is a specialized wrapper around `torch.utils.data.DataLoader`. It is designed to work with Dask's lazy execution model.

### Key Features
*   **Worker Management**: It forces `num_workers=0` [googlehydrology/datasetzoo/multimet.py:82]() to avoid complex serialization issues with Dask and Xarray objects in multi-process environments.
*   **Lazy Computation**: If `lazy_load` is enabled in the config, the data remains as Dask arrays until the very last moment. The `__iter__` method calls `dask.compute(*batch)` [googlehydrology/datasetzoo/multimet.py:103]() to trigger parallel I/O and computation only for the current batch.
*   **Tensor Conversion**: It converts the resulting NumPy/Dask arrays into PyTorch tensors using the `_convert_to_tensor` helper [googlehydrology/datasetzoo/multimet.py:106-109]().

### DataLoader Iteration Logic
```mermaid
sequenceDiagram
    participant DL as "MultimetDataLoader"
    participant DS as "Multimet Dataset"
    participant DK as "Dask Graph"
    participant C as "collate_fn"

    DL->>DS: Request indices for batch
    loop For each index
        DS->>DS: Slice Xarray/Dask objects
        DS-->>DL: Return Lazy Sample (Dask Arrays)
    end
    DL->>DK: dask.compute(*batch)
    DK-->>DL: Realized NumPy Arrays
    DL->>DL: _convert_to_tensor()
    DL->>C: collate_fn(batch)
    C-->>DL: Batched Tensors
```
Sources: [googlehydrology/datasetzoo/multimet.py:87-113](), [googlehydrology/datasetzoo/multimet.py:734-754]()

---

## Temporal Logic: Sample Dates vs. Extended Dates

The `Multimet` dataset distinguishes between "Sample Dates" and "Extended Dates" to handle the lookback window required by LSTMs.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Sample Dates** | The specific dates for which predictions are made (length = `lead_time`). | [googlehydrology/datasetzoo/multimet.py:284]() |
| **Extended Dates** | The full range of dates needed to construct a sample, including the historical `seq_length`. | [googlehydrology/datasetzoo/multimet.py:287]() |
| **Valid Samples** | Indices that satisfy NaN constraints and have full sequence availability. | [googlehydrology/datasetzoo/multimet.py:321-340]() |

The `validate_samples` function [googlehydrology/datasetzoo/multimet.py:41]() is called during initialization to filter out any dates where forcing data or targets are missing, ensuring the model never receives incomplete sequences during training.

Sources: [googlehydrology/datasetzoo/multimet.py:280-305](), [googlehydrology/datasetzoo/multimet.py:613-640]()

---

## Data Structure and Collate Function

The `collate_fn` [googlehydrology/datasetzoo/multimet.py:734-754]() transforms a list of sample dictionaries into a single dictionary of batched tensors.

### Sample Dictionary Keys
A single sample returned by `__getitem__` contains:
*   `x_s`: Static features [googlehydrology/datasetzoo/multimet.py:52-60]().
*   `x_d_hindcast`: Dynamic inputs for the historical period.
*   `x_d_forecast`: Dynamic inputs for the future period.
*   `y`: Target values (e.g., streamflow).
*   `date`: The timestamp of the prediction.

### Batch Construction
The `collate_fn` handles the stacking of these tensors. It specifically manages `per_basin_target_stds` and `basin_index` to ensure that models can perform basin-aware normalization or embedding lookups during the forward pass [googlehydrology/datasetzoo/multimet.py:747-753]().

### Implementation Detail: Tensor Conversion
The helper `_convert_to_tensor` [googlehydrology/datasetzoo/multimet.py:757-775]() ensures that only specific keys (defined in `TENSOR_VARS`) are moved to the GPU/CPU as tensors, while metadata like `date` remains as NumPy objects to avoid unnecessary overhead.

Sources: [googlehydrology/datasetzoo/multimet.py:50-60](), [googlehydrology/datasetzoo/multimet.py:734-775]()

---

# Page: Sample Validation and Data Utilities

# Sample Validation and Data Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.datautils.union_features.rst](docs/source/api/googlehydrology.datautils.union_features.rst)
- [docs/source/api/googlehydrology.datautils.utils.rst](docs/source/api/googlehydrology.datautils.utils.rst)
- [docs/source/api/googlehydrology.datautils.validate_samples.rst](docs/source/api/googlehydrology.datautils.validate_samples.rst)
- [googlehydrology/datautils/union_features.py](googlehydrology/datautils/union_features.py)
- [googlehydrology/datautils/utils.py](googlehydrology/datautils/utils.py)
- [googlehydrology/datautils/validate_samples.py](googlehydrology/datautils/validate_samples.py)
- [test/test_multimet.py](test/test_multimet.py)
- [test/test_validate_samples.py](test/test_validate_samples.py)

</details>



This section covers the core utilities used to ensure data integrity and completeness before it enters the model. These utilities handle NaN detection across temporal sequences, merge disparate data products to fill gaps, and provide low-level xarray/pandas helpers for frequency and basin management.

## Sample Validation

The validation logic in `googlehydrology/datautils/validate_samples.py` is responsible for generating a boolean mask of valid `(basin, date)` pairs. It ensures that for any given sample date, the required history (hindcast) and future (forecast/target) windows contain sufficient data based on the experiment's `nan_handling_method`.

### NaN Handling Strategies
The system supports multiple strategies for determining if a sample is valid when some features are missing:

| Strategy | Description | Implementation |
| :--- | :--- | :--- |
| `any` | A sample is valid if **at least one** feature in a group is non-NaN. | `validate_samples_any` [googlehydrology/datautils/validate_samples.py:313-333]() |
| `all` | A sample is valid only if **all** features in a group are non-NaN. | `validate_samples_all` [googlehydrology/datautils/validate_samples.py:336-356]() |
| `any_all_group` | Valid if **at least one** feature group is fully complete. | `validate_samples_any_all_group` [googlehydrology/datautils/validate_samples.py:257-281]() |
| `all_any_group` | Valid if **every** group has at least one non-NaN feature. | `validate_samples_all_any_group` [googlehydrology/datautils/validate_samples.py:284-310]() |

### Sequence Validation Logic
Validation often requires checking a window of time, not just a single point.
*   **Hindcasts**: Validates a look-back window of length `seq_length` [googlehydrology/datautils/validate_samples.py:121-139]().
*   **Targets**: During training, validates that at least one target is non-NaN within the last `predict_last_n` timesteps [googlehydrology/datautils/validate_samples.py:176-202]().
*   **Forecast Overlap**: Validates that forecast data is available for the period where it overlaps with hindcast history [googlehydrology/datautils/validate_samples.py:151-174]().

### All-Zero Detection
If `allzero_samples_are_invalid` is enabled, the utility `_skip_all_zero_samples` filters out time steps where all variables (across all lead times) are exactly zero, which often indicates missing data in certain hydrological products [googlehydrology/datautils/validate_samples.py:23-27]().

**Sources:**
* [googlehydrology/datautils/validate_samples.py:30-236]() (Main `validate_samples` entry point)
* [test/test_validate_samples.py:89-224]() (Validation unit tests)

---

## Feature Union (Data Filling)

The `union_features.py` utility allows the pipeline to fill gaps in a primary data product using a secondary "mask" product. This is defined via the `union_feature_mapping` in the configuration.

### Data Flow: Union Mapping
The implementation handles the dimensional mismatch between 2D (basin, date) and 3D (basin, date, lead_time) features:

1.  **Lead-Time Feature $\leftarrow$ Non-Lead-Time Feature**: Shifts the 2D feature back by the lead time to align "valid dates" and merges it into the 3D feature [googlehydrology/datautils/union_features.py:48-58]().
2.  **Non-Lead-Time Feature $\leftarrow$ Lead-Time Feature**: Takes the best available forecast (minimum lead time) and shifts it forward to align with the 2D valid date [googlehydrology/datautils/union_features.py:61-83]().
3.  **Same Dimensions**: A simple `combine_first` operation where the primary feature takes precedence over the mask [googlehydrology/datautils/union_features.py:40-45]().

**Entity Relationship: Union Logic**
```mermaid
graph TD
    subgraph "union_features.py"
        UF["union_features()"]
        US["_union_features_with_same_dimensions()"]
        ULT["_union_lead_time_feature_with_non_lead_time_feature()"]
        UNLT["_union_non_lead_time_feature_with_lead_time_feature()"]
    end

    DS[("xr.Dataset")] --> UF
    MAP["union_feature_mapping (Dict)"] --> UF
    
    UF -->|Dim Check| ULT
    UF -->|Dim Check| UNLT
    UF -->|Dim Check| US
    
    ULT -->|Shifts| EXP["_expand_lead_times()"]
    UNLT -->|Selects| MINLT["mask_feature_da.sel(lead_time=min)"]
```
**Sources:**
* [googlehydrology/datautils/union_features.py:86-149]() (`union_features` implementation)
* [googlehydrology/datautils/union_features.py:21-37]() (`_expand_lead_times` logic)

---

## Data Utilities

The `googlehydrology/datautils/utils.py` file contains essential helper functions for dataset metadata management.

### Key Functions
*   **`load_basin_file(basin_file)`**: Reads a text file of basin IDs. It includes a critical check to ensure basin names do not end in `_period*`, which would conflict with internal naming conventions for cross-validation or multi-period runs [googlehydrology/datautils/utils.py:39-73]().
*   **`infer_frequency(index)`**: Automatically detects the temporal resolution (e.g., '1D', '1H') of a `pd.DatetimeIndex`. It handles edge cases like converting weekly ('W') frequencies to '7D' for `pd.Timedelta` compatibility [googlehydrology/datautils/utils.py:101-146]().
*   **`get_frequency_factor(freq_one, freq_two)`**: Calculates the ratio between two frequency strings (e.g., the factor between '1D' and '1H' is 24.0). This is used for multi-frequency loss calculations [googlehydrology/datautils/utils.py:210-224]().
*   **`infer_datetime_coord(xr)`**: Searches an xarray object's coordinates for a name containing "date" and returns it, raising an error if zero or multiple candidates are found [googlehydrology/datautils/utils.py:149-177]().

### Frequency Handling Logic
The system normalizes pandas frequency strings to ensure consistency across different pandas versions (handling the transition from 'Y' to 'YE' for year-end frequencies) [googlehydrology/datautils/utils.py:28-36]().

**Code Entity Interaction: Data Helpers**
```mermaid
graph LR
    subgraph "googlehydrology/datautils/utils.py"
        LBF["load_basin_file()"]
        IF["infer_frequency()"]
        GFF["get_frequency_factor()"]
        IDC["infer_datetime_coord()"]
    end

    BASIN_TXT["basins.txt"] --> LBF
    XR_OBJ["xr.DataArray / xr.Dataset"] --> IDC
    XR_OBJ --> IF
    IF -->|freq_str| GFF
```

**Sources:**
* [googlehydrology/datautils/utils.py:39-73]() (Basin loading)
* [googlehydrology/datautils/utils.py:101-146]() (Frequency inference)
* [googlehydrology/datautils/utils.py:210-230]() (Frequency factors)

---

# Page: Feature Normalization (Scaler)

# Feature Normalization (Scaler)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.datautils.rst](docs/source/api/googlehydrology.datautils.rst)
- [docs/source/api/googlehydrology.datautils.scaler.rst](docs/source/api/googlehydrology.datautils.scaler.rst)
- [googlehydrology/datautils/scaler.py](googlehydrology/datautils/scaler.py)
- [test/test_scaler.py](test/test_scaler.py)

</details>



The `Scaler` class is a centralized utility for managing feature normalization across the training and inference pipelines. It handles the computation of statistics (mean, standard deviation, min/max), persistence of these parameters to disk, and the application of transformations to `xarray` datasets.

## Scaler Lifecycle

The `Scaler` follows a specific lifecycle from initial statistic calculation to application during data loading. It is designed to be "compute-once, use-many" to ensure that validation and test data are normalized using the exact same parameters as the training data.

### 1. Initialization and Calculation
A `Scaler` is initialized with a target directory and a flag indicating whether to calculate new statistics or load existing ones [googlehydrology/datautils/scaler.py:94-117](). If `calculate_scaler` is True, the `calculate()` method computes statistics for all variables in the provided `xr.Dataset` [googlehydrology/datautils/scaler.py:126-162]().

### 2. Persistence
Calculated statistics are saved to a NetCDF file named `scaler.nc` within the specified `scaler_dir` [googlehydrology/datautils/scaler.py:24](), [googlehydrology/datautils/scaler.py:174-183]().

### 3. Transformation (Scale/Unscale)
Once loaded or calculated, the scaler provides `scale()` and `unscale()` methods. These methods apply the linear transformation $z = \frac{x - center}{scale}$ and its inverse [googlehydrology/datautils/scaler.py:202-231]().

### Data Flow and Lifecycle Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Training Data"]
        B["Normalization Settings"]
        C["Persistent Stats"]
        D["Normalized Tensors"]
    end

    subgraph "Code Entity Space (googlehydrology/datautils/scaler.py)"
        direction TB
        A -->|xr.Dataset| E["Scaler.calculate()"]
        B -->|custom_normalization| E
        E --> F["_calc_stats()"]
        F --> G["_calc_types()"]
        G --> H["self.scaler (xr.Dataset)"]
        H -->|to_netcdf| I["scaler.nc"]
        I -->|xr.load_dataset| J["Scaler.load()"]
        J --> K["Scaler.scale()"]
        K --> D
    end
```
**Sources:** [googlehydrology/datautils/scaler.py:24-183](), [googlehydrology/datautils/scaler.py:202-231]()

## Normalization Types

The `Scaler` supports multiple normalization strategies via the `custom_normalization` dictionary [googlehydrology/datautils/scaler.py:83-85](). By default, features are centered by their **mean** and scaled by their **standard deviation** [googlehydrology/datautils/scaler.py:131-132]().

| Method | Center Stat | Scale Stat | Implementation |
| :--- | :--- | :--- | :--- |
| `mean` / `std` | Mean | Std Dev | Default behavior [googlehydrology/datautils/scaler.py:131-132]() |
| `minmax` | Min | Max - Min | `stats['minmax']` [googlehydrology/datautils/scaler.py:37-39]() |
| `none` | 0.0 | 1.0 | Identity transform [googlehydrology/datautils/scaler.py:65-66]() |
| `median` | Median | N/A | Calculated via `xr.quantile` [googlehydrology/datautils/scaler.py:30-32]() |

**Sources:** [googlehydrology/datautils/scaler.py:27-48](), [googlehydrology/datautils/scaler.py:63-71]()

## The scaler.nc Format

The `scaler.nc` file is a NetCDF dataset structured to handle both original features and their specialized variants.

### Suffix Convention (_obs and _sim)
During calculation, the `Scaler` automatically duplicates every feature with `_obs` and `_sim` suffixes [googlehydrology/datautils/scaler.py:154-161](). This supports models that ingest observed data (e.g., historical streamflow) and produce simulated outputs (e.g., discharge forecasts), ensuring that the same normalization parameters apply regardless of the variable's role in the model.

### Coordinates and Variables
*   **Dimensions/Coordinates:** A `parameter` coordinate containing `['center', 'scale', 'mean', 'std']` [googlehydrology/datautils/scaler.py:147-152]().
*   **Data Variables:** One variable per feature (e.g., `precip`, `precip_obs`, `precip_sim`), where each variable is a 1D array indexed by the `parameter` coordinate.

**Sources:** [googlehydrology/datautils/scaler.py:146-162]()

## Implementation Details

### Dask-Aware Computation
The `Scaler` is designed to work with large-out-of-memory datasets using Dask. To optimize performance, variance is calculated using the naive formula $Var(X) = E[X^2] - (E[X])^2$ [googlehydrology/datautils/scaler.py:41-46](). This allows Dask to perform element-wise operations and avoids multiple passes over the data that standard standard deviation implementations might require.

### Zero-Scale Validation
To prevent division-by-zero errors during scaling, the `check_zero_scale()` method scans the calculated `scale` and `std` parameters [googlehydrology/datautils/scaler.py:185-189](). If any feature has a scale of zero (indicating a constant feature), a warning is issued via `logging.warning` [googlehydrology/datautils/scaler.py:192-198]().

### Logic for Scaling and Unscaling

```mermaid
graph LR
    subgraph "Scaler.scale(dataset)"
        S1["Get Feature List"] --> S2["Select 'center' from scaler.nc"]
        S2 --> S3["Select 'scale' from scaler.nc"]
        S3 --> S4["(dataset - center) / scale"]
    end
    
    subgraph "Scaler.unscale(dataset)"
        U1["Get Feature List"] --> U2["Select 'center' from scaler.nc"]
        U2 --> U3["Select 'scale' from scaler.nc"]
        U3 --> U4["(dataset * scale) + center"]
    end
```
**Sources:** [googlehydrology/datautils/scaler.py:202-231](), [test/test_scaler.py:94-109]()

## Testing and Validation
The correctness of the scaler is verified in `test/test_scaler.py`. Key test cases include:
*   **Correctness of Statistics:** Validating that `_calc_stats` matches `numpy` results for mean and std [test/test_scaler.py:208-232]().
*   **Round-trip Integrity:** Ensuring that `unscale(scale(x)) == x` [test/test_scaler.py:301-315]().
*   **Constant Feature Handling:** Verifying that `check_zero_scale` correctly identifies features with no variance [test/test_scaler.py:269-281]().

**Sources:** [test/test_scaler.py:1-315]()

---

# Page: Model Zoo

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

# Page: Mean-Embedding Forecast LSTM

# Mean-Embedding Forecast LSTM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.modelzoo.mean_embedding_forecast_lstm.rst](docs/source/api/googlehydrology.modelzoo.mean_embedding_forecast_lstm.rst)
- [googlehydrology/modelzoo/fc.py](googlehydrology/modelzoo/fc.py)
- [googlehydrology/modelzoo/handoff_forecast_lstm.py](googlehydrology/modelzoo/handoff_forecast_lstm.py)
- [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py](googlehydrology/modelzoo/mean_embedding_forecast_lstm.py)

</details>



The `MeanEmbeddingForecastLSTM` is a specialized hydrological forecasting architecture designed to handle missing input data (NaNs) robustly. It achieves this by grouping input features and processing them through separate embedding networks, followed by a masked-mean aggregation step [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:32-40](). This model is based on research regarding the mitigation of missing data in neural hydrological models [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:70-71]().

## Architecture Overview

The model employs a dual-LSTM structure to separate historical processing from future forecasting:

1.  **Hindcast LSTM**: Processes historical sequences (up to the forecast issue time) to establish the initial catchment state [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:43-44]().
2.  **Forecast LSTM**: Initialized by the final state of the Hindcast LSTM, it unrolls over the forecast horizon using future forcing data [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:45-46]().

### Data Flow and Code Entities

The following diagram maps the logical data flow to the specific PyTorch modules and helper classes defined in the codebase.

**System Entity Mapping: Data to Code**
```mermaid
graph TD
    subgraph "Input Processing"
        A["Raw Inputs (x_h, x_f, x_s)"] --> B["ConfigData (Data Helper)"]
        B --> C["static_embedding_fc (FC)"]
    end

    subgraph "Embedding Layers (ModuleDict)"
        C --> D["hindcast_embeddings_fc"]
        C --> E["forecast_embeddings_fc"]
        C --> F["shared_embeddings_fc"]
    end

    subgraph "Aggregation & Recurrence"
        D & F --> G["torch.nanmean (Aggregation)"]
        G --> H["hindcast_lstm (LSTM)"]
        H -- "Final Hidden/Cell State" --> I["forecast_lstm (LSTM)"]
        E & F --> J["torch.nanmean (Aggregation)"]
        J --> I
    end

    subgraph "Output Head"
        I --> K["head (Regression/CMAL)"]
    end
```
Sources: [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:94-168](), [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:209-280]()

## Key Components

### 1. Feature Grouping and Embeddings
The model uses `ConfigData` to group features by source or type. This allows the model to apply different fully-connected (`FC`) networks to different subsets of data [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:91-141]().

*   **Static Embeddings**: Catchment attributes are embedded via `static_embedding_fc` and concatenated to every dynamic input group before they enter their respective FC networks [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:94-97]().
*   **Shared Embeddings**: Features that appear in both hindcast and forecast periods (e.g., precipitation) can share the same `shared_embeddings_fc` to ensure a consistent representation across time boundaries [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:130-141]().

### 2. Masked-Mean Aggregation
The core innovation for handling missing data occurs during the forward pass. Instead of simple concatenation, the outputs of all dynamic embedding networks are stacked and aggregated using `torch.nanmean` [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:233-238]().

| Step | Operation | Implementation |
| :--- | :--- | :--- |
| **1. Embedding** | Process each group through its specific `FC` layer. | `[fc(x) for fc in hindcast_embeddings_fc]` |
| **2. Stacking** | Stack embedding outputs along a new dimension. | `torch.stack(embeddings, dim=-1)` |
| **3. Mean** | Compute mean across groups, ignoring NaNs. | `torch.nanmean(stacked, dim=-1)` |
| **4. Zero-fill** | Replace any remaining NaNs (where all groups were NaN) with 0. | `torch.nan_to_num(mean, nan=0.0)` |

Sources: [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:220-250]()

### 3. Recurrent Processing
The model uses two distinct LSTMs initialized via `lstm_init` [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:169-173]().

*   **Hindcast Sequence**: Input size is the sum of static embedding size and the hindcast dynamic embedding size [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:144-149]().
*   **Forecast Sequence**: Input size includes the static embedding, forecast dynamic embedding, and the **hidden state** from the hindcast LSTM to provide context [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:152-158]().

**Forward Pass Internal Data Flow**
```mermaid
sequenceDiagram
    participant D as DataLoader
    participant E as Embedding Layers
    participant H as Hindcast LSTM
    participant F as Forecast LSTM
    participant Head as Output Head

    D->>E: Static Attrs, Hindcast, Forecast
    E->>E: Process groups via FC layers
    E->>E: Aggregate via torch.nanmean
    E->>H: Aggregated Hindcast Tensor
    H->>F: Final (h_n, c_n)
    E->>F: Aggregated Forecast Tensor
    F->>Head: Forecast Hidden States
    Head->>D: Predictions (e.g., CMAL parameters)
```
Sources: [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:209-280]()

## Fine-Tuning and Module Parts

The class defines `module_parts`, which allows the `BaseTrainer` to selectively freeze or unfreeze components during fine-tuning (e.g., freezing the LSTMs while training a new head for a specific basin) [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:75-83]().

The available parts are:
*   `static_embedding_fc`
*   `hindcast_embeddings_fc`
*   `forecast_embeddings_fc`
*   `shared_embeddings_fc`
*   `hindcast_lstm`
*   `forecast_lstm`
*   `head`

## Implementation Details

### Initialization
The model uses `FC` networks (defined in `googlehydrology/modelzoo/fc.py`) for all embedding layers. These can be configured for Xavier initialization via `WeightInitOpt.FC_XAVIER` [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:29-30]().

### Handling Sequence Lengths
The model retrieves `seq_length` (historical window) and `lead_time` (forecast window) from the `Config` object [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:88-89](). It expects inputs to be partitioned into hindcast and forecast tensors accordingly.

Sources: [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py:85-92](), [googlehydrology/modelzoo/fc.py:21-40]()

---

# Page: Handoff Forecast LSTM

# Handoff Forecast LSTM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.modelzoo.handoff_forecast_lstm.rst](docs/source/api/googlehydrology.modelzoo.handoff_forecast_lstm.rst)
- [googlehydrology/modelzoo/fc.py](googlehydrology/modelzoo/fc.py)
- [googlehydrology/modelzoo/handoff_forecast_lstm.py](googlehydrology/modelzoo/handoff_forecast_lstm.py)
- [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py](googlehydrology/modelzoo/mean_embedding_forecast_lstm.py)

</details>



The `HandoffForecastLSTM` is an encoder-decoder architecture designed for hydrological forecasting. It transitions from a historical "hindcast" period to a future "forecast" period by passing the internal states of one LSTM to another via a learnable handoff network. This architecture is based on the global flood forecasting model described in Nearing et al. (2024) [googlehydrology/modelzoo/handoff_forecast_lstm.py:61-64]().

## Architecture Overview

The model consists of two distinct LSTMs: a **Hindcast LSTM** (encoder) that processes historical observations up to the forecast issue time, and a **Forecast LSTM** (decoder) that generates predictions over the forecast horizon [googlehydrology/modelzoo/handoff_forecast_lstm.py:31-37]().

### State Handoff Mechanism
Unlike simple encoder-decoders that pass states directly, this model uses a `handoff_net` to map the final hidden state ($h$) and cell state ($c$) of the Hindcast LSTM into the initial states for the Forecast LSTM [googlehydrology/modelzoo/handoff_forecast_lstm.py:33-37]().

*   **handoff_net**: A multi-layer `FC` (Fully Connected) network that processes the concatenated $(h, c)$ states [googlehydrology/modelzoo/handoff_forecast_lstm.py:201-203]().
*   **handoff_linear**: A final linear projection that reshapes the `handoff_net` output to match the required dimensions (hidden size and cell state) of the Forecast LSTM [googlehydrology/modelzoo/handoff_forecast_lstm.py:205-207]().

### Data Flow and Code Entities

The following diagram maps the logical flow of data through the specific PyTorch modules defined in `HandoffForecastLSTM`.

**HandoffForecastLSTM Data Flow**
```mermaid
graph TD
    subgraph "Input Processing"
        H_IN["hindcast_inputs"] --> H_EMB["hindcast_embedding_net (FC/Identity)"]
        F_IN["forecast_inputs"] --> F_EMB["forecast_embedding_net (FC/Identity)"]
        S_IN["static_attributes"] --> S_EMB["statics_embedding_net (FC/Identity)"]
    end

    subgraph "Encoder (Hindcast)"
        H_EMB --> H_LSTM["hindcast_lstm (nn.LSTM)"]
        S_EMB --> H_LSTM
        H_LSTM --> H_HEAD["hindcast_head (get_head)"]
    end

    subgraph "Handoff Logic"
        H_LSTM -- "final (h, c)" --> HO_NET["handoff_net (FC)"]
        HO_NET --> HO_LIN["handoff_linear (nn.Linear)"]
    end

    subgraph "Decoder (Forecast)"
        HO_LIN -- "initial (h, c)" --> F_LSTM["forecast_lstm (nn.LSTM)"]
        F_EMB --> F_LSTM
        S_EMB --> F_LSTM
        F_LSTM --> F_HEAD["forecast_head (get_head)"]
    end

    H_HEAD --> OUT["Forward Pass Output"]
    F_HEAD --> OUT
```
Sources: [googlehydrology/modelzoo/handoff_forecast_lstm.py:113-228](), [googlehydrology/modelzoo/handoff_forecast_lstm.py:246-335]()

## Key Components

### Module Parts
The model defines `module_parts`, which allows the `BaseTrainer` to target specific sub-networks for freezing or fine-tuning [googlehydrology/modelzoo/handoff_forecast_lstm.py:66-75]().

| Module Name | Description |
| :--- | :--- |
| `hindcast_embedding_net` | Processes historical dynamic features. |
| `forecast_embedding_net` | Processes future forcing/forecast features. |
| `statics_embedding_net` | Processes catchment attributes (e.g., soil, area). |
| `hindcast_lstm` | Encoder LSTM for historical state building. |
| `forecast_lstm` | Decoder LSTM for rollout of predictions. |
| `handoff_net` | Non-linear transition network between LSTMs. |
| `hindcast_head` | Prediction head for the hindcast period. |
| `forecast_head` | Prediction head for the forecast period. |

Sources: [googlehydrology/modelzoo/handoff_forecast_lstm.py:66-75]()

### Spinup and Overlap Periods
The model supports complex temporal configurations to improve state initialization and regularization:

1.  **Spinup Period**: The initial portion of the hindcast sequence (defined by `cfg.seq_length`) used to warm up the LSTM states. Predictions during this period are typically ignored in loss calculation [googlehydrology/modelzoo/handoff_forecast_lstm.py:31-35]().
2.  **Forecast Overlap**: A period where the Hindcast and Forecast LSTMs run concurrently [googlehydrology/modelzoo/handoff_forecast_lstm.py:45-48]().
    *   Controlled by the `forecast_overlap` config parameter [googlehydrology/modelzoo/handoff_forecast_lstm.py:91-94]().
    *   The handoff occurs `forecast_overlap` timesteps *before* the actual forecast issue time [googlehydrology/modelzoo/handoff_forecast_lstm.py:45-47]().

### Forecast Overlap Regularization
If `forecast_overlap` is active, the model can output predictions from both LSTMs for the same time steps. This is used with `ForecastOverlapMSERegularization` to penalize disagreement between the encoder and decoder during the overlap period [googlehydrology/modelzoo/handoff_forecast_lstm.py:48-52]().
*   This feature requires a `regression` head [googlehydrology/modelzoo/handoff_forecast_lstm.py:83-84]().
*   The `overlap_output` flag is set to `True` if this regularization is requested in the config [googlehydrology/modelzoo/handoff_forecast_lstm.py:81-82]().

Sources: [googlehydrology/modelzoo/handoff_forecast_lstm.py:45-52](), [googlehydrology/modelzoo/handoff_forecast_lstm.py:80-84]()

## Implementation Details

### Forward Pass Logic
The `forward()` method executes the transition from hindcast to forecast:

1.  **Embedding**: Inputs are passed through their respective `FC` networks [googlehydrology/modelzoo/handoff_forecast_lstm.py:255-263]().
2.  **Hindcast Unroll**: The `hindcast_lstm` processes the full `seq_length` [googlehydrology/modelzoo/handoff_forecast_lstm.py:277-278]().
3.  **Handoff Execution**: 
    *   The state is captured at `seq_length - overlap` [googlehydrology/modelzoo/handoff_forecast_lstm.py:284-285]().
    *   States are concatenated and passed through `handoff_net` and `handoff_linear` [googlehydrology/modelzoo/handoff_forecast_lstm.py:293-301]().
4.  **Forecast Unroll**: The `forecast_lstm` is initialized with the handed-off states and processes the `lead_time` plus any `overlap` [googlehydrology/modelzoo/handoff_forecast_lstm.py:307-313]().

**Entity Association Diagram**
```mermaid
graph LR
    subgraph "Code Entity: HandoffForecastLSTM"
        INIT["__init__(cfg)"]
        FWD["forward(data)"]
    end

    subgraph "Code Entity: FC (fc.py)"
        FC_NET["FC.net (nn.Sequential)"]
    end

    subgraph "Config Parameters"
        CFG_HO["state_handoff_network"]
        CFG_OV["forecast_overlap"]
    end

    INIT --> CFG_HO
    INIT --> CFG_OV
    INIT -- "instantiates" --> FC_NET
    FWD -- "uses" --> FC_NET
```
Sources: [googlehydrology/modelzoo/handoff_forecast_lstm.py:77-103](), [googlehydrology/modelzoo/handoff_forecast_lstm.py:198-212](), [googlehydrology/modelzoo/fc.py:21-41]()

### Output Construction
The model returns a dictionary containing:
*   `h_output`: Predictions from the Hindcast LSTM head [googlehydrology/modelzoo/handoff_forecast_lstm.py:328]().
*   `f_output`: Predictions from the Forecast LSTM head [googlehydrology/modelzoo/handoff_forecast_lstm.py:329]().
*   `overlap_output`: (Optional) Forecast LSTM predictions for the overlap period, used for regularization [googlehydrology/modelzoo/handoff_forecast_lstm.py:330-332]().

Sources: [googlehydrology/modelzoo/handoff_forecast_lstm.py:326-335]()

---

# Page: Prediction Heads and Output Layers

# Prediction Heads and Output Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.modelzoo.basemodel.rst](docs/source/api/googlehydrology.modelzoo.basemodel.rst)
- [docs/source/api/googlehydrology.modelzoo.fc.rst](docs/source/api/googlehydrology.modelzoo.fc.rst)
- [docs/source/api/googlehydrology.modelzoo.head.rst](docs/source/api/googlehydrology.modelzoo.head.rst)
- [docs/source/api/googlehydrology.modelzoo.positional_encoding.rst](docs/source/api/googlehydrology.modelzoo.positional_encoding.rst)
- [googlehydrology/evaluation/metrics.py](googlehydrology/evaluation/metrics.py)
- [googlehydrology/modelzoo/fc.py](googlehydrology/modelzoo/fc.py)
- [googlehydrology/modelzoo/handoff_forecast_lstm.py](googlehydrology/modelzoo/handoff_forecast_lstm.py)
- [googlehydrology/modelzoo/head.py](googlehydrology/modelzoo/head.py)
- [googlehydrology/modelzoo/mean_embedding_forecast_lstm.py](googlehydrology/modelzoo/mean_embedding_forecast_lstm.py)
- [googlehydrology/training/loss.py](googlehydrology/training/loss.py)

</details>



This page details the implementation of prediction heads and output layers within the OpenHydroNet codebase, primarily located in `googlehydrology/modelzoo/head.py` and `googlehydrology/modelzoo/fc.py`. These modules are responsible for transforming the latent representations (typically LSTM hidden states) into final predictions, supporting both point-wise regression and probabilistic density estimation.

## Overview

The prediction head is the final component of any model architecture in the `modelzoo`. It is instantiated via a factory pattern that selects the appropriate output layer based on the experiment configuration. The repository supports two primary head types:
1.  **Regression Head**: For deterministic point predictions.
2.  **CMAL Head**: For probabilistic forecasting using a Countable Mixture of Asymmetric Laplacians.

### Prediction Head Architecture Flow

The following diagram illustrates how the latent output from an LSTM (like `MeanEmbeddingForecastLSTM` or `HandoffForecastLSTM`) is processed by the selected head to produce the final model output.

**Head Selection and Data Flow**
```mermaid
graph TD
    subgraph "Model Backbone"
        LSTM_Out["LSTM Hidden State [batch, time, hidden_size]"]
    end

    subgraph "head.py Entity Space"
        Factory["get_head(cfg, n_in, n_out)"]
        RegHead["class Regression"]
        CMALHead["class CMAL"]
        
        Factory -- "cfg.head == 'regression'" --> RegHead
        Factory -- "cfg.head == 'cmal'" --> CMALHead
    end

    LSTM_Out --> Factory
    
    RegHead --> RegOut["dict('y_hat')"]
    CMALHead --> CMALOut["dict('mu', 'b', 'tau', 'pi')"]

    subgraph "Code Entities"
        RegHead_F["Regression.forward()"]
        CMALHead_F["CMAL.forward()"]
    end
    
    RegHead -.-> RegHead_F
    CMALHead -.-> CMALHead_F
```
Sources: [googlehydrology/modelzoo/head.py:25-61](), [googlehydrology/modelzoo/head.py:95-107](), [googlehydrology/modelzoo/head.py:142-171]()

---

## The `FC` Utility Class

The `FC` class in `googlehydrology/modelzoo/fc.py` is a versatile utility for building multi-layer fully-connected networks. It is used extensively for embedding static attributes and dynamic features, as well as for the internal layers of complex heads.

### Key Features
*   **Layer Construction**: Dynamically builds a sequence of `nn.Linear`, activation, and `nn.Dropout` layers based on a list of `hidden_sizes` [googlehydrology/modelzoo/fc.py:68-83]().
*   **Activation Support**: Supports `tanh`, `sigmoid`, `relu`, and `linear` (Identity) [googlehydrology/modelzoo/fc.py:86-99]().
*   **Parameter Initialization**: Implements `_reset_parameters()` which supports both standard uniform initialization and `xavier_uniform_` initialization based on the `xavier_init` flag [googlehydrology/modelzoo/fc.py:101-112]().

**FC Network Structure**
```mermaid
graph LR
    Input["Input Tensor"] --> L1["nn.Linear"]
    L1 --> A1["Activation (e.g. ReLU)"]
    A1 --> D1["nn.Dropout"]
    D1 --> L2["nn.Linear (Output)"]
    L2 --> Output["Output Tensor"]

    subgraph "fc.py Implementation"
        FC_Init["FC.__init__(hidden_sizes, activation, xavier_init)"]
        Reset["FC._reset_parameters()"]
    end
    
    FC_Init --> Reset
```
Sources: [googlehydrology/modelzoo/fc.py:21-49](), [googlehydrology/modelzoo/fc.py:101-112]()

---

## Regression Head

The `Regression` class provides a simple linear mapping from the hidden state to the target dimension. It is typically used for standard MSE-based training.

*   **Implementation**: It wraps an `nn.Linear` layer inside an `nn.Sequential` block [googlehydrology/modelzoo/head.py:83-93]().
*   **Activations**: Supports `linear`, `relu`, and `softplus` for the final output via the `output_activation` config parameter [googlehydrology/modelzoo/head.py:79-93]().
*   **Output**: Returns a dictionary containing the key `y_hat` [googlehydrology/modelzoo/head.py:107]().

Sources: [googlehydrology/modelzoo/head.py:64-93]()

---

## CMAL Head

The `CMAL` (Countable Mixture of Asymmetric Laplacians) head is used for uncertainty estimation. It models the output as a mixture of Laplace distributions, which are well-suited for the skewed distributions often found in hydrological discharge data.

### Parameters Produced
The head splits its final linear layer into four components (using `torch.chunk`) to represent the parameters of the mixture [googlehydrology/modelzoo/head.py:159]():
1.  **`mu` (Mean)**: The location parameter for each mixture component.
2.  **`b` (Scale)**: The scale parameter, constrained to be positive via `softplus` [googlehydrology/modelzoo/head.py:163-165]().
3.  **`tau` (Skewness)**: The asymmetry parameter, constrained between 0 and 1 via `sigmoid` [googlehydrology/modelzoo/head.py:166]().
4.  **`pi` (Weights)**: The mixing coefficients, constrained to sum to 1 via `softmax` [googlehydrology/modelzoo/head.py:167-169]().

### Architecture
Unlike the simple Regression head, the CMAL head includes an internal hidden layer (`fc1`) to increase expressiveness before the parameter projection (`fc2`) [googlehydrology/modelzoo/head.py:136-137]().

Sources: [googlehydrology/modelzoo/head.py:110-171]()

---

## Factory Function: `get_head`

The `get_head` function serves as the central entry point for models to attach an output layer.

| Config `head` Value | Class Instantiated | Typical Use Case |
| :--- | :--- | :--- |
| `regression` | `Regression` | Deterministic forecasting (MSE Loss) |
| `cmal` | `CMAL` | Probabilistic forecasting (CMAL Loss) |
| `cmal_deterministic` | `CMAL` | Probabilistic architecture, but used for point-estimates |

**Logic Table for `get_head`**
*   **Inputs**: `n_in` (hidden size of backbone), `n_out` (number of targets * distribution components), `n_hidden` (for CMAL internal layer) [googlehydrology/modelzoo/head.py:25-40]().
*   **Validation**: Raises `NotImplementedError` if an unsupported head is requested [googlehydrology/modelzoo/head.py:57-59]().

Sources: [googlehydrology/modelzoo/head.py:25-61]()

---

# Page: Probabilistic Sampling Utilities

# Probabilistic Sampling Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.utils.cmal_deterministic.rst](docs/source/api/googlehydrology.utils.cmal_deterministic.rst)
- [docs/source/api/googlehydrology.utils.samplingutils.rst](docs/source/api/googlehydrology.utils.samplingutils.rst)
- [googlehydrology/modelzoo/__init__.py](googlehydrology/modelzoo/__init__.py)
- [googlehydrology/modelzoo/basemodel.py](googlehydrology/modelzoo/basemodel.py)
- [googlehydrology/utils/cmal_deterministic.py](googlehydrology/utils/cmal_deterministic.py)
- [googlehydrology/utils/lstm_utils.py](googlehydrology/utils/lstm_utils.py)
- [googlehydrology/utils/samplingutils.py](googlehydrology/utils/samplingutils.py)

</details>



The probabilistic sampling utilities provide mechanisms to transform raw model outputs—such as regression values or distribution parameters—into sets of point predictions. These utilities support various uncertainty estimation techniques including **Countable Mixture of Asymmetric Laplacians (CMAL)** and **Monte-Carlo Dropout (MC-Dropout)**.

## Core Dispatcher: `sample_pointpredictions`

The `sample_pointpredictions` function in `googlehydrology/utils/samplingutils.py` acts as the primary entry point for generating samples from a model. It dispatches to specific sampling logic based on the model's head configuration `model.cfg.head` [googlehydrology/utils/samplingutils.py:24-60]().

| Head Type | Internal Function | Description |
| :--- | :--- | :--- |
| `cmal` | `sample_cmal` | Probabilistic sampling from the CMAL mixture distribution. |
| `cmal_deterministic` | `sample_cmal_deterministic` | Generates the distribution mean and 9 quantiles (0.1-0.9). |
| `regression` | `sample_mcd` | Assumes MC-Dropout to generate samples from a regression head. |

### Data Flow: Dispatcher to Implementation

The following diagram illustrates how the `BaseModel.sample()` method triggers the sampling pipeline.

**Sampling Dispatch Logic**
```mermaid
graph TD
    subgraph "BaseModel Space"
        BM["BaseModel.sample()"]
    end

    subgraph "samplingutils.py Dispatcher"
        SPD["sample_pointpredictions()"]
        HEAD_CHECK{"Check model.cfg.head"}
    end

    subgraph "Implementation Functions"
        S_CMAL["sample_cmal()"]
        S_DET["sample_cmal_deterministic()"]
        S_MCD["sample_mcd()"]
    end

    BM --> SPD
    SPD --> HEAD_CHECK
    HEAD_CHECK -- "cmal" --> S_CMAL
    HEAD_CHECK -- "cmal_deterministic" --> S_DET
    HEAD_CHECK -- "regression" --> S_MCD
```
Sources: [googlehydrology/modelzoo/basemodel.py:51-81](), [googlehydrology/utils/samplingutils.py:62-74]()

---

## CMAL Sampling Pipeline

The CMAL head outputs four parameters for each mixture component: $\mu$ (location), $b$ (scale), $\tau$ (asymmetry), and $\pi$ (mixture weight) [googlehydrology/utils/cmal_deterministic.py:31-41]().

### Probabilistic Sampling (`sample_cmal`)
The probabilistic CMAL sampler follows a two-step process:
1.  **Categorical Selection**: Samples a mixture component based on the weights $\pi$ using `torch.distributions.Categorical` [googlehydrology/utils/samplingutils.py:215-217]().
2.  **Inverse-Transform Sampling**: Samples from the selected Asymmetric Laplacian Distribution (ALD) using the `_sample_asymmetric_laplacians` helper, which implements the quantile function (PPF) of the ALD [googlehydrology/utils/samplingutils.py:153-171]().

### Deterministic Approximation
When `cmal_deterministic` is used, the system avoids random sampling to reduce variance and memory usage. It calculates:
*   The statistical mean of the mixture distribution [googlehydrology/utils/cmal_deterministic.py:51-52]().
*   Nine quantiles (0.1 to 0.9) via the Newton-Raphson method in `_search_quantile` [googlehydrology/utils/cmal_deterministic.py:110-138]().

---

## MC-Dropout Sampling

Monte-Carlo Dropout (`sample_mcd`) is used for models where `mc_dropout: True` is set in the configuration. The `_SamplingSetup` class facilitates this by:
1.  Validating that the model has dropout layers [googlehydrology/utils/samplingutils.py:185]().
2.  Ensuring the model remains in `.train()` mode during inference (to keep dropout active) or manually enabling dropout modules [googlehydrology/utils/samplingutils.py:195-201]().

The sampler runs $N$ forward passes and concatenates the results into a single tensor of shape `[batch, sequence, n_samples]` [googlehydrology/utils/samplingutils.py:284-288]().

---

## Negative Sample Handling

Hydrological targets (like discharge) are often non-negative. Sampling from distributions (like ALD or Gaussian) can produce negative values. The `_handle_negative_values` function provides two strategies [googlehydrology/utils/samplingutils.py:104-131]():

1.  **Clip**: Uses `torch.clamp` to force all values to a minimum threshold [googlehydrology/utils/samplingutils.py:133-134]().
2.  **Truncate**: Repeatedly resamples values that fall below the threshold until they are positive or the `negative_sample_max_retries` limit is reached [googlehydrology/utils/samplingutils.py:135-144]().

### Normalized Zero Threshold
Because the model operates on normalized data, the "zero" value is not necessarily `0.0`. The `_calc_normalized_zero_thresholds` function calculates the specific normalized value representing zero for each target variable using the `Scaler` [googlehydrology/utils/samplingutils.py:86-102]().

$$Threshold = -\frac{center}{scale}$$

---

## Technical Entity Map

This diagram maps the natural language concepts of sampling to the specific classes and functions in the codebase.

**Code Entity Relationship Map**
```mermaid
classDiagram
    class BaseModel {
        +sample(data, n_samples)
    }
    class samplingutils {
        +sample_pointpredictions()
        +sample_cmal()
        +sample_mcd()
        +_handle_negative_values()
    }
    class _SamplingSetup {
        +model: BaseModel
        +dropout_modules: list
        +__init__(model, data, head)
    }
    class cmal_deterministic {
        +generate_predictions()
        +_search_quantile()
    }

    BaseModel --> samplingutils : calls
    samplingutils ..> _SamplingSetup : validates setup
    samplingutils ..> cmal_deterministic : uses for deterministic mode
```
Sources: [googlehydrology/utils/samplingutils.py:174-201](), [googlehydrology/utils/cmal_deterministic.py:30-45](), [googlehydrology/modelzoo/basemodel.py:24-40]()

## Validation with `_SamplingSetup`

The `_SamplingSetup` internal class is used to verify that the model architecture is compatible with the requested sampling method. It checks:
*   **Head Consistency**: Ensures the model head matches the requested sampler (e.g., cannot run `sample_cmal` on a `regression` head) [googlehydrology/utils/samplingutils.py:180-183]().
*   **Module State**: Identifies specific sub-modules (like `forecast_embedding_net` or `hindcast_net`) that need to be managed during the sampling loop [googlehydrology/utils/samplingutils.py:189-194]().

Sources: [googlehydrology/utils/samplingutils.py:1-300](), [googlehydrology/utils/cmal_deterministic.py:1-158](), [googlehydrology/modelzoo/basemodel.py:40-81]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.training.rst](docs/source/api/googlehydrology.training.rst)
- [googlehydrology/evaluation/tester.py](googlehydrology/evaluation/tester.py)
- [googlehydrology/training/basetrainer.py](googlehydrology/training/basetrainer.py)
- [googlehydrology/training/train.py](googlehydrology/training/train.py)
- [googlehydrology/utils/errors.py](googlehydrology/utils/errors.py)

</details>



The training pipeline in OpenHydroNet orchestrates the transformation of raw hydrological data into optimized neural network weights. It manages the lifecycle of an experiment, including model initialization, data loading, iterative optimization via backpropagation, validation monitoring, and checkpointing.

The entry point for training is typically the `start_training` function [googlehydrology/training/train.py:19-35](), which instantiates a `BaseTrainer` and executes the training loop.

## Training Lifecycle Overview

The training process follows a structured sequence from CLI invocation to the final model checkpoint.

### 1. Initialization
The `BaseTrainer` is initialized with a `Config` object. During `initialize_training()`, the system sets up the execution environment:
*   **Hardware Selection**: Detects and assigns the `device` (CUDA, MPS, or CPU) [googlehydrology/training/basetrainer.py:104]().
*   **Data Preparation**: Initializes the `Dataset` and `MultimetDataLoader` [googlehydrology/training/basetrainer.py:190-193]().
*   **Model & Optimizer**: Loads the architecture via `get_model` and sets up the optimizer (e.g., Adam) and learning rate schedulers [googlehydrology/training/basetrainer.py:114-121]().
*   **Loss & Regularization**: Configures the primary loss function (e.g., `CMALLoss`) and any additional regularization terms like `ForecastOverlapMSERegularization` [googlehydrology/training/basetrainer.py:122-129]().

### 2. The Training Loop
The core logic resides in `train_and_validate()`. For each epoch, the trainer:
*   Iterates through batches provided by the `MultimetDataLoader`.
*   Performs a forward pass, often using `torch.amp.autocast` for mixed-precision efficiency [googlehydrology/training/basetrainer.py:26]().
*   Computes loss and applies gradient clipping to prevent exploding gradients.
*   Updates model weights via the optimizer.

### 3. Validation and Checkpointing
At the end of each epoch (or a specified frequency), the trainer:
*   Invokes a `BaseTester` to evaluate the model on the validation period [googlehydrology/training/basetrainer.py:130-136]().
*   Logs metrics (NSE, KGE, etc.) and hydrograph plots to TensorBoard via the `Logger` [googlehydrology/training/logger.py:41]().
*   Saves a model checkpoint (`.pt` file) to the run directory.

### Training System Architecture

The diagram below illustrates the relationship between the high-level training components and the specific code entities that implement them.

**Training Component Mapping**
```mermaid
graph TD
    subgraph "CLI / Orchestration"
        RUN["run.py"] -- calls --> START["train.py: start_training()"]
    end

    subgraph "Core Training Logic"
        START -- instantiates --> BT["BaseTrainer (basetrainer.py)"]
        BT -- manages --> LOOP["train_and_validate() loop"]
    end

    subgraph "Optimization & Loss"
        BT -- uses --> LOSS["BaseLoss (loss.py)"]
        BT -- uses --> REG["BaseRegularization (regularization.py)"]
        BT -- uses --> OPT["torch.optim.Optimizer"]
    end

    subgraph "Data & Evaluation"
        BT -- owns --> MDL["MultimetDataLoader"]
        BT -- owns --> VAL["BaseTester (tester.py)"]
        VAL -- logs to --> LOG["Logger (logger.py)"]
    end

    LOOP --> MDL
    LOOP --> LOSS
    LOOP --> REG
    LOOP --> VAL
```
Sources: [googlehydrology/training/train.py:19-35](), [googlehydrology/training/basetrainer.py:49-73](), [googlehydrology/evaluation/tester.py:60-76]()

## Key Subsystems

### BaseTrainer and Training Loop
The `BaseTrainer` is the central coordinator. It handles complex logic such as **Target Noise Augmentation**, where Gaussian noise is added to training targets to improve robustness, and **Fine-tuning**, where specific `module_parts` of a pre-trained model are unfrozen while others remain locked.

For details, see [BaseTrainer and Training Loop](#5.1).

### Loss Functions and Regularization
OpenHydroNet supports both deterministic (MSE) and probabilistic (CMAL) loss functions. The system allows for multi-frequency loss computation and the composition of "Regularization Terms" that are added to the primary loss to enforce physical or structural constraints (e.g., consistency between overlapping forecast windows).

For details, see [Loss Functions and Regularization](#5.2).

### Logging and Experiment Tracking
Reproducibility is managed by the `Logger` class. It captures the full `Config`, the current `git hash`, and any uncommitted `git diff`. During training, it streams scalars to TensorBoard and generates hydrograph visualizations to help researchers monitor model performance in real-time.

For details, see [Logging and Experiment Tracking](#5.3).

## Training Data Flow

This diagram traces how data and gradients flow through the code entities during a single training step.

**Step Execution Data Flow**
```mermaid
graph LR
    subgraph "Data Input"
        BATCH["Batch Tensor"] -- from --> MDL["MultimetDataLoader"]
    end

    subgraph "Forward & Backward"
        MDL -- input --> MODEL["BaseModel.forward()"]
        MODEL -- "pred_y" --> LOSS_OBJ["BaseLoss.calculate_loss()"]
        LOSS_OBJ -- "total_loss" --> BACK["loss.backward()"]
    end

    subgraph "State Update"
        BACK -- gradients --> CLIP["torch.nn.utils.clip_grad_norm_"]
        CLIP --> STEP["Optimizer.step()"]
    end

    subgraph "Monitoring"
        LOSS_OBJ -- "scalars" --> TB["Logger.log_step()"]
    end
```
Sources: [googlehydrology/training/basetrainer.py:138-147](), [googlehydrology/training/basetrainer.py:25-26](), [googlehydrology/training/loss.py:40-51]()

---

# Page: BaseTrainer and Training Loop

# BaseTrainer and Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.training.basetrainer.rst](docs/source/api/googlehydrology.training.basetrainer.rst)
- [docs/source/api/googlehydrology.training.train.rst](docs/source/api/googlehydrology.training.train.rst)
- [googlehydrology/evaluation/tester.py](googlehydrology/evaluation/tester.py)
- [googlehydrology/modelzoo/positional_encoding.py](googlehydrology/modelzoo/positional_encoding.py)
- [googlehydrology/training/__init__.py](googlehydrology/training/__init__.py)
- [googlehydrology/training/basetrainer.py](googlehydrology/training/basetrainer.py)
- [googlehydrology/training/logger.py](googlehydrology/training/logger.py)
- [googlehydrology/training/regularization.py](googlehydrology/training/regularization.py)

</details>



The `BaseTrainer` class in `googlehydrology/training/basetrainer.py` is the central orchestrator for the model training lifecycle. It manages resource initialization (datasets, models, optimizers), executes the training and validation loops, handles mixed-precision arithmetic, and manages checkpointing.

## Trainer Initialization

The `BaseTrainer` is initialized with a `Config` object [googlehydrology/training/basetrainer.py:58-60](). During initialization, it sets up the run directory structure, configures logging, and determines the starting epoch by checking for existing checkpoints in the run directory [googlehydrology/training/basetrainer.py:79-87]().

### Device Selection
The trainer automatically detects and selects the appropriate hardware accelerator [googlehydrology/training/basetrainer.py:104](). The logic supports:
*   **CUDA**: Standard NVIDIA GPU acceleration.
*   **MPS**: Metal Performance Shaders for Apple Silicon.
*   **CPU**: Fallback if no accelerators are found or if explicitly requested in `cfg.device`.

### `initialize_training()`
This method prepares the trainer for the execution loop [googlehydrology/training/basetrainer.py:182](). It performs the following sequence:
1.  **Dataset/Loader**: Initializes the training dataset and `MultimetDataLoader` [googlehydrology/training/basetrainer.py:190-193]().
2.  **Model**: Loads the architecture via `get_model()` and moves it to the target device [googlehydrology/training/basetrainer.py:196]().
3.  **Optimizer**: Initializes the optimizer (e.g., Adam, AdamW) using `get_optimizer()` [googlehydrology/training/basetrainer.py:214]().
4.  **Loss & Regularization**: Sets up the primary loss object and attaches any regularization terms defined in the config [googlehydrology/training/basetrainer.py:217-220]().
5.  **State Restoration**: If continuing a run, it restores the model weights and optimizer state from the latest `.pt` file [googlehydrology/training/basetrainer.py:202-211]().

**Sources:** [googlehydrology/training/basetrainer.py:49-223](), [googlehydrology/training/__init__.py:26-157]()

## Training Loop and Mixed Precision

The main entry point for training is `train_and_validate()` [googlehydrology/training/basetrainer.py:225](), which iterates through epochs until the maximum number specified in the configuration is reached.

### Training Execution Flow
For each epoch, the trainer calls `_train_epoch()` [googlehydrology/training/basetrainer.py:270](). The internal flow for a single batch is illustrated below:

#### Data Flow: Batch Training Step
```mermaid
graph TD
    subgraph "Data Preparation"
    A["DataLoader"] --> B["Batch Tensors"]
    B --> C["Device Transfer (CUDA/MPS)"]
    end

    subgraph "Forward Pass"
    C --> D["Mixed Precision autocast()"]
    D --> E["Model Forward"]
    E --> F["Loss Computation"]
    F --> G["Regularization Addition"]
    end

    subgraph "Backward Pass"
    G --> H["GradScaler.scale(loss)"]
    H --> I["loss.backward()"]
    I --> J["Gradient Clipping"]
    J --> K["GradScaler.step(optimizer)"]
    K --> L["GradScaler.update()"]
    end
```
**Sources:** [googlehydrology/training/basetrainer.py:270-368]()

### Key Training Features
*   **Mixed Precision**: The trainer uses `torch.amp.autocast` and `GradScaler` to accelerate training on supported hardware while maintaining numerical stability [googlehydrology/training/basetrainer.py:221, 319-322]().
*   **Gradient Clipping**: To prevent exploding gradients, `torch.nn.utils.clip_grad_norm_` is applied before the optimizer step if `cfg.clip_gradient_norm` is set [googlehydrology/training/basetrainer.py:332-336]().
*   **Target Noise Augmentation**: If `cfg.target_noise_std` is provided, the trainer adds Gaussian noise to the training targets to improve model robustness [googlehydrology/training/basetrainer.py:314-317]().
*   **Subsequent NaN Handling**: The trainer can be configured via `allow_subsequent_nan_losses` to tolerate a specific number of batches with NaN losses before crashing [googlehydrology/training/basetrainer.py:345-356]().

## Fine-tuning and Freezing

When `cfg.is_finetuning` is true, the trainer employs specific logic to adapt a pre-trained model to new data or tasks.

### `_freeze_model_parts()`
This method manages parameter trainability [googlehydrology/training/basetrainer.py:149](). It first sets `requires_grad = False` for all model parameters. It then selectively unfreezes modules specified in `cfg.finetune_modules` [googlehydrology/training/basetrainer.py:157-176](). This allows for:
*   **Head-only tuning**: Only training the final regression layers.
*   **Partial unfreezing**: Training specific components like the `forecast_lstm` while keeping the `hindcast_lstm` fixed.

**Sources:** [googlehydrology/training/basetrainer.py:149-181]()

## Validation and Checkpointing

At the end of every epoch, the trainer performs validation and state persistence.

### Validation Loop
The `_validate_epoch()` method uses a `BaseTester` instance to evaluate the model on the validation period [googlehydrology/training/basetrainer.py:370-384](). Unlike training, validation:
1.  Sets the model to `eval()` mode.
2.  Disables gradient calculation (`torch.no_grad()`).
3.  Computes metrics (e.g., NSE, KGE) and logs them to TensorBoard via the `Logger` [googlehydrology/training/logger.py:179-214]().

### Checkpoint Management
The trainer saves the model state at the end of every epoch using `_save_weights()` [googlehydrology/training/basetrainer.py:410]().
*   **Filename Convention**: Weights are saved as `model_epochXXX.pt` [googlehydrology/training/basetrainer.py:416]().
*   **State Dictionary**: The checkpoint includes the `model.state_dict()`, `optimizer.state_dict()`, and the current epoch number [googlehydrology/training/basetrainer.py:412-415]().

#### Entity Relationship: Training Components
```mermaid
classDiagram
    class BaseTrainer {
        +Config cfg
        +BaseModel model
        +BaseLoss loss_obj
        +Optimizer optimizer
        +initialize_training()
        +train_and_validate()
        -_train_epoch()
        -_validate_epoch()
    }
    class MultimetDataLoader {
        +Dataset ds
        +collate_fn()
    }
    class Logger {
        +SummaryWriter writer
        +log_step()
        +summarise()
    }
    class BaseTester {
        +evaluate()
    }

    BaseTrainer --> MultimetDataLoader : drives
    BaseTrainer --> Logger : reports to
    BaseTrainer --> BaseTester : uses for validation
    BaseTrainer --> Config : configured by
```
**Sources:** [googlehydrology/training/basetrainer.py:49-76](), [googlehydrology/training/logger.py:27-58](), [googlehydrology/evaluation/tester.py:60-118]()

---

# Page: Loss Functions and Regularization

# Loss Functions and Regularization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.training.loss.rst](docs/source/api/googlehydrology.training.loss.rst)
- [docs/source/api/googlehydrology.training.regularization.rst](docs/source/api/googlehydrology.training.regularization.rst)
- [googlehydrology/evaluation/metrics.py](googlehydrology/evaluation/metrics.py)
- [googlehydrology/modelzoo/head.py](googlehydrology/modelzoo/head.py)
- [googlehydrology/modelzoo/positional_encoding.py](googlehydrology/modelzoo/positional_encoding.py)
- [googlehydrology/training/__init__.py](googlehydrology/training/__init__.py)
- [googlehydrology/training/logger.py](googlehydrology/training/logger.py)
- [googlehydrology/training/loss.py](googlehydrology/training/loss.py)
- [googlehydrology/training/regularization.py](googlehydrology/training/regularization.py)

</details>



This page details the implementation of loss functions and regularization strategies within the training pipeline. The system is designed to support multi-frequency predictions, multi-target weighting, and specific hydrological constraints through custom regularization terms.

## Loss System Architecture

The loss system is built around a flexible base class, `BaseLoss`, which handles the complexities of time-series subsetting, multi-frequency support, and target weighting.

### BaseLoss and Data Flow
`BaseLoss` [googlehydrology/training/loss.py:26-50]() provides the template for all training objectives. It manages:
*   **Time Subsetting**: Automatically slices predictions and ground truth based on the `predict_last_n` configuration [googlehydrology/training/loss.py:61]().
*   **Frequency Handling**: Iterates through configured frequencies (e.g., daily, hourly) while ignoring those in `no_loss_frequencies` [googlehydrology/training/loss.py:62-66]().
*   **Target Weighting**: Applies weights to different target variables (e.g., discharge at different gauges) based on `target_loss_weights` [googlehydrology/training/loss.py:81-96]().

### Loss Calculation Diagram
The following diagram illustrates how the `forward` method in `BaseLoss` processes data before calling the specific implementation in subclasses.

**Loss Data Processing Flow**
```mermaid
graph TD
    subgraph "BaseLoss.forward [googlehydrology/training/loss.py:98]"
        A["Input: prediction, data (dicts)"] --> B{"Loop over Frequencies"}
        B --> C["_subset_in_time [googlehydrology/training/loss.py:132]"]
        C --> D{"Loop over Targets"}
        D --> E["_subset_target [googlehydrology/training/loss.py:157]"]
        E --> F["_get_loss (Subclass Implementation)"]
        F --> G["Apply Target Weight"]
        G --> H["Accumulate Losses"]
        H --> I["Add Regularization Terms"]
        I --> J["Return Total Loss"]
    end
```
Sources: [googlehydrology/training/loss.py:98-175]()

## Implemented Loss Functions

The `get_loss_obj` factory [googlehydrology/training/__init__.py:84-113]() instantiates the appropriate loss class based on the YAML configuration.

| Loss Name | Class | Purpose |
| :--- | :--- | :--- |
| `MSE` | `MaskedMSELoss` | Standard Mean Squared Error, ignoring NaN values [googlehydrology/training/loss.py:101](). |
| `NSE` | `MaskedNSELoss` | Nash-Sutcliffe Efficiency, often used for hydrological model benchmarking [googlehydrology/training/loss.py:103](). |
| `RMSE` | `MaskedRMSELoss` | Root Mean Squared Error [googlehydrology/training/loss.py:105](). |
| `CMALLoss` | `MaskedCMALLoss` | Negative Log Likelihood for the Countable Mixture of Asymmetric Laplacians [googlehydrology/training/loss.py:107](). |

### CMAL Loss and Head
The `CMALLoss` is specifically paired with the `CMAL` head [googlehydrology/modelzoo/head.py:110](). The head outputs four parameters per distribution component: `mu` (mean), `b` (scale), `tau` (skewness), and `pi` (mixture weight) [googlehydrology/modelzoo/head.py:159-171]().

**CMAL Code Entity Relationship**
```mermaid
classDiagram
    class CMAL_Head {
        +forward(x) dict
        -fc1: Linear
        -fc2: Linear
    }
    class MaskedCMALLoss {
        +_get_loss(y_hat, y)
    }
    class CMAL_Output {
        +mu: Tensor
        +b: Tensor
        +tau: Tensor
        +pi: Tensor
    }
    CMAL_Head --> CMAL_Output : "generates"
    MaskedCMALLoss ..> CMAL_Output : "consumes for NLL"
```
Sources: [googlehydrology/modelzoo/head.py:110-171](), [googlehydrology/training/loss.py:106-107]()

## Regularization

Regularization terms are implemented as `torch.nn.Module` subclasses that inherit from `BaseRegularization` [googlehydrology/training/regularization.py:21](). These terms are added to the primary loss during the `BaseLoss.forward` pass [googlehydrology/training/loss.py:171-175]().

### Available Regularizers

1.  **ForecastOverlapMSERegularization**: Used primarily with the `HandoffForecastLSTM`. It penalizes the difference between the hindcast state and the forecast state during the overlap period to ensure a smooth transition [googlehydrology/training/regularization.py:72-127]().
2.  **TiedFrequencyMSERegularization**: Penalizes differences between predictions made at different temporal frequencies (e.g., daily vs. hourly) for the same time steps [googlehydrology/training/__init__.py:142]().

### Regularization Composition
The `get_regularization_obj` function parses the configuration and returns a list of active regularizers [googlehydrology/training/__init__.py:116-157]().

**Regularization Integration**
```mermaid
graph LR
    subgraph "training/__init__.py"
        GR["get_regularization_obj"]
    end
    subgraph "training/regularization.py"
        BR["BaseRegularization"]
        FOM["ForecastOverlapMSERegularization"]
        TFM["TiedFrequencyMSERegularization"]
    end
    GR -- "instantiates" --> FOM
    GR -- "instantiates" --> TFM
    FOM -- "inherits" --> BR
    TFM -- "inherits" --> BR
    
    subgraph "training/loss.py"
        BL["BaseLoss"]
    end
    BR -- "registered in" --> BL
```
Sources: [googlehydrology/training/__init__.py:116-157](), [googlehydrology/training/regularization.py:21-72](), [googlehydrology/training/loss.py:69]()

## Optimization

The training process is driven by the `get_optimizer` factory [googlehydrology/training/__init__.py:26](). It supports several standard PyTorch optimizers, including:
*   **Adam / AdamW**: Default choices for most experiments [googlehydrology/training/__init__.py:43-50]().
*   **SGD / ASGD**: Stochastic Gradient Descent variants [googlehydrology/training/__init__.py:51-58]().
*   **RMSprop / Adagrad / Adadelta**: Adaptive learning rate methods [googlehydrology/training/__init__.py:59-71]().

The optimizer is initialized with the model parameters and the `initial_learning_rate` from the `Config` [googlehydrology/training/__init__.py:45](). On GPU devices, the `fused=True` flag is enabled for supported optimizers to improve performance [googlehydrology/training/__init__.py:45]().

Sources: [googlehydrology/training/__init__.py:26-81]()

---

# Page: Logging and Experiment Tracking

# Logging and Experiment Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.training.logger.rst](docs/source/api/googlehydrology.training.logger.rst)
- [docs/source/api/googlehydrology.utils.logging_utils.rst](docs/source/api/googlehydrology.utils.logging_utils.rst)
- [googlehydrology/datasetzoo/caravan.py](googlehydrology/datasetzoo/caravan.py)
- [googlehydrology/datasetzoo/mfdata_loader.py](googlehydrology/datasetzoo/mfdata_loader.py)
- [googlehydrology/modelzoo/positional_encoding.py](googlehydrology/modelzoo/positional_encoding.py)
- [googlehydrology/run.py](googlehydrology/run.py)
- [googlehydrology/training/__init__.py](googlehydrology/training/__init__.py)
- [googlehydrology/training/logger.py](googlehydrology/training/logger.py)
- [googlehydrology/training/regularization.py](googlehydrology/training/regularization.py)
- [googlehydrology/utils/logging_utils.py](googlehydrology/utils/logging_utils.py)
- [googlehydrology/utils/tqdm.py](googlehydrology/utils/tqdm.py)

</details>



The OpenHydroNet codebase provides a robust infrastructure for experiment tracking, ensuring that every training run is reproducible and its progress is visible in real-time. This system integrates PyTorch's TensorBoard `SummaryWriter`, custom hydrograph visualization, and automated metadata capture (Git state and configuration snapshots).

## System Architecture

The logging system is centered around the `Logger` class, which orchestrates data flow between the training loop and various storage backends (disk and TensorBoard).

### Logging Data Flow
The following diagram illustrates how metrics and artifacts move from the training environment to persistent storage.

**Title: Experiment Tracking Data Flow**
```mermaid
graph TD
    subgraph "Training Loop (BaseTrainer)"
        A["train_and_validate()"] --> B["Logger.log_step()"]
        A --> C["Logger.summarise()"]
    end

    subgraph "Logger (training/logger.py)"
        B --> D{{"_metrics (defaultdict)"}}
        D --> E["SummaryWriter.add_scalar()"]
        C --> F["SummaryWriter.add_scalar()"]
        G["log_figures()"] --> H["do_log_figures()"]
    end

    subgraph "Storage / Visualization"
        E --> TB[("TensorBoard Events")]
        F --> TB
        H --> IMG[(".png Hydrographs")]
        H --> TB
        CFG["Config.dump_config()"] --> YML[("config.yml")]
        GIT["save_git_diff()"] --> DIFF[(".diff files")]
    end

    style TB stroke-dasharray: 5 5
```
**Sources:** [googlehydrology/training/logger.py:27-58](), [googlehydrology/training/logger.py:131-153](), [googlehydrology/training/logger.py:165-214]()

## Core Components

### The Logger Class
The `Logger` class in `googlehydrology/training/logger.py` is initialized at the start of a run. It manages the directory structure for logs and handles the switching between `train` and `valid` tags to organize TensorBoard curves [googlehydrology/training/logger.py:27-84]().

Key behaviors include:
* **Step Logging**: `log_step()` records batch-wise metrics. In training mode, it writes to TensorBoard every `log_interval` steps [googlehydrology/training/logger.py:131-153]().
* **Epoch Summarization**: `summarise()` computes averages for training metrics and weighted averages (by sample count) for validation metrics across basins [googlehydrology/training/logger.py:165-214]().
* **Hydrograph Logging**: `log_figures()` exports Matplotlib figures (typically hydrographs) to both the `img_log_dir` on disk and the TensorBoard image tab [googlehydrology/training/logger.py:97-129]().

### Reproducibility Utilities
To ensure experiments can be replicated, the system captures the exact state of the code and configuration.

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Git Hash** | `get_git_hash()` | Captures the current commit hash via `git describe --always` [googlehydrology/utils/logging_utils.py:87-114](). |
| **Git Diff** | `save_git_diff()` | If the repository is "dirty", it writes a `.diff` file to the run directory containing uncommitted changes [googlehydrology/utils/logging_utils.py:117-160](). |
| **Config Snapshot** | `Config.dump_config()` | Saves the final resolved `Config` object as a `config.yml` in the run folder [googlehydrology/training/logger.py:53-53](). |
| **Package Version** | `__version__` | Stores the `googlehydrology` version string in the run metadata [googlehydrology/training/logger.py:50-50](). |

**Sources:** [googlehydrology/training/logger.py:42-54](), [googlehydrology/utils/logging_utils.py:87-160]()

## Logging Infrastructure and Utilities

### Global Logging Setup
The `setup_logging()` function in `logging_utils.py` configures the standard Python `logging` library to output to both a file (`output.log`) and `stdout` [googlehydrology/utils/logging_utils.py:43-68]().

**Key Features:**
* **Warning Filtering**: Uses `WarningOnceFilter` to prevent repetitive warnings from flooding the logs [googlehydrology/utils/logging_utils.py:25-40]().
* **Tqdm Integration**: Uses `logging_redirect_tqdm` to ensure log messages don't break progress bar rendering [googlehydrology/utils/logging_utils.py:84-84]().
* **Exception Capture**: Overrides `sys.excepthook` to ensure uncaught exceptions are written to the log file [googlehydrology/utils/logging_utils.py:71-75]().
* **Third-party Suppression**: Forces noisy libraries (e.g., `matplotlib`, `zarr`, `fsspec`) to `INFO` level [googlehydrology/utils/logging_utils.py:78-82]().

### Auto-Refreshing Progress Bars
The `AutoRefreshTqdm` class extends `tqdm` to solve UI issues in multi-processed or multi-bar environments. It triggers a `refresh_all()` call whenever a bar is initialized or closed, ensuring the terminal display remains synchronized [googlehydrology/utils/tqdm.py:18-36]().

**Title: Logging and UI Utility Association**
```mermaid
classDiagram
    class Logger {
        +writer: SummaryWriter
        +log_step(metrics)
        +summarise()
        +log_figures(figs)
    }
    class WarningOnceFilter {
        +_seen: set
        +filter(record)
    }
    class AutoRefreshTqdm {
        +refresh_all()
        +close()
    }
    
    Logger ..> get_git_hash : uses
    Logger ..> save_git_diff : uses
    setup_logging ..> WarningOnceFilter : installs
    run_py ..> setup_logging : calls
    run_py ..> AutoRefreshTqdm : configures for Dask
```
**Sources:** [googlehydrology/run.py:87-91](), [googlehydrology/utils/logging_utils.py:43-57](), [googlehydrology/utils/tqdm.py:18-36]()

## Execution Integration
In `googlehydrology/run.py`, the logging system is initialized based on the CLI arguments. If the mode is `evaluate` or `infer`, `setup_logging` is called to direct output to the specific run directory [googlehydrology/run.py:84-91](). Additionally, if the `logging_level` is set to `DEBUG`, a `TqdmCallback` is registered for Dask operations to provide visibility into parallel data loading tasks [googlehydrology/run.py:106-114]().

**Sources:** [googlehydrology/run.py:78-114]()

---

# Page: Evaluation and Inference

# Evaluation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.evaluation.rst](docs/source/api/googlehydrology.evaluation.rst)
- [googlehydrology/evaluation/tester.py](googlehydrology/evaluation/tester.py)
- [googlehydrology/training/basetrainer.py](googlehydrology/training/basetrainer.py)

</details>



The evaluation subsystem in OpenHydroNet is responsible for running trained models in inference mode, calculating hydrological performance metrics, and generating visualizations. It is designed to handle large-scale multi-basin datasets, ensuring that predictions are temporally aligned and stored in efficient formats for post-processing.

### System Overview and Code Entities

The evaluation process is orchestrated by "Tester" classes which manage the transition from PyTorch tensors to scientifically relevant `xarray` datasets.

**Evaluation Data Flow**
```mermaid
graph TD
    subgraph "Inference Logic"
        A["run.py (eval_run)"] --> B["get_tester()"]
        B --> C["BaseTester.evaluate()"]
    end

    subgraph "Core Components"
        C --> D["MultimetDataLoader"]
        C --> E["BaseModel (eval mode)"]
        C --> F["Metrics Dispatcher"]
    end

    subgraph "Output Space"
        F --> G["test_metrics.csv"]
        E --> H["test_results.zarr"]
        G --> I["Plots/Visualizations"]
    end

    style A stroke-dasharray: 5 5
```
**Sources:** [googlehydrology/evaluation/tester.py:60-76](), [googlehydrology/run.py:195-215]()

### Tester Classes and Inference Loop

Evaluation is centered around the `BaseTester` class and its specialized derivatives. The `evaluate()` method executes the inference loop, which iterates through basins, collects model outputs, and performs temporal alignment [googlehydrology/evaluation/tester.py:180-202]().

*   **`RegressionTester`**: Used for standard point-prediction models. It organizes outputs into `xarray` variables for observations and simulations [googlehydrology/evaluation/tester.py:448-450]().
*   **`UncertaintyTester`**: Handles probabilistic models (e.g., CMAL or MC-Dropout). It manages sample reduction strategies like `MEAN` or `MEDIAN` and stores uncertainty bounds [googlehydrology/evaluation/tester.py:530-550]().

For a deep dive into the inference loop, basin-wise iteration using `itertools.groupby`, and Zarr storage, see **[BaseTester, RegressionTester, and UncertaintyTester](#6.1)**.

**Sources:** [googlehydrology/evaluation/tester.py:60-65](), [googlehydrology/evaluation/tester.py:448-450](), [googlehydrology/evaluation/tester.py:530-550]()

### Hydrological Metrics

The system includes a comprehensive suite of metrics implemented in `evaluation/metrics.py`. These metrics are calculated via the `calculate_metrics` dispatcher, which masks `NaN` values to ensure valid comparisons across different lead times and basins [googlehydrology/evaluation/metrics.py:40-43]().

| Metric Category | Key Metrics |
|:---|:---|
| **Overall Agreement** | NSE, KGE, RMSE, Pearson-r |
| **Bias Components** | Alpha-NSE, Beta-NSE, Beta-KGE |
| **Flow Dynamics** | FHV (High Vol), FMS (Slope), FLV (Low Vol) |
| **Peak Analysis** | Peak-Timing, Missed-Peaks, Peak-MAPE |

For mathematical definitions and the behavior of the metrics dispatcher, see **[Hydrological Metrics](#6.2)**.

**Sources:** [googlehydrology/evaluation/metrics.py:30-60](), [googlehydrology/evaluation/tester.py:40-43]()

### Result Visualization and Analysis

Once inference is complete, the results are visualized using utilities in `evaluation/plots.py` and tutorial-specific backends. These tools allow developers to inspect model performance qualitatively through hydrographs and quantitatively through lead-time analysis.

**Entity Association: Evaluation to Visualization**
```mermaid
graph LR
    subgraph "Code Entity Space"
        T["tester.py"] -- "saves" --> Z["test_results.zarr"]
        T -- "saves" --> CSV["test_metrics.csv"]
        P["plots.py"] -- "reads" --> Z
        B["backend.py (tutorial)"] -- "aggregates" --> CSV
    end

    subgraph "Visual Output"
        P --> H["Hydrographs"]
        B --> LT["Lead-time Performance"]
        B --> MAP["Spatial Performance Map"]
    end
```
**Sources:** [googlehydrology/evaluation/plots.py:10-30](), [googlehydrology/evaluation/tester.py:315-330]()

The visualization suite supports:
*   **Hydrograph Plotting**: Plotting observed vs. simulated discharge with optional uncertainty bands [googlehydrology/evaluation/plots.py:50-80]().
*   **Performance Decay**: Plotting metrics (like NSE) as a function of forecast lead time to identify model horizon limits.
*   **Spatial Analysis**: Mapping metrics across basins using shapefiles.

For details on generating these figures and using the tutorial backend utilities, see **[Result Visualization and Plots](#6.3)**.

**Sources:** [googlehydrology/evaluation/tester.py:39-43](), [googlehydrology/evaluation/plots.py:1-100]()

---

# Page: BaseTester, RegressionTester, and UncertaintyTester

# BaseTester, RegressionTester, and UncertaintyTester

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/make.bat](docs/make.bat)
- [docs/source/api/googlehydrology.evaluation.tester.rst](docs/source/api/googlehydrology.evaluation.tester.rst)
- [docs/source/api/googlehydrology.evaluation.utils.rst](docs/source/api/googlehydrology.evaluation.utils.rst)
- [googlehydrology/evaluation/evaluate.py](googlehydrology/evaluation/evaluate.py)
- [googlehydrology/evaluation/tester.py](googlehydrology/evaluation/tester.py)
- [googlehydrology/evaluation/utils.py](googlehydrology/evaluation/utils.py)
- [googlehydrology/training/basetrainer.py](googlehydrology/training/basetrainer.py)
- [test/test_tester.py](test/test_tester.py)
- [test/test_union_features.py](test/test_union_features.py)

</details>



The evaluation subsystem in OpenHydroNet provides a robust framework for running inference on trained models. It handles the complexities of basin-wise data iteration, temporal alignment between predictions and observations, and the storage of multi-frequency results using the Zarr format.

## Tester Hierarchy and Purpose

The evaluation logic is encapsulated in a class hierarchy defined in `googlehydrology/evaluation/tester.py`. 

*   **`BaseTester`**: The abstract base class that manages common infrastructure: device selection, model weight loading, loss object initialization, and the high-level `evaluate()` loop [googlehydrology/evaluation/tester.py:60-118]().
*   **`RegressionTester`**: Specialized for deterministic models. It handles standard regression output and converts model tensors into `xarray` structures with appropriate variable names (e.g., `_sim` suffix) [googlehydrology/evaluation/tester.py:273-280]().
*   **`UncertaintyTester`**: Specialized for probabilistic models (e.g., CMAL). It supports Monte Carlo (MC) Dropout during inference and provides sample reduction methods (MEAN or MEDIAN) to generate deterministic point estimates from probabilistic distributions [googlehydrology/evaluation/tester.py:349-365]().

### Code Entity Mapping: Tester Infrastructure

This diagram illustrates how the tester classes interact with the configuration and data pipeline entities.

Title: Evaluation System Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Inference Loop"]
        B["Result Storage"]
        C["Basin Iteration"]
    end

    subgraph "Code Entity Space"
        A --> BT_E["BaseTester.evaluate()"]
        BT_E --> BBS["BasinBatchSampler"]
        BBS --> SI["SampleIndexer"]
        B --> XA["xarray.Dataset"]
        XA --> ZARR["Zarr Storage"]
        C --> ITG["itertools.groupby"]
    end

    BT_E -.-|"[googlehydrology/evaluation/tester.py:180-265]"| BT_E
    BBS -.-|"[googlehydrology/evaluation/utils.py:68-114]"| BBS
    SI -.-|"[googlehydrology/datasetzoo/multimet.py:20]"| SI
```
Sources: [googlehydrology/evaluation/tester.py:60-265](), [googlehydrology/evaluation/utils.py:68-114]().

## The `evaluate()` Inference Loop

The core logic of evaluation resides in `BaseTester.evaluate()`. This method orchestrates the transition from model tensors to hydrological metrics.

1.  **Model Preparation**: The model is set to `.eval()` mode. If `mc_dropout` is enabled in the `UncertaintyTester`, dropout layers remain active to allow for ensemble variance estimation [googlehydrology/evaluation/tester.py:214-220]().
2.  **Basin-Wise Iteration**: The loop uses a `BasinBatchSampler` to ensure that batches contain samples from only one basin at a time, which is critical for stateful models and per-basin metric calculation [googlehydrology/evaluation/utils.py:68-72]().
3.  **Inference and Alignment**:
    *   The model generates predictions in the `autocast` context for performance [googlehydrology/evaluation/tester.py:228-230]().
    *   Results are grouped by basin using `itertools.groupby` [googlehydrology/evaluation/tester.py:241]().
    *   Predictions are unscaled using the `Scaler` and aligned with the original time coordinates of the observations [googlehydrology/evaluation/tester.py:245-255]().

### Data Flow: Batch to Basin Results

Title: Inference Data Flow
```mermaid
graph LR
    LDR["MultimetDataLoader"] --> BATCH["Tensor Batch"]
    BATCH --> MODEL["BaseModel.forward()"]
    MODEL --> RAW_PRED["Raw Predictions"]
    RAW_PRED --> GROUP["itertools.groupby(basin)"]
    GROUP --> ALIGN["Temporal Alignment"]
    ALIGN --> XR_VARS["_create_xarray_data_vars()"]
    XR_VARS --> ZARR_OUT["test_results.zarr"]

    style GROUP stroke-dasharray: 5 5
```
Sources: [googlehydrology/evaluation/tester.py:210-265](), [googlehydrology/evaluation/tester.py:311-346]().

## Regression and Uncertainty Handling

### RegressionTester
The `RegressionTester` implements `_create_xarray_data_vars()` to transform raw NumPy arrays into a dictionary of `xarray.DataArray` objects. It automatically appends the `_sim` suffix to target variables to distinguish them from observations (`_obs`) [googlehydrology/evaluation/tester.py:311-346]().

### UncertaintyTester and Sample Reduction
The `UncertaintyTester` handles models that output multiple samples (e.g., from CMAL or MC-Dropout).
*   **Sample Reduction**: Controlled by `cfg.tester_samples_reduction`. It can reduce multiple samples to a single point prediction using `MEAN` or `MEDIAN` [googlehydrology/evaluation/tester.py:365-375]().
*   **MC-Dropout**: If `cfg.mc_dropout` is True, the tester runs the forward pass multiple times (defined by `cfg.number_of_samples`) to estimate predictive uncertainty [googlehydrology/evaluation/tester.py:355-360]().

| Feature | RegressionTester | UncertaintyTester |
| :--- | :--- | :--- |
| **Output Type** | Deterministic (Point) | Probabilistic (Distribution) |
| **Sample Handling** | Single pass | Multi-sample reduction (Mean/Median) |
| **Dropout Mode** | `.eval()` (Fixed) | Optional MC-Dropout (Active) |
| **Data Var Creation** | `_create_xarray_data_vars` | Inherited with reduction logic |

Sources: [googlehydrology/evaluation/tester.py:273-310](), [googlehydrology/evaluation/tester.py:349-415](), [googlehydrology/utils/config.py:53]().

## Temporal Alignment and Storage

The tester ensures that predictions are correctly mapped back to their `date` and `lead_time` coordinates. 

*   **Temporal Logic**: Because models may use different frequencies (e.g., daily vs. hourly), the tester uses `get_frequency_factor` to align the prediction steps with the target data frequency [googlehydrology/evaluation/tester.py:255-260]().
*   **Zarr Storage**: Evaluation results are stored in a Zarr hierarchy within the run directory. This allows for efficient, chunked access to predictions across thousands of basins and long time series [googlehydrology/evaluation/tester.py:261-265]().

Sources: [googlehydrology/evaluation/tester.py:245-265](), [googlehydrology/datautils/utils.py:35]().

---

# Page: Hydrological Metrics

# Hydrological Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.evaluation.evaluate.rst](docs/source/api/googlehydrology.evaluation.evaluate.rst)
- [docs/source/api/googlehydrology.evaluation.metrics.rst](docs/source/api/googlehydrology.evaluation.metrics.rst)
- [googlehydrology/evaluation/metrics.py](googlehydrology/evaluation/metrics.py)
- [googlehydrology/modelzoo/head.py](googlehydrology/modelzoo/head.py)
- [googlehydrology/training/loss.py](googlehydrology/training/loss.py)

</details>



The `googlehydrology.evaluation.metrics` module provides a comprehensive suite of hydrological performance measures used to evaluate model accuracy during inference and validation. These metrics range from standard statistical errors (MSE, RMSE) to domain-specific hydrological efficiency scores (NSE, KGE) and signature-based metrics (FHV, FMS, FLV) that assess performance across different flow regimes.

## Metric Dispatcher and Data Flow

The primary entry point for calculating metrics is the `calculate_metrics` function, which acts as a dispatcher for the individual metric implementations. It processes `xarray.DataArray` objects, ensuring that simulations and observations are aligned and properly masked for missing values.

### Data Flow Diagram: Prediction to Scores
This diagram illustrates how raw model outputs are transformed into hydrological metrics via the `calculate_metrics` dispatcher.

```mermaid
graph TD
    subgraph "Inference Engine"
        A["RegressionTester/UncertaintyTester"] -- "xarray.Dataset" --> B["calculate_metrics"]
    end

    subgraph "googlehydrology.evaluation.metrics"
        B --> C["_validate_inputs"]
        B --> D["_mask_valid"]
        D --> E["Metric Dispatcher"]
        
        E --> F["NSE / KGE / RMSE"]
        E --> G["Signature Metrics (FHV/FMS/FLV)"]
        E --> H["Peak Metrics (Timing/MAPE)"]
    end

    subgraph "Result Output"
        F --> I["Pandas Series / CSV"]
        G --> I
        H --> I
    end

    style B stroke-width:2px
    style E stroke-width:2px
```
**Sources:** [googlehydrology/evaluation/metrics.py:28-52](), [googlehydrology/evaluation/metrics.py:530-580]()

## Implementation Details

### NaN Masking and Validation
Before any metric calculation, the module performs two critical preprocessing steps:
1.  **`_validate_inputs`**: Ensures that the `obs` and `sim` DataArrays have matching shapes and are effectively 1D time series [googlehydrology/evaluation/metrics.py:55-63]().
2.  **`_mask_valid`**: Identifies indices where both observation and simulation are non-NaN. This ensures that metrics are only calculated on overlapping valid time steps [googlehydrology/evaluation/metrics.py:65-72]().

### Core Hydrological Metrics

| Metric | Function | Definition / Purpose |
| :--- | :--- | :--- |
| **NSE** | `nse` | Nash-Sutcliffe Efficiency. Measures the R-square between observed and simulated discharge [googlehydrology/evaluation/metrics.py:79-118](). |
| **KGE** | `kge` | Kling-Gupta Efficiency. Combines correlation, variability (alpha), and bias (beta) into a single score [googlehydrology/evaluation/metrics.py:256-302](). |
| **RMSE** | `rmse` | Root Mean Squared Error. The square root of the average squared differences [googlehydrology/evaluation/metrics.py:152-174](). |
| **Pearson-r** | `pearsonr` | Pearson correlation coefficient between observations and simulations [googlehydrology/evaluation/metrics.py:305-330](). |

### NSE/KGE Decompositions
The library provides components of the standard efficiency metrics to diagnose specific model failures (e.g., variability vs. bias):
*   **Alpha-NSE**: The ratio of the standard deviation of simulations to observations [googlehydrology/evaluation/metrics.py:177-214]().
*   **Beta-NSE**: The difference in means divided by the standard deviation of observations [googlehydrology/evaluation/metrics.py:216-253]().
*   **Beta-KGE**: The ratio of the mean simulation to the mean observation (bias component) [googlehydrology/evaluation/metrics.py:333-360]().

**Sources:** [googlehydrology/evaluation/metrics.py:79-360]()

## Flow Signature Metrics

Signature metrics evaluate the model's ability to capture specific parts of the Flow Duration Curve (FDC).

*   **FHV (Flow High Values)**: Measures the bias of the top 2% of flows (high-flow volume) [googlehydrology/evaluation/metrics.py:363-402]().
*   **FMS (Flow Mid-Segment Slope)**: Measures the bias in the slope of the FDC between the 20th and 70th percentiles [googlehydrology/evaluation/metrics.py:448-490]().
*   **FLV (Flow Low Values)**: Measures the bias of the bottom 30% of flows (low-flow volume) [googlehydrology/evaluation/metrics.py:405-445]().

**Sources:** [googlehydrology/evaluation/metrics.py:363-490]()

## Peak Analysis Metrics

These metrics focus on individual flood events rather than continuous time series performance. They rely on `scipy.signal.find_peaks` to identify significant events.

*   **Peak-Timing**: Calculates the average time difference (in time steps) between observed peaks and the closest simulated peak [googlehydrology/evaluation/metrics.py:667-735]().
*   **Missed-Peaks**: The fraction of observed peaks that do not have a corresponding simulated peak within a specified window [googlehydrology/evaluation/metrics.py:738-795]().
*   **Peak-MAPE**: Mean Absolute Percentage Error specifically calculated for peak magnitudes [googlehydrology/evaluation/metrics.py:798-854]().

### Peak Detection Logic
The internal `_get_peaks` function identifies peaks using a minimum distance and height threshold (defaulting to the 95th percentile of the series) [googlehydrology/evaluation/metrics.py:623-664]().

**Sources:** [googlehydrology/evaluation/metrics.py:623-854]()

## System Integration: Code Entity Map

The following diagram maps the mathematical concepts to the specific Python entities within the `evaluation` subsystem.

```mermaid
classDiagram
    class MetricsDispatcher {
        +calculate_metrics(obs, sim)
        +get_available_metrics()
    }
    
    class StatisticalMetrics {
        +mse(obs, sim)
        +rmse(obs, sim)
        +pearsonr(obs, sim)
    }
    
    class EfficiencyMetrics {
        +nse(obs, sim)
        +kge(obs, sim)
        +alpha_nse(obs, sim)
        +beta_nse(obs, sim)
        +beta_kge(obs, sim)
    }
    
    class SignatureMetrics {
        +fhv(obs, sim)
        +fms(obs, sim)
        +flv(obs, sim)
        -_get_fdc(da)
    }
    
    class PeakMetrics {
        +peak_timing(obs, sim)
        +missed_peaks(obs, sim)
        +peak_mape(obs, sim)
        -_get_peaks(da)
    }

    MetricsDispatcher ..> StatisticalMetrics : calls
    MetricsDispatcher ..> EfficiencyMetrics : calls
    MetricsDispatcher ..> SignatureMetrics : calls
    MetricsDispatcher ..> PeakMetrics : calls
```
**Sources:** [googlehydrology/evaluation/metrics.py:28-52](), [googlehydrology/evaluation/metrics.py:530-580]()

---

# Page: Result Visualization and Plots

# Result visualization and Plots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/googlehydrology.evaluation.plots.rst](docs/source/api/googlehydrology.evaluation.plots.rst)
- [googlehydrology/evaluation/__init__.py](googlehydrology/evaluation/__init__.py)
- [googlehydrology/evaluation/plots.py](googlehydrology/evaluation/plots.py)
- [tutorial/backend.py](tutorial/backend.py)
- [tutorial/configs/finetune-config.yml](tutorial/configs/finetune-config.yml)
- [tutorial/configs/train-config.yml](tutorial/configs/train-config.yml)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/config.yml](tutorial/model-runs/5-basin-example/finetune-camels_13235000/config.yml)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/events.out.tfevents.1770201457.googlehydrology-tutorial.289774.0](tutorial/model-runs/5-basin-example/finetune-camels_13235000/events.out.tfevents.1770201457.googlehydrology-tutorial.289774.0)

</details>



This page details the visualization subsystem of the flood-forecasting repository. It covers the core plotting utilities used for hydrograph generation and uncertainty visualization, as well as the high-level analysis tools provided in the tutorial backend for multi-run comparison and geographical visualization.

## Hydrograph and Uncertainty Plotting

The core plotting logic resides in `googlehydrology/evaluation/plots.py`. These functions are designed to work with NumPy arrays of observations and simulations, typically generated during the evaluation phase by `BaseTester` subclasses [googlehydrology/evaluation/plots.py:25-107]().

### Core Plotting Functions

| Function | Description | Implementation Details |
| :--- | :--- | :--- |
| `regression_plot` | Standard hydrograph comparing observed vs. simulated values. | Plots `y` and `y_hat` as line plots with adjusted legend positioning [googlehydrology/evaluation/plots.py:70-102](). |
| `percentile_plot` | Time series plot with specific prediction intervals (PI). | Calculates and fills areas for 05-95, 10-90, and 25-75 percentiles using `np.percentile` [googlehydrology/evaluation/plots.py:25-67](). |
| `uncertainty_plot` | Dual-pane plot: Hydrograph + Probability Plot. | Combines a zoomed hydrograph with a Q-Q plot (theoretical vs. empirical quantile frequency) [googlehydrology/evaluation/plots.py:105-199](). |

### Plotting Data Flow

The following diagram illustrates how data flows from the evaluation results into the visualization functions.

**Figure 1: Evaluation Visualization Pipeline**
```mermaid
graph TD
    subgraph "Data Sources"
        A["test_results.zarr"] -- "xr.open_dataset" --> B["xarray.Dataset"]
    end

    subgraph "Processing (backend.py)"
        B -- "load_test_results()" --> C["xr.Dataset + Epoch"]
        C -- "calculate_metrics_for_run()" --> D["pd.DataFrame (Metrics)"]
    end

    subgraph "Visualization (plots.py)"
        C -- "y_obs, y_sim" --> E["regression_plot()"]
        C -- "y_obs, y_sim (samples)" --> F["percentile_plot()"]
        C -- "y_obs, y_sim (samples)" --> G["uncertainty_plot()"]
    end

    E --> H["Matplotlib Figure"]
    F --> H
    G --> H
```
Sources: [googlehydrology/evaluation/plots.py:25-199](), [tutorial/backend.py:218-245]()

## Tutorial Backend Utilities

The `tutorial/backend.py` module provides a suite of utilities to simplify the analysis of model runs within Jupyter notebooks. It bridges the gap between raw Zarr outputs and human-readable plots.

### Model Run Management
*   **`find_model_run_dirs(base_dir)`**: Recursively searches for valid experiment directories containing `test_results.zarr` files [tutorial/backend.py:46-80]().
*   **`load_test_results(run_dir)`**: Identifies the latest available epoch in a run directory and loads the corresponding test results into an `xarray.Dataset` [tutorial/backend.py:218-245]().

### Geographical Visualization
The system uses `geopandas` to visualize the spatial distribution of basins used in experiments.
*   **`plot_train_test_shapefile`**: Takes a shapefile path and lists of basin IDs to color-code basins as "Train", "Test", or "Not Used" [tutorial/backend.py:176-214]().
*   **`plot_colored_shapefile`**: A generic wrapper for plotting GeoDataFrames with custom colormaps or discrete category colors [tutorial/backend.py:123-174]().

### Performance Analysis
*   **`calculate_metrics_for_run`**: Iterates through an evaluation dataset and computes hydrological metrics (e.g., NSE, KGE) for every basin and lead time [tutorial/backend.py:248-293]().
*   **`plot_lead_time_zero_scores`**: Generates a bar chart of a specific metric (e.g., NSE) for all basins at lead time zero, allowing for quick comparison between models [tutorial/backend.py:296-339]().
*   **`plot_comparison_metrics_vs_lead_time`**: Plots the decay of model performance (e.g., KGE) as the forecast lead time increases, comparing multiple model runs on the same axes [tutorial/backend.py:342-397]().

**Figure 2: Tutorial Backend Entity Association**
```mermaid
graph LR
    subgraph "Tutorial API"
        DIR["find_model_run_dirs"]
        LTR["load_test_results"]
        CM["calculate_metrics_for_run"]
        PTS["plot_train_test_shapefile"]
    end

    subgraph "Internal Components"
        MET["googlehydrology.evaluation.metrics"]
        CFG["googlehydrology.utils.config.Config"]
        GPD["geopandas.GeoDataFrame"]
    end

    DIR --> LTR
    LTR --> CM
    CM -- "calls" --> MET
    PTS -- "uses" --> GPD
```
Sources: [tutorial/backend.py:42-43](), [tutorial/backend.py:191-192](), [tutorial/backend.py:284-285]()

## TensorBoard Integration

During training, the `BaseTrainer` utilizes the `Logger` to write visualizations directly to TensorBoard event files [tutorial/model-runs/5-basin-example/finetune-camels_13235000/events.out.tfevents.1770201457.googlehydrology-tutorial.289774.0:1-172]().

The configuration parameter `log_n_figures` determines how many validation hydrographs are rendered and uploaded to the TensorBoard "Images" tab per validation cycle [tutorial/configs/train-config.yml:197-198](). These figures are generated using the `regression_plot` or `uncertainty_plot` functions depending on the model head type [googlehydrology/evaluation/__init__.py:47-59]().

Sources: [googlehydrology/evaluation/plots.py:1-200](), [tutorial/backend.py:1-400](), [tutorial/configs/train-config.yml:1-200]()

---

# Page: CLI and Run Orchestration

# CLI and Run Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [googlehydrology/datasetzoo/caravan.py](googlehydrology/datasetzoo/caravan.py)
- [googlehydrology/datasetzoo/mfdata_loader.py](googlehydrology/datasetzoo/mfdata_loader.py)
- [googlehydrology/run.py](googlehydrology/run.py)
- [googlehydrology/run_scheduler.py](googlehydrology/run_scheduler.py)
- [googlehydrology/utils/logging_utils.py](googlehydrology/utils/logging_utils.py)
- [googlehydrology/utils/tqdm.py](googlehydrology/utils/tqdm.py)

</details>



The OpenHydroNet codebase provides two primary entry points for interacting with the hydrological modeling pipeline: `run.py` for individual experiments and `run_scheduler.py` for managing large-scale batches across multiple GPUs. These tools orchestrate the entire lifecycle of an experiment, including configuration parsing, logging setup, data loading, and execution of training or evaluation logic.

### System Entry Points and Orchestration Logic

The orchestration layer bridges high-level user commands with the underlying functional modules like the `BaseTrainer` and `BaseTester`. 

#### Orchestration Flow Diagram
This diagram illustrates how the CLI entry points interact with the core system components to execute an experiment.

```mermaid
graph TD
    subgraph "CLI Entry Points"
        RUN["googlehydrology/run.py"]
        SCHED["googlehydrology/run_scheduler.py"]
    end

    subgraph "Orchestration Layer"
        CONFIG["Config Object (utils/config.py)"]
        LOG["setup_logging (utils/logging_utils.py)"]
        DASK["Dask/PyTorch Runtime Setup"]
    end

    subgraph "Execution Logic"
        TRAIN["start_training (training/train.py)"]
        EVAL["start_evaluation (evaluation/evaluate.py)"]
    end

    SCHED -- "subprocess.Popen" --> RUN
    RUN -- "instantiates" --> CONFIG
    RUN -- "calls" --> LOG
    RUN -- "configures" --> DASK
    RUN -- "mode=train/finetune" --> TRAIN
    RUN -- "mode=evaluate/infer" --> EVAL
```
**Sources:** [googlehydrology/run.py:119-141](), [googlehydrology/run_scheduler.py:107-116]()

---

## run CLI (Single Experiment)

The `run.py` script is the main entry point for executing a single model lifecycle stage. It handles command-line argument parsing, initializes the global `Config` object, and sets up the execution environment (GPU/CPU, Dask threading, and logging).

### Supported Modes
The CLI supports several operational modes defined in `_get_args()` [googlehydrology/run.py:41-43]():
*   **`train`**: Starts a fresh training run using a provided YAML config.
*   **`continue_training`**: Resumes training from a specific run directory, optionally overriding parameters.
*   **`finetune`**: Loads a pre-trained model for fine-tuning on new data or specific model components.
*   **`evaluate`**: Runs inference on a specified period (train, validation, or test) and calculates hydrological metrics.
*   **`infer`**: Similar to evaluate, but optimized for generating predictions where observations might be missing.

### Environment Setup
Before execution, `run.py` configures:
1.  **Logging**: Initializes file and console logging via `setup_logging` [googlehydrology/run.py:87-91]().
2.  **Dask**: Configures the thread-based scheduler and swap memory settings for large dataset handling [googlehydrology/run.py:95-101]().
3.  **Reproducibility**: Captures the current git hash and stores uncommitted changes as a `.diff` file in the run directory [googlehydrology/utils/logging_utils.py:87-160]().

For detailed reference on arguments and wrapper functions, see **[run CLI (Single Experiment)](#7.1)**.

**Sources:** [googlehydrology/run.py:38-75](), [googlehydrology/run.py:78-143](), [googlehydrology/utils/logging_utils.py:43-84]()

---

## schedule-runs CLI (Multi-GPU Scheduler)

The `run_scheduler.py` script is a management utility designed for hyperparameter sweeps, cross-validation folds, or processing large batches of model evaluations. It acts as a wrapper that distributes individual `run.py` tasks across available hardware resources.

### Resource Management Logic
The scheduler maintains a `gpu_counter` to track the number of active processes on each physical GPU [googlehydrology/run_scheduler.py:87-88](). It uses a `while True` loop to:
1.  Identify the GPU with the fewest active runs [googlehydrology/run_scheduler.py:101]().
2.  Launch new `run.py` instances via `subprocess.Popen` until the `runs_per_gpu` limit is reached [googlehydrology/run_scheduler.py:112-116]().
3.  Monitor process completion using `process.poll()` and move completed YAML configs to a `processed/` folder [googlehydrology/run_scheduler.py:123-140]().

### Scheduler Entity Mapping
This diagram maps the scheduler's internal tracking logic to the physical execution of subprocesses.

```mermaid
graph LR
    subgraph "Scheduler State"
        PROC_LIST["processes (List of YAML/Dirs)"]
        GPU_COUNT["gpu_counter (numpy.zeros)"]
        RUNNING["running_processes (Dict)"]
    end

    subgraph "Subprocess Execution"
        CMD["run_command (python run.py ...)"]
        POPEN["subprocess.Popen"]
    end

    PROC_LIST -- "pop next" --> CMD
    GPU_COUNT -- "find min" --> CMD
    CMD -- "execute" --> POPEN
    POPEN -- "track" --> RUNNING
    RUNNING -- "poll() is not None" --> GPU_COUNT
```
**Sources:** [googlehydrology/run_scheduler.py:48-161]()

For details on managing multi-GPU workloads and directory structures, see **[schedule-runs CLI (Multi-GPU Scheduler)](#7.2)**.

**Sources:** [googlehydrology/run_scheduler.py:27-40](), [googlehydrology/run_scheduler.py:48-67]()

---

# Page: run CLI (Single Experiment)

# run CLI (Single Experiment)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [googlehydrology/datasetzoo/caravan.py](googlehydrology/datasetzoo/caravan.py)
- [googlehydrology/datasetzoo/mfdata_loader.py](googlehydrology/datasetzoo/mfdata_loader.py)
- [googlehydrology/run.py](googlehydrology/run.py)
- [googlehydrology/training/train.py](googlehydrology/training/train.py)
- [googlehydrology/utils/errors.py](googlehydrology/utils/errors.py)
- [googlehydrology/utils/logging_utils.py](googlehydrology/utils/logging_utils.py)
- [googlehydrology/utils/tqdm.py](googlehydrology/utils/tqdm.py)

</details>



The `run.py` script serves as the primary Command Line Interface (CLI) for executing single experiments in the OpenHydroNet framework. It orchestrates the lifecycle of a model run, including training, fine-tuning, evaluation, and inference, by parsing configurations and dispatching tasks to specialized trainer or tester modules.

### CLI Reference

The script is executed via `python googlehydrology/run.py [mode] [arguments]`.

#### Execution Modes
The `mode` positional argument determines the operational logic:
- `train`: Starts a fresh training run using a provided YAML config [googlehydrology/run.py:119-120]().
- `continue_training`: Resumes training from an existing `run_dir`, optionally overriding parameters with a new config file [googlehydrology/run.py:121-128]().
- `finetune`: Loads a pre-trained model and trains specific sub-modules defined in the config [googlehydrology/run.py:129-130]().
- `evaluate`: Runs inference on a specified period (train/val/test) and calculates hydrological metrics against observations [googlehydrology/run.py:131-141]().
- `infer`: Similar to evaluation, but specifically configured to handle missing observations (e.g., for operational forecasting where targets are unknown) [googlehydrology/run.py:131-141]().

#### Arguments
| Argument | Type | Description |
| :--- | :--- | :--- |
| `--config-file` | `str` | Path to the YAML configuration file. Required for `train` and `finetune` [googlehydrology/run.py:44,64-67](). |
| `--run-dir` | `str` | Path to the experiment directory. Required for `continue_training`, `evaluate`, and `infer` [googlehydrology/run.py:45,69-74](). |
| `--mode` | `str` | One of `train`, `continue_training`, `finetune`, `evaluate`, `infer` [googlehydrology/run.py:42](). |
| `--epoch` | `int` | Specific epoch checkpoint to use for evaluation/inference [googlehydrology/run.py:47-50](). |
| `--period` | `str` | Data split to process: `train`, `validation`, or `test` (default: `test`) [googlehydrology/run.py:52-56](). |
| `--gpu` | `int` | GPU ID to use. Overrides the `device` setting in the config. Use `< 0` for CPU [googlehydrology/run.py:58-61](). |

**Sources:** [googlehydrology/run.py:38-75]()

---

### Implementation and Data Flow

The `run.py` script initializes the global environment (logging, Dask, and PyTorch settings) before invoking the core logic wrappers.

#### Environment Initialization
1.  **Logging**: Configures file and stdout logging via `setup_logging`, including `WarningOnceFilter` to reduce noise [googlehydrology/run.py:87-91](), [googlehydrology/utils/logging_utils.py:43-68]().
2.  **Dask Setup**: Sets the scheduler to `threads` and configures swap memory and caching based on the `Config` object [googlehydrology/run.py:95-104]().
3.  **Anomaly Detection**: Enables `torch.autograd.set_detect_anomaly` if specified in the config [googlehydrology/run.py:93]().

#### System Orchestration Diagram
This diagram maps the CLI modes to the underlying function calls and classes.

```mermaid
graph TD
    subgraph "CLI Entry Point (run.py)"
        START["_main()"] --> PARSE["_get_args()"]
        PARSE --> CFG_INIT["Config(path)"]
    end

    CFG_INIT --> MODE_SWITCH{mode?}

    subgraph "Training Logic"
        MODE_SWITCH -- "train" --> start_run["start_run()"]
        MODE_SWITCH -- "continue_training" --> continue_run["continue_run()"]
        MODE_SWITCH -- "finetune" --> finetune["finetune()"]
        
        start_run --> start_training["start_training()"]
        continue_run --> start_training
        finetune --> start_training
        
        start_training --> BT["BaseTrainer"]
        BT --> BT_INIT["initialize_training()"]
        BT_INIT --> BT_LOOP["train_and_validate()"]
    end

    subgraph "Evaluation Logic"
        MODE_SWITCH -- "evaluate/infer" --> eval_run["eval_run()"]
        eval_run --> start_evaluation["start_evaluation()"]
    end

    BT_LOOP -.-> |"Saves Checkpoint"| eval_run
```
**Sources:** [googlehydrology/run.py:78-143](), [googlehydrology/training/train.py:19-35](), [googlehydrology/run.py:146-210]()

---

### Key Wrapper Functions

#### Training Wrappers
-   **`start_run(config, gpu)`**: The standard entry point for new models. It maps the `--gpu` CLI argument to the `config.device` string (e.g., `cuda:0` or `cpu`) before calling `start_training` [googlehydrology/run.py:146-164]().
-   **`continue_run(run_dir, config_file, gpu)`**: Loads the existing `config.yml` from the `run_dir`. If an additional `config_file` is provided, it performs a `base_config.update_config(config_file)` to override specific parameters (like learning rate) while keeping the experiment identity [googlehydrology/run.py:167-196]().
-   **`finetune(config_file, gpu)`**: Specifically designed for transfer learning. It requires `base_run_dir` and `finetune_modules` in the config to identify which weights to load and which layers to unfreeze [googlehydrology/run.py:199-210]().

#### Evaluation Wrapper
-   **`eval_run(config, run_dir, period, epoch, gpu)`**: Prepares the configuration for inference. If the mode is `infer`, it sets `config.tester_skip_obs_all_nan = False` to ensure the model generates predictions even when ground truth is missing [googlehydrology/run.py:131-141](). It then calls `start_evaluation`, which initializes a `BaseTester` [googlehydrology/run.py:32]().

**Sources:** [googlehydrology/run.py:146-210](), [googlehydrology/run.py:131-141]()

---

### Configuration Override Mechanics

The `Config` object is central to `run.py`. It handles the merging of base configurations with CLI-driven overrides.

#### Data Flow: CLI to Config Entity
This diagram illustrates how CLI arguments and YAML files are transformed into the `Config` entity used by trainers and testers.

```mermaid
graph LR
    CLI_ARGS["CLI: --config-file / --gpu"] --> PARSER["argparse.ArgumentParser"]
    YAML_FILE["experiment.yml"] --> PARSER
    
    PARSER --> CFG_LOAD["Config.__init__()"]
    
    subgraph "Config Entity Space"
        CFG_LOAD --> CFG_OBJ["Config Object"]
        CFG_OBJ --> |"device override"| CFG_DEV["config.device"]
        CFG_OBJ --> |"mode override"| CFG_INF["config.inference_mode"]
    end
    
    CFG_OBJ --> TRAINER["BaseTrainer(cfg)"]
    CFG_OBJ --> TESTER["BaseTester(cfg)"]
```

1.  **Instantiation**: `Config` is initialized from a YAML file [googlehydrology/run.py:80-82]().
2.  **GPU Override**: If `--gpu` is provided, `run.py` manually updates `config.device` to `cuda:X` or `cpu` [googlehydrology/run.py:159-162]().
3.  **Mode-specific Flags**: For `infer` mode, the script sets `config.inference_mode = True` and adjusts observation skipping logic [googlehydrology/run.py:132-134]().
4.  **Persistence**: During `continue_training`, the script loads the original `config.yml` from the `run_dir` and applies updates from the new `--config-file` using `update_config()` [googlehydrology/run.py:182-185]().

**Sources:** [googlehydrology/run.py:78-82](), [googlehydrology/run.py:158-164](), [googlehydrology/run.py:181-186]()

---

### Logging and Reproducibility

`run.py` ensures that every experiment is traceable by capturing the environment state:
-   **Git State**: It attempts to retrieve the current git hash and save any uncommitted changes as a `.diff` file in the `run_dir` [googlehydrology/utils/logging_utils.py:87-160]().
-   **Exception Handling**: It overrides `sys.excepthook` with `exception_logging` to ensure that even uncaught crashes are recorded in the `output.log` [googlehydrology/utils/logging_utils.py:71-74]().
-   **Tqdm Integration**: Uses `AutoRefreshTqdm` and `logging_redirect_tqdm` to prevent progress bars from clashing with log messages [googlehydrology/utils/tqdm.py:18-36](), [googlehydrology/utils/logging_utils.py:84]().

**Sources:** [googlehydrology/utils/logging_utils.py:43-160](), [googlehydrology/utils/tqdm.py:18-36]()

---

# Page: schedule-runs CLI (Multi-GPU Scheduler)

# schedule-runs CLI (Multi-GPU Scheduler)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [googlehydrology/run_scheduler.py](googlehydrology/run_scheduler.py)
- [tools/cross_validation/create_basin_lists.ipynb](tools/cross_validation/create_basin_lists.ipynb)
- [tools/cross_validation/create_cross_validation_configs.ipynb](tools/cross_validation/create_cross_validation_configs.ipynb)

</details>



The `schedule-runs` CLI provides a mechanism for orchestrating multiple model training, evaluation, or fine-tuning experiments across one or more GPUs. It acts as a wrapper around the [run.py]() entry point, managing a queue of configuration files or model directories and distributing them to available hardware resources via subprocess management.

### Purpose and Scope
The primary purpose of `schedule-runs` is to automate large-scale experiment suites, such as:
*   **Hyperparameter Sweeps**: Running dozens of variations of a model with different learning rates, hidden sizes, or loss configurations.
*   **Cross-Validation**: Executing systematic k-fold or temporal splits (e.g., training a separate model for every test year from 2016-2023).
*   **Mass Evaluation**: Evaluating a collection of trained models across a large directory of run artifacts.

---

### Implementation Details

The core logic resides in the `schedule_runs()` function within `googlehydrology/run_scheduler.py`. It utilizes `subprocess.Popen` to launch instances of `run.py` in parallel, monitoring their exit codes to manage GPU occupancy.

#### Key Functions and Logic
*   **`_get_args()`**: Parses CLI arguments including `mode`, `directory` (containing `.yml` configs or run folders), `gpu-ids`, and `runs-per-gpu` [googlehydrology/run_scheduler.py:27-40]().
*   **`schedule_runs()`**:
    1.  **Queue Initialization**: Scans the target directory for `.yml` files (for `train`/`finetune`) or subdirectories (for `evaluate`) [googlehydrology/run_scheduler.py:69-78]().
    2.  **Randomization**: Shuffles the list of tasks to ensure that potentially heavy or light configs are distributed randomly, helping to balance memory usage over time [googlehydrology/run_scheduler.py:83-83]().
    3.  **GPU Load Balancing**: Maintains a `gpu_counter` (a NumPy array) to track how many processes are currently assigned to each GPU ID. It selects the GPU with the minimum current load for the next task using `np.argmin(gpu_counter)` [googlehydrology/run_scheduler.py:87-103]().
    4.  **Subprocess Management**: Launches tasks with `stdout=subprocess.DEVNULL` to keep the scheduler console clean and uses `process.poll()` to detect completion [googlehydrology/run_scheduler.py:113-123]().
    5.  **Config Archiving**: For training runs, once a configuration is successfully launched and completed, the scheduler moves the `.yml` file into a `processed/` subdirectory to prevent accidental re-runs and maintain organization [googlehydrology/run_scheduler.py:136-146]().

**Sources:** [googlehydrology/run_scheduler.py:48-162]()

---

### Data Flow and Subprocess Orchestration

The scheduler transforms a directory of configuration files into a dynamic execution queue.

**Scheduler Execution Flow**
```mermaid
graph TD
    A["schedule_runs() CLI Start"] --> B["Scan directory for .yml configs"]
    B --> C["Shuffle config list"]
    C --> D{"Active processes < max_parallel?"}
    D -- "Yes" --> E["Find GPU with lowest load (np.argmin)"]
    E --> F["subprocess.Popen(run.py mode --config-file --gpu)"]
    F --> G["Add to running_processes dict"]
    D -- "No" --> H["Sleep 2s"]
    H --> I["Check process.poll() for completions"]
    I --> J{"Process Finished?"}
    J -- "Yes" --> K["Decrement gpu_counter"]
    K --> L["Move config to /processed/"]
    L --> D
    J -- "No" --> D
```
**Sources:** [googlehydrology/run_scheduler.py:94-158]()

---

### Association of CLI Entities to Code

This diagram illustrates how the CLI arguments provided to the scheduler map to internal Python objects and subsequent subprocess calls.

**CLI to Code Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Arguments"
        MODE["mode: train/evaluate/finetune"]
        DIR["--directory"]
        GPUS["--gpu-ids [0, 1]"]
        RPG["--runs-per-gpu 2"]
    end

    subgraph "run_scheduler.py Entities"
        SR["schedule_runs()"]
        PROC_LIST["processes: list[str]"]
        GPU_ARR["gpu_counter: np.ndarray"]
        RUN_DICT["running_processes: dict"]
    end

    subgraph "Subprocess Call"
        CMD["python run.py ..."]
    end

    MODE --> SR
    DIR --> PROC_LIST
    GPUS --> GPU_ARR
    RPG --> SR
    
    PROC_LIST --> CMD
    GPU_ARR --> CMD
    CMD --> RUN_DICT
```
**Sources:** [googlehydrology/run_scheduler.py:27-50](), [googlehydrology/run_scheduler.py:80-92]()

---

### Use Cases: Cross-Validation and Sweeps

The `schedule-runs` tool is designed to work in tandem with the cross-validation utilities in the `tools/` directory.

| Use Case | Input Directory Content | Scheduler Mode | Workflow |
| :--- | :--- | :--- | :--- |
| **K-Fold CV** | `k` YAML files (e.g., `fold1.yml`, `fold2.yml`) | `train` | Generated via `create_basin_lists.ipynb` and `create_cross_validation_configs.ipynb`. |
| **Temporal CV** | YAML files for each test year (2016-2023) | `train` | Uses 1-year buffers between train/test periods to prevent data leakage. |
| **Hyperparam Sweep** | Varied configs (e.g., `lr_0.01.yml`, `lr_0.001.yml`) | `train` | Distributes runs across GPUs to maximize throughput. |
| **Batch Evaluation** | Directory of trained model run folders | `evaluate` | Iterates through folders and runs `RegressionTester` or `UncertaintyTester`. |

#### Temporal Cross-Validation Logic
As described in the cross-validation tooling, the scheduler is often used to execute runs where a 1-year buffer is withheld from both training and testing on either side of the test year. This is necessary because the models (e.g., `MeanEmbeddingForecastLSTM`) use 365 days of spinup data [tools/cross_validation/create_cross_validation_configs.ipynb:16-28]().

**Sources:** [tools/cross_validation/create_cross_validation_configs.ipynb:16-28](), [tools/cross_validation/create_basin_lists.ipynb:18-24](), [googlehydrology/run_scheduler.py:55-67]()

---

### CLI Reference

```bash
# Example: Training a hyperparameter sweep on GPUs 0 and 1, with 2 runs per GPU
python googlehydrology/run_scheduler.py train \
    --directory /path/to/configs/ \
    --gpu-ids 0 1 \
    --runs-per-gpu 2

# Example: Evaluating all models in an experiment directory on a single GPU
python googlehydrology/run_scheduler.py evaluate \
    --directory /path/to/model_runs/ \
    --gpu-ids 0 \
    --runs-per-gpu 1
```

**Sources:** [googlehydrology/run_scheduler.py:28-34]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/docs-ci.yml](.github/workflows/docs-ci.yml)
- [.github/workflows/package-install.yml](.github/workflows/package-install.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/pytest-ci.yml](.github/workflows/pytest-ci.yml)
- [setup.py](setup.py)
- [test/conftest.py](test/conftest.py)
- [test/test_config_runs.py](test/test_config_runs.py)
- [test/test_uncertainty.py](test/test_uncertainty.py)

</details>



The OpenHydroNet test suite ensures the reliability of the hydrological modeling pipeline, ranging from low-level data normalization to full integration of the training and evaluation lifecycle. The repository uses `pytest` as the primary testing framework, integrated with GitHub Actions for continuous integration across Linux, macOS, and Windows environments [[.github/workflows/pytest-ci.yml:15-33]]().

## Test Architecture Overview

The testing infrastructure is divided into two main categories: unit tests for individual utility components and integration/regression tests that execute end-to-end training runs using small-scale sample data.

### Testing Component Map
The following diagram illustrates how the testing infrastructure interacts with the core library components.

**Test-to-Code Association**
```mermaid
graph TD
    subgraph "Test Space"
        A["test_config_runs.py"]
        B["test_uncertainty.py"]
        C["test_scaler.py"]
        D["test_validate_samples.py"]
    end

    subgraph "Code Entity Space"
        E["googlehydrology.run.start_training"]
        F["googlehydrology.run.start_evaluation"]
        G["googlehydrology.datautils.scaler.Scaler"]
        H["googlehydrology.evaluation.tester.UncertaintyTester"]
    end

    A -- "executes" --> E
    A -- "executes" --> F
    B -- "validates" --> H
    C -- "unit tests" --> G
    D -- "unit tests" --> I["googlehydrology.datasetzoo.validate_samples"]
```
**Sources:** [test/test_config_runs.py:28-30](), [test/test_uncertainty.py:23-25](), [test/test_config_runs.py:34-58]()

## Integration and Regression Tests

Integration tests verify the "Configure → Train → Evaluate → Validate" pipeline. These tests ensure that changes to the model architecture or data loading logic do not break the end-to-end flow.

Key features include:
*   **Full Lifecycle Execution**: Tests like `test_forecast_daily_regression` invoke `start_training` and `start_evaluation` sequentially [[test/test_config_runs.py:56-57]]().
*   **Result Validation**: The suite uses `_check_results` to compare model outputs against expected target variables stored in `test_results.zarr` [[test/test_config_runs.py:75-122]]().
*   **Smoke Test Mode**: A `--smoke-test` flag allows for faster execution by skipping redundant model/forcing combinations during CI [[test/conftest.py:24-31]]().

For details on fixture setup and regression logic, see [Integration and Regression Tests](#8.1).

**Sources:** [test/test_config_runs.py:34-73](), [test/conftest.py:24-31]()

## Unit Tests

Unit tests target isolated components of the `googlehydrology` package to ensure mathematical and logical correctness.

Key areas of coverage:
*   **Data Normalization**: Validating the `Scaler` class for various normalization types (mean/std, minmax) and ensuring NetCDF I/O integrity.
*   **Uncertainty Logic**: Verifying probabilistic outputs from the CMAL (Countable Mixture of Asymmetric Laplacians) head, including negative sample handling strategies like `clip` and `truncate` [[test/test_uncertainty.py:32-45]]().
*   **Data Integrity**: Checking sample validation logic for NaN detection and lead-time availability.

For details on component-specific tests, see [Unit Tests](#8.2).

**Sources:** [test/test_uncertainty.py:46-73](), [test/test_uncertainty.py:134-145]()

## Continuous Integration (CI)

The repository utilizes GitHub Actions to automate the testing process across multiple platforms and Python versions.

| Workflow | Purpose | Trigger |
| :--- | :--- | :--- |
| `pytest CI` | Runs the full test suite on Ubuntu, macOS, and Windows [[.github/workflows/pytest-ci.yml:29-33]](). | PR/Push to master |
| `docs check` | Ensures Sphinx documentation builds without warnings [[.github/workflows/docs-ci.yml:15-43]](). | PR to master/public |
| `package installation` | Verifies the package can be installed via `pip` [[.github/workflows/package-install.yml:15-35]](). | PR to master |
| `publish to PyPI` | Automates release distribution upon tag creation [[.github/workflows/publish-pypi.yml:16-21]](). | Tag creation |

**CI Execution Flow**
```mermaid
graph LR
    subgraph "GitHub Actions"
        PR["Pull Request"] --> ENV["Setup Miniconda"]
        ENV --> INSTALL["pip install ."]
        INSTALL --> RUN_TEST["pytest --cov"]
        RUN_TEST --> RESULT["Report Coverage"]
    end
```
**Sources:** [.github/workflows/pytest-ci.yml:38-46](), [setup.py:28-56](), [.github/workflows/package-install.yml:33-35]()

---

# Page: Integration and Regression Tests

# Integration and Regression Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/make.bat](docs/make.bat)
- [googlehydrology/evaluation/evaluate.py](googlehydrology/evaluation/evaluate.py)
- [googlehydrology/evaluation/utils.py](googlehydrology/evaluation/utils.py)
- [test/conftest.py](test/conftest.py)
- [test/test_config_runs.py](test/test_config_runs.py)
- [test/test_configs/forecast.test.yml](test/test_configs/forecast.test.yml)
- [test/test_data/1_basin_test_set.txt](test/test_data/1_basin_test_set.txt)
- [test/test_data/camels_us/basin_mean_forcing/daymet/01022500_lump_cida_forcing_leap.txt](test/test_data/camels_us/basin_mean_forcing/daymet/01022500_lump_cida_forcing_leap.txt)
- [test/test_tester.py](test/test_tester.py)
- [test/test_uncertainty.py](test/test_uncertainty.py)
- [test/test_union_features.py](test/test_union_features.py)

</details>



The integration and regression test suite ensures the reliability of the end-to-end hydrological modeling pipeline. These tests validate the transition between configuration, training, evaluation, and result validation using real (though truncated) datasets.

## Pipeline Overview

The integration tests primarily reside in `test/test_config_runs.py` and `test/test_uncertainty.py`. They execute a complete lifecycle for a model run:

1.  **Configuration**: Dynamically generate a `Config` object using `pytest` fixtures.
2.  **Training**: Invoke `start_training(config)` to run the training loop for a set number of epochs (usually 1 for smoke tests).
3.  **Evaluation**: Invoke `start_evaluation(...)` to generate predictions on the test period.
4.  **Validation**: Use `_check_results` to compare model outputs against ground truth data and ensure physical constraints (e.g., no NaNs).

### Data Flow Diagram

The following diagram illustrates how the test suite orchestrates the system components and validates the output files.

**Test Execution and Validation Flow**
```mermaid
graph TD
    subgraph "Test Setup (conftest.py)"
        A["get_config fixture"] --> B["forecast_config_updates"]
        B --> C["Config Object"]
    end

    subgraph "Execution (run.py / train.py / evaluate.py)"
        C --> D["start_training()"]
        D --> E["Model Checkpoints (.pt)"]
        E --> F["start_evaluation()"]
        F --> G["test_results.zarr"]
    end

    subgraph "Validation (test_config_runs.py)"
        G --> H["_check_results()"]
        I["Caravan CSV/NC"] --> H
        H --> J{Matches Ground Truth?}
        J -->|Yes| K["Test Pass"]
        J -->|No| L["Assertion Error"]
    end
```
Sources: [test/test_config_runs.py:34-57](), [test/conftest.py:35-59](), [test/test_config_runs.py:75-122]()

---

## Key Fixtures and Configuration

The test suite uses `pytest` fixtures in `test/conftest.py` to parameterize runs across different models and data loading strategies.

### Config Fixtures
*   **`get_config`**: Loads a base YAML file from `test/test_configs/` and overrides the `run_dir` to a temporary directory [test/conftest.py:35-59]().
*   **`forecast_config_updates`**: Provides model-specific overrides. For example, it sets `forecast_overlap` and specific `regularization` terms for the `HandoffForecastLSTM` [test/conftest.py:63-85]().
*   **`lazy_load`**: Parameterizes tests to run with both standard and lazy (Dask-backed) data loading [test/conftest.py:108-109]().

### Smoke-Test Mode
The suite includes a `--smoke-test` CLI flag. When enabled, it skips exhaustive combinations (like testing every forcing product) and focuses on a subset (e.g., only `daymet` or `handoff_forecast_lstm`) to provide fast feedback during development [test/conftest.py:24-31](), [test/conftest.py:138-143]().

---

## Result Validation Logic

The `_check_results` function in `test/test_config_runs.py` is the primary validator for regression tests.

### Validation Steps
1.  **Temporal Alignment**: It verifies that the `test_results.zarr` contains the exact date range specified in the config's `test_start_date` and `test_end_date` [test/test_config_runs.py:91-100]().
2.  **Observation Integrity**: It loads raw streamflow data directly from the Caravan source files using `caravan.load_caravan_timeseries_together` and compares it against the `_obs` variables stored in the results file [test/test_config_runs.py:103-117]().
3.  **Prediction Sanity**: It ensures that `_sim` (simulated) variables contain no `NaN` values, assuming the input forcings (like CAMELS) are complete [test/test_config_runs.py:120]().

### NaN Basin Handling
Integration tests explicitly check for "NaN basins" (basins with missing target data). The test `test_forecast_daily_regression` includes a check for `camelsaus_102101A` to ensure the pipeline handles basins with no valid data without crashing [test/test_config_runs.py:59-70]().

Sources: [test/test_config_runs.py:75-122](), [test/test_config_runs.py:59-70]()

---

## Uncertainty and Probabilistic Tests

`test/test_uncertainty.py` focuses on models using the CMAL (Countable Mixture of Asymmetric Laplacians) head.

### Probabilistic Validation
The function `_check_uncertainty_output` validates the `test_results.zarr` format for probabilistic runs:
*   **Dimensions**: Checks for the existence of the `samples` dimension in the Xarray output [test/test_uncertainty.py:108-110]().
*   **Sample Count**: Verifies that the number of generated samples matches `config.n_samples` [test/test_uncertainty.py:113-115]().
*   **Negative Handling**: Validates strategies like `clip` (ensuring values are $\ge 0$ within tolerance) and `truncate` [test/test_uncertainty.py:137-145]().

Sources: [test/test_uncertainty.py:38-73](), [test/test_uncertainty.py:99-146]()

---

## Output Format: test_results.zarr

All integration tests verify the output stored in the `test_results.zarr` file. This file is structured to support multi-basin, multi-lead-time, and probabilistic data.

**Zarr Result Structure**
| Variable Name | Dimensions | Description |
| :--- | :--- | :--- |
| `date` | `(date)` | The simulation timestamps. |
| `[target]_obs` | `(basin, date, time_step)` | Ground truth observations. |
| `[target]_sim` | `(basin, date, time_step, samples)` | Model predictions (samples=1 for regression). |

The tests use `xr.open_zarr` with `consolidated=False` to read these results for validation [test/test_config_runs.py:142]().

---

## Evaluation Utilities: BasinBatchSampler

A critical component tested in `test/test_tester.py` is the `BasinBatchSampler`. This class ensures that during evaluation, samples are grouped by basin and processed in contiguous blocks.

**Entity Mapping: Batching Logic**
```mermaid
classDiagram
    class SampleIndexer {
        +get_column(name)
        +keys()
    }
    class BasinBatchSampler {
        -batch_size: int
        -starts: ndarray
        -counts: ndarray
        +__iter__()
        +__len__()
    }
    class SequentialSampler {
    }

    BasinBatchSampler --|> BatchSampler : inherits
    BasinBatchSampler --> SampleIndexer : uses for boundaries
    BasinBatchSampler --> SequentialSampler : wraps
```

The `BasinBatchSampler` calculates basin boundaries by finding indices where the basin ID changes in the sorted `SampleIndexer` [googlehydrology/evaluation/utils.py:93-98](). It ensures that every batch contains samples belonging to only one basin, which is required for stateful models like LSTMs [googlehydrology/evaluation/utils.py:108-110]().

Sources: [googlehydrology/evaluation/utils.py:68-113](), [test/test_tester.py:132-143]()

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [googlehydrology/datautils/scaler.py](googlehydrology/datautils/scaler.py)
- [googlehydrology/datautils/validate_samples.py](googlehydrology/datautils/validate_samples.py)
- [googlehydrology/utils/configutils.py](googlehydrology/utils/configutils.py)
- [test/conftest.py](test/conftest.py)
- [test/test_config_runs.py](test/test_config_runs.py)
- [test/test_configutils.py](test/test_configutils.py)
- [test/test_datautils.py](test/test_datautils.py)
- [test/test_multimet.py](test/test_multimet.py)
- [test/test_scaler.py](test/test_scaler.py)
- [test/test_uncertainty.py](test/test_uncertainty.py)
- [test/test_validate_samples.py](test/test_validate_samples.py)

</details>



The OpenHydroNet test suite is designed to ensure the mathematical correctness, data integrity, and configuration robustness of the hydrological forecasting pipeline. This page details the unit tests covering individual components, including normalization logic, sample validation, dataset loading, and probabilistic sampling.

## Scaler and Normalization (test_scaler.py)

The `Scaler` class in `googlehydrology/datautils/scaler.py` is responsible for calculating and applying normalization statistics (mean, std, min-max) across multiple features and basins.

### Implementation and Validation
The unit tests in `test/test_scaler.py` verify the correctness of the naive variance algorithm used for Dask-aware computation [googlehydrology/datautils/scaler.py:41-46]().

*   **Statistical Correctness**: Tests verify that `_calc_stats` returns values consistent with standard NumPy/Pandas implementations for `mean`, `std`, `min`, and `max` [test/test_scaler.py:217-237]().
*   **Zero-Scale Validation**: `test_check_zero_scale_raises_error` ensures that the system detects features with zero variance (constant values) and raises a `ValueError` to prevent division-by-zero during scaling [test/test_scaler.py:341-353]().
*   **NetCDF I/O**: Tests confirm that the `Scaler` can save its state to a NetCDF file (`scaler.nc`) and reload it without loss of precision [test/test_scaler.py:261-277]().
*   **Feature Suffixes**: Validates the automatic creation of `_obs` and `_sim` versions of every variable in the scaler dataset to support both target and prediction scaling [googlehydrology/datautils/scaler.py:154-161]().

### Data Flow: Scaler Lifecycle
The following diagram illustrates the lifecycle of the Scaler as exercised in the unit tests.

"Scaler Lifecycle and Validation"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Dataset"]
        B["Normalization Strategy"]
        C["Serialized State"]
    end

    subgraph "Code Entity Space"
        D["xr.Dataset"] --> E["Scaler.calculate()"]
        E --> F["_calc_stats()"]
        F --> G["_calc_types()"]
        G --> H["Scaler.scaler (xr.Dataset)"]
        H --> I["Scaler.save()"]
        I --> J["scaler.nc"]
        J --> K["Scaler.load()"]
        K --> L["Scaler.check_zero_scale()"]
    end

    A -.-> D
    B -.-> G
    C -.-> J
```
Sources: [googlehydrology/datautils/scaler.py:74-185](), [test/test_scaler.py:162-182]()

## Sample Validation (test_validate_samples.py)

The validation logic in `googlehydrology/datautils/validate_samples.py` ensures that training samples are discarded if they contain NaNs in critical regions or if they consist entirely of zeros.

### Key Validation Strategies
*   **NaN Handling**: `validate_samples_for_nan_handling` supports different strategies (e.g., `any`, `all`) to determine if a sample is valid based on missing values in feature groups [googlehydrology/datautils/validate_samples.py:128-132]().
*   **Sequence Validation**: `validate_sequence_all` checks if a continuous window of `seq_length` is valid, which is critical for LSTM inputs [googlehydrology/datautils/validate_samples.py:135-138]().
*   **Lead-Time Checks**: For forecast data, the validator ensures data availability across the required lead times [googlehydrology/datautils/validate_samples.py:141-150]().
*   **All-Zero Detection**: `_skip_all_zero_samples` provides a mask to filter out basins or time periods with zero streamflow/forcing if configured [googlehydrology/datautils/validate_samples.py:23-27]().

Sources: [googlehydrology/datautils/validate_samples.py:30-104](), [test/test_validate_samples.py:89-114]()

## Dataset Loading (test_multimet.py)

The `Multimet` dataset tests in `test/test_multimet.py` use extensive mocking to verify the complex initialization and indexing logic of the MultiMet data loader.

*   **Initialization Success**: Verifies that `Multimet.__init__` correctly coordinates `load_basin_file`, `_load_data`, and `Scaler` initialization [test/test_multimet.py:189-204]().
*   **Temporal Indexing**: Ensures that the `SampleIndexer` correctly calculates valid start and end dates given `seq_length` and `lead_time` constraints [test/test_multimet.py:121-131]().
*   **Error Handling**: Validates that `NoTrainDataError` or `NoEvaluationDataError` are raised when no valid samples remain after NaN filtering [test/test_multimet.py:27-28]().

Sources: [googlehydrology/datasetzoo/multimet.py:25-25](), [test/test_multimet.py:31-60]()

## Probabilistic Sampling (test_uncertainty.py)

Uncertainty tests focus on the CMAL (Countable Mixture of Asymmetric Laplacians) head and the various strategies for handling physical constraints (e.g., non-negative streamflow).

### Negative Sample Handling
The tests in `test/test_uncertainty.py` iterate through `negative_sample_handling` strategies [test/test_uncertainty.py:33-35]():
1.  **None**: No transformation applied to samples.
2.  **Clip**: Negative samples are forced to zero. Tests verify this using `np.allclose(val, 0.0)` [test/test_uncertainty.py:137-141]().
3.  **Truncate**: Re-sampling logic to ensure values stay within valid bounds (Implementation check in progress) [test/test_uncertainty.py:142-145]().

### CMAL Consistency
`test_daily_uncertainty` verifies that the `UncertaintyTester` produces a `samples` dimension in the output Zarr files with a size matching `n_samples` in the `Config` [test/test_uncertainty.py:103-115]().

Sources: [test/test_uncertainty.py:38-73](), [test/test_uncertainty.py:99-146]()

## Utility Functions

### Config Utilities (test_configutils.py)
Tests for `googlehydrology/utils/configutils.py` cover feature list manipulation:
*   **flatten_feature_list**: Converts nested lists or dictionaries of features into a single flat list of strings [googlehydrology/utils/configutils.py:20-29]().
*   **group_features_list**: Groups features by their prefix (e.g., `temp_max` and `temp_min` grouped under `temp`) [googlehydrology/utils/configutils.py:32-54]().

### Data Utilities (test_datautils.py)
Tests for `googlehydrology/datautils/utils.py` cover temporal logic:
*   **infer_frequency**: Detects pandas-compatible frequencies from a `DatetimeIndex` [test/test_datautils.py:51-64]().
*   **get_frequency_factor**: Calculates the ratio between different time scales (e.g., '1D' to '1h' is 24) [test/test_datautils.py:90-101]().

"Feature and Frequency Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        F["Feature Names"]
        T["Time Intervals"]
    end

    subgraph "Code Entity Space"
        F --> G["group_features_list()"]
        G --> H["dict[prefix, list[str]]"]
        T --> I["infer_frequency()"]
        I --> J["pd.Offset"]
        J --> K["get_frequency_factor()"]
    end
```
Sources: [googlehydrology/utils/configutils.py:20-63](), [googlehydrology/datautils/utils.py:20-27](), [test/test_datautils.py:30-121]()

---

# Page: Developer Tools and Infrastructure

# Developer Tools and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-ci.yml](.github/workflows/docs-ci.yml)
- [.github/workflows/package-install.yml](.github/workflows/package-install.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/pytest-ci.yml](.github/workflows/pytest-ci.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [environments/conda.yml](environments/conda.yml)
- [environments/rtd_requirements.txt](environments/rtd_requirements.txt)
- [setup.py](setup.py)

</details>



This section provides an overview of the tooling, automation, and infrastructure supporting the development of the `googlehydrology` library. It covers the continuous integration pipelines, performance profiling utilities, and systematic experimentation tools used to maintain code quality and facilitate large-scale hydrological modeling.

## CI/CD and Package Publishing

The project utilizes GitHub Actions to automate testing, documentation builds, and package distribution. These workflows ensure that changes across different operating systems do not introduce regressions and that the library remains easily installable via standard Python package managers.

*   **Continuous Integration**: The `pytest-ci.yml` workflow executes the test suite across Ubuntu, macOS, and Windows environments [ .github/workflows/pytest-ci.yml:29-33]().
*   **Documentation Automation**: Documentation is built using Sphinx and hosted on ReadTheDocs [ .readthedocs.yaml:17-25](). A dedicated `docs-ci.yml` workflow treats Sphinx warnings as errors to maintain documentation quality [ .github/workflows/docs-ci.yml:37-42]().
*   **Distribution**: Packaging is configured in `setup.py`, defining entry points for the `run` and `schedule-runs` CLIs [ setup.py:51-56](). Releases to PyPI are automated via the `publish-pypi.yml` workflow upon tag creation [ .github/workflows/publish-pypi.yml:16-21]().

For details, see [CI/CD and Package Publishing](#9.1).

### Infrastructure to Code Mapping

The following diagram maps the high-level infrastructure components to the specific configuration files and entry points in the codebase.

"Infrastructure to Code Entity Mapping"
```mermaid
graph TD
    subgraph "CI/CD Infrastructure"
        A["GitHub Actions"]
        B["ReadTheDocs"]
        C["PyPI"]
    end

    subgraph "Code Entities"
        A1[".github/workflows/pytest-ci.yml"]
        A2[".github/workflows/docs-ci.yml"]
        A3[".github/workflows/publish-pypi.yml"]
        
        B1["docs/source/conf.py"]
        B2[".readthedocs.yaml"]
        
        C1["setup.py"]
        C2["googlehydrology/__about__.py"]
    end

    A --> A1
    A --> A2
    A --> A3
    B --> B1
    B --> B2
    C --> C1
    C1 --> C2
```
Sources: [ .github/workflows/pytest-ci.yml:1-46](), [ .github/workflows/docs-ci.yml:1-43](), [ .github/workflows/publish-pypi.yml:1-49](), [ .readthedocs.yaml:1-25](), [ setup.py:1-67]()

## Profiling and Performance Tools

To handle the high-memory demands of global hydrological datasets like Caravan, the repository includes specialized profiling scripts and memory management utilities.

*   **Profiling Scripts**: Located in `tools/profilers/`, these scripts provide wrappers for `memray` (memory flamegraphs), `cProfile` (CPU execution time), and `scalene` (combined resource analysis).
*   **Memory Management**: The library includes a `memory.release()` utility in `googlehydrology/utils/memory.py` to trigger garbage collection and clear internal caches during long-running training or evaluation loops.
*   **Progress Tracking**: For complex multi-basin runs, `AutoRefreshTqdm` is used to manage multiple progress bars without cluttering the terminal output.

For details, see [Profiling and Performance Tools](#9.2).

## Cross-Validation Tooling

Systematic evaluation of hydrological models often requires k-fold cross-validation or basin-splitting strategies. The `tools/cross_validation/` directory contains utilities to automate the generation of these experiment configurations.

*   **Config Generation**: Jupyter notebooks are provided to programmatically create batches of YAML configuration files for k-fold runs.
*   **Basin Management**: Utilities for splitting basin lists into folds ensure that there is no spatial leakage between training and validation sets.
*   **Orchestration**: These generated configs are typically fed into the `schedule-runs` CLI [ setup.py:53]() to parallelize the cross-validation process across multiple GPUs.

For details, see [Cross-Validation Tooling](#9.3).

### Systematic Experimentation Workflow

This diagram illustrates how developer tools bridge the gap between raw data and systematic model evaluation.

"Cross-Validation Workflow"
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Data Splitting"
        "Hyperparameter Sweep"
        "Model Evaluation"
    end

    subgraph "Code Entity Space"
        CV1["create_basin_lists.ipynb"]
        CV2["create_cross_validation_configs.ipynb"]
        SR["run_scheduler.py"]
        CLI["schedule-runs CLI"]
    end

    "Data Splitting" --> CV1
    "Hyperparameter Sweep" --> CV2
    CV1 --> CV2
    CV2 --> CLI
    CLI --> SR
```
Sources: [ setup.py:51-56](), [ .github/workflows/pytest-ci.yml:15-17]()

## Dependency Management

The project maintains a strict environment definition to ensure reproducibility across different developer machines and CI runners.

| Environment File | Purpose | Key Dependencies |
| :--- | :--- | :--- |
| `environments/conda.yml` | Full development environment [ environments/conda.yml:18]() | `pytorch`, `xarray`, `dask`, `zarr`, `cuda-toolkit` |
| `environments/rtd_requirements.txt` | Documentation build environment [ environments/rtd_requirements.txt:1-11]() | `sphinx`, `nbsphinx`, `ipython`, `torch` (CPU) |
| `pyproject.toml` / `setup.py` | Package distribution metadata [ setup.py:28-67]() | `setuptools` |

Sources: [ environments/conda.yml:18-63](), [ environments/rtd_requirements.txt:1-11](), [ setup.py:28-67]()

---

# Page: CI/CD and Package Publishing

# CI/CD and Package Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-ci.yml](.github/workflows/docs-ci.yml)
- [.github/workflows/package-install.yml](.github/workflows/package-install.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/pytest-ci.yml](.github/workflows/pytest-ci.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [environments/conda.yml](environments/conda.yml)
- [environments/rtd_requirements.txt](environments/rtd_requirements.txt)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page describes the automation infrastructure for the `googlehydrology` codebase, including Continuous Integration (CI) workflows, documentation builds, and the automated release process to PyPI. It also covers the core packaging configuration files that define the library's structure and dependencies.

## CI/CD Workflow Architecture

The repository utilizes GitHub Actions to ensure code quality, cross-platform compatibility, and automated deployment. These workflows are triggered by pull requests and pushes to the `master` branch.

### Testing and Verification Flow

The following diagram illustrates the relationship between the GitHub Action workflows and the repository's configuration files.

**Diagram: CI/CD Automation Flow**
```mermaid
graph TD
    subgraph "Triggers"
        PR["Pull Request to master"]
        Push["Push to master"]
        Tag["Create Git Tag (refs/tags/*)"]
    end

    subgraph "Workflows"
        pytest_ci["pytest-ci.yml"]
        docs_ci["docs-ci.yml"]
        pkg_install["package-install.yml"]
        pypi_publish["publish-pypi.yml"]
    end

    subgraph "Configuration Entities"
        env_cpu["environments/environment_cpu.yml"]
        rtd_reqs["environments/rtd_requirements.txt"]
        setup_py["setup.py"]
        pyproj["pyproject.toml"]
    end

    PR --> pytest_ci
    PR --> docs_ci
    PR --> pkg_install
    Push --> pytest_ci
    Tag --> pypi_publish

    pytest_ci -->|Uses| env_cpu
    docs_ci -->|Uses| rtd_reqs
    pkg_install -->|Tests| setup_py
    pypi_publish -->|Builds| setup_py
    pytest_ci -->|Lints via| pyproj
```
Sources: [.github/workflows/pytest-ci.yml:19-25](), [.github/workflows/docs-ci.yml:16-21](), [.github/workflows/publish-pypi.yml:16-21](), [.github/workflows/package-install.yml:17-21]()

### Workflow Definitions

| Workflow | File | Purpose |
| :--- | :--- | :--- |
| **PyTest CI** | `.github/workflows/pytest-ci.yml` | Runs the test suite across Ubuntu, macOS, and Windows using a Miniconda environment. |
| **Docs Check** | `.github/workflows/docs-ci.yml` | Verifies that Sphinx documentation builds without warnings. |
| **Package Install** | `.github/workflows/package-install.yml` | Smoke test to ensure `pip install .` works in a clean environment. |
| **PyPI Publish** | `.github/workflows/publish-pypi.yml` | Automates wheel/sdist creation and upload to PyPI upon tag creation. |

## PyTest CI Implementation

The `pytest-ci.yml` workflow ensures cross-platform reliability by executing the test suite on `ubuntu-latest`, `macos-latest`, and `windows-latest` [ .github/workflows/pytest-ci.yml:30-33]().

1.  **Environment Setup**: It uses `conda-incubator/setup-miniconda` to initialize a Python 3.10 environment [ .github/workflows/pytest-ci.yml:39-43]().
2.  **Environment File**: It specifically targets `environments/environment_cpu.yml` for CI to avoid CUDA-heavy dependencies while maintaining core logic coverage [ .github/workflows/pytest-ci.yml:42]().
3.  **Execution**: It runs `pytest --cov=googlehydrology` to collect code coverage metrics alongside test results [ .github/workflows/pytest-ci.yml:46]().

Sources: [.github/workflows/pytest-ci.yml:28-46]()

## Documentation Build (ReadTheDocs)

Documentation is managed through two parallel systems: a GitHub Action for PR verification and a ReadTheDocs (RTD) integration for hosting.

### Documentation Requirements
The dependencies for building documentation are isolated in `environments/rtd_requirements.txt`. This includes `sphinx`, `sphinx-rtd-theme`, `nbsphinx` (for rendering Jupyter notebooks), and a CPU-only version of `torch` [ environments/rtd_requirements.txt:1-11]().

### Build Configuration
The `.readthedocs.yaml` file configures the hosting environment:
*   **OS**: Ubuntu 24.04 [ .readthedocs.yaml:9]().
*   **Python**: 3.12 [ .readthedocs.yaml:11]().
*   **Tools**: Installs `pandoc` via `apt_packages` to support notebook conversion [ .readthedocs.yaml:12-14]().
*   **Sphinx**: Points to `docs/source/conf.py` [ .readthedocs.yaml:17]().

Sources: [.readthedocs.yaml:1-25](), [environments/rtd_requirements.txt:1-11]()

## Packaging and Publishing

The library uses standard Python packaging tools (`setuptools`) and modern linting/formatting tools (`ruff`).

### setup.py and Metadata
The `setup.py` file defines the package structure and metadata. It dynamically loads the version from `googlehydrology/__about__.py` [ setup.py:24-30]().

**Key Packaging Details:**
*   **Entry Points**: Defines two console scripts: `run` (mapping to `googlehydrology.run:_main`) and `schedule-runs` (mapping to `googlehydrology.run_scheduler:_main`) [ setup.py:51-56]().
*   **Python Requirement**: Requires Python >= 3.12 [ setup.py:57]().
*   **Packages**: Explicitly lists all sub-packages including `datasetzoo`, `modelzoo`, and `training` [ setup.py:31-39]().

### Linting Configuration (pyproject.toml)
The project uses `ruff` for linting and formatting. The `pyproject.toml` file configures:
*   **Line Length**: 80 characters [ pyproject.toml:2]().
*   **Linting Rules**: Selects `ALL` but ignores specific rules like `D203` (blank line before class) and `S101` (assert detection) to accommodate scientific coding patterns [ pyproject.toml:7-21]().
*   **Formatting**: Enforces single quotes and `lf` line endings [ pyproject.toml:24-26]().

### Automated PyPI Release
The `publish-pypi.yml` workflow is triggered when a new tag is created [ .github/workflows/publish-pypi.yml:16-21]().
1.  **Build**: Uses `pypa/build` to generate a binary wheel and a source tarball (`sdist`) [ .github/workflows/publish-pypi.yml:31-42]().
2.  **Publish**: Uses `pypa/gh-action-pypi-publish` to upload the distributions to PyPI using a `PYPI_API_TOKEN` secret [ .github/workflows/publish-pypi.yml:43-49]().

Sources: [setup.py:28-67](), [pyproject.toml:1-28](), [.github/workflows/publish-pypi.yml:1-49]()

## Environment Specifications

The repository provides multiple environment files to support different execution contexts.

**Diagram: Code Entity to Environment Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        baseworker["BaseTrainer (CUDA)"]
        dataset["MultimetDataset"]
        tester["BaseTester"]
    end

    subgraph "Environment Files"
        conda_yml["environments/conda.yml"]
        rtd_txt["environments/rtd_requirements.txt"]
    end

    conda_yml -->|Provides| torch_cuda["pytorch-cuda=12.4"]
    conda_yml -->|Provides| dask["dask=2025.12.0"]
    rtd_txt -->|Provides| torch_cpu["torch (cpu)"]
    
    baseworker -.->|Requires| torch_cuda
    dataset -.->|Requires| dask
    tester -.->|Requires| torch_cpu
```

The primary development environment is defined in `environments/conda.yml`, which includes high-performance computing dependencies like `cuda-toolkit`, `zarr`, and `gcsfs` [ environments/conda.yml:28-31]().

Sources: [environments/conda.yml:18-63](), [environments/rtd_requirements.txt:1-11]()

---

# Page: Profiling and Performance Tools

# Profiling and Performance Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [googlehydrology/datasetzoo/caravan.py](googlehydrology/datasetzoo/caravan.py)
- [googlehydrology/datasetzoo/mfdata_loader.py](googlehydrology/datasetzoo/mfdata_loader.py)
- [googlehydrology/run.py](googlehydrology/run.py)
- [googlehydrology/utils/logging_utils.py](googlehydrology/utils/logging_utils.py)
- [googlehydrology/utils/memory.py](googlehydrology/utils/memory.py)
- [googlehydrology/utils/tqdm.py](googlehydrology/utils/tqdm.py)
- [tools/profilers/cprofile.sh](tools/profilers/cprofile.sh)
- [tools/profilers/memray.sh](tools/profilers/memray.sh)
- [tools/profilers/scalene_profiler.sh](tools/profilers/scalene_profiler.sh)

</details>



The OpenHydroNet codebase provides a suite of tools for monitoring and optimizing the performance of hydrological models. These tools cover CPU execution bottlenecks, memory consumption patterns, and runtime feedback mechanisms.

## External Profiling Scripts

The repository includes shell scripts in `tools/profilers/` that wrap popular Python profiling libraries to analyze `googlehydrology/run.py` [googlehydrology/run.py:1-143]().

### CPU Profiling (`cprofile.sh`)
The `cprofile.sh` script utilizes the standard `cProfile` module to track function call overhead and execution time [tools/profilers/cprofile.sh:21](). It processes the resulting stats file using `gprof2dot` and `graphviz` to generate a directed acyclic graph (DAG) of the call stack, where node size and edge thickness represent time consumption [tools/profilers/cprofile.sh:22]().

### Memory Profiling (`memray.sh`)
For deep memory analysis, `memray.sh` uses the `memray` profiler to capture both Python and native C/C++ allocations [tools/profilers/memray.sh:22](). It generates a flamegraph that visualizes the memory footprint over the execution lifecycle, which is particularly useful for identifying leaks in the data pipeline or large tensor allocations during training [tools/profilers/memray.sh:26-28]().

### Combined Profiling (`scalene_profiler.sh`)
The `scalene_profiler.sh` script invokes `scalene`, a high-performance CPU, GPU, and memory profiler [tools/profilers/scalene_profiler.sh:21](). It provides a web-based UI that breaks down performance by line of code, distinguishing between time spent in Python code, native code (e.g., PyTorch kernels), and system I/O [tools/profilers/scalene_profiler.sh:21-22]().

**Profiling Workflow**
The following diagram illustrates how these tools interface with the main execution entry point.

### Profiler Interaction Map
```mermaid
graph TD
    subgraph "Shell Scripts (tools/profilers/)"
        CP["cprofile.sh"]
        MR["memray.sh"]
        SC["scalene_profiler.sh"]
    end

    subgraph "Codebase Entry"
        RUN["googlehydrology/run.py"]
    end

    subgraph "Output Artifacts"
        PNG["/tmp/profile.png (CPU Graph)"]
        HTML_M["/tmp/memray_flamegraph.html"]
        HTML_S["/tmp/scalene_output.html"]
    end

    CP -- "python -m cProfile" --> RUN
    MR -- "memray run" --> RUN
    SC -- "scalene" --> RUN

    RUN -- "gprof2dot" --> PNG
    RUN -- "memray flamegraph" --> HTML_M
    RUN -- "scalene --web" --> HTML_S
```
Sources: [tools/profilers/cprofile.sh:21-23](), [tools/profilers/memray.sh:22-28](), [tools/profilers/scalene_profiler.sh:21-22]()

---

## Memory Management Utilities

The `googlehydrology/utils/memory.py` module provides utilities to manage the memory footprint, especially important when handling large hydrological datasets across thousands of basins.

### `release()` Function
The `release()` function is designed to return freed C memory to the Operating System [googlehydrology/utils/memory.py:23-37](). 
1. **Garbage Collection**: It first triggers a full Python garbage collection via `gc.collect()` [googlehydrology/utils/memory.py:38]().
2. **Malloc Trim**: On Linux-like systems, it uses `ctypes` to find the C library and call `malloc_trim(0)` [googlehydrology/utils/memory.py:40-41](). This forces the underlying allocator to release fragmented memory back to the OS, preventing "out of memory" (OOM) errors that occur when the process holds onto fragmented blocks that are too small for new large allocations but collectively exceed system limits [googlehydrology/utils/memory.py:28-33]().

Sources: [googlehydrology/utils/memory.py:23-41]()

---

## Progress Monitoring and Logging

### `AutoRefreshTqdm`
Hydrological training often involves multiple nested loops (e.g., epochs, batches, and basin-wise evaluation). The `AutoRefreshTqdm` class in `googlehydrology/utils/tqdm.py` extends the standard `tqdm` progress bar to handle multi-bar displays more gracefully [googlehydrology/utils/tqdm.py:18]().

- **Cross-Bar Refreshing**: Whenever a bar is initialized or closed, it iterates through all active `tqdm._instances` and calls `refresh()` on them [googlehydrology/utils/tqdm.py:26-35](). This prevents the "stuttering" or overlapping lines often seen in standard `tqdm` when multiple bars update at different frequencies.
- **Integration**: It is used throughout the codebase, including `load_caravan_timeseries_together` [googlehydrology/datasetzoo/caravan.py:29]() and the Dask scheduler integration in `run.py` [googlehydrology/run.py:31]().

### Logging and Dask Profiling
In `googlehydrology/run.py`, the system configures `dask` to use a `TqdmCallback` if the logging level is set to `DEBUG` [googlehydrology/run.py:106-114](). This allows developers to monitor the progress of parallel data loading tasks (such as those in `mfdata_loader.py`) directly through the CLI progress bars [googlehydrology/run.py:113]().

### Performance System Components
```mermaid
graph LR
    subgraph "googlehydrology/utils/"
        MEM["memory.py"]
        TQ["tqdm.py"]
    end

    subgraph "googlehydrology/datasetzoo/"
        CAR["caravan.py"]
        MF["mfdata_loader.py"]
    end

    CAR -- "uses" --> TQ
    MF -- "uses" --> CAR
    
    subgraph "Memory Control"
        GC["gc.collect()"]
        TRIM["malloc_trim()"]
    end

    MEM -- "triggers" --> GC
    MEM -- "triggers" --> TRIM
    
    subgraph "UI Feedback"
        ART["AutoRefreshTqdm"]
        DASK["TqdmCallback"]
    end

    TQ -- "implements" --> ART
    DASK -- "uses" --> ART
```
Sources: [googlehydrology/utils/memory.py:38-41](), [googlehydrology/utils/tqdm.py:18-36](), [googlehydrology/run.py:106-114](), [googlehydrology/datasetzoo/caravan.py:29-31]()

---

## Summary of Performance Tools

| Tool | File Path | Primary Function |
| :--- | :--- | :--- |
| **Memray** | `tools/profilers/memray.sh` | Memory flamegraphs (Python + Native) |
| **cProfile** | `tools/profilers/cprofile.sh` | CPU function call graph generation |
| **Scalene** | `tools/profilers/scalene_profiler.sh` | Per-line CPU/GPU/Memory breakdown |
| **Memory Release** | `googlehydrology/utils/memory.py` | Forced GC and `malloc_trim` for OS memory return |
| **AutoRefreshTqdm** | `googlehydrology/utils/tqdm.py` | Multi-bar progress synchronization |
| **Dask Callback** | `googlehydrology/run.py` | Progress tracking for parallel I/O tasks |

Sources: [tools/profilers/memray.sh:22](), [tools/profilers/cprofile.sh:21](), [tools/profilers/scalene_profiler.sh:21](), [googlehydrology/utils/memory.py:23](), [googlehydrology/utils/tqdm.py:18](), [googlehydrology/run.py:107]()

---

# Page: Cross-Validation Tooling

# Cross-Validation Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [googlehydrology/run_scheduler.py](googlehydrology/run_scheduler.py)
- [tools/cross_validation/create_basin_lists.ipynb](tools/cross_validation/create_basin_lists.ipynb)
- [tools/cross_validation/create_cross_validation_configs.ipynb](tools/cross_validation/create_cross_validation_configs.ipynb)

</details>



The cross-validation tooling provides a systematic framework for evaluating model performance across different temporal and spatial splits. These tools automate the generation of configuration files and basin lists required for k-fold cross-validation and ungauged basin experiments. By leveraging the `run_scheduler.py` utility, these generated experiments can be distributed across multiple GPUs for efficient large-scale evaluation.

### Core Workflow

The cross-validation workflow typically follows a three-step process:
1.  **Basin List Generation**: Defining which basins belong to which fold (e.g., gauged vs. ungauged).
2.  **Config Generation**: Creating individual YAML files for each fold, specifying unique train/test time periods and basin files.
3.  **Scheduled Execution**: Using the scheduler to run the generated configs across available hardware.

Sources: `tools/cross_validation/create_basin_lists.ipynb`, `tools/cross_validation/create_cross_validation_configs.ipynb`, [googlehydrology/run_scheduler.py:48-67]()

---

### Basin List Generation

The `create_basin_lists.ipynb` notebook handles the spatial partitioning of data. It supports four primary types of splits:

| Split Type | Description |
| :--- | :--- |
| **Gauged-Caravan** | Uses all basins in the Caravan dataset for both training and testing within specified temporal windows. |
| **Gauged-CAMELS** | Processes each CAMELS sub-dataset individually (e.g., CAMELS-US, CAMELS-BR). |
| **Ungauged Random** | Splits the full Caravan basin list into $k$ random folds without replacement or overlap. |
| **Ungauged CAMELS** | A "leave-one-dataset-out" approach where one CAMELS dataset is withheld for testing while the model trains on all others. |

The notebook uses `sklearn.model_selection.KFold` to generate indices for random splits and provides a `write_basin_list` helper to export results as `.txt` files compatible with the `Config` class [tools/cross_validation/create_basin_lists.ipynb:18-24, 73, 92-96]().

Sources: `tools/cross_validation/create_basin_lists.ipynb`

---

### Cross-Validation Configuration

The `create_cross_validation_configs.ipynb` notebook generates the final experiment YAML files. It enforces a strict temporal buffer to prevent data leakage between training and testing.

#### Temporal Splitting Logic
Because the models utilize a 365-day spinup period, a 1-year buffer is withheld on either side of the test year [tools/cross_validation/create_cross_validation_configs.ipynb:16-18](). For example, a test year of 2017 results in a training set of 1980–2015 and 2019–2023 [tools/cross_validation/create_cross_validation_configs.ipynb:22]().

#### Configuration Generation Diagram
This diagram illustrates how the notebook entities interact with the `googlehydrology` configuration system to produce executable files.

**Config Generation Data Flow**
```mermaid
graph TD
    subgraph "Notebook: create_cross_validation_configs.ipynb"
        A["BASE_CONFIG_PATH"] --> D["Config Class"]
        B["TEST_YEARS"] --> E["_filter_date_tuples()"]
        C["BASIN_LIST_DIRECTORY"] --> F["Path.glob(*.txt)"]
    end

    subgraph "Logic Entities"
        D -- "Load Template" --> G["Base Parameters"]
        E -- "Generate Splits" --> H["train_period / test_period"]
        F -- "Assign Basins" --> I["train_basin_file / test_basin_file"]
    end

    G & H & I --> J["Config.dump_config()"]
    J --> K[".yml files in CONFIG_FILE_DIRECTORY"]

    Sources: ["tools/cross_validation/create_cross_validation_configs.ipynb:63, 91-98, 150-166"]
```

Sources: `tools/cross_validation/create_cross_validation_configs.ipynb`

---

### Run Orchestration (The Scheduler)

The `run_scheduler.py` script is the execution engine for cross-validation. It manages a queue of experiments and distributes them across one or more GPUs.

#### Key Functionality
*   **Mode Support**: Supports `train`, `evaluate`, and `finetune` [googlehydrology/run_scheduler.py:55-57]().
*   **Concurrency Control**: The `runs_per_gpu` parameter allows multiple models to share a single GPU if memory permits [googlehydrology/run_scheduler.py:64-65]().
*   **Process Management**: Uses `subprocess.Popen` to trigger `run.py` for each configuration [googlehydrology/run_scheduler.py:108-116]().
*   **State Tracking**: Moves completed YAML files to a `processed/` subdirectory to allow for resuming interrupted batches [googlehydrology/run_scheduler.py:71, 137-142]().

#### Scheduler Implementation Diagram
The following diagram maps the scheduler's logic to the system's execution components.

**Scheduler Process Flow**
```mermaid
graph TD
    subgraph "CLI Entry: schedule-runs"
        Start["_main()"] --> Args["_get_args()"]
        Args --> Schedule["schedule_runs()"]
    end

    subgraph "Resource Management"
        Schedule --> GPU["gpu_counter (np.zeros)"]
        Schedule --> ProcList["processes (glob *.yml)"]
    end

    subgraph "Execution Loop"
        ProcList --> Poll["While True: process.poll()"]
        Poll -- "Available Slot" --> Sub["subprocess.Popen(run.py)"]
        Sub -- "Update" --> GPU
        Poll -- "Finished" --> Move["shutil.move() to 'processed'"]
    end

    Sources: ["googlehydrology/run_scheduler.py:43-45, 87, 101-116, 137-142"]
```

#### Usage Example
To run a 10-fold cross-validation stored in `/configs/cv_experiment/` across GPUs 0 and 1, with 2 runs per GPU:
```bash
python googlehydrology/run_scheduler.py train --directory /configs/cv_experiment/ --gpu-ids 0 1 --runs-per-gpu 2
```

Sources: `googlehydrology/run_scheduler.py`

---

# Page: Tutorial Walkthrough

# Tutorial Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/tutorial/tutorial.rst](docs/source/tutorial/tutorial.rst)
- [tutorial/OpenHydroNet_Tutorial.ipynb](tutorial/OpenHydroNet_Tutorial.ipynb)
- [tutorial/backend.py](tutorial/backend.py)
- [tutorial/configs/finetune-config.yml](tutorial/configs/finetune-config.yml)
- [tutorial/configs/train-config.yml](tutorial/configs/train-config.yml)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/config.yml](tutorial/model-runs/5-basin-example/finetune-camels_13235000/config.yml)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/events.out.tfevents.1770201457.googlehydrology-tutorial.289774.0](tutorial/model-runs/5-basin-example/finetune-camels_13235000/events.out.tfevents.1770201457.googlehydrology-tutorial.289774.0)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/model_epoch025.pt](tutorial/model-runs/5-basin-example/finetune-camels_13235000/model_epoch025.pt)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/test/model_epoch025/test_metrics.csv](tutorial/model-runs/5-basin-example/finetune-camels_13235000/test/model_epoch025/test_metrics.csv)
- [tutorial/model-runs/5-basin-example/finetune-camels_13235000/test/model_epoch025/test_results.zarr/basin/zarr.json](tutorial/model-runs/5-basin-example/finetune-camels_13235000/test/model_epoch025/test_results.zarr/basin/zarr.json)

</details>



The **Tutorial Walkthrough** provides a comprehensive guide to the interactive learning materials located in the `tutorial/` directory. The primary focus is the `OpenHydroNet_Tutorial.ipynb` notebook, which demonstrates the full lifecycle of training a base hydrological model and performing targeted fine-tuning for specific basins using the **5-basin CAMELS example**.

## Tutorial Overview and Core Concepts

The tutorial is designed to bridge the gap between large-scale pre-trained models and local performance by adapting specific model layers [docs/source/tutorial/tutorial.rst:4-7](). It utilizes a "toy" dataset of 5 training basins to ensure rapid execution in standard environments like Google Colab [docs/source/tutorial/tutorial.rst:42-43]().

### Key Technical Workflows
1.  **Base Model Training**: Training a `mean_embedding_forecast_lstm` on a small subset of basins [docs/source/tutorial/tutorial.rst:24-25]().
2.  **Targeted Fine-Tuning**: Adapting the base model to a specific "ungauged" or out-of-distribution basin by updating only specific modules like `static_attributes_fc` and the `head` [tutorial/configs/finetune-config.yml:52-68]().
3.  **Performance Analysis**: Quantitative evaluation using hydrological metrics (NSE, KGE) and qualitative assessment via hydrographs [docs/source/tutorial/tutorial.rst:33-38]().

## Data Layout and Sample Artifacts

The tutorial relies on a specific data structure and pre-computed artifacts to facilitate the walkthrough.

| Component | Path | Description |
| :--- | :--- | :--- |
| **Sample Data** | `tutorial/Caravan-nc/` | Contains NetCDF files for streamflow and static attributes [tutorial/configs/train-config.yml:57-59](). |
| **Basin Lists** | `tutorial/basin-lists/` | Text files defining training (`5-basin-train.txt`) and test (`8-basin-test.txt`) sets [tutorial/configs/train-config.yml:52-54](). |
| **Model Weights** | `tutorial/model-runs/.../*.pt` | Serialized PyTorch model states (e.g., `model_epoch025.pt`) [tutorial/model-runs/5-basin-example/finetune-camels_13235000/model_epoch025.pt:1-10](). |
| **Inference Results** | `.../test_results.zarr` | Zarr-formatted model predictions and observations [tutorial/backend.py:76-77](). |
| **Metrics** | `.../test_metrics.csv` | Pre-calculated scores for each basin in the test set [tutorial/model-runs/5-basin-example/finetune-camels_13235000/test/model_epoch025/test_metrics.csv:1-10](). |

### Model Run Structure
Each experiment (training or fine-tuning) generates a directory containing:
*   `config.yml`: A snapshot of the configuration used for that run [tutorial/backend.py:108-110]().
*   `test/`: Subdirectory containing results for the latest epoch [tutorial/backend.py:69-71]().
*   `img_log/`: Directory for hydrograph plots and visualizations [tutorial/configs/finetune-config.yml:62]().

## Tutorial Backend Utilities

The `tutorial/backend.py` module provides the logic for navigating model artifacts and visualizing results without exposing the user to the complexities of the core library internals.

### Key Functions
*   `find_model_run_dirs(base_dir)`: Scans the filesystem for directories containing valid `test_results.zarr` files [tutorial/backend.py:46-80]().
*   `load_test_results(run_dir)`: Locates the latest epoch and loads the corresponding Zarr dataset into an `xarray.Dataset` [tutorial/backend.py:218-228]().
*   `plot_train_test_shapefile(...)`: Uses `geopandas` to visualize the spatial distribution of basins used in different stages of the experiment [tutorial/backend.py:176-214]().

### Tutorial System Architecture
The following diagram illustrates how the tutorial backend bridges the notebook environment to the filesystem and the core `googlehydrology` library.

**Tutorial Logic Flow**
```mermaid
graph TD
    subgraph "Notebook Environment"
        NB["OpenHydroNet_Tutorial.ipynb"]
    end

    subgraph "Tutorial Backend (backend.py)"
        FMRD["find_model_run_dirs()"]
        LTR["load_test_results()"]
        PTS["plot_train_test_shapefile()"]
    end

    subgraph "Filesystem (model-runs/)"
        CONF["config.yml"]
        ZARR["test_results.zarr"]
        WEIGHTS["model_epochXXX.pt"]
    end

    subgraph "Core Library Space"
        MET["googlehydrology.evaluation.metrics"]
    end

    NB --> FMRD
    NB --> LTR
    NB --> PTS
    FMRD --> CONF
    LTR --> ZARR
    PTS --> CONF
    LTR -.-> MET
```
**Sources:** [tutorial/backend.py:41-43](), [tutorial/backend.py:46-59](), [tutorial/backend.py:176-181](), [tutorial/backend.py:218-228]().

## Training vs. Fine-Tuning Configuration

The tutorial highlights the difference between a standard training configuration and a fine-tuning configuration.

### Base Training (`train-config.yml`)
*   **Dataset**: `multimet` [tutorial/configs/train-config.yml:48]().
*   **Inputs**: Defines `hindcast_inputs` (HRES, IMERG, CPC) and `forecast_inputs` (HRES, GraphCast) [tutorial/configs/train-config.yml:92-109]().
*   **Model**: `mean_embedding_forecast_lstm` [tutorial/configs/train-config.yml:146]().

### Fine-Tuning (`finetune-config.yml`)
The fine-tuning strategy is defined by the `finetune_modules` list, which determines which layers are unfrozen.
*   **Base Weights**: Specified via `base_run_dir` [tutorial/configs/finetune-config.yml:26]().
*   **Unfrozen Modules**: Typically `static_attributes_fc` (to adapt to local geography) and `head` (to adapt to local streamflow magnitude) [tutorial/configs/finetune-config.yml:60-68]().
*   **Frozen Modules**: LSTMs and input embeddings are kept frozen to retain general hydrological knowledge [tutorial/configs/finetune-config.yml:69-82]().

### Data Flow: Training to Fine-Tuning
This diagram shows the transition from a broad base model to a specialized local model.

**Model Specialization Pipeline**
```mermaid
graph LR
    subgraph "Base Training Stage"
        BC["train-config.yml"] --> BT["BaseTrainer"]
        DB["5-basin-train.txt"] --> BT
        BT --> BW["Base Weights (.pt)"]
    end

    subgraph "Fine-Tuning Stage"
        BW --> FT["Finetune Run"]
        FC["finetune-config.yml"] --> FT
        TB["FINETUNE_BASIN.txt"] --> FT
        FT --> FW["Finetuned Weights (.pt)"]
    end

    subgraph "Freezing Logic"
        FT -- "Update" --> SAFC["static_attributes_fc"]
        FT -- "Update" --> HEAD["head"]
        FT -- "Freeze" --> LSTM["hindcast_lstm / forecast_lstm"]
    end
```
**Sources:** [tutorial/configs/train-config.yml:52-54](), [tutorial/configs/finetune-config.yml:26-33](), [tutorial/configs/finetune-config.yml:41-42](), [tutorial/configs/finetune-config.yml:60-68]().

## Evaluation and Metrics

The tutorial concludes with a comparison of the base model vs. the fine-tuned model on the target basin.

1.  **Metric Calculation**: The backend uses `googlehydrology.evaluation.metrics` to calculate scores like NSE and KGE from the `test_results.zarr` [tutorial/backend.py:41-43]().
2.  **Lead-Time Analysis**: Visualizes how performance degrades as the forecast lead time increases from 0 to 7 days [tutorial/configs/train-config.yml:161]().
3.  **Static Attribute Context**: The notebook compares the target basin's area against the training distribution to explain why the `static_attributes_fc` layer was targeted for fine-tuning [tutorial/OpenHydroNet_Tutorial.ipynb:34]().

**Sources:** [tutorial/backend.py:41-43](), [tutorial/configs/train-config.yml:161](), [tutorial/OpenHydroNet_Tutorial.ipynb:34]().

---

# Page: Glossary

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