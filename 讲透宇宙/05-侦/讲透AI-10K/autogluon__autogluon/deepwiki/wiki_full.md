# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [VERSION](VERSION)
- [autogluon/setup.py](autogluon/setup.py)
- [common/src/autogluon/common/utils/try_import.py](common/src/autogluon/common/utils/try_import.py)
- [core/setup.py](core/setup.py)
- [core/src/autogluon/core/_setup_utils.py](core/src/autogluon/core/_setup_utils.py)
- [docs/_static/autogluon-logo.jpg](docs/_static/autogluon-logo.jpg)
- [docs/conf.py](docs/conf.py)
- [docs/requirements_doc.txt](docs/requirements_doc.txt)
- [docs/versions.rst](docs/versions.rst)
- [docs/whats_new/v0.4.3.md](docs/whats_new/v0.4.3.md)
- [docs/whats_new/v0.5.2.md](docs/whats_new/v0.5.2.md)
- [features/setup.py](features/setup.py)
- [multimodal/setup.py](multimodal/setup.py)
- [pyproject.toml](pyproject.toml)
- [tabular/setup.py](tabular/setup.py)

</details>



This document provides an introduction to AutoGluon, covering its mission for automated machine learning, core capabilities across different data modalities, and high-level system architecture. It serves as an entry point for understanding the AutoGluon codebase and its design principles.

For detailed information about specific components, see [TabularPredictor](#3), [TimeSeriesPredictor](#4), [MultiModalPredictor](#5), and [Core Architecture](#2).

## What is AutoGluon

AutoGluon is an automated machine learning (AutoML) library developed by AWS AI that enables users to achieve strong predictive performance with minimal code. The library's core philosophy is summarized in its tagline: "Fast and Accurate ML in 3 Lines of Code."

AutoGluon automates the machine learning pipeline including model selection, hyperparameter tuning, feature engineering, and ensemble creation. It supports Python 3.9-3.12 and runs on Linux, MacOS, and Windows platforms.

**Sources:** [README.md:22-22](), [README.md:27-27](), [README.md:6-6]()

## Core Capabilities

AutoGluon provides three main predictor interfaces for different data modalities:

| Predictor | Data Type | Key Features | Model Types |
|-----------|-----------|--------------|-------------|
| `TabularPredictor` | Structured/tabular data | Classification, regression, multi-layer stacking | GBM (LightGBM, XGBoost, CatBoost), Neural Networks, Random Forest, KNN, Linear |
| `TimeSeriesPredictor` | Time series data | Probabilistic forecasting, multi-window backtesting | Local statistical (ARIMA, ETS), Deep learning (DeepAR, TFT), Tabular-based (via MLForecast) |
| `MultiModalPredictor` | Mixed data types | Image, text, tabular fusion, PEFT support | HuggingFace Transformers, TIMM vision models, MMDetection |

Each predictor follows the standard `.fit()` and `.predict()` API pattern, making them easy to use interchangeably.

**Sources:** [README.md:47-51](), Diagram 1 and Diagram 6 from high-level architecture analysis

### High-Level Module Architecture

The AutoGluon framework is organized into distinct Python packages that build upon each other in a layered architecture:

```mermaid
graph TB
    User["User Code"]
    
    subgraph "Application Modules"
        Tabular["autogluon.tabular<br/>TabularPredictor<br/>TabularLearner<br/>TabularTrainer"]
        TimeSeries["autogluon.timeseries<br/>TimeSeriesPredictor<br/>TimeSeriesLearner<br/>TimeSeriesTrainer"]
        MultiModal["autogluon.multimodal<br/>MultiModalPredictor<br/>MultiModalLearner<br/>MultiModalTrainer"]
        EDA["autogluon.eda<br/>Exploratory Data Analysis"]
    end
    
    subgraph "Core Modules"
        Core["autogluon.core<br/>AbstractModel<br/>AbstractTrainer<br/>AbstractLearner<br/>Ensemble abstractions"]
        Features["autogluon.features<br/>Feature engineering<br/>Type inference"]
        Common["autogluon.common<br/>Utilities<br/>try_import system"]
    end
    
    subgraph "Meta Package"
        AG["autogluon<br/>Unified install"]
    end
    
    User --> Tabular
    User --> TimeSeries
    User --> MultiModal
    User --> EDA
    
    Tabular --> Core
    TimeSeries --> Core
    MultiModal --> Core
    EDA --> Core
    
    Tabular --> Features
    TimeSeries --> Features
    
    Core --> Common
    Features --> Common
    
    Tabular --> AG
    TimeSeries --> AG
    MultiModal --> AG
    EDA --> AG
```

This modular structure allows each component to be installed independently (e.g., `pip install autogluon.tabular`) or as a unified package (`pip install autogluon`).

**Sources:** [README.md:47-51](), Diagram 3 from high-level architecture analysis

## Quick Start Example

The basic AutoGluon workflow demonstrates the library's simplicity:

```python
from autogluon.tabular import TabularPredictor
predictor = TabularPredictor(label="class").fit("train.csv")
predictions = predictor.predict("test.csv")
```

This three-line example encapsulates the entire machine learning pipeline: data loading, model training with automated hyperparameter tuning, and prediction generation.

**Sources:** [README.md:41-45]()

## Predictor-Learner-Trainer-Model Pattern

AutoGluon implements a consistent four-layer architecture pattern across all modalities:

```mermaid
graph TB
    subgraph "Layer 1: Predictor"
        TP["TabularPredictor<br/>.fit() .predict()<br/>User-facing API"]
        TSP["TimeSeriesPredictor<br/>.fit() .predict()<br/>User-facing API"]
        MMP["MultiModalPredictor<br/>.fit() .predict()<br/>User-facing API"]
    end
    
    subgraph "Layer 2: Learner"
        TL["DefaultLearner<br/>Data preprocessing<br/>Feature engineering"]
        TSL["TimeSeriesLearner<br/>Feature generation<br/>Data transformation"]
        MML["MultiModalLearner<br/>Modality-specific<br/>processing"]
    end
    
    subgraph "Layer 3: Trainer"
        TT["TabularTrainer<br/>Model management<br/>Ensemble construction"]
        TST["TimeSeriesTrainer<br/>Multi-window backtesting<br/>Model registry"]
        MMT["MultiModalTrainer<br/>Deep learning pipelines"]
    end
    
    subgraph "Layer 4: Models"
        TM["LGBModel<br/>XGBoostModel<br/>CatBoostModel<br/>NNModel<br/>..."]
        TSM["DirectTabularModel<br/>RecursiveTabularModel<br/>AutoARIMAModel<br/>DeepARModel<br/>..."]
        MMM["HuggingFace Models<br/>TIMM Models<br/>MMDetection Models<br/>..."]
    end
    
    TP --> TL --> TT --> TM
    TSP --> TSL --> TST --> TSM
    MMP --> MML --> MMT --> MMM
    
    subgraph "Core Abstractions"
        AM["AbstractModel<br/>fit() predict()<br/>save() load()"]
        AT["AbstractTrainer<br/>train() train_multi()"]
    end
    
    TM -.inherits.-> AM
    TSM -.inherits.-> AM
    TT -.inherits.-> AT
    TST -.inherits.-> AT
```

This pattern provides separation of concerns:
- **Predictor**: High-level API for users
- **Learner**: Data preprocessing and feature engineering
- **Trainer**: Model orchestration and ensemble creation
- **Models**: Individual algorithm implementations

**Sources:** Diagram 1 from high-level architecture analysis

## Installation and Version Information

AutoGluon can be installed via pip:

```bash
pip install autogluon
```

The current version is 1.4.1, supporting Python 3.9-3.12 across multiple platforms.

**Sources:** [README.md:29-35](), [VERSION:1-1](), [README.md:10-10]()

## Key Features

### Model Abstraction System
All models inherit from `AbstractModel`, providing a universal interface for fit/predict/save/load operations. This enables polymorphic handling across the framework and recursive ensemble construction.

**Sources:** Diagram 2 from high-level architecture analysis

### Ensemble Methods
AutoGluon provides three ensemble meta-model types that can wrap any `AbstractModel`:
- `BaggedEnsembleModel`: K-fold cross-validation with parallel/sequential strategies
- `StackerEnsembleModel`: Multi-layer stacking with out-of-fold predictions
- `WeightedEnsembleModel`: Greedy ensemble selection

**Sources:** Diagram 2 from high-level architecture analysis

### Automated Hyperparameter Tuning
Built-in preset system (`best_quality`, `high_quality`, `medium_quality`, etc.) with configurable hyperparameter search spaces across all model types.

**Sources:** [README.md:22-22](), [README.md:43-43]()

### Cross-Modality Integration
Time series models can leverage tabular models through the MLForecast integration, demonstrating cross-module synergy. This allows gradient boosting models to be used for forecasting.

**Sources:** Diagram 4 from high-level architecture analysis

### Production Features
- Model serialization with save/load functionality
- ONNX export support for MultiModalPredictor
- Cloud deployment on AWS SageMaker and other platforms
- AutoGluon Cloud for managed training

**Sources:** [README.md:81-87]()

## Documentation and Resources

AutoGluon provides comprehensive documentation including:

- API documentation for all predictor classes
- Hands-on tutorials and quickstart guides  
- Scientific publications and research papers
- Cloud deployment guides for AWS and other platforms

The project maintains active development with continuous integration, platform testing, and community support through Discord and GitHub.

**Sources:** [README.md:18-18](), [README.md:55-79](), [README.md:13-16]()

## Next Steps

For detailed information about specific components:
- [Installation and Setup](#1.1) - Detailed installation instructions and dependencies
- [Core Architecture](#2) - Abstract interfaces and shared infrastructure
- [TabularPredictor](#3) - Structured data modeling
- [TimeSeriesPredictor](#4) - Time series forecasting
- [MultiModalPredictor](#5) - Mixed data type modeling

**Sources:** Table of contents structure and page organization

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [VERSION](VERSION)
- [autogluon/setup.py](autogluon/setup.py)
- [common/src/autogluon/common/utils/try_import.py](common/src/autogluon/common/utils/try_import.py)
- [core/setup.py](core/setup.py)
- [core/src/autogluon/core/_setup_utils.py](core/src/autogluon/core/_setup_utils.py)
- [docs/_static/autogluon-logo.jpg](docs/_static/autogluon-logo.jpg)
- [docs/conf.py](docs/conf.py)
- [docs/requirements_doc.txt](docs/requirements_doc.txt)
- [docs/versions.rst](docs/versions.rst)
- [docs/whats_new/v0.4.3.md](docs/whats_new/v0.4.3.md)
- [docs/whats_new/v0.5.2.md](docs/whats_new/v0.5.2.md)
- [features/setup.py](features/setup.py)
- [multimodal/setup.py](multimodal/setup.py)
- [pyproject.toml](pyproject.toml)
- [tabular/setup.py](tabular/setup.py)

</details>



This document covers AutoGluon's modular setup system, including dependency management, version control, installation variants (full vs. lite), and the centralized build infrastructure. The setup system enables independent installation of sub-modules (tabular, multimodal, timeseries, etc.) while ensuring consistent versioning and dependency resolution across the entire package ecosystem.

For information about contributing code and local development workflows, see [Development and Contribution](#6). For details on the CI/CD pipeline and package publishing, see [CI/CD and Testing Infrastructure](#6.1) and [Package Management and Build System](#6.2).

---

## Setup System Architecture

The AutoGluon setup system is built around a centralized configuration file that manages dependencies, versioning, and build parameters for all sub-modules. Each sub-module has its own `setup.py` that imports and utilizes these shared utilities.

```mermaid
graph TB
    subgraph "Version Control"
        VERSION["VERSION<br/>Single source of truth<br/>1.4.1"]
        VERSIONPY["version.py<br/>Generated per module<br/>__version__ & __lite__"]
    end
    
    subgraph "Core Setup Infrastructure"
        SETUPUTILS["_setup_utils.py<br/>core/src/autogluon/core/<br/>Centralized configuration"]
        DEPPACKAGES["DEPENDENT_PACKAGES<br/>Shared dependency specs<br/>numpy, pandas, torch, etc."]
        DEFAULTSETUP["default_setup_args()<br/>Package metadata<br/>License, classifiers, etc."]
        LOADVERSIONFILE["load_version_file()<br/>Read VERSION"]
        UPDATEVERSION["update_version()<br/>Nightly versioning"]
        CREATEVERSIONFILE["create_version_file()<br/>Generate version.py"]
        GETDEPVERSION["get_dependency_version_ranges()<br/>Apply version constraints"]
    end
    
    subgraph "Module Setup Files"
        TABULARSETUP["tabular/setup.py<br/>install_requires<br/>extras_require"]
        MULTIMODALSETUP["multimodal/setup.py<br/>install_requires<br/>extras_require"]
        CORESETUP["core/setup.py<br/>install_requires<br/>extras_require"]
        TIMESERIESSETUP["timeseries/setup.py<br/>Similar structure"]
        COMMONSETUP["common/setup.py<br/>Foundational utilities"]
    end
    
    subgraph "Environment Configuration"
        PACKAGENAME["AUTOGLUON_PACKAGE_NAME<br/>Environment variable<br/>Controls lite mode"]
        RELEASE["RELEASE<br/>Environment variable<br/>Stable vs nightly"]
        LITEMODE["LITE_MODE<br/>Boolean flag<br/>Excludes psutil, Pillow, timm"]
    end
    
    subgraph "Installation Targets"
        FULLINSTALL["Full Installation<br/>pip install autogluon<br/>All dependencies"]
        LITEINSTALL["Lite Installation<br/>pip install autogluon-lite<br/>Reduced footprint"]
        MODULEINSTALL["Module Installation<br/>pip install autogluon.tabular[all]<br/>Granular control"]
    end
    
    VERSION --> LOADVERSIONFILE
    LOADVERSIONFILE --> UPDATEVERSION
    UPDATEVERSION --> CREATEVERSIONFILE
    CREATEVERSIONFILE --> VERSIONPY
    
    SETUPUTILS --> DEPPACKAGES
    SETUPUTILS --> DEFAULTSETUP
    SETUPUTILS --> LOADVERSIONFILE
    SETUPUTILS --> UPDATEVERSION
    SETUPUTILS --> CREATEVERSIONFILE
    SETUPUTILS --> GETDEPVERSION
    
    PACKAGENAME --> LITEMODE
    LITEMODE --> DEPPACKAGES
    RELEASE --> UPDATEVERSION
    
    SETUPUTILS -.->|imported by| TABULARSETUP
    SETUPUTILS -.->|imported by| MULTIMODALSETUP
    SETUPUTILS -.->|imported by| CORESETUP
    SETUPUTILS -.->|imported by| TIMESERIESSETUP
    SETUPUTILS -.->|imported by| COMMONSETUP
    
    TABULARSETUP --> MODULEINSTALL
    MULTIMODALSETUP --> MODULEINSTALL
    CORESETUP --> MODULEINSTALL
    
    TABULARSETUP --> FULLINSTALL
    MULTIMODALSETUP --> FULLINSTALL
    CORESETUP --> FULLINSTALL
    
    TABULARSETUP --> LITEINSTALL
    MULTIMODALSETUP --> LITEINSTALL
    CORESETUP --> LITEINSTALL
```

**Sources:** [core/src/autogluon/core/_setup_utils.py:1-161](), [VERSION:1](), [tabular/setup.py:1-169](), [multimodal/setup.py:1-91](), [core/setup.py:1-90]()

---

## Core Setup System

### _setup_utils.py: Centralized Configuration

The `_setup_utils.py` file serves as the single source of truth for package configuration, dependency specifications, and build logic. All sub-modules import this file using a loader pattern to avoid circular dependencies.

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `DEPENDENT_PACKAGES` | Shared dependency specifications with version ranges | [core/src/autogluon/core/_setup_utils.py:18-42]() |
| `PYTHON_REQUIRES` | Python version constraint: `>=3.9, <3.13` | [core/src/autogluon/core/_setup_utils.py:14]() |
| `PACKAGE_NAME` | Package name from environment, supports lite mode | [core/src/autogluon/core/_setup_utils.py:8]() |
| `LITE_MODE` | Boolean flag derived from package name | [core/src/autogluon/core/_setup_utils.py:10]() |
| `AUTOGLUON_ROOT_PATH` | Absolute path to repository root | [core/src/autogluon/core/_setup_utils.py:12]() |

**Import Pattern:**

Each module's `setup.py` uses the following pattern to import `_setup_utils.py` before AutoGluon is installed:

```python
import importlib.util
import os
filepath = os.path.abspath(os.path.dirname(__file__))
filepath_import = os.path.join(
    filepath, "..", "core", "src", "autogluon", "core", "_setup_utils.py"
)
spec = importlib.util.spec_from_file_location("ag_min_dependencies", filepath_import)
ag = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ag)
```

This allows `setup.py` files to access shared configuration without requiring AutoGluon to be installed first.

**Sources:** [tabular/setup.py:4-17](), [multimodal/setup.py:4-15](), [core/setup.py:4-14]()

---

### Version Management

AutoGluon uses a dual versioning system to support both stable releases and nightly builds.

```mermaid
graph LR
    subgraph "Version Sources"
        VERSIONFILE["VERSION file<br/>1.4.1<br/>Single line text"]
        VERSIONMINOR["VERSION.minor<br/>Generated for nightlies<br/>b20250115 format"]
        RELEASEENV["RELEASE env var<br/>Controls build type"]
    end
    
    subgraph "Version Processing"
        LOADVERSION["load_version_file()<br/>Read VERSION file"]
        UPDATEVERSION["update_version()<br/>Add nightly suffix"]
        CREATEVERSION["create_version_file()<br/>Generate version.py"]
    end
    
    subgraph "Generated Files"
        TABULARVERSION["tabular/src/autogluon/<br/>tabular/version.py<br/>__version__ = '1.4.1'<br/>__lite__ = False"]
        MULTIMODALVERSION["multimodal/src/autogluon/<br/>multimodal/version.py<br/>__version__ = '1.4.1'<br/>__lite__ = False"]
        COREVERSION["core/src/autogluon/<br/>core/version.py<br/>__version__ = '1.4.1'<br/>__lite__ = False"]
    end
    
    VERSIONFILE --> LOADVERSION
    RELEASEENV --> UPDATEVERSION
    LOADVERSION --> UPDATEVERSION
    UPDATEVERSION --> CREATEVERSION
    UPDATEVERSION -.->|creates if nightly| VERSIONMINOR
    
    CREATEVERSION --> TABULARVERSION
    CREATEVERSION --> MULTIMODALVERSION
    CREATEVERSION --> COREVERSION
```

**Version File Format:**

The `VERSION` file contains a single line with the semantic version number:
```
1.4.1
```

**Nightly Version Generation:**

When `RELEASE` environment variable is not set, `update_version()` appends a date-based suffix:

```python
# Original version: 1.4.1
# Nightly version: 1.4.1b20250115
```

The nightly suffix uses format `b%Y%m%d` (e.g., `b20250115` for January 15, 2025).

**Version File Generation:**

Each sub-module gets its own `version.py` file containing:
- `__version__`: The version string (stable or nightly)
- `__lite__`: Boolean indicating if this is a lite installation

**Sources:** [core/src/autogluon/core/_setup_utils.py:51-96](), [VERSION:1]()

---

### Dependency Management

The `DEPENDENT_PACKAGES` dictionary defines version ranges for dependencies shared across multiple modules. This centralization ensures consistent versions and simplifies maintenance.

**Dependency Categories:**

```mermaid
graph TB
    subgraph "Core Dependencies"
        NUMPY["numpy<br/>>=1.25.0,<2.4.0<br/>Numerical computing"]
        PANDAS["pandas<br/>>=2.0.0,<2.4.0<br/>Data manipulation"]
        SKLEARN["scikit-learn<br/>>=1.4.0,<1.8.0<br/>ML algorithms"]
        SCIPY["scipy<br/>>=1.5.4,<1.17<br/>Scientific computing"]
        NETWORKX["networkx<br/>>=3.0,<4<br/>Graph algorithms"]
    end
    
    subgraph "Deep Learning"
        TORCH["torch<br/>>=2.6,<2.8<br/>Deep learning framework"]
        LIGHTNING["lightning<br/>>=2.5.1,<2.8<br/>Training framework"]
        TRANSFORMERS["transformers[sentencepiece]<br/>>=4.38.0,<4.50<br/>HuggingFace models"]
        ACCELERATE["accelerate<br/>>=0.34.0,<2.0<br/>Training acceleration"]
    end
    
    subgraph "Utilities"
        BOTO3["boto3<br/>>=1.10,<2<br/>AWS SDK"]
        TQDM["tqdm<br/>>=4.38,<5<br/>Progress bars"]
        MATPLOTLIB["matplotlib<br/>>=3.7.0,<3.11<br/>Plotting"]
        PYARROW["pyarrow<br/>>=7.0.0,<21.0.0<br/>Data serialization"]
    end
    
    subgraph "Lite Mode Exclusions"
        PSUTIL["psutil<br/>>=5.7.3,<7.1.0<br/>System monitoring"]
        PILLOW["Pillow<br/>>=10.0.1,<12<br/>Image processing"]
        TIMM["timm<br/>Vision models"]
    end
    
    DEPPACKAGES["DEPENDENT_PACKAGES<br/>dict in _setup_utils.py"] --> NUMPY
    DEPPACKAGES --> PANDAS
    DEPPACKAGES --> SKLEARN
    DEPPACKAGES --> SCIPY
    DEPPACKAGES --> NETWORKX
    DEPPACKAGES --> TORCH
    DEPPACKAGES --> LIGHTNING
    DEPPACKAGES --> TRANSFORMERS
    DEPPACKAGES --> ACCELERATE
    DEPPACKAGES --> BOTO3
    DEPPACKAGES --> TQDM
    DEPPACKAGES --> MATPLOTLIB
    DEPPACKAGES --> PYARROW
    DEPPACKAGES --> PSUTIL
    DEPPACKAGES --> PILLOW
    DEPPACKAGES --> TIMM
    
    LITEMODE["LITE_MODE = True"] -.->|excludes| PSUTIL
    LITEMODE -.->|excludes| PILLOW
    LITEMODE -.->|excludes| TIMM
```

**Version Range Strategy:**

Different dependencies use different versioning strategies based on their stability:

| Strategy | Example | Dependencies |
|----------|---------|--------------|
| `<{N+3}` | `numpy>=1.25.0,<2.4.0` | numpy, pandas |
| `<{N+2}` | `scipy>=1.5.4,<1.17` | scipy, matplotlib |
| `<{N+1}` | `scikit-learn>=1.4.0,<1.8.0` | scikit-learn, joblib |
| Major version cap | `networkx>=3.0,<4` | networkx, tqdm, torch |

Where `N` is the latest released minor version at the time of specification.

**Lite Mode Exclusions:**

When `LITE_MODE` is enabled, certain packages are excluded to reduce installation footprint:

```python
if LITE_MODE:
    DEPENDENT_PACKAGES = {
        package: version 
        for package, version in DEPENDENT_PACKAGES.items() 
        if package not in ["psutil", "Pillow", "timm"]
    }
```

**Sources:** [core/src/autogluon/core/_setup_utils.py:18-42](), [core/src/autogluon/core/_setup_utils.py:39-40]()

---

## Module Dependency Architecture

AutoGluon's modular architecture allows users to install only the components they need. Each module specifies its own dependencies while leveraging shared specifications from `_setup_utils.py`.

```mermaid
graph TB
    subgraph "Foundation Layer"
        COMMON["autogluon.common<br/>Utilities, try_import<br/>No dependencies on<br/>other AG modules"]
    end
    
    subgraph "Core Layer"
        CORE["autogluon.core<br/>AbstractModel, Trainer<br/>Depends on: common"]
        FEATURES["autogluon.features<br/>Feature engineering<br/>Depends on: common"]
    end
    
    subgraph "Application Layer"
        TABULAR["autogluon.tabular<br/>TabularPredictor<br/>Depends on: core, features"]
        TIMESERIES["autogluon.timeseries<br/>TimeSeriesPredictor<br/>Depends on: core, features"]
        MULTIMODAL["autogluon.multimodal<br/>MultiModalPredictor<br/>Depends on: core[raytune],<br/>features, common"]
        EDA["autogluon.eda<br/>Exploratory analysis<br/>Depends on: core"]
    end
    
    subgraph "Meta Package"
        AUTOGLUON["autogluon<br/>All-in-one package<br/>Installs all modules"]
    end
    
    COMMON --> CORE
    COMMON --> FEATURES
    CORE --> TABULAR
    FEATURES --> TABULAR
    CORE --> TIMESERIES
    FEATURES --> TIMESERIES
    CORE --> MULTIMODAL
    FEATURES --> MULTIMODAL
    COMMON --> MULTIMODAL
    CORE --> EDA
    
    TABULAR --> AUTOGLUON
    TIMESERIES --> AUTOGLUON
    MULTIMODAL --> AUTOGLUON
    EDA --> AUTOGLUON
    
    subgraph "Module-Specific Dependencies"
        TABULAR_EXTRAS["extras_require:<br/>lightgbm, catboost, xgboost<br/>fastai, tabm, ray<br/>tabpfn, realmlp, interpret"]
        MULTIMODAL_DEPS["Deep learning stack:<br/>torch, lightning<br/>transformers, timm<br/>torchvision, omegaconf"]
        TIMESERIES_DEPS["Time series stack:<br/>statsforecast, mlforecast<br/>gluonts, chronos"]
    end
    
    TABULAR -.-> TABULAR_EXTRAS
    MULTIMODAL -.-> MULTIMODAL_DEPS
    TIMESERIES -.-> TIMESERIES_DEPS
```

**Inter-Module Dependencies:**

Each application module explicitly depends on specific versions of foundation modules:

```python
# From tabular/setup.py
install_requires = [
    f"{ag.PACKAGE_NAME}.core=={version}",
    f"{ag.PACKAGE_NAME}.features=={version}",
]

# From multimodal/setup.py
install_requires = [
    f"autogluon.core[raytune]=={version}",
    f"autogluon.features=={version}",
    f"autogluon.common=={version}",
]
```

This ensures all modules are version-locked to prevent compatibility issues.

**Sources:** [tabular/setup.py:27-36](), [multimodal/setup.py:22-59](), [core/setup.py:21-46]()

---

## Installation Variants

AutoGluon supports multiple installation modes to accommodate different use cases and resource constraints.

### Full Installation

Installs all AutoGluon modules with their default dependencies:

```bash
pip install autogluon
```

This is equivalent to:
```bash
pip install autogluon.common autogluon.core autogluon.features \
    autogluon.tabular autogluon.multimodal autogluon.timeseries autogluon.eda
```

### Lite Mode Installation

Reduces installation footprint by excluding `psutil`, `Pillow`, and `timm`:

```bash
pip install autogluon-lite
```

Lite mode is controlled by the `AUTOGLUON_PACKAGE_NAME` environment variable during build:

```python
PACKAGE_NAME = os.getenv("AUTOGLUON_PACKAGE_NAME", AUTOGLUON)
LITE_MODE = "lite" in PACKAGE_NAME
```

When `LITE_MODE` is `True`, the excluded packages are removed from `DEPENDENT_PACKAGES`.

**Sources:** [core/src/autogluon/core/_setup_utils.py:8-10](), [core/src/autogluon/core/_setup_utils.py:39-40]()

### Module-Specific Installation

Users can install individual modules with precise control over optional dependencies:

```bash
# Minimal tabular installation
pip install autogluon.tabular

# Tabular with specific models
pip install autogluon.tabular[lightgbm,catboost]

# Tabular with all standard models
pip install autogluon.tabular[all]

# Multimodal with all dependencies
pip install autogluon.multimodal
```

**Tabular Optional Dependencies:**

| Extra | Models/Features | Key Packages |
|-------|----------------|--------------|
| `lightgbm` | LightGBM model | lightgbm>=4.0,<4.7 |
| `catboost` | CatBoost model | catboost>=1.2,<1.3 |
| `xgboost` | XGBoost model | xgboost>=2.0,<3.1 |
| `fastai` | FastAI neural networks | fastai>=2.3.1,<2.9, torch |
| `tabm` | TabM model | torch |
| `realmlp` | RealMLP model | pytabkit>=1.6,<1.7 |
| `tabpfn` | TabPFN v2 model | tabpfn>=2.0.9,<2.2 |
| `tabpfnmix` | TabPFNMix model | torch, huggingface_hub, einops |
| `mitra` | Mitra model | torch, transformers, omegaconf |
| `tabicl` | TabICL model | tabicl>=0.1.3,<0.2 |
| `interpret` | EBM model | interpret-core>=0.7.2,<0.8 |
| `imodels` | Interpretable models | imodels>=1.3.10,<2.1.0 |
| `skl2onnx` | ONNX export | onnx, skl2onnx, onnxruntime |
| `ray` | Parallel training | core[all], ray |
| `all` | Standard model set | lightgbm, catboost, xgboost, fastai, tabm, mitra, ray |
| `tests` | Testing dependencies | All extras including experimental |

**Platform-Specific Logic:**

The setup system handles platform differences automatically:

```python
is_aarch64 = platform.machine() == "aarch64"
is_darwin = sys.platform == "darwin"

if is_darwin or is_aarch64:
    # macOS/ARM: CPU-only ONNX runtime
    extras_require["skl2onnx"] = ["onnxruntime>=1.17.0,<1.20.0"]
else:
    # Other platforms: Include GPU support
    extras_require["skl2onnx"] = [
        "onnxruntime>=1.17.0,<1.20.0",
        "onnxruntime-gpu>=1.17.0,<1.20.0",
    ]
```

**Sources:** [tabular/setup.py:38-160](), [docs/install-modules.md:1-30](), [README.md:25-35]()

---

## Dependency Resolution Process

The setup system applies version ranges consistently across all modules through a centralized resolution mechanism.

```mermaid
graph TB
    subgraph "Module Setup"
        MODULESETUP["Module setup.py<br/>Defines install_requires<br/>with package names only"]
    end
    
    subgraph "Version Range Application"
        GETDEPVERSION["get_dependency_version_ranges()<br/>Maps package names to<br/>versioned specifications"]
        DEPPACKAGES["DEPENDENT_PACKAGES<br/>Package -> version mapping"]
    end
    
    subgraph "Resolution Logic"
        CHECK["Is package in<br/>DEPENDENT_PACKAGES?"]
        USE_SHARED["Use shared version range<br/>from DEPENDENT_PACKAGES"]
        USE_MODULE["Use module-specific<br/>version range"]
    end
    
    subgraph "Output"
        FINALREQS["Final install_requires<br/>with version constraints"]
    end
    
    MODULESETUP --> GETDEPVERSION
    GETDEPVERSION --> CHECK
    DEPPACKAGES --> CHECK
    
    CHECK -->|Yes| USE_SHARED
    CHECK -->|No| USE_MODULE
    
    USE_SHARED --> FINALREQS
    USE_MODULE --> FINALREQS
```

**Implementation:**

```python
def get_dependency_version_ranges(packages: list) -> list:
    return [
        package if package not in DEPENDENT_PACKAGES 
        else DEPENDENT_PACKAGES[package] 
        for package in packages
    ]
```

This function is called in each module's `setup.py`:

```python
# Before version range application
install_requires = [
    "numpy",
    "pandas",
    f"{ag.PACKAGE_NAME}.core=={version}",
]

# After version range application
install_requires = ag.get_dependency_version_ranges(install_requires)
# Result: ["numpy>=1.25.0,<2.4.0", "pandas>=2.0.0,<2.4.0", "autogluon.core==1.4.1"]
```

**Sources:** [core/src/autogluon/core/_setup_utils.py:57-58](), [tabular/setup.py:156](), [multimodal/setup.py:61]()

---

## Setup Metadata Generation

The `default_setup_args()` function generates standard setuptools arguments used by all modules.

**Key Metadata:**

| Field | Value | Notes |
|-------|-------|-------|
| `author` | "AutoGluon Community" | Consistent across modules |
| `url` | github.com/autogluon/autogluon | Repository URL |
| `license` | "Apache-2.0" | Open source license |
| `python_requires` | `">=3.9, <3.13"` | Python 3.9-3.12 support |
| `development_status` | "Production/Stable" or "Beta" | Based on `RELEASE` env var |

**Package Structure:**

```python
setup_args = dict(
    name=name,  # e.g., "autogluon.tabular"
    version=version,
    packages=find_namespace_packages("src", include=["autogluon.*"]),
    package_dir={"": "src"},
    namespace_packages=[AUTOGLUON],
)
```

All AutoGluon packages use namespace packaging, allowing sub-modules to be installed independently while appearing under the `autogluon` namespace.

**Classifiers:**

The setup includes extensive PyPI classifiers for discoverability:

- **Development Status:** "5 - Production/Stable" (for releases) or "4 - Beta" (for nightlies)
- **Intended Audience:** Education, Developers, Science/Research, Customer Service, Financial, Healthcare, Telecommunications
- **Programming Language:** Python 3.9, 3.10, 3.11, 3.12
- **Operating System:** MacOS, Windows, POSIX, Unix
- **Topic:** Software Development, AI, Information Analysis, Image Recognition

**Sources:** [core/src/autogluon/core/_setup_utils.py:99-160]()

---

## Try-Import System

AutoGluon uses a lazy import system to provide helpful error messages for optional dependencies without forcing their installation.

```mermaid
graph TB
    subgraph "Import Attempts"
        USER["User code calls<br/>try_import_lightgbm()"]
    end
    
    subgraph "Try Import Functions"
        TRYIMPORT["try_import_* functions<br/>in common/utils/try_import.py"]
        VERSION_CHECK["Version validation<br/>Using packaging.version"]
    end
    
    subgraph "Outcomes"
        SUCCESS["Import successful<br/>Return module"]
        FAIL_MISSING["ImportError with<br/>installation instructions"]
        FAIL_VERSION["ValueError with<br/>version mismatch details"]
    end
    
    USER --> TRYIMPORT
    TRYIMPORT --> VERSION_CHECK
    VERSION_CHECK --> SUCCESS
    VERSION_CHECK --> FAIL_MISSING
    VERSION_CHECK --> FAIL_VERSION
    
    FAIL_MISSING -.->|Suggests| INSTALLCMD["pip install autogluon.tabular[lightgbm]"]
```

**Example Functions:**

```python
def try_import_lightgbm():
    try:
        import lightgbm
    except ImportError as e:
        raise ImportError(
            "`import lightgbm` failed. "
            f"A quick tip is to install via `pip install autogluon.tabular[lightgbm]=={__version__}`."
        )
```

**Version Validation:**

Some imports include version checks:

```python
def try_import_catboost():
    try:
        import catboost
        from packaging import version
        
        catboost_version = version.parse(catboost.__version__)
        min_version = "1.2"
        assert catboost_version >= version.parse(min_version), (
            f'Currently, we support "catboost>={min_version}". '
            f'Installed version: "catboost=={catboost.__version__}".'
        )
    except ImportError as e:
        raise ImportError(
            "`import catboost` failed. "
            f"A quick tip is to install via `pip install autogluon.tabular[catboost]=={__version__}`."
        ) from e
```

**Sources:** [common/src/autogluon/common/utils/try_import.py:1-205]()

---

## Python Version Support

AutoGluon maintains a clear Python version support policy defined centrally:

```python
PYTHON_REQUIRES = ">=3.9, <3.13"
```

**Supported Versions:**
- Python 3.9 ✓
- Python 3.10 ✓
- Python 3.11 ✓
- Python 3.12 ✓

**Platform Support:**
- Linux ✓
- macOS ✓
- Windows ✓

The setup system declares this constraint in package metadata:

```python
classifiers=[
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.9",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
]
```

**Special Cases:**

Some dependencies have platform-specific constraints:

```python
# Windows-specific constraint for fastai on Python 3.9
"blis>=0.7.0,<1.2.1;platform_system=='Windows' and python_version=='3.9'"

# Linux-only TensorRT for Python < 3.11
"tensorrt>=8.6.0,<10.9.1;platform_system=='Linux' and python_version<'3.11'"
```

**Sources:** [core/src/autogluon/core/_setup_utils.py:14](), [core/src/autogluon/core/_setup_utils.py:143-147](), [README.md:27]()

---

## Build and Release Process

### Local Development Installation

For local development, modules can be installed in editable mode:

```bash
# Install single module from source
cd autogluon
pip install -e tabular/

# Install with optional dependencies
pip install -e tabular/[lightgbm,catboost]

# Install all modules
pip install -e common/ -e core/ -e features/ -e tabular/ -e multimodal/ -e timeseries/
```

**Sources:** [docs/install-modules.md:24-26]()

### Version File Generation

During the build process, each module generates a `version.py` file:

```python
ag.create_version_file(version=version, submodule=submodule)
```

This creates files like:

```python
"""This is the autogluon version file."""

__version__ = "1.4.1"
__lite__ = False
```

**Location Pattern:**
- `{module}/src/autogluon/{module}/version.py`
- Examples: `tabular/src/autogluon/tabular/version.py`, `core/src/autogluon/core/version.py`

**Sources:** [core/src/autogluon/core/_setup_utils.py:87-96](), [tabular/setup.py:163]()

### Release vs. Nightly Builds

The build system distinguishes between stable releases and nightly builds:

**Stable Release:**
```bash
RELEASE=1 python setup.py sdist bdist_wheel
# Version: 1.4.1
# Development Status: "5 - Production/Stable"
```

**Nightly Build:**
```bash
python setup.py sdist bdist_wheel
# Version: 1.4.1b20250115
# Development Status: "4 - Beta"
```

The `RELEASE` environment variable controls:
1. Version suffix generation
2. Development status classifier
3. Creation of `VERSION.minor` file

**Sources:** [core/src/autogluon/core/_setup_utils.py:61-84](), [core/src/autogluon/core/_setup_utils.py:107-110]()

---

## Security and Dependency Updates

AutoGluon maintains dependencies with security in mind:

**Automated Security Scanning:**
- Dependabot: Monitors dependency vulnerabilities
- Snyk: Container and dependency scanning
- CodeGuru: Code analysis for security issues

**Supported Versions:**

| Version | Supported |
|---------|-----------|
| 1.4.0 | ✓ |
| < 1.4.0 | ✗ |

**Vulnerability Reporting:**

Security issues should be reported to `autogluon-security@amazon.com`, which links directly to the AutoGluon security maintenance team.

**Hotfix Releases:**

Critical security issues trigger immediate hotfix releases with minimal version increments (e.g., 0.4.2 → 0.4.3, 0.5.1 → 0.5.2).

**Sources:** [SECURITY.md:1-22](), [docs/whats_new/v0.4.3.md:1-10](), [docs/whats_new/v0.5.2.md:1-10]()

---

## Documentation Build System

The documentation system requires its own set of dependencies managed separately from the main package:

```
ipykernel<7.0.0
furo
myst_nb
sphinx
sphinx-copybutton
sphinx-design
sphinx-inline-tabs
sphinx-togglebutton
sphinxext-opengraph
sphinxcontrib-googleanalytics
```

**Documentation Configuration:**

The Sphinx configuration specifies version and release information:

```python
project = "AutoGluon"
release = "1.4.1"
copyright = "2025, All authors. Licensed under Apache 2.0."
```

**Available Documentation Versions:**

AutoGluon maintains documentation for multiple versions:
- **dev**: Version 1.4.1 (development)
- **stable**: Version 1.4.0 (latest stable)
- Historical versions: 1.3.1, 1.3.0, 1.2.0, 1.1.1, 1.1.0, 1.0.0, etc.

Each version is hosted at `https://auto.gluon.ai/{version}/index.html`.

**Sources:** [docs/conf.py:1-115](), [docs/requirements_doc.txt:1-10](), [docs/versions.rst:1-31]()

---

# Page: Package Architecture

# Package Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [VERSION](VERSION)
- [autogluon/setup.py](autogluon/setup.py)
- [common/src/autogluon/common/utils/try_import.py](common/src/autogluon/common/utils/try_import.py)
- [core/setup.py](core/setup.py)
- [core/src/autogluon/core/_setup_utils.py](core/src/autogluon/core/_setup_utils.py)
- [docs/_static/autogluon-logo.jpg](docs/_static/autogluon-logo.jpg)
- [docs/conf.py](docs/conf.py)
- [docs/requirements_doc.txt](docs/requirements_doc.txt)
- [docs/versions.rst](docs/versions.rst)
- [docs/whats_new/v0.4.3.md](docs/whats_new/v0.4.3.md)
- [docs/whats_new/v0.5.2.md](docs/whats_new/v0.5.2.md)
- [features/setup.py](features/setup.py)
- [multimodal/setup.py](multimodal/setup.py)
- [pyproject.toml](pyproject.toml)
- [tabular/setup.py](tabular/setup.py)

</details>



This document explains AutoGluon's modular package structure, including the six main submodules (`common`, `core`, `features`, `tabular`, `timeseries`, `multimodal`), their dependencies, and how they relate to each other. For information about installation methods and environment setup, see [Installation and Setup](#1.1). For details about the shared abstractions used across modules, see [Core Infrastructure](#2).

## Namespace Package Structure

AutoGluon is organized as a Python namespace package with the root namespace `autogluon`. Each submodule exists as an independent package that can be installed separately or as part of the complete AutoGluon distribution.

### Directory Layout

```mermaid
graph TB
    Root["autogluon/ (repository root)"]
    Common["common/"]
    Core["core/"]
    Features["features/"]
    Tabular["tabular/"]
    Timeseries["timeseries/"]
    Multimodal["multimodal/"]
    Meta["autogluon/"]
    
    Root --> Common
    Root --> Core
    Root --> Features
    Root --> Tabular
    Root --> Timeseries
    Root --> Multimodal
    Root --> Meta
    
    Common --> CommonSrc["src/autogluon/common/"]
    Core --> CoreSrc["src/autogluon/core/"]
    Features --> FeaturesSrc["src/autogluon/features/"]
    Tabular --> TabularSrc["src/autogluon/tabular/"]
    Timeseries --> TimeseriesSrc["src/autogluon/timeseries/"]
    Multimodal --> MultimodalSrc["src/autogluon/multimodal/"]
    Meta --> MetaSrc["src/autogluon/"]
```

Each submodule follows the same structure:
- `setup.py` - Package definition and dependencies
- `src/autogluon/<submodule>/` - Source code under the `autogluon` namespace

**Sources:** [core/src/autogluon/core/_setup_utils.py:128-130](), [tabular/setup.py:1-159](), [multimodal/setup.py:1-98]()

## Core Submodules

AutoGluon consists of six core submodules plus a meta-package that ties them together:

| Submodule | Package Name | Purpose |
|-----------|--------------|---------|
| `common` | `autogluon.common` | Shared utility functions, base classes, and import helpers |
| `core` | `autogluon.core` | Abstract model interfaces, training orchestration, ensemble methods |
| `features` | `autogluon.features` | Feature engineering and preprocessing utilities |
| `tabular` | `autogluon.tabular` | TabularPredictor API and tabular ML models |
| `timeseries` | `autogluon.timeseries` | TimeSeriesPredictor API and forecasting models |
| `multimodal` | `autogluon.multimodal` | MultiModalPredictor API for image, text, and multimodal data |
| `autogluon` | `autogluon` | Meta-package that installs all submodules together |

### autogluon.common

The `common` submodule provides foundational utilities used across all other modules:
- Version information ([common/src/autogluon/common/version.py]())
- Optional dependency management via `try_import_*` functions
- Shared configuration and constants

**Key Features:**
- **Try Import Pattern**: Functions like `try_import_catboost()`, `try_import_lightgbm()`, `try_import_torch()` handle optional dependencies gracefully, providing helpful error messages when packages are missing [common/src/autogluon/common/utils/try_import.py:67-120]()
- **Version Management**: Centralized version checking for dependencies with compatible version ranges

**Sources:** [common/src/autogluon/common/utils/try_import.py:1-205](), [core/src/autogluon/core/_setup_utils.py:7-8]()

### autogluon.core

The `core` submodule defines the fundamental abstractions and training infrastructure:
- `AbstractModel` interface for all ML models
- `AbstractTrainer` for training orchestration  
- `BaggedEnsembleModel` for k-fold cross-validation and stacking
- Resource management (memory estimation, time limits)
- Hyperparameter configuration system

This is the most critical infrastructure component, as all three predictor types (Tabular, TimeSeries, MultiModal) build upon these abstractions.

**Sources:** [core/setup.py:20-48](), [README.md:22]()

### autogluon.features

The `features` submodule handles feature engineering:
- Feature generators for automatic feature extraction
- Feature metadata tracking
- Type inference (categorical, numerical, text, datetime)
- Feature preprocessing pipelines

**Dependencies**: `autogluon.common` [features/setup.py:30]()

**Sources:** [features/setup.py:23-40]()

### autogluon.tabular

The `tabular` submodule provides AutoML for structured data:
- `TabularPredictor` high-level API
- Model implementations (LightGBM, CatBoost, XGBoost, Neural Networks, etc.)
- Multi-layer stacking and bagging
- Advanced models via optional extras (FastAI, TabPFN, RealMLP, etc.)

**Dependencies**: `autogluon.core`, `autogluon.features` [tabular/setup.py:35-36]()

**Sources:** [tabular/setup.py:27-149](), [README.md:42-45]()

### autogluon.timeseries

The `timeseries` submodule provides probabilistic forecasting:
- `TimeSeriesPredictor` high-level API
- `TimeSeriesDataFrame` specialized data structure
- Statistical models (ARIMA, ETS, Theta)
- Deep learning models (DeepAR, PatchTST, TFT)
- Foundation models (Chronos)
- Tabular-based forecasting (MLForecast integration)

**Dependencies**: `autogluon.core`, `autogluon.features`, `autogluon.common`

**Sources:** [README.md:50]()

### autogluon.multimodal

The `multimodal` submodule handles image, text, and multimodal learning:
- `MultiModalPredictor` high-level API
- Integration with TIMM, Hugging Face Transformers, MMDetection
- PEFT strategies (LoRA, IA3, BitFit)
- Support for classification, regression, object detection, NER, matching, segmentation

**Dependencies**: `autogluon.core[raytune]`, `autogluon.features`, `autogluon.common` [multimodal/setup.py:49-51]()

**Sources:** [multimodal/setup.py:24-62](), [README.md:51]()

## Dependency Graph

```mermaid
graph TB
    subgraph "Meta-Package"
        AutoGluon["autogluon<br/>(meta-package)"]
    end
    
    subgraph "User-Facing APIs"
        Tabular["autogluon.tabular"]
        Timeseries["autogluon.timeseries"]
        Multimodal["autogluon.multimodal"]
    end
    
    subgraph "Infrastructure Layer"
        Core["autogluon.core<br/>(AbstractModel, Trainers,<br/>Ensembles)"]
        Features["autogluon.features<br/>(Feature Engineering)"]
    end
    
    subgraph "Foundation Layer"
        Common["autogluon.common<br/>(Utilities, Try Import)"]
    end
    
    AutoGluon --> Tabular
    AutoGluon --> Timeseries
    AutoGluon --> Multimodal
    
    Tabular --> Core
    Tabular --> Features
    
    Timeseries --> Core
    Timeseries --> Features
    
    Multimodal --> Core
    Multimodal --> Features
    Multimodal --> Common
    
    Core --> Common
    Core --> Features
    
    Features --> Common
```

**Dependency Hierarchy:**

1. **Foundation Layer**: `autogluon.common` has no AutoGluon dependencies
2. **Infrastructure Layer**: 
   - `autogluon.features` depends on `common`
   - `autogluon.core` depends on `common` and `features`
3. **User-Facing APIs**: All three predictors depend on `core` and `features`
   - `autogluon.multimodal` has an additional dependency on `common` for its utilities
4. **Meta-Package**: `autogluon` depends on all submodules

**Sources:** [tabular/setup.py:35-36](), [multimodal/setup.py:49-51](), [core/setup.py:33-34](), [features/setup.py:30](), [autogluon/setup.py:22-32]()

## Shared Setup Utilities

All submodules share common setup logic through `_setup_utils.py`, which provides:

### Version Management

```mermaid
graph LR
    VERSION["VERSION file<br/>(1.5.1)"]
    SetupUtils["_setup_utils.py"]
    LoadVersion["load_version_file()"]
    UpdateVersion["update_version()"]
    CreateVersion["create_version_file()"]
    VersionPy["version.py<br/>(in each submodule)"]
    
    VERSION --> LoadVersion
    LoadVersion --> SetupUtils
    SetupUtils --> UpdateVersion
    UpdateVersion --> CreateVersion
    CreateVersion --> VersionPy
    
    RELEASE{{"RELEASE env var"}}
    VersionMinor["VERSION.minor file<br/>(date stamp)"]
    
    RELEASE -.-> UpdateVersion
    VersionMinor -.-> UpdateVersion
```

**Version Resolution Logic:**
- Base version read from [VERSION:1]() file (e.g., `1.5.1`)
- **Release Mode** (`RELEASE=1`): Uses base version as-is for stable PyPI releases [core/src/autogluon/core/_setup_utils.py:74]()
- **Development Mode** (default): Appends date suffix (e.g., `1.5.1b20250115`) for nightly builds [core/src/autogluon/core/_setup_utils.py:75-84]()
- All submodules are pinned to the exact same version using `f"{ag.PACKAGE_NAME}.core=={version}"` [tabular/setup.py:35]()

**Sources:** [core/src/autogluon/core/_setup_utils.py:57-103](), [VERSION:1](), [tabular/setup.py:24-25]()

### Dependency Management

The `DEPENDENT_PACKAGES` dictionary defines version ranges for commonly used packages across multiple submodules:

```python
DEPENDENT_PACKAGES = {
    "numpy": ">=1.25.0,<2.4.0",
    "pandas": ">=2.0.0,<2.4.0",
    "scikit-learn": ">=1.4.0,<1.8.0",
    "torch": ">=2.6,<2.10",
    "transformers[sentencepiece]": ">=4.51.0,<4.58",
    # ... more packages
}
```

**Key Functions:**
- `get_dependency_version_ranges()`: Resolves package names to their version-constrained equivalents [core/src/autogluon/core/_setup_utils.py:63-64]()
- Version ranges follow patterns like `<{N+1}` (minor version cap) or `<{N+3}` (more lenient cap) based on stability

**Sources:** [core/src/autogluon/core/_setup_utils.py:18-48](), [tabular/setup.py:148-149]()

### LITE_MODE Configuration

AutoGluon supports a "lite" installation mode that excludes heavy dependencies:

```mermaid
graph TB
    PackageName["AUTOGLUON_PACKAGE_NAME<br/>environment variable"]
    LiteCheck{"Contains 'lite'?"}
    LiteMode["LITE_MODE = True"]
    FullMode["LITE_MODE = False"]
    
    PackageName --> LiteCheck
    LiteCheck -->|Yes| LiteMode
    LiteCheck -->|No| FullMode
    
    LiteMode --> RemoveDeps["Remove: psutil, Pillow, timm<br/>from DEPENDENT_PACKAGES"]
    LiteMode --> LiteInstall["Install only: common, core,<br/>features, tabular<br/>(skip multimodal, timeseries)"]
    
    FullMode --> FullInstall["Install all submodules"]
```

**Usage:**
- Set `AUTOGLUON_PACKAGE_NAME=autogluon-lite` to enable lite mode [core/src/autogluon/core/_setup_utils.py:8-10]()
- Removes packages like `psutil`, `Pillow`, and `timm` from dependencies [core/src/autogluon/core/_setup_utils.py:42-46]()
- Meta-package installs only `common`, `core`, `features`, and `tabular` [autogluon/setup.py:28-32]()
- Lite mode flag is written to each submodule's `version.py` [core/src/autogluon/core/_setup_utils.py:102]()

**Sources:** [core/src/autogluon/core/_setup_utils.py:8-10,41-46](), [autogluon/setup.py:28-32]()

### Python Version Requirement

All submodules enforce the same Python version constraint:

```python
PYTHON_REQUIRES = ">=3.10, <3.14"
```

Supported versions: Python 3.10, 3.11, 3.12, 3.13 [core/src/autogluon/core/_setup_utils.py:14](), [README.md:10,27]()

**Sources:** [core/src/autogluon/core/_setup_utils.py:14](), [README.md:27]()

## Installation Modes

### Individual Submodule Installation

Each submodule can be installed independently:

```bash
pip install autogluon.common
pip install autogluon.core
pip install autogluon.features
pip install autogluon.tabular
pip install autogluon.timeseries
pip install autogluon.multimodal
```

This allows users to install only the components they need, minimizing dependency footprint.

### Meta-Package Installation

The `autogluon` meta-package installs all submodules together:

```bash
pip install autogluon
```

**Full Mode Dependencies:**
```python
install_requires = [
    f'autogluon.core[all]=={version}',
    f'autogluon.features=={version}',
    f'autogluon.tabular[all]=={version}',
    f'autogluon.multimodal=={version}',
    f'autogluon.timeseries[all]=={version}',
]
```

**Lite Mode Dependencies:**
```python
install_requires = [
    f'{ag.PACKAGE_NAME}.core=={version}',
    f'{ag.PACKAGE_NAME}.features=={version}',
    f'{ag.PACKAGE_NAME}.tabular=={version}',
]
```

**Sources:** [autogluon/setup.py:22-32](), [README.md:32]()

### Optional Dependencies (Extras)

Submodules define optional dependency groups via `extras_require`:

**Tabular Extras:**
```python
extras_require = {
    "lightgbm": ["lightgbm>=4.0,<4.7"],
    "catboost": ["catboost>=1.2,<1.3"],
    "xgboost": ["xgboost>=2.0,<3.2"],
    "fastai": ["spacy<3.9", "torch", "fastai>=2.3.1,<2.8.6"],
    "tabpfn": ["tabpfn>=6.2.0,<6.2.1"],
    "ray": [f"{ag.PACKAGE_NAME}.core[all]=={version}"],
    "all": [...],  # Includes lightgbm, catboost, xgboost, fastai, ray
}
```

**Installation with extras:**
```bash
pip install autogluon.tabular[lightgbm,catboost]
pip install autogluon.tabular[all]
```

**Core Extras:**
```python
extras_require = {
    "ray": ["ray[default]>=2.43.0,<2.54"],
    "raytune": ["ray[default,tune]>=2.43.0,<2.54", "hyperopt>=0.2.7,<0.2.8"],
}
```

**Sources:** [tabular/setup.py:39-121](), [core/setup.py:51-83]()

## Optional Dependency Loading Pattern

AutoGluon uses a lazy import pattern to handle optional dependencies gracefully:

```mermaid
graph TB
    UserCode["User Code:<br/>predictor.fit()"]
    ModelInit["Model.__init__()"]
    TryImport["try_import_lightgbm()"]
    
    ImportCheck{{"import lightgbm"}}
    Success["Use lightgbm"]
    ErrorMsg["Raise ImportError with<br/>helpful install message"]
    
    UserCode --> ModelInit
    ModelInit --> TryImport
    TryImport --> ImportCheck
    ImportCheck -->|Success| Success
    ImportCheck -->|ImportError| ErrorMsg
    
    ErrorMsg -.-> InstallCmd["Suggests:<br/>pip install autogluon.tabular[lightgbm]==1.5.1"]
```

**Example try_import function:**
```python
def try_import_lightgbm():
    try:
        import lightgbm
    except ImportError as e:
        raise ImportError(
            "`import lightgbm` failed. "
            f"A quick tip is to install via `pip install autogluon.tabular[lightgbm]=={__version__}`."
        )
```

**Key Features:**
- Models are only imported when actually used
- Clear error messages guide users to install missing dependencies
- Version constraints are checked for compatibility [common/src/autogluon/common/utils/try_import.py:67-120]()
- Environment variable `AG_LOOSE_RAY_VERSION` allows bypassing strict Ray version checks [common/src/autogluon/common/utils/try_import.py:44]()

**Sources:** [common/src/autogluon/common/utils/try_import.py:90-103](), [common/src/autogluon/common/utils/try_import.py:34-64]()

## Package Distribution

### PyPI Publishing

AutoGluon packages are published to PyPI through GitHub Actions:

**Stable Releases:**
- Triggered by GitHub release tags
- Uses `RELEASE=1` environment variable [core/src/autogluon/core/_setup_utils.py:74]()
- Version from VERSION file (e.g., `1.5.1`)
- Development status: "5 - Production/Stable" [core/src/autogluon/core/_setup_utils.py:114]()

**Nightly Releases:**
- Default build mode (no `RELEASE` variable)
- Appends date suffix via `VERSION.minor` file [core/src/autogluon/core/_setup_utils.py:87-89]()
- Development status: "4 - Beta" [core/src/autogluon/core/_setup_utils.py:116]()
- Published to PyPI with pre-release version numbers

**Package Metadata:**
All packages share common metadata defined in `default_setup_args()`:
- Author: "AutoGluon Community"
- License: "Apache-2.0"
- URL: https://github.com/autogluon/autogluon
- Classifiers for Python versions, operating systems, and topics [core/src/autogluon/core/_setup_utils.py:117-158]()

**Sources:** [core/src/autogluon/core/_setup_utils.py:67-90,105-166](), [docs/versions.rst:1-31]()

## Namespace Package Implementation

AutoGluon uses `find_namespace_packages` to implement PEP 420 namespace packages:

```python
packages=find_namespace_packages("src", include=["autogluon.*"]),
package_dir={"": "src"},
namespace_packages=[AUTOGLUON],
```

**Directory Structure Per Submodule:**
```
tabular/
├── setup.py
└── src/
    └── autogluon/
        └── tabular/
            ├── __init__.py
            ├── predictor/
            ├── models/
            └── trainer/
```

This structure ensures:
- All submodules coexist under the `autogluon` namespace
- Each can be imported as `from autogluon.tabular import ...`
- Submodules can be installed independently without conflicts
- The namespace is automatically merged by Python's import system

**Sources:** [core/src/autogluon/core/_setup_utils.py:128-130](), [tabular/setup.py:1-19]()

---

# Page: Core Infrastructure

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/autogluon/core/models/abstract/abstract_model.py](core/src/autogluon/core/models/abstract/abstract_model.py)
- [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py](core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py)
- [core/src/autogluon/core/trainer/abstract_trainer.py](core/src/autogluon/core/trainer/abstract_trainer.py)
- [core/src/autogluon/core/utils/utils.py](core/src/autogluon/core/utils/utils.py)
- [tabular/src/autogluon/tabular/learner/abstract_learner.py](tabular/src/autogluon/tabular/learner/abstract_learner.py)
- [tabular/src/autogluon/tabular/learner/default_learner.py](tabular/src/autogluon/tabular/learner/default_learner.py)
- [tabular/src/autogluon/tabular/models/catboost/catboost_model.py](tabular/src/autogluon/tabular/models/catboost/catboost_model.py)
- [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py](tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py)
- [tabular/src/autogluon/tabular/models/knn/knn_model.py](tabular/src/autogluon/tabular/models/knn/knn_model.py)
- [tabular/src/autogluon/tabular/models/lgb/lgb_model.py](tabular/src/autogluon/tabular/models/lgb/lgb_model.py)
- [tabular/src/autogluon/tabular/models/lr/lr_model.py](tabular/src/autogluon/tabular/models/lr/lr_model.py)
- [tabular/src/autogluon/tabular/models/rf/rf_model.py](tabular/src/autogluon/tabular/models/rf/rf_model.py)
- [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py](tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py)
- [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py](tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py)
- [tabular/src/autogluon/tabular/predictor/predictor.py](tabular/src/autogluon/tabular/predictor/predictor.py)
- [tabular/src/autogluon/tabular/trainer/abstract_trainer.py](tabular/src/autogluon/tabular/trainer/abstract_trainer.py)
- [tabular/src/autogluon/tabular/trainer/auto_trainer.py](tabular/src/autogluon/tabular/trainer/auto_trainer.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets.py](tabular/src/autogluon/tabular/trainer/model_presets/presets.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py](tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py)
- [tabular/tests/unittests/test_tabular.py](tabular/tests/unittests/test_tabular.py)

</details>



## Purpose and Scope

This page introduces AutoGluon's core infrastructure—the shared abstractions and utilities that underpin all three predictor types (Tabular, TimeSeries, MultiModal). At the heart of this infrastructure is `AbstractModel`, a universal interface that enables polymorphic handling of all model types across the framework.

**What This Page Covers:**
- High-level architecture of the model system and trainer abstraction
- How core components support all three predictor types
- Overview of the class hierarchy and key abstractions
- Model lifecycle from initialization through persistence

**Detailed Documentation:**
- For comprehensive documentation of model interfaces and lifecycle, see [Model Interface and Abstraction](#2.1)
- For resource management, configuration systems, and hyperparameter handling, see [Resource Management and Configuration](#2.2)  
- For ensemble model architectures, bagging, and stacking details, see [Ensemble Methods](#2.3)

## Class Hierarchy and Abstractions

The model system is built on a layered abstraction hierarchy that provides increasing specialization from generic interfaces to concrete implementations:

### Abstract Base Classes

```mermaid
graph TB
    subgraph "Core Abstractions"
        Taggable["Taggable<br/>Tag system for capabilities"]
        Tunable["Tunable<br/>HPO interface"]
        ModelBase["ModelBase<br/>Basic model contract"]
    end
    
    subgraph "Universal Interface"
        AbstractModel["AbstractModel<br/>fit/predict/save/load<br/>preprocessing/scoring"]
    end
    
    subgraph "Specializations"
        AbstractNNModel["AbstractNeuralNetworkModel<br/>Neural network specifics"]
    end
    
    subgraph "Ensemble Meta-Models"
        BaggedModel["BaggedEnsembleModel<br/>K-fold bagging wrapper"]
        StackerModel["StackerEnsembleModel<br/>Multi-layer stacking"]
        WeightedModel["WeightedEnsembleModel<br/>Greedy selection"]
    end
    
    subgraph "Concrete Base Models"
        LGB["LGBModel"]
        XGB["XGBoostModel"]
        CAT["CatBoostModel"]
        RF["RFModel"]
        NN_FASTAI["NNFastAiTabularModel"]
        NN_TORCH["TabularNeuralNetTorchModel"]
        KNN["KNNModel"]
        LR["LinearModel"]
    end
    
    Taggable --> ModelBase
    Tunable --> AbstractModel
    ModelBase --> AbstractModel
    AbstractModel --> AbstractNNModel
    AbstractModel --> BaggedModel
    AbstractModel --> StackerModel
    AbstractModel --> WeightedModel
    AbstractModel --> LGB
    AbstractModel --> XGB
    AbstractModel --> CAT
    AbstractModel --> RF
    AbstractNNModel --> NN_FASTAI
    AbstractNNModel --> NN_TORCH
    AbstractModel --> KNN
    AbstractModel --> LR
    
    BaggedModel -.->|"wraps any"| AbstractModel
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:57-170]()

### Taggable Abstraction

The `Taggable` class provides a tag system that allows models to declare their capabilities and constraints. Tags are key-value pairs used to identify model functionality.

```mermaid
graph LR
    Taggable["Taggable"]
    ClassTags["_class_tags()<br/>Fixed class-level tags"]
    InstanceTags["_more_tags()<br/>Instance-level tags"]
    GetTags["_get_tags()<br/>Merged tag dictionary"]
    
    Taggable --> ClassTags
    Taggable --> InstanceTags
    Taggable --> GetTags
    
    ClassTags --> Examples1["can_estimate_memory_usage_static<br/>supports_learning_curves"]
    InstanceTags --> Examples2["valid_oof<br/>can_refit_full"]
```

**Key Tags:**
- `can_estimate_memory_usage_static`: Model can estimate memory before fitting
- `valid_oof`: Model can produce out-of-fold predictions
- `can_refit_full`: Model can be refit on full data without validation
- `supports_learning_curves`: Model supports learning curve generation

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:57-99]()

### Tunable Abstraction

The `Tunable` class provides the interface for hyperparameter optimization. All models that support HPO implement these methods:

| Method | Purpose |
|--------|---------|
| `estimate_memory_usage()` | Return estimated memory usage in bytes |
| `get_minimum_resources()` | Return minimum CPU/GPU requirements |
| `get_params()` | Return clean copy of constructor parameters |
| `hyperparameter_tune()` | Execute hyperparameter optimization |

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:103-130]()

### ModelBase Contract

The `ModelBase` abstract class defines the core contract that all models must implement:

```python
# Required attributes
self.name: str           # Model identifier
self.path: str           # Model artifact directory

# Required methods
fit()                    # Train the model
predict()                # Generate predictions
save()                   # Persist model to disk
load()                   # Restore model from disk
rename()                 # Update model name and path
get_info()              # Return model metadata
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:132-167]()

## AbstractModel: The Universal Interface

The `AbstractModel` class extends `ModelBase` and `Tunable` to provide a comprehensive model interface used across all AutoGluon modules. Every model in the framework inherits from this class.

### Key Attributes

```mermaid
graph TB
    subgraph "Problem Specification"
        problem_type["problem_type<br/>binary/multiclass/regression/quantile"]
        num_classes["num_classes<br/>Number of classes"]
        eval_metric["eval_metric<br/>Primary evaluation metric"]
        stopping_metric["stopping_metric<br/>Early stopping metric"]
    end
    
    subgraph "Feature Management"
        features["features<br/>External feature list"]
        feature_metadata["feature_metadata<br/>FeatureMetadata object"]
        features_internal["_features_internal<br/>Internal feature list"]
        feature_metadata_int["_feature_metadata<br/>Internal metadata"]
    end
    
    subgraph "Model State"
        model["model<br/>Fitted model object"]
        params["params<br/>Hyperparameters"]
        params_aux["params_aux<br/>Auxiliary params"]
        params_trained["params_trained<br/>Post-fit params"]
    end
    
    subgraph "Timing and Scoring"
        fit_time["fit_time<br/>Training seconds"]
        predict_time["predict_time<br/>Inference seconds"]
        val_score["val_score<br/>Validation score"]
    end
    
    subgraph "Resource Usage"
        fit_num_cpus["fit_num_cpus<br/>CPUs used"]
        fit_num_gpus["fit_num_gpus<br/>GPUs used"]
    end
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:219-286]()

### Core Methods

The universal interface provides these polymorphic methods that work identically across all model types:

```mermaid
graph TB
    subgraph "Training"
        fit["fit(X, y, **kwargs)<br/>Train model"]
        initialize["initialize(**kwargs)<br/>Setup before training"]
        preprocess["preprocess(X, **kwargs)<br/>Data transformation"]
    end
    
    subgraph "Inference"
        predict["predict(X, **kwargs)<br/>Class/value predictions"]
        predict_proba["predict_proba(X, **kwargs)<br/>Probability predictions"]
        score["score(X, y, **kwargs)<br/>Evaluate performance"]
    end
    
    subgraph "Persistence"
        save["save(path=None)<br/>Serialize to disk"]
        load["load(path)<br/>Deserialize from disk"]
    end
    
    subgraph "Introspection"
        get_info["get_info()<br/>Model metadata"]
        get_params["get_params()<br/>Hyperparameters"]
        get_memory_size["get_memory_size()<br/>RAM usage"]
    end
    
    subgraph "Special Methods"
        compute_feature_importance["compute_feature_importance()<br/>Feature rankings"]
        hyperparameter_tune["hyperparameter_tune()<br/>HPO execution"]
        convert_to_template["convert_to_template()<br/>Unfitted copy"]
    end
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:152-157](), [core/src/autogluon/core/models/abstract/abstract_model.py:1000-1300]()

### Model Registration System

Models declare their identity through class attributes that are used for automatic registration:

```python
class LGBModel(AbstractModel):
    ag_key = "GBM"                      # Unique identifier
    ag_name = "LightGBM"                # Display name
    ag_priority = 90                    # Training priority (higher = earlier)
    ag_priority_by_problem_type = {     # Problem-specific priorities
        SOFTCLASS: 100
    }
```

These attributes allow the framework to automatically discover and configure models without explicit registration code.

**Sources:** [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:43-48](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:32-34](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:36-41]()

## Model Lifecycle

### Initialization Phase

```mermaid
sequenceDiagram
    participant User
    participant Model as "AbstractModel Instance"
    participant Init as "initialize()"
    participant Preprocess as "_preprocess_set_features()"
    
    User->>Model: Create model instance
    Note over Model: Not yet initialized<br/>_is_initialized = False
    
    User->>Model: fit(X, y, **kwargs)
    Model->>Init: initialize(X, y, **kwargs)
    
    Init->>Init: _infer_problem_type(y)
    Init->>Init: _infer_num_classes(y)
    Init->>Init: _init_params_aux()
    Init->>Init: _init_params()
    Init->>Init: init_random_seed()
    
    Init->>Preprocess: _preprocess_set_features(X)
    Preprocess->>Preprocess: Infer feature_metadata
    Preprocess->>Preprocess: Filter valid features
    Preprocess->>Preprocess: Drop unique value features
    
    Note over Model: _is_initialized = True
```

**Key Steps:**

1. **Problem Type Inference**: Automatically determines if task is binary, multiclass, regression, or quantile based on target labels
2. **Parameter Initialization**: Sets default hyperparameters and merges with user-specified values
3. **Feature Discovery**: Analyzes input data to identify feature types and valid features
4. **Random Seed Setup**: Ensures reproducibility across training runs

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:698-740](), [core/src/autogluon/core/models/abstract/abstract_model.py:590-652]()

### Training Phase

```mermaid
graph TB
    subgraph "Public Interface"
        fit["fit(X, y, X_val, y_val, **kwargs)"]
    end
    
    subgraph "Preprocessing Pipeline"
        validate["validate_fit_args()<br/>Check inputs"]
        preprocess_args["_preprocess_fit_args()<br/>Adjust time limits"]
        validate_memory["_validate_fit_memory_usage()<br/>Check OOM risk"]
        preprocess_data["preprocess(X)<br/>Transform features"]
    end
    
    subgraph "Model Training"
        fit_internal["_fit(X, y, **kwargs)<br/>Model-specific training"]
    end
    
    subgraph "Post-Fit Actions"
        compile["_compile(compiler)<br/>Optional optimization"]
        calc_predict_time["Calculate predict_1_time<br/>Inference benchmarking"]
        save_model["save()<br/>Persist artifacts"]
    end
    
    fit --> validate
    validate --> preprocess_args
    preprocess_args --> validate_memory
    validate_memory --> preprocess_data
    preprocess_data --> fit_internal
    fit_internal --> compile
    compile --> calc_predict_time
    calc_predict_time --> save_model
```

**Critical Aspects:**

- **Memory Validation**: Before training, estimates memory usage and raises `NotEnoughMemoryError` if insufficient RAM available
- **Time Limit Enforcement**: Monitors elapsed time and raises `TimeLimitExceeded` if budget exhausted
- **Preprocessing**: Applies feature transformations, missing value handling, and type conversions
- **Model-Specific Training**: Each model implements `_fit()` with its specific training logic

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:1000-1150]()

### Prediction Phase

```mermaid
graph TB
    subgraph "Entry Points"
        predict["predict(X, **kwargs)"]
        predict_proba["predict_proba(X, **kwargs)"]
    end
    
    subgraph "Preprocessing"
        preprocess_nonadapt["_preprocess_nonadaptive(X)<br/>Stateless transforms"]
        preprocess_adapt["_preprocess(X)<br/>Stateful transforms"]
    end
    
    subgraph "Inference"
        predict_proba_int["_predict_proba(X)<br/>Model-specific inference"]
        normalize["normalize_pred_probas()<br/>Probability adjustment"]
    end
    
    subgraph "Post-Processing"
        get_pred_from_proba["get_pred_from_proba()<br/>Class predictions"]
        apply_temperature["apply_temperature_scaling()<br/>Calibration"]
    end
    
    predict --> preprocess_nonadapt
    predict_proba --> preprocess_nonadapt
    preprocess_nonadapt --> preprocess_adapt
    preprocess_adapt --> predict_proba_int
    predict_proba_int --> normalize
    normalize --> apply_temperature
    apply_temperature --> get_pred_from_proba
```

**Two-Stage Preprocessing:**

1. **Non-adaptive preprocessing** (`_preprocess_nonadaptive`): Stateless operations like column reordering that produce identical output regardless of model state. In bagged ensembles, executed once before distributing to child models.

2. **Adaptive preprocessing** (`_preprocess`): Stateful operations like normalization that depend on training data statistics. Executed separately for each child model in bagged ensembles.

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:547-589](), [core/src/autogluon/core/models/abstract/abstract_model.py:1313-1450]()

### Persistence Phase

Models implement save/load operations that persist all necessary state to disk:

```mermaid
graph TB
    subgraph "Save Operation"
        save["save(path=None)"]
        create_dir["Create model directory"]
        save_pkl["Save pickled state<br/>model.pkl"]
        save_info_pkl["Save info dict<br/>info.pkl"]
        save_info_json["Save info JSON<br/>info.json"]
        save_model_specific["Model-specific artifacts<br/>e.g. xgb.ubj, model-internals.pkl"]
    end
    
    subgraph "Load Operation"
        load["load(path, reset_paths)"]
        load_pkl["Load pickled state"]
        load_model_specific["Load model artifacts"]
        reset["reset_paths=True?"]
        update_paths["Update self.path attributes"]
    end
    
    save --> create_dir
    create_dir --> save_pkl
    save_pkl --> save_info_pkl
    save_info_pkl --> save_info_json
    save_info_json --> save_model_specific
    
    load --> load_pkl
    load_pkl --> load_model_specific
    load_model_specific --> reset
    reset -->|Yes| update_paths
```

**Standard Files:**

| File | Content |
|------|---------|
| `model.pkl` | Pickled model state (everything except `self.model`) |
| `info.pkl` | Metadata dictionary (pickle format) |
| `info.json` | Metadata dictionary (JSON format) |
| Model-specific | Additional artifacts (e.g., `xgb.ubj`, `model-internals.pkl`) |

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:1751-1850](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:328-348](), [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:525-561]()

## Hyperparameter Management

### Parameter Types

AutoGluon models distinguish between three parameter categories:

```mermaid
graph TB
    subgraph "User Input"
        hyperparameters["hyperparameters dict"]
    end
    
    subgraph "Parsed Parameters"
        params["params<br/>Model-specific hyperparameters"]
        params_aux["params_aux<br/>Framework-level parameters"]
    end
    
    subgraph "Parsing Logic"
        init_user["_init_user_params()"]
        ag_args_fit["Look for 'ag_args_fit' key"]
        ag_prefix["Look for 'ag.' prefix"]
    end
    
    subgraph "Post-Training"
        params_trained["params_trained<br/>Actual values used"]
    end
    
    hyperparameters --> init_user
    init_user --> ag_args_fit
    init_user --> ag_prefix
    ag_args_fit --> params_aux
    ag_prefix --> params_aux
    init_user --> params
    
    params --> Training["fit()"]
    params_aux --> Training
    Training --> params_trained
```

**Parameter Categories:**

1. **`params`**: Model-specific hyperparameters passed to the underlying model implementation (e.g., `num_boost_round`, `learning_rate`)

2. **`params_aux`**: AutoGluon framework parameters that control model behavior (e.g., `num_cpus`, `max_memory_usage_ratio`, `valid_raw_types`)

3. **`params_trained`**: Values actually used after training (e.g., `num_boost_round` may be reduced by early stopping)

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:287-358](), [core/src/autogluon/core/models/abstract/abstract_model.py:359-399]()

### Auxiliary Parameters

The `params_aux` dictionary controls AutoGluon-specific behavior:

```python
{
    'max_memory_usage_ratio': 1.0,        # Ratio of available memory to use
    'max_time_limit_ratio': 1.0,          # Ratio of time limit to use
    'max_time_limit': None,                # Absolute max time limit
    'min_time_limit': 0,                   # Absolute min time limit
    'valid_raw_types': None,               # Feature types to keep
    'valid_special_types': None,           # Special types to keep
    'ignored_type_group_special': None,    # Special types to drop
    'ignored_type_group_raw': None,        # Raw types to drop
    'get_features_kwargs': None,           # Feature filtering args
    'predict_1_batch_size': None,          # Batch size for timing
    'temperature_scalar': None,            # Calibration parameter
    'num_cpus': None,                      # CPU allocation
    'num_gpus': None,                      # GPU allocation
}
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:468-499]()

## Feature Preprocessing System

### Feature Metadata

Models use `FeatureMetadata` objects to track feature types and apply appropriate transformations:

```mermaid
graph TB
    subgraph "Feature Discovery"
        X_train["Training Data X"]
        infer["_infer_feature_metadata(X)"]
        metadata["FeatureMetadata object"]
    end
    
    subgraph "Feature Type Maps"
        type_map_raw["type_map_raw<br/>bool, int, float, category, object"]
        type_map_special["type_map_special<br/>text, datetime, etc."]
        type_group_map_raw["type_group_map_raw<br/>Groups by raw type"]
        type_group_map_special["type_group_map_special<br/>Groups by special type"]
    end
    
    subgraph "Feature Filtering"
        get_features["get_features(**kwargs)<br/>Filter by type constraints"]
        valid_features["List of valid features"]
    end
    
    subgraph "Feature Preprocessing"
        preprocess["_preprocess(X)"]
        model_specific["Model-specific transforms"]
    end
    
    X_train --> infer
    infer --> metadata
    metadata --> type_map_raw
    metadata --> type_map_special
    metadata --> type_group_map_raw
    metadata --> type_group_map_special
    
    metadata --> get_features
    get_features --> valid_features
    valid_features --> preprocess
    preprocess --> model_specific
```

**Type System:**

- **Raw Types**: Basic pandas/numpy types (`R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY`, `R_OBJECT`, `R_DATETIME`)
- **Special Types**: Inferred semantic types (`S_TEXT_NGRAM`, `S_TEXT_AS_CATEGORY`, `S_TEXT_SPECIAL`, `S_BOOL`)

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:590-662]()

### Model-Specific Preprocessing

Each model type declares which feature types it can handle:

| Model | Valid Raw Types | Preprocessing |
|-------|----------------|---------------|
| LGBModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | Category encoding, NaN handling |
| XGBoostModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | One-hot encoding (optional), NaN handling |
| CatBoostModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | Native category support, NaN as "__NaN__" |
| RFModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | Label encoding, fillna(0) |
| NNFastAiTabularModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | Categorify, normalization |
| TabularNeuralNetTorchModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | Custom preprocessing, embedding |
| KNNModel | `R_INT`, `R_FLOAT` | fillna(0), to_numpy(float32) |
| LinearModel | `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY` | StandardScaler, QuantileTransformer, TfidfVectorizer |

**Sources:** [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:429-480](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:50-76](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:60-72](), [tabular/src/autogluon/tabular/models/rf/rf_model.py:74-84](), [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:160-228](), [tabular/src/autogluon/tabular/models/knn/knn_model.py:53-56](), [tabular/src/autogluon/tabular/models/lr/lr_model.py:110-156]()

## Polymorphic Design Patterns

### Uniform Interface Example

The polymorphic design allows treating all models identically regardless of implementation:

```python
# All models share the same interface
models = [
    LGBModel(name='lgb'),
    XGBoostModel(name='xgb'),
    NNFastAiTabularModel(name='nn'),
    BaggedEnsembleModel(model_base=RFModel(), name='bagged_rf')
]

for model in models:
    # Same interface for all models
    model.fit(X_train, y_train, X_val=X_val, y_val=y_val, time_limit=60)
    predictions = model.predict_proba(X_test)
    score = model.score(X_test, y_test)
    model.save()
    info = model.get_info()
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:152-157]()

### Template Pattern for Model Creation

Models can be cloned as templates (unfitted copies) for bagging or HPO:

```mermaid
graph LR
    Original["Fitted Model"]
    Template["convert_to_template()"]
    Unfitted["Unfitted Copy<br/>Same hyperparameters<br/>No trained model"]
    
    Original --> Template
    Template --> Unfitted
    Unfitted --> Fold1["Fold 1 Model"]
    Unfitted --> Fold2["Fold 2 Model"]
    Unfitted --> Fold3["Fold 3 Model"]
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:1988-2021]()

## Ensemble Model Architecture

Ensemble models inherit from `AbstractModel` and wrap other `AbstractModel` instances, enabling recursive composition:

```mermaid
graph TB
    subgraph "Ensemble Models"
        Bagged["BaggedEnsembleModel<br/>Wraps N copies of base model<br/>K-fold or LOO strategy"]
        Stacker["StackerEnsembleModel<br/>Trains on OOF predictions<br/>Multi-layer stacking"]
        Weighted["WeightedEnsembleModel<br/>Greedy weight optimization<br/>Combines model predictions"]
    end
    
    subgraph "Wrapped Models"
        Base1["Base Model 1<br/>AbstractModel"]
        Base2["Base Model 2<br/>AbstractModel"]
        Base3["Base Model 3<br/>AbstractModel"]
    end
    
    subgraph "Recursive Composition"
        BaggedStacker["BaggedEnsembleModel<br/>wrapping<br/>StackerEnsembleModel"]
    end
    
    Bagged -.->|wraps| Base1
    Stacker -.->|wraps| Base2
    Weighted -.->|combines| Base3
    
    BaggedStacker -.->|outer| Bagged
    Bagged -.->|inner| Stacker
```

**Key Properties:**

- Ensemble models are themselves `AbstractModel` instances
- They can wrap any other `AbstractModel`, including other ensembles
- This enables complex architectures like bagged stackers
- All ensembles expose the same `fit/predict/save/load` interface

**Sources:** [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:43-100]()

For detailed documentation of ensemble architectures, see [Ensemble Methods](#2.3).

## Resource Management Overview

Models implement resource awareness through several methods:

```mermaid
graph TB
    subgraph "Resource Estimation"
        estimate_mem["estimate_memory_usage(X)<br/>Predict peak RAM usage"]
        estimate_static["estimate_memory_usage_static(X)<br/>Estimate before instantiation"]
        get_min_res["get_minimum_resources()<br/>Minimum CPU/GPU needed"]
        get_default_res["_get_default_resources()<br/>Default CPU/GPU allocation"]
        get_max_res["_get_maximum_resources()<br/>Maximum CPU/GPU allowed"]
    end
    
    subgraph "Validation"
        validate_mem["_validate_fit_memory_usage()<br/>Check OOM risk before fit"]
    end
    
    subgraph "Tracking"
        fit_num_cpus["fit_num_cpus<br/>Actual CPUs used"]
        fit_num_gpus["fit_num_gpus<br/>Actual GPUs used"]
    end
    
    estimate_mem --> validate_mem
    estimate_static --> validate_mem
    get_min_res --> Scheduling["Resource Scheduling"]
    get_default_res --> Scheduling
    get_max_res --> Scheduling
```

**Memory Estimation Examples:**

- **LGBModel**: `data_size * 5 + histogram_cache + model_size`
- **XGBoostModel**: `data_size * 7 + histogram_cache + model_size`
- **CatBoostModel**: `data_size * 5 + histogram_cache + baseline`
- **RFModel**: `num_estimators * num_trees_per_estimator * 1MB per 60K rows`
- **KNNModel**: `data_size * 3.6` (stores all training data)

**Sources:** [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:77-130](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:256-306](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:74-117](), [tabular/src/autogluon/tabular/models/rf/rf_model.py:138-172](), [tabular/src/autogluon/tabular/models/knn/knn_model.py:111-129]()

For comprehensive resource management documentation, see [Resource Management and Configuration](#2.2).

---

# Page: Model Interface and Abstraction

# Model Interface and Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/autogluon/core/models/abstract/abstract_model.py](core/src/autogluon/core/models/abstract/abstract_model.py)
- [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py](core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py)
- [tabular/src/autogluon/tabular/models/catboost/catboost_model.py](tabular/src/autogluon/tabular/models/catboost/catboost_model.py)
- [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py](tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py)
- [tabular/src/autogluon/tabular/models/knn/knn_model.py](tabular/src/autogluon/tabular/models/knn/knn_model.py)
- [tabular/src/autogluon/tabular/models/lgb/lgb_model.py](tabular/src/autogluon/tabular/models/lgb/lgb_model.py)
- [tabular/src/autogluon/tabular/models/lr/lr_model.py](tabular/src/autogluon/tabular/models/lr/lr_model.py)
- [tabular/src/autogluon/tabular/models/rf/rf_model.py](tabular/src/autogluon/tabular/models/rf/rf_model.py)
- [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py](tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py)
- [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py](tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py)

</details>



This document details the `AbstractModel` base class, the model registry system, and how different models integrate into AutoGluon's tabular machine learning framework. The `AbstractModel` class provides a unified interface that enables consistent handling of diverse algorithms from tree-based models to neural networks, while the registry system manages model discovery and instantiation.

The key components covered include:
- The `AbstractModel` base class interface and its key methods
- Model registration and discovery through the `ag_model_registry`
- Integration patterns for different model types (tree-based, neural networks, linear models)
- Model lifecycle management and parameter handling

## AbstractModel Base Class

The `AbstractModel` class serves as the foundation for all machine learning models in AutoGluon's tabular framework. It defines a comprehensive interface that handles fitting, prediction, hyperparameter management, and model lifecycle operations.

```mermaid
graph TD
    subgraph "AbstractModel Interface"
        AM["AbstractModel<br/>Base class"]
        
        subgraph "Tree-Based Models"
            LGB["LGBModel<br/>ag_key='GBM'<br/>ag_name='LightGBM'"]
            XGB["XGBoostModel<br/>ag_key='XGB'<br/>ag_name='XGBoost'"]
            CAT["CatBoostModel<br/>ag_key='CAT'<br/>ag_name='CatBoost'"]
            RF["RFModel<br/>ag_key='RF'<br/>ag_name='RandomForest'"]
        end
        
        subgraph "Neural Network Models"
            NNFAI["NNFastAiTabularModel<br/>ag_key='FASTAI'<br/>ag_name='NeuralNetFastAI'"]
            NNTORCH["TabularNeuralNetTorchModel<br/>ag_key='NN_TORCH'<br/>ag_name='NeuralNetTorch'"]
        end
        
        subgraph "Other Models"
            LR["LinearModel<br/>ag_key='LR'<br/>ag_name='LinearModel'"]
            KNN["KNNModel<br/>ag_key='KNN'<br/>ag_name='KNeighbors'"]
        end
    end
    
    AM --> LGB
    AM --> XGB
    AM --> CAT
    AM --> RF
    AM --> NNFAI
    AM --> NNTORCH
    AM --> LR
    AM --> KNN
```

**AbstractModel Class Hierarchy with Model Keys**

Sources: [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:34-44](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:26-34](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:30-38](), [tabular/src/autogluon/tabular/models/rf/rf_model.py:26-32](), [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:98-99](), [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py:50-52](), [tabular/src/autogluon/tabular/models/lr/lr_model.py:43-45](), [tabular/src/autogluon/tabular/models/knn/knn_model.py:27-29]()

## AbstractModel Key Interface Methods

All models inherit from `AbstractModel` and implement a standard set of methods that enable consistent behavior across different algorithms.

### Core Training and Prediction Methods

**Abstract Methods (must be implemented):**
- `_fit()` - Internal model training implementation
- `_predict_proba()` - Internal prediction implementation
- `_set_default_params()` - Set model-specific hyperparameter defaults
- `supported_problem_types()` - Declare supported problem types

**Public Interface Methods:**
- `fit()` - Train the model with validation and time limits
- `predict()` - Generate predictions  
- `predict_proba()` - Generate prediction probabilities
- `hyperparameter_tune()` - Perform hyperparameter optimization

### Model Identification and Configuration

Each model class defines identification attributes:

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `ag_key` | Unique identifier for model type | `"GBM"`, `"XGB"`, `"NN_TORCH"` |
| `ag_name` | Human-readable model name | `"LightGBM"`, `"XGBoost"`, `"NeuralNetTorch"` |
| `ag_priority` | Training priority (higher = trains earlier) | `90`, `40`, `25` |

```python
class LGBModel(AbstractModel):
    ag_key = "GBM"
    ag_name = "LightGBM"
    ag_priority = 90
```

### Data Processing Pipeline

Models implement a multi-stage preprocessing pipeline:

**Preprocessing Methods:**
- `preprocess()` - Main preprocessing entry point
- `_preprocess()` - Model-specific preprocessing (fit vs transform)
- `_preprocess_nonadaptive()` - Stateless transformations

Sources: [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:43-44](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:32-34](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:36-38](), [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:98-100]()

## Model Registry System

AutoGluon uses a centralized registry to manage model discovery, instantiation, and configuration. The `ag_model_registry` provides the mapping between model keys and implementation classes.

### Model Registration

Models are registered in the `REGISTERED_MODEL_CLS_LST` and accessible through the registry:

```mermaid
graph TD
    subgraph "Model Registry Flow"
        RMCL["REGISTERED_MODEL_CLS_LST<br/>List of model classes"]
        AMR["ag_model_registry<br/>ModelRegistry instance"]
        KTC["key_to_cls_map()<br/>Key to class mapping"]
        HP["hyperparameters dict<br/>User configuration"]
        CT["construct_model_templates()<br/>Template creation"]
        MF["model_factory()<br/>Instance creation"]
    end
    
    RMCL --> AMR
    AMR --> KTC
    HP --> CT
    KTC --> CT
    CT --> MF
    
    subgraph "Model Classes"
        LGB["LGBModel"]
        XGB["XGBoostModel"]
        CAT["CatBoostModel"]
        NN["TabularNeuralNetTorchModel"]
    end
    
    RMCL --> LGB
    RMCL --> XGB
    RMCL --> CAT
    RMCL --> NN
```

**Model Registry and Factory System**

### Registry Model Mapping

The registry maintains mappings between keys, classes, and default names:

| ag_key | Model Class | ag_name | ag_priority |
|--------|-------------|---------|-------------|
| `"GBM"` | `LGBModel` | `"LightGBM"` | 90 |
| `"XGB"` | `XGBoostModel` | `"XGBoost"` | 40 |
| `"CAT"` | `CatBoostModel` | `"CatBoost"` | 70 |
| `"NN_TORCH"` | `TabularNeuralNetTorchModel` | `"NeuralNetTorch"` | 25 |
| `"FASTAI"` | `NNFastAiTabularModel` | `"NeuralNetFastAI"` | 50 |
| `"RF"` | `RFModel` | `"RandomForest"` | 80 |
| `"LR"` | `LinearModel` | `"LinearModel"` | 30 |

### Registry Operations

The registry provides methods for model discovery and instantiation:

```python
# Get model class from key
model_cls = ag_model_registry.key_to_cls("GBM")  # Returns LGBModel

# Get all available model keys
keys = ag_model_registry.keys  # ["GBM", "XGB", "CAT", ...]

# Get model priority
priority = ag_model_registry.priority(LGBModel)  # Returns 90

# Get model name
name = ag_model_registry.name(LGBModel)  # Returns "LightGBM"
```

Sources: [tabular/src/autogluon/tabular/registry/_ag_model_registry.py:38-70](), [tabular/tests/unittests/registry/test_model_registry.py:45-137](), [docs/api/autogluon.tabular.models.rst:46-80]()

## Model Integration Patterns

Different types of models integrate with the `AbstractModel` interface in specific ways, handling their unique requirements while maintaining consistent behavior.

### Tree-Based Model Pattern

Tree-based models like `LGBModel`, `XGBoostModel`, and `CatBoostModel` follow a common integration pattern:

```mermaid
graph TD
    subgraph "Tree Model Integration"
        subgraph "LGBModel Implementation"
            LGBF["_fit()<br/>LightGBM training"]
            LGBP["_predict_proba()<br/>LGB predict"]
            LGBPP["_preprocess_nonadaptive()<br/>Feature name cleaning"]
            LGBM["_estimate_memory_usage()<br/>Histogram cache estimation"]
        end
        
        subgraph "XGBoostModel Implementation"
            XGBF["_fit()<br/>XGBoost training"]
            XGBP["_predict_proba()<br/>XGB predict"]
            XGBPR["_preprocess()<br/>OHE feature processing"]
            XGBM["_estimate_memory_usage()<br/>Tree memory estimation"]
        end
        
        subgraph "Shared Patterns"
            ES["Early stopping<br/>get_early_stopping_rounds()"]
            HP["Hyperparameter spaces<br/>get_default_searchspace()"]
            RT["Resource management<br/>get_minimum_resources()"]
        end
    end
    
    LGBF --> ES
    XGBF --> ES
    LGBP --> HP
    XGBP --> HP
    LGBM --> RT
    XGBM --> RT
```

**Tree-Based Model Integration Patterns**

**Common Tree Model Features:**
- Early stopping with adaptive strategies
- Memory usage estimation based on data size and hyperparameters
- Native categorical feature support (CatBoost, LightGBM) or one-hot encoding (XGBoost)
- GPU support detection and configuration

### Neural Network Model Pattern

Neural network models extend the base interface with additional preprocessing and architecture management:

```mermaid
graph TD
    subgraph "Neural Network Integration"
        subgraph "TabularNeuralNetTorchModel"
            NNTP["_preprocess()<br/>TabularTorchDataset creation"]
            NNTF["_fit()<br/>PyTorch training loop"]
            NNTG["_get_net()<br/>EmbedNet architecture"]
            NNTD["_get_device()<br/>GPU/CPU detection"]
        end
        
        subgraph "NNFastAiTabularModel"
            FAP["_preprocess_train()<br/>TabularPandas creation"]
            FAF["_fit()<br/>FastAI fit_one_cycle"]
            FAG["_generate_datasets()<br/>Train/val split"]
            FAM["_get_batch_size()<br/>Adaptive batch sizing"]
        end
        
        subgraph "Shared NN Features"
            FP["Feature processing<br/>Categorical embeddings"]
            AM["Architecture management<br/>Layer configuration"]
            RM["Resource management<br/>GPU detection"]
        end
    end
    
    NNTP --> FP
    FAP --> FP
    NNTG --> AM
    FAF --> AM
    NNTD --> RM
    FAM --> RM
```

**Neural Network Model Integration Patterns**

**Neural Network Specific Features:**
- Feature type detection and embedding generation for categorical features
- Device management (CPU/GPU/MPS) with automatic fallback
- Adaptive batch sizing based on dataset size
- Custom loss functions for different problem types

Sources: [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:138-174](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:65-76](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:60-72](), [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py:100-121](), [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:122-159]()

## Model Parameter Management

Models use a two-tier parameter system that separates algorithm-specific hyperparameters from AutoGluon configuration.

### Parameter Types

**Core Parameters (`params`):**
Native model hyperparameters passed to the underlying algorithm:

```python
# Example LGBModel params
params = {
    "num_boost_round": 10000,
    "learning_rate": 0.1,
    "num_leaves": 31,
    "feature_fraction": 0.9,
    "min_data_in_leaf": 20
}
```

**Auxiliary Parameters (`params_aux`):**
AutoGluon-specific configuration:

```python
# Common auxiliary parameters
params_aux = {
    "max_memory_usage_ratio": 1.0,     # Memory limit control
    "max_time_limit_ratio": 1.0,       # Time limit control
    "valid_raw_types": [R_INT, R_FLOAT, R_CATEGORY],  # Feature filtering
    "ignored_type_group_special": [S_TEXT_NGRAM]       # Feature exclusions
}
```

### Parameter Processing Flow

```mermaid
graph TD
    subgraph "Parameter Processing"
        UP["hyperparameters<br/>User input dict"]
        IUP["_init_user_params()<br/>Split params"]
        
        subgraph "Core Parameters"
            P["params<br/>Algorithm hyperparameters"]
            SDP["_set_default_params()<br/>Model-specific defaults"]
            VP["_validate_params()<br/>Validation"]
        end
        
        subgraph "Auxiliary Parameters"
            PA["params_aux<br/>AG configuration"]
            SDAP["_get_default_auxiliary_params()<br/>Default aux params"]
            VPA["_validate_params_aux()<br/>Validation"]
        end
        
        subgraph "Usage"
            GMP["_get_model_params()<br/>Get final params"]
            GAP["_get_ag_params()<br/>Get aux params"]
        end
    end
    
    UP --> IUP
    IUP --> P
    IUP --> PA
    P --> SDP --> VP
    PA --> SDAP --> VPA
    VP --> GMP
    VPA --> GAP
```

**Parameter Processing in AbstractModel**

### Model-Specific Parameter Examples

Different model types have distinct parameter requirements:

**Tree-Based Models:**
- `LGBModel`: `num_boost_round`, `learning_rate`, `num_leaves`, `feature_fraction`
- `XGBoostModel`: `n_estimators`, `max_depth`, `learning_rate`, `subsample`
- `CatBoostModel`: `iterations`, `depth`, `learning_rate`, `l2_leaf_reg`

**Neural Network Models:**
- `TabularNeuralNetTorchModel`: `num_epochs`, `learning_rate`, `batch_size`, `layers`
- `NNFastAiTabularModel`: `epochs`, `lr`, `layers`, `emb_drop`, `ps`

**Other Models:**
- `LinearModel`: `C`, `penalty`, `solver`, `max_iter`
- `RFModel`: `n_estimators`, `max_features`, `max_depth`, `min_samples_leaf`

Sources: [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:57-63](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:42-48](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:47-56](), [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py:70-74](), [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:568-572]()

## Model Dependencies and Resources

Models declare their dependencies and resource requirements through optional dependency specifications and resource management methods.

### Optional Dependencies

Models specify their dependencies in the setup configuration, allowing for modular installation:

```python
# From tabular/setup.py
extras_require = {
    "lightgbm": ["lightgbm>=4.0,<4.7"],
    "catboost": ["numpy>=1.25,<2.3.0", "catboost>=1.2,<1.3"],
    "xgboost": ["xgboost>=2.0,<3.1"],
    "fastai": ["torch", "fastai>=2.3.1,<2.9", "spacy<3.9"],
    "tabpfn": ["tabpfn>=2.0.9,<2.2"],
    "mitra": ["torch", "transformers", "huggingface_hub[torch]"]
}
```

### Resource Management

Models implement resource detection and requirements:

```mermaid
graph TD
    subgraph "Resource Management Interface"
        subgraph "CPU Management"
            GDR["_get_default_resources()<br/>Default CPU/GPU allocation"]
            GMR["_get_maximum_resources()<br/>Resource limits"]
            GMiR["get_minimum_resources()<br/>Minimum requirements"]
        end
        
        subgraph "Memory Management"  
            EMU["_estimate_memory_usage()<br/>Instance method"]
            EMUS["_estimate_memory_usage_static()<br/>Class method"]
            VFMU["_validate_fit_memory_usage()<br/>Pre-fit validation"]
        end
        
        subgraph "Model Examples"
            LGB_R["LGBModel<br/>Physical cores only<br/>GPU detection"]
            XGB_R["XGBoostModel<br/>Physical cores only<br/>GPU support"]
            NN_R["NeuralNetTorchModel<br/>GPU/MPS detection<br/>Torch threading"]
        end
    end
    
    GDR --> LGB_R
    GMR --> XGB_R
    GMiR --> NN_R
    EMU --> EMUS
    EMUS --> VFMU
```

**Model Resource Management Architecture**

### Memory Estimation Examples

Different models implement memory estimation based on their characteristics:

**Tree-Based Models:**
```python
# LGBModel memory estimation
histogram_mem_usage = 20 * max_bins * len(X.columns) * num_leaves
data_mem_usage = get_approximate_df_mem_usage(X).sum() * 5
model_mem_usage = n_estimators * mem_size_per_estimator
```

**Neural Networks:**
```python
# TabularNeuralNetTorchModel memory estimation  
return 10 * get_approximate_df_mem_usage(X).sum()
```

**K-Nearest Neighbors:**
```python
# KNNModel memory estimation
model_size_bytes = 4 * X.shape[0] * X.shape[1]  # float32 assumption
expected_size = int(model_size_bytes * 3.6)  # KNN model overhead
```

Sources: [tabular/setup.py:38-90](), [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:77-129](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:250-300](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:74-117](), [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py:626-637](), [tabular/src/autogluon/tabular/models/knn/knn_model.py:111-124]()

## Model Lifecycle and State Management

Models follow a well-defined lifecycle from initialization through training to inference, with state management ensuring consistent behavior.

### Model State Tracking

Models track their state through several key properties:

```mermaid
graph TD
    subgraph "Model State Lifecycle"
        INIT["Model Initialization<br/>__init__()"]
        
        subgraph "Pre-Training State"
            CF["can_fit()<br/>Check if model can train"]
            VFMU["_validate_fit_memory_usage()<br/>Memory validation"]
            SDP["_set_default_params()<br/>Parameter setup"]
        end
        
        subgraph "Training State"
            FIT["fit()<br/>Public fit method"]
            FITI["_fit()<br/>Internal implementation"]
            PT["params_trained<br/>Actual trained params"]
        end
        
        subgraph "Post-Training State"
            ISF["is_fit()<br/>Check if trained"]
            SAVE["save()<br/>Persist to disk"]
            LOAD["load()<br/>Restore from disk"]
        end
        
        subgraph "Inference State"
            PRED["predict()<br/>Generate predictions"]
            PP["predict_proba()<br/>Generate probabilities"]
            PREPROC["preprocess()<br/>Data preprocessing"]
        end
    end
    
    INIT --> CF
    CF --> VFMU
    VFMU --> SDP
    SDP --> FIT
    FIT --> FITI
    FITI --> PT
    PT --> ISF
    ISF --> SAVE
    SAVE --> LOAD
    LOAD --> PRED
    PRED --> PP
    PP --> PREPROC
```

**Model Lifecycle State Management**

### Model Persistence

Models implement save/load functionality with different strategies:

**Standard Save/Load:**
Most models use pickle-based serialization with the base `AbstractModel` implementation.

**Custom Persistence:**
Some models override save/load for optimization:

```python
# XGBoostModel custom save/load
def save(self, path: str = None, verbose=True) -> str:
    _model = self.model
    self.model = None
    path = super().save(path=path, verbose=verbose)
    if _model is not None:
        _model.save_model(os.path.join(path, "xgb.ubj"))  # Binary format
    self.model = _model
    return path

@classmethod 
def load(cls, path: str, reset_paths=True, verbose=True):
    model = super().load(path=path, reset_paths=reset_paths, verbose=verbose)
    if model._xgb_model_type is not None:
        model.model = model._xgb_model_type()
        model.model.load_model(os.path.join(path, "xgb.ubj"))  # Fast binary load
    return model
```

### Model Metadata and Information

Models maintain rich metadata accessible through the `get_info()` method:

**Key Information Categories:**
- Model identification (`ag_key`, `ag_name`)
- Training statistics (`fit_time`, `predict_time`, `num_features`)
- Performance metrics (`val_score`, `eval_metric`)
- Resource usage (`memory_usage`, `disk_usage`)
- Model-specific details (`hyperparameters`, `num_classes`)

Sources: [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:322-342](), [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:525-561]()

## Implementation Patterns

### Model Registration and Factory

AutoGluon uses a registry pattern to manage model types and enable dynamic model creation:

```mermaid
graph LR
    subgraph "Model Registry System"
        REG["ag_model_registry<br/>Model registry"]
        KTC["key_to_cls_map()<br/>Model type mapping"]
        PM["priority_map()<br/>Model priorities"]
    end
    
    subgraph "Model Factory"
        GMC["get_preset_models()<br/>Model factory"]
        CT["construct_model_templates()<br/>Template creation"]
        MF["model_factory()<br/>Instance creation"]
    end
    
    subgraph "Model Configuration"
        HP["hyperparameters<br/>User config"]
        AG["ag_args<br/>AutoGluon args"]
        AGE["ag_args_ensemble<br/>Ensemble args"]
    end
    
    REG --> KTC
    REG --> PM
    
    GMC --> CT
    CT --> MF
    
    HP --> GMC
    AG --> GMC
    AGE --> GMC
    
    KTC --> MF
    PM --> MF
```

**Model Registry and Factory Pattern**

Sources: [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:70-165](), [tabular/src/autogluon/tabular/registry:1-50]()

### Fold Fitting Strategies

The ensemble training system supports multiple fold fitting strategies to optimize training performance:

**Strategy Types:**
- **SequentialLocalFoldFittingStrategy:** Trains folds sequentially on local machine
- **ParallelLocalFoldFittingStrategy:** Trains folds in parallel using multiprocessing  
- **ParallelDistributedFoldFittingStrategy:** Distributes fold training across multiple machines

These strategies implement the `AbstractFoldFittingStrategy` interface to provide consistent behavior while optimizing for different computational environments.

Sources: [core/src/autogluon/core/models/ensemble/fold_fitting_strategy.py:38-61](), [core/src/autogluon/core/models/ensemble/fold_fitting_strategy.py:124-169]()

## Model Lifecycle

The model lifecycle in AutoGluon follows a consistent pattern across all model types:

1. **Initialization:** Model created with hyperparameters and auxiliary parameters
2. **Feature Processing:** Input features filtered and preprocessed based on model requirements  
3. **Training:** Model fitted on processed training data
4. **Validation:** Model performance evaluated on validation data
5. **Persistence:** Model saved to disk with metadata
6. **Inference:** Model loaded and used for predictions on new data

This lifecycle is coordinated by the trainer and implemented consistently across all model types through the abstract interfaces.

Sources: [core/src/autogluon/core/models/abstract/abstract_model.py:354-376](), [tabular/src/autogluon/tabular/learner/default_learner.py:109-158]()

---

# Page: Resource Management and Configuration

# Resource Management and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/autogluon/core/models/abstract/abstract_model.py](core/src/autogluon/core/models/abstract/abstract_model.py)
- [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py](core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py)
- [tabular/src/autogluon/tabular/models/catboost/catboost_model.py](tabular/src/autogluon/tabular/models/catboost/catboost_model.py)
- [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py](tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py)
- [tabular/src/autogluon/tabular/models/knn/knn_model.py](tabular/src/autogluon/tabular/models/knn/knn_model.py)
- [tabular/src/autogluon/tabular/models/lgb/lgb_model.py](tabular/src/autogluon/tabular/models/lgb/lgb_model.py)
- [tabular/src/autogluon/tabular/models/lr/lr_model.py](tabular/src/autogluon/tabular/models/lr/lr_model.py)
- [tabular/src/autogluon/tabular/models/rf/rf_model.py](tabular/src/autogluon/tabular/models/rf/rf_model.py)
- [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py](tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py)
- [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py](tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py)

</details>



This page documents AutoGluon's resource management system and hyperparameter configuration architecture. It covers how models estimate and validate memory usage, handle time limits, manage CPU/GPU resources, and distinguish between model-specific hyperparameters and auxiliary configuration parameters.

For information about model training workflows and ensemble methods, see [Ensemble Methods](#2.3). For details on specific model implementations, see [Tabular Models](#3.2).

---

## Hyperparameter Configuration System

AutoGluon separates hyperparameters into two categories: **model-specific parameters** (`params`) and **auxiliary parameters** (`params_aux`). This separation enables consistent handling of cross-cutting concerns like resource limits and preprocessing options across all models.

### Parameter Split Architecture

The `AbstractModel._init_user_params()` method processes user-provided hyperparameters and splits them into `params` and `params_aux`:

```mermaid
graph TB
    UserHPs["User Hyperparameters<br/>(dict)"]
    InitUserParams["_init_user_params()"]
    Params["params<br/>(Model-specific)"]
    ParamsAux["params_aux<br/>(Cross-cutting)"]
    
    UserHPs --> InitUserParams
    InitUserParams --> Params
    InitUserParams --> ParamsAux
    
    AGArgsFit["ag_args_fit key"]
    AGPrefix["ag.* prefixed keys"]
    
    AGArgsFit --> ParamsAux
    AGPrefix --> ParamsAux
    
    Params --> ModelInit["Model.__init__()"]
    ParamsAux --> ResourceMgmt["Resource Management"]
    ParamsAux --> Preprocessing["Preprocessing Config"]
    ParamsAux --> TimeLimits["Time Limits"]
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:303-391]()

### AG_ARGS System

The `AG_ARGS` system provides a standardized way to specify auxiliary parameters:

| Method | Hyperparameter Key | Destination | Example |
|--------|-------------------|-------------|---------|
| Explicit | `'ag_args_fit'` | `params_aux` | `{'ag_args_fit': {'max_memory_usage_ratio': 0.8}}` |
| Prefixed | `'ag.*'` | `params_aux` (prefix removed) | `{'ag.num_cpus': 4}` → `params_aux['num_cpus'] = 4` |
| Direct | No prefix | `params` | `{'learning_rate': 0.01}` |

The prefix `AG_ARG_PREFIX` (default: `"ag."`) allows inline specification of auxiliary parameters:

```python
hyperparameters = {
    'learning_rate': 0.01,           # → params
    'ag.num_cpus': 4,                # → params_aux['num_cpus']
    'ag_args_fit': {                 # → params_aux
        'max_time_limit': 3600,
        'max_memory_usage_ratio': 0.9
    }
}
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:322-391](), [core/src/autogluon/core/constants.py:35-45]()

### Default Auxiliary Parameters

All models inherit base auxiliary parameters from `AbstractModel._get_default_auxiliary_params()`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_memory_usage_ratio` | float | 1.0 | Ratio of available memory model is allowed to use |
| `max_time_limit_ratio` | float | 1.0 | Ratio of given time_limit to use during fit |
| `max_time_limit` | float\|None | None | Absolute maximum time limit (applied after ratio) |
| `min_time_limit` | float | 0 | Absolute minimum time limit |
| `valid_raw_types` | list\|None | None | Feature raw types to include |
| `valid_special_types` | list\|None | None | Feature special types to include |
| `ignored_type_group_special` | list\|None | None | Special type groups to exclude |
| `ignored_type_group_raw` | list\|None | None | Raw type groups to exclude |
| `get_features_kwargs` | dict\|None | None | Arguments for feature filtering |
| `predict_1_batch_size` | int\|None | None | Batch size for measuring single-row prediction time |
| `temperature_scalar` | float\|None | None | Temperature scaling parameter for calibration |

Models can override and extend these defaults. For example, `CatBoostModel` and `XGBoostModel` add `valid_raw_types` restrictions:

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:504-535](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:385-391](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:52-58]()

---

## Memory Management

AutoGluon implements a three-stage memory management system: **estimation**, **validation**, and **adaptive training**.

### Memory Estimation Interface

The `Tunable` interface defines the memory estimation contract:

```mermaid
classDiagram
    class Tunable {
        <<interface>>
        +estimate_memory_usage(*args, **kwargs) float|None
        +get_minimum_resources(is_gpu_available) dict
    }
    
    class AbstractModel {
        +_estimate_memory_usage(X, **kwargs) int
        +estimate_memory_usage_static(X, hyperparameters, ...) int
        +_validate_fit_memory_usage(**kwargs)
        -max_memory_usage_ratio float
    }
    
    class LGBModel {
        +_estimate_memory_usage_static(X, hyperparameters, ...) int
        -_estimate_memory_usage_common(...) int
    }
    
    class CatBoostModel {
        +_estimate_memory_usage_static(X, hyperparameters, ...) int
    }
    
    class XGBoostModel {
        +_estimate_memory_usage_static(X, hyperparameters, ...) int
    }
    
    class RFModel {
        +_estimate_memory_usage_static(X, hyperparameters, ...) int
    }
    
    Tunable <|-- AbstractModel
    AbstractModel <|-- LGBModel
    AbstractModel <|-- CatBoostModel
    AbstractModel <|-- XGBoostModel
    AbstractModel <|-- RFModel
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:115-120](), [core/src/autogluon/core/models/abstract/abstract_model.py:1091-1123]()

### Static Memory Estimation

Models implement `_estimate_memory_usage_static()` to predict peak memory usage before training. This enables pre-flight validation and resource allocation decisions.

#### LightGBM Memory Estimation

LightGBM memory usage consists of three components:

1. **Data memory**: `~5x` the raw data size plus validation set overhead
2. **Histogram cache**: `20 * max_bins * num_features * num_leaves` bytes
3. **Model memory**: Scales with `num_estimators * num_leaves * num_classes`

```mermaid
graph LR
    DataMem["Data Memory<br/>5x + val overhead"]
    HistMem["Histogram Memory<br/>20*max_bins*features*leaves"]
    ModelMem["Model Memory<br/>estimators*leaves*classes"]
    
    TotalMem["Total Estimated<br/>Memory (bytes)"]
    
    DataMem --> TotalMem
    HistMem --> TotalMem
    ModelMem --> TotalMem
    
    MaxBins["max_bins param<br/>(default: 255)"]
    NumLeaves["num_leaves param<br/>(default: 31)"]
    
    MaxBins --> HistMem
    NumLeaves --> HistMem
    NumLeaves --> ModelMem
```

**Sources:** [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:96-186]()

#### CatBoost Memory Estimation

CatBoost uses a similar approach with depth-based histogram sizing:

```python
# Effective depth adjustment for histogram calculation
histogram_effective_depth = max(min(depth + 1, 7), depth)

# Histogram memory scales exponentially with depth
histogram_mem = 24 * (2 ** histogram_effective_depth) * num_features * border_count
```

**Sources:** [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:92-135]()

#### XGBoost Memory Estimation

XGBoost estimation accounts for `max_depth` and `max_leaves` constraints:

```python
# Determine effective depth considering both constraints
if max_leaves != 0:
    max_depth = min(max_depth, math.ceil(math.log2(max_leaves)))

# Depth modifier with special handling for common ranges
if max_depth < 7:
    depth_modifier = 2 ** 6
elif max_depth < 9:
    depth_modifier = 2 ** max_depth
else:
    depth_modifier = 2 ** (max_depth - 1)
```

**Sources:** [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:292-344]()

#### Random Forest Memory Estimation

Random Forest estimation is simpler, based on empirical observations:

```python
bytes_per_estimator = num_trees_per_estimator * len(X) / 60000 * 1e6
expected_memory_usage = bytes_per_estimator * n_estimators
```

**Sources:** [tabular/src/autogluon/tabular/models/rf/rf_model.py:147-169]()

### Memory Validation

Before training, `_validate_fit_memory_usage()` checks if estimated memory exceeds available resources:

```mermaid
graph TD
    Start["_validate_fit_memory_usage()"]
    GetEstimate["Get memory estimate<br/>_estimate_memory_usage()"]
    GetAvailable["Get available memory<br/>ResourceManager.get_available_virtual_mem()"]
    
    CalcRatio["Calculate ratio:<br/>estimate / available"]
    
    CheckSize{"estimate ><br/>mem_size_threshold"}
    CheckError{"ratio ><br/>mem_error_threshold"}
    CheckWarn{"ratio ><br/>mem_warning_threshold"}
    
    RaiseError["raise NotEnoughMemoryError"]
    LogWarning["Log memory warning"]
    Continue["Continue"]
    
    Start --> GetEstimate
    GetEstimate --> GetAvailable
    GetAvailable --> CalcRatio
    
    CalcRatio --> CheckSize
    CheckSize -->|Yes| CheckError
    CheckSize -->|No| Continue
    
    CheckError -->|Yes| RaiseError
    CheckError -->|No| CheckWarn
    
    CheckWarn -->|Yes| LogWarning
    CheckWarn -->|No| Continue
    LogWarning --> Continue
```

Default thresholds vary by model:

| Model | `mem_error_threshold` | `mem_warning_threshold` | `mem_size_threshold` |
|-------|----------------------|------------------------|---------------------|
| LightGBM/XGBoost | 1.0 (100%) | 0.75 (75%) | 1 GB |
| CatBoost | 1.0 | 0.75 | 1 GB |
| RandomForest | 0.5 (50%) | 0.4 (40%) | 10 MB |
| KNN | 0.2 (20%) | 0.15 (15%) | 10 MB |

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:1127-1181](), [tabular/src/autogluon/tabular/models/rf/rf_model.py:171-183](), [tabular/src/autogluon/tabular/models/knn/knn_model.py:137-149]()

### Adaptive Training with Memory Constraints

Some models adjust their training strategy when memory is limited:

#### Random Forest Adaptive Strategy

```mermaid
sequenceDiagram
    participant RF as RFModel._fit()
    participant Est as Memory Estimator
    participant RM as ResourceManager
    
    RF->>Est: Estimate memory for n_estimators_test
    RF->>RF: Train with n_estimators_test
    RF->>Est: Calculate actual model size
    RF->>RM: Get available memory
    RF->>RF: Calculate model_memory_ratio
    
    alt ratio > ideal_memory_ratio
        RF->>RF: Reduce n_estimators_ideal
        RF->>RF: Log warning
    end
    
    alt time_limit exceeded
        RF->>RF: Further reduce n_estimators
        alt n_estimators < minimum
            RF->>RF: raise TimeLimitExceeded
        end
    end
```

**Sources:** [tabular/src/autogluon/tabular/models/rf/rf_model.py:189-286]()

#### KNN Sampling Strategy

KNN models use a sampling strategy when data size exceeds limits:

```python
def _fit_with_samples(X, y, time_limit, start_samples=10000, 
                      sample_growth_factor=2, sample_time_growth_factor=8):
    # Progressively train on larger samples: [10000, 20000, 40000, ...]
    # Stop when time_limit would be exceeded or max_samples reached
```

**Sources:** [tabular/src/autogluon/tabular/models/knn/knn_model.py:190-289]()

---

## Time Limit Management

Time limits are managed through a hierarchical system of parameters and runtime tracking.

### Time Limit Parameters

```mermaid
graph LR
    UserTimeLimit["User time_limit<br/>(fit argument)"]
    Ratio["max_time_limit_ratio<br/>(params_aux)"]
    MaxLimit["max_time_limit<br/>(params_aux)"]
    MinLimit["min_time_limit<br/>(params_aux)"]
    
    Adjusted1["Adjusted = <br/>time_limit * ratio"]
    Adjusted2["Adjusted = <br/>min(Adjusted, max_time_limit)"]
    Final["Final = <br/>max(Adjusted, min_time_limit)"]
    
    UserTimeLimit --> Adjusted1
    Ratio --> Adjusted1
    Adjusted1 --> Adjusted2
    MaxLimit --> Adjusted2
    Adjusted2 --> Final
    MinLimit --> Final
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:509-516]()

### Time Tracking During Training

Models track time consumption throughout the training process:

```mermaid
sequenceDiagram
    participant Fit as _fit()
    participant Preprocess as preprocess()
    participant Train as Model Training
    participant ES as Early Stopping
    
    Note over Fit: start_time = time.time()
    Fit->>Preprocess: Preprocess data
    Note over Fit: time_elapsed = time.time() - start_time
    Note over Fit: time_left = time_limit - time_elapsed
    
    alt time_left <= threshold * time_limit
        Fit->>Fit: raise TimeLimitExceeded
    end
    
    Fit->>Train: Train with time_left
    
    loop Each Iteration/Epoch
        Train->>ES: Check time_left
        alt time_left <= 0
            ES->>Train: Stop training
        end
    end
```

Common patterns in model implementations:

1. **Preprocessing time budget**: Reserve 40-60% of time for preprocessing
2. **Incremental training**: Split training into chunks to check time limits
3. **Early stopping with time**: Combine metric-based and time-based stopping

**Sources:** [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:373-380](), [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py:262-269]()

### TimeLimitExceeded Exception

The `TimeLimitExceeded` exception signals that a model cannot complete training within the remaining time:

```python
from autogluon.core.utils.exceptions import TimeLimitExceeded

if time_left <= time_limit * 0.4:
    raise TimeLimitExceeded
```

This exception is caught by higher-level training orchestration to gracefully handle time constraints.

**Sources:** [core/src/autogluon/core/utils/exceptions.py:31-35](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:275-278]()

---

## Resource Allocation

Models specify their CPU and GPU requirements through three methods:

### Resource Requirement Methods

```mermaid
classDiagram
    class AbstractModel {
        +get_minimum_resources(is_gpu_available) dict
        +_get_maximum_resources() dict
        +_get_default_resources() tuple
    }
    
    class LGBModel {
        +_get_default_resources() tuple
    }
    
    class CatBoostModel {
        +get_minimum_resources(is_gpu_available) dict
        +_get_default_resources() tuple
    }
    
    class XGBoostModel {
        +get_minimum_resources(is_gpu_available) dict
        +_get_default_resources() tuple
    }
    
    class KNNModel {
        +_get_maximum_resources() dict
        +_get_default_resources() tuple
    }
    
    AbstractModel <|-- LGBModel
    AbstractModel <|-- CatBoostModel
    AbstractModel <|-- XGBoostModel
    AbstractModel <|-- KNNModel
```

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:122-125]()

### Resource Specifications by Model

| Model | Minimum CPU | Minimum GPU | Maximum CPU | Maximum GPU | Default Strategy |
|-------|------------|-------------|-------------|-------------|------------------|
| LightGBM | 1 | - | - | - | Physical cores |
| CatBoost | 1 | 0.5 (if available) | - | - | Physical cores |
| XGBoost | 1 | 0.5 (if available) | - | - | Physical cores |
| RandomForest | 1 | - | - | 0 | Physical cores |
| KNN | 1 | - | 32 | 0 | All CPUs (capped at 32) |
| NeuralNetTorch | 1 | - | - | - | num_cpus from fit args |
| NeuralNetFastAI | 1 | - | - | - | num_cpus from fit args |

The KNN model caps CPU usage at 32 to avoid OpenBLAS errors:

```python
def _get_maximum_resources(self):
    return {
        "num_cpus": 32,  # Avoid OpenBLAS threading issues
        "num_gpus": 0,
    }
```

**Sources:** [tabular/src/autogluon/tabular/models/knn/knn_model.py:291-297](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:413-426](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:360-373]()

### CPU Detection Strategy

Models use `ResourceManager.get_cpu_count()` with `only_physical_cores=True` to avoid hyperthreading overhead:

```python
from autogluon.common.utils.resource_utils import ResourceManager

num_cpus = ResourceManager.get_cpu_count(only_physical_cores=True)
```

This typically results in faster training compared to using logical cores.

**Sources:** [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:422-426](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:369-373]()

### GPU Handling

GPU support varies by model and requires specific configurations:

```mermaid
graph TD
    NumGPUs["num_gpus parameter"]
    CheckAvail{"GPU available?"}
    
    LGB["LightGBM:<br/>device='gpu'"]
    CAT["CatBoost:<br/>task_type='GPU'"]
    XGB["XGBoost:<br/>device='cuda:0'"]
    NN["NeuralNet:<br/>torch.device('cuda')"]
    
    CPU["Fallback to CPU"]
    
    NumGPUs --> CheckAvail
    CheckAvail -->|Yes, LGB| LGB
    CheckAvail -->|Yes, CAT| CAT
    CheckAvail -->|Yes, XGB| XGB
    CheckAvail -->|Yes, NN| NN
    CheckAvail -->|No| CPU
    
    LGB --> Warn["Log GPU warning<br/>(may hurt quality)"]
    CAT --> Warn2["Log GPU warning<br/>(experimental)"]
```

**Important Notes:**
- GPU training may negatively impact model quality (especially for LightGBM)
- CatBoost GPU support is experimental
- XGBoost GPU requires special installation
- Neural networks benefit most from GPU acceleration

**Sources:** [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:229-238](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:220-228](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:168-173](), [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py:104-128]()

---

## Bagged Ensemble Resource Management

`BaggedEnsembleModel` aggregates resource requirements from child models:

```mermaid
graph TB
    BaggedModel["BaggedEnsembleModel"]
    ChildModel["Child Model Base"]
    
    BaggedModel -->|"get_minimum_resources()"| ChildModel
    BaggedModel -->|"can_estimate_memory_usage_static_child()"| ChildModel
    
    ChildMin["Child Minimum Resources"]
    ChildMemEst["Child Memory Estimate"]
    
    ChildModel --> ChildMin
    ChildModel --> ChildMemEst
    
    BaggedMin["Bagged Minimum:<br/>Same as child"]
    BaggedMemEst["Bagged Memory:<br/>estimate_memory_usage_static_child()"]
    
    ChildMin --> BaggedMin
    ChildMemEst --> BaggedMemEst
```

The bagged model queries the base model's resource capabilities rather than implementing its own:

```python
def get_minimum_resources(self, is_gpu_available=False):
    return self._get_model_base().get_minimum_resources(is_gpu_available)

def can_estimate_memory_usage_static_child(self):
    return self._get_model_base().can_estimate_memory_usage_static()
```

**Sources:** [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:185-196](), [core/src/autogluon/core/models/abstract/abstract_model.py:482-487]()

---

## Configuration Tags

Models use tags to declare their capabilities:

```mermaid
graph LR
    ClassTags["_class_tags()"]
    MoreTags["_more_tags()"]
    GetTags["_get_tags()"]
    
    ClassTags --> GetTags
    MoreTags --> GetTags
    
    CanEstMem["can_estimate_memory_usage_static"]
    ValidOOF["valid_oof"]
    CanRefitFull["can_refit_full"]
    
    GetTags --> CanEstMem
    GetTags --> ValidOOF
    GetTags --> CanRefitFull
```

Key tags for resource management:

| Tag | Type | Description | Example Models |
|-----|------|-------------|----------------|
| `can_estimate_memory_usage_static` | class | Model implements static memory estimation | LGB, CAT, XGB, RF, KNN |
| `can_refit_full` | instance | Model can be refit on full data without validation | LGB, CAT, XGB, KNN, LR |
| `valid_oof` | instance | Model can generate out-of-fold predictions | RF, KNN |

**Sources:** [core/src/autogluon/core/models/abstract/abstract_model.py:70-110](), [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:433-437](), [tabular/src/autogluon/tabular/models/rf/rf_model.py:366-368]()

---

# Page: Ensemble Methods

# Ensemble Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/autogluon/core/models/abstract/abstract_model.py](core/src/autogluon/core/models/abstract/abstract_model.py)
- [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py](core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py)
- [core/src/autogluon/core/trainer/abstract_trainer.py](core/src/autogluon/core/trainer/abstract_trainer.py)
- [core/src/autogluon/core/utils/utils.py](core/src/autogluon/core/utils/utils.py)
- [tabular/src/autogluon/tabular/learner/abstract_learner.py](tabular/src/autogluon/tabular/learner/abstract_learner.py)
- [tabular/src/autogluon/tabular/learner/default_learner.py](tabular/src/autogluon/tabular/learner/default_learner.py)
- [tabular/src/autogluon/tabular/models/catboost/catboost_model.py](tabular/src/autogluon/tabular/models/catboost/catboost_model.py)
- [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py](tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py)
- [tabular/src/autogluon/tabular/models/knn/knn_model.py](tabular/src/autogluon/tabular/models/knn/knn_model.py)
- [tabular/src/autogluon/tabular/models/lgb/lgb_model.py](tabular/src/autogluon/tabular/models/lgb/lgb_model.py)
- [tabular/src/autogluon/tabular/models/lr/lr_model.py](tabular/src/autogluon/tabular/models/lr/lr_model.py)
- [tabular/src/autogluon/tabular/models/rf/rf_model.py](tabular/src/autogluon/tabular/models/rf/rf_model.py)
- [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py](tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py)
- [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py](tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py)
- [tabular/src/autogluon/tabular/predictor/predictor.py](tabular/src/autogluon/tabular/predictor/predictor.py)
- [tabular/src/autogluon/tabular/trainer/abstract_trainer.py](tabular/src/autogluon/tabular/trainer/abstract_trainer.py)
- [tabular/src/autogluon/tabular/trainer/auto_trainer.py](tabular/src/autogluon/tabular/trainer/auto_trainer.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets.py](tabular/src/autogluon/tabular/trainer/model_presets/presets.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py](tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py)
- [tabular/tests/unittests/test_tabular.py](tabular/tests/unittests/test_tabular.py)

</details>



This document covers AutoGluon's ensemble model implementations, which combine multiple base models to improve prediction performance through bagging, stacking, and weighted combination techniques. For information about individual model types used within ensembles, see [Tabular Models](#3.1). For the overall training orchestration that manages ensembles, see [Core Architecture](#2).

## Overview

AutoGluon's ensemble system centers on the `BaggedEnsembleModel` class, which implements bootstrap aggregating (bagging) and serves as the foundation for multi-layer model combination. The ensemble system integrates with `AbstractTabularTrainer` to orchestrate complex training workflows involving multiple model layers and combination strategies.

### Core Ensemble Architecture

```mermaid
graph TD
    AbstractModel["AbstractModel<br/>Base model interface"]
    BaggedEnsembleModel["BaggedEnsembleModel<br/>K-fold bagging implementation"]
    AbstractTabularTrainer["AbstractTabularTrainer<br/>Multi-layer orchestration"]
    
    AbstractModel --> BaggedEnsembleModel
    
    subgraph "Ensemble Components"
        ChildModels["Child Models<br/>models: list[AbstractModel]"]
        OOFPreds["OOF Predictions<br/>_oof_pred_proba: ndarray"]
        CVSplitter["CVSplitter<br/>Cross-validation splitting"]
        FoldStrategy["FoldFittingStrategy<br/>Training orchestration"]
    end
    
    BaggedEnsembleModel --> ChildModels
    BaggedEnsembleModel --> OOFPreds
    BaggedEnsembleModel --> CVSplitter
    BaggedEnsembleModel --> FoldStrategy
    
    AbstractTabularTrainer --> BaggedEnsembleModel
    AbstractTabularTrainer -.-> WeightedEnsemble["Weighted Ensemble<br/>Final layer combination"]
```

Sources: [core/src/autogluon/core/models/abstract/abstract_model.py:169-207](), [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:43-101](), [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:71-137]()

### Ensemble Implementation Types

| Component | Implementation | Key Methods |
|-----------|----------------|-------------|
| `BaggedEnsembleModel` | Bootstrap aggregating with K-fold CV | `_fit()`, `predict_proba_children()`, `_get_cv_splitter()` |
| `AbstractTabularTrainer` | Multi-layer stacking orchestration | `_train_multi_and_ensemble()`, `fit_level()` |
| `FoldFittingStrategy` | Parallel/distributed fold training | `schedule_fold_model_fit()`, `after_all_folds_scheduled()` |
| Weighted Ensemble | Final layer model combination | Implemented in trainer's ensemble logic |

## Bagged Ensemble Models

The `BaggedEnsembleModel` implements bootstrap aggregating (bagging) by training multiple instances of the same model type on different subsets of the training data. This is the foundation for all ensemble methods in AutoGluon.

### Bagging Workflow

```mermaid
graph TD
    TD["Training Data<br/>📊 X, y"]
    CV["CVSplitter<br/>✂️ K-fold splitting"]
    
    TD --> CV
    CV --> F1["Fold 1<br/>Train: 80%<br/>Val: 20%"]
    CV --> F2["Fold 2<br/>Train: 80%<br/>Val: 20%"]
    CV --> F3["Fold 3<br/>Train: 80%<br/>Val: 20%"]
    CV --> FN["Fold N<br/>Train: 80%<br/>Val: 20%"]
    
    F1 --> M1["Model 1<br/>🤖 Child model"]
    F2 --> M2["Model 2<br/>🤖 Child model"]
    F3 --> M3["Model 3<br/>🤖 Child model"]
    FN --> MN["Model N<br/>🤖 Child model"]
    
    M1 --> OOF["Out-of-fold predictions<br/>📈 _oof_pred_proba"]
    M2 --> OOF
    M3 --> OOF
    MN --> OOF
    
    M1 --> PRED["Final prediction<br/>🎯 Average/Vote"]
    M2 --> PRED
    M3 --> PRED
    MN --> PRED
```

Sources: [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:226-421](), [core/src/autogluon/core/utils/utils.py:39-153]()

### Key Components

The `BaggedEnsembleModel` manages several critical components:

**Model Storage and Management**
- `models`: List of trained child models [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:76]()
- `_oof_pred_proba`: Out-of-fold prediction probabilities [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:77]()
- `_n_repeats_finished`: Number of completed bagging rounds [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:80]()
- `_k_fold_end`: Current fold position in training [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:81]()

**Cross-Validation Configuration**
- `_get_cv_splitter()`: Creates `CVSplitter` for data splitting [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:219-228]()
- `is_stratified()`: Controls stratified splitting for classification [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:135-150]()
- `is_binned()`: Controls binned stratification for regression [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:152-160]()

**Training State Management**
- `_n_repeats`: Number of repeats with at least 1 model fit [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:79]()
- `_k_per_n_repeat`: K-fold values used for each repeat [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:83]()
- `_cv_splitters`: CV splitter instances for each repeat [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py:91]()

## Multi-Layer Stacking

The `AbstractTabularTrainer` implements multi-layer stacking by orchestrating training across multiple levels, where higher-level models use predictions from lower-level models as additional features.

### Stacking Implementation in Trainer

```mermaid
graph TD
    TrainMultiEnsemble["_train_multi_and_ensemble()<br/>Main orchestration method"]
    
    TrainMultiEnsemble --> Level1["fit_level(level=1)<br/>Base model training"]
    TrainMultiEnsemble --> Level2["fit_level(level=2)<br/>Stacker training"]
    TrainMultiEnsemble --> Level3["fit_level(level=3)<br/>Meta-ensemble training"]
    
    subgraph "Level 1 - Base Models"
        BaggedLGB["LightGBM_BAG_L1<br/>BaggedEnsembleModel"]
        BaggedCAT["CatBoost_BAG_L1<br/>BaggedEnsembleModel"]
        BaggedNN["NeuralNet_BAG_L1<br/>BaggedEnsembleModel"]
    end
    
    subgraph "Feature Construction"
        GetOOF["get_model_pred_proba_dict()<br/>Collect OOF predictions"]
        StackFeatures["Stack feature construction<br/>Combine with original features"]
    end
    
    subgraph "Level 2 - Stackers"
        StackerLGB["LightGBM_BAG_L2<br/>BaggedEnsembleModel + stack features"]
        StackerCAT["CatBoost_BAG_L2<br/>BaggedEnsembleModel + stack features"]
    end
    
    Level1 --> BaggedLGB
    Level1 --> BaggedCAT
    Level1 --> BaggedNN
    
    BaggedLGB --> GetOOF
    BaggedCAT --> GetOOF
    BaggedNN --> GetOOF
    
    GetOOF --> StackFeatures
    StackFeatures --> Level2
    
    Level2 --> StackerLGB
    Level2 --> StackerCAT
```

Sources: [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:1434-1490](), [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:1896-1950]()

### Stack Feature Construction

The trainer constructs stack features from out-of-fold predictions:

**OOF Prediction Collection**
- `get_model_pred_proba_dict()`: Collects predictions from base models for feature construction [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:2280-2320]()
- `get_model_oof()`: Retrieves out-of-fold predictions for individual models [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:2372-2395]()

**Stack Level Management**
- `num_stack_levels`: Maximum number of stacking layers [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:1434-1490]()
- `_get_models_level()`: Gets models at specific training level [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:2997-3002]()
- Model naming with level suffixes (e.g., `_L1`, `_L2`) to track layer membership

**Feature Metadata Handling**
- Stack features use `S_STACK` special type for identification
- Combined with original features for stacker model training
- Feature metadata updated to reflect stack feature additions

## Weighted Ensemble Implementation

The trainer implements weighted ensemble as the final layer in multi-layer stacking, combining predictions from all previous layer models using learned weights.

### Weighted Ensemble Training

```mermaid
graph TD
    FitWeightedEnsemble["fit_weighted_ensemble=True<br/>Enable final ensemble layer"]
    
    FitWeightedEnsemble --> GetBasePreds["get_model_pred_proba_dict()<br/>Collect all model predictions"]
    GetBasePreds --> CreateEnsemble["construct_model_templates()<br/>Create ensemble model templates"]
    
    subgraph "Ensemble Model Creation"
        WeightedTemplate["Weighted ensemble template<br/>From model presets"]
        EnsembleTraining["Standard bagged training<br/>BaggedEnsembleModel wrapper"]
    end
    
    CreateEnsemble --> WeightedTemplate
    WeightedTemplate --> EnsembleTraining
    
    subgraph "Prediction Combination"
        ModelPreds["Base Model Predictions<br/>[LightGBM, CatBoost, NeuralNet, etc.]"]
        WeightLearning["Weight Learning<br/>Optimize combination weights"]
        FinalPreds["Final Ensemble Predictions<br/>Weighted combination"]
    end
    
    EnsembleTraining --> ModelPreds
    ModelPreds --> WeightLearning
    WeightLearning --> FinalPreds
```

Sources: [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:1551-1610](), [tabular/src/autogluon/tabular/predictor/predictor.py:407-408]()

### Weighted Ensemble Configuration

The weighted ensemble is controlled through predictor parameters:

**Ensemble Control Parameters**
- `fit_weighted_ensemble`: Enables weighted ensemble as final layer [tabular/src/autogluon/tabular/predictor/predictor.py:407]()
- `fit_full_last_level_weighted_ensemble`: Controls refit behavior [tabular/src/autogluon/tabular/predictor/predictor.py:408]()
- `full_weighted_ensemble_additionally`: Additional ensemble training [tabular/src/autogluon/tabular/predictor/predictor.py:409]()

**Implementation Details**
- Weighted ensemble models are created using standard model template system
- Training uses same `BaggedEnsembleModel` wrapper as other models
- Ensemble receives all base model predictions as input features
- Final model selection chooses best performing ensemble variant

## Fold Fitting Strategies

AutoGluon provides multiple strategies for training ensemble folds, allowing optimization for different computational environments.

### Strategy Architecture

```mermaid
graph TD
    AFS["AbstractFoldFittingStrategy<br/>🔄 Base strategy interface"]
    
    AFS --> SLFS["SequentialLocalFoldFittingStrategy<br/>📝 Train folds one by one"]
    AFS --> PLFS["ParallelLocalFoldFittingStrategy<br/>🔀 Local parallel execution"]
    AFS --> PDFS["ParallelDistributedFoldFittingStrategy<br/>🌐 Ray distributed training"]
    
    subgraph "Strategy Selection"
        SEQ["Sequential<br/>💻 Single process"]
        PAR["Parallel Local<br/>🔧 Multiprocessing"]
        DIST["Distributed<br/>☁️ Ray cluster"]
    end
    
    SLFS --> SEQ
    PLFS --> PAR
    PDFS --> DIST
```

Sources: [core/src/autogluon/core/models/ensemble/fold_fitting_strategy.py:38-61](), [core/src/autogluon/core/models/ensemble/fold_fitting_strategy.py:315-335]()

### Strategy Selection Logic

The choice of fitting strategy depends on several factors:

**Resource Requirements**
- Model memory usage and CPU/GPU requirements
- Available system resources [core/src/autogluon/core/models/ensemble/fold_fitting_strategy.py:163-167]()

**Execution Environment**
- Local machine vs distributed cluster
- Ray availability for distributed training [core/src/autogluon/core/models/ensemble/fold_fitting_strategy.py:776-850]()

## Integration with Trainer

The ensemble system integrates with AutoGluon's training infrastructure through the `AbstractTabularTrainer`.

### Training Pipeline Integration

```mermaid
graph TD
    fit["fit()<br/>AutoTrainer main entry point"]
    
    fit --> TrainMultiEnsemble["_train_multi_and_ensemble()<br/>Core training orchestration"]
    fit --> ConstructTemplates["construct_model_templates()<br/>Create model instances"]
    
    TrainMultiEnsemble --> FitLevel1["fit_level(level=1)<br/>Train base models"]
    TrainMultiEnsemble --> FitLevel2["fit_level(level=2)<br/>Train stacker models"]
    TrainMultiEnsemble --> FitWeighted["fit_weighted_ensemble<br/>Train final ensemble"]
    
    subgraph "Model Creation Pipeline"
        GetPresetModels["get_preset_models()<br/>Model factory from presets"]
        ModelFactory["model_factory()<br/>Instantiate specific models"]
        CleanModelCfg["clean_model_cfg()<br/>Process model configuration"]
    end
    
    ConstructTemplates --> GetPresetModels
    GetPresetModels --> ModelFactory
    ModelFactory --> CleanModelCfg
    
    subgraph "Level Training Details"
        FitSingle["fit_single()<br/>Individual model training"]
        FitBags["fit_bags()<br/>Bagged ensemble training"]
        SaveModel["save_model()<br/>Persist trained models"]
    end
    
    FitLevel1 --> FitBags
    FitLevel2 --> FitBags
    FitBags --> FitSingle
    FitSingle --> SaveModel
```

Sources: [tabular/src/autogluon/tabular/trainer/auto_trainer.py:42-152](), [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:1434-1490](), [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:70-165]()

### Ensemble Configuration Parameters

**Bagging Configuration**
- `num_bag_folds`: Number of folds for bagging (k_fold parameter) [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:108-113]()
- `num_bag_sets`: Number of bagging repeats (n_repeats parameter) [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:114]()

**Stacking Configuration**
- `num_stack_levels`: Maximum stacking layers [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:1434-1490]()
- `dynamic_stacking`: Adaptive layer determination [tabular/src/autogluon/tabular/predictor/predictor.py:410]()

**Ensemble Selection**
- `fit_weighted_ensemble`: Enable final weighted ensemble [tabular/src/autogluon/tabular/predictor/predictor.py:407]()

Sources: [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:141-174](), [tabular/src/autogluon/tabular/predictor/predictor.py:396-418]()

---

# Page: TabularPredictor

# TabularPredictor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/autogluon/core/trainer/abstract_trainer.py](core/src/autogluon/core/trainer/abstract_trainer.py)
- [core/src/autogluon/core/utils/utils.py](core/src/autogluon/core/utils/utils.py)
- [tabular/src/autogluon/tabular/learner/abstract_learner.py](tabular/src/autogluon/tabular/learner/abstract_learner.py)
- [tabular/src/autogluon/tabular/learner/default_learner.py](tabular/src/autogluon/tabular/learner/default_learner.py)
- [tabular/src/autogluon/tabular/predictor/predictor.py](tabular/src/autogluon/tabular/predictor/predictor.py)
- [tabular/src/autogluon/tabular/trainer/abstract_trainer.py](tabular/src/autogluon/tabular/trainer/abstract_trainer.py)
- [tabular/src/autogluon/tabular/trainer/auto_trainer.py](tabular/src/autogluon/tabular/trainer/auto_trainer.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets.py](tabular/src/autogluon/tabular/trainer/model_presets/presets.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py](tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py)
- [tabular/tests/unittests/test_tabular.py](tabular/tests/unittests/test_tabular.py)

</details>



## Purpose and Scope

`TabularPredictor` is AutoGluon's primary user-facing API for automated machine learning on tabular data. It provides a high-level interface for training and deploying models across classification (binary, multiclass) and regression tasks. This document covers the `TabularPredictor` architecture, its three-layer design (predictor-learner-trainer), data processing pipeline, model training workflow, and prediction mechanisms.

For information about the specific tabular models trained by TabularPredictor, see [Tabular Models](#3.2). For the core abstractions shared across all predictor types, see [Model Interface and Abstraction](#2.1) and [Ensemble Methods](#2.3).

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:87-196]()

---

## Architecture Overview

TabularPredictor follows a three-layer architectural pattern that separates concerns between user interaction, data processing, and model training.

### Three-Layer Design

```mermaid
graph TD
    User["User Code"]
    
    subgraph "Layer 1: User Interface"
        TP["TabularPredictor<br/>tabular/predictor/predictor.py<br/>- fit()<br/>- predict()<br/>- predict_proba()<br/>- leaderboard()"]
    end
    
    subgraph "Layer 2: Data Processing & Orchestration"
        AL["AbstractTabularLearner<br/>tabular/learner/abstract_learner.py"]
        DL["DefaultLearner<br/>tabular/learner/default_learner.py<br/>- general_data_processing()<br/>- fit_transform_features()"]
    end
    
    subgraph "Layer 3: Model Training"
        AT["AbstractTabularTrainer<br/>tabular/trainer/abstract_trainer.py"]
        AutoT["AutoTrainer<br/>tabular/trainer/auto_trainer.py<br/>- train_multi_levels()<br/>- construct_model_templates()"]
    end
    
    subgraph "Supporting Components"
        FG["PipelineFeatureGenerator<br/>autogluon.features"]
        LC["LabelCleaner<br/>autogluon.core.data"]
        Models["Model Instances<br/>GBM, CAT, XGB, NN, etc."]
    end
    
    User --> TP
    TP --> AL
    AL --> DL
    DL --> AT
    AT --> AutoT
    
    DL --> FG
    DL --> LC
    AutoT --> Models
    
    style TP fill:#e1f5ff
    style DL fill:#ffe1e1
    style AutoT fill:#fff4e1
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:93-196](), [tabular/src/autogluon/tabular/learner/abstract_learner.py:37-109](), [tabular/src/autogluon/tabular/trainer/auto_trainer.py:16-41]()

---

## Core Components

### TabularPredictor Class

`TabularPredictor` is the main entry point that users interact with. It manages the lifecycle of the predictor, handles serialization, and delegates actual work to the learner.

**Key Responsibilities:**
- Initialize with problem configuration (`label`, `problem_type`, `eval_metric`, `path`)
- Validate and process user inputs
- Delegate training to learner via `fit()`
- Provide prediction interfaces: `predict()`, `predict_proba()`, `predict_multi()`
- Expose model introspection: `leaderboard()`, `feature_importance()`, `model_info()`
- Handle advanced operations: `refit_full()`, `distill()`, `clone()`, `compile()`

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `_learner` | `AbstractTabularLearner` | The learner instance that handles data processing and training |
| `_trainer` | `AbstractTabularTrainer` | Cached reference to the trainer (accessed via learner) |
| `label` | `str` | Name of the target column |
| `problem_type` | `str` | One of: 'binary', 'multiclass', 'regression', 'quantile' |
| `eval_metric` | `Scorer` | Metric used for model evaluation and selection |
| `sample_weight` | `str` | Column name for sample weights (optional) |
| `_decision_threshold` | `float` | Decision threshold for binary classification |

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:93-261](), [tabular/src/autogluon/tabular/predictor/predictor.py:262-336]()

### Learner Layer

The learner layer handles data preprocessing, feature generation, label cleaning, and trainer instantiation.

```mermaid
classDiagram
    class AbstractTabularLearner {
        +path_context: str
        +label: str
        +problem_type: str
        +eval_metric: Scorer
        +feature_generator: PipelineFeatureGenerator
        +label_cleaner: LabelCleaner
        +cleaner: Cleaner
        +fit(X, X_val)
        +predict_proba(X, model, transform_features)
        +predict(X, model, decision_threshold)
        +transform_features(X)
    }
    
    class DefaultLearner {
        +trainer_type: type
        +class_weights: dict
        +_time_fit_total: float
        +_fit(X, X_val, holdout_frac, num_bag_folds, time_limit)
        +general_data_processing(X, X_val, X_test)
        +fit_transform_features(X, y)
        +load_trainer() AbstractTabularTrainer
        +save_trainer(trainer)
    }
    
    AbstractTabularLearner <|-- DefaultLearner
    
    DefaultLearner --> "creates" AbstractTabularTrainer
    DefaultLearner --> "uses" PipelineFeatureGenerator
    DefaultLearner --> "uses" LabelCleaner
```

**Key Methods:**
- `_fit()`: Main training orchestration method
- `general_data_processing()`: Handles data cleaning, label transformation, train/val splitting
- `fit_transform_features()`: Applies feature generation pipeline
- `predict_proba()` / `predict()`: Forward predictions through feature generator and trainer
- `transform_features()`: Applies feature transformations without training

**Sources:** [tabular/src/autogluon/tabular/learner/abstract_learner.py:37-157](), [tabular/src/autogluon/tabular/learner/default_learner.py:30-217]()

### Trainer Layer

The trainer layer manages model instantiation, training, ensemble construction, and model graph dependencies.

```mermaid
classDiagram
    class AbstractTrainer~ModelTypeT~ {
        +path: str
        +low_memory: bool
        +save_data: bool
        +models: dict[str, Any]
        +model_graph: nx.DiGraph
        +model_best: str
        +get_model_names() list[str]
        +load_model(model_name) ModelTypeT
        +save_model(model)
        +get_model_attribute(model, attribute)
    }
    
    class AbstractTabularTrainer {
        +problem_type: str
        +feature_metadata: FeatureMetadata
        +eval_metric: Scorer
        +num_classes: int
        +quantile_levels: list[float]
        +bagged_mode: bool
        +k_fold: int
        +n_repeats: int
        +sample_weight: str
        +fit(X, y, hyperparameters, X_val, y_val)
        +train_multi_levels(X, y, hyperparameters, level_start, level_end)
        +construct_model_templates(hyperparameters)
        +predict(X, model)
    }
    
    class AutoTrainer {
        +construct_model_templates(hyperparameters)
        +construct_model_templates_distillation(hyperparameters)
        +fit(X, y, hyperparameters, num_stack_levels)
    }
    
    AbstractTrainer~AbstractModel~ <|-- AbstractTabularTrainer
    AbstractTabularTrainer <|-- AutoTrainer
```

**Key Data Structures:**
- `model_graph`: NetworkX DiGraph storing model dependencies and metadata
- `models`: Dict of in-memory model instances (when `low_memory=False`)
- `_models_failed_to_train_errors`: Dict tracking model training failures

**Sources:** [core/src/autogluon/core/trainer/abstract_trainer.py:16-194](), [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:70-266](), [tabular/src/autogluon/tabular/trainer/auto_trainer.py:16-207]()

---

## Data Flow and Processing Pipeline

### Training Data Flow

```mermaid
graph TB
    RawData["Raw DataFrame<br/>with label column"]
    
    subgraph "Predictor Layer"
        ValidateInput["Validate Inputs<br/>predictor.py:fit()"]
    end
    
    subgraph "Learner Layer: Data Processing"
        InferProblem["Infer Problem Type<br/>default_learner.py:_fit()"]
        CheckNonFinite["Check Non-Finite Values<br/>default_learner.py:_check_for_non_finite_values()"]
        CleanData["Clean Data<br/>Cleaner.fit_transform()"]
        ExtractLabel["Extract Label Column<br/>abstract_learner.py:extract_label()"]
        CleanLabel["Clean Labels<br/>LabelCleaner.construct()"]
        HandleWeights["Handle Sample Weights<br/>default_learner.py:set_predefined_weights()"]
        GenFeatures["Generate Features<br/>PipelineFeatureGenerator.fit_transform()"]
        TrainValSplit["Train/Val Split<br/>(if X_val not provided)"]
    end
    
    subgraph "Trainer Layer: Model Training"
        ConstructTemplates["Construct Model Templates<br/>auto_trainer.py:construct_model_templates()"]
        TrainModels["Train Models<br/>abstract_trainer.py:train_multi_levels()"]
        BuildEnsemble["Build Ensemble<br/>StackerEnsembleModel, WeightedEnsemble"]
    end
    
    subgraph "Output"
        SavedPredictor["Saved Predictor<br/>predictor.pkl<br/>learner.pkl<br/>trainer.pkl<br/>models/"]
    end
    
    RawData --> ValidateInput
    ValidateInput --> InferProblem
    InferProblem --> CheckNonFinite
    CheckNonFinite --> CleanData
    CleanData --> ExtractLabel
    ExtractLabel --> CleanLabel
    CleanLabel --> HandleWeights
    HandleWeights --> GenFeatures
    GenFeatures --> TrainValSplit
    TrainValSplit --> ConstructTemplates
    ConstructTemplates --> TrainModels
    TrainModels --> BuildEnsemble
    BuildEnsemble --> SavedPredictor
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:425-447](), [tabular/src/autogluon/tabular/learner/default_learner.py:43-159](), [tabular/src/autogluon/tabular/learner/default_learner.py:219-343]()

### Prediction Data Flow

```mermaid
graph TB
    TestData["Test DataFrame<br/>(without label)"]
    
    subgraph "Predictor Layer"
        PredictCall["predict() or predict_proba()<br/>predictor.py"]
        CheckEmpty["Check for Empty Data"]
    end
    
    subgraph "Learner Layer"
        TransformFeatures["Transform Features<br/>feature_generator.transform()"]
        GetTrainer["Load Trainer<br/>learner.load_trainer()"]
    end
    
    subgraph "Trainer Layer"
        LoadModel["Load Model from Disk<br/>(if not in memory)"]
        ResolveGraph["Resolve Model Graph<br/>for stacked models"]
        PredictBase["Base Model Predict<br/>model.predict()"]
        PredictStack["Stacker Predict<br/>using base predictions"]
    end
    
    subgraph "Post-Processing"
        InverseTransform["Inverse Transform Labels<br/>label_cleaner.inverse_transform_proba()"]
        ApplyThreshold["Apply Decision Threshold<br/>(binary classification only)"]
        FormatOutput["Format as pandas/numpy"]
    end
    
    subgraph "Output"
        Predictions["Predictions<br/>Series or DataFrame"]
    end
    
    TestData --> PredictCall
    PredictCall --> CheckEmpty
    CheckEmpty --> TransformFeatures
    TransformFeatures --> GetTrainer
    GetTrainer --> LoadModel
    LoadModel --> ResolveGraph
    ResolveGraph --> PredictBase
    PredictBase --> PredictStack
    PredictStack --> InverseTransform
    InverseTransform --> ApplyThreshold
    ApplyThreshold --> FormatOutput
    FormatOutput --> Predictions
```

**Sources:** [tabular/src/autogluon/tabular/learner/abstract_learner.py:177-230](), [tabular/src/autogluon/tabular/learner/abstract_learner.py:232-283](), [core/src/autogluon/core/trainer/abstract_trainer.py:132-148]()

---

## Model Management and Configuration

### Hyperparameter Configuration

TabularPredictor accepts hyperparameters in multiple formats, which are processed through a preset system.

**Hyperparameter Format Options:**

| Format | Description | Example |
|--------|-------------|---------|
| String preset | Named configuration | `'default'`, `'zeroshot'`, `'light'`, `'multimodal'` |
| Dict (simple) | Single config per model | `{'GBM': {...}, 'CAT': {...}}` |
| Dict (list) | Multiple configs per model | `{'GBM': [{...}, {...}]}` |
| Dict (multi-level) | Stack-level specific | `{1: {'GBM': {...}}, 2: {'CAT': {...}}}` |

**Processing Pipeline:**

```mermaid
graph LR
    UserHP["User Hyperparameters<br/>fit(hyperparameters=...)"]
    
    subgraph "Processing"
        ApplyPresets["Apply Presets<br/>@apply_presets decorator<br/>presets_configs.py"]
        ProcessHP["Process Hyperparameters<br/>process_hyperparameters()<br/>trainer/utils.py"]
        GetPresetModels["Get Preset Models<br/>get_preset_models()<br/>trainer/model_presets/presets.py"]
        CleanModelCfg["Clean Model Config<br/>clean_model_cfg()"]
        ModelFactory["Model Factory<br/>model_factory()"]
    end
    
    subgraph "Output"
        ModelTemplates["List of Model Templates<br/>with hyperparameters"]
    end
    
    UserHP --> ApplyPresets
    ApplyPresets --> ProcessHP
    ProcessHP --> GetPresetModels
    GetPresetModels --> CleanModelCfg
    CleanModelCfg --> ModelFactory
    ModelFactory --> ModelTemplates
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:425-447](), [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:70-175](), [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:284-364]()

### Model Configuration Structure

Each model configuration includes standard hyperparameters plus special `ag_args` directives:

```python
model_config = {
    # Standard hyperparameters (model-specific)
    'num_boost_round': 1000,
    'learning_rate': 0.1,
    
    # AutoGluon-specific arguments
    'ag_args': {
        'name': 'LightGBM_Custom',          # Override default name
        'name_prefix': 'Prefix_',           # Name prefix
        'name_suffix': '_Suffix',           # Name suffix
        'priority': 100,                     # Training priority (higher = earlier)
        'problem_types': ['binary', 'multiclass'],  # Valid problem types
        'disable_in_hpo': False,             # Whether to disable in HPO
        'valid_stacker': True,               # Can be used in stacking
        'valid_base': True,                  # Can be used as base model
        'hyperparameter_tune_kwargs': {...} # HPO configuration
    },
    
    # Ensemble-specific arguments (for bagged models)
    'ag_args_ensemble': {
        'fold_fitting_strategy': 'sequential_local'  # or 'parallel_local'
    },
    
    # Fit-time arguments
    'ag_args_fit': {
        'time_limit': 600
    }
}
```

**Valid `ag_args` Keys:**

| Key | Type | Description |
|-----|------|-------------|
| `name` | `str` | Full model name (overrides all other naming) |
| `name_main` | `str` | Main part of the name (default: model class name) |
| `name_prefix` | `str` | Prefix to prepend to name |
| `name_suffix` | `str` | Suffix to append to name |
| `name_bag_suffix` | `str` | Suffix for bagged version (default: `'_BAG'`) |
| `model_type` | `str` or `type` | Model class or key (e.g., `'GBM'`, `LGBModel`) |
| `priority` | `int` | Training order priority (higher trains first) |
| `problem_types` | `list[str]` | Allowed problem types |
| `disable_in_hpo` | `bool` | Skip this model during hyperparameter optimization |
| `valid_stacker` | `bool` | Whether model can be used in stack levels > 1 |
| `valid_base` | `bool` | Whether model can be used in level 1 |
| `hyperparameter_tune_kwargs` | `dict` | Configuration for HPO |

**Sources:** [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:38-51](), [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:178-230](), [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:262-281]()

---

## Training Workflow

### Multi-Level Training Architecture

TabularPredictor supports multi-level stacking where models at level N use predictions from models at level N-1 as additional features.

```mermaid
graph TB
    subgraph "Input Data"
        XTrain["X_train"]
        yTrain["y_train"]
        XVal["X_val (optional)"]
        yVal["y_val (optional)"]
    end
    
    subgraph "Level 1: Base Models"
        L1M1["LightGBM_BAG_L1"]
        L1M2["CatBoost_BAG_L1"]
        L1M3["XGBoost_BAG_L1"]
        L1M4["NeuralNet_BAG_L1"]
        
        L1M1_OOF["OOF Predictions<br/>L1M1"]
        L1M2_OOF["OOF Predictions<br/>L1M2"]
        L1M3_OOF["OOF Predictions<br/>L1M3"]
        L1M4_OOF["OOF Predictions<br/>L1M4"]
    end
    
    subgraph "Level 2: Stack Models"
        L2M1["LightGBM_BAG_L2<br/>(uses L1 OOF + original features)"]
        L2M2["NeuralNet_BAG_L2<br/>(uses L1 OOF + original features)"]
        
        L2M1_OOF["OOF Predictions<br/>L2M1"]
        L2M2_OOF["OOF Predictions<br/>L2M2"]
    end
    
    subgraph "Level 3: Ensemble"
        WE["WeightedEnsemble_L3<br/>(combines L1 + L2 predictions)"]
    end
    
    XTrain --> L1M1
    XTrain --> L1M2
    XTrain --> L1M3
    XTrain --> L1M4
    yTrain --> L1M1
    yTrain --> L1M2
    yTrain --> L1M3
    yTrain --> L1M4
    
    L1M1 --> L1M1_OOF
    L1M2 --> L1M2_OOF
    L1M3 --> L1M3_OOF
    L1M4 --> L1M4_OOF
    
    L1M1_OOF --> L2M1
    L1M2_OOF --> L2M1
    L1M3_OOF --> L2M1
    L1M4_OOF --> L2M1
    XTrain --> L2M1
    yTrain --> L2M1
    
    L1M1_OOF --> L2M2
    L1M2_OOF --> L2M2
    L1M3_OOF --> L2M2
    L1M4_OOF --> L2M2
    XTrain --> L2M2
    yTrain --> L2M2
    
    L2M1 --> L2M1_OOF
    L2M2 --> L2M2_OOF
    
    L1M1_OOF --> WE
    L1M2_OOF --> WE
    L1M3_OOF --> WE
    L1M4_OOF --> WE
    L2M1_OOF --> WE
    L2M2_OOF --> WE
    yTrain --> WE
```

**Key Training Methods:**

| Method | Class | Description |
|--------|-------|-------------|
| `fit()` | `TabularPredictor` | Main entry point, delegates to learner |
| `_fit()` | `DefaultLearner` | Orchestrates data processing and trainer creation |
| `fit()` | `AutoTrainer` | Handles hyperparameter processing and delegates to `train_multi_levels()` |
| `train_multi_levels()` | `AbstractTabularTrainer` | Trains multiple stack levels sequentially |
| `train_single_full()` | `AbstractTabularTrainer` | Trains a single model on full training data |
| `_train_single()` | `AbstractTabularTrainer` | Core single-model training logic |

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:425-703](), [tabular/src/autogluon/tabular/learner/default_learner.py:43-178](), [tabular/src/autogluon/tabular/trainer/auto_trainer.py:42-166]()

### Bagging and K-Fold Cross-Validation

When `num_bag_folds >= 2`, TabularPredictor trains each model using k-fold bagging:

```mermaid
graph TB
    TrainData["Training Data"]
    
    subgraph "K-Fold Split (k=5)"
        Fold1["Fold 1"]
        Fold2["Fold 2"]
        Fold3["Fold 3"]
        Fold4["Fold 4"]
        Fold5["Fold 5"]
    end
    
    subgraph "Model Training"
        M1["Model on Folds 2,3,4,5<br/>(predict Fold 1)"]
        M2["Model on Folds 1,3,4,5<br/>(predict Fold 2)"]
        M3["Model on Folds 1,2,4,5<br/>(predict Fold 3)"]
        M4["Model on Folds 1,2,3,5<br/>(predict Fold 4)"]
        M5["Model on Folds 1,2,3,4<br/>(predict Fold 5)"]
    end
    
    subgraph "Aggregation"
        BaggedModel["BaggedEnsembleModel<br/>Contains 5 child models"]
        OOFPred["Out-of-Fold Predictions<br/>(full training set)"]
    end
    
    TrainData --> Fold1
    TrainData --> Fold2
    TrainData --> Fold3
    TrainData --> Fold4
    TrainData --> Fold5
    
    Fold2 --> M1
    Fold3 --> M1
    Fold4 --> M1
    Fold5 --> M1
    
    Fold1 --> M2
    Fold3 --> M2
    Fold4 --> M2
    Fold5 --> M2
    
    Fold1 --> M3
    Fold2 --> M3
    Fold4 --> M3
    Fold5 --> M3
    
    Fold1 --> M4
    Fold2 --> M4
    Fold3 --> M4
    Fold5 --> M4
    
    Fold1 --> M5
    Fold2 --> M5
    Fold3 --> M5
    Fold4 --> M5
    
    M1 --> BaggedModel
    M2 --> BaggedModel
    M3 --> BaggedModel
    M4 --> BaggedModel
    M5 --> BaggedModel
    
    M1 --> OOFPred
    M2 --> OOFPred
    M3 --> OOFPred
    M4 --> OOFPred
    M5 --> OOFPred
```

**Bagging Configuration:**

| Parameter | Location | Description |
|-----------|----------|-------------|
| `num_bag_folds` | `fit()` | Number of folds (k), must be >= 2 to enable bagging |
| `num_bag_sets` | `fit()` | Number of times to repeat bagging (default: 1) |
| `ag_args_ensemble.fold_fitting_strategy` | hyperparameters | `'sequential_local'` or `'parallel_local'` |

**Sources:** [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:140-212](), [tabular/src/autogluon/tabular/learner/default_learner.py:43-58]()

---

## Model Graph and Dependencies

The trainer maintains a directed acyclic graph (DAG) of model dependencies using NetworkX.

### Model Graph Structure

```mermaid
graph LR
    subgraph "trainer.model_graph (nx.DiGraph)"
        subgraph "Node Attributes"
            ModelName["model_name"]
            Path["path: tuple"]
            Type["type: class"]
            Level["level: int"]
            CanInfer["can_infer: bool"]
            FitTime["fit_time: float"]
            PredTime["predict_time: float"]
            ValScore["val_score: float"]
            StackName["stack_name: str"]
        end
        
        subgraph "Edges"
            Dependency["child_model --> parent_model<br/>(child depends on parent's predictions)"]
        end
    end
    
    subgraph "Example Graph"
        LGB["LightGBM_BAG_L1"]
        CAT["CatBoost_BAG_L1"]
        LGB2["LightGBM_BAG_L2"]
        WE["WeightedEnsemble_L2"]
        
        LGB2 --> LGB
        LGB2 --> CAT
        WE --> LGB
        WE --> CAT
        WE --> LGB2
    end
```

**Key Node Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `path` | `tuple` | Relative path components to model directory |
| `type` | `class` | Model class (e.g., `LGBModel`, `BaggedEnsembleModel`) |
| `level` | `int` | Stack level (1 = base, 2+ = stacker) |
| `can_infer` | `bool` | Whether model can make predictions |
| `fit_time` | `float` | Time spent training the model |
| `predict_time` | `float` | Average prediction time per row |
| `val_score` | `float` | Validation score (in eval_metric) |
| `stack_name` | `str` | Name of the stack (e.g., `'core'`, `'aux'`) |

**Graph Operations:**

| Method | Description |
|--------|-------------|
| `get_minimum_model_set(model)` | Returns all ancestors (dependencies) of a model |
| `get_model_names(level=N)` | Get all models at a specific level |
| `get_max_level(stack_name)` | Get the highest level in a stack |
| `set_model_attribute(model, attr, val)` | Update a model's attribute in the graph |
| `get_model_attribute(model, attr)` | Retrieve a model's attribute from the graph |

**Sources:** [core/src/autogluon/core/trainer/abstract_trainer.py:16-94](), [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:350-381]()

---

## Prediction and Inference

### Prediction Pipeline

The prediction process transforms input data and routes it through the appropriate models based on the model graph.

```mermaid
graph TB
    Input["Test Data<br/>pd.DataFrame"]
    
    subgraph "TabularPredictor"
        PredictAPI["predict() or<br/>predict_proba()"]
        CheckDecisionThreshold["Check decision_threshold<br/>(binary only)"]
    end
    
    subgraph "AbstractTabularLearner"
        CopyIndex["Copy DataFrame Index"]
        CheckEmpty["Check if Data Empty"]
        TransformFeat["Transform Features<br/>feature_generator.transform()"]
        LoadTrainer["Load Trainer"]
    end
    
    subgraph "AbstractTabularTrainer"
        SelectModel["Select Model<br/>(default: model_best)"]
        LoadModelFromDisk["Load Model from Disk<br/>(if not in models dict)"]
        GetBasePreds["Get Base Model Predictions<br/>(if stacker)"]
        ModelPredict["model.predict()<br/>or model.predict_proba()"]
    end
    
    subgraph "Post-Processing"
        InverseTransformProba["Inverse Transform Proba<br/>label_cleaner.inverse_transform_proba()"]
        ConvertToMulticlass["Convert to Multiclass Format<br/>(binary only, if as_multiclass=True)"]
        GetPredFromProba["Get Pred from Proba<br/>(if predict() called)"]
        ApplyDecisionThreshold["Apply Decision Threshold<br/>(binary classification)"]
        FormatPandas["Format as pandas<br/>(if as_pandas=True)"]
    end
    
    Output["Predictions<br/>pd.Series or pd.DataFrame<br/>or np.ndarray"]
    
    Input --> PredictAPI
    PredictAPI --> CheckDecisionThreshold
    CheckDecisionThreshold --> CopyIndex
    CopyIndex --> CheckEmpty
    CheckEmpty --> TransformFeat
    TransformFeat --> LoadTrainer
    LoadTrainer --> SelectModel
    SelectModel --> LoadModelFromDisk
    LoadModelFromDisk --> GetBasePreds
    GetBasePreds --> ModelPredict
    ModelPredict --> InverseTransformProba
    InverseTransformProba --> ConvertToMulticlass
    ConvertToMulticlass --> GetPredFromProba
    GetPredFromProba --> ApplyDecisionThreshold
    ApplyDecisionThreshold --> FormatPandas
    FormatPandas --> Output
```

**Prediction Methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `predict(data, model, as_pandas, transform_features)` | Class labels | Predicted class or regression value |
| `predict_proba(data, model, as_pandas, as_multiclass, transform_features)` | Probabilities | Prediction probabilities (classification) or values (regression) |
| `predict_multi(data, models, as_pandas)` | `dict[str, predictions]` | Predictions from multiple models |
| `predict_proba_multi(data, models, as_pandas, as_multiclass)` | `dict[str, probas]` | Probabilities from multiple models |
| `predict_oof(model, transformed, as_pandas)` | OOF predictions | Out-of-fold predictions from training |
| `predict_proba_oof(model, transformed, as_multiclass, as_pandas)` | OOF probabilities | Out-of-fold probabilities from training |

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:1056-1202](), [tabular/src/autogluon/tabular/learner/abstract_learner.py:177-230](), [tabular/src/autogluon/tabular/learner/abstract_learner.py:285-368]()

### Decision Threshold Calibration

For binary classification, TabularPredictor supports optimized decision thresholds via `calibrate_decision_threshold()`.

```python
# Default threshold is 0.5
predictor.predict(test_data)  # Uses threshold=0.5

# Calibrate threshold on validation data
predictor.calibrate_decision_threshold()

# Now uses optimized threshold
predictor.predict(test_data)  # Uses calibrated threshold

# Check the threshold
print(predictor.decision_threshold)  # e.g., 0.42

# Manually set threshold
predictor.set_decision_threshold(0.6)
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:322-356](), [tabular/src/autogluon/tabular/predictor/predictor.py:2161-2224]()

---

## Advanced Functionality

### Refit Full

The `refit_full()` method retrains models on the combined training and validation data to potentially improve performance.

```mermaid
graph TB
    OriginalTraining["Original Training"]
    
    subgraph "Original Models"
        M1["LightGBM_BAG_L1<br/>(trained on X_train)"]
        M2["CatBoost_BAG_L1<br/>(trained on X_train)"]
        WE["WeightedEnsemble_L2"]
    end
    
    subgraph "Refit Process"
        Combine["Combine X_train + X_val"]
        RetainModels["Retain Original Models<br/>(for OOF predictions)"]
        TrainFullModels["Train on Combined Data"]
    end
    
    subgraph "Refit Models"
        M1F["LightGBM_BAG_L1_FULL<br/>(trained on X_train + X_val)"]
        M2F["CatBoost_BAG_L1_FULL<br/>(trained on X_train + X_val)"]
        WEF["WeightedEnsemble_L2_FULL"]
    end
    
    subgraph "Model Selection"
        UpdateBest["Update model_best to<br/>_FULL version"]
    end
    
    OriginalTraining --> M1
    OriginalTraining --> M2
    M1 --> WE
    M2 --> WE
    
    M1 --> Combine
    M2 --> Combine
    
    Combine --> RetainModels
    RetainModels --> TrainFullModels
    
    TrainFullModels --> M1F
    TrainFullModels --> M2F
    M1F --> WEF
    M2F --> WEF
    
    M1F --> UpdateBest
    M2F --> UpdateBest
    WEF --> UpdateBest
```

**Refit Configuration:**

| Parameter | Description |
|-----------|-------------|
| `set_best_to_refit_full` | If True, update `model_best` to the refit version |
| `models` | List of models to refit (default: `'best'` for best model and ancestors) |
| `train_data_extra` | Additional data to include in refit training |

**Model Naming Convention:**
- Original: `ModelName_BAG_L1`
- Refit: `ModelName_BAG_L1_FULL`

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:1459-1569]()

### Distillation

Distillation trains simpler student models to mimic the predictions of complex teacher models, trading accuracy for speed.

```mermaid
graph TB
    subgraph "Teacher Models"
        T1["LightGBM_BAG_L1"]
        T2["CatBoost_BAG_L1"]
        T3["NeuralNet_BAG_L1"]
        TWE["WeightedEnsemble_L2<br/>(teacher ensemble)"]
    end
    
    subgraph "Generate Soft Labels"
        TrainData["X_train"]
        TeacherPreds["Teacher Predictions<br/>(soft probabilities)"]
        AugmentData["Augment Data<br/>(optional)"]
    end
    
    subgraph "Student Training"
        StudentModels["Student Models<br/>(simpler/faster)<br/>trained on soft labels"]
        S1["LightGBM_DSTL"]
        S2["RandomForest_DSTL"]
    end
    
    T1 --> TWE
    T2 --> TWE
    T3 --> TWE
    
    TrainData --> TWE
    TWE --> TeacherPreds
    TeacherPreds --> AugmentData
    AugmentData --> StudentModels
    StudentModels --> S1
    StudentModels --> S2
```

**Distillation Parameters:**

| Parameter | Description |
|-----------|-------------|
| `teacher_model` | Teacher model name (default: `model_best`) |
| `augment_method` | Data augmentation method (`'spunge'`, `'munge'`, etc.) |
| `augment_args` | Arguments for augmentation (e.g., `{'size_factor': 2.0}`) |
| `hyperparameters` | Student model hyperparameters |
| `time_limit` | Time limit for distillation |

**Distillation Process:**
1. Teacher generates soft labels (prediction probabilities)
2. Optionally augment training data using techniques like SPUNGE
3. Train student models using soft labels as targets
4. Students learn to mimic teacher's probabilistic outputs

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:1571-1705](), [tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py:20-89]()

### Feature Importance

TabularPredictor provides multiple methods to compute feature importance:

| Method | Type | Description |
|--------|------|-------------|
| `feature_importance()` | Permutation | Permutes each feature and measures score degradation |
| `get_model_feature_importance()` | Native | Uses model's built-in feature importance (if available) |

**Permutation Feature Importance:**

```python
# Compute feature importance with statistical significance
fi = predictor.feature_importance(data=test_data)

# Result columns:
# - importance: Mean decrease in score
# - stddev: Standard deviation across permutations
# - p_value: Statistical significance
# - n: Number of permutations
# - p99_high/p99_low: 99% confidence interval
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:1707-1822](), [tabular/src/autogluon/tabular/predictor/predictor.py:1824-1895]()

---

## Model Persistence and Loading

### Save and Load Architecture

```mermaid
graph TB
    subgraph "Predictor Directory Structure"
        PredictorPath["predictor.path/<br/>(e.g., AutogluonModels/ag-20231201_120000/)"]
        
        subgraph "Predictor Files"
            PredictorPkl["predictor.pkl<br/>(TabularPredictor state)"]
            VersionTxt["version.txt<br/>(AutoGluon version)"]
            MetadataJson["metadata.json<br/>(system info)"]
        end
        
        subgraph "Learner Files"
            LearnerPkl["learner.pkl<br/>(AbstractTabularLearner state)"]
            FeatureGenPkl["utils/feature_generator.pkl<br/>(PipelineFeatureGenerator)"]
            LabelCleanerPkl["utils/label_cleaner.pkl<br/>(LabelCleaner)"]
        end
        
        subgraph "Trainer Files"
            TrainerPkl["models/trainer.pkl<br/>(AbstractTabularTrainer state)"]
            InfoPkl["models/info.pkl<br/>(Trainer metadata)"]
            InfoJson["models/info.json<br/>(Human-readable metadata)"]
        end
        
        subgraph "Model Files"
            Model1["models/LightGBM_BAG_L1/<br/>model.pkl, info.pkl"]
            Model2["models/CatBoost_BAG_L1/<br/>model.pkl, info.pkl"]
            Model3["models/WeightedEnsemble_L2/<br/>model.pkl, info.pkl"]
        end
        
        subgraph "Cached Data (optional)"
            CachedX["utils/data/X.pkl"]
            CachedY["utils/data/y.pkl"]
            CachedXVal["utils/data/X_val.pkl"]
            CachedYVal["utils/data/y_val.pkl"]
        end
    end
    
    PredictorPath --> PredictorPkl
    PredictorPath --> VersionTxt
    PredictorPath --> MetadataJson
    PredictorPath --> LearnerPkl
    PredictorPath --> FeatureGenPkl
    PredictorPath --> LabelCleanerPkl
    PredictorPath --> TrainerPkl
    PredictorPath --> InfoPkl
    PredictorPath --> InfoJson
    PredictorPath --> Model1
    PredictorPath --> Model2
    PredictorPath --> Model3
    PredictorPath --> CachedX
    PredictorPath --> CachedY
    PredictorPath --> CachedXVal
    PredictorPath --> CachedYVal
```

**Key Persistence Methods:**

| Method | Class | Description |
|--------|-------|-------------|
| `save()` | `TabularPredictor` | Saves predictor, calls learner.save() |
| `load(path)` | `TabularPredictor` (classmethod) | Loads predictor from disk |
| `save()` | `AbstractTabularLearner` | Saves learner, feature_generator, label_cleaner |
| `load(path)` | `AbstractTabularLearner` (classmethod) | Loads learner from disk |
| `save()` | `AbstractTabularTrainer` | Saves trainer and model_graph |
| `load(path)` | `AbstractTabularTrainer` (classmethod) | Loads trainer from disk |
| `save()` | `AbstractModel` | Saves individual model |
| `load(path)` | `AbstractModel` (classmethod) | Loads individual model |

**Version Compatibility:**

TabularPredictor saves version information and performs compatibility checks on load:

```python
# Version saved in version.txt
predictor._save_version_file()

# Version checked on load
version_in_file = predictor._load_version_file(path=path)
check_saved_predictor_version(version_in_file, __version__)
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:2529-2640](), [tabular/src/autogluon/tabular/predictor/predictor.py:2642-2762](), [core/src/autogluon/core/trainer/abstract_trainer.py:150-187]()

### Clone and Clone for Deployment

TabularPredictor supports cloning for backup or deployment purposes:

| Method | Description | Use Case |
|--------|-------------|----------|
| `clone(path)` | Full copy of predictor | Backup or experimentation |
| `clone_for_deployment(path)` | Minimal copy (removes training artifacts) | Production deployment |

**Differences:**

| Aspect | `clone()` | `clone_for_deployment()` |
|--------|-----------|--------------------------|
| Training artifacts | Preserved | Removed |
| OOF predictions | Preserved | Removed |
| Cached data | Preserved | Removed |
| All models | Preserved | Only best model + ancestors |
| `refit_full()` support | Yes | No |
| Disk usage | Higher | Lower (typically 2-4x smaller) |

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:2883-2962](), [tabular/src/autogluon/tabular/predictor/predictor.py:2964-3077]()

---

## Leaderboard and Model Inspection

### Leaderboard

The `leaderboard()` method provides a comprehensive view of all trained models and their performance.

```python
# Basic leaderboard on test data
lb = predictor.leaderboard(data=test_data)

# Leaderboard with extra information
lb_extra = predictor.leaderboard(data=test_data, extra_info=True)

# Leaderboard with additional metrics
lb_metrics = predictor.leaderboard(
    data=test_data, 
    extra_metrics=['accuracy', 'roc_auc', 'f1']
)

# Leaderboard without scoring (for production data without labels)
lb_no_score = predictor.leaderboard(data=test_data_no_labels, skip_score=True)
```

**Standard Leaderboard Columns:**

| Column | Description |
|--------|-------------|
| `model` | Model name |
| `score_test` | Test score (in eval_metric) |
| `score_val` | Validation score (in eval_metric) |
| `pred_time_test` | Prediction time on test data (seconds) |
| `pred_time_val` | Prediction time on validation data (seconds) |
| `fit_time` | Training time (seconds) |
| `pred_time_test_marginal` | Marginal prediction time (excluding dependencies) |
| `pred_time_val_marginal` | Marginal validation prediction time |
| `fit_time_marginal` | Marginal fit time (excluding dependencies) |
| `stack_level` | Stack level (1 = base, 2+ = stacker) |
| `can_infer` | Whether model can make predictions |
| `fit_order` | Order in which model was trained |

**Extra Info Columns:**

| Column | Description |
|--------|-------------|
| `num_features` | Number of input features |
| `num_models` | Number of child models (for ensembles) |
| `num_models_w_ancestors` | Number of models including all ancestors |
| `memory_size` | Model size in memory (bytes) |
| `memory_size_w_ancestors` | Memory size including ancestors |
| `memory_size_min` | Minimum memory size needed (for bagged models) |
| `num_ancestors` | Number of ancestor models |
| `num_descendants` | Number of descendant models |
| `model_type` | Model class name |
| `hyperparameters` | Model hyperparameters (dict) |
| `hyperparameters_fit` | Actual hyperparameters used during fit |
| `ag_args_fit` | AutoGluon-specific fit arguments |
| `features` | List of feature names used |

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:1254-1441]()

### Model Information Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `model_names()` | `list[str]` | All model names |
| `model_best` | `str` | Name of the best model |
| `model_refit_map()` | `dict[str, str]` | Mapping of original models to refit versions |
| `info()` | `dict` | Comprehensive predictor information |
| `model_info(model)` | `dict` | Detailed information about a specific model |
| `model_hyperparameters(model)` | `dict` | Hyperparameters of a specific model |
| `get_model_names_persisted()` | `list[str]` | Models currently loaded in memory |

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:1204-1252](), [tabular/src/autogluon/tabular/predictor/predictor.py:2226-2455]()

---

# Page: Training Workflow and Architecture

# Training Workflow and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/autogluon/core/trainer/abstract_trainer.py](core/src/autogluon/core/trainer/abstract_trainer.py)
- [core/src/autogluon/core/utils/utils.py](core/src/autogluon/core/utils/utils.py)
- [tabular/src/autogluon/tabular/learner/abstract_learner.py](tabular/src/autogluon/tabular/learner/abstract_learner.py)
- [tabular/src/autogluon/tabular/learner/default_learner.py](tabular/src/autogluon/tabular/learner/default_learner.py)
- [tabular/src/autogluon/tabular/predictor/predictor.py](tabular/src/autogluon/tabular/predictor/predictor.py)
- [tabular/src/autogluon/tabular/trainer/abstract_trainer.py](tabular/src/autogluon/tabular/trainer/abstract_trainer.py)
- [tabular/src/autogluon/tabular/trainer/auto_trainer.py](tabular/src/autogluon/tabular/trainer/auto_trainer.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets.py](tabular/src/autogluon/tabular/trainer/model_presets/presets.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py](tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py)
- [tabular/tests/unittests/test_tabular.py](tabular/tests/unittests/test_tabular.py)

</details>



This page documents the training workflow in TabularPredictor, covering the data preprocessing pipeline, feature generation, multi-level training orchestration, bagging and stacking strategies, and model selection. This describes the internal flow from when a user calls `predictor.fit()` to when models are trained and saved.

For information about the predictor-learner-trainer hierarchy at a conceptual level, see [TabularPredictor Overview](#3). For specific model implementations, see [Tabular Models](#3.2). For the core abstractions underlying all predictors, see [Core Infrastructure](#2).

## Architecture Overview

The training workflow follows a three-layer hierarchy where each layer has distinct responsibilities:

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        User["User calls<br/>predictor.fit()"]
    end
    
    subgraph "Layer 2: Data Orchestration - TabularLearner"
        Learner["DefaultLearner._fit()"]
        Preprocess["general_data_processing()"]
        FeatureGen["fit_transform_features()"]
    end
    
    subgraph "Layer 3: Training Management - TabularTrainer"
        Trainer["AutoTrainer.fit()"]
        MultiLevel["train_multi_levels()"]
        ModelConstruct["construct_model_templates()"]
    end
    
    subgraph "Layer 4: Model Training"
        Models["Individual Model.fit()"]
        Bagging["BaggedEnsembleModel"]
        Stacking["StackerEnsembleModel"]
    end
    
    User --> Learner
    Learner --> Preprocess
    Preprocess --> FeatureGen
    FeatureGen --> Trainer
    Trainer --> MultiLevel
    MultiLevel --> ModelConstruct
    ModelConstruct --> Models
    Models --> Bagging
    Bagging --> Stacking
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:426-447](), [tabular/src/autogluon/tabular/learner/default_learner.py:42-179](), [tabular/src/autogluon/tabular/trainer/auto_trainer.py:42-166]()

The workflow begins in `TabularPredictor.fit()`, delegates data processing to `DefaultLearner`, and delegates model training to `AutoTrainer`. Each layer transforms inputs and passes refined outputs to the next layer.

| Layer | Class | Primary Responsibility | Key Method |
|-------|-------|----------------------|------------|
| User Interface | `TabularPredictor` | API validation, preset handling | `fit()` |
| Data Orchestration | `DefaultLearner` | Data cleaning, feature engineering | `_fit()`, `general_data_processing()` |
| Training Management | `AutoTrainer` | Model construction, training orchestration | `fit()`, `train_multi_levels()` |
| Model Training | `AbstractModel` subclasses | Individual model training | `fit()` |

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:93-258](), [tabular/src/autogluon/tabular/learner/default_learner.py:30-41](), [tabular/src/autogluon/tabular/trainer/auto_trainer.py:15-16]()

## Data Preprocessing Pipeline

The data preprocessing pipeline is handled by `DefaultLearner` and consists of several sequential steps that clean, validate, and transform the raw input data before model training.

```mermaid
graph LR
    RawData["Raw DataFrame<br/>with label column"]
    ValidateLabel["validate_label()"]
    ValidateWeights["_validate_sample_weight()"]
    InferProblem["infer_problem_type()"]
    Cleaner["Cleaner.fit_transform()"]
    LabelCleaner["LabelCleaner.transform()"]
    ExtractWeight["extract_column()<br/>sample_weight"]
    FeatureGen["PipelineFeatureGenerator<br/>.fit_transform()"]
    ProcessedData["Processed X, y<br/>ready for training"]
    
    RawData --> ValidateLabel
    ValidateLabel --> ValidateWeights
    ValidateWeights --> InferProblem
    InferProblem --> Cleaner
    Cleaner --> LabelCleaner
    LabelCleaner --> ExtractWeight
    ExtractWeight --> FeatureGen
    FeatureGen --> ProcessedData
```

**Sources:** [tabular/src/autogluon/tabular/learner/default_learner.py:219-343](), [tabular/src/autogluon/tabular/learner/abstract_learner.py:422-490]()

### Step-by-Step Preprocessing

The `general_data_processing()` method in `DefaultLearner` orchestrates the following steps:

1. **Input Validation** - Validate that the label column exists and sample weights are valid (if specified)
   - Performed in: [tabular/src/autogluon/tabular/learner/abstract_learner.py:432-490]()
   - Checks for non-finite values, missing labels, negative weights

2. **Problem Type Inference** - Automatically detect if the task is binary, multiclass, regression, or quantile
   - Performed in: [tabular/src/autogluon/tabular/learner/default_learner.py:84-86]()
   - Uses `infer_problem_type(y)` based on label distribution

3. **Data Cleaning** - Remove low-frequency classes and handle rare labels
   - Uses `Cleaner.construct()` to build a data cleaner: [tabular/src/autogluon/tabular/learner/default_learner.py:255-256]()
   - Removes classes with fewer than `threshold` samples (default 10)
   - Can augment rare classes if metric requires all classes: [tabular/src/autogluon/tabular/learner/default_learner.py:239-250]()

4. **Label Transformation** - Convert labels to internal format
   - Uses `LabelCleaner.construct()`: [tabular/src/autogluon/tabular/learner/default_learner.py:258-260]()
   - Maps categorical labels to integers (0, 1 for binary; 0, 1, ..., n-1 for multiclass)
   - Stores mapping for inverse transformation at prediction time

5. **Sample Weight Extraction** - Separate sample weights from features if specified
   - Extract via `extract_column()`: [tabular/src/autogluon/tabular/learner/default_learner.py:263]()
   - Supports predefined strategies: `'balance_weight'` (class balancing), `'auto_weight'` (automatic)
   - Custom weights provided as column name: [tabular/src/autogluon/tabular/learner/default_learner.py:364-383]()

6. **Feature Generation** - Apply feature engineering transformations
   - Uses `PipelineFeatureGenerator.fit_transform()`: [tabular/src/autogluon/tabular/learner/default_learner.py:320-324]()
   - Handles type inference, missing values, categorical encoding, text features
   - See `autogluon.features` package for details

**Sources:** [tabular/src/autogluon/tabular/learner/default_learner.py:219-343]()

### Train-Validation Split Handling

The preprocessing handles multiple scenarios for train/validation splitting:

```mermaid
graph TD
    Start["Input X, X_val"]
    CheckVal{"X_val provided?"}
    CheckBagging{"Bagging enabled?<br/>(k_fold >= 2)"}
    CheckHoldout{"use_bag_holdout?"}
    
    AutoSplit["Automatic split<br/>via generate_train_test_split()"]
    UseBagHoldout["Use X_val as holdout<br/>(not for early stopping)"]
    MergeSets["Merge X and X_val<br/>for CV splitting"]
    NoValidation["No validation set<br/>(k-fold only)"]
    
    Start --> CheckVal
    CheckVal -->|No| CheckBagging
    CheckVal -->|Yes| CheckBagging
    
    CheckBagging -->|No| AutoSplit
    CheckBagging -->|Yes| CheckHoldout
    
    CheckHoldout -->|Yes| UseBagHoldout
    CheckHoldout -->|No| NoValidation
```

**Sources:** [tabular/src/autogluon/tabular/trainer/auto_trainer.py:68-117](), [tabular/src/autogluon/tabular/learner/default_learner.py:236-250]()

The logic in `AutoTrainer.fit()` [tabular/src/autogluon/tabular/trainer/auto_trainer.py:79-117]() determines:
- If `X_val` is None and not bagging: automatically create validation split with `holdout_frac` (default 0.1)
- If bagging without `use_bag_holdout`: no separate validation set (uses k-fold OOF predictions)
- If bagging with `use_bag_holdout=True`: use provided `X_val` as holdout data

## Training Orchestration

Training is orchestrated by `AutoTrainer` through the `train_multi_levels()` method, which manages multi-layer stacking, time budgets, and model dependencies.

```mermaid
graph TB
    Start["train_multi_levels()"]
    Setup["_fit_setup()<br/>Initialize time tracking"]
    ProcessHP["_process_hyperparameters()<br/>Convert to model configs"]
    
    LoopStart{"More levels<br/>to train?"}
    CalcTime["Calculate level time budget<br/>remaining_time * (1 + modifier)"]
    
    ConstructCore["construct_model_templates()<br/>Base models for this level"]
    TrainCore["train_multi()<br/>Train base models in parallel/sequential"]
    
    CheckAux{"Fit weighted<br/>ensemble?"}
    ConstructAux["Construct ensemble models<br/>(WeightedEnsemble, etc)"]
    TrainAux["train_single_full()<br/>Train ensemble models"]
    
    UpdateGraph["Update model_graph<br/>with dependencies"]
    CheckTime{"Time limit<br/>exceeded?"}
    
    NextLevel["Increment level"]
    End["Return trained model names"]
    
    Start --> Setup
    Setup --> ProcessHP
    ProcessHP --> LoopStart
    
    LoopStart -->|Yes| CalcTime
    LoopStart -->|No| End
    
    CalcTime --> ConstructCore
    ConstructCore --> TrainCore
    TrainCore --> CheckAux
    
    CheckAux -->|Yes| ConstructAux
    CheckAux -->|No| UpdateGraph
    ConstructAux --> TrainAux
    TrainAux --> UpdateGraph
    
    UpdateGraph --> CheckTime
    CheckTime -->|No| NextLevel
    CheckTime -->|Yes| End
    NextLevel --> LoopStart
```

**Sources:** [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:400-538]()

### Key Training Parameters

The `train_multi_levels()` method accepts several critical parameters that control training behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `hyperparameters` | dict | Model types and hyperparameters to train at each level |
| `level_start`, `level_end` | int | Range of stack levels to train (1 = base models) |
| `time_limit` | float | Total time budget in seconds for all training |
| `level_time_modifier` | float | Extra time given to early levels (default 0.333) |
| `base_model_names` | list[str] | Models whose predictions to use as features for stacking |
| `core_kwargs`, `aux_kwargs` | dict | Arguments for base and ensemble models respectively |

**Sources:** [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:400-422]()

### Time Budget Allocation

Time is allocated across stack levels using a dynamic strategy that gives more time to earlier levels:

```python
# Simplified from abstract_trainer.py:493-508
for level in range(level_start, level_end + 1):
    remaining_time = time_limit - time_elapsed
    remaining_levels = level_end - level + 1
    
    # Extra time for earlier levels
    level_time_budget = remaining_time / remaining_levels * (1 + level_time_modifier)
    level_time_budget = min(level_time_budget, remaining_time)  # Cap by total remaining
```

**Sources:** [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:493-508]()

With `level_time_modifier=0.333` (default):
- If 3 levels and 300s total: Level 1 gets ~133s, Level 2 gets ~100s, Level 3 gets remaining
- If `level_time_modifier=0`: Equal time per level (100s each)
- If `level_time_modifier=1`: Level 1 could use all time, leaving none for later levels

### Model Construction Pipeline

Models are constructed from hyperparameters through a multi-step process:

```mermaid
graph LR
    HyperParams["hyperparameters dict<br/>{'GBM': {...}, 'CAT': {...}}"]
    ProcessHP["process_hyperparameters()<br/>Standardize format"]
    GetPreset["get_preset_models()<br/>Convert to model configs"]
    CleanCfg["clean_model_cfg()<br/>Add ag_args, defaults"]
    ValidateCfg["is_model_cfg_valid()<br/>Check problem_type, level"]
    Priority["Sort by priority<br/>(higher trained first)"]
    Factory["model_factory()<br/>Instantiate model objects"]
    Models["List of AbstractModel<br/>instances ready to train"]
    
    HyperParams --> ProcessHP
    ProcessHP --> GetPreset
    GetPreset --> CleanCfg
    CleanCfg --> ValidateCfg
    ValidateCfg --> Priority
    Priority --> Factory
    Factory --> Models
```

**Sources:** [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:70-175]()

The `construct_model_templates()` method in `AutoTrainer` [tabular/src/autogluon/tabular/trainer/auto_trainer.py:17-40]() calls `get_preset_models()` which:

1. **Processes hyperparameters** - Converts string presets to dict format
2. **Filters models** - By `included_model_types`, `excluded_model_types`, `problem_type`
3. **Cleans configurations** - Adds AG_ARGS, default values via `clean_model_cfg()` [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:178-230]()
4. **Validates models** - Checks if valid for current problem and stack level [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:262-281]()
5. **Prioritizes training order** - Sorts by priority (GBM=100, CAT=90, XGB=80, etc.) [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:132-147]()
6. **Instantiates models** - Creates model objects via `model_factory()` [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:284-364]()

**Sources:** [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:70-175]()

## Bagging Configuration

Bagging (Bootstrap Aggregating) is enabled when `num_bag_folds >= 2` in the fit call. In bagged mode, each base model is trained multiple times on different data splits and wrapped in a `BaggedEnsembleModel`.

```mermaid
graph TB
    subgraph "Non-Bagged Mode (k_fold < 2)"
        NB_Train["Train on full train set"]
        NB_Val["Validate on holdout set"]
        NB_Model["Single model instance"]
        
        NB_Train --> NB_Val
        NB_Val --> NB_Model
    end
    
    subgraph "Bagged Mode (k_fold >= 2)"
        B_Split["Split data into k folds"]
        B_Loop["For each fold:"]
        B_Train["Train on k-1 folds"]
        B_Val["Validate on 1 fold"]
        B_OOF["Store out-of-fold<br/>predictions"]
        B_Ensemble["BaggedEnsembleModel<br/>wraps k child models"]
        
        B_Split --> B_Loop
        B_Loop --> B_Train
        B_Train --> B_Val
        B_Val --> B_OOF
        B_OOF --> B_Loop
        B_Loop --> B_Ensemble
    end
```

**Sources:** [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:205-212]()

### Bagging Parameters

Bagging behavior is controlled by parameters in `AbstractTabularTrainer.__init__()`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `k_fold` | int | 0 | Number of folds for bagging. If <2, bagging is disabled |
| `n_repeats` | int | 1 | Number of times to repeat bagging with different random seeds |
| `random_state` | int | 0 | Base random seed (incremented for each stack level) |
| `groups` | str | None | Column name for custom fold assignment |

**Sources:** [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:140-212]()

When bagging is enabled (`k_fold >= 2`):
- `self.bagged_mode = True`
- Each base model is wrapped in `BaggedEnsembleModel` during training
- Total models trained per base model = `k_fold * n_repeats`
- Each fold gets a different subset of training data

### Out-of-Fold Predictions

Out-of-fold (OOF) predictions are a key feature of bagged models, stored in `BaggedEnsembleModel._oof_pred_proba`:

```mermaid
graph LR
    FullTrain["Full Training Data<br/>(N rows)"]
    Fold1["Fold 1<br/>(N/k rows)"]
    Fold2["Fold 2<br/>(N/k rows)"]
    FoldK["Fold k<br/>(N/k rows)"]
    
    Model1["Model trained<br/>on Folds 2...k"]
    Model2["Model trained<br/>on Folds 1,3...k"]
    ModelK["Model trained<br/>on Folds 1...k-1"]
    
    Pred1["Predictions<br/>for Fold 1"]
    Pred2["Predictions<br/>for Fold 2"]
    PredK["Predictions<br/>for Fold k"]
    
    OOF["Concatenated OOF<br/>predictions (N rows)"]
    
    FullTrain --> Fold1
    FullTrain --> Fold2
    FullTrain --> FoldK
    
    Fold2 --> Model1
    FoldK --> Model1
    Model1 --> Pred1
    
    Fold1 --> Model2
    Fold3 --> Model2
    Model2 --> Pred2
    
    Fold1 --> ModelK
    Fold2 --> ModelK
    ModelK --> PredK
    
    Pred1 --> OOF
    Pred2 --> OOF
    PredK --> OOF
```

**Sources:** [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py]() (referenced, not shown in files)

OOF predictions are critical for:
1. **Stacking** - Used as features for training higher-level stack models
2. **Model evaluation** - Provide unbiased performance estimates on training data
3. **Ensemble construction** - Used to optimize weighted ensemble weights

Users can access OOF predictions via:
- `predictor.predict_oof()` - OOF predictions for best model
- `predictor.predict_proba_oof()` - OOF probability predictions
- `predictor.leaderboard()` - Shows `score_val` which uses OOF for bagged models

**Sources:** [tabular/src/autogluon/tabular/learner/abstract_learner.py:285-368]()

### Custom Fold Assignment

The `groups` parameter allows manual control over fold assignment:

```python
# Example: 3-fold bagging with custom groups
train_data['my_groups'] = [0, 0, 1, 1, 2, 2, 0, 1, 2]  # 9 rows, 3 groups
predictor.fit(train_data, label='target', groups='my_groups', num_bag_folds=3)
# Fold 0: rows with group 0
# Fold 1: rows with group 1
# Fold 2: rows with group 2
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:155-164](), [tabular/src/autogluon/tabular/learner/abstract_learner.py:472-490]()

The groups column is validated in `_validate_groups()` [tabular/src/autogluon/tabular/learner/abstract_learner.py:472-490]() to ensure:
- At least 2 unique groups exist
- Groups column not present in validation data
- Used with `LeaveOneGroupOut` splitting strategy

## Stacking Strategy

Stacking creates multi-level ensembles where models at level L+1 use predictions from level L models as additional features. AutoGluon supports arbitrary stack depths and automatic stack construction.

```mermaid
graph TB
    subgraph "Level 1: Base Models"
        L1_GBM["LightGBM_BAG_L1"]
        L1_CAT["CatBoost_BAG_L1"]
        L1_XGB["XGBoost_BAG_L1"]
        L1_NN["NeuralNet_BAG_L1"]
    end
    
    subgraph "Level 2: Stacker Models"
        L2_GBM["LightGBM_BAG_L2"]
        L2_CAT["CatBoost_BAG_L2"]
        L2_ENS["WeightedEnsemble_L2"]
    end
    
    subgraph "Level 3: Meta-Stacker"
        L3_ENS["WeightedEnsemble_L3"]
    end
    
    Data["Original Features"]
    
    Data -.->|"train"| L1_GBM
    Data -.->|"train"| L1_CAT
    Data -.->|"train"| L1_XGB
    Data -.->|"train"| L1_NN
    
    L1_GBM -->|"OOF predictions"| L2_GBM
    L1_CAT -->|"OOF predictions"| L2_GBM
    L1_XGB -->|"OOF predictions"| L2_GBM
    L1_NN -->|"OOF predictions"| L2_GBM
    Data -.->|"original features"| L2_GBM
    
    L1_GBM -->|"OOF predictions"| L2_CAT
    L1_CAT -->|"OOF predictions"| L2_CAT
    L1_XGB -->|"OOF predictions"| L2_CAT
    L1_NN -->|"OOF predictions"| L2_CAT
    Data -.->|"original features"| L2_CAT
    
    L1_GBM -->|"predictions"| L2_ENS
    L1_CAT -->|"predictions"| L2_ENS
    L1_XGB -->|"predictions"| L2_ENS
    L1_NN -->|"predictions"| L2_ENS
    
    L2_GBM -->|"predictions"| L3_ENS
    L2_CAT -->|"predictions"| L3_ENS
    L2_ENS -->|"predictions"| L3_ENS
```

**Sources:** [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:400-538]()

### Stack Level Training Flow

Each stack level follows this pattern:

1. **Construct Base Models** - Create model templates for the level using `construct_model_templates()`
2. **Compute Stack Features** - Get predictions from previous level models as features
3. **Merge Features** - Combine original features with stack features (if `use_orig_features=True`)
4. **Train Models** - Fit each model on the merged feature set via `train_multi()`
5. **Construct Weighted Ensemble** - Optionally create `WeightedEnsembleModel` to combine level models
6. **Update Model Graph** - Record dependencies in `self.model_graph` (a NetworkX DiGraph)

**Sources:** [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:509-538](), [core/src/autogluon/core/trainer/abstract_trainer.py:28-43]()

### Stack Feature Construction

The `get_inputs_to_stacker()` method constructs input features for stack models:

```python
# Simplified from abstract_learner.py:492-550
def get_inputs_to_stacker(self, dataset=None, model=None, base_models=None, 
                           use_orig_features=True):
    # Get OOF predictions from base models
    pred_proba_dict = self.predict_proba_multi(X=dataset, models=base_models)
    
    # Optionally include original features
    if use_orig_features:
        X_stacker = pd.concat([dataset, pred_proba_dict_df], axis=1)
    else:
        X_stacker = pred_proba_dict_df
    
    return X_stacker
```

**Sources:** [tabular/src/autogluon/tabular/learner/abstract_learner.py:492-550]()

The resulting `X_stacker` DataFrame contains:
- Original feature columns (if `use_orig_features=True`)
- Prediction columns from each base model (one per class for multiclass, one for regression)
- Column names use format: `{model_name}_{class_label}` or `{model_name}`

### Model Graph and Dependencies

The `model_graph` is a directed acyclic graph (DAG) storing model metadata and dependencies:

```python
# From abstract_trainer.py, model_graph is a networkx.DiGraph
self.model_graph = nx.DiGraph()

# Node attributes for each model:
node_attributes = {
    'path': str,              # Relative path to model files
    'type': Type[AbstractModel],  # Model class
    'level': int,             # Stack level (1, 2, 3, ...)
    'stack_name': str,        # Stack identifier
    'can_infer': bool,        # Whether model can make predictions
    'fit_time': float,        # Training time in seconds
    'predict_time': float,    # Prediction time
    'val_score': float,       # Validation score
    # ... many more attributes
}

# Edges represent dependencies (child -> parent)
# Example: Level 2 model depends on Level 1 models
self.model_graph.add_edge('LightGBM_BAG_L2', 'LightGBM_BAG_L1')
self.model_graph.add_edge('LightGBM_BAG_L2', 'CatBoost_BAG_L1')
```

**Sources:** [core/src/autogluon/core/trainer/abstract_trainer.py:28-43](), [tabular/src/autogluon/tabular/trainer/abstract_trainer.py:249-373]()

### Stacking Configuration

Stacking is controlled by several parameters in `TabularPredictor.fit()`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `auto_stack` | bool | False | Enable automatic multi-level stacking |
| `num_stack_levels` | int | 0 | Number of stack levels to train (0 = disabled) |
| `dynamic_stacking` | bool\|str | False | Use dynamic stacking with pruning |
| `fit_weighted_ensemble` | bool | True | Train weighted ensemble at each level |

**Sources:** [tabular/src/autogluon/tabular/configs/pipeline_presets.py]() (referenced, controls presets)

In `best_quality` preset: `auto_stack=True, dynamic_stacking='auto'`

### Dynamic Stacking

Dynamic stacking automatically determines optimal stack depth by:

1. **Training iteratively** - Train level by level until performance stops improving
2. **Pruning** - Remove models that don't improve ensemble performance
3. **Early stopping** - Stop adding levels when validation score doesn't improve

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:434-446](), [core/src/autogluon/core/stacked_overfitting/utils.py]() (referenced)

## Model Selection and Hyperparameters

Model selection occurs at two stages: template construction (which models to train) and best model selection (which model to use for predictions).

### Hyperparameter Configuration

Hyperparameters are specified as a nested dictionary structure:

```python
# Simple format (flat dict)
hyperparameters = {
    'GBM': {...},     # LightGBM
    'CAT': {...},     # CatBoost
    'XGB': {...},     # XGBoost
    'NN_TORCH': {...} # Neural Network
}

# Advanced format (with stack levels)
hyperparameters = {
    1: {  # Level 1 models
        'GBM': {...},
        'CAT': {...},
    },
    2: {  # Level 2 models
        'GBM': {...},
        'ENS_WEIGHTED': {...}
    }
}

# Multiple configurations per model type
hyperparameters = {
    'GBM': [
        {'num_leaves': 31, 'ag_args': {'name_suffix': '_v1'}},
        {'num_leaves': 63, 'ag_args': {'name_suffix': '_v2'}},
    ]
}
```

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:538-586]()

### Special AG_ARGS Keys

Each model configuration supports special `ag_args` keys for metadata:

```python
model_config = {
    'num_leaves': 31,
    'ag_args': {
        'name': str,           # Explicit model name (optional)
        'name_prefix': str,    # Prepend to auto-generated name
        'name_suffix': str,    # Append to auto-generated name
        'name_bag_suffix': str,  # Suffix for bagged models (default '_BAG')
        'priority': int,       # Training order (higher = earlier, default per model type)
        'valid_stacker': bool, # Can be used in stack level > 1 (default True)
        'valid_base': bool,    # Can be used in stack level 1 (default True)
        'problem_types': list, # Valid problem types for this model
        'disable_in_hpo': bool,  # Skip during hyperparameter tuning
        'hyperparameter_tune_kwargs': dict,  # HPO configuration
    }
}
```

**Sources:** [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:38-51](), [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:178-230]()

### Model Priority and Training Order

Models are trained in order of decreasing priority. Default priorities:

```python
# From ag_model_registry.priority_map()
DEFAULT_PRIORITIES = {
    'GBM': 100,   # LightGBM (trained first)
    'CAT': 90,    # CatBoost
    'XGB': 80,    # XGBoost
    'NN_TORCH': 70,  # Neural Network
    'RF': 60,     # Random Forest
    'XT': 55,     # Extra Trees
    # ... other models
}
```

**Sources:** [tabular/src/autogluon/tabular/registry.py]() (referenced), [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:101-147]()

Higher priority models train first, which is important when `time_limit` is tight, ensuring critical models complete training.

### Best Model Selection

After training, the best model is selected based on validation performance:

```python
# From abstract_trainer.py
self.model_best = self.get_model_best()  # Highest validation score

# Users can access via:
predictor.model_best  # Name of best model
predictor.predict(data)  # Automatically uses best model
predictor.predict(data, model='specific_model')  # Use specific model
```

**Sources:** [core/src/autogluon/core/trainer/abstract_trainer.py:169-170](), [tabular/src/autogluon/tabular/predictor/predictor.py:262-336]()

The best model is typically:
- A `WeightedEnsembleModel` if weighted ensemble was fit
- The highest-scoring individual model otherwise
- Updated during `refit_full()` to use the refit version

### Model Registry

The model registry maps model type strings to implementation classes:

```python
# From ag_model_registry
MODEL_TYPES = {
    'GBM': LGBModel,
    'CAT': CatBoostModel,
    'XGB': XGBoostModel,
    'NN_TORCH': TabularNeuralNetTorchModel,
    'RF': RFModel,
    'XT': XTModel,
    'KNN': KNNModel,
    # ... more models
}
```

**Sources:** [tabular/src/autogluon/tabular/registry.py]() (referenced), [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:190-206]()

Custom models can be added by:
1. Subclassing `AbstractModel`
2. Passing the class directly in hyperparameters: `{'ag_args': {'model_type': MyCustomModel}}`

**Sources:** [tabular/src/autogluon/tabular/predictor/predictor.py:582-583](), [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:196-201]()

---

# Page: Tabular Models

# Tabular Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/autogluon/core/models/abstract/abstract_model.py](core/src/autogluon/core/models/abstract/abstract_model.py)
- [core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py](core/src/autogluon/core/models/ensemble/bagged_ensemble_model.py)
- [core/src/autogluon/core/trainer/abstract_trainer.py](core/src/autogluon/core/trainer/abstract_trainer.py)
- [core/src/autogluon/core/utils/utils.py](core/src/autogluon/core/utils/utils.py)
- [tabular/src/autogluon/tabular/learner/abstract_learner.py](tabular/src/autogluon/tabular/learner/abstract_learner.py)
- [tabular/src/autogluon/tabular/learner/default_learner.py](tabular/src/autogluon/tabular/learner/default_learner.py)
- [tabular/src/autogluon/tabular/models/catboost/catboost_model.py](tabular/src/autogluon/tabular/models/catboost/catboost_model.py)
- [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py](tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py)
- [tabular/src/autogluon/tabular/models/knn/knn_model.py](tabular/src/autogluon/tabular/models/knn/knn_model.py)
- [tabular/src/autogluon/tabular/models/lgb/lgb_model.py](tabular/src/autogluon/tabular/models/lgb/lgb_model.py)
- [tabular/src/autogluon/tabular/models/lr/lr_model.py](tabular/src/autogluon/tabular/models/lr/lr_model.py)
- [tabular/src/autogluon/tabular/models/rf/rf_model.py](tabular/src/autogluon/tabular/models/rf/rf_model.py)
- [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py](tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py)
- [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py](tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py)
- [tabular/src/autogluon/tabular/predictor/predictor.py](tabular/src/autogluon/tabular/predictor/predictor.py)
- [tabular/src/autogluon/tabular/trainer/abstract_trainer.py](tabular/src/autogluon/tabular/trainer/abstract_trainer.py)
- [tabular/src/autogluon/tabular/trainer/auto_trainer.py](tabular/src/autogluon/tabular/trainer/auto_trainer.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets.py](tabular/src/autogluon/tabular/trainer/model_presets/presets.py)
- [tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py](tabular/src/autogluon/tabular/trainer/model_presets/presets_distill.py)
- [tabular/tests/unittests/test_tabular.py](tabular/tests/unittests/test_tabular.py)

</details>



This page documents the specific model implementations available in AutoGluon's TabularPredictor. These models inherit from `AbstractModel` and implement various machine learning algorithms including tree-based models (LightGBM, XGBoost, CatBoost, Random Forest), neural networks (FastAI, PyTorch), and classical models (Linear, KNN).

For information about the training workflow and how these models are orchestrated, see [Training Workflow and Architecture](#3.1). For information about ensemble methods that combine these models, see [Ensemble Methods](#2.3).

## Model Hierarchy and AbstractModel Interface

All tabular models inherit from `AbstractModel`, which provides a universal interface for training, prediction, and serialization. This abstraction enables polymorphic handling across the framework.

### AbstractModel Core Interface

The `AbstractModel` class [core/src/autogluon/core/models/abstract/abstract_model.py:170-1100]() defines the fundamental model interface:

**Key Attributes:**
- `ag_key`: Model identifier used in hyperparameters (e.g., `"GBM"`, `"CAT"`)
- `ag_name`: Human-readable model name (e.g., `"LightGBM"`, `"CatBoost"`)
- `ag_priority`: Training priority (higher values train first, default: 0-100)
- `ag_priority_by_problem_type`: Problem-specific priority overrides

**Core Methods:**
- `fit(X, y, **kwargs)`: Train the model
- `predict(X)`: Generate predictions
- `predict_proba(X)`: Generate prediction probabilities (classification)
- `save()` / `load()`: Model serialization
- `preprocess(X)`: Transform input data to model-ready format
- `get_info()`: Return model metadata

**Lifecycle Methods:**
- `_set_default_params()`: Set default hyperparameters
- `_get_default_searchspace()`: Define HPO search space
- `_preprocess()`: Model-specific preprocessing
- `_fit()`: Internal training logic
- `_estimate_memory_usage()`: Memory requirement estimation

Sources: [core/src/autogluon/core/models/abstract/abstract_model.py:170-500]()

### Model Inheritance Diagram

```mermaid
graph TB
    AbstractModel["AbstractModel<br/>Universal interface<br/>fit/predict/save/load"]
    
    subgraph "Tree-Based Models"
        LGBModel["LGBModel<br/>ag_key='GBM'<br/>ag_priority=90"]
        CatBoostModel["CatBoostModel<br/>ag_key='CAT'<br/>ag_priority=70"]
        XGBoostModel["XGBoostModel<br/>ag_key='XGB'<br/>ag_priority=40"]
        RFModel["RFModel<br/>ag_key='RF'<br/>ag_priority=80"]
    end
    
    subgraph "Neural Network Models"
        NNFastAiTabularModel["NNFastAiTabularModel<br/>ag_key='FASTAI'<br/>ag_priority=50"]
        TabularNeuralNetTorchModel["TabularNeuralNetTorchModel<br/>ag_key='NN_TORCH'<br/>ag_priority=25"]
    end
    
    subgraph "Classical Models"
        KNNModel["KNNModel<br/>ag_key='KNN'<br/>ag_priority=100"]
        LRModel["LinearModel<br/>ag_key='LR'<br/>ag_priority varies"]
    end
    
    AbstractModel --> LGBModel
    AbstractModel --> CatBoostModel
    AbstractModel --> XGBoostModel
    AbstractModel --> RFModel
    AbstractModel --> NNFastAiTabularModel
    AbstractModel --> TabularNeuralNetTorchModel
    AbstractModel --> KNNModel
    AbstractModel --> LRModel
```

Sources: [core/src/autogluon/core/models/abstract/abstract_model.py:170-210](), [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:34-49](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:30-42](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:26-34](), [tabular/src/autogluon/tabular/models/rf/rf_model.py:26-32]()

## Model Registration and Selection

Models are registered via the `ag_model_registry` and selected based on priority, problem type compatibility, and user-specified hyperparameters.

### Model Registry System

```mermaid
graph TB
    Registry["ag_model_registry<br/>Central model registration"]
    
    subgraph "Registration Process"
        ModelClass["Model Class<br/>Defines ag_key, ag_priority"]
        Register["@ag_model_registry.register<br/>Decorator registration"]
    end
    
    subgraph "Selection Process"
        Presets["get_preset_models()<br/>Construct model templates"]
        Priority["priority_map()<br/>Problem-specific priorities"]
        Filter["ModelFilter<br/>Include/exclude models"]
        Templates["Model Templates<br/>List[AbstractModel]"]
    end
    
    ModelClass --> Register
    Register --> Registry
    Registry --> Presets
    Registry --> Priority
    Presets --> Filter
    Filter --> Templates
    
    subgraph "Priority Examples"
        BinaryKNN["Binary: KNN priority=100"]
        MulticlassFastAI["Multiclass: FastAI priority=95"]
        SoftclassLGB["Softclass: LGBModel priority=100"]
    end
    
    Priority --> BinaryKNN
    Priority --> MulticlassFastAI
    Priority --> SoftclassLGB
```

**Priority Overrides by Problem Type:**
| Model | Default Priority | Multiclass | Softclass |
|-------|-----------------|------------|-----------|
| LGBModel | 90 | 90 | 100 |
| CatBoostModel | 70 | 70 | 60 |
| KNNModel | 100 | 100 | 100 |
| NNFastAiTabularModel | 50 | 95 | 50 |

Sources: [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:70-165](), [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:43-49](), [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:98-106]()

## Tree-Based Models

Tree-based models are the workhorse of AutoGluon tabular, offering strong performance across diverse datasets with minimal preprocessing.

### LightGBM (LGBModel)

**Implementation:** [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:34-400]()

**Key Characteristics:**
- Uses gradient boosting with histogram-based algorithms
- Supports GPU training via `device='gpu'` parameter
- Native handling of categorical features
- Fast training and inference

**Preprocessing Requirements:**
- Accepts: `R_BOOL`, `R_INT`, `R_FLOAT`, `R_CATEGORY`
- Renames features if they contain special characters `[`, `]`, `<` to avoid LightGBM errors
- No one-hot encoding required (native categorical support)

**Memory Estimation:**
```python
# Histogram memory usage dominates for high-dimensional data
histogram_mem = 20 * max_bins * num_features * num_leaves
# Example: 10000 features, 255 bins, 31 leaves → ~1.5 GB histogram
```

**Hyperparameters:** [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:57-63]()
- `num_boost_round`: Number of boosting iterations (default: 10000)
- `num_leaves`: Max leaves per tree (default: 128)
- `learning_rate`: Step size (default: varies by problem type)
- `feature_fraction`: Feature sampling ratio
- `min_data_in_leaf`: Minimum samples per leaf

**Early Stopping:**
- Adaptive strategy based on dataset size
- Uses `early_stopping_custom` callback with time limit enforcement
- Monitors validation metric specified by `stopping_metric`

Sources: [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:34-300]()

### XGBoost (XGBoostModel)

**Implementation:** [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:26-250]()

**Key Characteristics:**
- Gradient boosting with column-wise parallelization
- Supports GPU via `device='cuda:0'`
- Requires one-hot encoding of categoricals (default)
- Experimental native categorical support via `enable_categorical=True`

**Preprocessing Pipeline:**
```mermaid
graph LR
    Input["Input DataFrame"]
    CheckOHE["enable_categorical?"]
    OHE["One-Hot Encode<br/>via OheFeatureGenerator"]
    SkipOHE["Pass categorical<br/>features directly"]
    Output["Preprocessed Data"]
    
    Input --> CheckOHE
    CheckOHE -->|False| OHE
    CheckOHE -->|True| SkipOHE
    OHE --> Output
    SkipOHE --> Output
```

**One-Hot Encoding Logic:**
- Uses `OheFeatureGenerator` [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:65-76]()
- Limits categories via `proc.max_category_levels` (default: 100)
- High-cardinality features are dropped

**Hyperparameters:**
- `n_estimators`: Number of trees
- `max_depth`: Maximum tree depth
- `learning_rate`: Step size
- `tree_method`: Algorithm (default: `'hist'`)
- `device`: Training device (CPU or GPU)

Sources: [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:26-200]()

### CatBoost (CatBoostModel)

**Implementation:** [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:30-300]()

**Key Characteristics:**
- Native categorical feature support (no encoding needed)
- Ordered boosting for reduced overfitting
- GPU support with automatic memory management
- Special handling of missing values in categoricals

**Categorical Feature Handling:**
```python
# Special preprocessing for categoricals
if '__NaN__' in categories:
    X[col] = X[col].fillna('__NaN__')
else:
    X[col] = X[col].cat.add_categories('__NaN__').fillna('__NaN__')
```

**Memory Estimation:** [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:78-117]()
```python
# Histogram memory formula
histogram_mem = 24 * (2 ** effective_depth) * num_features * border_count
# Example: depth=6, 10000 features, 254 borders → ~3.1 GB
```

**Hyperparameters:**
- `iterations`: Number of boosting iterations
- `depth`: Tree depth (default: 6)
- `learning_rate`: Step size
- `border_count`: Number of splits for numerical features (default: 254)
- `random_seed`: Reproducibility seed

**Problem-Specific Behavior:**
- For `QUANTILE` problem type: Uses custom loss via `quantile_loss_function`
- For `SOFTCLASS` problem type: Uses `RMSEWithUncertainty` loss

Sources: [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:30-250]()

### Random Forest (RFModel)

**Implementation:** [tabular/src/autogluon/tabular/models/rf/rf_model.py:26-300]()

**Key Characteristics:**
- Uses scikit-learn RandomForest with optional Intel sklearnex backend
- Converts all categoricals to label encoding (no one-hot encoding)
- Supports LOO (Leave-One-Out) OOF prediction for efficient bagging
- Can be compiled to ONNX for faster inference

**Preprocessing Pipeline:**
```mermaid
graph LR
    Input["Input DataFrame"]
    LabelEncode["LabelEncoderFeatureGenerator<br/>Encode categoricals"]
    FillNA["fillna(0)<br/>Handle missing values"]
    ToNumpy["to_numpy(dtype=float32)"]
    Output["NumPy Array"]
    
    Input --> LabelEncode
    LabelEncode --> FillNA
    FillNA --> ToNumpy
    ToNumpy --> Output
```

**Backend Selection:**
- Uses `sklearnex` backend if available and `use_daal=True`
- sklearnex provides 20-40x speedup with no quality loss
- Falls back to sklearn if sklearnex unavailable

**Hyperparameters:**
- `n_estimators`: Number of trees (default: 300)
- `max_leaf_nodes`: Capped at 15000 to limit memory usage
- `min_samples_leaf`: Minimum samples per leaf
- `max_features`: Features per split (default: `'sqrt'` for classification)
- `bootstrap`: Sampling with replacement

**Quantile Support:**
- For `QUANTILE` problem type, uses `RandomForestQuantileRegressor`
- Stores leaf values for quantile prediction

Sources: [tabular/src/autogluon/tabular/models/rf/rf_model.py:26-200]()

### Tree Model Comparison

| Feature | LGBModel | XGBoostModel | CatBoostModel | RFModel |
|---------|----------|--------------|---------------|---------|
| **Categorical Handling** | Native | OHE (default) | Native | Label Encode |
| **Default Priority** | 90 | 40 | 70 | 80 |
| **GPU Support** | Yes | Yes | Yes | No |
| **Memory Efficiency** | High | Medium | Medium | Low |
| **Training Speed** | Fast | Medium | Slow | Fast |
| **Inference Speed** | Fast | Fast | Medium | Medium |
| **Backend Options** | LightGBM | XGBoost | CatBoost | sklearn/sklearnex |

Sources: [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:34-49](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:26-34](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:30-42](), [tabular/src/autogluon/tabular/models/rf/rf_model.py:26-32]()

## Neural Network Models

Neural network models provide deep learning capabilities with automatic architecture selection and hyperparameter tuning.

### FastAI Tabular (NNFastAiTabularModel)

**Implementation:** [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:65-500]()

**Key Characteristics:**
- FastAI v1 neural network with tabular embeddings
- Automatic feature normalization and encoding
- One-cycle policy training schedule
- Y-scaling for regression problems

**Architecture:**
```mermaid
graph TB
    Input["Input Features"]
    
    subgraph "Feature Processing"
        Cont["Continuous Features<br/>StandardScaler normalization"]
        Cat["Categorical Features<br/>Embedding layers"]
    end
    
    subgraph "Network Architecture"
        Emb["Embedding Dropout<br/>emb_drop"]
        FC1["Fully Connected Layer 1<br/>+ Dropout ps[0]"]
        FC2["Fully Connected Layer 2<br/>+ Dropout ps[1]"]
        Output["Output Layer"]
    end
    
    Input --> Cont
    Input --> Cat
    Cont --> FC1
    Cat --> Emb
    Emb --> FC1
    FC1 --> FC2
    FC2 --> Output
```

**Preprocessing:** [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:160-208]()
- Continuous features: Mean/std normalization
- Categorical features: Label encoding with `Categorify`
- High-cardinality categoricals (>10000 unique) are dropped
- Missing values filled with column mean

**Y-Scaling for Regression:**
```python
if problem_type == REGRESSION:
    y_scaler = StandardScaler()  # Default
    # Optional: MinMaxScaler for QUANTILE
    
if clipping:
    # Clip predictions to inferred y_range
    y_min, y_max = infer_y_range(y, y_range_extend=0.05)
```

**Hyperparameters:** [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:244-282]()
- `layers`: Hidden layer sizes (default: auto-inferred)
- `emb_drop`: Embedding dropout (default: 0.1)
- `ps`: Linear layer dropout rates (default: [0.1])
- `bs`: Batch size (default: 256, auto-adjusted)
- `lr`: Learning rate (default: 1e-2)
- `epochs`: Training epochs (default: 30)

**Early Stopping:**
- Custom `EarlyStoppingCallbackWithTimeLimit`
- Monitors validation metric with patience
- Enforces time limits during training

Sources: [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:65-450]()

### PyTorch Tabular (TabularNeuralNetTorchModel)

**Implementation:** [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py:42-800]()

**Key Characteristics:**
- PyTorch-based implementation with custom architectures
- Supports numerical and categorical embeddings
- Early stopping with adaptive strategies
- Quantile regression support

**Data Preprocessing Pipeline:**
```mermaid
graph TB
    Input["Input DataFrame"]
    
    subgraph "create_preprocessor()"
        TypeMap["get_feature_type_map()<br/>Identify numeric/categorical"]
        ArrayMap["get_feature_arraycol_map()<br/>Map to array columns"]
        Transform["QuantileTransformer<br/>Normalize numerics"]
    end
    
    subgraph "TabularTorchDataset"
        Split["Split features by type"]
        ToTensor["Convert to PyTorch tensors"]
        DataLoader["DataLoader with batching"]
    end
    
    Input --> TypeMap
    TypeMap --> ArrayMap
    ArrayMap --> Transform
    Transform --> Split
    Split --> ToTensor
    ToTensor --> DataLoader
```

**Feature Processing:**
- Numerical features: `QuantileTransformer` normalization
- Categorical features: Embedding layers (dim = min(embedding_size, num_categories))
- Drops features with constant values
- Handles missing values via preprocessing

**Architecture Components:**
- Embedding layers for categoricals
- Fully connected layers with batch normalization
- Dropout regularization
- Problem-specific output activation

**Hyperparameters:**
- `layers`: Hidden layer configuration
- `dropout`: Dropout probability
- `embedding_size_factor`: Embedding dimension multiplier
- `learning_rate`: Optimizer learning rate
- `weight_decay`: L2 regularization
- `batch_size`: Training batch size

**Early Stopping Strategies:**
```python
# Adaptive early stopping
if strategy == "adaptive":
    es = AdaptiveES(...)
elif strategy == "simple":
    es = SimpleES(patience=patience)
else:
    es = NoES()  # No early stopping
```

Sources: [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py:42-400]()

### Neural Network Comparison

| Feature | NNFastAiTabularModel | TabularNeuralNetTorchModel |
|---------|---------------------|---------------------------|
| **Framework** | FastAI v1 | PyTorch |
| **Priority** | 50 (95 for multiclass) | 25 |
| **Preprocessing** | Built-in FastAI transforms | Custom quantile transformer |
| **Training Schedule** | One-cycle policy | Standard optimizer |
| **Y-Scaling** | StandardScaler + clipping | Optional |
| **Inference Speed** | Medium | Medium |
| **GPU Required** | Recommended | Recommended |

Sources: [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:98-106](), [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py:50-52]()

## Classical Models

Classical machine learning models provide fast training and interpretable predictions.

### K-Nearest Neighbors (KNNModel)

**Implementation:** [tabular/src/autogluon/tabular/models/knn/knn_model.py:23-400]()

**Key Characteristics:**
- Uses scikit-learn KNN with optional Intel sklearnex backend
- Supports Leave-One-Out (LOO) OOF predictions without bagging
- Memory-based algorithm (stores training data)
- Requires feature normalization

**Backend Selection:**
```python
if use_daal:
    from sklearnex.neighbors import KNeighborsClassifier
    # 20-40x+ faster than sklearn
else:
    from sklearn.neighbors import KNeighborsClassifier
```

**Preprocessing:**
- Accepts only numerical features: `R_FLOAT`, `R_INT`, `S_BOOL`
- Categorical features are dropped
- No built-in normalization (should normalize upstream)

**LOO OOF Generation:**
- Can compute out-of-fold predictions via leave-one-out
- Set `use_child_oof=True` in `BaggedEnsembleModel`
- Avoids training k_fold models

**Hyperparameters:**
- `n_neighbors`: Number of neighbors (default: 5)
- `weights`: Weighting scheme (`'uniform'` or `'distance'`)
- `p`: Distance metric power (1=manhattan, 2=euclidean)

**Memory Considerations:**
- Stores entire training dataset
- Memory usage = size(X_train) + size(distance_matrix)
- Can cause OOM on large datasets

Sources: [tabular/src/autogluon/tabular/models/knn/knn_model.py:23-200]()

### Linear Models (LinearModel)

**Implementation:** [tabular/src/autogluon/tabular/models/lr/lr_model.py:31-400]()

**Key Characteristics:**
- Ridge regression for regression problems
- Logistic regression for classification
- Extensive preprocessing with sklearn pipelines
- Fast training and inference

**Preprocessing Pipeline:**
```mermaid
graph TB
    Input["Input DataFrame"]
    
    subgraph "Feature Type Processing"
        Numeric["Numeric Features<br/>SimpleImputer + StandardScaler"]
        Categorical["Categorical Features<br/>One-Hot Encoding"]
        Text["Text Features<br/>TfidfVectorizer"]
    end
    
    subgraph "ColumnTransformer"
        Combine["Combine all features"]
        Pipeline["sklearn Pipeline"]
    end
    
    subgraph "Model"
        Ridge["Ridge/LogisticRegression"]
        Fit["fit() with solver"]
    end
    
    Input --> Numeric
    Input --> Categorical
    Input --> Text
    Numeric --> Combine
    Categorical --> Combine
    Text --> Combine
    Combine --> Pipeline
    Pipeline --> Ridge
    Ridge --> Fit
```

**Feature Handling:**
- Numerical: Impute missing → StandardScaler
- Categorical: One-hot encoding (drops high-cardinality)
- Text: TF-IDF vectorization with `NlpDataPreprocessor`

**Hyperparameters:**
- `penalty`: Regularization type (`'l1'`, `'l2'`, `'elasticnet'`)
- `C`: Inverse regularization strength
- `max_iter`: Maximum solver iterations
- `solver`: Optimization algorithm (auto-selected based on penalty)

**Solver Selection:** [tabular/src/autogluon/tabular/models/lr/lr_model.py:24]()
```python
# Auto-selects based on penalty and problem type
solver = _get_solver(penalty=penalty, problem_type=problem_type)
```

Sources: [tabular/src/autogluon/tabular/models/lr/lr_model.py:31-300]()

## Model-Specific Preprocessing Requirements

Different models have different data type requirements and preprocessing needs.

### Preprocessing Requirements Table

| Model | Accepted Raw Types | Special Handling | Categorical Encoding |
|-------|-------------------|------------------|---------------------|
| **LGBModel** | BOOL, INT, FLOAT, CATEGORY | Rename features with special chars | Native |
| **CatBoostModel** | BOOL, INT, FLOAT, CATEGORY | Fill NaN in categoricals with `'__NaN__'` | Native |
| **XGBoostModel** | BOOL, INT, FLOAT, CATEGORY | OHE high-cardinality categoricals | One-Hot or Native |
| **RFModel** | All types | Label encode categoricals, fillna(0) | Label Encoding |
| **NNFastAiTabularModel** | INT, FLOAT, OBJECT, CATEGORY, BOOL | Normalize continuous features | Embedding |
| **TabularNeuralNetTorchModel** | BOOL, INT, FLOAT, CATEGORY | QuantileTransformer for numerics | Embedding |
| **KNNModel** | FLOAT, INT, BOOL | Drop categoricals | N/A |
| **LinearModel** | All types | Extensive sklearn pipeline | One-Hot |

Sources: [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:50-56](), [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:60-72](), [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:50-56](), [tabular/src/autogluon/tabular/models/rf/rf_model.py:51-56]()

### Preprocessing Workflow by Model Type

```mermaid
graph TB
    Input["Raw DataFrame"]
    
    subgraph "Tree Models"
        TreePrep["Minimal Preprocessing"]
        LGB["LGBModel:<br/>Rename special chars"]
        CAT["CatBoostModel:<br/>Fill categorical NaN"]
        XGB["XGBoostModel:<br/>Optional OHE"]
        RF["RFModel:<br/>Label encode + fillna(0)"]
    end
    
    subgraph "Neural Networks"
        NNPrep["Extensive Normalization"]
        FastAI["FastAI:<br/>StandardScaler + Categorify"]
        Torch["PyTorch:<br/>QuantileTransformer"]
    end
    
    subgraph "Classical Models"
        ClassicalPrep["Feature Engineering"]
        KNN["KNN:<br/>Drop categoricals"]
        Linear["Linear:<br/>Pipeline with OHE + TF-IDF"]
    end
    
    Input --> TreePrep
    Input --> NNPrep
    Input --> ClassicalPrep
    
    TreePrep --> LGB
    TreePrep --> CAT
    TreePrep --> XGB
    TreePrep --> RF
    
    NNPrep --> FastAI
    NNPrep --> Torch
    
    ClassicalPrep --> KNN
    ClassicalPrep --> Linear
```

Sources: [core/src/autogluon/core/models/abstract/abstract_model.py:547-652]()

## Hyperparameter Configuration

Each model defines default hyperparameters and search spaces for HPO.

### Hyperparameter Sources

Models specify hyperparameters through three mechanisms:

1. **Default Parameters:** [core/src/autogluon/core/models/abstract/abstract_model.py:454-456]()
```python
def _set_default_params(self):
    # Set model-specific defaults
    default_params = get_param_baseline(problem_type=self.problem_type)
    for param, val in default_params.items():
        self._set_default_param_value(param, val)
```

2. **Search Spaces:** [core/src/autogluon/core/models/abstract/abstract_model.py:507-527]()
```python
def _get_default_searchspace(self) -> dict:
    # Return hyperparameter search space for HPO
    return get_default_searchspace(problem_type=self.problem_type)
```

3. **User Overrides:**
Users can specify hyperparameters in `TabularPredictor.fit()`:
```python
hyperparameters = {
    'GBM': {'num_leaves': 64, 'learning_rate': 0.05},
    'CAT': {'depth': 8, 'iterations': 500},
}
```

### Auxiliary Parameters (ag_args_fit)

Special parameters that control training behavior:

**Common ag_args_fit Parameters:**
| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_cpus` | CPU cores to use | `'auto'` |
| `num_gpus` | GPUs to use | 0 |
| `time_limit` | Max training time (seconds) | None |
| `early_stop` | Early stopping rounds | `'adaptive'` |
| `max_memory_usage_ratio` | Memory limit multiplier | 1.0 |

**Model-Specific ag_args_fit:**
- LGBModel: `dart_retrain` (whether to retrain in dart mode)
- NNFastAiTabularModel: `_num_cpus_infer` (CPUs for inference)
- TabularNeuralNetTorchModel: `num_dataloading_workers`

Sources: [core/src/autogluon/core/models/abstract/abstract_model.py:287-357](), [core/src/autogluon/core/models/abstract/abstract_model.py:468-499]()

### Preset Configurations

AutoGluon provides preset hyperparameter configurations:

**Available Presets:**
- `'default'`: Balanced quality and speed
- `'zeroshot'`: 100-model portfolio from TabRepo
- `'light'`: Faster, smaller models
- `'very_light'`: Minimal resource usage
- `'toy'`: Extremely fast for prototyping

**Preset Processing:** [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:70-165]()
```python
models, model_args_fit = get_preset_models(
    path=path,
    problem_type=problem_type,
    eval_metric=eval_metric,
    hyperparameters=hyperparameters,
    level=level,
)
```

Sources: [tabular/src/autogluon/tabular/trainer/model_presets/presets.py:70-165](), [tabular/src/autogluon/tabular/configs/hyperparameter_configs.py]()

## Memory Estimation

Models implement memory estimation to avoid out-of-memory errors during training.

### Memory Estimation Interface

```python
def _estimate_memory_usage(self, X: pd.DataFrame, **kwargs) -> int:
    """Return expected peak memory usage in bytes during fit."""
    hyperparameters = self._get_model_params()
    return self.estimate_memory_usage_static(
        X=X, 
        hyperparameters=hyperparameters,
        **kwargs
    )
```

### Model-Specific Memory Formulas

**LGBModel:** [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:82-129]()
```python
# Data memory
data_mem = data_size * 5 + data_size / 4 * num_classes

# Histogram memory (dominant for high dimensions)
histogram_mem = 20 * max_bins * num_features * num_leaves

total_mem = data_mem + histogram_mem
```

**CatBoostModel:** [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:78-117]()
```python
# Histogram memory (depth-dependent)
effective_depth = max(min(depth+1, 7), depth)
histogram_mem = 24 * (2 ** effective_depth) * num_features * border_count

total_mem = data_mem + histogram_mem + baseline_memory
```

**Usage in Training:**
```python
# Check memory before fitting
available_memory = ResourceManager.get_available_virtual_mem()
required_memory = model._estimate_memory_usage(X)

if required_memory > available_memory * max_memory_usage_ratio:
    raise NotEnoughMemoryError(...)
```

Sources: [core/src/autogluon/core/models/abstract/abstract_model.py:104-108](), [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:77-129]()

## Random Seed Management

Models implement deterministic training through random seed management.

### Seed Initialization

Each model extracts its random seed from hyperparameters:

```python
def _get_random_seed_from_hyperparameters(self, hyperparameters: dict) -> int | None | str:
    """Extract random seed from hyperparameters."""
    # LGBModel
    return hyperparameters.get("seed_value", hyperparameters.get("seed", "N/A"))
    
    # XGBoostModel
    return hyperparameters.get("seed", "N/A")
    
    # CatBoostModel
    return hyperparameters.get("random_seed", "N/A")
```

### Seed Lifecycle

```mermaid
graph LR
    UserSeed["User Specifies seed<br/>or uses default"]
    InitRand["init_random_seed()<br/>Called during model init"]
    Extract["_get_random_seed_from_hyperparameters()"]
    Store["self.random_seed = seed"]
    Fit["_fit() applies seed<br/>to model training"]
    
    UserSeed --> InitRand
    InitRand --> Extract
    Extract --> Store
    Store --> Fit
```

**Default Seeds by Model:**
- `AbstractModel.default_random_seed = 0`
- `BaggedEnsembleModel._random_state = 0`
- Can be overridden via `model_random_seed` parameter in bagging

Sources: [core/src/autogluon/core/models/abstract/abstract_model.py:217](), [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:131-136]()

## Model Tags System

Models use tags to declare capabilities and constraints.

### Tag Categories

**Available Tags:**
| Tag | Description | Default |
|-----|-------------|---------|
| `can_refit_full` | Supports refitting on full data | True |
| `valid_oof` | Can produce valid OOF predictions | False |
| `can_estimate_memory_usage_static` | Memory estimation available | False |
| `handles_text` | Native text feature support | False |
| `handles_categorical` | Native categorical support | Varies |

### Tag Implementation

```python
@classmethod
def _class_tags(cls) -> dict:
    """Class-level tags (fixed)."""
    return _DEFAULT_CLASS_TAGS

def _more_tags(self) -> dict:
    """Instance-level tags (can vary)."""
    return {
        'valid_oof': True,  # KNN supports LOO OOF
        'can_refit_full': False,  # Some models can't refit
    }
```

### Tag Usage Examples

**Bagging Validation:**
```python
if use_child_oof and not model._get_tags_child().get('valid_oof', False):
    raise AssertionError("Model does not support use_child_oof")
```

**Memory Estimation Check:**
```python
if model.can_estimate_memory_usage_static():
    mem_usage = model.estimate_memory_usage_static(X)
```

Sources: [core/src/autogluon/core/models/abstract/abstract_model.py:57-99](), [core/src/autogluon/core/models/abstract/_tags.py]()

## Model Info and Metadata

Each model tracks training metadata accessible via `get_info()`.

### Info Dictionary Structure

```python
info = {
    'name': 'LightGBM_BAG_L1/T1',
    'model_type': LGBModel,
    'fit_time': 123.45,
    'predict_time': 0.56,
    'val_score': 0.92,
    'hyperparameters': {'num_leaves': 128, ...},
    'hyperparameters_fit': {'num_boost_round': 187, ...},
    'ag_args_fit': {'num_cpus': 4, ...},
    'features': ['feature1', 'feature2', ...],
    'num_features': 100,
    'memory_size': 12345678,  # bytes
    'can_infer': True,
    'is_fit': True,
}
```

### Info Collection Points

```mermaid
graph TB
    Init["Model Initialization"]
    FitStart["fit() called"]
    FitEnd["fit() completed"]
    GetInfo["get_info() called"]
    
    subgraph "Metadata Tracked"
        Times["fit_time<br/>predict_time<br/>compile_time"]
        Scores["val_score"]
        Params["hyperparameters<br/>params_trained"]
        Features["features<br/>feature_metadata"]
        Size["memory_size<br/>disk_size"]
    end
    
    Init --> FitStart
    FitStart --> Times
    FitEnd --> Scores
    FitEnd --> Params
    FitStart --> Features
    GetInfo --> Size
    
    Times --> GetInfo
    Scores --> GetInfo
    Params --> GetInfo
    Features --> GetInfo
```

**Key Info Methods:**
- `get_info()`: Return full info dict
- `get_memory_size()`: Model memory footprint
- `get_disk_size()`: On-disk model size
- `get_params()`: Constructor parameters for cloning

Sources: [core/src/autogluon/core/models/abstract/abstract_model.py:834-1000](), [core/src/autogluon/core/trainer/abstract_trainer.py:107-117]()

---

# Page: TimeSeriesPredictor

# TimeSeriesPredictor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [timeseries/src/autogluon/timeseries/learner.py](timeseries/src/autogluon/timeseries/learner.py)
- [timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py](timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py)
- [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py](timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py)
- [timeseries/src/autogluon/timeseries/models/multi_window/multi_window_model.py](timeseries/src/autogluon/timeseries/models/multi_window/multi_window_model.py)
- [timeseries/src/autogluon/timeseries/predictor.py](timeseries/src/autogluon/timeseries/predictor.py)
- [timeseries/tests/unittests/models/test_gluonts.py](timeseries/tests/unittests/models/test_gluonts.py)
- [timeseries/tests/unittests/models/test_mlforecast.py](timeseries/tests/unittests/models/test_mlforecast.py)
- [timeseries/tests/unittests/models/test_models.py](timeseries/tests/unittests/models/test_models.py)
- [timeseries/tests/unittests/test_learner.py](timeseries/tests/unittests/test_learner.py)
- [timeseries/tests/unittests/test_predictor.py](timeseries/tests/unittests/test_predictor.py)

</details>



## Purpose and Scope

`TimeSeriesPredictor` is AutoGluon's high-level API for automated time series forecasting. It provides a simple interface for training and deploying multiple forecasting models, automatically handling model selection, hyperparameter tuning, and ensemble creation to produce probabilistic multi-step-ahead forecasts.

This document covers the `TimeSeriesPredictor` class, its initialization parameters, training workflow, and prediction mechanisms. For details on specific model implementations, see [Time Series Training Architecture](#4.2), [Tabular-Based Time Series Models](#4.3), [Statistical and Local Models](#4.4), [Deep Learning Models](#4.5), and [Chronos Foundation Models](#4.6). For information about the `TimeSeriesDataFrame` data structure used by the predictor, see [TimeSeriesDataFrame and Data Handling](#4.1).

---

## Architecture Overview

`TimeSeriesPredictor` follows a three-tier architecture: **Predictor → Learner → Trainer**. This design separates user-facing API, feature engineering and data orchestration, and model training logic.

```mermaid
graph TD
    User["User Code"]
    Predictor["TimeSeriesPredictor<br/>(predictor.py)"]
    Learner["TimeSeriesLearner<br/>(learner.py)"]
    Trainer["TimeSeriesTrainer<br/>(trainer.py)"]
    Models["Model Layer<br/>AbstractTimeSeriesModel"]
    
    User -->|"fit()<br/>predict()<br/>leaderboard()"| Predictor
    Predictor -->|"delegates to"| Learner
    Learner -->|"manages"| Trainer
    Trainer -->|"orchestrates"| Models
    
    Predictor -->|"validates data<br/>manages freq<br/>handles paths"| Predictor
    Learner -->|"feature generation<br/>covariate alignment<br/>data transformation"| Learner
    Trainer -->|"model fitting<br/>ensembling<br/>caching"| Trainer
```

**Responsibilities by Layer:**

| Layer | Class | Primary Responsibilities |
|-------|-------|-------------------------|
| **Predictor** | `TimeSeriesPredictor` | User API, data validation, frequency inference, path management, logging |
| **Learner** | `TimeSeriesLearner` | Feature generation, covariate alignment, data transformation, train/val split coordination |
| **Trainer** | `TimeSeriesTrainer` | Model instantiation and fitting, hyperparameter tuning, ensemble creation, prediction caching |
| **Models** | `AbstractTimeSeriesModel` subclasses | Individual model training and prediction logic |

Sources: [timeseries/src/autogluon/timeseries/predictor.py:34-226](), [timeseries/src/autogluon/timeseries/learner.py:19-50]()

---

## Initialization and Configuration

### Constructor Parameters

The `TimeSeriesPredictor` constructor configures the forecasting problem specification and output settings:

```mermaid
graph LR
    Init["TimeSeriesPredictor.__init__()"]
    
    subgraph "Core Parameters"
        Target["target: str<br/>(default='target')"]
        PredLen["prediction_length: int<br/>(default=1)"]
        Freq["freq: str | None<br/>(optional)"]
    end
    
    subgraph "Evaluation"
        Metric["eval_metric: str | TimeSeriesScorer<br/>(default='WQL')"]
        Quantiles["quantile_levels: list[float]<br/>(default=[0.1,...,0.9])"]
        HorizonWeight["horizon_weight: list[float]<br/>(optional)"]
    end
    
    subgraph "Covariates"
        Known["known_covariates_names: list[str]<br/>(optional)"]
    end
    
    subgraph "I/O"
        Path["path: str | Path<br/>(optional)"]
        Verbosity["verbosity: int<br/>(default=2)"]
        Cache["cache_predictions: bool<br/>(default=True)"]
    end
    
    Init --> Target
    Init --> PredLen
    Init --> Freq
    Init --> Metric
    Init --> Quantiles
    Init --> Known
    Init --> Path
```

**Key Initialization Steps:**

1. **Frequency Standardization** [timeseries/src/autogluon/timeseries/predictor.py:195-202](): If `freq` is provided, it is standardized using pandas offset aliases (e.g., "T" → "min", "Y" → "YE")

2. **Quantile Level Processing** [timeseries/src/autogluon/timeseries/predictor.py:209-211](): Quantile levels are sorted, and P50 (median) is automatically added if not present for internal use

3. **Learner Initialization** [timeseries/src/autogluon/timeseries/predictor.py:212-221](): A `TimeSeriesLearner` instance is created with the forecasting configuration

4. **Path Setup** [timeseries/src/autogluon/timeseries/predictor.py:166-172](): Output directory is created, with warning if S3 paths are provided (not supported)

Sources: [timeseries/src/autogluon/timeseries/predictor.py:146-226]()

---

## Training Workflow

The `fit()` method orchestrates the complete training pipeline, including data preprocessing, model training, validation, and ensemble construction.

### Training Pipeline Overview

```mermaid
graph TD
    Start["predictor.fit(train_data)"]
    
    CheckData["_check_and_prepare_data_frame()<br/>Validate & preprocess data"]
    InferFreq["Infer or validate frequency"]
    FilterShort["_filter_useless_train_data()<br/>Remove too-short series"]
    
    LearnerFit["learner.fit()<br/>Feature generation"]
    TrainerFit["trainer.fit()<br/>Model training"]
    
    ModelLoop["For each model in hyperparameters:"]
    FitModel["Fit model with CV"]
    CacheOOF["Cache OOF predictions"]
    
    EnsembleCheck{"enable_ensemble<br/>& multiple models?"}
    CreateEnsemble["Create ensemble model"]
    
    RefitCheck{"refit_full=True?"}
    RefitModels["refit_full()<br/>Retrain on all data"]
    
    End["Return self"]
    
    Start --> CheckData
    CheckData --> InferFreq
    InferFreq --> FilterShort
    FilterShort --> LearnerFit
    LearnerFit --> TrainerFit
    TrainerFit --> ModelLoop
    ModelLoop --> FitModel
    FitModel --> CacheOOF
    CacheOOF --> ModelLoop
    ModelLoop --> EnsembleCheck
    EnsembleCheck -->|Yes| CreateEnsemble
    EnsembleCheck -->|No| RefitCheck
    CreateEnsemble --> RefitCheck
    RefitCheck -->|Yes| RefitModels
    RefitCheck -->|No| End
    RefitModels --> End
```

### Data Validation and Preprocessing

Before training begins, the predictor validates and preprocesses the input data through several stages:

**Stage 1: Data Frame Conversion and Validation** [timeseries/src/autogluon/timeseries/predictor.py:248-267]()

- Converts `pd.DataFrame`, `Path`, or `str` inputs to `TimeSeriesDataFrame`
- Validates that the target column has numeric dtype
- Converts target to `float64` and replaces infinities with NaN

**Stage 2: Index Sorting and Frequency Inference** [timeseries/src/autogluon/timeseries/predictor.py:297-320]()

```python
# Pseudocode representation of frequency handling
if not df.index.is_monotonic_increasing:
    df = df.sort_index()  # Sort by (item_id, timestamp)

if self.freq is None:
    # Infer frequency from data
    data_freq = df.infer_frequency(num_items=None, raise_if_irregular=True)
    self.freq = data_freq
else:
    # Validate and resample if needed
    data_freq = df.infer_frequency(num_items=None)
    if data_freq != self.freq:
        df = df.convert_frequency(freq=self.freq)
```

**Stage 3: Time Series Filtering** [timeseries/src/autogluon/timeseries/predictor.py:363-404]()

The predictor removes time series that are too short for the chosen validation settings:

| Validation Parameter | Impact on Minimum Length |
|---------------------|-------------------------|
| `prediction_length` | Each series must reserve this many steps for validation |
| `num_val_windows` | Multiple validation windows require longer series |
| `val_step_size` | Determines spacing between validation windows |

Minimum required length formula:
```
min_length = max(prediction_length + 1, 5) + prediction_length + (num_val_windows - 1) * val_step_size
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:406-425](), [timeseries/src/autogluon/timeseries/predictor.py:248-404]()

### Hyperparameters and Model Selection

The `hyperparameters` argument controls which models are trained:

**Dictionary Format:**
```python
hyperparameters = {
    "DeepAR": {},  # Use default hyperparameters
    "Theta": [
        {"decomposition_type": "additive"},
        {"seasonal_period": 1},
    ],  # Train two variants
    "SimpleFeedForward": {
        "max_epochs": space.Int(1, 10)  # HPO search space
    }
}
```

**Preset Strings:**
```python
# Use predefined model configurations
predictor.fit(train_data, hyperparameters="default")
# Options: "default", "light", "very_light"
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:510-556]()

### Multi-Window Backtesting

The `num_val_windows` parameter controls multi-window cross-validation for more robust model evaluation:

```mermaid
graph TD
    subgraph "num_val_windows = 3, val_step_size = 1"
        Window1["Window 1:<br/>Train: x x x x x<br/>Val: y y"]
        Window2["Window 2:<br/>Train: x x x x x x<br/>Val: y y"]
        Window3["Window 3:<br/>Train: x x x x x x x<br/>Val: y y"]
    end
    
    subgraph "Model Training"
        Model["Model trains on<br/>expanding windows"]
        OOF["OOF predictions<br/>cached per window"]
        Score["Val score = mean<br/>across windows"]
    end
    
    Window1 --> Model
    Window2 --> Model
    Window3 --> Model
    Model --> OOF
    OOF --> Score
```

The `refit_every_n_windows` parameter controls model retraining frequency:
- `refit_every_n_windows=1` (default): Refit for each window
- `refit_every_n_windows=None`: Fit once on first window only
- `refit_every_n_windows=k`: Refit every k windows

Sources: [timeseries/src/autogluon/timeseries/predictor.py:628-684]()

---

## Prediction Workflow

The `predict()` method generates forecasts for the next `prediction_length` time steps following each time series in the input data.

### Prediction Pipeline

```mermaid
graph TD
    Start["predictor.predict(data)"]
    
    AssertFit["_assert_is_fit()<br/>Check predictor is trained"]
    PrepData["_check_and_prepare_data_frame()<br/>Validate & preprocess"]
    
    LearnPredict["learner.predict()"]
    AlignCov["_align_covariates_with_forecast_index()<br/>Align known_covariates"]
    TrainPredict["trainer.predict()"]
    
    CacheCheck{"use_cache=True<br/>& cached?"}
    LoadCache["Load cached predictions"]
    
    SelectModel{"Specific model<br/>requested?"}
    PredictModel["model.predict()"]
    PredictBest["best_model.predict()"]
    
    Return["Return TimeSeriesDataFrame"]
    
    Start --> AssertFit
    AssertFit --> PrepData
    PrepData --> LearnPredict
    LearnPredict --> AlignCov
    AlignCov --> TrainPredict
    TrainPredict --> CacheCheck
    CacheCheck -->|Yes| LoadCache
    CacheCheck -->|No| SelectModel
    LoadCache --> Return
    SelectModel -->|Yes| PredictModel
    SelectModel -->|No| PredictBest
    PredictModel --> Return
    PredictBest --> Return
```

### Known Covariates Handling

When `known_covariates_names` are specified during initialization, the predictor expects future covariate values at prediction time:

**Covariate Alignment Process** [timeseries/src/autogluon/timeseries/learner.py:125-163]():

1. Generate expected forecast index (item_ids × timestamps)
2. Validate that `known_covariates` contains all required item_ids
3. Select rows matching forecast horizon timestamps
4. Raise error if any required values are missing

**Creating Future Covariates:**
```python
# Use helper function to generate required index
future_df = predictor.make_future_data_frame(data)
# future_df has the correct item_ids and timestamps
# User fills in covariate values

predictions = predictor.predict(data, known_covariates=future_df)
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:752-803](), [timeseries/src/autogluon/timeseries/learner.py:165-184]()

### Prediction Caching

The `cache_predictions` parameter enables automatic caching of model predictions:

| Cache Behavior | Description |
|---------------|-------------|
| **Enabled** (default) | Predictions stored to disk, reused across `predict()`, `evaluate()`, `leaderboard()` calls |
| **Disabled** | Models re-predict every time, slower but uses less disk space |

Cache is invalidated when:
- Model is retrained
- Different data is provided (checked via hash)
- Prediction parameters change (e.g., different `quantile_levels`)

Sources: [timeseries/src/autogluon/timeseries/predictor.py:131-136]()

---

## Model Types and Ensembling

`TimeSeriesPredictor` supports three categories of forecasting models, all inheriting from `AbstractTimeSeriesModel`:

### Model Category Hierarchy

```mermaid
graph TD
    Abstract["AbstractTimeSeriesModel<br/>(abstract_timeseries_model.py)"]
    
    subgraph "Statistical Models"
        Local["AbstractLocalModel"]
        Stats["StatsForecast Models<br/>ARIMA, ETS, Theta, etc."]
        Naive["Naive Baselines<br/>Seasonal, Moving Average"]
    end
    
    subgraph "ML Models (via MLForecast)"
        MLF["AbstractMLForecastModel"]
        Direct["DirectTabularModel"]
        Recursive["RecursiveTabularModel"]
    end
    
    subgraph "Deep Learning Models"
        GluonTS["AbstractGluonTSModel"]
        DeepAR["DeepARModel"]
        PatchTST["PatchTSTModel"]
        TFT["TemporalFusionTransformerModel"]
    end
    
    subgraph "Foundation Models"
        Chronos["ChronosModel"]
        Chronos2["Chronos2Model"]
    end
    
    subgraph "Ensembles"
        Ensemble["Ensemble Models<br/>WeightedEnsemble, etc."]
    end
    
    Abstract --> Local
    Abstract --> MLF
    Abstract --> GluonTS
    Abstract --> Chronos
    Abstract --> Ensemble
    
    Local --> Stats
    Local --> Naive
    MLF --> Direct
    MLF --> Recursive
    GluonTS --> DeepAR
    GluonTS --> PatchTST
    GluonTS --> TFT
```

Sources: [timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py:33-63](), [timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py:391-421]()

### Ensemble Construction

When `enable_ensemble=True` (default) and multiple models are trained, the predictor automatically creates ensemble models:

**Ensemble Creation Logic** [timeseries/src/autogluon/timeseries/predictor.py:421]():

```mermaid
graph LR
    Models["Base Models<br/>e.g., DeepAR, ETS, ARIMA"]
    
    Check{"len(models) > 1<br/>& enable_ensemble?"}
    
    Ensemble["WeightedEnsemble<br/>(default)"]
    Other["Or custom via<br/>ensemble_hyperparameters"]
    
    Best["model_best updated<br/>if ensemble best"]
    
    Models --> Check
    Check -->|Yes| Ensemble
    Check -->|Yes| Other
    Ensemble --> Best
    Other --> Best
```

**Ensemble Hyperparameters:**
```python
# Single-layer ensemble (default)
ensemble_hyperparameters = {
    "WeightedEnsemble": {"ensemble_size": 10}
}

# Multi-layer ensembling
ensemble_hyperparameters = [
    {"WeightedEnsemble": {"ensemble_size": 5}},  # Layer 1
    {"PerformanceWeightedEnsemble": {}},         # Layer 2
]
```

Multi-layer ensembling requires `num_val_windows` as a tuple specifying validation windows per layer.

Sources: [timeseries/src/autogluon/timeseries/predictor.py:605-670]()

---

## Evaluation and Model Selection

### Leaderboard and Scoring

The `leaderboard()` method provides a ranked comparison of all trained models:

```mermaid
graph LR
    Call["predictor.leaderboard(data)"]
    
    subgraph "Score Computation"
        Model1["Model 1.predict()"]
        Model2["Model 2.predict()"]
        ModelN["Model N.predict()"]
        Ensemble["Ensemble.predict()"]
    end
    
    subgraph "Leaderboard Columns"
        Cols["model<br/>score_val<br/>score_test<br/>pred_time_val<br/>fit_time"]
    end
    
    Sorted["Sorted by score_val<br/>(higher = better)"]
    
    Call --> Model1
    Call --> Model2
    Call --> ModelN
    Call --> Ensemble
    
    Model1 --> Cols
    Model2 --> Cols
    ModelN --> Cols
    Ensemble --> Cols
    
    Cols --> Sorted
```

**Leaderboard Output:**

| Column | Description |
|--------|-------------|
| `model` | Model name |
| `score_val` | Validation score (higher is better, sign-flipped if needed) |
| `score_test` | Test score on provided `data` (if `data` is not None) |
| `pred_time_val` | Prediction time on validation data (seconds) |
| `fit_time` | Training time (seconds) |

Sources: [timeseries/src/autogluon/timeseries/predictor.py:845-896]()

### Model Selection Strategy

The `model_best` attribute identifies the best performing model:

**Selection Criteria:**
1. Highest `score_val` on validation data
2. Uses `eval_metric` specified during initialization
3. Updated after `fit()`, `refit_full()`, and optionally after `leaderboard()`

**Accessing Best Model:**
```python
best_model_name = predictor.model_best
info = predictor.info()  # Contains best_model and best_model_score_val
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:927-939]()

---

## Advanced Features

### Refit Full

The `refit_full()` method retrains models on the complete dataset (training + validation) to potentially improve performance:

```mermaid
graph TD
    Start["predictor.refit_full()"]
    
    SelectModels{"model argument"}
    All["Refit all models"]
    Specific["Refit specific models"]
    
    subgraph "For each model"
        Template["convert_to_refit_full_template()"]
        Fit["model.fit(full_data)<br/>No validation data"]
        Suffix["Append '_FULL' suffix"]
        Update["Update model_refit_map"]
    end
    
    BestCheck{"set_best_to_refit_full?"}
    UpdateBest["Update model_best<br/>to refit version"]
    
    Return["Return model_refit_map<br/>{'original': 'original_FULL'}"]
    
    Start --> SelectModels
    SelectModels -->|"all"| All
    SelectModels -->|"specific"| Specific
    All --> Template
    Specific --> Template
    Template --> Fit
    Fit --> Suffix
    Suffix --> Update
    Update --> BestCheck
    BestCheck -->|Yes| UpdateBest
    BestCheck -->|No| Return
    UpdateBest --> Return
```

**Important Notes:**
- Not all models benefit from refit_full (e.g., some statistical models have `can_refit_full=False` tag)
- Can be enabled automatically during `fit()` with `refit_full=True` (only if `tuning_data=None`)

Sources: [timeseries/src/autogluon/timeseries/predictor.py:1045-1110]()

### Feature Importance

The `feature_importance()` method quantifies the contribution of covariates and static features:

```python
importance_df = predictor.feature_importance(
    data=test_data,
    features=["known_cov1", "static_feat1"],
    method="permutation",  # or "naive"
    subsample_size=50,
    num_iterations=10,
)
```

**Methods:**

| Method | Description |
|--------|-------------|
| `permutation` | Permute feature values and measure score degradation (robust) |
| `naive` | Remove feature and measure score degradation (faster) |

**Output Columns:**
- `importance`: Mean score change when feature is perturbed
- `stddev`: Standard deviation across iterations
- `p_value`: Statistical significance of importance
- `p99_high`, `p99_low`: 99% confidence interval bounds (if `include_confidence_band=True`)

Sources: [timeseries/src/autogluon/timeseries/predictor.py:1190-1274]()

### Persist and Unpersist

Memory management methods for production deployment:

**`persist()`** [timeseries/src/autogluon/timeseries/predictor.py:1135-1148]():
- Loads models into memory for fast prediction
- Prevents repeated model loading from disk
- Returns list of persisted model names

**`unpersist()`** [timeseries/src/autogluon/timeseries/predictor.py:1150-1160]():
- Removes models from memory
- Reduces memory footprint
- Models reloaded on next prediction

Sources: [timeseries/src/autogluon/timeseries/predictor.py:1135-1160]()

---

## Serialization and Loading

### Save and Load

The predictor supports full serialization and deserialization:

**Saving:**
```python
predictor.fit(train_data, hyperparameters={"DeepAR": {}})
predictor.save()  # Saves to predictor.path
```

**Loading:**
```python
loaded_predictor = TimeSeriesPredictor.load(path)
predictions = loaded_predictor.predict(new_data)
```

**Saved Artifacts:**

```mermaid
graph TD
    Root["predictor.path/"]
    
    subgraph "Predictor Files"
        PredPKL["predictor.pkl"]
        Version["version.txt"]
        Logs["logs/predictor_log.txt"]
    end
    
    subgraph "Learner Files"
        Learner["learner.pkl"]
        FeatGen["feature_generator.pkl"]
    end
    
    subgraph "Trainer Files"
        Trainer["trainer.pkl"]
        TrainData["train_data.pkl"]
        ValData["val_data.pkl"]
    end
    
    subgraph "Models"
        Model1["models/Model1/model.pkl"]
        Model2["models/Model2/model.pkl"]
        Ensemble["models/WeightedEnsemble/model.pkl"]
    end
    
    subgraph "Cache"
        PredCache["cache/predictions/*.pkl"]
    end
    
    Root --> PredPKL
    Root --> Version
    Root --> Logs
    Root --> Learner
    Root --> Trainer
    Root --> Model1
    Root --> Model2
    Root --> Ensemble
    Root --> PredCache
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:1294-1337]()

### Version Compatibility

Version checking is performed during load to warn about compatibility issues:

```python
# Automatic version check during load
predictor = TimeSeriesPredictor.load(path)
# Logs warning if saved with different AutoGluon version
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:1327-1333]()

---

## Configuration and Presets

### Preset Configurations

The `presets` argument in `fit()` provides pre-configured settings for common use cases:

| Preset | Models Included | Best For |
|--------|----------------|----------|
| `fast_training` | Statistical models (ETS, Theta, Naive) + DirectTabular | Quick experiments, small datasets |
| `medium_quality` | Above + DeepAR, TFT, Chronos2-small | Balanced accuracy and speed |
| `high_quality` | Wide variety: DL, ML, statistical | Maximum accuracy, longer training |
| `best_quality` | Same as high_quality + multi-window backtesting (`num_val_windows=3`) | Production deployments |
| `chronos2` | Chronos-2 base (zero-shot) | Pretrained foundation model |
| `chronos2_ensemble` | Chronos-2 base + fine-tuned Chronos-2 small | Best pretrained performance |

**Usage:**
```python
predictor.fit(
    train_data,
    presets="high_quality",
    time_limit=3600,  # User args override preset defaults
)
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:475-506]()

### Evaluation Metrics

Available evaluation metrics (specified via `eval_metric` during initialization):

**Probabilistic Metrics (for quantile forecasts):**
- `WQL` (Weighted Quantile Loss) - default
- `SQL` (Scaled Quantile Loss)

**Point Forecast Metrics (evaluated on mean):**
- `MAE` (Mean Absolute Error)
- `MAPE` (Mean Absolute Percentage Error)
- `MASE` (Mean Absolute Scaled Error)
- `MSE` (Mean Squared Error)
- `RMSE` (Root Mean Squared Error)
- `RMSLE` (Root Mean Squared Logarithmic Error)
- `RMSSE` (Root Mean Squared Scaled Error)
- `SMAPE` (Symmetric Mean Absolute Percentage Error)
- `WAPE` (Weighted Absolute Percentage Error)

Sources: [timeseries/src/autogluon/timeseries/predictor.py:69-91]()

---

## Code Entity Reference

### Key Classes

| Class | File | Purpose |
|-------|------|---------|
| `TimeSeriesPredictor` | [timeseries/src/autogluon/timeseries/predictor.py:34]() | Main user-facing API |
| `TimeSeriesLearner` | [timeseries/src/autogluon/timeseries/learner.py:19]() | Feature engineering and data orchestration |
| `TimeSeriesTrainer` | Referenced via `predictor._trainer` | Model training and ensembling |
| `TimeSeriesDataFrame` | Used throughout | Specialized pandas MultiIndex DataFrame for time series |
| `AbstractTimeSeriesModel` | [timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py:391]() | Base class for all forecasting models |

### Key Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `fit()` | `fit(train_data, ...)` | Train forecasting models |
| `predict()` | `predict(data, known_covariates, ...)` | Generate forecasts |
| `leaderboard()` | `leaderboard(data, extra_metrics, ...)` | Model comparison |
| `evaluate()` | `evaluate(data, metric, ...)` | Score on test data |
| `refit_full()` | `refit_full(model, ...)` | Retrain on full dataset |
| `feature_importance()` | `feature_importance(data, features, ...)` | Feature contribution analysis |
| `save()` / `load()` | `save()`, `TimeSeriesPredictor.load(path)` | Serialization |

Sources: [timeseries/src/autogluon/timeseries/predictor.py]()

---

# Page: TimeSeriesDataFrame and Data Handling

# TimeSeriesDataFrame and Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py](timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py)
- [timeseries/src/autogluon/timeseries/splitter.py](timeseries/src/autogluon/timeseries/splitter.py)
- [timeseries/src/autogluon/timeseries/utils/features.py](timeseries/src/autogluon/timeseries/utils/features.py)
- [timeseries/tests/unittests/common.py](timeseries/tests/unittests/common.py)
- [timeseries/tests/unittests/test_splitter.py](timeseries/tests/unittests/test_splitter.py)
- [timeseries/tests/unittests/test_ts_dataset.py](timeseries/tests/unittests/test_ts_dataset.py)

</details>



This document covers the core data structure and data handling mechanisms in AutoGluon's time series module. The `TimeSeriesDataFrame` serves as the primary data format for all time series operations, including training, prediction, and evaluation. This page explains how time series data is structured, validated, preprocessed, and integrated throughout the AutoGluon time series workflow.

For information about time series model training and prediction workflows, see [Time Series Training Architecture](#4.2). For details about specific forecasting models, see [Statistical and Local Models](#4.3) and [Chronos Foundation Models](#4.4).

## TimeSeriesDataFrame Structure

The `TimeSeriesDataFrame` is a specialized pandas DataFrame designed specifically for time series data. It enforces a strict structure with a MultiIndex consisting of `item_id` and `timestamp` levels, where each row represents a single observation for a specific time series at a particular timestamp.

```mermaid
graph TB
    subgraph "TimeSeriesDataFrame Structure"
        TSDF["TimeSeriesDataFrame"]
        TSDF --> MI["MultiIndex"]
        TSDF --> DATA["Data Columns"]
        TSDF --> SF["Static Features"]
        
        MI --> ITEMID["item_id level"]
        MI --> TS["timestamp level"]
        
        DATA --> TARGET["target column"]
        DATA --> KNOWN["known_covariates"]
        DATA --> PAST["past_covariates"]
        
        SF --> STATIC_CAT["categorical features"]
        SF --> STATIC_REAL["real-valued features"]
    end
    
    subgraph "pandas DataFrame Base"
        PDF["pd.DataFrame"]
        PMI["pd.MultiIndex"]
        PDF --> PMI
    end
    
    TSDF -.-> PDF
    MI -.-> PMI
```

**TimeSeriesDataFrame Core Components**

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:23-122]()

The `TimeSeriesDataFrame` class extends `pd.DataFrame` with the following key requirements:

| Component | Type | Description | Validation |
|-----------|------|-------------|------------|
| `item_id` | Index Level | Unique identifier for each time series | Integer or string dtype |
| `timestamp` | Index Level | DateTime index for temporal ordering | `datetime64` dtype |
| `target` | Column | Values to forecast | Numeric dtype |
| `static_features` | DataFrame | Time-invariant metadata per item | Optional, aligned with item_ids |

The class constants defined at [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:119-121]():
- `ITEMID = "item_id"` - Required name for the item ID index level
- `TIMESTAMP = "timestamp"` - Required name for the timestamp index level  
- `IRREGULAR_TIME_INDEX_FREQSTR = "IRREG"` - Return value when frequency cannot be inferred

The `_metadata = ["_static_features"]` attribute at line 117 ensures that `static_features` are preserved during pandas operations like copy and slice.

## Data Input Formats and Construction

The `TimeSeriesDataFrame` supports multiple input formats to accommodate different data sources and structures. Each format has specific construction methods and validation requirements.

```mermaid
graph LR
    subgraph "Input Sources"
        DF1["pandas DataFrame<br/>with MultiIndex"]
        DF2["pandas DataFrame<br/>without MultiIndex"]
        FILE["CSV/Parquet Files"]
        ITER["Iterable Dataset<br/>(GluonTS format)"]
    end
    
    subgraph "Construction Methods"
        INIT["__init__()"]
        FROM_DF["from_data_frame()"]
        FROM_PATH["from_path()"]
        FROM_ITER["from_iterable_dataset()"]
    end
    
    subgraph "Internal Processing"
        VALIDATE["_validate_multi_index_data_frame()"]
        CONSTRUCT["_construct_tsdf_from_data_frame()"]
        CONSTRUCT_ITER["_construct_tsdf_from_iterable_dataset()"]
    end
    
    subgraph "Output"
        TSDF["TimeSeriesDataFrame"]
    end
    
    DF1 --> INIT
    DF2 --> INIT
    FILE --> INIT
    ITER --> INIT
    
    DF1 --> FROM_DF
    DF2 --> FROM_DF
    FILE --> FROM_PATH
    ITER --> FROM_ITER
    
    INIT --> VALIDATE
    INIT --> CONSTRUCT
    INIT --> CONSTRUCT_ITER
    FROM_DF --> CONSTRUCT
    FROM_PATH --> CONSTRUCT
    FROM_ITER --> CONSTRUCT_ITER
    
    VALIDATE --> TSDF
    CONSTRUCT --> TSDF
    CONSTRUCT_ITER --> TSDF
```

**Format 1: pandas DataFrame with MultiIndex**

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:218-234]()

For DataFrames that already have the correct MultiIndex structure:
- Index names must be `("item_id", "timestamp")`
- `item_id` level: integer or string dtype (checked at line 232)
- `timestamp` level: `datetime64` dtype (checked at line 225)
- Direct validation via `_validate_multi_index_data_frame()`
- Passes through constructor at lines 136-138

**Format 2: pandas DataFrame without MultiIndex**

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:168-198]()

For flat DataFrames with `item_id` and `timestamp` columns:
- Requires `item_id` and `timestamp` columns (validated at lines 240-243)
- Automatic conversion to MultiIndex via `_construct_tsdf_from_data_frame()` at line 197
- Support for custom column names via `id_column` and `timestamp_column` parameters
- Timestamp column automatically converted to datetime at line 194
- Column renaming handled at lines 175-191 to avoid collisions

**Format 3: File Paths (CSV/Parquet)**

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:316-360]()

Load from local or remote files using `from_path()` class method:
- Uses `load_pd.load()` from `autogluon.common.loaders` at line 145
- Same validation as Format 2
- Support for separate static features files via `static_features_path` parameter
- Both local and remote (e.g., S3) paths supported

**Format 4: Iterable Dataset (GluonTS Compatible)**

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:200-216]()

For GluonTS-style iterable datasets using `from_iterable_dataset()`:
- Each item: `{"target": [...], "start": pd.Period(...)}` (validated at lines 266-269)
- Parallel processing via `joblib.Parallel` at lines 212-214 for large datasets
- Automatic item_id assignment (0, 1, 2, ...) by enumeration at line 213
- `num_cpus` parameter controls parallelization (-1 uses all cores)

## Data Validation and Preprocessing

The TimeSeriesDataFrame implements comprehensive validation and preprocessing to ensure data quality and consistency throughout the forecasting pipeline.

```mermaid
graph TD
    subgraph "Validation Pipeline"
        INPUT["Raw Input Data"]
        
        INPUT --> STRUCT_VAL["Structural Validation"]
        STRUCT_VAL --> DTYPE_VAL["Data Type Validation"]
        DTYPE_VAL --> INDEX_VAL["Index Validation"]
        INDEX_VAL --> FREQ_VAL["Frequency Validation"]
        
        STRUCT_VAL --> STRUCT_ERR["ValueError:<br/>Missing item_id/timestamp"]
        DTYPE_VAL --> DTYPE_ERR["ValueError:<br/>Invalid dtypes"]
        INDEX_VAL --> INDEX_ERR["ValueError:<br/>NaN in index"]
        FREQ_VAL --> FREQ_ERR["ValueError:<br/>Irregular frequency"]
    end
    
    subgraph "Preprocessing Methods"
        FREQ_VAL --> SORT["sort_index()"]
        SORT --> FILL["fill_missing_values()"]
        FILL --> CONVERT["convert_frequency()"]
        CONVERT --> SLICE["slice_by_timestep()"]
    end
    
    subgraph "Frequency Inference"
        INFER["infer_frequency()"]
        INFER --> REGULAR["Regular Frequency<br/>(D, h, min, etc.)"]
        INFER --> IRREGULAR["IRREG"]
    end
    
    FREQ_VAL --> INFER
```

**Validation Methods**

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:236-253]()

The `_validate_data_frame()` method enforces:
- Required columns: `item_id` and `timestamp` (checked at lines 240-243)
- No NaN values in index columns (checked at lines 244-247)
- Correct data types: `datetime64` for timestamps (line 248), integer/string for item_ids (line 252)

The `_validate_iterable()` method at lines 255-270 validates iterable datasets:
- Checks for non-empty data
- Validates each time series has `"target"` and `"start"` keys
- Ensures `"start"` is a `pd.Period` object

**Frequency Inference and Handling**

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:457-527]()

The `infer_frequency()` method:
- Analyzes timestamp patterns across time series using `get_indptr()` for efficient iteration (lines 487-496)
- Returns pandas-compatible frequency strings (e.g., "D", "h", "min") via `pd.tseries.frequencies.to_offset()` at line 526
- Handles irregular frequencies by returning `IRREGULAR_TIME_INDEX_FREQSTR` at line 524
- Supports subsampling for performance via `num_items` parameter (lines 480-482)
- Fallback to `index.levels[1].freq` when pandas inference fails (lines 499-508)
- `raise_if_irregular` parameter to enforce regular frequencies (lines 516-522)

The `freq` property at lines 529-536 provides a convenient interface that:
- Infers frequency using a random subset of 50 items for speed
- Returns `None` for irregular time series
- Should not be relied upon for accurate results; use `infer_frequency()` for reliability

**Data Preprocessing Operations**

| Method | Purpose | Implementation | Source Lines |
|--------|---------|----------------|--------------|
| `fill_missing_values()` | Handle NaN values | Forward fill then backward fill, or constant/interpolate | 793-869 |
| `convert_frequency()` | Resample to target frequency | Pandas resample with aggregation options | 871-970 |
| `slice_by_timestep()` | Temporal slicing by index | Optimized algorithm using `get_indptr()` for sorted data | 605-745 |
| `slice_by_time()` | Time-based filtering | Timestamp range filtering with MultiIndex slicing | 747-770 |
| `split_by_time()` | Split at cutoff timestamp | Creates two separate TimeSeriesDataFrames | 582-603 |

The `fill_missing_values()` method at lines 793-869 supports multiple strategies:
- `"auto"` - Forward fill followed by backward fill (default)
- `"ffill"` or `"pad"` - Forward fill only
- `"bfill"` or `"backfill"` - Backward fill only  
- `"constant"` - Replace with specified value
- `"interpolate"` - Linear interpolation

The `slice_by_timestep()` method includes an optimized fast path at lines 704-740 when `index.is_monotonic_increasing`, using cumsum and event arrays for efficient slicing without groupby operations.

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:582-970]()

## Feature Handling and Metadata

The TimeSeriesDataFrame ecosystem includes sophisticated feature handling for different types of covariates and static features, managed through the `TimeSeriesFeatureGenerator` and `CovariateMetadata` classes.

```mermaid
graph TB
    subgraph "Feature Types"
        TARGET["target<br/>(main forecast variable)"]
        KNOWN["known_covariates<br/>(future values available)"]
        PAST["past_covariates<br/>(historical only)"]
        STATIC["static_features<br/>(time-invariant)"]
    end
    
    subgraph "Feature Generation Pipeline"
        FG["TimeSeriesFeatureGenerator"]
        FG --> FIT_TRANSFORM["fit_transform()"]
        FG --> TRANSFORM["transform()"]
        FG --> TRANSFORM_FUTURE["transform_future_known_covariates()"]
    end
    
    subgraph "Metadata Management"
        CM["CovariateMetadata"]
        CM --> KNOWN_CAT["known_covariates_cat"]
        CM --> KNOWN_REAL["known_covariates_real"]
        CM --> PAST_CAT["past_covariates_cat"]
        CM --> PAST_REAL["past_covariates_real"]
        CM --> STATIC_CAT["static_features_cat"]
        CM --> STATIC_REAL["static_features_real"]
    end
    
    subgraph "Data Type Classification"
        CLASSIFY["_classify_features()"]
        CLASSIFY --> CAT_TYPE["Categorical:<br/>object, str, category"]
        CLASSIFY --> REAL_TYPE["Real-valued:<br/>int, float, bool"]
    end
    
    TARGET --> FG
    KNOWN --> FG
    PAST --> FG
    STATIC --> FG
    
    FG --> CM
    CM --> CLASSIFY
```

**Static Features Management**

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:397-456]()

Static features are time-invariant attributes associated with each time series:

- Stored as separate DataFrame with `item_id` as index (property at lines 420-421)
- Automatic alignment with time series index via `static_features` property setter (lines 423-455)
- The setter performs several operations:
  - Converts `pd.Series` to `pd.DataFrame` (lines 432-433)
  - Sets `item_id` as index if provided as column (lines 441-444)
  - Validates all `item_ids` have corresponding static features (lines 445-450)
  - Subsets to match exact item_ids if superset provided (lines 452-453)
- Static features preserved during copy/slice via `_metadata` and `__finalize__()` at lines 572-580
- Support for both categorical and real-valued features

The `_construct_static_features()` class method at lines 397-417 handles loading from files and validates structure before assignment.

**Covariate Types and Handling**

Sources: [timeseries/src/autogluon/timeseries/utils/features.py:23-80]()

The `CovariateMetadata` dataclass at lines 23-80 defines and manages different covariate types:

| Covariate Type | Definition | Availability | Storage |
|----------------|------------|--------------|---------|
| `known_covariates` | Values known at prediction time | Historical + Future | `known_covariates_cat` + `known_covariates_real` |
| `past_covariates` | Historical values only | Historical only | `past_covariates_cat` + `past_covariates_real` |
| `static_features` | Time-invariant metadata | Always available | `static_features_cat` + `static_features_real` |

The `CovariateMetadata` dataclass provides convenience properties:
- `static_features`, `known_covariates`, `past_covariates` - combined lists (lines 42-56)
- `covariates` - all known + past covariates (line 55)
- `cat_features`, `real_features` - all categorical/real features (lines 67-72)
- Cardinality dictionaries for categorical features (lines 33-35)

**Feature Generation Process**

Sources: [timeseries/src/autogluon/timeseries/utils/features.py:117-394]()

The `TimeSeriesFeatureGenerator` class at lines 117-394 processes features through:

1. `fit_transform()` at lines 176-275 on training data:
   - Identifies `past_covariates` as columns not in `known_covariates_names` (lines 180-183)
   - Applies `ContinuousAndCategoricalFeatureGenerator` pipelines (lines 201-218)
   - Computes medians for real-valued features for imputation (line 267)
   - Returns transformed `TimeSeriesDataFrame` with imputed covariates

2. `transform()` at lines 304-341 on new data:
   - Validates required columns are present (lines 313-315)
   - Applies fitted pipelines to covariates and static features (lines 323-335)
   - Returns transformed data matching training schema

3. `transform_future_known_covariates()` at lines 343-359:
   - Handles future covariate values at prediction time
   - Applies only `known_covariates_pipeline` transformation (line 353)
   - Imputes missing real-valued covariates (lines 355-357)

## Data Splitting for Validation

The `ExpandingWindowSplitter` provides time series-specific cross-validation by creating multiple train/validation splits with expanding training windows.

```mermaid
graph LR
    subgraph "ExpandingWindowSplitter"
        INIT["__init__()<br/>prediction_length<br/>num_val_windows<br/>val_step_size"]
        SPLIT["split()"]
        
        INIT --> SPLIT
    end
    
    subgraph "Split Generation"
        SPLIT --> LOOP["for window_idx in<br/>range(1, num_val_windows + 1)"]
        LOOP --> CALC_END["Calculate<br/>val_end, train_end"]
        CALC_END --> SLICE["slice_by_timestep()"]
        SLICE --> YIELD["yield<br/>(train_data, val_data)"]
    end
    
    subgraph "Validation Windows"
        YIELD --> WINDOW1["Window 1:<br/>|x x x x y y - -|"]
        YIELD --> WINDOW2["Window 2:<br/>|x x x x x y y -|"]
        YIELD --> WINDOW3["Window 3:<br/>|x x x x x x y y|"]
    end
```

**ExpandingWindowSplitter Implementation**

Sources: [timeseries/src/autogluon/timeseries/splitter.py:20-60]()

The `ExpandingWindowSplitter` class at lines 20-60 implements expanding window cross-validation:

- `prediction_length` - Length of the forecast horizon
- `num_val_windows` - Number of validation splits to generate (default=1)
- `val_step_size` - Steps between validation window ends (default=`prediction_length`)

The `split()` method at lines 50-59 generates train/validation pairs:
1. Iterates through window indices (line 52)
2. Calculates validation end using `-(num_val_windows - window_idx) * val_step_size` (line 53)
3. Calculates training end as `val_end - prediction_length` (line 54)
4. Uses `slice_by_timestep()` to efficiently create splits (lines 57-58)
5. Yields `(train_data, val_data)` tuples preserving static features

**Preservation of Data Structures**

Sources: [timeseries/tests/unittests/test_splitter.py:8-52]()

The splitter maintains data integrity:
- Returns views of original data without copying (test at lines 8-13)
- Preserves `static_features` in both train and validation folds (test at lines 16-22)
- Preserves all covariates in column structure (test at lines 25-32)
- Generates expected lengths based on window parameters (test at lines 35-51)

## Data Manipulation and Utility Methods

The TimeSeriesDataFrame provides comprehensive methods for data manipulation, temporal operations, and statistical analysis tailored for time series workflows.

```mermaid
graph LR
    subgraph "Temporal Operations"
        SPLIT_TIME["split_by_time()"]
        SLICE_TIME["slice_by_time()"]
        SLICE_STEP["slice_by_timestep()"]
        GET_BOUNDS["get_bounds()"]
    end
    
    subgraph "Statistical Methods"
        NUM_ITEMS["num_items property"]
        NUM_TS_PER_ITEM["num_timesteps_per_item()"]
        ITEM_IDS["item_ids property"]
        FREQ_PROP["freq property"]
    end
    
    subgraph "Data Quality"
        FILL_MISSING["fill_missing_values()"]
        CONVERT_FREQ["convert_frequency()"]
        TO_REGULAR["to_regular_index()"]
    end
    
    subgraph "Export/Serialization"
        TO_GLUONTS["to_gluonts_listdataset()"]
        COPY_METHODS["copy(), __deepcopy__()"]
        INDPTR["get_indptr()"]
    end
    
    subgraph "Core Properties"
        TSDF["TimeSeriesDataFrame"]
        TSDF --> NUM_ITEMS
        TSDF --> ITEM_IDS
        TSDF --> FREQ_PROP
    end
```

**Temporal Slicing Operations**

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:582-770]()

| Method | Purpose | Parameters | Return Type |
|--------|---------|------------|-------------|
| `slice_by_time()` | Filter by timestamp range | `start_time`, `end_time` | `TimeSeriesDataFrame` |
| `slice_by_timestep()` | Integer-based slicing | `start_index`, `end_index` | `TimeSeriesDataFrame` |
| `split_by_time()` | Split at cutoff timestamp | `cutoff_time` | Tuple of `TimeSeriesDataFrame` |

The `slice_by_timestep()` method at lines 605-745 supports flexible indexing:
- Positive indices: `slice_by_timestep(0, 3)` selects first 3 timesteps
- Negative indices: `slice_by_timestep(-2, None)` selects last 2 timesteps
- `None` values: `slice_by_timestep(None, -1)` excludes last timestep
- Fast path for sorted data using `get_indptr()` and event arrays (lines 706-740)
- Fallback to groupby for unsorted data (lines 742-745)

**Statistical Properties and Analysis**

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:392-551]()

The TimeSeriesDataFrame provides efficient access to time series statistics:

- `item_ids` property (lines 392-394): Returns unique identifiers as `pd.Index` via `index.unique(level=ITEMID)`
- `num_items` property (lines 539-541): Number of unique time series using `len(self.item_ids)`
- `num_timesteps_per_item()` method (lines 543-550): Returns `pd.Series` with counts per item using `index.codes[0].value_counts()`
- `get_indptr()` method: Efficient indexing for grouped operations (used internally for slicing)
- `freq` property (lines 529-536): Inferred frequency string using `infer_frequency(num_items=50)`

**Data Quality and Preprocessing**

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:844-970]()

Advanced preprocessing methods include:

- `fill_missing_values()`: Intelligent gap filling with forward/backward fill
- `convert_frequency()`: Frequency conversion with aggregation options
- `to_regular_index()`: Convert irregular time series to regular intervals

**External Format Integration**

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:1033-1048]()

The `to_gluonts_listdataset()` method enables integration with GluonTS ecosystem:
- Converts to GluonTS `ListDataset` format
- Preserves static features and temporal structure
- Enables interoperability with GluonTS models and utilities

Sources: [timeseries/src/autogluon/timeseries/dataset/ts_dataframe.py:28-1138](), [timeseries/src/autogluon/timeseries/predictor.py:254-349](), [timeseries/src/autogluon/timeseries/learner.py:47-160](), [timeseries/src/autogluon/timeseries/utils/features.py]()

---

# Page: Time Series Training Architecture

# Time Series Training Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [timeseries/src/autogluon/timeseries/learner.py](timeseries/src/autogluon/timeseries/learner.py)
- [timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py](timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py)
- [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py](timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py)
- [timeseries/src/autogluon/timeseries/models/multi_window/multi_window_model.py](timeseries/src/autogluon/timeseries/models/multi_window/multi_window_model.py)
- [timeseries/src/autogluon/timeseries/predictor.py](timeseries/src/autogluon/timeseries/predictor.py)
- [timeseries/tests/unittests/models/test_gluonts.py](timeseries/tests/unittests/models/test_gluonts.py)
- [timeseries/tests/unittests/models/test_mlforecast.py](timeseries/tests/unittests/models/test_mlforecast.py)
- [timeseries/tests/unittests/models/test_models.py](timeseries/tests/unittests/models/test_models.py)
- [timeseries/tests/unittests/test_learner.py](timeseries/tests/unittests/test_learner.py)
- [timeseries/tests/unittests/test_predictor.py](timeseries/tests/unittests/test_predictor.py)

</details>



This page documents the training architecture for AutoGluon's time series forecasting system, focusing on the `TimeSeriesTrainer` class and its orchestration of model training, validation, and ensemble creation. For information about time series data handling and preprocessing, see [TimeSeriesDataFrame and Data Handling](#4.1). For details about individual model implementations, see [Statistical and Local Models](#4.3) and [Chronos Foundation Models](#4.4).

## Core Training Architecture

The time series training architecture is built around the `TimeSeriesTrainer` class, which orchestrates the entire training process including multi-window backtesting, hyperparameter optimization, and ensemble creation.

### Training System Overview

```mermaid
graph TB
    subgraph "Training Orchestration"
        TST["TimeSeriesTrainer"]
        AT["AbstractTrainer&lt;TimeSeriesModelBase&gt;"]
        TST --> AT
    end
    
    subgraph "Model Construction"
        GP["get_preset_models()"]
        CMT["construct_model_templates()"]
        GP --> CMT
    end
    
    subgraph "Validation Strategy"
        AWS["AbstractWindowSplitter"]
        EWS["ExpandingWindowSplitter"]
        AWS --> EWS
        MWB["MultiWindowBacktestingModel"]
    end
    
    subgraph "Training Pipeline"
        TM["_train_multi()"]
        TAS["_train_and_save()"]
        TS["_train_single()"]
        TM --> TAS
        TAS --> TS
    end
    
    subgraph "Ensemble Creation"
        FE["fit_ensemble()"]
        GE["GreedyEnsemble"]
        TSES["TimeSeriesEnsembleSelection"]
        FE --> GE
        GE --> TSES
    end
    
    subgraph "Model Management"
        MG["model_graph (NetworkX)"]
        AM["_add_model()"]
        CP["_cached_predictions"]
    end
    
    TST --> CMT
    TST --> AWS
    TST --> TM
    TST --> FE
    TST --> MG
    TST --> MWB
```

Sources: [timeseries/src/autogluon/timeseries/trainer.py:37-100](), [timeseries/src/autogluon/timeseries/models/presets.py](), [timeseries/src/autogluon/timeseries/splitter.py]()

## TimeSeriesTrainer Architecture

The `TimeSeriesTrainer` serves as the central orchestrator for time series model training and validation. It extends `AbstractTrainer` to provide time series-specific functionality.

### Trainer Initialization and Configuration

```mermaid
graph LR
    subgraph "Trainer Configuration"
        PL["prediction_length"]
        QL["quantile_levels"]
        EM["eval_metric: TimeSeriesScorer"]
        VS["val_splitter: AbstractWindowSplitter"]
        CM["covariate_metadata: CovariateMetadata"]
    end
    
    subgraph "Training Control"
        SM["skip_model_selection"]
        EE["enable_ensemble"]
        RW["refit_every_n_windows"]
        CP["cache_predictions"]
    end
    
    subgraph "Internal State"
        MG["model_graph: nx.DiGraph"]
        MRM["model_refit_map: Dict"]
        HR["hpo_results: Dict"]
        IDS["is_data_saved: bool"]
    end
    
    PL --> SM
    QL --> EE
    EM --> RW
    VS --> CP
    CM --> MG
    SM --> MRM
    EE --> HR
```

The trainer initialization accepts several key parameters that control the training behavior:
- `prediction_length`: Number of time steps to forecast
- `eval_metric`: Scoring function for model evaluation
- `val_splitter`: Strategy for creating validation windows
- `enable_ensemble`: Whether to create ensemble models
- `cache_predictions`: Whether to cache out-of-fold predictions for ensemble creation

Sources: [timeseries/src/autogluon/timeseries/trainer.py:44-100]()

### Multi-Window Backtesting System

The training architecture supports sophisticated validation through multi-window backtesting, where models are evaluated across multiple time windows to assess temporal robustness.

```mermaid
graph TD
    subgraph "Window Splitting"
        AWS["AbstractWindowSplitter"]
        EWS["ExpandingWindowSplitter"]
        SPL["split(data) -> windows"]
        AWS --> EWS
        EWS --> SPL
    end
    
    subgraph "Multi-Window Training"
        MWM["MultiWindowBacktestingModel"]
        BWA["base_model_wrapper"]
        MWM --> BWA
    end
    
    subgraph "Validation Process"
        VF["val_fold_1"]
        VF2["val_fold_2"]
        VFN["val_fold_n"]
        SPL --> VF
        SPL --> VF2
        SPL --> VFN
    end
    
    subgraph "Score Aggregation"
        OOF["get_oof_predictions()"]
        SAC["score_and_cache_oof()"]
        VS["val_score: float"]
        VF --> OOF
        VF2 --> OOF
        VFN --> OOF
        OOF --> SAC
        SAC --> VS
    end
    
    MWM --> VF
    MWM --> VF2
    MWM --> VFN
```

The multi-window system works by:
1. **Window Generation**: `AbstractWindowSplitter` creates multiple train/validation splits
2. **Model Wrapping**: `MultiWindowBacktestingModel` manages training across windows
3. **Score Aggregation**: Results are combined to produce a single validation score

Sources: [timeseries/src/autogluon/timeseries/splitter.py](), [timeseries/src/autogluon/timeseries/models/multi_window.py](), [timeseries/tests/unittests/models/test_multi_window_model.py:26-45]()

## Training Pipeline

The core training pipeline orchestrates model creation, hyperparameter tuning, and validation through several key methods.

### Model Training Flow

```mermaid
graph TD
    subgraph "Training Entry"
        TM["_train_multi()"]
        CMT["construct_model_templates()"]
        TM --> CMT
    end
    
    subgraph "Model Processing"
        ML["models: List[AbstractTimeSeriesModel]"]
        CMT --> ML
    end
    
    subgraph "Per-Model Training"
        TAS["_train_and_save()"]
        TMH["tune_model_hyperparameters()"]
        CSS["contains_searchspace()"]
        ML --> CSS
        CSS -->|"Has HPO"| TMH
        CSS -->|"No HPO"| TAS
    end
    
    subgraph "Core Training"
        TS["_train_single()"]
        SAC["score_and_cache_oof()"]
        AM["_add_model()"]
        TAS --> TS
        TS --> SAC
        SAC --> AM
    end
    
    subgraph "Hyperparameter Optimization"
        HTK["hyperparameter_tune_kwargs"]
        HMT["model.hyperparameter_tune()"]
        TMH --> HTK
        HTK --> HMT
        HMT --> AM
    end
    
    subgraph "Time Management"
        TL["time_limit"]
        TLEFT["time_left_for_model"]
        TRES["time_reserved_for_ensemble"]
        TL --> TLEFT
        TL --> TRES
    end
    
    TAS --> TL
    TMH --> TL
```

The training pipeline includes sophisticated time management:
- **Time Allocation**: Distributes time budget across models and ensemble creation
- **Early Stopping**: Respects time limits during individual model training
- **Resource Reservation**: Reserves time for ensemble fitting when multiple models are trained

Sources: [timeseries/src/autogluon/timeseries/trainer.py:397-541]()

### Hyperparameter Tuning Integration

The trainer integrates hyperparameter optimization seamlessly into the training flow:

```mermaid
graph LR
    subgraph "HPO Detection"
        CSS["contains_searchspace()"]
        HP["model.get_hyperparameters()"]
        CSS --> HP
    end
    
    subgraph "HPO Execution"
        TMH["tune_model_hyperparameters()"]
        HT["model.hyperparameter_tune()"]
        TMH --> HT
    end
    
    subgraph "HPO Results"
        HR["hpo_results[model.name]"]
        MNT["model_names_trained"]
        MC["model_configurations"]
        HT --> HR
        HR --> MNT
        HR --> MC
    end
    
    subgraph "Model Registration"
        LM["load_model()"]
        AM["_add_model()"]
        MC --> LM
        LM --> AM
    end
```

Each successful HPO configuration becomes a separate trained model that can participate in ensemble creation.

Sources: [timeseries/src/autogluon/timeseries/trainer.py:283-335]()

## Ensemble Architecture

The training system creates ensemble models through a sophisticated greedy selection process that optimizes performance across validation windows.

### Ensemble Creation Pipeline

```mermaid
graph TD
    subgraph "Ensemble Prerequisites"
        EE["enable_ensemble"]
        MAE["models_available_for_ensemble"]
        L0["get_model_names(level=0)"]
        EE --> MAE
        MAE --> L0
    end
    
    subgraph "Data Preparation"
        EOD["_get_ensemble_oof_data()"]
        GOP["_get_model_oof_predictions()"]
        PPW["predictions_per_window"]
        EOD --> GOP
        GOP --> PPW
    end
    
    subgraph "Ensemble Training"
        FE["fit_ensemble()"]
        GE["GreedyEnsemble"]
        TSES["TimeSeriesEnsembleSelection"]
        FE --> GE
        GE --> TSES
    end
    
    subgraph "Weight Computation"
        FIT["ensemble.fit()"]
        MW["model_to_weight: Dict"]
        TSES --> FIT
        FIT --> MW
    end
    
    subgraph "Ensemble Scoring"
        SPF["score_per_fold"]
        VS["ensemble.val_score"]
        MW --> SPF
        SPF --> VS
    end
    
    L0 --> EOD
    PPW --> FE
    MW --> VS
```

The ensemble creation process:
1. **Eligibility**: Only level-0 models (base models) are considered for ensembling
2. **Data Collection**: Out-of-fold predictions are gathered from each model
3. **Greedy Selection**: `TimeSeriesEnsembleSelection` optimizes model weights
4. **Validation**: Ensemble performance is evaluated across all validation windows

Sources: [timeseries/src/autogluon/timeseries/trainer.py:559-612](), [timeseries/src/autogluon/timeseries/models/ensemble/greedy.py:138-188]()

### TimeSeriesEnsembleSelection

The ensemble selection algorithm is specialized for time series forecasting:

```mermaid
graph LR
    subgraph "Input Processing"
        PREDS["predictions: List[List[TimeSeriesDataFrame]]"]
        LABELS["labels: List[TimeSeriesDataFrame]"]
        SP["stacked_predictions"]
        PREDS --> SP
    end
    
    subgraph "Per-Window Setup"
        DPW["dummy_pred_per_window"]
        SPW["scorer_per_window"]
        DFW["data_future_per_window"]
        LABELS --> DPW
        LABELS --> SPW
        LABELS --> DFW
    end
    
    subgraph "Metric Computation"
        CR["_calculate_regret()"]
        CM["scorer.compute_metric()"]
        AS["avg_score"]
        SPW --> CR
        CR --> CM
        CM --> AS
    end
    
    subgraph "Weight Optimization"
        ES["EnsembleSelection"]
        W["weights_"]
        AS --> ES
        ES --> W
    end
```

The selection process computes ensemble weights by minimizing regret across multiple validation windows, ensuring temporal robustness.

Sources: [timeseries/src/autogluon/timeseries/models/ensemble/greedy.py:19-136]()

## Covariate Integration

The training architecture supports sophisticated covariate handling through the `GlobalCovariateRegressor` system.

### Covariate Processing Pipeline

```mermaid
graph TD
    subgraph "Covariate Detection"
        CM["covariate_metadata"]
        KC["known_covariates"]
        PC["past_covariates"]
        SF["static_features"]
        CM --> KC
        CM --> PC
        CM --> SF
    end
    
    subgraph "Regressor Setup"
        GCR["GlobalCovariateRegressor"]
        TMR["TabularModel (CAT/LR/etc)"]
        GCR --> TMR
    end
    
    subgraph "Training Flow"
        FT["fit_transform()"]
        T["transform()"]
        IT["inverse_transform()"]
        GCR --> FT
        FT --> T
        T --> IT
    end
    
    subgraph "Model Integration"
        CR["covariate_regressor"]
        ICR["_initialize_transforms_and_regressor()"]
        CR --> ICR
    end
    
    KC --> GCR
    PC --> GCR
    SF --> GCR
    ICR --> FT
```

The covariate system:
1. **Detection**: Identifies available covariates from metadata
2. **Regression**: Trains tabular models to predict target from covariates
3. **Integration**: Subtracts covariate effects before main model training
4. **Restoration**: Adds covariate effects back to final predictions

Sources: [timeseries/src/autogluon/timeseries/regressor.py:36-257](), [timeseries/tests/unittests/test_regressor.py:78-103]()

## Model Management and State

The trainer maintains comprehensive model state through several data structures:

### Model Graph and Metadata

| Component | Type | Purpose |
|-----------|------|---------|
| `model_graph` | `nx.DiGraph` | Tracks model dependencies and hierarchy |
| `model_refit_map` | `Dict` | Maps base models to refit versions |
| `hpo_results` | `Dict` | Stores hyperparameter optimization results |
| `_cached_predictions` | File-based | Caches predictions for ensemble creation |

The model graph structure enables sophisticated model management:
- **Hierarchy Tracking**: Distinguishes base models from ensemble models
- **Dependency Management**: Tracks which models depend on others
- **Level Computation**: Determines model levels for training order

Sources: [timeseries/src/autogluon/timeseries/trainer.py:179-198](), [timeseries/src/autogluon/timeseries/trainer.py:144-178]()

## Integration with TimeSeriesPredictor

The `TimeSeriesTrainer` integrates seamlessly with the higher-level `TimeSeriesPredictor` interface, providing the core training capabilities while the predictor handles user interaction and model persistence.

The trainer's responsibilities include:
- **Model Template Creation**: Converting hyperparameter specifications into model instances
- **Training Orchestration**: Managing the complete training pipeline
- **Validation Management**: Handling multi-window backtesting
- **Ensemble Creation**: Building optimal model combinations
- **State Persistence**: Saving and loading trained models

This architecture provides a clean separation between user-facing APIs and internal training logic, enabling sophisticated forecasting capabilities while maintaining ease of use.

Sources: [timeseries/src/autogluon/timeseries/trainer.py:1-1000]()

---

# Page: Tabular-Based Time Series Models

# Tabular-Based Time Series Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/timeseries/forecasting-model-zoo.md](docs/tutorials/timeseries/forecasting-model-zoo.md)
- [timeseries/setup.py](timeseries/setup.py)
- [timeseries/src/autogluon/timeseries/models/__init__.py](timeseries/src/autogluon/timeseries/models/__init__.py)
- [timeseries/src/autogluon/timeseries/models/autogluon_tabular/per_step.py](timeseries/src/autogluon/timeseries/models/autogluon_tabular/per_step.py)
- [timeseries/src/autogluon/timeseries/models/local/__init__.py](timeseries/src/autogluon/timeseries/models/local/__init__.py)
- [timeseries/src/autogluon/timeseries/models/local/abstract_local_model.py](timeseries/src/autogluon/timeseries/models/local/abstract_local_model.py)
- [timeseries/src/autogluon/timeseries/models/local/naive.py](timeseries/src/autogluon/timeseries/models/local/naive.py)
- [timeseries/src/autogluon/timeseries/models/local/npts.py](timeseries/src/autogluon/timeseries/models/local/npts.py)
- [timeseries/src/autogluon/timeseries/models/local/statsforecast.py](timeseries/src/autogluon/timeseries/models/local/statsforecast.py)
- [timeseries/tests/unittests/models/test_local.py](timeseries/tests/unittests/models/test_local.py)
- [timeseries/tests/unittests/models/test_per_step_tabular.py](timeseries/tests/unittests/models/test_per_step_tabular.py)

</details>



## Purpose and Scope

This page documents the tabular-based forecasting models in AutoGluon-TimeSeries that convert time series prediction into a tabular regression problem. These models leverage the mature AutoGluon-Tabular ecosystem (gradient boosting machines, neural networks, etc.) for time series forecasting through automated feature engineering.

The three main model variants are:
- **DirectTabularModel** - Single model predicts all future time steps simultaneously
- **RecursiveTabularModel** - Single model predicts one step ahead iteratively
- **PerStepTabularModel** - Separate model trained for each forecast horizon step

For statistical local models (ARIMA, ETS, Theta), see [Statistical and Local Models](#4.4). For deep learning approaches, see [Deep Learning Models](#4.5). For the overall training architecture, see [Time Series Training Architecture](#4.2).

**Sources:** [timeseries/src/autogluon/timeseries/models/__init__.py:1-3](), [docs/tutorials/timeseries/forecasting-model-zoo.md:234-257]()

---

## Architecture Overview

### MLForecast Integration Strategy

The tabular-based models integrate the `mlforecast` library to transform time series data into a tabular format suitable for regression models. This transformation involves generating lag features, date features, and applying preprocessing transformations.

```mermaid
graph TB
    subgraph "Input Layer"
        TSDF["TimeSeriesDataFrame<br/>item_id, timestamp, target<br/>+ known_covariates<br/>+ static_features"]
    end
    
    subgraph "Feature Engineering (mlforecast)"
        MLF["MLForecast.preprocess()<br/>Generates features"]
        LAGS["Lag Features<br/>lag1, lag2, ..., lagN<br/>(shifted target values)"]
        DATES["Date Features<br/>day_of_week, month, hour<br/>(from timestamp)"]
        DIFFS["Differencing<br/>Δy, Δ²y<br/>(removes trend)"]
        SCALE["Target Scaling<br/>mean_abs, standard, robust<br/>(normalizes per series)"]
    end
    
    subgraph "Tabular Model Layer"
        TABWRAP["TabularModel<br/>(sklearn-compatible wrapper)"]
        AGMODEL["AutoGluon Tabular Model<br/>LGBModel, CatBoostModel<br/>XGBoostModel, NNTorchModel"]
    end
    
    subgraph "Problem Type"
        REG["problem_type=REGRESSION<br/>Predict mean<br/>+ Gaussian quantiles"]
        QUANT["problem_type=QUANTILE<br/>Direct quantile prediction"]
    end
    
    TSDF --> MLF
    MLF --> LAGS
    MLF --> DATES
    MLF --> DIFFS
    MLF --> SCALE
    
    LAGS --> TABWRAP
    DATES --> TABWRAP
    DIFFS --> TABWRAP
    SCALE --> TABWRAP
    
    TABWRAP --> AGMODEL
    AGMODEL -.->|if needs_quantile| QUANT
    AGMODEL -.->|else| REG
    
    style MLF fill:#e1f5ff
    style TABWRAP fill:#ffe1e1
    style AGMODEL fill:#e1ffe1
```

**Diagram: MLForecast-based feature engineering pipeline converts time series to tabular format**

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:60-100](), [docs/tutorials/timeseries/forecasting-model-zoo.md:234-257]()

---

## Class Hierarchy and Relationships

### AbstractMLForecastModel Base Class

All tabular-based forecasting models inherit from `AbstractMLForecastModel`, which provides the shared feature engineering infrastructure.

```mermaid
graph TB
    ATS["AbstractTimeSeriesModel<br/>Base class for all TS models"]
    
    AMLF["AbstractMLForecastModel<br/>mlforecast.py:60-473<br/>Feature generation & scaling"]
    
    DIRECT["DirectTabularModel<br/>mlforecast.py:475-656<br/>All steps simultaneously"]
    
    RECUR["RecursiveTabularModel<br/>mlforecast.py:658-771<br/>Iterative one-step-ahead"]
    
    PERSTEP["PerStepTabularModel<br/>per_step.py:30-450<br/>Separate model per step"]
    
    ATS --> AMLF
    AMLF --> DIRECT
    AMLF --> RECUR
    AMLF -.->|similar concept| PERSTEP
    
    subgraph "Shared Components"
        TABMODEL["TabularModel<br/>mlforecast.py:33-58<br/>sklearn wrapper"]
        MLFOBJ["MLForecast<br/>External library<br/>Feature preprocessing"]
    end
    
    DIRECT --> TABMODEL
    RECUR --> TABMODEL
    PERSTEP --> TABMODEL
    
    AMLF --> MLFOBJ
    PERSTEP --> MLFOBJ
```

**Diagram: Class hierarchy showing inheritance and composition relationships**

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_mlf` | `MLForecast` | Feature generation engine |
| `_target_lags` | `np.ndarray` | Lag indices to use as features |
| `_date_features` | `list[Callable]` | Date feature extractors |
| `_scaler` | `BaseTargetTransform` | Optional target scaling |
| `_residuals_std_per_item` | `pd.Series` | Per-item std for quantiles |

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:60-100]()

---

## TabularModel Wrapper

### Scikit-Learn Compatible Wrapper

The `TabularModel` class wraps any AutoGluon-Tabular model to make it compatible with MLForecast's interface.

```mermaid
graph LR
    subgraph "TabularModel Wrapper"
        INIT["__init__<br/>model_class<br/>model_hyperparameters"]
        FIT["fit(X, y, X_val, y_val)<br/>Applies feature pipeline<br/>Trains model"]
        PRED["predict(X)<br/>Transforms features<br/>Returns predictions"]
        FPIPE["feature_pipeline<br/>AutoMLPipelineFeatureGenerator"]
    end
    
    subgraph "Wrapped Model"
        AGMODEL["AbstractTabularModel<br/>(LGBModel, CatBoostModel, etc.)"]
    end
    
    INIT --> FIT
    FIT --> FPIPE
    FPIPE --> AGMODEL
    PRED --> FPIPE
    FPIPE --> AGMODEL
    
    style FPIPE fill:#e1f5ff
```

**Diagram: TabularModel wrapper provides sklearn-compatible interface**

The wrapper handles:
1. **Feature preprocessing** via `AutoMLPipelineFeatureGenerator` (imputation, encoding, scaling)
2. **Validation set support** for early stopping
3. **Hyperparameter passing** to the underlying tabular model

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:33-58]()

---

## DirectTabularModel

### Single-Model All-Steps Prediction

`DirectTabularModel` trains a single tabular model to predict all future time steps simultaneously. Features that are unknown during the forecast horizon (future lags) are masked with NaN values.

```mermaid
graph TB
    subgraph "Training Phase"
        TRAIN_DATA["Training Data<br/>All historical timesteps"]
        GEN_FEAT["_generate_train_val_dfs()<br/>Generate features<br/>with random masking"]
        MASK["_mask_df()<br/>Randomly mask future lags<br/>to simulate prediction time"]
        FIT_MODEL["Fit TabularModel<br/>problem_type based on eval_metric"]
        SAVE_RES["_save_residuals_std()<br/>Compute per-item residuals<br/>for quantile generation"]
    end
    
    subgraph "Prediction Phase"
        PRED_DATA["Data + Future Covariates"]
        EXTEND["Extend with future timestamps<br/>target=inf as placeholder"]
        PREPROC_PRED["MLForecast.preprocess()<br/>Generate features<br/>Future lags = NaN"]
        PREDICT["TabularModel.predict()<br/>Handle NaN lags gracefully"]
        INVERSE["Inverse transforms<br/>Differencing, scaling"]
        ADD_QUANT["_add_gaussian_quantiles()<br/>Add quantiles if regression mode"]
    end
    
    TRAIN_DATA --> GEN_FEAT
    GEN_FEAT --> MASK
    MASK --> FIT_MODEL
    FIT_MODEL --> SAVE_RES
    
    PRED_DATA --> EXTEND
    EXTEND --> PREPROC_PRED
    PREPROC_PRED --> PREDICT
    PREDICT --> INVERSE
    INVERSE --> ADD_QUANT
    
    style MASK fill:#fff9c4
    style ADD_QUANT fill:#fff9c4
```

**Diagram: DirectTabularModel training and prediction workflow**

### Key Implementation Details

**Masking Strategy** [mlforecast.py:538-549]():
- During training, randomly masks `0` to `prediction_length-1` future lag features with NaN
- Teaches model to handle missing future information
- Makes training distribution match inference distribution

**Quantile Generation** [mlforecast.py:444-469]():
- If `eval_metric.needs_quantile=True`: Train with `problem_type=QUANTILE`
- Otherwise: Train with `problem_type=REGRESSION` and add Gaussian quantiles using residuals
- Quantiles scale with `sqrt(h)` where `h` is forecast horizon step

**Hyperparameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `lags` | Auto from freq | Lag indices for features |
| `date_features` | Auto from freq | Date feature extractors |
| `differences` | `[]` | Differencing orders |
| `target_scaler` | `"mean_abs"` | Scaling method |
| `model_name` | `"GBM"` | Tabular model alias |
| `max_num_items` | `20_000` | Max time series for training |
| `max_num_samples` | `1_000_000` | Max rows for training |

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:475-656](), [timeseries/tests/unittests/models/test_mlforecast.py:25-70]()

---

## RecursiveTabularModel

### Iterative One-Step-Ahead Prediction

`RecursiveTabularModel` trains a single model to predict one step ahead, then recursively uses its own predictions as inputs for subsequent steps.

```mermaid
graph TB
    subgraph "Training Phase"
        TRAIN["Training Data"]
        GEN_TRAIN["_generate_train_val_dfs()<br/>All available lags<br/>No masking needed"]
        FIT["Fit TabularModel<br/>problem_type=REGRESSION"]
        CALC_RES["Compute residuals<br/>for quantile generation"]
    end
    
    subgraph "Prediction Phase - Recursive"
        INIT["Start with historical data"]
        PRED1["Predict step 1<br/>using all available lags"]
        UPDATE1["Update history<br/>with step 1 prediction"]
        PRED2["Predict step 2<br/>using updated history"]
        UPDATE2["Update history<br/>with step 2 prediction"]
        CONTINUE["Continue for all<br/>prediction_length steps"]
    end
    
    TRAIN --> GEN_TRAIN
    GEN_TRAIN --> FIT
    FIT --> CALC_RES
    
    INIT --> PRED1
    PRED1 --> UPDATE1
    UPDATE1 --> PRED2
    PRED2 --> UPDATE2
    UPDATE2 --> CONTINUE
    
    style PRED1 fill:#e1ffe1
    style PRED2 fill:#e1ffe1
    style UPDATE1 fill:#fff9c4
    style UPDATE2 fill:#fff9c4
```

**Diagram: RecursiveTabularModel iterative prediction workflow**

### Key Differences from DirectTabularModel

**Training:**
- No masking of future lags (all available at training time)
- Always uses `problem_type=REGRESSION` (no direct quantile support)
- Default `target_scaler="standard"` and `differences=[seasonal_period]`

**Prediction:**
- Calls `MLForecast.predict(h=prediction_length)` which handles recursion internally
- Each prediction step uses previously predicted values as lags
- More accurate for short horizons, error accumulates for long horizons

**Lag Transforms:**
- Supports `lag_transforms` hyperparameter (e.g., rolling mean)
- Transforms are applied to lagged features before model input

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:658-771](), [timeseries/tests/unittests/models/test_mlforecast.py:396-423]()

---

## PerStepTabularModel

### Separate Model Per Forecast Step

`PerStepTabularModel` trains a separate tabular model for each step in the forecast horizon. Each model sees only lags that will be available at prediction time for that specific step.

```mermaid
graph TB
    subgraph "Training Phase - Parallel"
        TRAIN_DATA["Training Data"]
        GEN_DF["_get_train_df()<br/>Single preprocessed DataFrame"]
        
        subgraph "Model h=1"
            LAGS1["Lags for step 1<br/>trailing_lags + 1<br/>+ valid seasonal_lags"]
            FEAT1["Generate features<br/>for step 1"]
            FIT1["Fit model_step_1"]
        end
        
        subgraph "Model h=2"
            LAGS2["Lags for step 2<br/>trailing_lags + 2<br/>+ valid seasonal_lags"]
            FEAT2["Generate features<br/>for step 2"]
            FIT2["Fit model_step_2"]
        end
        
        subgraph "Model h=prediction_length"
            LAGSN["Lags for step N<br/>trailing_lags + N<br/>+ valid seasonal_lags"]
            FEATN["Generate features<br/>for step N"]
            FITN["Fit model_step_N"]
        end
    end
    
    TRAIN_DATA --> GEN_DF
    GEN_DF --> LAGS1
    GEN_DF --> LAGS2
    GEN_DF --> LAGSN
    
    LAGS1 --> FEAT1
    LAGS2 --> FEAT2
    LAGSN --> FEATN
    
    FEAT1 --> FIT1
    FEAT2 --> FIT2
    FEATN --> FITN
    
    style FIT1 fill:#e1ffe1
    style FIT2 fill:#e1ffe1
    style FITN fill:#e1ffe1
```

**Diagram: PerStepTabularModel trains separate models in parallel**

### Lag Configuration

The model uses two types of lags:

**Trailing Lags** (default `[1, 2, ..., 12]`):
- Shifted per forecast step: model for step `h` uses `[lag+h for lag in trailing_lags]`
- Example: For step 2 with `trailing_lags=[1,2,3]`, actual lags are `[3,4,5]`

**Seasonal Lags** (default from `get_lags_for_frequency`):
- Not shifted but filtered by availability
- Model for step `h` uses `[lag for lag in seasonal_lags if lag > h]`
- Example: For step 3 with `seasonal_lags=[5,10,20]`, uses `[5,10,20]`

```python
# From per_step.py:287-296
def _get_lags_for_step(
    trailing_lags: list[int],
    seasonal_lags: list[int],
    step: int,
) -> list[int]:
    shifted_trailing_lags = [lag + step for lag in trailing_lags]
    valid_lags = [lag for lag in shifted_trailing_lags + seasonal_lags if lag > step]
    return sorted(set(valid_lags))
```

### Parallel Training Strategy

**Memory Management** [per_step.py:212-232]():
- Estimates memory usage per model
- Calculates `n_jobs` to avoid OOM errors
- Uses `ResourceManager.get_available_virtual_mem()`

**Time Limit Distribution** [per_step.py:298-450]():
- If `n_jobs=1`: Each model gets full `time_limit * max_time_limit_ratio`
- If `n_jobs>1`: Time limit divided by `min(n_jobs, prediction_length)`
- Models fitted using `joblib.Parallel`

**Model Persistence** [per_step.py:204-209]():
- Only relative paths stored in main model
- Each worker saves/loads independently
- Avoids pickling large model objects

**Hyperparameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `trailing_lags` | `[1...12]` | Lags shifted per step |
| `seasonal_lags` | Auto from freq | Seasonal lags filtered per step |
| `model_name` | `"CAT"` | Tabular model alias |
| `validation_fraction` | `0.1` | Fraction for validation set |
| `n_jobs` | Auto | Parallel jobs (auto = avoid OOM) |

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/per_step.py:30-450](), [timeseries/tests/unittests/models/test_per_step_tabular.py:15-49]()

---

## Feature Engineering Pipeline

### Lag Feature Generation

Lag features are past target values shifted by a fixed number of time steps. The `get_lags_for_frequency` utility provides sensible defaults based on data frequency.

**Default Lags by Frequency:**

| Frequency | Example Lags | Reasoning |
|-----------|--------------|-----------|
| Hourly (`h`) | `[1,2,3,24,48,168]` | Recent + daily + weekly |
| Daily (`D`) | `[1,2,3,7,14,28]` | Recent + weekly + biweekly + monthly |
| Monthly (`ME`) | `[1,2,3,12,24]` | Recent + annual + biannual |
| Minute (`min`) | `[1,2,3,60,1440]` | Recent + hourly + daily |

**Sources:** [timeseries/src/autogluon/timeseries/utils/datetime/base.py:70-120]()

### Date Feature Extraction

Date features capture calendar effects (day of week, month, etc.) that may influence the target.

**Default Date Features by Frequency:**

| Frequency | Generated Features |
|-----------|-------------------|
| Hourly | `hour`, `day_of_week` |
| Daily | `day_of_week`, `day_of_month`, `day_of_year` |
| Monthly | `month`, `quarter` |
| Sub-daily | `hour`, `minute` (as applicable) |

Date features are extracted using pandas datetime attributes or custom callables.

**Sources:** [timeseries/src/autogluon/timeseries/utils/datetime/base.py:40-68]()

### Differencing and Scaling

**Differencing** [mlforecast.py:172-204]():
- Specified via `differences` hyperparameter (e.g., `[1]`, `[7]`, `[1,7]`)
- Applied via `mlforecast.target_transforms.Differences`
- Removes trends and seasonality
- Automatically inverted at prediction time
- Series too short for chosen differences are excluded

**Scaling** [mlforecast.py:206-215]():
- Specified via `target_scaler` hyperparameter
- Options: `"standard"`, `"mean_abs"`, `"min_max"`, `"robust"`, `None`
- Applied via custom `MLForecastScaler` wrapper
- Per-time-series scaling (loc/scale computed separately for each series)
- Applied after differencing, inverted after prediction

### Known Covariate Normalization

Non-boolean real-valued known covariates are normalized per item:

```python
# From mlforecast.py:310-312
for col in self._non_boolean_real_covariates:
    df[f"__scaled_{col}"] = df[col] / df[col].abs().groupby(df[ITEMID]).mean()
```

This prevents features with large absolute values from dominating the model.

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:172-223](), [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:310-312]()

---

## Training Workflow

### Data Preprocessing and Sampling

```mermaid
graph TB
    subgraph "Preprocessing Pipeline"
        INPUT["TimeSeriesDataFrame<br/>train_data"]
        REMOVE_NAN["Remove all-NaN series<br/>mlforecast.py:122-125"]
        EXCLUDE_SHORT["Exclude series too short<br/>for differences<br/>mlforecast.py:241-246"]
        SAMPLE_ITEMS["Sample max_num_items<br/>if needed<br/>mlforecast.py:248-250"]
        FILL["Fill missing values<br/>to enable preprocessing<br/>mlforecast.py:253-254"]
        SHORTEN["Shorten to max_ts_length<br/>to reduce memory<br/>mlforecast.py:260-263"]
    end
    
    subgraph "MLForecast Processing"
        TO_MLF["Convert to MLForecast format<br/>_to_mlforecast_df<br/>mlforecast.py:289-319"]
        PREPROC["MLForecast.preprocess()<br/>Generate lag & date features<br/>mlforecast.py:266"]
        DROP_NA["Drop rows with NaN target<br/>mlforecast.py:268"]
        DROP_MISSING["Remove originally missing<br/>entries<br/>mlforecast.py:273-274"]
        SAMPLE_ROWS["Sample max_num_samples<br/>if needed<br/>mlforecast.py:276-277"]
    end
    
    subgraph "Train/Val Split"
        SPLIT["Split chronologically<br/>train_df, val_df<br/>mlforecast.py:279-287"]
    end
    
    INPUT --> REMOVE_NAN
    REMOVE_NAN --> EXCLUDE_SHORT
    EXCLUDE_SHORT --> SAMPLE_ITEMS
    SAMPLE_ITEMS --> FILL
    FILL --> SHORTEN
    SHORTEN --> TO_MLF
    TO_MLF --> PREPROC
    PREPROC --> DROP_NA
    DROP_NA --> DROP_MISSING
    DROP_MISSING --> SAMPLE_ROWS
    SAMPLE_ROWS --> SPLIT
    
    style PREPROC fill:#e1f5ff
    style SPLIT fill:#ffe1e1
```

**Diagram: Data preprocessing and train/val split generation**

### Validation Set Generation

The validation set is created by:
1. Grouping preprocessed features by `item_id`
2. Taking last `min(prediction_length, 50% of rows per item)` rows per item
3. Using remaining rows for training

This ensures each item contributes to validation, and validation resembles the actual forecasting task.

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:237-287]()

### Model Fitting

```mermaid
graph TB
    subgraph "TabularModel Creation"
        GET_CLASS["ag_model_registry.key_to_cls()<br/>Get model class from alias"]
        PROBLEM["Determine problem_type<br/>QUANTILE if needs_quantile<br/>else REGRESSION"]
        METRIC["Select eval_metric<br/>pinball_loss or MAE/RMSE"]
        CREATE["TabularModel(<br/>  model_class=cls,<br/>  problem_type=...,<br/>  hyperparameters=...)<br/>mlforecast.py:637-655"]
    end
    
    subgraph "Training Loop"
        FIT["model.fit(<br/>  X=train_df (no item_id, target),<br/>  y=train_df[target],<br/>  X_val=val_df,<br/>  y_val=val_df[target])<br/>mlforecast.py:358-365"]
        PIPELINE["AutoMLPipelineFeatureGenerator<br/>Applied during fit"]
        EARLY_STOP["Early stopping if supported<br/>via X_val, y_val"]
    end
    
    subgraph "Post-Training"
        INSERT["Insert into _mlf.models_<br/>mlforecast.py:368"]
        RESIDUALS["Compute residuals_std_per_item<br/>for quantile generation<br/>mlforecast.py:370"]
    end
    
    GET_CLASS --> PROBLEM
    PROBLEM --> METRIC
    METRIC --> CREATE
    CREATE --> FIT
    FIT --> PIPELINE
    FIT --> EARLY_STOP
    EARLY_STOP --> INSERT
    INSERT --> RESIDUALS
    
    style FIT fill:#e1ffe1
    style RESIDUALS fill:#fff9c4
```

**Diagram: Model fitting workflow showing problem type determination and training**

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:321-370](), [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:637-655]()

---

## Prediction Workflow

### DirectTabularModel Prediction

```mermaid
graph TB
    subgraph "Setup"
        DATA["Input: past_data<br/>+ known_covariates"]
        CHECK_SHORT["Check if series too short<br/>for differences<br/>mlforecast.py:567-569"]
        FALLBACK["Generate SeasonalNaive<br/>forecast for short series<br/>mlforecast.py:399-442"]
    end
    
    subgraph "Feature Generation"
        EXTEND["Extend data with future<br/>timestamps, target=inf<br/>mlforecast.py:575-582"]
        TO_MLF["Convert to MLForecast format<br/>mlforecast.py:583"]
        PREPROC["MLForecast.preprocess()<br/>Future lags = NaN<br/>mlforecast.py:587-588"]
        TAIL["Select last prediction_length<br/>rows per item<br/>mlforecast.py:590"]
        REPLACE["Replace inf with NaN<br/>mlforecast.py:591"]
    end
    
    subgraph "Prediction"
        PREDICT["TabularModel.predict(X)<br/>mlforecast.py:594"]
        POSTPROC["_postprocess_predictions()<br/>Format as DataFrame<br/>Sort quantiles<br/>mlforecast.py:595"]
    end
    
    subgraph "Transform Inversion"
        REFIT_SCALE["Refit transforms on<br/>past data only<br/>mlforecast.py:600-608"]
        INVERSE["Apply inverse transforms<br/>Differencing, scaling<br/>mlforecast.py:607-608"]
        QUANT["Add Gaussian quantiles<br/>if regression mode<br/>mlforecast.py:610-613"]
    end
    
    DATA --> CHECK_SHORT
    CHECK_SHORT -->|short series| FALLBACK
    CHECK_SHORT -->|long series| EXTEND
    EXTEND --> TO_MLF
    TO_MLF --> PREPROC
    PREPROC --> TAIL
    TAIL --> REPLACE
    REPLACE --> PREDICT
    PREDICT --> POSTPROC
    POSTPROC --> REFIT_SCALE
    REFIT_SCALE --> INVERSE
    INVERSE --> QUANT
    
    style PREPROC fill:#e1f5ff
    style INVERSE fill:#fff9c4
    style QUANT fill:#ffe1e1
```

**Diagram: DirectTabularModel prediction workflow showing feature generation and transform inversion**

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:558-623]()

### RecursiveTabularModel Prediction

```mermaid
graph TB
    subgraph "Setup"
        DATA["Input: past_data<br/>+ known_covariates"]
        CHECK["Check short series<br/>Generate fallback"]
        CONVERT["Convert to MLForecast format<br/>mlforecast.py:729"]
    end
    
    subgraph "Recursive Prediction"
        PREP_COV["Prepare X_df from<br/>known_covariates<br/>mlforecast.py:732-740"]
        MLF_PRED["MLForecast.predict(<br/>  h=prediction_length,<br/>  new_df=past_data,<br/>  X_df=known_covariates)<br/>mlforecast.py:742-746"]
        RECURSIVE["Internally:<br/>1. Predict step 1<br/>2. Update history<br/>3. Predict step 2<br/>..."]
    end
    
    subgraph "Post-Processing"
        RENAME["Rename columns<br/>MLF_* to AG_*<br/>mlforecast.py:748"]
        GAUSSIAN["Add Gaussian quantiles<br/>based on residuals<br/>mlforecast.py:750-754"]
        COMBINE["Combine with fallback<br/>forecasts if any<br/>mlforecast.py:755-757"]
    end
    
    DATA --> CHECK
    CHECK --> CONVERT
    CONVERT --> PREP_COV
    PREP_COV --> MLF_PRED
    MLF_PRED --> RECURSIVE
    RECURSIVE --> RENAME
    RENAME --> GAUSSIAN
    GAUSSIAN --> COMBINE
    
    style MLF_PRED fill:#e1ffe1
    style RECURSIVE fill:#fff9c4
```

**Diagram: RecursiveTabularModel leverages MLForecast's built-in recursive prediction**

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:714-758]()

### PerStepTabularModel Prediction

```mermaid
graph TB
    subgraph "Prediction Loop"
        PAST["past_data<br/>known_covariates"]
        COMBINE["Combine past + future<br/>timestamps<br/>per_step.py:348-355"]
        
        LOOP_START["For step in range(prediction_length)"]
        
        LAGS_STEP["Get lags for this step<br/>_get_lags_for_step<br/>per_step.py:362"]
        
        MLF_INIT["MLForecast(lags=...)<br/>per_step.py:366"]
        
        PREPROC_STEP["MLForecast.preprocess()<br/>Generate features<br/>per_step.py:369"]
        
        SELECT_STEP["Select rows for step<br/>groupby.nth(step)<br/>per_step.py:373"]
        
        LOAD_MODEL["Load model_step_i<br/>per_step.py:375"]
        
        PREDICT_STEP["model.predict(X)<br/>per_step.py:377"]
        
        STORE["Store predictions<br/>per_step.py:379"]
        
        LOOP_END["End loop"]
    end
    
    subgraph "Post-Processing"
        COMBINE_PREDS["Combine all step predictions<br/>per_step.py:383-395"]
        INVERSE_TRANS["Apply inverse transforms<br/>per_step.py:397-403"]
        ADD_QUANT["Add quantiles if needed<br/>per_step.py:405-408"]
    end
    
    PAST --> COMBINE
    COMBINE --> LOOP_START
    LOOP_START --> LAGS_STEP
    LAGS_STEP --> MLF_INIT
    MLF_INIT --> PREPROC_STEP
    PREPROC_STEP --> SELECT_STEP
    SELECT_STEP --> LOAD_MODEL
    LOAD_MODEL --> PREDICT_STEP
    PREDICT_STEP --> STORE
    STORE --> LOOP_END
    LOOP_END --> COMBINE_PREDS
    COMBINE_PREDS --> INVERSE_TRANS
    INVERSE_TRANS --> ADD_QUANT
    
    style PREDICT_STEP fill:#e1ffe1
    style LOAD_MODEL fill:#fff9c4
```

**Diagram: PerStepTabularModel loads and predicts with separate models per step**

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/per_step.py:344-420]()

---

## Quantile Generation Strategies

### Gaussian Quantile Approximation

For regression-based models (not trained with quantile loss), quantiles are generated by assuming residuals follow a normal distribution.

**Per-Item Residuals** [mlforecast.py:379-397]():
```python
residuals = val_target - predictions
residuals_std_per_item = residuals.pow(2.0).groupby(item_id).mean().pow(0.5)
```

**Quantile Formula** [mlforecast.py:444-469]():
```python
from scipy.stats import norm

# Scale increases with forecast horizon
sqrt_h = np.sqrt(np.arange(1, prediction_length + 1))
std_per_timestep = residuals_std_per_item * sqrt_h

# Add/subtract normal quantile
predictions[q] = predictions["mean"] + norm.ppf(q) * std_per_timestep
```

### In-Sample Seasonal Error Fallback

For items not seen during training, the model uses in-sample seasonal error as fallback:

```python
# From mlforecast.py:459-464
items_not_seen = residuals_std_per_timestep.index[residuals_std_per_timestep.isna()].unique()
if len(items_not_seen) > 0:
    scale_for_new_items = in_sample_squared_seasonal_error(y_past).pow(0.5)
    residuals_std_per_timestep = residuals_std_per_timestep.fillna(scale_for_new_items)
```

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:379-469](), [timeseries/src/autogluon/timeseries/metrics/utils.py:in_sample_squared_seasonal_error]()

---

## Model Comparison

### When to Use Each Model

| Model | Best For | Pros | Cons |
|-------|----------|------|------|
| **DirectTabularModel** | Medium horizons, needs quantiles | • Direct quantile prediction<br/>• Single model<br/>• Handles NaN lags | • Requires careful masking<br/>• May underfit long horizons |
| **RecursiveTabularModel** | Short horizons, complex patterns | • Learns detailed patterns<br/>• No NaN handling needed<br/>• Lag transforms supported | • Error accumulation<br/>• No direct quantiles<br/>• Slow for long horizons |
| **PerStepTabularModel** | Long horizons, heterogeneous steps | • Most flexible<br/>• Per-step optimization<br/>• Parallel training | • Slowest to train<br/>• Most memory intensive<br/>• More hyperparameters |

### Performance Characteristics

**Training Time:**
- `RecursiveTabularModel`: Fast (single model)
- `DirectTabularModel`: Fast (single model)  
- `PerStepTabularModel`: Slow (prediction_length models)

**Prediction Time:**
- `DirectTabularModel`: Fast (single forward pass)
- `PerStepTabularModel`: Medium (prediction_length forward passes)
- `RecursiveTabularModel`: Slow (prediction_length sequential steps)

**Memory Usage:**
- `RecursiveTabularModel`: Low
- `DirectTabularModel`: Low
- `PerStepTabularModel`: High (multiple models in memory)

**Sources:** [docs/tutorials/timeseries/forecasting-model-zoo.md:234-257](), [timeseries/tests/smoketests/test_all_models.py:63-94]()

---

## Hyperparameter Configuration

### Common Hyperparameters

All three models share base hyperparameters from `AbstractMLForecastModel`:

```python
{
    "lags": None,                    # Auto from freq if None
    "date_features": None,           # Auto from freq if None  
    "differences": [],               # Differencing orders
    "target_scaler": "mean_abs",     # Scaling method
    "model_name": "GBM",             # Tabular model alias
    "model_hyperparameters": {},     # Pass to tabular model
    "max_num_items": 20_000,         # Sampling limit
    "max_num_samples": 1_000_000,    # Row limit
}
```

### Model-Specific Hyperparameters

**DirectTabularModel:**
- No `lag_transforms` support (raises warning if provided)
- Default `differences=[]` (no differencing)

**RecursiveTabularModel:**
- `lag_transforms`: Dict mapping lags to transform functions (e.g., `{1: [RollingMean(3)]}`)
- Default `differences=[seasonal_period]`
- Default `target_scaler="standard"`

**PerStepTabularModel:**
- `trailing_lags`: List of lags shifted per step (default `[1...12]`)
- `seasonal_lags`: List of seasonal lags (default from frequency)
- `validation_fraction`: Fraction for validation (default `0.1`)
- `n_jobs`: Parallel jobs (default auto-calculated)

### Example Configuration

```python
from autogluon.timeseries import TimeSeriesPredictor

predictor = TimeSeriesPredictor(prediction_length=7)

hyperparameters = {
    "DirectTabular": {
        "lags": [1, 2, 3, 7, 14],
        "target_scaler": "standard",
        "model_name": "CAT",
        "model_hyperparameters": {
            "iterations": 100,
            "learning_rate": 0.1,
        },
    },
    "RecursiveTabular": {
        "differences": [7],  # Weekly differencing
        "lag_transforms": {
            1: [RollingMean(window_size=3)],
        },
    },
    "PerStepTabular": {
        "trailing_lags": [1, 2, 3],
        "seasonal_lags": [7, 14],
        "n_jobs": 4,
    },
}

predictor.fit(train_data, hyperparameters=hyperparameters)
```

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:158-165](), [timeseries/src/autogluon/timeseries/models/autogluon_tabular/per_step.py:120-128](), [docs/tutorials/timeseries/forecasting-model-zoo.md:234-257]()

---

## Integration with AutoGluon-Tabular

### Model Registry Lookup

Tabular models are instantiated using the `ag_model_registry`:

```python
# From mlforecast.py:638
from autogluon.tabular.registry import ag_model_registry

model_class = ag_model_registry.key_to_cls(model_name)
# model_name examples: "GBM", "CAT", "XGB", "NN_TORCH", "FASTAI"
```

### Supported Tabular Models

| Alias | Class | Notes |
|-------|-------|-------|
| `"GBM"` | `LGBModel` | Default, fast training |
| `"CAT"` | `CatBoostModel` | Handles categoricals well |
| `"XGB"` | `XGBoostModel` | Popular GBM variant |
| `"NN_TORCH"` | `NNTorchModel` | Neural network |
| `"FASTAI"` | `FastAINeuralNetModel` | Neural network |
| `"RF"` | `RFModel` | Random forest |
| `"XT"` | `XTModel` | Extra trees |
| `"KNN"` | `KNNModel` | K-nearest neighbors |

**Problem Type Requirements:**
- Quantile problem type: Only supported by `"GBM"`, `"CAT"`, `"XGB"`, `"NN_TORCH"`, `"FASTAI"`
- If model doesn't support required problem type, `ValueError` raised during fit

**Sources:** [tabular/src/autogluon/tabular/registry.py](), [timeseries/tests/unittests/models/test_per_step_tabular.py:301-312]()

### Feature Pipeline Integration

The `TabularModel` wrapper applies `AutoMLPipelineFeatureGenerator` which:
1. **Type inference** - Detects categorical vs numerical features
2. **Missing value imputation** - Fills NaN with appropriate strategy
3. **Categorical encoding** - Label encoding or one-hot encoding
4. **Feature scaling** - Optional standardization (model-dependent)

This happens transparently inside `TabularModel.fit()` and `TabularModel.predict()`.

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:39-46](), [features/src/autogluon/features/generators/pipeline.py]()

---

## Fallback Handling and Edge Cases

### Short Time Series

When time series are too short for the chosen differencing order:

```python
# From mlforecast.py:241-246
ts_lengths = data.num_timesteps_per_item()
items_to_exclude = ts_lengths.index[ts_lengths <= sum(differences)]
if len(items_to_exclude) > 0:
    data = data.query("item_id not in @items_to_exclude")
```

**Prediction Time Fallback** [mlforecast.py:399-442]():
- Short series get predictions from `SeasonalNaiveModel`
- Warning logged with percentage of affected series
- Forecasts combined with main model predictions

### Missing Values

**Training:**
- All-NaN series removed upfront [mlforecast.py:122-125]()
- Partially-NaN entries filled temporarily for preprocessing
- Originally-NaN entries removed from training set [mlforecast.py:273-274]()

**Prediction:**
- Input data filled via `TimeSeriesDataFrame.fill_missing_values()`
- All-NaN series filled with training median [mlforecast.py:128-130]()

### New Items (Zero-Shot Prediction)

For items not seen during training:
- Static features used if available
- Residuals std estimated from in-sample seasonal error
- Gaussian quantiles still generated using fallback scale

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:114-131](), [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:399-442](), [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:459-464]()

---

## Testing and Validation

### Key Test Coverage

**Model Behavior Tests** [test_mlforecast.py:25-70]():
- Train/val split shape validation
- Covariate and static feature handling
- Quantile generation correctness

**Differencing Tests** [test_mlforecast.py:153-230]():
- Time series shortening with differencing
- Short series fallback to SeasonalNaive
- NaN handling after differencing

**Scaling Tests** [test_mlforecast.py:259-275]():
- Predictions maintain correct scale (test with `value=2e6`)
- Multiple scaling methods (`mean_abs`, `standard`, etc.)

**Per-Step Tests** [test_per_step_tabular.py]():
- Lag configuration per step
- Parallel training with memory management
- Model persistence and loading

### Common Test Patterns

```python
# Test that predictions have correct shape and no NaNs
predictions = model.predict(data)
assert isinstance(predictions, TimeSeriesDataFrame)
assert len(predictions) == data.num_items * prediction_length
assert not predictions.isna().any(axis=None)

# Test that quantiles are properly ranked
quantile_columns = [str(q) for q in model.quantile_levels]
assert np.diff(predictions[quantile_columns].values, axis=1).min() >= 0
```

**Sources:** [timeseries/tests/unittests/models/test_mlforecast.py](), [timeseries/tests/unittests/models/test_per_step_tabular.py]()

---

## Performance Optimization

### Memory Optimization

**Data Sampling** [mlforecast.py:248-263]():
- `max_num_items`: Randomly sample items if dataset too large
- `max_num_samples`: Shorten all series to reduce memory
- `max_ts_length`: Stored for prediction time to maintain consistency

**Float32 Conversion** [mlforecast.py:314-316]():
```python
float64_cols = list(df.select_dtypes(include="float64"))
df[float64_cols] = df[float64_cols].astype("float32")
```

**PerStepTabularModel Memory Management** [per_step.py:212-232]():
- Estimates memory per model using `get_approximate_df_mem_usage`
- Calculates safe `n_jobs` to avoid OOM
- Only stores relative paths, not model objects

### Training Speed Optimization

**Joblib Parallelization:**
- Local models: Parallel across items [abstract_local_model.py:159]()
- PerStepTabular: Parallel across forecast steps [per_step.py:360-450]()

**Early Stopping:**
- Validation set passed to tabular model
- Supports early stopping if model implements it (LightGBM, CatBoost, etc.)

**Logging Suppression:**
- `set_loggers_level(regex=r"^autogluon\.(tabular|features).*", level=ERROR)` during fit
- Reduces noise from tabular model training

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:248-316](), [timeseries/src/autogluon/timeseries/models/autogluon_tabular/per_step.py:212-232](), [timeseries/src/autogluon/timeseries/utils/warning_filters.py:42-52]()

---

## Limitations and Considerations

### Current Limitations

1. **Past Covariates**: Not supported (TODO comment in code)
2. **PerStepTabularModel Differencing**: Not implemented (complicates preprocessing)
3. **RecursiveTabularModel Quantiles**: No direct quantile prediction (only Gaussian approximation)
4. **MLForecast Version Lock**: Cannot upgrade to v0.15.0+ due to breaking changes

### Design Decisions

**Why Separate Classes Instead of Single Model with Strategy:**
- Different prediction logic (simultaneous vs recursive vs per-step)
- Different hyperparameter defaults
- Clearer user-facing API
- Easier to maintain and test separately

**Why MLForecast Library:**
- Efficient feature generation in Rust (via `coreforecast`)
- Battle-tested lag computation
- Built-in recursive prediction
- Active maintenance and community

**Why TabularModel Wrapper:**
- Scikit-learn compatibility for MLForecast
- Consistent feature preprocessing via AutoMLPipelineFeatureGenerator
- Easy to add new tabular models without modifying time series code

**Sources:** [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py:299](), [timeseries/setup.py:36](), [timeseries/src/autogluon/timeseries/models/autogluon_tabular/per_step.py:102]()

---

## Summary

### Key Takeaways

1. **Three Forecasting Strategies**: Direct (all steps), Recursive (iterative), PerStep (separate models)
2. **MLForecast Integration**: Handles feature generation (lags, dates, differencing, scaling)
3. **TabularModel Wrapper**: Makes AG-Tabular models compatible with MLForecast
4. **Quantile Generation**: Direct (if supported) or Gaussian approximation using residuals
5. **Memory Management**: Sampling, data type optimization, parallel job calculation
6. **Fallback Handling**: SeasonalNaive for short series, in-sample error for new items

### Code Entry Points

| Component | File | Key Classes/Functions |
|-----------|------|----------------------|
| Base class | `mlforecast.py` | `AbstractMLForecastModel` |
| Direct model | `mlforecast.py` | `DirectTabularModel` |
| Recursive model | `mlforecast.py` | `RecursiveTabularModel` |
| Per-step model | `per_step.py` | `PerStepTabularModel` |
| Wrapper | `mlforecast.py` | `TabularModel` |
| Tests | `test_mlforecast.py` | Various test functions |

### Related Documentation

- [TimeSeriesDataFrame and Data Handling](#4.1) - Data structures used by these models
- [Time Series Training Architecture](#4.2) - How models integrate into the training pipeline
- [Statistical and Local Models](#4.4) - Alternative forecasting approaches
- [Deep Learning Models](#4.5) - Neural network-based forecasters

**Sources:** [timeseries/src/autogluon/timeseries/models/__init__.py:1-3](), [timeseries/src/autogluon/timeseries/models/autogluon_tabular/]()

---

# Page: Statistical and Local Models

# Statistical and Local Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/timeseries/forecasting-model-zoo.md](docs/tutorials/timeseries/forecasting-model-zoo.md)
- [timeseries/setup.py](timeseries/setup.py)
- [timeseries/src/autogluon/timeseries/models/__init__.py](timeseries/src/autogluon/timeseries/models/__init__.py)
- [timeseries/src/autogluon/timeseries/models/autogluon_tabular/per_step.py](timeseries/src/autogluon/timeseries/models/autogluon_tabular/per_step.py)
- [timeseries/src/autogluon/timeseries/models/local/__init__.py](timeseries/src/autogluon/timeseries/models/local/__init__.py)
- [timeseries/src/autogluon/timeseries/models/local/abstract_local_model.py](timeseries/src/autogluon/timeseries/models/local/abstract_local_model.py)
- [timeseries/src/autogluon/timeseries/models/local/naive.py](timeseries/src/autogluon/timeseries/models/local/naive.py)
- [timeseries/src/autogluon/timeseries/models/local/npts.py](timeseries/src/autogluon/timeseries/models/local/npts.py)
- [timeseries/src/autogluon/timeseries/models/local/statsforecast.py](timeseries/src/autogluon/timeseries/models/local/statsforecast.py)
- [timeseries/tests/unittests/models/test_local.py](timeseries/tests/unittests/models/test_local.py)
- [timeseries/tests/unittests/models/test_per_step_tabular.py](timeseries/tests/unittests/models/test_per_step_tabular.py)

</details>



This page covers the statistical and local forecasting models available in AutoGluon's TimeSeriesPredictor. These models provide fast, interpretable forecasting solutions that operate independently on each time series without requiring neural network training. For information about time series training architecture and model orchestration, see [Time Series Training Architecture](#4.2). For foundation models like Chronos, see [Chronos Foundation Models](#4.4).

The local models in AutoGluon fall into two main categories: statistical models that wrap statsforecast implementations, and simple baseline models that provide naive forecasting strategies. All local models inherit from a common `AbstractLocalModel` interface and support probabilistic forecasting with quantile predictions.

## Architecture Overview

The local models hierarchy is built around several abstract base classes that provide different levels of functionality:

```mermaid
graph TB
    subgraph "Local Model Hierarchy"
        ALM["AbstractLocalModel<br/>(Base Interface)"]
        
        subgraph "Statistical Models (statsforecast wrappers)"
            ASF["AbstractStatsForecastModel"]
            APSF["AbstractProbabilisticStatsForecastModel"]
            ACSF["AbstractConformalizedStatsForecastModel"]
            ASIDM["AbstractStatsForecastIntermittentDemandModel"]
        end
        
        subgraph "Core Statistical Models"
            AutoARIMA["AutoARIMAModel"]
            ARIMA["ARIMAModel"]
            AutoETS["AutoETSModel"]
            ETS["ETSModel"]
            AutoCES["AutoCESModel"]
            Theta["ThetaModel"]
            DynTheta["DynamicOptimizedThetaModel"]
        end
        
        subgraph "Intermittent Demand Models"
            ADIDA["ADIDAModel"]
            Croston["CrostonModel"]
            IMAPA["IMAPAModel"]
            Zero["ZeroModel"]
        end
        
        subgraph "Baseline Models"
            Naive["NaiveModel"]
            SeasonalNaive["SeasonalNaiveModel"]
            Average["AverageModel"]
            SeasonalAverage["SeasonalAverageModel"]
        end
        
        subgraph "Specialized Models"
            NPTS["NPTSModel"]
        end
    end
    
    ALM --> ASF
    ALM --> Naive
    ALM --> SeasonalNaive
    ALM --> Average
    ALM --> SeasonalAverage
    ALM --> NPTS
    
    ASF --> APSF
    ASF --> ACSF
    
    APSF --> AutoARIMA
    APSF --> ARIMA
    APSF --> AutoETS
    APSF --> AutoCES
    APSF --> Theta
    APSF --> DynTheta
    
    AutoETS --> ETS
    
    ACSF --> ASIDM
    
    ASIDM --> ADIDA
    ASIDM --> Croston
    ASIDM --> IMAPA
    ASIDM --> Zero

    style ALM fill:#f9f9f9
    style ASF fill:#e8f5e8
    style APSF fill:#fff3e0
    style ACSF fill:#f3e5f5
```

**Local Model Class Hierarchy and Inheritance Structure**

Sources: [timeseries/src/autogluon/timeseries/models/local/statsforecast.py:12-697](), [timeseries/src/autogluon/timeseries/models/local/__init__.py:1-23]()

## Statistical Models (Statsforecast Integration)

AutoGluon integrates with the statsforecast library to provide fast, production-ready statistical forecasting models. These models are wrapped in AutoGluon's local model interface to provide consistent APIs and additional features like automatic seasonality detection and fallback behavior.

### Base Statistical Model Classes

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `AbstractStatsForecastModel` | Base wrapper for statsforecast models | Handles parameter translation, local model instantiation |
| `AbstractProbabilisticStatsForecastModel` | Probabilistic forecasting support | Quantile prediction, confidence interval generation |
| `AbstractConformalizedStatsForecastModel` | Conformal prediction intervals | Naive pooled conformalization for uncertainty quantification |
| `AbstractStatsForecastIntermittentDemandModel` | Intermittent demand specialized models | Lower-bounded predictions, conformal intervals |

### Core Statistical Models

#### ARIMA Models

```mermaid
graph LR
    subgraph "ARIMA Model Family"
        AutoARIMA["AutoARIMAModel<br/>_get_model_type() -> AutoARIMA<br/>Automatic parameter selection"]
        ARIMA["ARIMAModel<br/>_get_model_type() -> ARIMA<br/>Fixed parameters"]
        
        AutoARIMA --> SF_AutoARIMA["statsforecast.models.AutoARIMA"]
        ARIMA --> SF_ARIMA["statsforecast.models.ARIMA"]
    end
    
    subgraph "Configuration"
        Config["Local Model Args:<br/>- max_p, max_q, max_P, max_Q<br/>- seasonal_period -> season_length<br/>- approximation, allowmean"]
    end
    
    Config --> AutoARIMA
    Config --> ARIMA

    style AutoARIMA fill:#e8f5e8
    style ARIMA fill:#fff3e0
```

**ARIMA Model Implementation Structure**

The `AutoARIMAModel` automatically selects optimal (p,d,q,P,D,Q) parameters using information criteria, while `ARIMAModel` uses fixed user-specified parameters. Both models support seasonal patterns through the `seasonal_period` parameter.

#### ETS Models

```mermaid
graph LR
    subgraph "ETS Model Family"
        AutoETS["AutoETSModel<br/>model='ZZZ' (auto-select)<br/>_predict_with_local_model()"]
        ETS["ETSModel<br/>model='AAA' (fixed)<br/>inherits from AutoETSModel"]
        
        AutoETS --> SF_AutoETS["statsforecast.models.AutoETS"]
        ETS --> SF_AutoETS
    end
    
    subgraph "Special Handling"
        SeasonDisable["Seasonality Disabling:<br/>len(ts) < 2*season_length<br/>-> model[-1] = 'N'"]
    end
    
    AutoETS --> SeasonDisable
    ETS --> SeasonDisable

    style AutoETS fill:#e8f5e8
    style ETS fill:#fff3e0
```

**ETS Model Implementation with Seasonality Handling**

Sources: [timeseries/src/autogluon/timeseries/models/local/statsforecast.py:77-167](), [timeseries/src/autogluon/timeseries/models/local/statsforecast.py:170-236](), [timeseries/src/autogluon/timeseries/models/local/statsforecast.py:239-300](), [timeseries/src/autogluon/timeseries/models/local/statsforecast.py:302-337]()

### Intermittent Demand Models

Specialized models for sparse, non-negative time series commonly found in supply chain and inventory management:

| Model | Class | Statsforecast Base | Key Features |
|-------|-------|-------------------|--------------|
| ADIDA | `ADIDAModel` | `statsforecast.models.ADIDA` | Aggregate-Disaggregate Intermittent Demand Approach |
| Croston | `CrostonModel` | `CrostonClassic`, `CrostonSBA`, `CrostonOptimized` | Multiple variants with different smoothing approaches |
| IMAPA | `IMAPAModel` | `statsforecast.models.IMAPA` | Intermittent Multiple Aggregation Prediction Algorithm |
| Zero | `ZeroModel` | Custom implementation | Always predicts zero with conformal intervals |

All intermittent demand models inherit from `AbstractStatsForecastIntermittentDemandModel` and apply lower bounds to ensure non-negative predictions.

Sources: [timeseries/src/autogluon/timeseries/models/local/statsforecast.py:577-722]()

## Baseline Models

Simple forecasting models that provide benchmarks and fallback behavior:

```mermaid
graph TB
    subgraph "Baseline Model Types"
        subgraph "Point Forecasts"
            Naive["NaiveModel<br/>last_value"]
            Average["AverageModel<br/>mean(historical)"]
        end
        
        subgraph "Seasonal Forecasts"
            SeasonalNaive["SeasonalNaiveModel<br/>seasonal_lag_value"]
            SeasonalAverage["SeasonalAverageModel<br/>mean(seasonal_pattern)"]
        end
    end
    
    subgraph "Common Features"
        Fallback["Fallback Behavior<br/>use_fallback_model=True"]
        Seasonal["Seasonal Period<br/>Auto-detection from freq"]
        Parallel["Parallel Processing<br/>n_jobs parameter"]
    end
    
    Naive --> Fallback
    Average --> Fallback
    SeasonalNaive --> Seasonal
    SeasonalAverage --> Seasonal
    
    style Naive fill:#f9f9f9
    style Average fill:#f9f9f9
    style SeasonalNaive fill:#e8f5e8
    style SeasonalAverage fill:#e8f5e8
```

**Baseline Model Implementation Strategy**

Sources: [timeseries/src/autogluon/timeseries/models/local/naive.py](), [timeseries/tests/unittests/models/test_local.py:174-196]()

## Local Model Interface and Common Features

### Core Interface Methods

All local models implement the `AbstractLocalModel` interface with these key methods:

| Method | Purpose | Implementation Notes |
|--------|---------|---------------------|
| `_predict_with_local_model()` | Core prediction logic | Model-specific forecasting implementation |
| `_get_local_model()` | Instantiate underlying model | Creates statsforecast model instance |
| `_update_local_model_args()` | Parameter preprocessing | Handles parameter translation and defaults |
| `_get_model_type()` | Model class selection | Returns appropriate statsforecast model class |

### Seasonal Period Handling

```mermaid
graph TD
    subgraph "Seasonal Period Resolution"
        Input["seasonal_period parameter"]
        Check{{"seasonal_period == None?"}}
        Infer["Infer from freq:<br/>h->24, D->7, ME->12"]
        Override["Use provided value"]
        Transform["seasonal_period -> season_length<br/>for statsforecast models"]
        
        Input --> Check
        Check -->|Yes| Infer
        Check -->|No| Override
        Infer --> Transform
        Override --> Transform
    end
    
    subgraph "Frequency Mappings"
        FreqMap["Frequency Inference:<br/>h (hourly) -> 24<br/>D (daily) -> 7<br/>ME (monthly) -> 12<br/>B (business) -> 5"]
    end
    
    Infer --> FreqMap

    style Check fill:#fff3e0
    style Transform fill:#e8f5e8
```

**Seasonal Period Inference and Parameter Translation**

Sources: [timeseries/src/autogluon/timeseries/models/local/statsforecast.py:17-20](), [timeseries/tests/unittests/models/test_local.py:60-115]()

### Probabilistic Forecasting Support

Local models provide probabilistic forecasting through quantile predictions:

```mermaid
graph LR
    subgraph "Quantile Prediction Pipeline"
        Levels["quantile_levels<br/>[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]"]
        Convert["_get_confidence_levels()<br/>quantile -> level conversion"]
        Forecast["statsforecast.forecast()<br/>level parameter"]
        Extract["Extract quantile predictions<br/>lo-X, hi-X keys"]
        
        Levels --> Convert
        Convert --> Forecast
        Forecast --> Extract
    end
    
    subgraph "Conformal Prediction"
        Conformalize["Conformal Intervals<br/>AbstractConformalizedStatsForecastModel"]
        Nonconf["_get_nonconformity_scores()<br/>Historical residuals"]
        Pooling["Naive pooled conformalization<br/>Cross-validation residuals"]
        
        Conformalize --> Nonconf
        Nonconf --> Pooling
    end

    style Convert fill:#fff3e0
    style Pooling fill:#e8f5e8
```

**Probabilistic Forecasting and Uncertainty Quantification**

Sources: [timeseries/src/autogluon/timeseries/models/local/statsforecast.py:64-74](), [timeseries/src/autogluon/timeseries/models/local/statsforecast.py:427-498]()

### Performance and Resource Management

Local models include several performance optimizations:

| Feature | Implementation | Configuration |
|---------|----------------|---------------|
| Parallel Processing | `joblib.Parallel` with `n_jobs` | CPU core allocation with float/int options |
| Memory Management | `_MAX_MEMORY_LEAK_SIZE` override | Prevents process killing for memory-hungry models |
| Time Series Length Limits | `max_ts_length` parameter | Limits historical data for faster fitting |
| Fallback Behavior | `use_fallback_model` parameter | Graceful degradation on model failures |

Sources: [timeseries/src/autogluon/timeseries/models/local/__init__.py:19-22](), [timeseries/tests/unittests/models/test_local.py:132-148](), [timeseries/tests/unittests/models/test_local.py:154-172]()

## Model-Specific Configuration Examples

### AutoARIMA Configuration
```python
hyperparameters = {
    "AutoARIMA": {
        "max_p": 3,
        "max_q": 3, 
        "seasonal": True,
        "approximation": True,
        "seasonal_period": 7
    }
}
```

### ETS Model Variants
```python
hyperparameters = {
    "AutoETS": {"model": "ZZZ"},  # Auto-select components
    "ETS": {"model": "AAA"},      # Additive error, trend, seasonality
}
```

### Croston Model Variants
```python
hyperparameters = {
    "Croston": {
        "variant": "SBA",      # Syntetos-Boylan Approximation
        # Other options: "classic", "optimized"
    }
}
```

The local models provide a robust foundation for fast, interpretable time series forecasting with minimal computational requirements and automatic handling of common time series patterns like seasonality and trends.

Sources: [timeseries/src/autogluon/timeseries/models/local/statsforecast.py:135-156](), [timeseries/src/autogluon/timeseries/models/local/statsforecast.py:271-275](), [timeseries/src/autogluon/timeseries/models/local/statsforecast.py:639-641](), [timeseries/tests/unittests/models/test_local.py:389-405]()

---

# Page: Deep Learning Models

# Deep Learning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/timeseries/forecasting-model-zoo.md](docs/tutorials/timeseries/forecasting-model-zoo.md)
- [timeseries/setup.py](timeseries/setup.py)
- [timeseries/src/autogluon/timeseries/learner.py](timeseries/src/autogluon/timeseries/learner.py)
- [timeseries/src/autogluon/timeseries/models/__init__.py](timeseries/src/autogluon/timeseries/models/__init__.py)
- [timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py](timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py)
- [timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py](timeseries/src/autogluon/timeseries/models/autogluon_tabular/mlforecast.py)
- [timeseries/src/autogluon/timeseries/models/autogluon_tabular/per_step.py](timeseries/src/autogluon/timeseries/models/autogluon_tabular/per_step.py)
- [timeseries/src/autogluon/timeseries/models/local/__init__.py](timeseries/src/autogluon/timeseries/models/local/__init__.py)
- [timeseries/src/autogluon/timeseries/models/local/abstract_local_model.py](timeseries/src/autogluon/timeseries/models/local/abstract_local_model.py)
- [timeseries/src/autogluon/timeseries/models/local/naive.py](timeseries/src/autogluon/timeseries/models/local/naive.py)
- [timeseries/src/autogluon/timeseries/models/local/npts.py](timeseries/src/autogluon/timeseries/models/local/npts.py)
- [timeseries/src/autogluon/timeseries/models/local/statsforecast.py](timeseries/src/autogluon/timeseries/models/local/statsforecast.py)
- [timeseries/src/autogluon/timeseries/models/multi_window/multi_window_model.py](timeseries/src/autogluon/timeseries/models/multi_window/multi_window_model.py)
- [timeseries/src/autogluon/timeseries/predictor.py](timeseries/src/autogluon/timeseries/predictor.py)
- [timeseries/tests/unittests/models/test_gluonts.py](timeseries/tests/unittests/models/test_gluonts.py)
- [timeseries/tests/unittests/models/test_local.py](timeseries/tests/unittests/models/test_local.py)
- [timeseries/tests/unittests/models/test_mlforecast.py](timeseries/tests/unittests/models/test_mlforecast.py)
- [timeseries/tests/unittests/models/test_models.py](timeseries/tests/unittests/models/test_models.py)
- [timeseries/tests/unittests/models/test_per_step_tabular.py](timeseries/tests/unittests/models/test_per_step_tabular.py)
- [timeseries/tests/unittests/test_learner.py](timeseries/tests/unittests/test_learner.py)
- [timeseries/tests/unittests/test_predictor.py](timeseries/tests/unittests/test_predictor.py)

</details>



## Purpose and Scope

This document describes AutoGluon's deep learning forecasting models built on top of the GluonTS library. These models leverage PyTorch and PyTorch Lightning to train neural networks for time series forecasting. The models covered include:

- **GluonTS-based models**: DeepAR, SimpleFeedForward, TemporalFusionTransformer, DLinear, PatchTST, TiDE, and WaveNet
- **NPTS (Non-Parametric Time Series)**: A local model particularly suited for sparse/intermittent time series

For tabular-based ML forecasting models (using MLForecast), see [Tabular-Based Time Series Models](#4.3). For statistical and local models, see [Statistical and Local Models](#4.4). For the Chronos foundation models, see [Chronos Foundation Models](#4.6).
</thinking>

Sources: [timeseries/src/autogluon/timeseries/models/__init__.py:1-65](), [timeseries/src/autogluon/timeseries/models/local/npts.py:9-37]()

## Architecture Overview

### AbstractGluonTSModel Base Class

All GluonTS-based deep learning models extend `AbstractGluonTSModel` [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:1-600](), which provides a unified interface for integrating GluonTS estimators into AutoGluon's training and prediction pipeline. This abstraction handles model initialization, training with PyTorch Lightning, and prediction.

**Class Hierarchy for Deep Learning Models**

```mermaid
graph TB
    AbstractTimeSeriesModel["AbstractTimeSeriesModel<br/>(abstract/abstract_timeseries_model.py:391-794)"]
    AbstractGluonTSModel["AbstractGluonTSModel<br/>(gluonts/abstract_gluonts.py)<br/>• gts_predictor: GluonTS Predictor<br/>• _get_estimator_class()<br/>• _fit() with PyTorch Lightning<br/>• supports_static_features=True<br/>• supports_known_covariates=True"]
    AbstractLocalModel["AbstractLocalModel<br/>(local/abstract_local_model.py:22-260)<br/>• Parallel prediction via joblib<br/>• _predict_with_local_model()"]
    
    DeepARModel["DeepARModel<br/>(gluonts/models.py:55-141)"]
    SimpleFeedForwardModel["SimpleFeedForwardModel<br/>(gluonts/models.py:144-207)"]
    TFTModel["TemporalFusionTransformerModel<br/>(gluonts/models.py:210-286)"]
    DLinearModel["DLinearModel<br/>(gluonts/models.py:289-347)"]
    PatchTSTModel["PatchTSTModel<br/>(gluonts/models.py:350-426)"]
    TiDEModel["TiDEModel<br/>(gluonts/models.py:429-496)"]
    WaveNetModel["WaveNetModel<br/>(gluonts/models.py:499-566)"]
    NPTSModel["NPTSModel<br/>(local/npts.py:9-97)<br/>• Uses gluonts.model.npts.NPTSPredictor<br/>• Parallel local prediction"]
    
    AbstractTimeSeriesModel --> AbstractGluonTSModel
    AbstractTimeSeriesModel --> AbstractLocalModel
    AbstractGluonTSModel --> DeepARModel
    AbstractGluonTSModel --> SimpleFeedForwardModel
    AbstractGluonTSModel --> TFTModel
    AbstractGluonTSModel --> DLinearModel
    AbstractGluonTSModel --> PatchTSTModel
    AbstractGluonTSModel --> TiDEModel
    AbstractGluonTSModel --> WaveNetModel
    AbstractLocalModel --> NPTSModel
```

Sources: [timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py:391-794](), [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:1-600](), [timeseries/src/autogluon/timeseries/models/local/abstract_local_model.py:22-260](), [timeseries/src/autogluon/timeseries/models/local/npts.py:9-97](), [timeseries/src/autogluon/timeseries/models/gluonts/models.py:1-800]()

### Key Components

The `AbstractGluonTSModel` class [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:40-600]() manages several critical components:

| Component | Purpose | Location/Method |
|-----------|---------|-----------------|
| `gts_predictor` | Trained GluonTS predictor used for inference | Attribute set during `_fit()` [abstract_gluonts.py:386-389]() |
| `_get_estimator_class()` | Abstract method returning GluonTS estimator class | Must be implemented by subclasses [abstract_gluonts.py:96-102]() |
| `_get_estimator_init_args()` | Returns kwargs for estimator initialization | Merges defaults with user hyperparameters [abstract_gluonts.py:104-200]() |
| `_get_callbacks()` | Creates PyTorch Lightning callbacks | Returns EarlyStopping, RichProgressBar, LearningRateMonitor [abstract_gluonts.py:335-380]() |
| `_get_estimator_trainer_kwargs()` | Arguments passed to PyTorch Lightning Trainer | Controls max_epochs, accelerator, devices, precision [abstract_gluonts.py:286-333]() |
| `_to_gluonts_dataset()` | Converts TimeSeriesDataFrame to GluonTS format | Uses `SimpleGluonTSDataset` [abstract_gluonts.py:202-235]() |

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:40-600]()

## Model Training and Prediction Flow

**Training and Prediction Pipeline**

```mermaid
graph TB
    UserData["TimeSeriesDataFrame<br/>• Historical data<br/>• Static features<br/>• Known covariates"]
    
    PreprocessMethod["AbstractGluonTSModel.preprocess()<br/>• Fill missing values<br/>• Apply transforms"]
    
    FitMethod["AbstractGluonTSModel._fit()<br/>(gluonts/abstract.py:270-350)"]
    
    GluonTSDataset["SimpleGluonTSDataset<br/>(gluonts/dataset.py)<br/>• Converts TSDF to GluonTS format<br/>• Handles static features<br/>• Manages covariates"]
    
    EstimatorInit["GluonTS Estimator Initialization<br/>• Model-specific estimator<br/>• Hyperparameters<br/>• Context length"]
    
    LightningTrainer["PyTorch Lightning Trainer<br/>• EarlyStopping callback<br/>• Progress bar<br/>• GPU/CPU selection"]
    
    Predictor["GluonTS Predictor<br/>(gts_predictor)<br/>• Trained model<br/>• Serializable"]
    
    PredictMethod["AbstractGluonTSModel._predict()<br/>(gluonts/abstract.py:400-500)"]
    
    Forecasts["TimeSeriesDataFrame<br/>• mean predictions<br/>• quantile forecasts"]
    
    UserData --> PreprocessMethod
    PreprocessMethod --> FitMethod
    FitMethod --> GluonTSDataset
    GluonTSDataset --> EstimatorInit
    EstimatorInit --> LightningTrainer
    LightningTrainer --> Predictor
    
    Predictor --> PredictMethod
    UserData --> PredictMethod
    PredictMethod --> Forecasts
```

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract.py:270-600]()

### Training Process Details

The training process follows these steps:

1. **Data Preprocessing** [timeseries/src/autogluon/timeseries/models/gluonts/abstract.py:240-260](): Missing values are filled using forward fill, as GluonTS models do not support NaN values.

2. **Dataset Conversion** [timeseries/src/autogluon/timeseries/models/gluonts/dataset.py:1-200](): `TimeSeriesDataFrame` is converted to `SimpleGluonTSDataset`, which formats data for GluonTS estimators including:
   - Target time series as `target` field
   - Static categorical features as `feat_static_cat`
   - Static real-valued features as `feat_static_real`
   - Known covariates as `feat_dynamic_real`
   - Item IDs and timestamps

3. **Estimator Initialization**: Each model class implements `_get_estimator_class()` to return the appropriate GluonTS estimator (e.g., `DeepAREstimator`, `SimpleFeedForwardEstimator`) and `_get_estimator_init_args()` to provide hyperparameters.

4. **PyTorch Lightning Training** [timeseries/src/autogluon/timeseries/models/gluonts/abstract.py:320-380]():
   - Creates callbacks including `EarlyStopping`, `LearningRateMonitor`, and `RichProgressBar`
   - Configures `Trainer` with GPU/CPU selection, precision settings, and epoch limits
   - Calls `estimator.train()` which returns a trained predictor

5. **Model Storage**: The trained `gts_predictor` is stored in the model object and persists to disk.

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract.py:270-400]()

### Prediction Process

Prediction follows a simpler flow:

1. **Data Conversion**: Input `TimeSeriesDataFrame` is converted to `SimpleGluonTSDataset`
2. **Inference**: `gts_predictor.predict()` generates forecasts for each time series
3. **Post-processing**: Forecasts are converted back to `TimeSeriesDataFrame` format with mean and quantile columns

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract.py:430-500]()

## Available Deep Learning Models

### DeepARModel

DeepAR is an autoregressive recurrent neural network that produces probabilistic forecasts. It uses an encoder-decoder architecture with LSTM cells.

**Key Hyperparameters** [timeseries/src/autogluon/timeseries/models/gluonts/models.py:60-130]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `context_length` | 2 × prediction_length | Number of time steps the model sees before forecasting |
| `num_layers` | 2 | Number of RNN layers |
| `hidden_size` | 40 | Dimensionality of hidden state |
| `dropout_rate` | 0.1 | Dropout probability |
| `num_feat_dynamic_real` | Auto | Number of real-valued known covariates |
| `num_feat_static_cat` | Auto | Number of categorical static features |
| `num_feat_static_real` | Auto | Number of real-valued static features |
| `embedding_dimension` | Auto | Dimension of embeddings for categorical features |
| `lags_seq` | Auto | Lag indices to use as features |

**GluonTS Estimator**: `gluonts.torch.model.deepar.DeepAREstimator`

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/models.py:55-140]()

### SimpleFeedForwardModel

A simple multi-layer perceptron (MLP) that predicts all future time steps simultaneously. Useful as a baseline model.

**Key Hyperparameters** [timeseries/src/autogluon/timeseries/models/gluonts/models.py:145-200]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `context_length` | 2 × prediction_length | Input window size |
| `num_hidden_dimensions` | [40, 40] | Hidden layer dimensions |

**GluonTS Estimator**: `gluonts.torch.model.simple_feedforward.SimpleFeedForwardEstimator`

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/models.py:142-205]()

### TemporalFusionTransformerModel

Temporal Fusion Transformer (TFT) is a multi-horizon forecasting model that uses self-attention mechanisms and supports static covariates, known future inputs, and observed historical inputs.

**Key Hyperparameters** [timeseries/src/autogluon/timeseries/models/gluonts/models.py:210-280]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `context_length` | 2 × prediction_length | Length of input sequence |
| `hidden_dim` | 32 | Hidden dimension throughout the model |
| `num_heads` | 4 | Number of attention heads |
| `variable_dim` | 32 | Dimension for variable embeddings |

**GluonTS Estimator**: `gluonts.torch.model.tft.TemporalFusionTransformerEstimator`

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/models.py:207-285]()

### DLinearModel

DLinear decomposes time series into trend and seasonal components using simple moving averages, then applies separate linear layers to each component.

**Key Hyperparameters** [timeseries/src/autogluon/timeseries/models/gluonts/models.py:290-340]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `context_length` | 2 × prediction_length | Input sequence length |
| `kernel_size` | 25 | Kernel size for moving average decomposition |

**GluonTS Estimator**: `gluonts.torch.model.d_linear.DLinearEstimator`

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/models.py:287-345]()

### PatchTSTModel

PatchTST applies the Transformer architecture to patched time series. The input sequence is divided into non-overlapping patches, each treated as a token.

**Key Hyperparameters** [timeseries/src/autogluon/timeseries/models/gluonts/models.py:350-420]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `context_length` | 10 × prediction_length | Input context window |
| `patch_len` | 16 | Length of each patch |
| `stride` | 8 | Stride between patches |
| `d_model` | 32 | Dimension of the model |
| `num_heads` | 4 | Number of attention heads |
| `num_layers` | 3 | Number of encoder layers |

**GluonTS Estimator**: `gluonts.torch.model.patch_tst.PatchTSTEstimator`

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/models.py:347-425]()

### TiDEModel

TiDE (Time series Dense Encoder) is a multi-layer perceptron architecture designed for multi-horizon forecasting with efficient parameter usage.

**Key Hyperparameters** [timeseries/src/autogluon/timeseries/models/gluonts/models.py:430-490]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `context_length` | 2 × prediction_length | Historical context length |
| `num_layers` | 2 | Number of dense layers in encoder/decoder |
| `hidden_dims` | [256] | Hidden dimensions for dense layers |
| `decoder_output_dim` | 8 | Output dimension of decoder |

**GluonTS Estimator**: `gluonts.torch.model.tide.TiDEEstimator`

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/models.py:427-495]()

### WaveNetModel

WaveNet uses dilated causal convolutions to capture long-range dependencies. Originally designed for audio generation, it's adapted for time series forecasting.

**Key Hyperparameters** [timeseries/src/autogluon/timeseries/models/gluonts/models.py:499-566]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `context_length` | 2 × prediction_length | Receptive field |
| `num_layers` | 2 | Number of WaveNet layers |
| `num_stacks` | 30 | Number of dilated convolution stacks |
| `num_cells` | 40 | Number of cells per layer |

**GluonTS Estimator**: `gluonts.torch.model.wavenet.WaveNetEstimator`

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/models.py:499-566]()

### NPTSModel

The Non-Parametric Time Series (NPTS) forecaster is a local model particularly well-suited for sparse or intermittent time series with many zero values. Unlike GluonTS deep learning models, NPTS is trained independently for each time series in parallel.

**Architecture**: NPTS uses a kernel-based approach where predictions are weighted averages of similar historical patterns. The model can use either exponential or uniform kernels and supports seasonal variants.

**Key Hyperparameters** [timeseries/src/autogluon/timeseries/models/local/npts.py:9-97]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `kernel_type` | "exponential" | Kernel used by the model: "exponential" or "uniform" |
| `exp_kernel_weights` | 1.0 | Scaling factor for exponential kernel |
| `use_seasonal_model` | True | Whether to use seasonal variant |
| `num_samples` | 100 | Number of forecast samples to generate |
| `num_default_time_features` | 1 | Number of time features for seasonal model |
| `n_jobs` | Auto | Number of CPU cores for parallel prediction |
| `max_ts_length` | 2500 | Maximum time series length to use for training |

**Underlying Library**: Uses `gluonts.model.npts.NPTSPredictor` [npts.py:60-61]()

**Prediction Process** [timeseries/src/autogluon/timeseries/models/local/npts.py:55-97]():
1. Time features are generated using `get_time_features_for_frequency()` [npts.py:76-79]()
2. For each time series, `NPTSPredictor.forecast()` generates samples [npts.py:80-81]()
3. Quantiles are computed from the samples to produce probabilistic forecasts [npts.py:87-91]()
4. Predictions run in parallel across time series using joblib (inherited from `AbstractLocalModel`)

**Use Cases**:
- Intermittent demand forecasting
- Sparse time series with many zeros
- Retail/inventory forecasting with irregular patterns

Sources: [timeseries/src/autogluon/timeseries/models/local/npts.py:9-97](), [timeseries/src/autogluon/timeseries/models/local/abstract_local_model.py:22-260](), [docs/tutorials/timeseries/forecasting-model-zoo.md:151-154]()

## Training Configuration and Callbacks

### Hyperparameter Management

All GluonTS models share common hyperparameters that control training behavior:

**Hyperparameter Resolution Flow**

```mermaid
graph LR
    UserHyperparameters["User Hyperparameters<br/>(model.__init__)"]
    
    DefaultHyperparameters["_get_default_hyperparameters()<br/>(gluonts/models.py)<br/>Returns model-specific defaults"]
    
    GetHyperparameters["get_hyperparameters()<br/>(abstract_timeseries_model.py:253-255)<br/>Merges defaults + user params"]
    
    EstimatorArgs["_get_estimator_init_args()<br/>(abstract_gluonts.py:104-200)<br/>• Validates parameters<br/>• Adds freq, prediction_length<br/>• Handles disable_* flags"]
    
    GluonTSEstimator["GluonTS Estimator<br/>(e.g., DeepAREstimator)"]
    
    UserHyperparameters --> GetHyperparameters
    DefaultHyperparameters --> GetHyperparameters
    GetHyperparameters --> EstimatorArgs
    EstimatorArgs --> GluonTSEstimator
```

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:104-200](), [timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py:250-255](), [timeseries/src/autogluon/timeseries/models/gluonts/models.py:60-566]()

**Key Common Hyperparameters**:

| Parameter | Default | Description | Location |
|-----------|---------|-------------|----------|
| `max_epochs` | 100 | Maximum training epochs | [abstract_gluonts.py:121]() |
| `num_batches_per_epoch` | 50 | Batches per epoch (limits epoch length) | [abstract_gluonts.py:122]() |
| `learning_rate` | 1e-3 | Initial learning rate | [abstract_gluonts.py:123]() |
| `batch_size` | 64 | Training batch size | [abstract_gluonts.py:124]() |
| `context_length` | Model-specific | Historical window for predictions | Model-specific defaults |
| `scaling` | "mean" | Feature scaling: "mean", "std", or None | [abstract_gluonts.py:125]() |
| `use_fallback_model` | True | Use SeasonalNaive if training fails | [abstract_gluonts.py:126]() |
| `disable_static_features` | False | Ignore static features even if present | [abstract_gluonts.py:127]() |
| `disable_known_covariates` | False | Ignore known covariates even if present | [abstract_gluonts.py:128]() |
| `predict_batch_size` | None | Batch size during prediction (None = use training batch_size) | [abstract_gluonts.py:129]() |
| `early_stopping_patience` | None | Epochs to wait for improvement before stopping | [abstract_gluonts.py:348-370]() |

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:117-130](), [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:348-370]()

### PyTorch Lightning Callbacks

The training process uses several PyTorch Lightning callbacks created in `_get_callbacks()` [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:335-380]():

**Callback Configuration**

```mermaid
graph TB
    GetCallbacks["_get_callbacks()<br/>(abstract_gluonts.py:335-380)"]
    
    EarlyStopping["EarlyStopping<br/>• monitor='train_loss'<br/>• patience from hyperparameters<br/>• mode='min'<br/>• check_on_train_epoch_end=True"]
    
    RichProgressBar["RichProgressBar<br/>• Detailed training progress<br/>• Loss metrics display"]
    
    LearningRateMonitor["LearningRateMonitor<br/>• logging_interval='step'<br/>• Tracks LR changes"]
    
    CustomCallbacks["Custom User Callbacks<br/>Via trainer_kwargs['callbacks']"]
    
    GetCallbacks --> EarlyStopping
    GetCallbacks --> RichProgressBar
    GetCallbacks --> LearningRateMonitor
    GetCallbacks --> CustomCallbacks
```

**Callback Details**:

1. **EarlyStopping** [abstract_gluonts.py:348-370](): Monitors `train_loss` and stops training if it doesn't improve for a configurable number of epochs. Patience is set via `early_stopping_patience` hyperparameter (default: None, meaning disabled). When patience is None, no early stopping is applied [test_gluonts.py:293-302]().

2. **RichProgressBar** [abstract_gluonts.py:372](): Provides detailed training progress updates with loss metrics and training speed information.

3. **LearningRateMonitor** [abstract_gluonts.py:373-374](): Logs learning rate changes during training at each optimization step.

4. **Custom Callbacks** [abstract_gluonts.py:376-377](): Users can provide additional callbacks via `trainer_kwargs={"callbacks": [...]}`  [test_gluonts.py:267-276]().

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:335-380](), [timeseries/tests/unittests/models/test_gluonts.py:267-302]()

### GPU and Device Management

GPU utilization is automatically configured in `_get_estimator_trainer_kwargs()` [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:286-333]():

**Device Selection Logic** [abstract_gluonts.py:297-310]():

```python
# Simplified logic from _get_estimator_trainer_kwargs
if num_gpus is None or num_gpus == 0:
    devices = "auto"
    accelerator = "cpu"
else:
    devices = num_gpus
    accelerator = "gpu"
```

**Trainer Configuration**:

| Parameter | Value | Source |
|-----------|-------|--------|
| `accelerator` | "cpu" or "gpu" | Based on `num_gpus` parameter [abstract_gluonts.py:297-310]() |
| `devices` | "auto" or int | Number of GPUs/CPUs to use |
| `precision` | "32" or "16-mixed" | From hyperparameters (default: "32") [abstract_gluonts.py:292]() |
| `max_epochs` | From hyperparameters | Default: 100 [abstract_gluonts.py:288]() |
| `enable_model_summary` | False | Disable default summary [abstract_gluonts.py:317]() |
| `logger` | False | Disable default logger [abstract_gluonts.py:318]() |

After training, the model is loaded to the appropriate device during prediction [abstract_gluonts.py:441-449]().

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:286-333](), [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:441-449]()

## Feature Support Matrix

**Static Features and Covariates Support**

```mermaid
graph TB
    subgraph "Feature Types"
        StaticCat["Static Categorical<br/>(feat_static_cat)<br/>• Item metadata<br/>• Non-temporal"]
        StaticReal["Static Real<br/>(feat_static_real)<br/>• Continuous metadata<br/>• Non-temporal"]
        KnownCov["Known Covariates<br/>(feat_dynamic_real)<br/>• Known future values<br/>• Temporal"]
        PastCov["Past Covariates<br/>(Not Supported)<br/>• Historical values only"]
    end
    
    subgraph "Model Support"
        DeepAR["DeepAR<br/>✓ Static Cat<br/>✓ Static Real<br/>✓ Known Cov"]
        TFT["TFT<br/>✓ Static Cat<br/>✓ Static Real<br/>✓ Known Cov"]
        Others["Other Models<br/>✓ Static Cat<br/>✓ Static Real<br/>✓ Known Cov"]
    end
    
    StaticCat --> DeepAR
    StaticReal --> DeepAR
    KnownCov --> DeepAR
    
    StaticCat --> TFT
    StaticReal --> TFT
    KnownCov --> TFT
    
    StaticCat --> Others
    StaticReal --> Others
    KnownCov --> Others
```

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract.py:60-95]()

### Static Features

Static features are time-invariant attributes of each time series (e.g., product category, store location). GluonTS models support both categorical and real-valued static features.

**Processing** [timeseries/src/autogluon/timeseries/models/gluonts/dataset.py:60-150]():
- Categorical features are extracted from `data.static_features` with dtype `object`, `str`, or `category`
- Real-valued features have dtype `int` or `float`
- Features are encoded as `feat_static_cat` (int64) and `feat_static_real` (float32) arrays
- Cardinality of categorical features is automatically computed

### Known Covariates

Known covariates (also called "future covariates") are time-varying features whose values are known in advance for the forecast horizon (e.g., holidays, promotions, planned events).

**Processing** [timeseries/src/autogluon/timeseries/models/gluonts/dataset.py:150-200]():
- Known covariates are columns in `TimeSeriesDataFrame` listed in `covariate_metadata.known_covariates`
- At prediction time, future values must be provided via `known_covariates` argument
- Real-valued covariates are passed as `feat_dynamic_real` to GluonTS
- Categorical known covariates are not currently supported by GluonTS models

### Past Covariates

Past covariates (covariates only known historically, not in the future) are **not supported** by GluonTS models. The `_supports_past_covariates` flag is set to `False` for `AbstractGluonTSModel`.

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract.py:85-90](), [timeseries/src/autogluon/timeseries/models/gluonts/dataset.py:1-250]()

## Context Length and Receptive Field

The `context_length` hyperparameter determines how many historical time steps the model uses to make predictions. This is critical for model performance.

**Context Length Selection** [timeseries/src/autogluon/timeseries/models/gluonts/abstract.py:160-190]():

```mermaid
graph LR
    UserSpecified["User Specifies<br/>context_length?"]
    
    DefaultFormula["Use Default Formula<br/>(model-specific)<br/>• DeepAR: 2 × prediction_length<br/>• PatchTST: 10 × prediction_length<br/>• Others: 2 × prediction_length"]
    
    Validation["Validate Against<br/>Training Data Length<br/>• Must fit in shortest series<br/>• Warning if too long"]
    
    FinalValue["Final context_length<br/>Passed to GluonTS Estimator"]
    
    UserSpecified -->|No| DefaultFormula
    UserSpecified -->|Yes| Validation
    DefaultFormula --> Validation
    Validation --> FinalValue
```

**Important Considerations**:
- Longer context can capture more patterns but increases memory usage and training time
- Context length must be shorter than the shortest time series in training data
- Some models (e.g., PatchTST) use longer default contexts for better performance

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract.py:165-195](), [timeseries/tests/unittests/models/test_gluonts.py:29-44]()

## Model Persistence and Loading

GluonTS models are serialized and loaded using a two-step process:

**Serialization Flow**

```mermaid
graph TB
    SaveCall["AbstractGluonTSModel.save()<br/>(abstract_gluonts.py:573-587)"]
    
    SerializeGTS["gts_predictor.serialize()<br/>(abstract_gluonts.py:577-580)<br/>• Saves to gluonts/predictor/<br/>• PyTorch state dict<br/>• Model configuration JSON"]
    
    SaveBaseModel["super().save()<br/>(abstract_timeseries_model.py:192-210)<br/>• Pickles model object<br/>• Saves to model.pkl"]
    
    LoadCall["AbstractGluonTSModel.load()<br/>(abstract_gluonts.py:589-608)"]
    
    LoadBaseModel["super().load()<br/>(abstract_timeseries_model.py:213-220)<br/>• Unpickles model.pkl<br/>• Restores attributes"]
    
    DeserializeGTS["Predictor.deserialize()<br/>(abstract_gluonts.py:598-606)<br/>• Loads PyTorch model<br/>• Restores configuration"]
    
    MoveToDevice["model.to(device)<br/>(abstract_gluonts.py:603)<br/>• Moves to CPU/GPU"]
    
    SaveCall --> SerializeGTS
    SaveCall --> SaveBaseModel
    
    LoadCall --> LoadBaseModel
    LoadCall --> DeserializeGTS
    DeserializeGTS --> MoveToDevice
```

**Save Process** [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:573-587]():
1. If `gts_predictor` exists, serialize it to `{path}/gluonts/predictor/` using GluonTS's built-in serialization
2. Call parent class `save()` to pickle the model object to `{path}/model.pkl`

**Load Process** [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:589-608]():
1. Call parent class `load()` to unpickle the model object from `{path}/model.pkl`
2. If `gts_predictor` was serialized, deserialize it from `{path}/gluonts/predictor/` using `Predictor.deserialize()`
3. Move the loaded predictor to the appropriate device (CPU or GPU) based on availability [abstract_gluonts.py:603]()

**Device Management on Load**: The `_get_device()` method [abstract_gluonts.py:591-596]() checks for GPU availability and returns "cuda" if GPUs are available, otherwise "cpu".

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:573-608](), [timeseries/src/autogluon/timeseries/models/abstract/abstract_timeseries_model.py:192-220](), [timeseries/tests/unittests/models/test_gluonts.py:75-89]()

## Hyperparameter Tuning

GluonTS models support hyperparameter optimization (HPO) through AutoGluon's core HPO infrastructure.

**HPO Backend Selection** [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:92-94]():

```python
def _get_hpo_backend(self) -> str:
    return RAY_BACKEND
```

GluonTS models use the Ray Tune backend (`RAY_BACKEND` from [core/hpo/constants.py]()), which supports:
- **Random Search**: Via `BasicVariantGenerator` searcher
- **Bayesian Optimization**: Via HyperOpt searcher (requires Ray Tune installation)

**HPO Configuration** [timeseries/tests/unittests/models/test_models.py:190-214]():

```python
from autogluon.common import space

model = DeepARModel(
    hyperparameters={
        "max_epochs": space.Int(1, 3),  # Search space
        "hidden_size": space.Int(20, 100),
        "dropout_rate": space.Categorical(0.1, 0.3),
    }
)

hpo_results, _ = model.hyperparameter_tune(
    hyperparameter_tune_kwargs={
        "num_trials": 2,
        "scheduler": "local",  # or "FIFO" for Ray
        "searcher": "random",  # or "bayes" for HyperOpt
    },
    train_data=train_data,
    val_data=val_data,
)
```

**Searcher Selection** [timeseries/tests/unittests/models/test_models.py:216-255]():
- `"random"`: Uses Ray's `BasicVariantGenerator` for random search
- `"bayes"`: Uses Ray's `HyperOptSearch` for Bayesian optimization via HyperOpt

The HPO system evaluates each hyperparameter configuration by training a model and computing validation score. Results are returned as a dictionary mapping trial IDs to results including hyperparameters and scores.

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:92-94](), [timeseries/tests/unittests/models/test_models.py:186-255]()

## Error Handling and Fallback Models

When training fails (e.g., due to insufficient data, numerical instability), GluonTS models can automatically fall back to a simpler baseline model.

**Fallback Logic** [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:384-407]():

```mermaid
graph TB
    TrainModel["Estimator.train()<br/>(abstract_gluonts.py:382-383)"]
    
    CheckPredictor{"gts_predictor<br/>is not None?"}
    
    UseFallback{"use_fallback_model<br/>== True?"}
    
    CreateFallback["Create SeasonalNaiveModel<br/>(abstract_gluonts.py:391-396)<br/>• Uses same prediction_length<br/>• Uses same quantile_levels"]
    
    TrainFallback["fallback_model.fit(train_data)<br/>(abstract_gluonts.py:397)"]
    
    WrapInFallback["Wrap as FallbackGluonTSPredictor<br/>(abstract_gluonts.py:398-403)<br/>• Emulates GluonTS Predictor API"]
    
    RaiseError["Raise RuntimeError<br/>'Model training failed'"]
    
    Success["Use trained gts_predictor"]
    
    TrainModel --> CheckPredictor
    CheckPredictor -->|Yes| Success
    CheckPredictor -->|No| UseFallback
    UseFallback -->|Yes| CreateFallback
    UseFallback -->|No| RaiseError
    CreateFallback --> TrainFallback
    TrainFallback --> WrapInFallback
```

**Fallback Details**:

1. **Trigger** [abstract_gluonts.py:386-387](): If `gts_predictor` is None after `estimator.train()`, fallback is activated

2. **Fallback Model** [abstract_gluonts.py:391-396](): `SeasonalNaiveModel` is created with the same `prediction_length`, `quantile_levels`, and `freq` as the original model

3. **Wrapper** [abstract_gluonts.py:398-403](): The trained `SeasonalNaiveModel` is wrapped in `FallbackGluonTSPredictor` to provide the same interface as a GluonTS predictor

4. **User Control** [abstract_gluonts.py:388](): The `use_fallback_model` hyperparameter (default `True`) controls whether fallback is enabled. If disabled, a `RuntimeError` is raised when training fails.

5. **Logging** [abstract_gluonts.py:389-390](): A warning is logged when the fallback model is used: `"Model {model_name} training failed. Using SeasonalNaive as fallback model."`

Sources: [timeseries/src/autogluon/timeseries/models/gluonts/abstract_gluonts.py:384-407]()

## Integration with TimeSeriesPredictor

GluonTS models integrate seamlessly with `TimeSeriesPredictor` through the model registry [timeseries/src/autogluon/timeseries/models/registry.py:1-100]():

1. **Registration**: Each model is automatically registered via the `ModelRegistry` metaclass.

2. **Selection**: Models are selected based on the `hyperparameters` argument to `predictor.fit()`.

3. **Multi-Window Backtesting**: GluonTS models can be wrapped in `MultiWindowBacktestingModel` for robust validation.

4. **Ensembling**: Predictions from multiple GluonTS models can be combined using weighted ensembles.

**Example Usage**:
```python
predictor = TimeSeriesPredictor(prediction_length=24)
predictor.fit(
    train_data,
    hyperparameters={
        "DeepAR": {"max_epochs": 50},
        "TemporalFusionTransformer": {"hidden_dim": 64},
    }
)
```

Sources: [timeseries/src/autogluon/timeseries/predictor.py:436-553](), [timeseries/tests/unittests/test_predictor.py:52-80]()

---

# Page: Chronos Foundation Models

# Chronos Foundation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [timeseries/src/autogluon/timeseries/models/chronos/__init__.py](timeseries/src/autogluon/timeseries/models/chronos/__init__.py)
- [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py](timeseries/src/autogluon/timeseries/models/chronos/chronos2.py)
- [timeseries/src/autogluon/timeseries/models/chronos/model.py](timeseries/src/autogluon/timeseries/models/chronos/model.py)
- [timeseries/src/autogluon/timeseries/models/chronos/utils.py](timeseries/src/autogluon/timeseries/models/chronos/utils.py)
- [timeseries/tests/conftest.py](timeseries/tests/conftest.py)
- [timeseries/tests/smoketests/test_all_models.py](timeseries/tests/smoketests/test_all_models.py)
- [timeseries/tests/unittests/models/chronos/test_chronos2.py](timeseries/tests/unittests/models/chronos/test_chronos2.py)
- [timeseries/tests/unittests/models/chronos/test_model.py](timeseries/tests/unittests/models/chronos/test_model.py)
- [timeseries/tests/unittests/models/chronos/test_utils.py](timeseries/tests/unittests/models/chronos/test_utils.py)
- [timeseries/tests/unittests/models/common.py](timeseries/tests/unittests/models/common.py)
- [timeseries/tests/unittests/models/conftest.py](timeseries/tests/unittests/models/conftest.py)

</details>



This document covers the Chronos family of pretrained time series forecasting foundation models in AutoGluon-TimeSeries. These models provide strong zero-shot forecasting capabilities and can be fine-tuned for task-specific improvements. For general time series model architecture, see [4](#4). For other deep learning models, see [4.5](#4.5).

## Overview

AutoGluon-TimeSeries integrates three variants of Chronos foundation models:

- **Chronos (Original)**: T5-based models using tokenization and binning, available in sizes from tiny (8M) to large (710M) parameters
- **Chronos-Bolt**: Fast inference variants using patching instead of tokenization, optimized for CPU execution
- **Chronos-2**: Advanced universal forecasting model with native covariate support and cross-learning capabilities

All variants are implemented as subclasses of `AbstractTimeSeriesModel` and can be loaded from Hugging Face Hub. They support both zero-shot inference and fine-tuning with LoRA (Low-Rank Adaptation).

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/model.py:84-119](), [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:15-32]()

## Model Class Hierarchy

```mermaid
classDiagram
    class AbstractTimeSeriesModel {
        +fit(train_data, val_data)
        +predict(data, known_covariates)
        +save()
        +load()
    }
    
    class ChronosModel {
        +model_path: str
        +batch_size: int
        +num_samples: int
        +context_length: int
        +fine_tune: bool
        +_model_pipeline: BaseChronosPipeline
        +load_model_pipeline()
        +persist()
        -_fit()
        -_predict()
    }
    
    class Chronos2Model {
        +model_path: str
        +batch_size: int
        +cross_learning: bool
        +context_length: int
        +fine_tune: bool
        +_model_pipeline: Chronos2Pipeline
        +_is_fine_tuned: bool
        +disable_known_covariates: bool
        +disable_past_covariates: bool
        -_fine_tune()
        -_remove_disabled_covariates()
    }
    
    AbstractTimeSeriesModel <|-- ChronosModel
    AbstractTimeSeriesModel <|-- Chronos2Model
    
    note for ChronosModel "Supports Chronos and Chronos-Bolt variants\nZero-shot and fine-tuning with LoRA\nLoaded from: autogluon/chronos-t5-* or chronos-bolt-*"
    note for Chronos2Model "Universal forecasting with covariates\nCross-learning mode for joint predictions\nLoaded from: autogluon/chronos-2"
```

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/model.py:84-254](), [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:15-111]()

## ChronosModel Implementation

### Model Variants and Configuration

`ChronosModel` provides access to two architectural families through the `model_path` hyperparameter:

| Model Family | Architecture | Inference Device | Default Batch Size | Aliases |
|--------------|--------------|------------------|-------------------|---------|
| chronos-t5-tiny | T5 tokenization | CPU/GPU | 16 | "tiny" |
| chronos-t5-mini | T5 tokenization | CPU/GPU | 16 | "mini" |
| chronos-t5-small | T5 tokenization | GPU required | 16 | "small" |
| chronos-t5-base | T5 tokenization | GPU required | 16 | "base" |
| chronos-t5-large | T5 tokenization | GPU required | 8 | "large" |
| chronos-bolt-mini | Patching | CPU/GPU | 256 | "bolt_mini" |
| chronos-bolt-small | Patching | CPU/GPU | 256 | "bolt_small" |
| chronos-bolt-base | Patching | CPU/GPU | 256 | "bolt_base" |

The `MODEL_CONFIGS` dictionary at [timeseries/src/autogluon/timeseries/models/chronos/model.py:27-68]() defines model-specific defaults including GPU requirements (`num_gpus`), data types (`default_torch_dtype`), and batch sizes. Model aliases are resolved via `MODEL_ALIASES` at [timeseries/src/autogluon/timeseries/models/chronos/model.py:71-81]().

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/model.py:27-81]()

### Hyperparameters

Core hyperparameters are defined in `_get_default_hyperparameters()` at [timeseries/src/autogluon/timeseries/models/chronos/model.py:351-368]():

```python
{
    "batch_size": self.default_batch_size,
    "num_samples": 20,  # Only for original Chronos
    "device": None,  # Auto-detect GPU
    "torch_dtype": "auto",  # bfloat16 for larger models
    "context_length": None,  # Auto-infer from data, capped at 2048
    "data_loader_num_workers": 0,
    "fine_tune": False,
    "fine_tune_lr": 1e-5,
    "fine_tune_steps": 1000,
    "fine_tune_batch_size": 32,
    "eval_during_fine_tune": False,
    "fine_tune_eval_max_items": 256,
    "fine_tune_shuffle_buffer_size": 10000,
    "revision": None  # Model revision from Hugging Face
}
```

The `context_length` parameter controls how much historical data is used for prediction. When `None`, it is automatically set to the minimum of the longest time series in the dataset and `maximum_context_length=2048` at [timeseries/src/autogluon/timeseries/models/chronos/model.py:645-650]().

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/model.py:351-368](), [timeseries/src/autogluon/timeseries/models/chronos/model.py:645-650]()

## Data Processing Pipeline

### Inference Data Flow

```mermaid
graph TB
    TimeSeriesDataFrame["TimeSeriesDataFrame"]
    ChronosInferenceDataset["ChronosInferenceDataset<br/>Convert to numpy arrays<br/>Store indptr for item boundaries"]
    ChronosInferenceDataLoader["ChronosInferenceDataLoader<br/>Batch data<br/>Apply timeout callback"]
    ModelPipeline["BaseChronosPipeline.predict_quantiles()"]
    Output["TimeSeriesDataFrame<br/>mean + quantiles"]
    
    TimeSeriesDataFrame -->|"_get_inference_data_loader()"| ChronosInferenceDataset
    ChronosInferenceDataset -->|"DataLoader with batch_size"| ChronosInferenceDataLoader
    ChronosInferenceDataLoader -->|"Batched tensors"| ModelPipeline
    ModelPipeline -->|"Quantiles, means"| Output
    
    note1["Context length determined at inference time<br/>Capped at maximum_context_length=2048"]
    note2["Left-padding with NaN for short series"]
    note3["Time limit enforced via timeout_callback"]
    
    TimeSeriesDataFrame -.->|"_get_context_length()"| note1
    ChronosInferenceDataset -.-> note2
    ChronosInferenceDataLoader -.-> note3
```

The inference pipeline is implemented in `_predict()` at [timeseries/src/autogluon/timeseries/models/chronos/model.py:652-730](). Key components:

1. **ChronosInferenceDataset** ([timeseries/src/autogluon/timeseries/models/chronos/utils.py:222-254]()): Converts `TimeSeriesDataFrame` to numpy arrays with efficient indexing via `indptr` pointers
2. **ChronosInferenceDataLoader** ([timeseries/src/autogluon/timeseries/models/chronos/utils.py:256-265]()): Custom DataLoader supporting `after_batch` callbacks for time limit enforcement
3. **Context length inference**: Automatically determined from data at [timeseries/src/autogluon/timeseries/models/chronos/model.py:645-650]()

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/model.py:621-730](), [timeseries/src/autogluon/timeseries/models/chronos/utils.py:222-265]()

### Fine-Tuning Data Flow

```mermaid
graph TB
    TimeSeriesDataFrame["TimeSeriesDataFrame<br/>train_data, val_data"]
    SimpleGluonTSDataset["SimpleGluonTSDataset<br/>Convert to GluonTS format"]
    InstanceSplitter["InstanceSplitter<br/>Create context/target pairs"]
    Format{"Tokenizer<br/>present?"}
    ChronosFormat["to_chronos_format()<br/>HF format: input_ids,<br/>attention_mask, labels"]
    ChronosBoltFormat["to_chronos_bolt_format()<br/>Bolt format: context, target"]
    Shuffle["PseudoShuffledIterableDataset<br/>Shuffle with buffer"]
    Trainer["transformers.Trainer<br/>Fine-tune with callbacks"]
    
    TimeSeriesDataFrame --> SimpleGluonTSDataset
    SimpleGluonTSDataset --> InstanceSplitter
    InstanceSplitter --> Format
    Format -->|"Yes"| ChronosFormat
    Format -->|"No"| ChronosBoltFormat
    ChronosFormat --> Shuffle
    ChronosBoltFormat --> Shuffle
    Shuffle --> Trainer
    
    note1["Training mode: Random slices<br/>Validation mode: Last slice"]
    note2["Buffer size: fine_tune_shuffle_buffer_size"]
    note3["Callbacks: TimeLimitCallback,<br/>LoggerCallback, EvaluateAndSaveFinalStepCallback"]
    
    InstanceSplitter -.-> note1
    Shuffle -.-> note2
    Trainer -.-> note3
```

Fine-tuning data processing is handled by `ChronosFineTuningDataset` at [timeseries/src/autogluon/timeseries/models/chronos/utils.py:60-209](). The dataset:

1. Converts `TimeSeriesDataFrame` to `SimpleGluonTSDataset` format
2. Applies `InstanceSplitter` to create context/target pairs using GluonTS transforms
3. Formats data based on model type:
   - **Original Chronos**: Uses `to_chronos_format()` with tokenizer at [timeseries/src/autogluon/timeseries/models/chronos/utils.py:139-164]()
   - **Chronos-Bolt**: Uses `to_chronos_bolt_format()` at [timeseries/src/autogluon/timeseries/models/chronos/utils.py:166-183]()
4. Optionally applies pseudo-shuffling with buffer at [timeseries/src/autogluon/timeseries/models/chronos/utils.py:197-208]()

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/utils.py:60-209](), [timeseries/src/autogluon/timeseries/models/chronos/model.py:443-620]()

## Fine-Tuning with LoRA

### Fine-Tuning Configuration

Fine-tuning is enabled by setting `fine_tune=True` and is implemented in `_fit()` at [timeseries/src/autogluon/timeseries/models/chronos/model.py:443-620](). The process:

1. **Model Pipeline Loading**: `load_model_pipeline()` loads the pretrained model via `BaseChronosPipeline.from_pretrained()` at [timeseries/src/autogluon/timeseries/models/chronos/model.py:305-327]()
2. **Prediction Length Adjustment**:
   - Original Chronos: Updates `model.config.prediction_length` at [timeseries/src/autogluon/timeseries/models/chronos/model.py:501-504]()
   - Chronos-Bolt: Capped at model's maximum prediction length at [timeseries/src/autogluon/timeseries/models/chronos/model.py:511-517]()
3. **Quantile Configuration**: For Chronos-Bolt, custom quantiles are applied via `update_output_quantiles()` at [timeseries/src/autogluon/timeseries/models/chronos/utils.py:319-369]()
4. **Training Arguments**: Built in `_get_fine_tune_trainer_kwargs()` at [timeseries/src/autogluon/timeseries/models/chronos/model.py:392-422]()

### Trainer Setup

```mermaid
graph LR
    ModelPipeline["model_pipeline.inner_model"]
    TrainingArgs["TrainingArguments<br/>lr, steps, batch_size,<br/>eval_strategy, etc."]
    Datasets["ChronosFineTuningDataset<br/>train + validation"]
    Callbacks["Callbacks<br/>TimeLimitCallback<br/>EvaluateAndSaveFinalStepCallback<br/>LoggerCallback"]
    Trainer["transformers.Trainer"]
    FineTunedModel["Fine-tuned checkpoint<br/>saved to path/fine-tuned-ckpt"]
    
    ModelPipeline --> Trainer
    TrainingArgs --> Trainer
    Datasets --> Trainer
    Callbacks --> Trainer
    Trainer -->|"trainer.train()"| FineTunedModel
    
    note1["Uses adamw_torch_fused optimizer<br/>Linear LR schedule<br/>TF32 enabled on A100+ GPUs"]
    note2["Evaluation only if eval_during_fine_tune=True<br/>Best checkpoint selected by eval_loss"]
    
    TrainingArgs -.-> note1
    Callbacks -.-> note2
```

Key training arguments set at [timeseries/src/autogluon/timeseries/models/chronos/model.py:394-420]():

- `learning_rate`: Default 1e-5 (lower for original Chronos: 1e-4 recommended)
- `max_steps`: Controlled by `fine_tune_steps` hyperparameter
- `optim`: "adamw_torch_fused" for efficiency
- `eval_strategy`: "steps" if `eval_during_fine_tune=True`, else "no"
- `save_strategy`: Aligned with evaluation strategy
- `load_best_model_at_end`: True if evaluation enabled

After training, the fine-tuned model is saved to `path/fine-tuned-ckpt` at [timeseries/src/autogluon/timeseries/models/chronos/model.py:613-619](). On subsequent load via `ChronosModel.load()`, the checkpoint path is automatically detected at [timeseries/src/autogluon/timeseries/models/chronos/model.py:248-251]().

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/model.py:392-620]()

### Callbacks for Training Control

Three custom callbacks manage training behavior:

1. **TimeLimitCallback** ([timeseries/src/autogluon/timeseries/models/chronos/utils.py:277-298]()): Stops training when `time_limit` exceeded
2. **EvaluateAndSaveFinalStepCallback** ([timeseries/src/autogluon/timeseries/models/chronos/utils.py:267-274]()): Forces evaluation and checkpoint save at final step
3. **LoggerCallback** ([timeseries/src/autogluon/timeseries/models/chronos/utils.py:300-305]()): Routes transformers logs through AutoGluon's logger

These are instantiated at [timeseries/src/autogluon/timeseries/models/chronos/model.py:563-609]() based on hyperparameters.

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/utils.py:267-305](), [timeseries/src/autogluon/timeseries/models/chronos/model.py:563-609]()

## Chronos2Model Implementation

### Architecture and Capabilities

`Chronos2Model` represents the latest generation of Chronos models with several key advances:

1. **Native Covariate Support**: Handles both past-only and known-future covariates without conversion
2. **Cross-Learning Mode**: Joint predictions across time series in a batch for improved accuracy
3. **Universal Forecasting**: Single model handles multiple time series characteristics

The model sets covariate support flags at [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:89-90]():

```python
_supports_known_covariates = True
_supports_past_covariates = True
```

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:15-83]()

### Hyperparameters

Default hyperparameters at [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:166-185]():

```python
{
    "model_path": "autogluon/chronos-2",
    "batch_size": 256,
    "device": None,
    "cross_learning": True,  # Enable joint predictions
    "context_length": None,  # Default 8192 if None
    "fine_tune": False,
    "fine_tune_mode": "lora",  # "lora" or "full"
    "fine_tune_lr": 1e-5,
    "fine_tune_steps": 1000,
    "fine_tune_batch_size": 32,
    "fine_tune_context_length": 2048,
    "eval_during_fine_tune": False,
    "fine_tune_eval_max_items": 256,
    "fine_tune_lora_config": None,  # Custom LoRA config
    "revision": None,
    "disable_known_covariates": False,
    "disable_past_covariates": False
}
```

The `cross_learning` flag enables batch-level joint predictions, making results sensitive to `batch_size`.

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:166-185]()

### Covariate Handling

```mermaid
graph TB
    TimeSeriesDataFrame["TimeSeriesDataFrame<br/>with covariates"]
    ContextDF["context_df<br/>Past data with covariates"]
    FutureDF["future_df<br/>Known covariates for prediction"]
    RemoveCovariates["_remove_disabled_covariates()<br/>Filter based on disable flags"]
    Pipeline["Chronos2Pipeline.predict_df()"]
    Predictions["TimeSeriesDataFrame<br/>with mean + quantiles"]
    
    TimeSeriesDataFrame -->|"split by timestep"| ContextDF
    TimeSeriesDataFrame -->|"known_covariates arg"| FutureDF
    ContextDF --> RemoveCovariates
    FutureDF --> RemoveCovariates
    RemoveCovariates -->|"df, future_df"| Pipeline
    Pipeline --> Predictions
    
    note1["disable_past_covariates=True:<br/>Remove past_covariates from df"]
    note2["disable_known_covariates=True:<br/>Remove known_covariates from df<br/>Set future_df=None"]
    note3["Uses covariate_metadata to identify<br/>covariate types"]
    
    RemoveCovariates -.-> note1
    RemoveCovariates -.-> note2
    RemoveCovariates -.-> note3
```

Covariate processing in `_predict()` at [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:226-273]():

1. Context data is prepared from historical observations
2. Future covariates extracted from `known_covariates` argument
3. `_remove_disabled_covariates()` filters based on disable flags at [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:210-224]()
4. Both dataframes passed to `Chronos2Pipeline.predict_df()` at [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:258-269]()

The disable flags allow selective use of covariates for ablation studies or when certain covariate types are not beneficial.

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:210-273]()

### Fine-Tuning with Covariates

Fine-tuning for Chronos-2 is implemented in `_fine_tune()` at [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:299-382](). The process differs from ChronosModel:

1. **Data Conversion**: `convert_df_input_to_list_of_dicts_input()` converts TimeSeriesDataFrame to list of dictionaries
2. **Future Covariates Marker**: For known covariates, empty arrays are added to signal their presence at [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:325-331]():
   ```python
   input_dict["future_covariates"] = {name: np.array([]) for name in known_covariates}
   ```
3. **Pipeline Fit**: Calls `pipeline.fit()` with covariate-aware inputs at [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:365-381]()
4. **LoRA by Default**: Uses `fine_tune_mode="lora"` unless `fine_tune_mode="full"` specified

The fine-tuned checkpoint is saved and the `_is_fine_tuned` flag is set at [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:382](). The `model_path` property automatically returns the checkpoint path when fine-tuned at [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:114-125]().

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:299-382]()

## Model Variants Comparison

| Feature | Chronos (Original) | Chronos-Bolt | Chronos-2 |
|---------|-------------------|--------------|-----------|
| **Architecture** | T5 with tokenization | T5 with patching | Advanced transformer |
| **Model Sizes** | tiny, mini, small, base, large | mini, small, base | N/A (single model) |
| **GPU Requirement** | small/base/large need GPU | CPU/GPU | CPU/GPU |
| **Batch Size** | 8-16 | 256 | 256 |
| **Context Length** | 512 (model config) | 2048 (model config) | 8192 (default) |
| **Inference Speed** | Slower (tokenization) | Fast (patching) | Fast |
| **Past Covariates** | Ignored | Ignored | Native support |
| **Known Covariates** | Ignored | Ignored | Native support |
| **Cross-Learning** | No | No | Yes (optional) |
| **Fine-Tuning** | LoRA | LoRA | LoRA or full |
| **Output** | Samples → quantiles | Direct quantiles | Direct quantiles |
| **Quantile Customization** | Fixed during training | Adjustable via `update_output_quantiles()` | Configurable |
| **Model Path** | `autogluon/chronos-t5-*` | `autogluon/chronos-bolt-*` | `autogluon/chronos-2` |

**Selection Guidelines:**

- **Chronos (Original)**: Best for scenarios requiring extensive sampling, GPU available
- **Chronos-Bolt**: Best for fast CPU inference, production deployments without GPU
- **Chronos-2**: Best when covariates are available, cross-learning beneficial, or universal model needed

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/model.py:27-68](), [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:15-185]()

## Model Persistence and Loading

### Save/Load Mechanism

```mermaid
graph TB
    ModelInMemory["ChronosModel<br/>with _model_pipeline"]
    SaveCall["save()<br/>Clear _model_pipeline<br/>Call super().save()"]
    PickleFile["model.pkl<br/>Serialized model"]
    FineTunedCkpt["fine-tuned-ckpt/<br/>Model weights if fine-tuned"]
    LoadCall["load()<br/>Load from pickle<br/>Check for checkpoint"]
    LoadedModel["Loaded model<br/>_model_pipeline=None"]
    Pipeline["load_model_pipeline()<br/>or persist()"]
    
    ModelInMemory --> SaveCall
    SaveCall --> PickleFile
    SaveCall -.->|"if fine-tuned"| FineTunedCkpt
    PickleFile --> LoadCall
    FineTunedCkpt -.->|"detected at load"| LoadCall
    LoadCall --> LoadedModel
    LoadedModel -->|"on first predict"| Pipeline
    
    note1["_model_pipeline cleared to avoid<br/>pickling large model weights"]
    note2["Pipeline lazy-loaded on first use<br/>Or explicitly via persist()"]
    note3["Fine-tuned path: path/fine-tuned-ckpt<br/>Automatically detected and used"]
    
    SaveCall -.-> note1
    LoadedModel -.-> note2
    LoadCall -.-> note3
```

The save/load pattern at [timeseries/src/autogluon/timeseries/models/chronos/model.py:234-253]():

1. **Save**: Clears `_model_pipeline` before pickle serialization to avoid saving large model weights
2. **Load**: Restores model from pickle, checks for fine-tuned checkpoint directory
3. **Pipeline Reconstruction**: Model pipeline lazy-loaded during first `predict()` call or explicitly via `persist()`

For Chronos2Model, the pattern is similar at [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:127-133](), with `_is_fine_tuned` flag preserved.

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/model.py:234-253](), [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:114-133]()

### Persist for Inference

The `persist()` method at [timeseries/src/autogluon/timeseries/models/chronos/model.py:329-332]() loads the model pipeline into memory:

```python
def persist(self) -> "ChronosModel":
    self.load_model_pipeline()
    return self
```

This is useful when:
- Multiple predictions will be made
- Avoiding repeated model loading overhead
- The model needs to stay in GPU memory

After `persist()`, the `model_pipeline` property returns the loaded pipeline without reloading at [timeseries/src/autogluon/timeseries/models/chronos/model.py:260-265]().

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/model.py:260-332]()

## Advanced Features

### Custom Quantile Configuration

For Chronos-Bolt models, custom quantile levels can be set during fine-tuning. The `update_output_quantiles()` function at [timeseries/src/autogluon/timeseries/models/chronos/utils.py:319-369]() modifies the output layer to support new quantiles by:

1. Creating new output layer with desired quantile count
2. Copying hidden layer weights (shared across quantiles)
3. Copying output weights from closest existing quantiles
4. Updating model configuration

This is automatically triggered when fine-tuning Chronos-Bolt with custom `quantile_levels` at [timeseries/src/autogluon/timeseries/models/chronos/model.py:518-520]().

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/utils.py:319-369](), [timeseries/src/autogluon/timeseries/models/chronos/model.py:518-520]()

### Model Revision Support

Both ChronosModel and Chronos2Model support loading specific model revisions from Hugging Face via the `revision` hyperparameter. This is passed to `from_pretrained()` at:

- ChronosModel: [timeseries/src/autogluon/timeseries/models/chronos/model.py:324]()
- Chronos2Model: [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:284]()

This allows pinning to specific commits or branches for reproducibility.

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/model.py:189-324](), [timeseries/src/autogluon/timeseries/models/chronos/chronos2.py:77-284]()

### Resource Management

ChronosModel provides resource awareness through:

1. **GPU Detection**: `_is_gpu_available()` at [timeseries/src/autogluon/timeseries/models/chronos/model.py:255-258]()
2. **Minimum Resources**: `get_minimum_resources()` at [timeseries/src/autogluon/timeseries/models/chronos/model.py:298-303]() returns required CPUs/GPUs
3. **GPU Requirements**: `min_num_gpus` property at [timeseries/src/autogluon/timeseries/models/chronos/model.py:277-282]() indicates minimum GPU count
4. **Runtime Check**: Raises `RuntimeError` if GPU required but unavailable at [timeseries/src/autogluon/timeseries/models/chronos/model.py:310-315]()

**Sources:** [timeseries/src/autogluon/timeseries/models/chronos/model.py:255-315]()

## Usage Examples

### Zero-Shot Forecasting

```python
from autogluon.timeseries import TimeSeriesPredictor

# Using Chronos-Bolt (fast, CPU-friendly)
predictor = TimeSeriesPredictor(prediction_length=24)
predictor.fit(
    train_data,
    hyperparameters={
        "Chronos": {
            "model_path": "bolt_small",  # or "autogluon/chronos-bolt-small"
            "batch_size": 256,
        }
    }
)
predictions = predictor.predict(test_data)
```

### Fine-Tuning

```python
# Fine-tune Chronos with validation
predictor = TimeSeriesPredictor(prediction_length=24)
predictor.fit(
    train_data,
    hyperparameters={
        "Chronos": {
            "model_path": "autogluon/chronos-bolt-small",
            "fine_tune": True,
            "fine_tune_steps": 1000,
            "fine_tune_lr": 1e-5,
            "eval_during_fine_tune": True,
        }
    }
)
```

### Chronos-2 with Covariates

```python
# Use Chronos-2 with known covariates
predictor = TimeSeriesPredictor(
    prediction_length=24,
    known_covariates_names=["temperature", "holiday"]
)
predictor.fit(
    train_data,
    hyperparameters={
        "Chronos-2": {
            "cross_learning": True,
            "batch_size": 256,
        }
    }
)
predictions = predictor.predict(test_data, known_covariates=future_covariates)
```

**Sources:** [timeseries/tests/unittests/models/chronos/test_model.py:97-104](), [timeseries/tests/smoketests/test_all_models.py:69-74](), [timeseries/tests/unittests/models/chronos/test_chronos2.py:58-82]()

## Testing Infrastructure

The Chronos models have comprehensive test coverage:

- **Unit Tests**: Model-specific functionality at [timeseries/tests/unittests/models/chronos/test_model.py](), [timeseries/tests/unittests/models/chronos/test_chronos2.py]()
- **Utility Tests**: Data processing components at [timeseries/tests/unittests/models/chronos/test_utils.py]()
- **Smoke Tests**: Integration with predictor at [timeseries/tests/smoketests/test_all_models.py:69-74]()
- **Test Fixtures**: Model configurations at [timeseries/tests/unittests/models/conftest.py:74-150]()
- **HF Caching**: Offline testing support at [timeseries/tests/conftest.py:46-61]()

Test fixtures provide both zero-shot and fine-tuning variants for all model types, ensuring consistent behavior across configurations.

**Sources:** [timeseries/tests/unittests/models/chronos/test_model.py](), [timeseries/tests/unittests/models/chronos/test_chronos2.py](), [timeseries/tests/unittests/models/conftest.py:74-168]()

---

# Page: MultiModalPredictor

# MultiModalPredictor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multimodal/src/autogluon/multimodal/constants.py](multimodal/src/autogluon/multimodal/constants.py)
- [multimodal/src/autogluon/multimodal/data/__init__.py](multimodal/src/autogluon/multimodal/data/__init__.py)
- [multimodal/src/autogluon/multimodal/data/infer_types.py](multimodal/src/autogluon/multimodal/data/infer_types.py)
- [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py](multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py)
- [multimodal/src/autogluon/multimodal/data/process_image.py](multimodal/src/autogluon/multimodal/data/process_image.py)
- [multimodal/src/autogluon/multimodal/models/mmdet_image.py](multimodal/src/autogluon/multimodal/models/mmdet_image.py)
- [multimodal/src/autogluon/multimodal/models/utils.py](multimodal/src/autogluon/multimodal/models/utils.py)
- [multimodal/src/autogluon/multimodal/predictor.py](multimodal/src/autogluon/multimodal/predictor.py)
- [multimodal/src/autogluon/multimodal/utils/__init__.py](multimodal/src/autogluon/multimodal/utils/__init__.py)
- [multimodal/src/autogluon/multimodal/utils/config.py](multimodal/src/autogluon/multimodal/utils/config.py)
- [multimodal/src/autogluon/multimodal/utils/mmcv.py](multimodal/src/autogluon/multimodal/utils/mmcv.py)
- [multimodal/src/autogluon/multimodal/utils/object_detection.py](multimodal/src/autogluon/multimodal/utils/object_detection.py)
- [multimodal/tests/unittests/others/test_matcher.py](multimodal/tests/unittests/others/test_matcher.py)
- [multimodal/tests/unittests/others/test_object_detection.py](multimodal/tests/unittests/others/test_object_detection.py)
- [multimodal/tests/unittests/predictor/test_predictor.py](multimodal/tests/unittests/predictor/test_predictor.py)

</details>



## Purpose and Scope

`MultiModalPredictor` is AutoGluon's high-level API for automated machine learning on multimodal data combining image, text, tabular (categorical and numerical), and document modalities. This document covers the predictor's architecture, supported problem types, data processing pipeline, and model integration.

For information about the underlying training infrastructure, see [Core Infrastructure](#2). For specific model implementations, see [Model Integration and PEFT](#5.2). For data preprocessing details, see [MultiModal Data Processing](#5.1).

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:1-1666]()

---

## Architecture Overview

### Predictor-Learner Hierarchy

```mermaid
graph TB
    User["User Code"]
    
    Predictor["MultiModalPredictor<br/>(predictor.py)"]
    
    subgraph "Learner Layer"
        BaseLearner["BaseLearner<br/>(default)"]
        MatchingLearner["MatchingLearner<br/>(semantic matching)"]
        ObjectDetectionLearner["ObjectDetectionLearner<br/>(object detection)"]
        NERLearner["NERLearner<br/>(named entity recognition)"]
        FewShotSVMLearner["FewShotSVMLearner<br/>(few-shot classification)"]
        SemanticSegmentationLearner["SemanticSegmentationLearner<br/>(segmentation)"]
        EnsembleLearner["EnsembleLearner<br/>(ensembling wrapper)"]
    end
    
    subgraph "Core Components"
        Preprocessor["MultiModalFeaturePreprocessor<br/>(preprocess_dataframe.py)"]
        DataModule["BaseDataModule<br/>(datamodule.py)"]
        Model["Model Zoo<br/>(TIMM, HF, MMDet)"]
    end
    
    User -->|"fit/predict/evaluate"| Predictor
    Predictor -->|"delegates to"| BaseLearner
    Predictor -->|"delegates to"| MatchingLearner
    Predictor -->|"delegates to"| ObjectDetectionLearner
    Predictor -->|"delegates to"| NERLearner
    Predictor -->|"delegates to"| FewShotSVMLearner
    Predictor -->|"delegates to"| SemanticSegmentationLearner
    Predictor -->|"wraps any learner"| EnsembleLearner
    
    BaseLearner --> Preprocessor
    MatchingLearner --> Preprocessor
    ObjectDetectionLearner --> Preprocessor
    NERLearner --> Preprocessor
    
    Preprocessor --> DataModule
    DataModule --> Model
```

The `MultiModalPredictor` follows a two-tier delegation pattern where the predictor acts as a thin wrapper that delegates all functionality to specialized learner classes. The predictor stores a `_learner` instance selected during initialization based on the `problem_type` parameter.

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:36-245]()

---

## Problem Types and Learner Selection

### Problem Type to Learner Mapping

| Problem Type | Learner Class | Use Case | Zero-Shot Support |
|-------------|---------------|----------|-------------------|
| `binary`, `multiclass`, `regression`, `classification` | `BaseLearner` | Standard classification/regression | No |
| `text_similarity`, `image_similarity`, `image_text_similarity` | `MatchingLearner` | Semantic matching tasks | Yes |
| `object_detection` | `ObjectDetectionLearner` | Bounding box detection | Yes |
| `ner`, `named_entity_recognition` | `NERLearner` | Named entity extraction | No |
| `few_shot_classification` | `FewShotSVMLearner` | Few-shot learning | No |
| `semantic_segmentation` | `SemanticSegmentationLearner` | Pixel-level segmentation | No |
| `feature_extraction` | `BaseLearner` | Embedding extraction | Yes |
| `zero_shot_image_classification` | `BaseLearner` | Zero-shot classification | Yes |

**Learner Selection Logic**:

```mermaid
graph TD
    Init["MultiModalPredictor.__init__<br/>(problem_type)"]
    
    CheckMatching{"is_matching<br/>property?"}
    CheckOD{"problem_type ==<br/>OBJECT_DETECTION?"}
    CheckNER{"problem_type ==<br/>NER?"}
    CheckFewShot{"problem_type ==<br/>FEW_SHOT_CLASSIFICATION?"}
    CheckSegmentation{"problem_type ==<br/>SEMANTIC_SEGMENTATION?"}
    CheckEnsemble{"use_ensemble<br/>== True?"}
    
    BaseLearner["BaseLearner"]
    MatchingLearner["MatchingLearner"]
    ObjectDetectionLearner["ObjectDetectionLearner"]
    NERLearner["NERLearner"]
    FewShotSVMLearner["FewShotSVMLearner"]
    SemanticSegmentationLearner["SemanticSegmentationLearner"]
    EnsembleLearner["EnsembleLearner<br/>(wraps selected learner)"]
    
    Init --> CheckMatching
    CheckMatching -->|Yes| MatchingLearner
    CheckMatching -->|No| CheckOD
    CheckOD -->|Yes| ObjectDetectionLearner
    CheckOD -->|No| CheckNER
    CheckNER -->|Yes| NERLearner
    CheckNER -->|No| CheckFewShot
    CheckFewShot -->|Yes| FewShotSVMLearner
    CheckFewShot -->|No| CheckSegmentation
    CheckSegmentation -->|Yes| SemanticSegmentationLearner
    CheckSegmentation -->|No| BaseLearner
    
    BaseLearner --> CheckEnsemble
    MatchingLearner --> CheckEnsemble
    ObjectDetectionLearner --> CheckEnsemble
    NERLearner --> CheckEnsemble
    FewShotSVMLearner --> CheckEnsemble
    SemanticSegmentationLearner --> CheckEnsemble
    
    CheckEnsemble -->|Yes| EnsembleLearner
    CheckEnsemble -->|No| Final["self._learner = learner"]
    EnsembleLearner --> Final
```

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:208-223](), [multimodal/src/autogluon/multimodal/constants.py:24-41]()

---

## Supported Modalities and Column Types

### Column Type Detection

The predictor automatically infers column types from input DataFrames through the `infer_column_types` function:

| Column Type | Description | Detection Method |
|------------|-------------|------------------|
| `image_path` | File paths to images | Attempts to open files with PIL |
| `image_bytearray` | Raw image bytes | Validates bytearray format |
| `image_base64_str` | Base64 encoded images | Decodes and validates |
| `text` | Natural language text | Checks for sufficient word count and uniqueness |
| `text_ner` | Text for NER tasks | Specified explicitly |
| `categorical` | Categorical features | Low cardinality check |
| `numerical` | Numeric features | Type conversion validation |
| `document_pdf`, `document_image` | Document files | File extension and OCR checks |
| `rois` | Bounding boxes | JSON array validation |
| `semantic_segmentation_img` | Segmentation masks | Specific column naming |

**Type Inference Pipeline**:

```mermaid
graph LR
    DataFrame["pd.DataFrame"]
    
    InferTypes["infer_column_types()<br/>(infer_types.py:553-803)"]
    
    subgraph "Detection Functions"
        IsImage["is_image_column()"]
        IsText["is_text_column()"]
        IsCategorical["is_categorical_column()"]
        IsNumerical["is_numerical_column()"]
        IsDocument["is_document_*_column()"]
        IsROIS["is_rois_column()"]
    end
    
    ColumnTypes["Dict[str, str]<br/>column_types"]
    
    Preprocessor["MultiModalFeaturePreprocessor<br/>(preprocess_dataframe.py:40-663)"]
    
    DataFrame --> InferTypes
    InferTypes --> IsImage
    InferTypes --> IsText
    InferTypes --> IsCategorical
    InferTypes --> IsNumerical
    InferTypes --> IsDocument
    InferTypes --> IsROIS
    
    IsImage --> ColumnTypes
    IsText --> ColumnTypes
    IsCategorical --> ColumnTypes
    IsNumerical --> ColumnTypes
    IsDocument --> ColumnTypes
    IsROIS --> ColumnTypes
    
    ColumnTypes --> Preprocessor
```

**Sources**: [multimodal/src/autogluon/multimodal/data/infer_types.py:553-803](), [multimodal/src/autogluon/multimodal/constants.py:5-18]()

---

## Initialization and Configuration

### Constructor Parameters

The `MultiModalPredictor.__init__()` method accepts the following key parameters:

**Core Parameters**:
- `label`: Target column name for supervised tasks
- `problem_type`: One of the problem types listed above
- `eval_metric`: Metric for evaluation (auto-selected if None)
- `path`: Save directory for model artifacts

**Matching-Specific Parameters**:
- `query`: Query column name for semantic matching
- `response`: Response column name for semantic matching
- `match_label`: Label value indicating a positive match

**Configuration Parameters**:
- `presets`: Quality preset (`best_quality`, `high_quality`, `medium_quality`)
- `hyperparameters`: Override default configurations
- `num_classes`: Number of classes (for object detection)
- `classes`: Class names list
- `pretrained`: Whether to use pretrained weights (default True)

**Ensemble Parameters**:
- `use_ensemble`: Enable ensemble learning (default False)
- `ensemble_size`: Multiplier for ensemble size (default 2)
- `ensemble_mode`: `one_shot` or `sequential`

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:50-181]()

---

## Data Processing Pipeline

### Complete Data Flow

```mermaid
graph TB
    RawData["Raw Data<br/>(pd.DataFrame)"]
    
    subgraph "Type Inference"
        InferColumns["infer_column_types()"]
        InferProblem["infer_problem_type()"]
    end
    
    subgraph "MultiModalFeaturePreprocessor"
        FitX["_fit_x()<br/>(features)"]
        FitY["_fit_y()<br/>(labels)"]
        
        subgraph "Feature Generators"
            CatGen["CategoryFeatureGenerator"]
            NumGen["Pipeline(SimpleImputer, StandardScaler)"]
        end
        
        Transform["transform()"]
    end
    
    subgraph "Modality Processors"
        TextProc["TextProcessor<br/>(tokenization)"]
        ImageProc["ImageProcessor<br/>(transforms)"]
        CatProc["CategoricalProcessor<br/>(embedding)"]
        NumProc["NumericalProcessor<br/>(scaling)"]
        DocProc["DocumentProcessor<br/>(OCR)"]
        ROISProc["MMDetProcessor<br/>(bbox processing)"]
    end
    
    subgraph "Data Module"
        Dataset["BaseDataset"]
        DataLoader["PyTorch DataLoader"]
    end
    
    Model["Model<br/>(TIMM/HF/MMDet)"]
    
    RawData --> InferColumns
    RawData --> InferProblem
    InferColumns --> FitX
    RawData --> FitY
    
    FitX --> CatGen
    FitX --> NumGen
    FitY --> Transform
    
    Transform --> TextProc
    Transform --> ImageProc
    Transform --> CatProc
    Transform --> NumProc
    Transform --> DocProc
    Transform --> ROISProc
    
    TextProc --> Dataset
    ImageProc --> Dataset
    CatProc --> Dataset
    NumProc --> Dataset
    DocProc --> Dataset
    ROISProc --> Dataset
    
    Dataset --> DataLoader
    DataLoader --> Model
```

### Preprocessor Operation

The `MultiModalFeaturePreprocessor` operates in two phases:

**Fit Phase**:
1. `_fit_x()`: Groups columns by modality, initializes generators for categorical/numerical features
2. `_fit_y()`: Initializes label encoder (CustomLabelEncoder) or scaler

**Transform Phase**:
1. `transform_text()`: Collects text data, converts categorical/numerical to text if configured
2. `transform_image()`: Collects image paths/bytearrays
3. `transform_categorical()`: Applies CategoryFeatureGenerator encoding
4. `transform_numerical()`: Applies imputation and scaling
5. `transform_label()`: Encodes or scales labels

**Sources**: [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py:40-663](), [multimodal/src/autogluon/multimodal/data/infer_types.py:1-803]()

---

## Core API Methods

### Training: `fit()`

```python
predictor.fit(
    train_data: Union[pd.DataFrame, str],
    tuning_data: Optional[Union[pd.DataFrame, str]] = None,
    hyperparameters: Optional[Union[str, Dict, List[str]]] = None,
    time_limit: Optional[int] = None,
    column_types: Optional[dict] = None,
    holdout_frac: Optional[float] = None,
    seed: Optional[int] = 0,
    standalone: Optional[bool] = True,
)
```

**Workflow**:
1. Converts teacher predictor to learner if provided for distillation
2. Converts predictor list to learner list for ensembling
3. Delegates to `self._learner.fit()` with all parameters
4. Returns self for method chaining

**Key Parameters**:
- `train_data`: Training DataFrame or path to COCO/VOC annotation file
- `tuning_data`: Validation data (auto-split if None)
- `time_limit`: Maximum training time in seconds
- `hyperparameters`: Configuration overrides (string/dict/list format)
- `column_types`: Manual column type specification
- `teacher_predictor`: Teacher model for knowledge distillation
- `standalone`: Save models for offline deployment

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:418-561]()

---

### Prediction: `predict()` and `predict_proba()`

```python
# Class/regression prediction
predictions = predictor.predict(
    data: Union[pd.DataFrame, dict, list, str],
    as_pandas: Optional[bool] = None,
    realtime: Optional[bool] = False,
)

# Probability prediction (classification only)
probabilities = predictor.predict_proba(
    data: Union[pd.DataFrame, dict, list, str],
    as_pandas: Optional[bool] = None,
    as_multiclass: Optional[bool] = True,
    realtime: Optional[bool] = False,
)
```

**Realtime vs. Batch Inference**:
- `realtime=False`: Default batched inference with DataLoader
- `realtime=True`: Processes samples one-by-one, efficient for small data or streaming

**Return Formats**:
- `as_pandas=True`: Returns pd.Series or pd.DataFrame
- `as_pandas=False`: Returns numpy array
- `as_multiclass=False` (binary only): Returns single probability per sample

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:638-735]()

---

### Evaluation: `evaluate()`

```python
scores = predictor.evaluate(
    data: Union[pd.DataFrame, dict, list, str],
    metrics: Optional[Union[str, List[str]]] = None,
    return_pred: Optional[bool] = False,
    realtime: Optional[bool] = False,
)
```

**Behavior**:
- Computes specified metrics or the predictor's `eval_metric`
- For matching tasks: supports ranking metrics (NDCG, Recall, MRR, Precision)
- For detection tasks: supports COCO metrics (mAP, mAP@50, mAP@75, etc.)
- Returns dict of metric scores, optionally with predictions

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:563-636]()

---

### Feature Extraction: `extract_embedding()`

```python
embeddings = predictor.extract_embedding(
    data: Union[pd.DataFrame, dict, list],
    return_masks: Optional[bool] = False,
    as_tensor: Optional[bool] = False,
    as_pandas: Optional[bool] = False,
    realtime: Optional[bool] = False,
    signature: Optional[str] = None,
)
```

**Use Cases**:
- Extract learned representations from models
- Semantic search applications
- Transfer learning to downstream tasks
- Visualizations (t-SNE, UMAP)

**Parameters**:
- `signature`: For matchers, specify "query" or "response" tower
- `return_masks`: Include validity masks for samples with missing features
- `as_tensor`: Return PyTorch tensors instead of numpy arrays

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:737-786]()

---

## Model Integration

### Supported Model Families

```mermaid
graph TB
    Predictor["MultiModalPredictor"]
    
    subgraph "Image Models"
        TIMM["TIMM Models<br/>(timm_image.py)<br/>Swin, ResNet, ViT, etc."]
        CLIPImage["CLIP Image Tower<br/>(clip.py)"]
        MMDet["MMDetection<br/>(mmdet_image.py)<br/>YOLO, Faster R-CNN"]
    end
    
    subgraph "Text Models"
        HFText["HuggingFace Transformers<br/>(hf_text.py)<br/>BERT, RoBERTa, ELECTRA"]
        CLIPText["CLIP Text Tower<br/>(clip.py)"]
        TFew["T-Few/T5<br/>(t_few.py)<br/>Few-shot prompting"]
        NERText["NER Models<br/>(ner_text.py)<br/>Token classification"]
    end
    
    subgraph "Tabular Models"
        NumMLP["Numerical MLP<br/>(numerical_mlp.py)"]
        CatMLP["Categorical MLP<br/>(categorical_mlp.py)"]
        FTTransformer["FT-Transformer<br/>(ft_transformer.py)"]
    end
    
    subgraph "Fusion Models"
        FusionMLP["Fusion MLP<br/>(fusion_mlp.py)"]
        FusionTransformer["Fusion Transformer<br/>(fusion_transformer.py)"]
        FusionNER["Fusion NER<br/>(fusion_ner.py)"]
    end
    
    subgraph "Document Models"
        DocTransformer["Document Transformer<br/>(document_transformer.py)<br/>LayoutLM variants"]
    end
    
    subgraph "Segmentation Models"
        SAM["Segment Anything Model<br/>(sam.py)"]
        MetaTransformer["Meta-Transformer<br/>(meta_transformer.py)"]
    end
    
    Predictor --> TIMM
    Predictor --> CLIPImage
    Predictor --> MMDet
    Predictor --> HFText
    Predictor --> CLIPText
    Predictor --> TFew
    Predictor --> NERText
    Predictor --> NumMLP
    Predictor --> CatMLP
    Predictor --> FTTransformer
    Predictor --> FusionMLP
    Predictor --> FusionTransformer
    Predictor --> FusionNER
    Predictor --> DocTransformer
    Predictor --> SAM
    Predictor --> MetaTransformer
```

### Model Configuration via Hyperparameters

Models are configured through the `hyperparameters` parameter using dot notation:

```python
hyperparameters = {
    # Model selection
    "model.names": ["timm_image", "hf_text", "fusion_mlp"],
    
    # TIMM image model
    "model.timm_image.checkpoint_name": "swin_tiny_patch4_window7_224",
    
    # HuggingFace text model
    "model.hf_text.checkpoint_name": "google/electra-small-discriminator",
    
    # Training configuration
    "optim.max_epochs": 10,
    "optim.learning_rate": 1e-4,
    "optim.lr_decay": 0.9,
    
    # PEFT (Parameter-Efficient Fine-Tuning)
    "optim.peft": "lora",  # or "ia3", "bit_fit", "norm_fit"
    
    # Data processing
    "data.categorical.convert_to_text": False,
    "data.numerical.convert_to_text": False,
}
```

**Configuration Keys**:
- `model.*`: Model architecture and checkpoints
- `data.*`: Data preprocessing settings
- `optim.*`: Optimization and training parameters
- `env.*`: Environment settings (GPUs, workers, batch size)

**Sources**: [multimodal/src/autogluon/multimodal/utils/config.py:1-680](), [multimodal/src/autogluon/multimodal/constants.py:228-234]()

---

## Parameter-Efficient Fine-Tuning (PEFT)

### Supported PEFT Strategies

| Strategy | Description | Trainable Parameters | Use Case |
|----------|-------------|---------------------|----------|
| `lora` | Low-Rank Adaptation | Low-rank matrices | General fine-tuning |
| `lora_bias` | LoRA + bias terms | LoRA + biases | Better expressiveness |
| `lora_norm` | LoRA + normalization | LoRA + LayerNorm | Stable training |
| `ia3` | Infused Adapter by Inhibiting and Amplifying Inner Activations | Learned vectors | Very parameter-efficient |
| `ia3_lora` | Combined IA3 + LoRA | Both mechanisms | Maximum flexibility |
| `bit_fit` | Only bias terms | Bias parameters only | Extremely lightweight |
| `norm_fit` | Only normalization | LayerNorm parameters | Specific to transformers |
| `conv_lora` | LoRA for convolutions | Low-rank conv filters | Vision models |

### PEFT Application

```mermaid
graph LR
    Model["Pretrained Model<br/>(frozen)"]
    
    InjectAdaptation["inject_adaptation_to_linear_layer()<br/>(models/utils.py:536-594)"]
    
    subgraph "Adaptation Layers"
        LoRALinear["LoRALinear<br/>(adaptation_layers.py)"]
        IA3Linear["IA3Linear"]
        IA3LoRALinear["IA3LoRALinear"]
    end
    
    AdaptedModel["Model with<br/>Adaptation Layers"]
    
    Training["Training<br/>(only adapters updated)"]
    
    Model --> InjectAdaptation
    InjectAdaptation --> LoRALinear
    InjectAdaptation --> IA3Linear
    InjectAdaptation --> IA3LoRALinear
    
    LoRALinear --> AdaptedModel
    IA3Linear --> AdaptedModel
    IA3LoRALinear --> AdaptedModel
    
    AdaptedModel --> Training
```

**Configuration**:
```python
hyperparameters = {
    "optim.peft": "lora",
    "optim.lora_r": 8,        # Rank of LoRA matrices
    "optim.lora_alpha": 16,   # Scaling factor
}
```

**Sources**: [multimodal/src/autogluon/multimodal/constants.py:254-283](), [multimodal/src/autogluon/multimodal/models/utils.py:485-594]()

---

## Save and Load

### Saving Models

```python
predictor.save(
    path: str,
    standalone: Optional[bool] = True
)
```

**Standalone Mode**:
- `standalone=True`: Downloads and saves all model weights locally, enabling offline deployment
- `standalone=False`: Saves only trained parameters, requires internet connection on load

**Saved Artifacts**:
- `model.ckpt` or `last.ckpt`: Model checkpoint
- `config.yaml`: Configuration
- `assets.json`: Metadata including learner class
- `df_preprocessor.pkl`: Fitted preprocessor
- Tokenizers and model configs (if standalone)

### Loading Models

```python
predictor = MultiModalPredictor.load(
    path: str,
    resume: Optional[bool] = False,
    verbosity: Optional[int] = 3,
)
```

**Load Behavior**:
- Automatically detects learner class from `assets.json`
- Loads preprocessor state
- Restores model weights from checkpoint
- `resume=True`: Loads `last.ckpt` for continuing interrupted training
- `resume=False`: Loads `model.ckpt` for inference

**Security Warning**: Uses pickle for deserialization. Only load from trusted sources.

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:788-887]()

---

## Object Detection Specifics

### MMDetection Integration

The `ObjectDetectionLearner` integrates with MMDetection for object detection tasks:

**Supported Formats**:
- COCO JSON annotations
- VOC XML annotations
- DataFrame with `image` and `rois` columns

**Configuration**:
```python
predictor = MultiModalPredictor(
    problem_type="object_detection",
    num_classes=10,  # or inferred from data
    classes=["cat", "dog", ...],  # class names
    hyperparameters={
        "model.mmdet_image.checkpoint_name": "yolox_s",
        "model.mmdet_image.output_bbox_format": "xyxy",  # or "xywh"
        "model.mmdet_image.frozen_layers": ["backbone"],  # optional
    }
)
```

**Bounding Box Format**:
- `rois` column: List of `[xmin, ymin, xmax, ymax, class_id]` per image
- Output format controlled by `output_bbox_format` parameter

**Zero-Shot Inference**:
Object detection models support zero-shot inference without calling `.fit()`:

```python
predictor = MultiModalPredictor(
    problem_type="object_detection",
    hyperparameters={"model.mmdet_image.checkpoint_name": "yolox_s"}
)
predictions = predictor.predict(image_paths)  # Works without fit()
```

**Sources**: [multimodal/src/autogluon/multimodal/models/mmdet_image.py:1-438](), [multimodal/src/autogluon/multimodal/utils/object_detection.py:1-1011]()

---

## Semantic Matching

### Matcher Architecture

For semantic matching tasks (`text_similarity`, `image_similarity`, `image_text_similarity`), the predictor uses `MatchingLearner`:

**Initialization**:
```python
matcher = MultiModalPredictor(
    query="query_column",      # or list of columns
    response="response_column", # or list of columns
    problem_type="text_similarity",
    match_label=1,  # label indicating positive match
)
```

**Training Modes**:
1. **Paired Training**: DataFrame with `query`, `response`, and `label` columns
2. **Triplet Training**: Automatically constructs positive/negative pairs
3. **Contrastive Learning**: Uses `contrastive_loss` or `multi_negatives_softmax_loss`

**Inference**:
```python
# Extract embeddings
query_embeddings = matcher.extract_embedding(query_data, signature="query")
response_embeddings = matcher.extract_embedding(response_data, signature="response")

# Semantic search
from autogluon.multimodal.utils import semantic_search
hits = semantic_search(
    matcher=matcher,
    query_data=queries,
    response_data=corpus,
    top_k=5,
    similarity_type="cosine"  # or "dot_prod"
)
```

**Supported Models**:
- CLIP: Joint image-text matching
- Sentence Transformers: Text-text matching
- TIMM + fusion: Image-image or custom matching

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:110-120](), [multimodal/src/autogluon/multimodal/constants.py:313-348]()

---

## Ensemble Learning

### Ensemble Configuration

```python
predictor = MultiModalPredictor(
    label="target",
    use_ensemble=True,
    ensemble_size=2,        # multiplier for model count
    ensemble_mode="one_shot"  # or "sequential"
)
```

**Ensemble Modes**:
- `one_shot`: Classic ensemble selection across all models
- `sequential`: Iteratively grows ensemble by adding best next model

**Requirements**:
- Only works with multimodal data (image+text, image+tabular, text+tabular)
- Supports classification and regression tasks
- Wraps selected learner with `EnsembleLearner`

**Workflow**:
1. Train multiple models with different random seeds
2. Select best k models based on validation performance
3. Aggregate predictions (voting for classification, averaging for regression)

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:172-181](), [multimodal/src/autogluon/multimodal/predictor.py:221-222]()

---

## Properties and Utilities

### Predictor Properties

The predictor exposes various properties for inspection:

```python
# Model information
predictor.total_parameters      # Total parameter count
predictor.trainable_parameters  # Trainable parameter count
predictor.model_size           # Model size in MB

# Configuration
predictor.problem_type         # Detected/specified problem type
predictor.label                # Label column name
predictor.column_types         # Inferred column types dict
predictor.eval_metric          # Evaluation metric
predictor.validation_metric    # Validation metric

# Classification specific
predictor.class_labels         # Original class names
predictor.positive_class       # Positive class (binary)

# Detection specific
predictor.classes              # Object classes list

# Matching specific
predictor.query                # Query column name(s)
predictor.response             # Response column name(s)
predictor.match_label          # Match indicator value
```

### Utility Methods

```python
# GPU configuration
predictor.set_num_gpus(num_gpus)
predictor.get_num_gpus()

# Logging
predictor.set_verbosity(verbosity)  # 0-4 scale
```

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:246-416]()

---

## Advanced Features

### Continuous Fine-Tuning

The predictor supports continuous fine-tuning by calling `.fit()` multiple times:

```python
# Initial training
predictor.fit(train_data, time_limit=3600)

# Continue training with more epochs
predictor.fit(train_data, hyperparameters={"optim.max_epochs": 20})

# Fine-tune on new data
predictor.fit(new_train_data, time_limit=1800)
```

**Behavior**:
- Loads existing checkpoint if available
- Resumes training from saved state
- Useful for incremental learning

### Knowledge Distillation

```python
# Teacher model (larger, pre-trained)
teacher = MultiModalPredictor.load("teacher_path")

# Student model (smaller)
student = MultiModalPredictor(label="target")

# Distill knowledge
student.fit(
    train_data,
    teacher_predictor=teacher,
    hyperparameters={"model.names": ["hf_text"]}
)
```

**Mechanism**:
- Teacher generates soft labels (logits/probabilities)
- Student learns to mimic teacher's predictions
- Enables model compression

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:495-532]()

### Hyperparameter Tuning

```python
predictor.fit(
    train_data,
    hyperparameter_tune_kwargs={
        "num_trials": 10,
        "scheduler": "ASHA",  # or FIFO, hyperband
        "searcher": "random",  # or bayesopt, optuna
    }
)
```

**HPO Integration**:
- Uses Ray Tune for distributed hyperparameter optimization
- Supports multiple schedulers and search algorithms
- Search space defined through AutoGluon's `space` module
- Filtered search space for specific models via `filter_search_space()`

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:502-518](), [multimodal/src/autogluon/multimodal/utils/config.py:17-50]()

---

## Key Implementation Details

### Verbosity Control

Logging verbosity is managed at multiple levels:

```python
set_logger_verbosity(verbosity)  # AutoGluon loggers
transformers.logging.set_verbosity(level)  # HuggingFace
pl_logger.propagate = False  # PyTorch Lightning
```

**Levels**:
- 0: Errors only
- 1: Warnings
- 2: Key print statements (default)
- 3: Detailed logging
- 4: Debug information

### Progress Bar Control

Progress bars can be disabled via:
1. Environment variable: `os.environ["AUTOMM_TUTORIAL_MODE"]`
2. Initialization parameter: `enable_progress_bar=False`
3. Automatically disabled in non-interactive environments

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:198-201](), [multimodal/src/autogluon/multimodal/predictor.py:387-405]()

---

## Testing and Validation

### Test Coverage

The predictor is extensively tested through:

**Unit Tests** ([multimodal/tests/unittests/predictor/test_predictor.py]()):
- Basic fit/predict/evaluate workflows
- Different model combinations (TIMM, HF, CLIP, T-Few)
- PEFT strategies (LoRA, IA3, BitFit, NormFit)
- Save/load functionality
- Realtime inference
- Standalone mode (offline deployment)
- Continuous fine-tuning

**Object Detection Tests** ([multimodal/tests/unittests/others/test_object_detection.py]()):
- MMDetection integration
- COCO format handling
- Zero-shot inference
- Custom checkpoint loading
- Bounding box format conversion

**Matcher Tests** ([multimodal/tests/unittests/others/test_matcher.py]()):
- Text-text similarity
- Image-image similarity
- Image-text similarity
- Semantic search functionality
- Ranking metrics evaluation
- Realtime inference for matchers

**Sources**: [multimodal/tests/unittests/predictor/test_predictor.py:1-429](), [multimodal/tests/unittests/others/test_object_detection.py:1-294](), [multimodal/tests/unittests/others/test_matcher.py:1-403]()

---

# Page: MultiModal Data Processing

# MultiModal Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multimodal/src/autogluon/multimodal/constants.py](multimodal/src/autogluon/multimodal/constants.py)
- [multimodal/src/autogluon/multimodal/data/__init__.py](multimodal/src/autogluon/multimodal/data/__init__.py)
- [multimodal/src/autogluon/multimodal/data/infer_types.py](multimodal/src/autogluon/multimodal/data/infer_types.py)
- [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py](multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py)
- [multimodal/src/autogluon/multimodal/data/process_image.py](multimodal/src/autogluon/multimodal/data/process_image.py)
- [multimodal/src/autogluon/multimodal/models/mmdet_image.py](multimodal/src/autogluon/multimodal/models/mmdet_image.py)
- [multimodal/src/autogluon/multimodal/models/utils.py](multimodal/src/autogluon/multimodal/models/utils.py)
- [multimodal/src/autogluon/multimodal/predictor.py](multimodal/src/autogluon/multimodal/predictor.py)
- [multimodal/src/autogluon/multimodal/utils/__init__.py](multimodal/src/autogluon/multimodal/utils/__init__.py)
- [multimodal/src/autogluon/multimodal/utils/config.py](multimodal/src/autogluon/multimodal/utils/config.py)
- [multimodal/src/autogluon/multimodal/utils/mmcv.py](multimodal/src/autogluon/multimodal/utils/mmcv.py)
- [multimodal/src/autogluon/multimodal/utils/object_detection.py](multimodal/src/autogluon/multimodal/utils/object_detection.py)
- [multimodal/tests/unittests/others/test_matcher.py](multimodal/tests/unittests/others/test_matcher.py)
- [multimodal/tests/unittests/others/test_object_detection.py](multimodal/tests/unittests/others/test_object_detection.py)
- [multimodal/tests/unittests/predictor/test_predictor.py](multimodal/tests/unittests/predictor/test_predictor.py)

</details>



This document covers the data processing pipeline within AutoGluon's MultiModalPredictor system. The multimodal data processing infrastructure handles automatic modality detection, data transformation, and preparation of heterogeneous data types (text, images, categorical, numerical) for foundation model fine-tuning and inference.

For information about the overall MultiModalPredictor architecture, see page 5. For details about model integration and PEFT, see page 5.2.

## Overview

The multimodal data processing system transforms `pandas.DataFrame` objects containing heterogeneous data into model-ready tensors. The pipeline executes in three stages:

1. **Automatic Modality Detection**: `infer_column_types()` in [multimodal/src/autogluon/multimodal/data/infer_types.py:556-759]() analyzes DataFrame columns to determine data types
2. **DataFrame Preprocessing**: `MultiModalFeaturePreprocessor` in [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py:40-620]() applies sklearn-compatible transformations
3. **Model-Specific Processing**: Modality processors (`ImageProcessor`, `TextProcessor`, `CategoricalProcessor`, `NumericalProcessor`) convert preprocessed data to tensors

### End-to-End Data Pipeline

Title: Data Processing Pipeline from DataFrame to Model Input

```mermaid
graph TD
    subgraph "Stage_0[Stage 0: Type Inference]"
        PDF["pd.DataFrame"]
        ICT["infer_column_types()"]
        CT["column_types: Dict[str, str]"]
    end
    
    subgraph "Stage_1[Stage 1: DataFrame Preprocessing]"
        MMFP["MultiModalFeaturePreprocessor"]
        SI["SimpleImputer"]
        SS["StandardScaler"]
        CFG["CategoryFeatureGenerator"]
        CLE["CustomLabelEncoder"]
    end
    
    subgraph "Stage_2[Stage 2: Tensor Conversion]"
        IP["ImageProcessor"]
        TP["TextProcessor"]
        CP["CategoricalProcessor"]
        NP["NumericalProcessor"]
    end
    
    subgraph "Stage_3[Stage 3: Batch Creation]"
        BD["BaseDataset"]
        DC["DictCollator"]
        DL["DataLoader"]
    end
    
    PDF --> ICT
    ICT --> CT
    CT --> MMFP
    PDF --> MMFP
    
    MMFP --> CFG
    MMFP --> SI
    MMFP --> SS
    MMFP --> CLE
    
    CFG --> CP
    SI --> NP
    SS --> NP
    CLE --> BD
    
    MMFP --> IP
    MMFP --> TP
    
    IP --> BD
    TP --> BD
    CP --> BD
    NP --> BD
    
    BD --> DC
    DC --> DL
```

Sources: [multimodal/src/autogluon/multimodal/data/infer_types.py:556-759](), [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py:40-620](), [multimodal/src/autogluon/multimodal/data/process_image.py:36-321](), [multimodal/src/autogluon/multimodal/data/datamodule.py:13-231]()

## Automatic Modality Detection

The `infer_column_types` function analyzes DataFrame columns to automatically determine their modality types. This eliminates the need for manual type specification in most cases.

### Column Type Detection Flow

```mermaid
graph TD
    subgraph "Input"
        DF["DataFrame"]
        COL["Column"]
        VALID["Valid Samples"]
    end
    
    subgraph "Detection Functions"
        ICT["infer_column_types()"]
        IRC["is_rois_column()"]
        IIC["is_image_column()"]
        IDIC["is_document_image_column()"]
        IDPC["is_document_pdf_column()"]
        ITC["is_text_column()"]
        ICC["is_categorical_column()"]
        INC["is_numerical_column()"]
    end
    
    subgraph "Column Types"
        ROIS["ROIS"]
        IMG_PATH["IMAGE_PATH"]
        IMG_BYTE["IMAGE_BYTEARRAY"]
        IMG_B64["IMAGE_BASE64_STR"]
        DOC_IMG["DOCUMENT_IMAGE"]
        DOC_PDF["DOCUMENT_PDF"]
        TEXT["TEXT"]
        CAT["CATEGORICAL"]
        NUM["NUMERICAL"]
        NULL["NULL"]
    end
    
    DF --> ICT
    COL --> ICT
    VALID --> ICT
    
    ICT --> IRC
    ICT --> IIC
    ICT --> IDIC
    ICT --> IDPC
    ICT --> ITC
    ICT --> ICC
    ICT --> INC
    
    IRC --> ROIS
    IIC --> IMG_PATH
    IIC --> IMG_BYTE
    IIC --> IMG_B64
    IDIC --> DOC_IMG
    IDPC --> DOC_PDF
    ITC --> TEXT
    ICC --> CAT
    INC --> NUM
    ICT --> NULL
```

### Type Detection Logic

The `infer_column_types()` function in [multimodal/src/autogluon/multimodal/data/infer_types.py:556-759]() follows a priority order to resolve ambiguous cases:

| Priority | Constant | Detection Function | Criteria |
|----------|----------|-------------------|----------|
| 1 | ROIS | `is_rois_column()` [infer_types.py:131-154]() | List format: `[[xmin, ymin, xmax, ymax, class], ...]` |
| 2 | DOCUMENT_PDF | `is_document_pdf_column()` [infer_types.py:262-300]() | Files ending with `.pdf` extension |
| 3 | DOCUMENT_IMAGE | `is_document_image_column()` [infer_types.py:302-419]() | OCR text length > 200 chars, text density > 0.001 |
| 4 | IMAGE_PATH | `is_image_column()` [infer_types.py:184-260]() | String paths openable by `PIL.Image.open()` |
| 5 | IMAGE_BYTEARRAY | `is_image_column()` [infer_types.py:184-260]() | Bytearray openable via `PIL.Image.open(BytesIO())` |
| 6 | IMAGE_BASE64_STR | `is_image_column()` [infer_types.py:184-260]() | Base64 string decodable to image |
| 7 | TEXT | `is_text_column()` [infer_types.py:421-453]() | Unique ratio > 1%, avg words >= 3 |
| 8 | CATEGORICAL | `is_categorical_column()` [infer_types.py:43-113]() | Unique values < `min(len(data) * 0.1, 20)` |
| 9 | NUMERICAL | `is_numerical_column()` [infer_types.py:156-182]() | Convertible via `pd.to_numeric()` |
| 10 | NULL | Default | Constant values or all missing |

### Image Type Detection

Title: Image Format Detection Flow in is_image_column()

The `is_image_column()` function in [multimodal/src/autogluon/multimodal/data/infer_types.py:184-260]() tests multiple image formats by sampling up to 500 rows:

```mermaid
graph TD
    subgraph "Input"
        COL["pd.Series column"]
        IMG_TYPE["image_type parameter"]
        SAMPLE_N["sample_n=500"]
    end
    
    subgraph "Sampling"
        SAMPLE["data.sample(n=sample_num, random_state=0)"]
    end
    
    subgraph "Format_Tests[Format-Specific Tests]"
        PATH_TEST["PIL.Image.open(per_image)"]
        BYTE_TEST["PIL.Image.open(BytesIO(per_image))"]
        B64_TEST["PIL.Image.open(BytesIO(base64.b64decode()))"]
    end
    
    subgraph "Results"
        FAILURE_COUNT["Count failures"]
        CALC_RATIO["failure_ratio = failures / sample_num"]
        CHECK["failure_ratio <= 0.9"]
        RETURN_TRUE["return True"]
        RETURN_FALSE["return False"]
    end
    
    COL --> SAMPLE
    IMG_TYPE --> PATH_TEST
    IMG_TYPE --> BYTE_TEST
    IMG_TYPE --> B64_TEST
    SAMPLE_N --> SAMPLE
    
    SAMPLE --> PATH_TEST
    SAMPLE --> BYTE_TEST
    SAMPLE --> B64_TEST
    
    PATH_TEST --> FAILURE_COUNT
    BYTE_TEST --> FAILURE_COUNT
    B64_TEST --> FAILURE_COUNT
    
    FAILURE_COUNT --> CALC_RATIO
    CALC_RATIO --> CHECK
    CHECK --> RETURN_TRUE
    CHECK --> RETURN_FALSE
```

The function tolerates a 90% failure rate (returns `True` if `failure_ratio <= 0.9`) to handle datasets with corrupted images. A warning is issued when `0 < failure_ratio <= 0.9`.

Sources: [multimodal/src/autogluon/multimodal/data/infer_types.py:184-260]()

## MultiModalFeaturePreprocessor

The `MultiModalFeaturePreprocessor` class in [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py:40-403]() applies sklearn-style transformations to the DataFrame after modality detection. It handles imputation, scaling, and category encoding.

### Preprocessor Architecture

Title: MultiModalFeaturePreprocessor Class Structure

```mermaid
graph TD
    subgraph "Initialization"
        INIT["__init__(config, column_types, label_column)"]
        CREATE_GEN["Create _feature_generators dict"]
    end
    
    subgraph "Fitting_Methods[Fitting Methods]"
        FIT["fit(X, y)"]
        FIT_X["_fit_x(X)"]
        FIT_Y["_fit_y(y, X)"]
    end
    
    subgraph "Transform_Methods[Transform Methods]"
        TRANS_TEXT["transform_text() -> Dict[str, List[str]]"]
        TRANS_IMG["transform_image() -> Dict[str, List]"]
        TRANS_ROIS["transform_rois() -> Dict[str, List]"]
        TRANS_CAT["transform_categorical() -> Dict[str, np.ndarray]"]
        TRANS_NUM["transform_numerical() -> Dict[str, np.ndarray]"]
        TRANS_LABEL["transform_label() -> np.ndarray"]
    end
    
    subgraph "Stored_State[Stored State]"
        TEXT_NAMES["_text_feature_names: List[str]"]
        IMG_NAMES["_image_feature_names: List[str]"]
        CAT_DICT["_categorical_num_categories: Dict"]
        NUM_NAMES["_numerical_feature_names: List[str]"]
        ROIS_NAMES["_rois_feature_names: List[str]"]
        DOC_NAMES["_document_feature_names: List[str]"]
        NER_NAMES["_ner_feature_names: List[str]"]
    end
    
    subgraph "Generators"
        CFG["CategoryFeatureGenerator"]
        IMPUTER["SimpleImputer"]
        SCALER["StandardScaler"]
        CLE["CustomLabelEncoder"]
        LABEL_SCALER["MinMaxScaler or StandardScaler"]
    end
    
    INIT --> CREATE_GEN
    CREATE_GEN --> CFG
    CREATE_GEN --> IMPUTER
    CREATE_GEN --> SCALER
    INIT --> CLE
    INIT --> LABEL_SCALER
    
    FIT --> FIT_X
    FIT --> FIT_Y
    
    FIT_X --> TEXT_NAMES
    FIT_X --> IMG_NAMES
    FIT_X --> CAT_DICT
    FIT_X --> NUM_NAMES
    FIT_X --> ROIS_NAMES
    FIT_X --> DOC_NAMES
    FIT_X --> NER_NAMES
    
    FIT_Y --> CLE
    FIT_Y --> LABEL_SCALER
```

Sources: [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py:40-263]()

### Fit Process

Title: Two-Phase Fitting in MultiModalFeaturePreprocessor

The preprocessor executes a two-phase fit process via the `fit()` method in [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py:404-419]():

**Phase 1: _fit_x(X) - Feature Preprocessing** [preprocess_dataframe.py:286-363]()

```python
# For each column in X (excluding label):
if col_type == CATEGORICAL:
    generator = CategoryFeatureGenerator(
        cat_order="count",
        minimum_cat_count=config.categorical.minimum_cat_count,
        maximum_num_cat=config.categorical.maximum_num_cat
    )
    # Fits and stores in self._feature_generators[col_name]
    # Validates unique categories >= 2 (removes constant columns)
    
elif col_type == NUMERICAL:
    generator = Pipeline([
        ('imputer', SimpleImputer()),
        ('scaler', StandardScaler(
            with_mean=config.numerical.scaler_with_mean,
            with_std=config.numerical.scaler_with_std
        ))
    ])
    # Validates unique values >= 2 (removes constant columns)
```

Groups columns into modality lists: `_text_feature_names`, `_image_feature_names`, `_categorical_num_categories`, `_numerical_feature_names`, `_rois_feature_names`, `_document_feature_names`, `_ner_feature_names`

**Phase 2: _fit_y(y, X) - Label Preprocessing** [preprocess_dataframe.py:364-403]()

```python
if label_type == CATEGORICAL:
    self._label_generator.fit(y)  # CustomLabelEncoder
    
elif label_type == NUMERICAL:
    y_numeric = pd.to_numeric(y).to_numpy()
    self._label_scaler.fit(np.expand_dims(y_numeric, axis=-1))
    
elif label_type == NER_ANNOTATION:
    # Special handling: if no _ner_feature_names, converts first text column
    self._label_generator.fit(y, X[self.ner_feature_names[0]])
    
elif label_type in [ROIS, SEMANTIC_SEGMENTATION_GT]:
    pass  # No fitting required
```

Sources: [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py:286-419]()

### Transform Methods

The preprocessor provides modality-specific transform methods that return dictionaries mapping column names to processed data:

| Method | Input | Output | Line Reference |
|--------|-------|--------|----------------|
| `transform_text(df)` | `pd.DataFrame` | `Dict[str, List[str]]` | [preprocess_dataframe.py:438-486]() |
| `transform_image(df)` | `pd.DataFrame` | `Dict[str, List[Union[str, bytearray]]]` | [preprocess_dataframe.py:488-571]() |
| `transform_rois(df)` | `pd.DataFrame` | `Dict[str, List[List]]` | [preprocess_dataframe.py:573-620]() |
| `transform_categorical(df)` | `pd.DataFrame` | `Dict[str, np.ndarray]` | [preprocess_dataframe.py:622-661]() |
| `transform_numerical(df)` | `pd.DataFrame` | `Dict[str, np.ndarray]` | [preprocess_dataframe.py:663-700]() |
| `transform_label(y)` | `pd.Series` | `np.ndarray` or `List` | [preprocess_dataframe.py:702-766]() |
| `transform_document(df)` | `pd.DataFrame` | `Dict[str, List[str]]` | [preprocess_dataframe.py:768-810]() |
| `transform_ner(df)` | `pd.DataFrame` | `Dict[str, List[str]]` | [preprocess_dataframe.py:812-840]() |

**Key Transform Behaviors:**

- **Text**: Converts categorical/numerical columns to text using templates if `config.categorical.convert_to_text` or `config.numerical.convert_to_text` is enabled
- **Categorical**: Uses `CategoryFeatureGenerator.transform()` which maps categories to integer codes, adding +1 to reserve 0 for unknown
- **Numerical**: Applies `SimpleImputer` then `StandardScaler` via sklearn `Pipeline.transform()`
- **Label**: Applies `CustomLabelEncoder.transform()` for categorical or `label_scaler.transform()` for numerical

Sources: [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py:438-840]()

### Categorical to Text Conversion

The preprocessor supports converting categorical features to text using templates:

```python
# Template options: "direct", "list", "text", "latex"
# Example with template="list"
col_value = "red"
col_name = "color"
# Output: "color: red"
```

This conversion is controlled by `config.categorical.convert_to_text` and enables using text models for categorical data.

Sources: [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py:420-436]()

## ImageProcessor

The `ImageProcessor` class in [multimodal/src/autogluon/multimodal/data/process_image.py:36-321]() handles image loading, transformation, and tensor creation. Each model requiring image input gets its own ImageProcessor instance.

### ImageProcessor Architecture

Title: ImageProcessor Class Structure and Data Flow

```mermaid
graph TD
    subgraph "Initialization[__init__ Parameters]"
        MODEL["model: nn.Module"]
        TRAIN_T["train_transforms: List"]
        VAL_T["val_transforms: List"]
        MAX_IMG["max_image_num_per_column: int = 1"]
        MISSING["missing_value_strategy: str = 'zero'"]
        COL_INFO["requires_column_info: bool = False"]
        DROP["dropout: float = 0"]
    end
    
    subgraph "Processor_Creation[Processor Creation]"
        CONSTRUCT["construct_image_processor()"]
        TRAIN_PROC["self.train_processor"]
        VAL_PROC["self.val_processor"]
    end
    
    subgraph "Transform_Pipeline[Transform Components]"
        RESIZE["Resize transforms"]
        AUG["Augmentation transforms"]
        TO_TENSOR["transforms.ToTensor()"]
        NORM["transforms.Normalize(mean, std)"]
    end
    
    subgraph "Processing[process_one_sample]"
        LOAD_IMG["Load images via PIL.Image.open()"]
        APPLY_TRANS["Apply train_processor or val_processor"]
        STACK["Stack images: (n, 3, H, W)"]
    end
    
    subgraph "Output_Keys[Output Dictionary Keys]"
        IMG_KEY["f'{prefix}_image'"]
        VALID_KEY["f'{prefix}_image_valid_num'"]
        COL_KEY["f'{prefix}_image_column_{col_name}'"]
    end
    
    MODEL --> CONSTRUCT
    TRAIN_T --> TRAIN_PROC
    VAL_T --> VAL_PROC
    MAX_IMG --> LOAD_IMG
    MISSING --> LOAD_IMG
    COL_INFO --> COL_KEY
    DROP --> LOAD_IMG
    
    CONSTRUCT --> RESIZE
    CONSTRUCT --> AUG
    CONSTRUCT --> TO_TENSOR
    CONSTRUCT --> NORM
    
    RESIZE --> TRAIN_PROC
    AUG --> TRAIN_PROC
    TO_TENSOR --> TRAIN_PROC
    NORM --> TRAIN_PROC
    
    RESIZE --> VAL_PROC
    TO_TENSOR --> VAL_PROC
    NORM --> VAL_PROC
    
    TRAIN_PROC --> APPLY_TRANS
    VAL_PROC --> APPLY_TRANS
    LOAD_IMG --> APPLY_TRANS
    APPLY_TRANS --> STACK
    
    STACK --> IMG_KEY
    STACK --> VALID_KEY
    STACK --> COL_KEY
```

Sources: [multimodal/src/autogluon/multimodal/data/process_image.py:36-140]()

### Image Loading and Format Handling

The `process_one_sample` method handles three image formats:

```mermaid
graph LR
    subgraph "Image Format Handlers"
        IMG_PATH["IMAGE_PATH"]
        IMG_BYTE["IMAGE_BYTEARRAY"]
        IMG_B64["IMAGE_BASE64_STR"]
    end
    
    subgraph "Loading Methods"
        OPEN_PATH["PIL.Image.open(path)"]
        OPEN_BYTE["PIL.Image.open(BytesIO(bytes))"]
        OPEN_B64["PIL.Image.open(BytesIO(decode()))"]
    end
    
    subgraph "Processing"
        CONVERT["img.convert(RGB)"]
        TRANSFORM["Apply transforms"]
        DROPOUT_IMG["Random dropout"]
        ZERO_IMG["Zero image fallback"]
    end
    
    IMG_PATH --> OPEN_PATH
    IMG_BYTE --> OPEN_BYTE
    IMG_B64 --> OPEN_B64
    
    OPEN_PATH --> CONVERT
    OPEN_BYTE --> CONVERT
    OPEN_B64 --> CONVERT
    
    CONVERT --> DROPOUT_IMG
    DROPOUT_IMG --> TRANSFORM
    TRANSFORM --> ZERO_IMG
```

When images fail to load, the system uses one of two strategies:
- **"zero"** (default): Replace with a zero-pixel image
- **"skip"**: Skip the entire sample

Sources: [multimodal/src/autogluon/multimodal/data/process_image.py:142-226]()

### Image Augmentation Pipeline

Title: Image Transform Construction in construct_image_processor()

The `construct_image_processor()` method in [multimodal/src/autogluon/multimodal/data/process_image.py:228-321]() parses string configurations into torchvision transforms:

| Transform String | Parsed Transform | Configuration Example |
|------------------|------------------|----------------------|
| `"resize_to_square"` | `transforms.Resize((size, size), BICUBIC)` | Default for most models |
| `"resize_shorter_side"` | `transforms.Resize(size, BICUBIC)` | Preserves aspect ratio |
| `"center_crop"` | `transforms.CenterCrop(size)` | Validation/test default |
| `"random_resize_crop"` | `transforms.RandomResizedCrop(size)` | Training augmentation |
| `"random_horizontal_flip"` | `transforms.RandomHorizontalFlip()` | 50% probability |
| `"random_vertical_flip"` | `transforms.RandomVerticalFlip()` | 50% probability |
| `"color_jitter({...})"` | `transforms.ColorJitter(brightness=0.1, ...)` | Parsed from dict string |
| `"affine({...})"` | `transforms.RandomAffine(degrees, ...)` | Parsed from dict string |
| `"randaug(n, m)"` | `RandAugment(n, m)` | n operations, magnitude m |
| `"trivial_augment"` | `TrivialAugment()` | Single random operation |

**Pipeline Construction:**

```python
# Example from default config
train_transforms = [
    "resize_shorter_side",
    "center_crop",
    "random_horizontal_flip",
    "trivial_augment"
]
# Compiled to: transforms.Compose([
#     transforms.Resize(size, BICUBIC),
#     transforms.CenterCrop(size),
#     transforms.RandomHorizontalFlip(),
#     TrivialAugment(),
#     transforms.ToTensor(),
#     transforms.Normalize(mean, std)
# ])
```

The parser uses `ast.literal_eval()` to extract dictionary arguments from strings like `"color_jitter({brightness: 0.1})"`.

Sources: [multimodal/src/autogluon/multimodal/data/process_image.py:228-321]()

### Multi-Image and Multi-Column Support

The ImageProcessor supports multiple images per sample and multiple image columns:

- `max_image_num_per_column`: Limits images per column (default 1)
- `requires_column_info`: Enables column-level tracking for multi-column models
- Image dropout: Randomly replaces images with zero images during training

The output includes:
- `{prefix}_image`: Stacked image tensors (N, C, H, W)
- `{prefix}_image_valid_num`: Count of valid (non-zero) images
- `{prefix}_image_column_{col_name}`: Start/end indices for each column (if `requires_column_info=True`)

Sources: [multimodal/src/autogluon/multimodal/data/process_image.py:72-101](), [multimodal/src/autogluon/multimodal/data/process_image.py:142-226]()

## Object Detection Data Processing

Object detection requires specialized handling for bounding boxes and class labels. The system supports COCO and VOC formats.

### Detection Data Format

```mermaid
graph LR
    subgraph "Input Formats"
        COCO_JSON["COCO JSON"]
        VOC_XML["VOC XML"]
        DF["DataFrame"]
    end
    
    subgraph "Conversion Functions"
        FROM_COCO["from_coco()"]
        FROM_VOC["from_voc()"]
        FROM_DICT["from_dict()"]
        TO_COCO["object_detection_df_to_coco()"]
    end
    
    subgraph "DataFrame Schema"
        IMG_COL["image column"]
        ROIS_COL["rois column"]
        LABEL_COL["label column"]
    end
    
    COCO_JSON --> FROM_COCO
    VOC_XML --> FROM_VOC
    DF --> FROM_DICT
    
    FROM_COCO --> IMG_COL
    FROM_COCO --> ROIS_COL
    FROM_VOC --> IMG_COL
    FROM_VOC --> ROIS_COL
    FROM_DICT --> IMG_COL
    
    ROIS_COL --> TO_COCO
```

The `rois` column format: `[[xmin, ymin, xmax, ymax, class_id], ...]`

Sources: [multimodal/src/autogluon/multimodal/utils/object_detection.py:168-199](), [multimodal/src/autogluon/multimodal/utils/object_detection.py:101-166](), [multimodal/src/autogluon/multimodal/utils/object_detection.py:294-393]()

### Bounding Box Utilities

The object detection module provides bbox coordinate conversion utilities:

| Function | Conversion | Use Case |
|----------|-----------|----------|
| `bbox_xywh_to_xyxy` | (x, y, w, h) → (xmin, ymin, xmax, ymax) | COCO to internal format |
| `bbox_xyxy_to_xywh` | (xmin, ymin, xmax, ymax) → (x, y, w, h) | Internal to COCO format |
| `bbox_ratio_xywh_to_index_xyxy` | Ratio coords → Pixel coords | Normalized to absolute |
| `bbox_clip_xyxy` | Clip to image bounds | Validation and sanitization |

Sources: [multimodal/src/autogluon/multimodal/utils/object_detection.py:476-505](), [multimodal/src/autogluon/multimodal/utils/object_detection.py:584-613](), [multimodal/src/autogluon/multimodal/utils/object_detection.py:507-582](), [multimodal/src/autogluon/multimodal/utils/object_detection.py:615-659]()

### Class Label Management

The system infers class names from the data or uses provided class lists:

```python
# Get unique classes from DataFrame
class_names, category_ids = get_df_unique_classes(data)
# Returns: (["cat", "dog"], {"cat": 1, "dog": 2})
```

Sources: [multimodal/src/autogluon/multimodal/utils/object_detection.py:60-99]()

## Data Collation System

Title: Collation System for Batching Heterogeneous Data

The collation system in [multimodal/src/autogluon/multimodal/data/collator.py]() batches processed samples using modality-specific collators coordinated by `DictCollator`:

| Collator Class | Purpose | Typical Usage |
|----------------|---------|---------------|
| `PadCollator(pad_val)` | Pad sequences to max length in batch | Text token IDs, attention masks |
| `StackCollator()` | Stack tensors: `torch.stack(samples, dim=0)` | Labels, image counts, categorical codes |
| `TupleCollator()` | Stack each element of tuples separately | Multi-column categorical features |
| `ListCollator()` | Return list without batching | Object detection labels (variable length) |
| `DictCollator(collate_fns)` | Apply collator per key | Top-level orchestration |

**Collation Flow:**

```mermaid
graph TD
    subgraph "DataLoader"
        SAMPLES["List of sample dicts"]
        LOADER["DataLoader(collate_fn=...)"]
    end
    
    subgraph "get_collate_fn[get_collate_fn() Construction]"
        BUILD_FN["Build collate_fns dict"]
        IMG_COLL["ImageProcessor.collate_fn()"]
        TEXT_COLL["TextProcessor.collate_fn()"]
        CAT_COLL["CategoricalProcessor.collate_fn()"]
        NUM_COLL["NumericalProcessor.collate_fn()"]
    end
    
    subgraph "DictCollator_Execution[DictCollator Execution]"
        DICT_COLL["DictCollator(collate_fns)"]
        APPLY["Apply collator for each key"]
        BATCH_DICT["Batched dictionary"]
    end
    
    SAMPLES --> LOADER
    LOADER --> BUILD_FN
    
    BUILD_FN --> IMG_COLL
    BUILD_FN --> TEXT_COLL
    BUILD_FN --> CAT_COLL
    BUILD_FN --> NUM_COLL
    
    IMG_COLL --> DICT_COLL
    TEXT_COLL --> DICT_COLL
    CAT_COLL --> DICT_COLL
    NUM_COLL --> DICT_COLL
    
    DICT_COLL --> APPLY
    APPLY --> BATCH_DICT
```

**Example Collate Function Dict:**

```python
collate_fns = {
    'timm_image_image': PadCollator(pad_val=0),
    'timm_image_image_valid_num': StackCollator(),
    'hf_text_text_token_ids': PadCollator(pad_val=0),
    'hf_text_text_valid_length': StackCollator(),
    'categorical_mlp_categorical': TupleCollator(),
    'numerical_mlp_numerical': StackCollator(),
    'label': StackCollator()
}
```

Sources: [multimodal/src/autogluon/multimodal/data/collator.py:13-127](), [multimodal/src/autogluon/multimodal/data/utils.py:53-95]()

## PyTorch Lightning Integration

Title: BaseDataModule Integration with PyTorch Lightning

The `BaseDataModule` class in [multimodal/src/autogluon/multimodal/data/datamodule.py:13-231]() integrates the data processing pipeline with PyTorch Lightning's training framework:

```mermaid
graph TD
    subgraph "Initialization"
        INIT["__init__(df_preprocessor, data_processors, per_gpu_batch_size)"]
        STORE_DATA["Store train_data, val_data, test_data"]
    end
    
    subgraph "setup_stage[setup() Method]"
        SETUP["setup(stage)"]
        CREATE_DATASET["Create BaseDataset instances"]
        GET_COLLATE["Call get_collate_fn()"]
    end
    
    subgraph "DataLoader_Creation[DataLoader Creation]"
        TRAIN_DL["train_dataloader()"]
        VAL_DL["val_dataloader()"]
        TEST_DL["test_dataloader()"]
        PREDICT_DL["predict_dataloader()"]
    end
    
    subgraph "BaseDataset_Details[BaseDataset.__getitem__]"
        GETITEM["__getitem__(idx)"]
        GET_ROW["Get DataFrame row"]
        CALL_PROC["Call each data_processor.process_one_sample()"]
        MERGE["Merge outputs into single dict"]
    end
    
    subgraph "DataLoader_Config[DataLoader Configuration]"
        BATCH_SIZE["batch_size = per_gpu_batch_size"]
        NUM_WORKERS["num_workers from config"]
        PIN_MEM["pin_memory = True if GPU"]
        COLLATE_FN["collate_fn from get_collate_fn()"]
        SHUFFLE["shuffle = True for train"]
    end
    
    INIT --> STORE_DATA
    STORE_DATA --> SETUP
    SETUP --> CREATE_DATASET
    SETUP --> GET_COLLATE
    
    CREATE_DATASET --> TRAIN_DL
    CREATE_DATASET --> VAL_DL
    CREATE_DATASET --> TEST_DL
    CREATE_DATASET --> PREDICT_DL
    
    GET_COLLATE --> COLLATE_FN
    
    TRAIN_DL --> BATCH_SIZE
    TRAIN_DL --> NUM_WORKERS
    TRAIN_DL --> PIN_MEM
    TRAIN_DL --> COLLATE_FN
    TRAIN_DL --> SHUFFLE
    
    CREATE_DATASET --> GETITEM
    GETITEM --> GET_ROW
    GET_ROW --> CALL_PROC
    CALL_PROC --> MERGE
```

**Key Implementation Details:**

- **BaseDataset** [datamodule.py:234-290](): Wraps DataFrame and calls `data_processor.process_one_sample()` for each row
- **Collate Function**: Built via `get_collate_fn()` in [data/utils.py:53-95]() by aggregating each processor's `collate_fn()` method
- **DataLoader Configuration**: 
  - `num_workers`: From `config.env.num_workers` (0 disables multiprocessing)
  - `pin_memory`: Enabled if GPUs available
  - `persistent_workers`: True if `num_workers > 0`
  - `shuffle`: Only enabled for training DataLoader

Sources: [multimodal/src/autogluon/multimodal/data/datamodule.py:13-231](), [multimodal/src/autogluon/multimodal/data/dataset.py:13-151]()

## Utility Functions

The system provides several utility functions for common data processing tasks:

- **`data_to_df()`**: Converts various input formats to pandas DataFrames
- **`split_train_tuning_data()`**: Stratified train/validation splitting
- **`infer_scarcity_mode_by_data_size()`**: Determines few-shot vs normal training mode
- **`infer_dtypes_by_model_names()`**: Maps model types to supported data types

Sources: [multimodal/src/autogluon/multimodal/data/utils.py:631-707](), [multimodal/src/autogluon/multimodal/data/utils.py:760-808](), [multimodal/src/autogluon/multimodal/data/utils.py:709-728](), [multimodal/src/autogluon/multimodal/data/utils.py:731-757]()

---

# Page: Model Integration and PEFT

# Model Integration and PEFT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multimodal/src/autogluon/multimodal/constants.py](multimodal/src/autogluon/multimodal/constants.py)
- [multimodal/src/autogluon/multimodal/data/__init__.py](multimodal/src/autogluon/multimodal/data/__init__.py)
- [multimodal/src/autogluon/multimodal/data/infer_types.py](multimodal/src/autogluon/multimodal/data/infer_types.py)
- [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py](multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py)
- [multimodal/src/autogluon/multimodal/data/process_image.py](multimodal/src/autogluon/multimodal/data/process_image.py)
- [multimodal/src/autogluon/multimodal/models/mmdet_image.py](multimodal/src/autogluon/multimodal/models/mmdet_image.py)
- [multimodal/src/autogluon/multimodal/models/utils.py](multimodal/src/autogluon/multimodal/models/utils.py)
- [multimodal/src/autogluon/multimodal/predictor.py](multimodal/src/autogluon/multimodal/predictor.py)
- [multimodal/src/autogluon/multimodal/utils/__init__.py](multimodal/src/autogluon/multimodal/utils/__init__.py)
- [multimodal/src/autogluon/multimodal/utils/config.py](multimodal/src/autogluon/multimodal/utils/config.py)
- [multimodal/src/autogluon/multimodal/utils/mmcv.py](multimodal/src/autogluon/multimodal/utils/mmcv.py)
- [multimodal/src/autogluon/multimodal/utils/object_detection.py](multimodal/src/autogluon/multimodal/utils/object_detection.py)
- [multimodal/tests/unittests/others/test_matcher.py](multimodal/tests/unittests/others/test_matcher.py)
- [multimodal/tests/unittests/others/test_object_detection.py](multimodal/tests/unittests/others/test_object_detection.py)
- [multimodal/tests/unittests/predictor/test_predictor.py](multimodal/tests/unittests/predictor/test_predictor.py)

</details>



## Purpose and Scope

This document describes how AutoGluon MultiModal integrates external model libraries (HuggingFace Transformers, TIMM, MMDetection) and implements Parameter-Efficient Fine-Tuning (PEFT) techniques. It covers:

- Loading and configuring models from HuggingFace, TIMM, and MMDetection ecosystems
- PEFT strategies (LoRA, IA3, BitFit, NormFit) for efficient model adaptation
- Layer-wise learning rate assignment for fine-grained optimization control
- The OmegaConf-based configuration system for managing model settings and presets

For data preprocessing and modality handling, see [5.1](#5.1). For the overall MultiModalPredictor architecture, see [5](#5).

---

## Model Integration Architecture

AutoGluon MultiModal integrates three major model ecosystems through a unified abstraction layer. Each integration provides access to pre-trained models while maintaining a consistent interface.

### HuggingFace Integration

The HuggingFace Transformers library is integrated via the `get_hf_config_and_model()` function, which loads models using `AutoConfig` and `AutoModel`.

```mermaid
graph TB
    User["User Specifies<br/>checkpoint_name"]
    
    subgraph "HuggingFace Integration"
        GetHF["get_hf_config_and_model()<br/>models/utils.py:623-651"]
        AutoConf["AutoConfig.from_pretrained()"]
        AutoMod["AutoModel.from_pretrained()<br/>or AutoModel.from_config()"]
        Config["HF Config Object"]
        Model["HF Model Object"]
    end
    
    subgraph "Model Classes Using HF"
        HFText["HFAutoModelForTextPrediction<br/>hf_text model"]
        TFew["TFewModel<br/>t_few model"]
        Clip["CLIPModel<br/>clip model"]
        NERText["NERModel<br/>ner_text model"]
        DocTrans["DocumentTransformer<br/>document_transformer model"]
    end
    
    User --> GetHF
    GetHF --> AutoConf
    GetHF --> AutoMod
    AutoConf --> Config
    AutoMod --> Model
    Config --> Model
    
    GetHF --> HFText
    GetHF --> TFew
    GetHF --> Clip
    GetHF --> NERText
    GetHF --> DocTrans
    
    Model --> HFText
    Model --> TFew
    Model --> Clip
    Model --> NERText
    Model --> DocTrans
```

**Sources:**
- [multimodal/src/autogluon/multimodal/models/utils.py:623-651]()
- [multimodal/src/autogluon/multimodal/constants.py:294-309]()

The `get_hf_config_and_model()` function handles:
- Loading configurations from checkpoint names or local paths
- Supporting both pretrained and randomly initialized models
- Low CPU memory usage optimization via the `low_cpu_mem_usage` parameter
- Automatic model training mode activation

All HuggingFace-based models are identified by the `HF_MODELS` tuple: `(HF_TEXT, T_FEW, CLIP, NER_TEXT, DOCUMENT_TRANSFORMER)`.

### TIMM Integration

TIMM (PyTorch Image Models) provides vision model backbones through direct integration with `timm.create_model`.

```mermaid
graph TB
    User["User Specifies<br/>checkpoint_name"]
    
    subgraph "TIMM Integration"
        TimmCreate["timm.create_model()"]
        Pretrained["pretrained=True/False"]
        ModelConfig["Model Configuration"]
        TimmModel["TIMM Model Instance"]
    end
    
    subgraph "Image Processing"
        ImgSize["image_size"]
        ImgMean["image_mean<br/>IMAGENET_DEFAULT_MEAN"]
        ImgStd["image_std<br/>IMAGENET_DEFAULT_STD"]
        Normalize["Normalization Transform"]
    end
    
    subgraph "Model Usage"
        TimmImgModel["TimmAutoModelForImagePrediction<br/>timm_image model"]
    end
    
    User --> TimmCreate
    User --> Pretrained
    TimmCreate --> ModelConfig
    ModelConfig --> TimmModel
    Pretrained --> TimmModel
    
    TimmModel --> ImgSize
    TimmModel --> ImgMean
    TimmModel --> ImgStd
    ImgMean --> Normalize
    ImgStd --> Normalize
    
    TimmModel --> TimmImgModel
    Normalize --> TimmImgModel
```

**Sources:**
- [multimodal/src/autogluon/multimodal/models/utils.py:7-17]()
- [multimodal/src/autogluon/multimodal/constants.py:215-216]()

TIMM models are identified by the constant `TIMM_IMAGE = "timm_image"`. The integration extracts image preprocessing parameters (mean, std) from TIMM's pretrained configurations.

### MMDetection Integration

MMDetection provides object detection models through a more complex configuration system involving both checkpoint files and config files.

```mermaid
graph TB
    User["User Specifies<br/>checkpoint_name"]
    
    subgraph "MMDetection Loading - MMDetAutoModelForObjectDetection"
        GetCkpt["_get_checkpoint_and_config_file()<br/>mmdet_image.py:180-272"]
        AGCustom["AG_CUSTOM_MODELS<br/>Custom model registry"]
        MimDL["mimdownload()<br/>OpenMMLab downloader"]
        CkptFile["checkpoint_file<br/>.pth weights"]
        ConfigFile["config_file<br/>.py config"]
    end
    
    subgraph "Model Building"
        LoadConf["_load_config()<br/>mmengine.Config.fromfile()"]
        Config["mmdet Config Object"]
        UpdateCls["_update_classes()<br/>Update num_classes"]
        BuildModel["MODELS.build()<br/>mmdet.registry.MODELS"]
        LoadCkpt["load_checkpoint()"]
        Model["MMDet Model"]
    end
    
    subgraph "Data Preprocessing"
        DataPreproc["data_preprocessor<br/>MODELS.build()"]
        SetDevice["set_data_preprocessor_device()"]
    end
    
    User --> GetCkpt
    GetCkpt --> AGCustom
    GetCkpt --> MimDL
    AGCustom --> CkptFile
    AGCustom --> ConfigFile
    MimDL --> CkptFile
    MimDL --> ConfigFile
    
    ConfigFile --> LoadConf
    LoadConf --> Config
    Config --> UpdateCls
    UpdateCls --> BuildModel
    BuildModel --> Model
    CkptFile --> LoadCkpt
    LoadCkpt --> Model
    
    Config --> DataPreproc
    DataPreproc --> SetDevice
```

**Sources:**
- [multimodal/src/autogluon/multimodal/models/mmdet_image.py:30-94]()
- [multimodal/src/autogluon/multimodal/models/mmdet_image.py:180-272]()
- [multimodal/src/autogluon/multimodal/models/mmdet_image.py:273-283]()

The MMDetection integration manages:
- Custom model registry (`AG_CUSTOM_MODELS`) for AutoGluon-curated models
- Automatic download via OpenMMLab's MIM tool
- Configuration file parsing and class number updates
- Separate data preprocessor management
- Device synchronization between model and preprocessor

MMDetection models are identified by constants in `MMLAB_MODELS = (MMDET_IMAGE, MMOCR_TEXT_DET, MMOCR_TEXT_RECOG)`.

---

## Parameter-Efficient Fine-Tuning (PEFT)

PEFT techniques enable efficient adaptation of large pretrained models by training only a small subset of parameters. AutoGluon MultiModal supports multiple PEFT strategies.

### PEFT Strategy Overview

The framework supports two categories of PEFT strategies:

| Strategy | Type | Parameters Modified | Description |
|----------|------|---------------------|-------------|
| **LoRA** | Additive | New low-rank matrices | Adds trainable rank decomposition matrices |
| **IA3** | Additive | New scaling vectors | Injects learned scaling vectors |
| **IA3-LoRA** | Additive | Both IA3 + LoRA | Combines both techniques |
| **ConvLoRA** | Additive | Conv + LoRA | Convolutional LoRA variant |
| **BitFit** | Non-additive | Bias parameters only | Trains only bias terms |
| **NormFit** | Non-additive | Normalization layers | Trains only norm layers |

**Sources:**
- [multimodal/src/autogluon/multimodal/constants.py:254-283]()

### PEFT Implementation Flow

```mermaid
graph TB
    subgraph "PEFT Configuration"
        UserPEFT["User sets<br/>optim.peft='lora'"]
        PEFTConst["PEFT_STRATEGIES<br/>constants.py:283"]
    end
    
    subgraph "Model Initialization"
        CreateModel["Model.__init__()"]
        CheckPEFT["Check if peft in<br/>PEFT_ADDITIVE_STRATEGIES"]
    end
    
    subgraph "PEFT Injection - inject_adaptation_to_linear_layer()"
        FindLinear["Find nn.Linear layers<br/>via named_modules()"]
        ApplyFilter["Apply module_filter<br/>and layer_filter"]
        CreateAdapt["create_adaptation()<br/>models/utils.py:485-533"]
        
        subgraph "Adaptation Types"
            LoRALayer["LoRALinear<br/>adaptation_layers.py"]
            IA3Layer["IA3Linear<br/>adaptation_layers.py"]
            IA3LoRALayer["IA3LoRALinear<br/>adaptation_layers.py"]
            ConvLoRALayer["ConvLoRALinear<br/>adaptation_layers.py"]
        end
        
        ReplaceLayer["Replace nn.Linear<br/>with adaptation layer"]
    end
    
    subgraph "Parameter Freezing"
        FreezeBase["Freeze base model<br/>requires_grad=False"]
        UnfreezeAdapt["Unfreeze PEFT params<br/>requires_grad=True"]
    end
    
    UserPEFT --> CreateModel
    PEFTConst --> CheckPEFT
    CreateModel --> CheckPEFT
    CheckPEFT -->|additive| FindLinear
    CheckPEFT -->|non-additive| FreezeBase
    
    FindLinear --> ApplyFilter
    ApplyFilter --> CreateAdapt
    CreateAdapt --> LoRALayer
    CreateAdapt --> IA3Layer
    CreateAdapt --> IA3LoRALayer
    CreateAdapt --> ConvLoRALayer
    LoRALayer --> ReplaceLayer
    IA3Layer --> ReplaceLayer
    IA3LoRALayer --> ReplaceLayer
    ConvLoRALayer --> ReplaceLayer
    
    ReplaceLayer --> FreezeBase
    FreezeBase --> UnfreezeAdapt
```

**Sources:**
- [multimodal/src/autogluon/multimodal/models/utils.py:485-533]()
- [multimodal/src/autogluon/multimodal/models/utils.py:536-594]()

### LoRA Implementation

LoRA (Low-Rank Adaptation) decomposes weight updates into two smaller matrices. For a linear layer with weight `W`, LoRA adds:

`ΔW = B × A`

where `A` has shape `(d, r)` and `B` has shape `(r, k)`, with `r << min(d, k)`.

The `create_adaptation()` function creates LoRA layers based on the specified strategy:

```mermaid
graph LR
    subgraph "create_adaptation() - models/utils.py:485-533"
        Input["peft strategy<br/>layer: nn.Linear<br/>lora_r, lora_alpha"]
        
        CheckType{"Check peft type"}
        
        IA3LoRA["IA3LoRALinear<br/>Combined IA3+LoRA"]
        ConvLoRA["ConvLoRALinear<br/>Conv expert routing"]
        IA3Only["IA3Linear<br/>Scaling only"]
        LoRAOnly["LoRALinear<br/>Low-rank only"]
        
        Output["Adaptation Layer<br/>with original weights"]
    end
    
    Input --> CheckType
    CheckType -->|"'ia3_lora'" in peft| IA3LoRA
    CheckType -->|"'conv_lora'" in peft| ConvLoRA
    CheckType -->|"'ia3'" in peft| IA3Only
    CheckType -->|"'lora'" in peft| LoRAOnly
    
    IA3LoRA --> Output
    ConvLoRA --> Output
    IA3Only --> Output
    LoRAOnly --> Output
```

**Sources:**
- [multimodal/src/autogluon/multimodal/models/utils.py:485-533]()
- [multimodal/src/autogluon/multimodal/models/adaptation_layers.py:59]()

Key parameters:
- `lora_r`: Rank of the low-rank decomposition (typical values: 4, 8, 16)
- `lora_alpha`: Scaling factor for the LoRA updates (often set equal to `lora_r`)
- `filter`: List of layer name patterns to apply LoRA to (e.g., `["query", "value"]`)
- `module_filter`: List of module name patterns (e.g., `[".*attention.*"]`)

### BitFit and NormFit

Non-additive strategies modify training behavior rather than model structure:

- **BitFit**: Sets `requires_grad=False` for all parameters except bias terms
- **NormFit**: Sets `requires_grad=False` for all parameters except normalization layers (LayerNorm, BatchNorm)

These strategies are applied during optimizer setup by filtering trainable parameters.

**Sources:**
- [multimodal/src/autogluon/multimodal/constants.py:279-282]()

---

## Layer-wise Learning Rates

Layer-wise learning rate decay allows different layers to use different learning rates, typically with lower rates for earlier layers. This is crucial for effective fine-tuning of pretrained models.

### Layer ID Assignment

The `assign_layer_ids()` function assigns integer IDs to model layers, where higher IDs correspond to layers closer to the input (earlier in the network).

```mermaid
graph TB
    subgraph "Layer ID Assignment - assign_layer_ids()"
        Input["Model parameter names"]
        
        GroupParams["group_param_names()<br/>models/utils.py:219-299"]
        
        subgraph "Layer Grouping"
            PreEncoder["pre_encoder_names<br/>Embedding, input layers"]
            Encoder["encoder_names<br/>Transformer blocks"]
            PostEncoder["post_encoder_names<br/>Head, output layers"]
        end
        
        AssignEnc["assign_encoder_layer_ids()<br/>models/utils.py:107-155"]
        AssignPre["assign_non_encoder_layer_ids()<br/>layer_id=0"]
        AssignPost["assign_non_encoder_layer_ids()<br/>layer_id=max+1"]
        
        Reverse["reverse_layer_ids()<br/>models/utils.py:302-333"]
        
        Output["name_to_id mapping<br/>Higher ID = Closer to input"]
    end
    
    Input --> GroupParams
    GroupParams --> PreEncoder
    GroupParams --> Encoder
    GroupParams --> PostEncoder
    
    PreEncoder --> AssignPre
    Encoder --> AssignEnc
    PostEncoder --> AssignPost
    
    AssignPre --> Reverse
    AssignEnc --> Reverse
    AssignPost --> Reverse
    
    Reverse --> Output
```

**Sources:**
- [multimodal/src/autogluon/multimodal/models/utils.py:336-403]()
- [multimodal/src/autogluon/multimodal/models/utils.py:107-155]()
- [multimodal/src/autogluon/multimodal/models/utils.py:302-333]()

### Encoder Layer Detection

The system identifies encoder layers by detecting digits in parameter names, since encoders are typically wrapped in `nn.Sequential` or `nn.ModuleList`:

```python
# Example parameter names:
"model.encoder.layer.0.attention.self.query.weight"  # Layer 0
"model.encoder.layer.1.attention.self.query.weight"  # Layer 1
"model.encoder.layer.11.output.dense.weight"         # Layer 11
```

The `assign_encoder_layer_ids()` function increments layer IDs when the detected digit changes, grouping layers by their position in the encoder stack.

**Sources:**
- [multimodal/src/autogluon/multimodal/models/utils.py:107-155]()

### Layer ID Reversal

After initial assignment, IDs are reversed so that:
- **Input-adjacent layers** receive the **highest IDs**
- **Output-adjacent layers** receive the **lowest IDs** (typically 0)

This ordering enables layer-wise learning rate decay where `lr_layer = base_lr × decay^layer_id`, causing earlier layers to train more slowly.

**Sources:**
- [multimodal/src/autogluon/multimodal/models/utils.py:302-333]()

---

## Configuration System

AutoGluon MultiModal uses OmegaConf for hierarchical configuration management, supporting YAML files, dictionaries, and command-line style overrides.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "Configuration Sources"
        BasicConf["get_basic_config()<br/>Default configs"]
        Presets["get_presets()<br/>Quality presets"]
        UserConfig["User config dict<br/>or YAML paths"]
        Overrides["User overrides<br/>Dotlist or dict"]
    end
    
    subgraph "get_config() - utils/config.py:103-200"
        GetDefault["get_default_config()<br/>Load base configs"]
        
        subgraph "Merge Process"
            Merge1["OmegaConf.merge()<br/>base + presets"]
            Merge2["apply_omegaconf_overrides()<br/>+ user overrides"]
        end
        
        Customize["customize_model_names()<br/>Handle model.names"]
        Verify["verify_model_names()<br/>Validate config"]
        
        FinalConf["Final DictConfig"]
    end
    
    BasicConf --> GetDefault
    UserConfig --> GetDefault
    GetDefault --> Merge1
    Presets --> Merge1
    Merge1 --> Customize
    Overrides --> Customize
    Customize --> Merge2
    Merge2 --> Verify
    Verify --> FinalConf
```

**Sources:**
- [multimodal/src/autogluon/multimodal/utils/config.py:103-200]()
- [multimodal/src/autogluon/multimodal/utils/config.py:53-100]()

### Configuration Keys

The configuration is organized into four main sections:

| Key | Purpose | Example Settings |
|-----|---------|------------------|
| **model** | Model architecture | `names`, checkpoint names, model-specific params |
| **data** | Data processing | Image/text preprocessing, batch size |
| **optim** | Optimization | Learning rate, epochs, PEFT, loss function |
| **env** | Environment | GPU count, workers, paths |

**Sources:**
- [multimodal/src/autogluon/multimodal/constants.py:227-234]()

### Presets

Presets provide curated hyperparameter configurations for different quality/speed tradeoffs:

| Preset | Description | Typical Use |
|--------|-------------|-------------|
| `default` | Balanced quality/speed | General purpose |
| `medium_quality` | Faster training | Quick experiments |
| `high_quality` | Better accuracy | Production |
| `best_quality` | Maximum accuracy | Competition |

Each quality level has an HPO variant (e.g., `best_quality_hpo`) that includes hyperparameter search spaces.

**Sources:**
- [multimodal/src/autogluon/multimodal/constants.py:361-366]()
- [multimodal/src/autogluon/multimodal/utils/presets.py]()

### Override Syntax

Users can override any configuration parameter using three formats:

**1. Dotlist String:**
```python
"model.hf_text.checkpoint_name=bert-base-uncased optim.learning_rate=1e-4"
```

**2. List of Strings:**
```python
[
    "model.hf_text.checkpoint_name=bert-base-uncased",
    "optim.learning_rate=1e-4"
]
```

**3. Dictionary:**
```python
{
    "model.hf_text.checkpoint_name": "bert-base-uncased",
    "optim.learning_rate": 1e-4
}
```

The `parse_dotlist_conf()` function converts all formats to a unified dictionary representation.

**Sources:**
- [multimodal/src/autogluon/multimodal/utils/config.py:396-448]()

### Model Name Customization

The `customize_model_names()` function allows users to instantiate multiple instances of the same model type with different configurations:

```mermaid
graph LR
    subgraph "customize_model_names() - utils/config.py:263-331"
        Input["model.names=['hf_text_1', 'hf_text_2']"]
        
        GetPrefix["get_name_prefix()<br/>Extract base type"]
        
        CopyConf["Copy base config<br/>config.hf_text"]
        
        CreateNew["Create new configs<br/>config.hf_text_1<br/>config.hf_text_2"]
        
        UpdateNames["Update config.names<br/>to new names"]
        
        Output["Customized config"]
    end
    
    Input --> GetPrefix
    GetPrefix --> CopyConf
    CopyConf --> CreateNew
    CreateNew --> UpdateNames
    UpdateNames --> Output
```

**Sources:**
- [multimodal/src/autogluon/multimodal/utils/config.py:263-331]()
- [multimodal/src/autogluon/multimodal/utils/config.py:233-261]()

This enables use cases like:
- Multiple text encoders with different checkpoints
- Ensemble of TIMM models with varied architectures
- Different PEFT configurations for query/response models in matching tasks

---

## Model Utilities

### Model Head Extraction

The `get_model_head()` function extracts a model's classification/regression head, handling various naming conventions:

```python
# Tries in order: head, last_linear, fc, classifier
# Then checks if the returned object has an 'fc' attribute
```

**Sources:**
- [multimodal/src/autogluon/multimodal/models/utils.py:596-621]()

### Postprocessing Functions

The `get_model_postprocess_fn()` function returns appropriate output transformations based on problem type:

| Problem Type | Loss Function | Postprocess |
|--------------|---------------|-------------|
| Regression | BCEWithLogitsLoss | Sigmoid activation |
| Semantic Segmentation | Mask2FormerLoss | Multi-class inference |
| Semantic Segmentation | Other | Sigmoid activation |

**Sources:**
- [multimodal/src/autogluon/multimodal/models/utils.py:723-748]()
- [multimodal/src/autogluon/multimodal/models/utils.py:654-721]()

### Column Features Extraction

The `get_column_features()` function extracts features for individual DataFrame columns from batched model outputs:

```mermaid
graph TB
    subgraph "get_column_features() - models/utils.py:406-482"
        Input["features: (batch, n_tokens, dim)<br/>batch: column indices"]
        
        IterCols["Iterate over columns"]
        
        GetIndices["Extract column indices<br/>start_idx, end_idx"]
        
        CheckValid{"end_idx > start_idx?"}
        
        AvgFeats["Mean pool features<br/>features[i, start:end].mean()"]
        ZeroFeats["Create zero features"]
        
        SetMask["Set mask=1<br/>for valid features"]
        ZeroMask["Set mask=0<br/>for zero features"]
        
        Stack["Stack column features<br/>(batch, dim)"]
        
        JointCLS["Optional: Use CLS token<br/>for joint columns"]
        
        Output["column_features dict<br/>feature_masks dict"]
    end
    
    Input --> IterCols
    IterCols --> GetIndices
    GetIndices --> CheckValid
    CheckValid -->|Yes| AvgFeats
    CheckValid -->|No| ZeroFeats
    AvgFeats --> SetMask
    ZeroFeats --> ZeroMask
    SetMask --> Stack
    ZeroMask --> Stack
    Stack --> JointCLS
    JointCLS --> Output
```

**Sources:**
- [multimodal/src/autogluon/multimodal/models/utils.py:406-482]()

This utility handles:
- Multi-image columns (averaging features across images)
- Multi-text columns (averaging features across tokens)
- Invalid/missing data (zero features with mask=0)
- Joint column features using CLS tokens

### Standalone Model Saving

The `save_pretrained_model_configs()` function saves HuggingFace model configurations locally for offline deployment:

```python
# Saves to: path/{model_prefix}/config.json
# Updates checkpoint_name to: local://{model_prefix}
```

This enables loading models without internet access during inference.

**Sources:**
- [multimodal/src/autogluon/multimodal/utils/config.py:334-369]()
- [multimodal/src/autogluon/multimodal/utils/config.py:372-393]()

---

## Usage Examples

### Applying LoRA to HuggingFace Model

```python
predictor = MultiModalPredictor(
    label="label",
    problem_type="multiclass"
)

predictor.fit(
    train_data=df,
    hyperparameters={
        "model.hf_text.checkpoint_name": "bert-base-uncased",
        "optim.peft": "lora",  # Enable LoRA
        "optim.lora_r": 8,
        "optim.lora_alpha": 8,
        "optim.max_epochs": 5
    }
)
```

### Using Multiple PEFT Strategies

```python
# BitFit: Train only bias parameters
hyperparameters = {"optim.peft": "bit_fit"}

# NormFit: Train only normalization layers
hyperparameters = {"optim.peft": "norm_fit"}

# IA3: Inject scaling vectors
hyperparameters = {"optim.peft": "ia3"}

# Combined IA3-LoRA
hyperparameters = {"optim.peft": "ia3_lora"}
```

### Custom Model Configuration

```python
predictor.fit(
    train_data=df,
    hyperparameters={
        "model.names": ["hf_text_query", "hf_text_response"],
        "model.hf_text_query.checkpoint_name": "bert-base-uncased",
        "model.hf_text_response.checkpoint_name": "roberta-base",
    }
)
```

### MMDetection Model Loading

```python
predictor = MultiModalPredictor(
    problem_type="object_detection",
    hyperparameters={
        "model.mmdet_image.checkpoint_name": "yolox_s",
        "model.mmdet_image.frozen_layers": ["backbone"]
    }
)
```

**Sources:**
- [multimodal/tests/unittests/predictor/test_predictor.py:49-260]()
- [multimodal/tests/unittests/others/test_object_detection.py:36-76]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflow_scripts/run_benchmark.sh](.github/workflow_scripts/run_benchmark.sh)
- [.github/workflow_scripts/version_diff.sh](.github/workflow_scripts/version_diff.sh)
- [.github/workflows/benchmark-command.yml](.github/workflows/benchmark-command.yml)
- [.github/workflows/benchmark_master.yml](.github/workflows/benchmark_master.yml)
- [.github/workflows/continuous_integration.yml](.github/workflows/continuous_integration.yml)
- [.github/workflows/continuous_integration_multigpu.yaml](.github/workflows/continuous_integration_multigpu.yaml)
- [.github/workflows/platform_tests-command.yml](.github/workflows/platform_tests-command.yml)
- [.github/workflows/pypi_release.yml](.github/workflows/pypi_release.yml)
- [.github/workflows/pythonpublish.yml](.github/workflows/pythonpublish.yml)
- [.github/workflows/pythonpublish_testpypi.yml](.github/workflows/pythonpublish_testpypi.yml)
- [.github/workflows/slash_command_dispatch.yml](.github/workflows/slash_command_dispatch.yml)
- [CI/bench/evaluate.py](CI/bench/evaluate.py)
- [CI/bench/generate_amlb_user_dir.sh](CI/bench/generate_amlb_user_dir.sh)
- [CI/bench/generate_bench_config.sh](CI/bench/generate_bench_config.sh)
- [CI/bench/generate_framework.py](CI/bench/generate_framework.py)
- [CI/bench/multimodal/custom_user_dir/multimodal_constraints.yaml](CI/bench/multimodal/custom_user_dir/multimodal_constraints.yaml)
- [CI/bench/multimodal/custom_user_dir/multimodal_frameworks_template.yaml](CI/bench/multimodal/custom_user_dir/multimodal_frameworks_template.yaml)
- [CI/bench/tabular/amlb_user_dir/benchmarks/tabular_full.yaml](CI/bench/tabular/amlb_user_dir/benchmarks/tabular_full.yaml)
- [CI/bench/tabular/amlb_user_dir/benchmarks/tabular_small.yaml](CI/bench/tabular/amlb_user_dir/benchmarks/tabular_small.yaml)
- [CI/bench/tabular/amlb_user_dir/benchmarks/tabular_test.yaml](CI/bench/tabular/amlb_user_dir/benchmarks/tabular_test.yaml)
- [CI/bench/timeseries/amlb_user_dir/frameworks_template.yaml](CI/bench/timeseries/amlb_user_dir/frameworks_template.yaml)
- [autogluon/setup.py](autogluon/setup.py)
- [common/src/autogluon/common/utils/try_import.py](common/src/autogluon/common/utils/try_import.py)
- [core/setup.py](core/setup.py)
- [core/src/autogluon/core/_setup_utils.py](core/src/autogluon/core/_setup_utils.py)
- [features/setup.py](features/setup.py)
- [multimodal/setup.py](multimodal/setup.py)
- [pyproject.toml](pyproject.toml)
- [tabular/setup.py](tabular/setup.py)

</details>



This document provides comprehensive guidance for developers contributing to the AutoGluon project. It covers development environment setup, code contribution workflows, testing procedures, and project-specific standards. This page focuses on the practical aspects of contributing code, reporting issues, and following project conventions.

For detailed information about the CI/CD pipeline and automated testing infrastructure, see [CI/CD and Testing Infrastructure](#7.1). For package structure and build system details, see [Package Management and Build System](#7.2).

## Overview and Getting Started

AutoGluon welcomes contributions ranging from bug fixes to new features and model implementations. The project maintains high standards for code quality, cross-platform compatibility, and comprehensive testing.

### Development Environment Requirements

The development environment requires specific Python versions and follows a modular installation approach:

- **Python Versions**: 3.9, 3.10, 3.11, or 3.12
- **Primary Platform**: Linux (recommended for development)
- **Cross-Platform Support**: Windows and MacOS supported
- **Installation Method**: Source installation via development setup

**Development Workflow Overview**

```mermaid
graph TD
    subgraph "Developer Setup"
        DEV["Developer"] --> FORK["Fork Repository"]
        FORK --> CLONE["Clone to Local"]
        CLONE --> VENV["Create virtualenv"]
        VENV --> INSTALL["Install from Source"]
    end
    
    subgraph "Code Development"
        INSTALL --> MODIFY["Modify Source Code"]
        MODIFY --> STYLE["Run Style Checks"]
        STYLE --> TEST["Run Unit Tests"]
        TEST --> COMMIT["Commit Changes"]
    end
    
    subgraph "Contribution Process"
        COMMIT --> PR["Create Pull Request"]
        PR --> CI["Automated CI/CD"]
        CI --> REVIEW["Code Review"]
        REVIEW --> MERGE["Merge to master"]
    end
    
    subgraph "Quality Gates"
        STYLE --> RUFF["ruff format/check"]
        CI --> PLATFORM["Platform Tests"]
        CI --> BENCHMARK["Benchmarking"]
        PLATFORM --> BATCH["AWS Batch Jobs"]
        BENCHMARK --> BATCH
    end

    RUFF --> PR
    BATCH --> REVIEW
```

Sources: [CONTRIBUTING.md:1-158]()

## Code Contribution Workflow

### Repository Structure and Branching

Contributors work against the `master` branch and follow a standard GitHub fork-and-pull-request workflow. The modular structure requires understanding of package dependencies.

**Module Contribution Flow**

```mermaid
graph TB
    subgraph "AutoGluon Modules"
        COMMON["autogluon.common"] --> CORE["autogluon.core"]
        COMMON --> FEATURES["autogluon.features"]
        CORE --> TABULAR["autogluon.tabular"]
        CORE --> MULTIMODAL["autogluon.multimodal"]
        CORE --> TIMESERIES["autogluon.timeseries"]
        FEATURES --> TABULAR
        COMMON --> EDA["autogluon.eda"]
    end
    
    subgraph "Development Areas"
        MODELS["Model Contributions"] --> TABULAR
        MODELS --> MULTIMODAL
        MODELS --> TIMESERIES
        
        FEATURES_DEV["Feature Engineering"] --> FEATURES
        CORE_DEV["Core Infrastructure"] --> CORE
        UTILS["Utilities & Tools"] --> COMMON
    end
    
    subgraph "Testing Requirements"
        TABULAR --> TAB_TESTS["tabular/tests"]
        MULTIMODAL --> MM_TESTS["multimodal/tests"]
        TIMESERIES --> TS_TESTS["timeseries/tests"]
        CORE --> CORE_TESTS["core/tests"]
        FEATURES --> FEAT_TESTS["features/tests"]
        COMMON --> COMMON_TESTS["common/tests"]
    end
    
    subgraph "Style Enforcement"
        TIMESERIES --> RUFF_TS["ruff format timeseries"]
        COMMON --> RUFF_COMMON["ruff format common"]
        FEATURES --> RUFF_FEAT["ruff format features"]
    end
```

Sources: [CONTRIBUTING.md:27-41](), [CONTRIBUTING.md:56-65]()

### Pull Request Process

The contribution process follows these specific steps:

1. **Pre-contribution Checks**:
   - Work against latest `master` branch
   - Check existing open and recently merged pull requests
   - Open issue for significant work discussion

2. **Code Modification Guidelines**:
   - Focus on specific changes without unnecessary reformatting
   - Maintain cross-platform compatibility
   - Avoid introducing additional dependencies

3. **Quality Assurance**:
   - Follow PEP8 style guidelines
   - Run style checks using `ruff`
   - Add unit tests for new functionality
   - Update affected documentation and examples

Sources: [CONTRIBUTING.md:24-41](), [CONTRIBUTING.md:43-109]()

## Code Standards and Style Guidelines

### Style Enforcement

The project uses `ruff` for code formatting and import organization. Style checks are enforced selectively across modules:

```bash
# Check formatting and import order (safe to run)
for dir in "timeseries" "common" "features"; do
  ruff format --diff $dir
  ruff check --select I $dir
done

# Apply formatting changes
for dir in "timeseries" "common" "features"; do
  ruff format $dir
  ruff check --fix --select I $dir
done
```

### Dependency Management

The project actively works to reduce external dependencies:

- **Lazy Imports**: Use [`try_import.py`](common/src/autogluon/common/utils/try_import.py) for optional dependencies
- **Minimal Dependencies**: Avoid introducing new 3rd party packages except for model contributions
- **Cross-Platform Compatibility**: Ensure changes work across Linux, Windows, and MacOS

Sources: [CONTRIBUTING.md:48-52](), [CONTRIBUTING.md:67-89]()

## Testing Infrastructure

### Unit Testing Strategy

Testing follows a fast-execution principle with specific requirements:

- **Quick Execution**: Train models on small data subsamples
- **Low Resource Usage**: Use minimal training iterations and time limits
- **Modular Testing**: Test specific components in isolation

```bash
# Run specific test
python3 -m pytest path_to_file::test_mytest

# Run all tests in file
python3 -m pytest path_to_file

# Run module test suites (time-intensive)
pytest common/tests
pytest core/tests
pytest features/tests
pytest tabular/tests
pytest multimodal/tests
pytest timeseries/tests
```

### Development Testing Approach

Instead of running full test suites locally, contributors typically:

1. Test changes using modified [`examples/`](examples/) scripts
2. Verify tutorial notebooks still function
3. Test on multiple datasets to ensure accuracy preservation
4. Submit pull requests for automated CI testing

Sources: [CONTRIBUTING.md:56-66](), [CONTRIBUTING.md:91-103]()

## Issue Reporting and Feature Requests

### Bug Reporting Requirements

When filing issues, include comprehensive information:

- **Reproducible Test Case**: Clear steps to reproduce the issue
- **Version Information**: AutoGluon version, PyTorch version
- **Environment Details**: OS, deployment configuration, modifications
- **Fresh Environment**: Ideally reproduce in clean virtualenv

### Feature Request Process

For significant new features:

1. **Discussion Required**: Open issue before implementation
2. **Design Alignment**: Must fit overall philosophy and user interests
3. **Maintenance Consideration**: Evaluate ongoing maintenance overhead

Sources: [CONTRIBUTING.md:10-23](), [CONTRIBUTING.md:29]()

## Model Contributions

### Tabular Model Contributions

New tabular models have stringent acceptance criteria:

**Model Contribution Process**

```mermaid
graph TD
    subgraph "Contribution Requirements"
        TUTORIAL["Custom Model Tutorial"] --> BASE["AbstractModel Base"]
        BASE --> IMPLEMENTATION["Model Implementation"]
        IMPLEMENTATION --> TESTS["Unit Tests"]
    end
    
    subgraph "Evaluation Process"
        TESTS --> REVIEW["Developer Review"]
        REVIEW --> BENCHMARK["Extensive Benchmarking"]
        BENCHMARK --> MANUAL["Manual Evaluation"]
        MANUAL --> INTERPRETATION["Result Interpretation"]
    end
    
    subgraph "Acceptance Criteria"
        INTERPRETATION --> VALUE["Substantial Value Add"]
        VALUE --> MAINTENANCE["Maintenance Burden Assessment"]
        MAINTENANCE --> DECISION["Acceptance Decision"]
    end
    
    subgraph "Timeline Expectations"
        DECISION --> MONTHS["Months of Review"]
        MONTHS --> POSSIBLE["Possible Rejection"]
        POSSIBLE --> AUTOMATION["Future Automation (2025)"]
    end
```

**Key Requirements**:
- **High Bar**: Very high acceptance threshold
- **Value Demonstration**: Substantial improvement over existing models
- **Maintenance Impact**: Consider long-term support burden
- **Benchmarking**: Extensive automated and manual testing
- **Timeline**: Often months before potential merger

Sources: [CONTRIBUTING.md:113-122]()

## Maintainer-Specific Operations

### Platform Testing

For repository maintainers with write access:

**Platform Test Trigger Process**:
1. Ensure PR branch originates from `autogluon/autogluon` repository
2. Comment `/platform_tests` on pull request
3. Tests run across Linux, MacOS, Windows for all Python versions

### Automated Benchmarking

Maintainers can trigger computational benchmarking:

```bash
# Tabular benchmarking
/benchmark module=tabular preset=tabular_best benchmark=tabular_full time_limit=1h

# Multimodal benchmarking  
/benchmark module=multimodal preset=multimodal_best benchmark=automm-image time_limit=g4_12x
```

**Usage Guidelines**:
- Only for performance-impacting changes
- Computationally intensive operations
- Requires careful justification

Sources: [CONTRIBUTING.md:137-152]()

## Security and Licensing

### Security Vulnerability Reporting

Security issues require special handling:

- **Private Reporting**: Use [AWS vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/)
- **No Public Issues**: Do not create public GitHub issues for security vulnerabilities
- **Direct Contact**: Contact `opensource-codeofconduct@amazon.com` for questions

### Licensing Requirements

- **License**: Apache 2.0 license applies to all contributions
- **CLA**: Contributor License Agreement may be required for larger changes
- **Confirmation**: Contributors must confirm licensing compliance

Sources: [CONTRIBUTING.md:129-131](), [CONTRIBUTING.md:153-158]()

## Documentation and Examples

### Documentation Updates

Code changes require corresponding documentation updates:

- **Existing Documentation**: Update affected tutorials and examples
- **New Features**: Add comprehensive documentation
- **Tutorial Contributions**: Create Jupyter notebooks (`.ipynb`) in [`docs/tutorials/`](docs/tutorials/)
- **Example Scripts**: Modify [`examples/`](examples/) for testing

### Documentation Build System

The documentation system uses specific dependencies and build tools:

```yaml
# Documentation dependencies
dependencies:
  - python=3.10
  - pip
  - pip:
    - ruff
    - sphinx
    - furo
    - myst_parser
    - myst-nb
    - sphinx-material
    - sphinx-togglebutton
    - sphinx-copybutton
    - sphinx-design
    - sphinx-inline-tabs
    - sphinxcontrib-googleanalytics
```

Sources: [CONTRIBUTING.md:104-107](), [docs/build.yml:1-16]()

---

# Page: CI/CD and Testing Infrastructure

# CI/CD and Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflow_scripts/run_benchmark.sh](.github/workflow_scripts/run_benchmark.sh)
- [.github/workflow_scripts/version_diff.sh](.github/workflow_scripts/version_diff.sh)
- [.github/workflows/benchmark-command.yml](.github/workflows/benchmark-command.yml)
- [.github/workflows/benchmark_master.yml](.github/workflows/benchmark_master.yml)
- [.github/workflows/continuous_integration.yml](.github/workflows/continuous_integration.yml)
- [.github/workflows/continuous_integration_multigpu.yaml](.github/workflows/continuous_integration_multigpu.yaml)
- [.github/workflows/platform_tests-command.yml](.github/workflows/platform_tests-command.yml)
- [.github/workflows/pypi_release.yml](.github/workflows/pypi_release.yml)
- [.github/workflows/pythonpublish.yml](.github/workflows/pythonpublish.yml)
- [.github/workflows/pythonpublish_testpypi.yml](.github/workflows/pythonpublish_testpypi.yml)
- [.github/workflows/slash_command_dispatch.yml](.github/workflows/slash_command_dispatch.yml)
- [CI/bench/evaluate.py](CI/bench/evaluate.py)
- [CI/bench/generate_amlb_user_dir.sh](CI/bench/generate_amlb_user_dir.sh)
- [CI/bench/generate_bench_config.sh](CI/bench/generate_bench_config.sh)
- [CI/bench/generate_framework.py](CI/bench/generate_framework.py)
- [CI/bench/multimodal/custom_user_dir/multimodal_constraints.yaml](CI/bench/multimodal/custom_user_dir/multimodal_constraints.yaml)
- [CI/bench/multimodal/custom_user_dir/multimodal_frameworks_template.yaml](CI/bench/multimodal/custom_user_dir/multimodal_frameworks_template.yaml)
- [CI/bench/tabular/amlb_user_dir/benchmarks/tabular_full.yaml](CI/bench/tabular/amlb_user_dir/benchmarks/tabular_full.yaml)
- [CI/bench/tabular/amlb_user_dir/benchmarks/tabular_small.yaml](CI/bench/tabular/amlb_user_dir/benchmarks/tabular_small.yaml)
- [CI/bench/tabular/amlb_user_dir/benchmarks/tabular_test.yaml](CI/bench/tabular/amlb_user_dir/benchmarks/tabular_test.yaml)
- [CI/bench/timeseries/amlb_user_dir/frameworks_template.yaml](CI/bench/timeseries/amlb_user_dir/frameworks_template.yaml)

</details>



## Purpose and Scope

This document describes AutoGluon's continuous integration, continuous deployment, and automated testing infrastructure. It covers the GitHub Actions workflows, AWS Batch integration for heavy workloads, the slash command system for on-demand testing, the benchmarking pipeline, and publishing workflows.

For information about the build system and package management, see [Package Management and Build System](#6.2). For documentation generation specifics, see [Documentation System](#6.3).

## Overview

AutoGluon's CI/CD infrastructure operates across multiple platforms and execution environments. The system uses GitHub Actions for workflow orchestration and AWS Batch for compute-intensive testing and benchmarking workloads.

```mermaid
graph TB
    subgraph "Trigger Sources"
        Push["git push"]
        PR["Pull Request"]
        Schedule["Scheduled Cron"]
        Release["GitHub Release"]
        SlashCmd["Slash Commands"]
    end
    
    subgraph "GitHub Actions Orchestration"
        MainCI["continuous_integration.yml"]
        PlatformCI["platform_tests-command.yml"]
        MultiGPU["continuous_integration_multigpu.yaml"]
        BenchPR["benchmark-command.yml"]
        BenchMaster["benchmark_master.yml"]
        PyPI["pythonpublish.yml"]
        PyPIRelease["pypi_release.yml"]
    end
    
    subgraph "Execution Environments"
        GHRunners["GitHub Runners<br/>ubuntu-latest<br/>macos-latest<br/>windows-latest"]
        AWSBatch["AWS Batch<br/>CI-CPU<br/>CI-GPU<br/>CI-MULTI-GPU"]
    end
    
    subgraph "Test Suites"
        LintCheck["lint_check.sh"]
        UnitTests["test_common.sh<br/>test_core.sh<br/>test_features.sh"]
        ModuleTests["test_tabular.sh<br/>test_timeseries.sh<br/>test_multimodal_*.sh"]
        InstallTests["test_install.sh"]
    end
    
    subgraph "Outputs"
        S3Docs["S3 Documentation"]
        S3Bench["S3 Benchmark Results"]
        PyPIPkg["PyPI Packages"]
        PRComments["PR Comments"]
    end
    
    Push --> MainCI
    PR --> MainCI
    PR --> SlashCmd
    Schedule --> PlatformCI
    Schedule --> PyPI
    Schedule --> BenchMaster
    Release --> PyPIRelease
    SlashCmd --> PlatformCI
    SlashCmd --> BenchPR
    
    MainCI --> AWSBatch
    PlatformCI --> GHRunners
    MultiGPU --> AWSBatch
    BenchPR --> GHRunners
    BenchMaster --> GHRunners
    
    AWSBatch --> UnitTests
    AWSBatch --> ModuleTests
    GHRunners --> UnitTests
    GHRunners --> InstallTests
    
    MainCI --> S3Docs
    MainCI --> PRComments
    BenchPR --> S3Bench
    BenchPR --> PRComments
    BenchMaster --> S3Bench
    PyPI --> PyPIPkg
    PyPIRelease --> PyPIPkg
```

**Sources:** [.github/workflows/continuous_integration.yml](), [.github/workflows/platform_tests-command.yml](), [.github/workflows/benchmark-command.yml]()

## Main CI Pipeline

The primary continuous integration workflow is defined in `continuous_integration.yml`. It runs on every push and pull request, executing a comprehensive test suite followed by documentation builds.

### Workflow Structure

```mermaid
graph TD
    Start["Push/PR Trigger"]
    
    Start --> BranchCheck["branch_check"]
    BranchCheck --> LintCheck["lint_check"]
    
    LintCheck --> TestCommon["test_common"]
    LintCheck --> TestCore["test_core"]
    LintCheck --> TestFeatures["test_features"]
    LintCheck --> TestTabular["test_tabular"]
    LintCheck --> TestTimeseries["test_timeseries"]
    LintCheck --> TestMM1["test_multimodal_predictor"]
    LintCheck --> TestMM2["test_multimodal_others"]
    LintCheck --> TestMM3["test_multimodal_others_2"]
    LintCheck --> TestInstall["test_install"]
    
    TestCommon --> BuildTab["build_tabular_prediction_tutorial"]
    TestCore --> BuildTab
    TestFeatures --> BuildTab
    TestTabular --> BuildTab
    TestMM1 --> BuildTab
    TestMM2 --> BuildTab
    TestMM3 --> BuildTab
    TestTimeseries --> BuildTab
    TestInstall --> BuildTab
    
    TestCommon --> BuildMM["build_multimodal_tutorial<br/>8 parallel jobs"]
    TestCore --> BuildMM
    TestFeatures --> BuildMM
    TestTabular --> BuildMM
    TestMM1 --> BuildMM
    TestMM2 --> BuildMM
    TestMM3 --> BuildMM
    TestTimeseries --> BuildMM
    TestInstall --> BuildMM
    
    TestCommon --> BuildCloud["build_cloud_fit_deploy_tutorial"]
    TestCore --> BuildCloud
    TestFeatures --> BuildCloud
    TestTabular --> BuildCloud
    TestMM1 --> BuildCloud
    TestMM2 --> BuildCloud
    TestMM3 --> BuildCloud
    TestTimeseries --> BuildCloud
    TestInstall --> BuildCloud
    
    TestCommon --> BuildTS["build_timeseries_tutorial"]
    TestCore --> BuildTS
    TestFeatures --> BuildTS
    TestTabular --> BuildTS
    TestMM1 --> BuildTS
    TestMM2 --> BuildTS
    TestMM3 --> BuildTS
    TestTimeseries --> BuildTS
    TestInstall --> BuildTS
    
    BuildTab --> BuildAll["build_all_docs"]
    BuildMM --> BuildAll
    BuildCloud --> BuildAll
    BuildTS --> BuildAll
    
    BuildAll --> CopyDocs["copy-docs"]
    
    CopyDocs --> S3["S3 Documentation Bucket"]
    CopyDocs --> PRComment["PR Comment with Doc Link"]
```

**Sources:** [.github/workflows/continuous_integration.yml:19-450]()

### Job Configuration

The CI pipeline uses two execution strategies:

| Module | Execution Environment | Job Type | GPU Support |
|--------|----------------------|----------|-------------|
| common | AWS Batch | CI-CPU | No |
| core | AWS Batch | CI-CPU | No |
| features | AWS Batch | CI-CPU | No |
| tabular | AWS Batch | CI-GPU | Yes |
| timeseries | AWS Batch | CI-GPU | Yes |
| multimodal | AWS Batch | CI-GPU | Yes |
| install | AWS Batch | CI-CPU | No |

**Sources:** [.github/workflows/continuous_integration.yml:99-328]()

### Path Filtering

The CI system uses `dorny/paths-filter` to skip tests when only documentation changes are made:

```yaml
- name: Check if changes beside docs
  uses: dorny/paths-filter@v2
  id: changes
  with:
    filters: |
      other_than_docs:
        - '!(docs/**)**'
```

This optimization prevents unnecessary test execution and reduces CI costs when only documentation is updated.

**Sources:** [.github/workflows/continuous_integration.yml:105-111]()

### AWS Batch Job Submission

Tests are submitted to AWS Batch using a custom composite action:

```yaml
- name: Test Tabular on AWS Batch
  uses: ./.github/actions/submit-job
  with:
    job-type: CI-GPU
    job-name: AutoGluon-Tabular
    command: chmod +x ./.github/workflow_scripts/test_tabular.sh && ./.github/workflow_scripts/test_tabular.sh
```

The action handles AWS credential configuration, job submission, and status monitoring.

**Sources:** [.github/workflows/continuous_integration.yml:174-180]()

## Platform Testing Matrix

The platform tests workflow (`platform_tests-command.yml`) validates AutoGluon across multiple operating systems and Python versions. It runs nightly and can be triggered via slash commands.

### Test Matrix

```mermaid
graph LR
    subgraph "Operating Systems"
        macOS["macos-latest"]
        Windows["windows-latest"]
        Ubuntu["ubuntu-latest"]
    end
    
    subgraph "Python Versions"
        Py310["Python 3.10"]
        Py311["Python 3.11"]
        Py312["Python 3.12"]
        Py313["Python 3.13"]
    end
    
    subgraph "Modules Tested"
        Common["common"]
        Core["core"]
        Features["features"]
        Tabular["tabular"]
        Timeseries["timeseries"]
        Install["install"]
    end
    
    macOS --> Py310
    macOS --> Py311
    macOS --> Py312
    macOS --> Py313
    Windows --> Py310
    Windows --> Py311
    Windows --> Py312
    Windows --> Py313
    Ubuntu --> Py310
    Ubuntu --> Py311
    Ubuntu --> Py312
    Ubuntu --> Py313
    
    Py310 --> Common
    Py310 --> Core
    Py310 --> Features
    Py310 --> Tabular
    Py310 --> Timeseries
    Py310 --> Install
```

This creates a test matrix of **3 OS × 4 Python versions × 6 modules = 72 test jobs** that run in parallel.

**Sources:** [.github/workflows/platform_tests-command.yml:48-311]()

### Platform-Specific Configuration

The workflow includes platform-specific setup steps:

- **macOS**: Install and configure OpenMP library for gradient boosting models
- **Windows**: Set `MPLBACKEND=Agg` to force non-GUI matplotlib backend
- **All platforms**: Use Miniconda for consistent environment management

**Sources:** [.github/workflows/platform_tests-command.yml:209-270]()

### Execution Modes

Platform tests support two execution modes:

| Mode | Trigger | Schedule |
|------|---------|----------|
| Scheduled | Cron expression | Daily at 23:59 PST |
| On-demand | Slash command | `/platform_tests <SHA>` |

**Sources:** [.github/workflows/platform_tests-command.yml:2-21]()

## Slash Command System

AutoGluon implements a slash command system for triggering workflows from pull request comments. The system is defined in `slash_command_dispatch.yml`.

### Command Flow

```mermaid
sequenceDiagram
    participant User
    participant GitHub
    participant SlashDispatch["slash_command_dispatch.yml"]
    participant CommandParser["parse_command.js"]
    participant CICDPAT["CICD_PAT Token"]
    participant TargetWorkflow["platform_tests-command.yml<br/>or<br/>benchmark-command.yml"]
    
    User->>GitHub: Comment on PR with /command <SHA>
    GitHub->>SlashDispatch: issue_comment event
    SlashDispatch->>CommandParser: Parse comment body
    CommandParser->>CommandParser: Extract command and SHA<br/>Validate format
    CommandParser-->>SlashDispatch: Return {command, sha}
    SlashDispatch->>GitHub: Get PR number and fork info
    GitHub-->>SlashDispatch: PR details
    SlashDispatch->>CICDPAT: Use token for workflow dispatch
    CICDPAT->>TargetWorkflow: Dispatch with parameters
    TargetWorkflow->>TargetWorkflow: Execute workflow
    TargetWorkflow->>GitHub: Post results as comment
```

**Sources:** [.github/workflows/slash_command_dispatch.yml:1-102]()

### Supported Commands

The system supports two slash commands:

| Command | Format | Purpose | Target Workflow |
|---------|--------|---------|-----------------|
| `/platform_tests` | `/platform_tests <40-char-SHA>` | Run cross-platform tests | `platform_tests-command.yml` |
| `/benchmark` | `/benchmark <40-char-SHA> [params]` | Run benchmarks | `benchmark-command.yml` |

Both commands require a 40-character SHA as the first argument to ensure tests run against a specific commit.

**Sources:** [.github/workflows/slash_command_dispatch.yml:16-43]()

### Command Parsing Logic

The command parser uses regular expressions to validate and extract parameters:

```javascript
const platformTestsRegex = /^\/platform_tests\s+([a-f0-9]{40})/;
const benchmarkRegex = /^\/benchmark\s+([a-f0-9]{40})/;
```

If the format is invalid, the action throws an error with usage instructions.

**Sources:** [.github/workflows/slash_command_dispatch.yml:18-43]()

### Fork Information Extraction

For pull requests from forks, the system extracts repository and branch information:

```yaml
- name: Get Forked Repository and Branch
  run: |
    pr_info=$(curl -s -H "Authorization: token ${{ secrets.CICD_PAT }}" \
                "https://api.github.com/repos/${{ github.repository }}/pulls/${{ steps.pr_number.outputs.result }}")
    forked_repo=$(echo "$pr_info" | jq -r '.head.repo.full_name')
    forked_branch=$(echo "$pr_info" | jq -r '.head.ref')
```

This information is passed to the target workflow for checking out the correct code.

**Sources:** [.github/workflows/slash_command_dispatch.yml:63-76]()

## Benchmarking Pipeline

AutoGluon uses the `agbench` tool to run automated benchmarks on tabular, timeseries, and multimodal modules. The system compares PR performance against the master branch and publishes results to a dashboard.

### Benchmarking Architecture

```mermaid
graph TB
    subgraph "Configuration Generation"
        GenAMLB["generate_amlb_user_dir.sh"]
        GenFramework["generate_framework.py"]
        FrameworkYAML["frameworks_benchmark.yaml"]
        ConfigS3["S3: autogluon-ci-benchmark/configs/"]
    end
    
    subgraph "Benchmark Execution"
        GenConfig["generate_bench_config.sh"]
        CloudConfig["*_cloud_configs.yaml"]
        AgbenchRun["agbench run"]
        AWSBatchJobs["AWS Batch Jobs<br/>m5.2xlarge or g4dn.*"]
        RawResults["Raw AMLB Results"]
    end
    
    subgraph "Results Processing"
        Aggregate["agbench aggregate-amlb-results"]
        Clean["agbench clean-amlb-results"]
        Evaluate["evaluate.py"]
        ProcessResults["process_results()"]
    end
    
    subgraph "Comparison & Dashboard"
        MasterResults["Master Branch Results<br/>S3: cleaned/*/master/"]
        CompareWinrate["Compare Winrates"]
        AgDash["agdash"]
        DashboardS3["S3: benchmark-dashboard/"]
    end
    
    subgraph "Outputs"
        CleanedS3["S3: cleaned/*/PR-*/"]
        EvaluatedS3["S3: evaluation/*/"]
        PRComment["PR Comment"]
        DashboardURL["Dashboard URL"]
    end
    
    GenAMLB --> GenFramework
    GenFramework --> FrameworkYAML
    FrameworkYAML --> ConfigS3
    
    ConfigS3 --> GenConfig
    GenConfig --> CloudConfig
    CloudConfig --> AgbenchRun
    AgbenchRun --> AWSBatchJobs
    AWSBatchJobs --> RawResults
    
    RawResults --> Aggregate
    Aggregate --> Clean
    Clean --> Evaluate
    Evaluate --> ProcessResults
    
    ProcessResults --> MasterResults
    MasterResults --> CompareWinrate
    CompareWinrate --> PRComment
    
    ProcessResults --> AgDash
    AgDash --> DashboardS3
    DashboardS3 --> DashboardURL
    DashboardURL --> PRComment
    
    ProcessResults --> CleanedS3
    ProcessResults --> EvaluatedS3
```

**Sources:** [.github/workflow_scripts/run_benchmark.sh](), [CI/bench/evaluate.py](), [CI/bench/generate_bench_config.sh](), [CI/bench/generate_amlb_user_dir.sh]()

### Benchmark Configuration

Benchmarks are configured with several parameters:

| Parameter | Options | Description |
|-----------|---------|-------------|
| module | tabular, timeseries, multimodal | Which predictor to benchmark |
| preset | *_best, *_high, *_good, *_medium | Quality preset configuration |
| benchmark | tabular_full, tabular_test, timeseries_small, automm-* | Dataset suite |
| time_limit | 1h, 4h, 8h, etc. | Time constraint per dataset |
| folds | integer | Number of cross-validation folds |

**Sources:** [.github/workflows/benchmark-command.yml:15-57]()

### Framework Configuration Generation

The `generate_framework.py` script creates custom AMLB framework configurations:

```python
frameworks = {}
with open(framework_template_file, "r") as f:
    frameworks = yaml.safe_load(f)

for framework in frameworks.values():
    framework["repo"] = repository
    framework["version"] = branch

with open(framework_benchmark_file, "w") as f:
    yaml.safe_dump(frameworks, f)
```

This allows benchmarks to run against specific branches or PRs.

**Sources:** [CI/bench/generate_framework.py:40-49]()

### Benchmark Evaluation Process

The evaluation process compares PR results against master:

```python
# Rename frameworks for dashboard formatting
for index, (key, value) in enumerate(unique_framework.items()):
    if eval_flag:
        if index > 0:
            unique_framework[key] = f'AutoGluon_master'
        else:
            unique_framework[key] = f'AutoGluon_v1.0'
    else:
        if index > 0:
            unique_framework[key] = f'AutoGluon_PR_{index}'
        else:
            unique_framework[key] = f'AutoGluon_master_branch'
```

**Sources:** [CI/bench/evaluate.py:58-71]()

### S3 Bucket Organization

Benchmark data is organized in S3:

```
s3://autogluon-ci-benchmark/
├── configs/{module}/{branch|PR}/latest/         # Framework configs
├── aggregated/{module}/{benchmark_name}/        # Raw AMLB results
├── cleaned/{module}/{branch|PR}/{sha|latest}/   # Cleaned CSV results
├── evaluation/{module}/{branch|PR}/{sha|latest}/ # Comparison results
└── version_1.0/                                 # Baseline v1.0 results
```

**Sources:** [.github/workflow_scripts/run_benchmark.sh:42-64]()

### Benchmark Dashboard

For PR benchmarks, `agdash` generates an interactive dashboard:

```bash
agdash \
  --per_dataset_csv './evaluate/results_ranked_by_dataset_valid.csv' \
  --agg_dataset_csv $filename \
  --s3_prefix benchmark-dashboard/$prefix \
  --s3_bucket autogluon-staging \
  --s3_region us-west-2
```

The dashboard URL is posted as a PR comment.

**Sources:** [.github/workflow_scripts/run_benchmark.sh:76-77]()

## Multi-GPU Testing

The multi-GPU workflow (`continuous_integration_multigpu.yaml`) tests multimodal functionality on AWS instances with multiple GPUs.

### Trigger Requirements

Multi-GPU tests only run when:
1. The PR modifies files in `multimodal/**`
2. The PR is labeled with `run-multi-gpu`

```yaml
on:
  pull_request_target:
    types: [labeled, synchronize, opened]
    paths:
      - 'multimodal/**'

jobs:
  label_check:
    steps:
      - name: Check Label
        if: contains(github.event.pull_request.labels.*.name, 'run-multi-gpu') == false
        run: exit 1
```

**Sources:** [.github/workflows/continuous_integration_multigpu.yaml:3-29]()

### Multi-GPU Job Configuration

Multi-GPU tests run on `CI-MULTI-GPU` AWS Batch instances:

```yaml
- name: Test Multimodal Others Multi-GPU on AWS Batch
  uses: ./.github/actions/submit-job
  with:
    job-type: CI-MULTI-GPU
    job-name: AutoGluon-Multimodal-Others-GPU
    command: chmod +x ./.github/workflow_scripts/test_multimodal_others.sh && CUDA_VISIBLE_DEVICES=[0,1] ./.github/workflow_scripts/test_multimodal_others.sh
```

The `CUDA_VISIBLE_DEVICES=[0,1]` environment variable enables multi-GPU testing.

**Sources:** [.github/workflows/continuous_integration_multigpu.yaml:73-79]()

## Publishing Workflows

AutoGluon has two publishing workflows for distributing packages to PyPI.

### Nightly Publishing

The `pythonpublish.yml` workflow publishes nightly builds:

```mermaid
graph LR
    Schedule["Cron: 8:59 UTC Daily"]
    ManualTrigger["workflow_dispatch"]
    
    Schedule --> Build["Build Job"]
    ManualTrigger --> Build
    
    Build --> SetupPython["Setup Python 3.11"]
    SetupPython --> InstallDeps["pip install setuptools<br/>wheel twine pypandoc"]
    InstallDeps --> BuildLoop["For each module:<br/>common, core, features,<br/>tabular, multimodal,<br/>timeseries, autogluon"]
    
    BuildLoop --> CopyUtils["Copy _setup_utils.py"]
    CopyUtils --> CopyDocs["Copy LICENSE, NOTICE,<br/>README, etc."]
    CopyDocs --> BuildPackage["python setup.py<br/>sdist bdist_wheel"]
    BuildPackage --> Upload["twine upload dist/*"]
    Upload --> Cleanup["Remove copied files"]
```

**Sources:** [.github/workflows/pythonpublish.yml:1-62]()

### Release Publishing

The `pypi_release.yml` workflow publishes official releases when a GitHub release is created:

```yaml
on:
  release:
    types: [created]

env:
  RELEASE: 1
```

Setting `RELEASE=1` triggers version management logic in the setup scripts to publish stable version numbers.

**Sources:** [.github/workflows/pypi_release.yml:8-34]()

### Package Build Order

Both workflows build packages in dependency order:

```bash
for v in common core features tabular multimodal timeseries autogluon
do
  cd "$v"/
  python setup.py sdist bdist_wheel
  twine upload dist/* --verbose
  cd ..
done
```

This ensures that dependencies are available when higher-level packages are built.

**Sources:** [.github/workflows/pythonpublish.yml:36-61]()

## Test Execution Scripts

Each module has a dedicated test script in `.github/workflow_scripts/`:

| Script | Module | Test Markers | Notes |
|--------|--------|--------------|-------|
| `test_common.sh` | common | All tests | CPU only |
| `test_core.sh` | core | All tests | CPU only |
| `test_features.sh` | features | All tests | CPU only |
| `test_tabular.sh` | tabular | `-m not gpu` (platform)<br/>All (CI) | Accepts markers as arg |
| `test_timeseries.sh` | timeseries | `--is-platform-test` flag | Special platform handling |
| `test_multimodal_predictor.sh` | multimodal | `--run_single_gpu` | Predictor tests |
| `test_multimodal_others.sh` | multimodal | `--run_single_gpu` | Other MM tests |
| `test_multimodal_others_2.sh` | multimodal | `--run_single_gpu` | Additional MM tests |
| `test_install.sh` | all | Installation tests | Tests pip install |

These scripts handle environment setup, dependency installation, and pytest execution with appropriate markers.

**Sources:** [.github/workflows/continuous_integration.yml:118-328](), [.github/workflows/platform_tests-command.yml:76-270]()

## Quality Gates and Optimizations

### Lint Checking

All workflows run lint checks using `ruff` before executing tests:

```bash
chmod +x ./.github/workflow_scripts/lint_check.sh && ./.github/workflow_scripts/lint_check.sh
```

This ensures code quality standards are met early in the pipeline.

**Sources:** [.github/workflows/continuous_integration.yml:29-48]()

### Concurrency Control

Workflows use concurrency groups to cancel in-progress runs when new commits are pushed:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.number || github.event.pull_request.head.sha }}
  cancel-in-progress: true
```

This prevents resource waste on outdated commits.

**Sources:** [.github/workflows/continuous_integration.yml:7-9]()

### Disk Space Management

Benchmark workflows free disk space before execution:

```yaml
- name: Free Disk Space (Ubuntu)
  uses: jlumbroso/free-disk-space@v1.3.1
  with:
    tool-cache: false
    android: true
    dotnet: true
    haskell: true
    large-packages: true
    docker-images: true
    swap-storage: true
```

This removes unnecessary software to accommodate large datasets and model artifacts.

**Sources:** [.github/workflows/benchmark_master.yml:45-54]()

### Branch Restrictions

The CI system enforces branch naming restrictions:

```yaml
- name: Fail on restricted branch
  if: ${{ github.event_name == 'push' && contains(fromJSON('["cloud"]'), github.ref_name) }}
  run: |
    echo This is a restricted branch reserved for certain modules. Please use another branch instead
    exit 1
```

This prevents accidental pushes to reserved branches.

**Sources:** [.github/workflows/continuous_integration.yml:23-28]()

## Documentation Build Process

The CI pipeline builds and publishes documentation after all tests pass:

### Tutorial Building

Tutorials are built in parallel for each module:

- **Tabular**: `build_tabular_prediction_tutorial.sh`
- **Multimodal**: `build_multimodal_tutorial.sh` (8 parallel jobs for different sub-docs)
- **Cloud**: `build_cloud_fit_deploy_tutorial.sh`
- **Timeseries**: `build_timeseries_tutorial.sh`

Each tutorial builder receives environment variables:

```bash
./.github/workflow_scripts/build_tabular_prediction_tutorial.sh \
  '${{ env.BRANCH }}' \
  '${{ env.GIT_REPO }}' \
  '${{ env.SHORT_SHA }}' \
  '${{ env.PR_NUMBER }}'
```

**Sources:** [.github/workflows/continuous_integration.yml:329-387]()

### Documentation Assembly

The `build_all_docs` job assembles individual tutorials into the complete documentation site:

```yaml
build_all_docs:
  needs: [build_tabular_prediction_tutorial, build_multimodal_tutorial, build_cloud_fit_deploy_tutorial, build_timeseries_tutorial]
  steps:
    - name: Build All Docs on AWS Batch
      uses: ./.github/actions/submit-job
      with:
        job-type: CI-GPU
        job-name: AutoGluon-BuildAllDocs
        command: chmod +x ./.github/workflow_scripts/build_all_docs.sh && ./.github/workflow_scripts/build_all_docs.sh
```

**Sources:** [.github/workflows/continuous_integration.yml:402-415]()

### S3 Documentation Hosting

After building, documentation is copied to S3:

```yaml
- name: Copy Docs to Bucket(For pull request)
  run: |
    chmod +x ./.github/workflow_scripts/copy_docs.sh
    ./.github/workflow_scripts/copy_docs.sh "$branch" '${{ github.event.pull_request.head.repo.full_name }}' '${{ env.SHORT_SHA }}' PR-'${{ github.event.number }}'

- name: Comment on PR
  uses: peter-evans/create-or-update-comment@v4
  with:
    issue-number: ${{ github.event.number }}
    body: |
      Job PR-${{ github.event.number }}-${{ env.SHORT_SHA }} is done.
      Docs are uploaded to http://autogluon-staging.s3-website-us-west-2.amazonaws.com/PR-${{ github.event.number }}/${{ env.SHORT_SHA }}/index.html
```

The system posts the documentation URL as a PR comment for easy review.

**Sources:** [.github/workflows/continuous_integration.yml:435-449]()

---

# Page: Package Management and Build System

# Model Registration and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autogluon/setup.py](autogluon/setup.py)
- [common/src/autogluon/common/utils/try_import.py](common/src/autogluon/common/utils/try_import.py)
- [core/setup.py](core/setup.py)
- [core/src/autogluon/core/_setup_utils.py](core/src/autogluon/core/_setup_utils.py)
- [features/setup.py](features/setup.py)
- [multimodal/setup.py](multimodal/setup.py)
- [pyproject.toml](pyproject.toml)
- [tabular/setup.py](tabular/setup.py)

</details>



This document explains how to register new models and extend AutoGluon's tabular model ecosystem. It covers the model registration system, how to create custom models by extending the `AbstractModel` class, and how to integrate them into the AutoGluon framework.

## Model Registration System Overview

AutoGluon uses a model registration system to manage all available model types. This system maps model keys (e.g., "RF", "XGB") to their respective model classes, assigns display names to models, and determines their training priorities.

### The Model Registry

The core of this system is the `ModelRegister` class in the `autogluon.tabular.register` module, which maintains a registry of all available model classes.

```mermaid
flowchart TD
    MR["ModelRegister"]
    MR --> |"contains"| ML["Model Class List"]
    MR --> |"provides"| KM["Key Mappings"]
    MR --> |"provides"| NM["Name Mappings"]
    MR --> |"provides"| PM["Priority Mappings"]
    
    ML --> |"contains"| M1["RFModel"]
    ML --> |"contains"| M2["XGBoostModel"]
    ML --> |"contains"| M3["LGBModel"]
    ML --> |"contains"| M4["CatBoostModel"]
    ML --> |"contains"| M5["(Other Models...)"]
    
    KM --> |"map keys to classes"| KCM["key_to_cls_map()"]
    NM --> |"map classes to names"| NCM["name_map()"]
    PM --> |"map classes to priorities"| PCM["priority_map()"]
```

Sources:
- [tabular/src/autogluon/tabular/register/_ag_model_register.py:1-63]()
- [tabular/tests/unittests/register/test_model_register.py:1-177]()

### Model Attributes

Every model class in AutoGluon must define these class attributes:

| Attribute | Description | Example |
|-----------|-------------|---------|
| `ag_key` | Unique string identifier | `"XGB"` for XGBoost |
| `ag_name` | Display name | `"XGBoost"` |
| `ag_priority` | Integer priority value (higher = trained earlier) | `40` |

Optionally, models can also define `ag_priority_by_problem_type` to specify different priorities for different problem types.

```mermaid
classDiagram
    class AbstractModel {
        +ag_key: str
        +ag_name: str
        +ag_priority: int
        +ag_priority_by_problem_type: dict
        +__init__(**kwargs)
        +_fit(X, y, **kwargs)
        +_predict_proba(X, **kwargs)
        +_set_default_params()
    }
    
    class XGBoostModel {
        +ag_key = "XGB"
        +ag_name = "XGBoost"
        +ag_priority = 40
    }
    
    class LGBModel {
        +ag_key = "GBM"
        +ag_name = "LightGBM"
        +ag_priority = 90
        +ag_priority_by_problem_type = {SOFTCLASS: 100}
    }
    
    class CatBoostModel {
        +ag_key = "CAT"
        +ag_name = "CatBoost"
        +ag_priority = 70
    }
    
    AbstractModel <|-- XGBoostModel
    AbstractModel <|-- LGBModel
    AbstractModel <|-- CatBoostModel
```

Sources:
- [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:26-36]()
- [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:35-49]()
- [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:30-42]()

## Creating Custom Models

To create a custom model for AutoGluon, you need to extend the `AbstractModel` class and implement several required methods.

### Extending AbstractModel

Here's an outline of what a custom model class should include:

```python
from autogluon.core.models import AbstractModel

class MyCustomModel(AbstractModel):
    ag_key = "CUSTOM"  # Unique identifier for your model
    ag_name = "CustomModel"  # Display name
    ag_priority = 20  # Priority value (higher = trained earlier)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Custom initialization code
    
    def _fit(self, X, y, **kwargs):
        # Implement model training logic
        pass
    
    def _predict_proba(self, X, **kwargs):
        # Implement prediction logic
        pass
    
    def _set_default_params(self):
        # Set default hyperparameters
        pass
```

### Required Methods

Every custom model must implement these methods:

1. `_fit(self, X, y, **kwargs)`: Trains the model on the provided data
2. `_predict_proba(self, X, **kwargs)`: Generates predictions for new data
3. `_set_default_params(self)`: Sets default hyperparameter values

Additionally, it's recommended to implement:

4. `_preprocess(self, X, **kwargs)`: Preprocesses input data before training or prediction
5. `_get_default_searchspace(self)`: Defines a hyperparameter search space for HPO
6. `supported_problem_types(cls)`: Returns a list of supported problem types

```mermaid
flowchart TD
    AM["AbstractModel"]
    CM["CustomModel"]
    
    AM --> |"extends"| CM
    
    CM --> |"implements"| FIT["_fit(X, y, **kwargs)"]
    CM --> |"implements"| PRED["_predict_proba(X, **kwargs)"]
    CM --> |"implements"| PARAMS["_set_default_params()"]
    CM --> |"optionally implements"| PREPROC["_preprocess(X, **kwargs)"]
    CM --> |"optionally implements"| HPO["_get_default_searchspace()"]
    CM --> |"optionally implements"| PTYPES["supported_problem_types()"]
    
    FIT --> |"trains"| MODEL["self.model"]
    PRED --> |"uses"| MODEL
```

Sources:
- [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:78-226]()
- [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:120-378]()
- [tabular/src/autogluon/tabular/models/catboost/catboost_model.py:78-253]()

### Example Implementation

Here's a simplified example based on the structure of existing models in AutoGluon:

```python
class MyCustomModel(AbstractModel):
    ag_key = "CUSTOM"
    ag_name = "CustomModel"
    ag_priority = 20
    
    def _set_default_params(self):
        default_params = {
            "n_estimators": 100,
            "learning_rate": 0.1,
            "max_depth": 6,
        }
        for param, val in default_params.items():
            self._set_default_param_value(param, val)
    
    def _get_default_auxiliary_params(self) -> dict:
        default_auxiliary_params = super()._get_default_auxiliary_params()
        extra_auxiliary_params = dict(
            valid_raw_types=["int", "float", "category"],
        )
        default_auxiliary_params.update(extra_auxiliary_params)
        return default_auxiliary_params
    
    def _preprocess(self, X, **kwargs):
        X = super()._preprocess(X, **kwargs)
        # Custom preprocessing logic
        return X
    
    def _fit(self, X, y, **kwargs):
        # Get preprocessed data
        X = self.preprocess(X, is_train=True)
        # Get model parameters
        params = self._get_model_params()
        # Initialize and train the model
        self.model = SomeModelClass(**params)
        self.model.fit(X, y)
    
    def _predict_proba(self, X, **kwargs):
        X = self.preprocess(X, **kwargs)
        return self.model.predict_proba(X)
    
    @classmethod
    def supported_problem_types(cls) -> list[str] | None:
        return ["binary", "multiclass", "regression"]
```

## Registering Custom Models

Once you've implemented your custom model, you need to register it with AutoGluon.

### Adding to the Model Registry

The simplest approach is to add your model to the global registry:

```python
from autogluon.tabular.register import ag_model_register
from my_custom_models import MyCustomModel

# Register your custom model
ag_model_register.register_model(MyCustomModel)
```

Alternatively, you can create your own model registry:

```python
from autogluon.tabular.register import ModelRegister
from my_custom_models import MyCustomModel, MyOtherCustomModel

# Create a custom model register
custom_models = [MyCustomModel, MyOtherCustomModel]
custom_model_register = ModelRegister(model_cls_list=custom_models)
```

### Integration Flow

Here's how custom models integrate into AutoGluon's workflow:

```mermaid
flowchart TD
    CM["Create Custom Model"]
    REG["Register Model"]
    CONFIG["Configure in TabularPredictor"]
    USE["Use in Training"]
    
    CM --> |"Extend AbstractModel"| REG
    REG --> |"Add to ag_model_register"| CONFIG
    CONFIG --> |"Specify in hyperparameters"| USE
    
    subgraph "Your Custom Code"
        CM
    end
    
    subgraph "AutoGluon Framework"
        REG
        CONFIG
        USE
    end
    
    USE --> |"Creates"| MODELS["Trained Models"]
    MODELS --> |"Used for"| PRED["Predictions"]
```

Sources:
- [tabular/src/autogluon/tabular/models/__init__.py:1-27]()
- [tabular/src/autogluon/tabular/register/_ag_model_register.py:34-62]()

## Using Custom Models

To use your custom model in TabularPredictor, specify it in the hyperparameters argument:

```python
from autogluon.tabular import TabularPredictor

# Your custom model should be registered before this point
hyperparameters = {
    "CUSTOM": {},  # Use custom model with default parameters
    "CUSTOM": [
        {"learning_rate": 0.01},  # Custom model with specific parameters
        {"learning_rate": 0.1, "max_depth": 8}  # Try another configuration
    ],
    "GBM": {},  # Also use built-in LightGBM
}

predictor = TabularPredictor(label="target").fit(
    train_data=train_data,
    hyperparameters=hyperparameters
)
```

### Model Configuration

AutoGluon's `hyperparameter_configs.py` defines preset configurations used when fitting models:

```python
hyperparameter_config_dict = dict(
    default={
        "NN_TORCH": {},
        "GBM": [
            {"extra_trees": True, "ag_args": {"name_suffix": "XT"}},
            {},
            {
                "learning_rate": 0.03,
                "num_leaves": 128,
                "feature_fraction": 0.9,
                "min_data_in_leaf": 3,
                "ag_args": {"name_suffix": "Large", "priority": 0},
            },
        ],
        "CAT": {},
        "XGB": {},
        # More models...
    },
    # Other presets like 'light', 'very_light', etc.
)
```

Your custom model can be included in these presets or specified directly in the `hyperparameters` argument when calling `fit()`.

Sources:
- [tabular/src/autogluon/tabular/configs/hyperparameter_configs.py:1-238]()
- [docs/api/autogluon.tabular.models.rst:16-42]()

## Real-world Examples

AutoGluon includes many model implementations you can use as references:

1. **Tree-based Models**:
   - `RFModel` (Random Forest)
   - `XGBoostModel` (XGBoost)
   - `LGBModel` (LightGBM)
   - `CatBoostModel` (CatBoost)

2. **Neural Network Models**:
   - `TabularNeuralNetTorchModel` (PyTorch-based neural network)
   - `NNFastAiTabularModel` (FastAI-based neural network)

3. **Other Models**:
   - `LinearModel` (Linear/Logistic Regression)
   - `KNNModel` (K-Nearest Neighbors)
   - `FastTextModel` (Text Classification)

Each implementation follows the pattern described above and can serve as a template for your own custom models.

Sources:
- [tabular/src/autogluon/tabular/models/xgboost/xgboost_model.py:26-337]()
- [tabular/src/autogluon/tabular/models/lgb/lgb_model.py:35-552]()
- [tabular/src/autogluon/tabular/models/fastainn/tabular_nn_fastai.py:65-665]()
- [tabular/src/autogluon/tabular/models/tabular_nn/torch/tabular_nn_torch.py:42-2057]()

## Testing Custom Models

When developing custom models, it's important to test them thoroughly. The AutoGluon repository contains test files that demonstrate how to test model registration and functionality:

```python
def test_model_cls_key(model_cls):
    expected_model_key = EXPECTED_MODEL_KEYS[model_cls]
    assert expected_model_key == model_cls.ag_key

def verify_register(model_cls, model_register):
    assert model_register.exists(model_cls)
    assert model_cls.ag_key == model_register.key(model_cls)
    assert model_cls.ag_priority == model_register.priority(model_cls)
    # More assertions...
```

Sources:
- [tabular/tests/unittests/register/test_model_register.py:144-177]()
- [tabular/tests/unittests/models/test_tabpfn.py:1-23]()

## Summary

This document covered:

1. The model registration system in AutoGluon
2. How to create custom models by extending `AbstractModel`
3. Required methods and attributes for custom models
4. How to register and use custom models in AutoGluon

By following these guidelines, you can create and integrate your own models into the AutoGluon framework, extending its capabilities to suit your specific needs.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [VERSION](VERSION)
- [docs/_static/autogluon-logo.jpg](docs/_static/autogluon-logo.jpg)
- [docs/build.yml](docs/build.yml)
- [docs/conf.py](docs/conf.py)
- [docs/requirements_doc.txt](docs/requirements_doc.txt)
- [docs/versions.rst](docs/versions.rst)
- [docs/whats_new/v0.4.3.md](docs/whats_new/v0.4.3.md)
- [docs/whats_new/v0.5.2.md](docs/whats_new/v0.5.2.md)

</details>



This document covers AutoGluon's documentation generation infrastructure, including Sphinx configuration, notebook execution with myst-nb, API reference generation, version management, and the documentation build and hosting workflow.

For information about the CI/CD workflows that trigger documentation builds, see [CI/CD and Testing Infrastructure](#6.1). For package version management separate from documentation versioning, see [Package Management and Build System](#6.2).

## Overview

AutoGluon's documentation system is built on **Sphinx** with the **Furo** theme and uses **myst-nb** to execute and render Jupyter notebooks as tutorial pages. The system generates three types of content:

1. **Tutorial Pages**: Jupyter notebooks executed during build time using myst-nb
2. **API Reference**: Auto-generated from docstrings using sphinx.ext.autodoc
3. **Static Pages**: Markdown/reStructuredText files for guides and release notes

Documentation is version-specific, hosted on S3, and accessible at URLs like `https://auto.gluon.ai/stable/`, `https://auto.gluon.ai/dev/`, or `https://auto.gluon.ai/1.4.0/`.

Sources: [docs/conf.py:1-115](), [README.md:18-18](), [docs/versions.rst:1-31]()

## Sphinx Configuration and Extensions

The documentation build is configured in [docs/conf.py:1-115](). The system uses multiple Sphinx extensions to provide enhanced functionality:

```mermaid
graph TB
    subgraph "Core Configuration"
        ConfPy["conf.py"]
        Project["project = 'AutoGluon'"]
        Release["release = '1.5.1'"]
        Theme["html_theme = 'furo'"]
    end
    
    subgraph "Content Processing Extensions"
        MystNB["myst_nb<br/>Notebook Execution"]
        MystParser["MyST Parser<br/>Markdown Support"]
        Napoleon["sphinx.ext.napoleon<br/>Google/NumPy Docstrings"]
        Autodoc["sphinx.ext.autodoc<br/>API Documentation"]
        Autosummary["sphinx.ext.autosummary<br/>Summary Tables"]
    end
    
    subgraph "UI Enhancement Extensions"
        Copybutton["sphinx_copybutton<br/>Copy Code Buttons"]
        Design["sphinx_design<br/>Cards/Grids"]
        InlineTabs["sphinx_inline_tabs<br/>Tab Components"]
        Togglebutton["sphinx_togglebutton<br/>Collapsible Content"]
    end
    
    subgraph "Integration Extensions"
        OpenGraph["sphinxext.opengraph<br/>Social Media Meta"]
        Viewcode["sphinx.ext.viewcode<br/>Source Code Links"]
        Analytics["sphinxcontrib.googleanalytics<br/>Usage Tracking"]
    end
    
    ConfPy --> Project
    ConfPy --> Release
    ConfPy --> Theme
    
    ConfPy --> MystNB
    ConfPy --> MystParser
    ConfPy --> Napoleon
    ConfPy --> Autodoc
    ConfPy --> Autosummary
    
    ConfPy --> Copybutton
    ConfPy --> Design
    ConfPy --> InlineTabs
    ConfPy --> Togglebutton
    
    ConfPy --> OpenGraph
    ConfPy --> Viewcode
    ConfPy --> Analytics
```

### Extension Configuration

| Extension | Purpose | Configuration |
|-----------|---------|---------------|
| **myst_nb** | Execute and render Jupyter notebooks | `nb_execution_mode = "force"`, `nb_execution_timeout = 3600` |
| **sphinx_copybutton** | Add copy buttons to code blocks | Default configuration |
| **sphinx_design** | Provide card/grid/badge components | Default configuration |
| **sphinx_inline_tabs** | Render tabbed content | Default configuration |
| **sphinx_togglebutton** | Create collapsible sections | Default configuration |
| **sphinxext.opengraph** | Generate Open Graph meta tags for social media | `ogp_site_url`, `ogp_image`, custom meta tags |
| **sphinx.ext.autodoc** | Extract API docs from docstrings | Used with autosummary |
| **sphinx.ext.autosummary** | Generate summary tables | `autosummary_generate = True` |
| **sphinx.ext.napoleon** | Parse Google/NumPy style docstrings | `numpydoc_show_class_members = False` |
| **sphinxcontrib.googleanalytics** | Add Google Analytics tracking | `googleanalytics_id = "G-6XDS99SP0C"` |

Sources: [docs/conf.py:12-24](), [docs/conf.py:35-43](), [docs/conf.py:38-38]()

### MyST Markdown Extensions

The documentation uses MyST (Markedly Structured Text) extensions to enhance Markdown capabilities:

```python
myst_enable_extensions = [
    "colon_fence",    # ::: for directives
    "deflist",        # Definition lists
    "dollarmath",     # $...$ for inline math
    "html_image",     # HTML image tags
    "substitution",   # |variable| substitution
]
```

Sources: [docs/conf.py:26-33]()

## Notebook Execution System

The myst-nb extension executes Jupyter notebooks during the build process to ensure tutorials produce up-to-date output. This is a critical part of the documentation workflow.

```mermaid
graph LR
    subgraph "Notebook Sources"
        TutorialDir["tutorials/**/*.ipynb"]
        Tags["Sphinx Tags<br/>-t tabular<br/>-t timeseries<br/>-t multimodal"]
    end
    
    subgraph "Execution Control"
        ExecutionMode["nb_execution_mode='force'"]
        Timeout["nb_execution_timeout=3600"]
        ExcludePatterns["nb_execution_excludepatterns"]
        TagBasedFilter["nb_dirs_to_exec"]
    end
    
    subgraph "Execution Process"
        MystNB["myst-nb Processor"]
        Execute["Execute Cells"]
        Merge["Merge Output Streams<br/>nb_merge_streams=True"]
        Render["Render to HTML"]
    end
    
    subgraph "Output"
        HTML["Built HTML Pages"]
        Cache["jupyter_execute/<br/>Cache Directory"]
    end
    
    TutorialDir --> MystNB
    Tags --> TagBasedFilter
    TagBasedFilter --> ExcludePatterns
    
    ExecutionMode --> MystNB
    Timeout --> MystNB
    ExcludePatterns --> MystNB
    
    MystNB --> Execute
    Execute --> Merge
    Merge --> Render
    
    Render --> HTML
    Execute --> Cache
```

### Execution Configuration

The notebook execution is configured with specific parameters to handle long-running tutorials:

- **Execution Mode**: `nb_execution_mode = "force"` forces re-execution of all notebooks on every build
- **Timeout**: `nb_execution_timeout = 3600` allows up to 60 minutes per notebook
- **Stream Merging**: `nb_merge_streams = True` combines stdout and stderr for cleaner output
- **Excluded Patterns**: `nb_execution_excludepatterns = ["jupyter_execute"]` prevents re-execution of cached outputs

Sources: [docs/conf.py:40-45]()

### Selective Execution with Tags

The CI system can execute only specific tutorial subsets by passing tags to the sphinx-build command. This allows parallel execution of different tutorial categories:

```python
# Sphinx creates a "tags" object from the arguments specified in the "-t" option
# This line allows AutoGluon's CI to execute a subset of tutorial notebooks
nb_dirs_to_exec = [os.path.join("tutorials", tag) for tag in tags 
                   if os.path.isdir(os.path.join("tutorials", tag))]

if len(nb_dirs_to_exec) > 0:
    nb_dirs_to_exclude = [
        dirpath
        for dirpath, _, filenames in os.walk("tutorials")
        if any(map(lambda x: x.endswith(".ipynb"), filenames)) 
        and not dirpath.startswith(tuple(nb_dirs_to_exec))
    ]
    
    for nb_dir in nb_dirs_to_exclude:
        nb_execution_excludepatterns.append(os.path.join(nb_dir, "*.ipynb"))
```

For example, running `sphinx-build -t tabular` would only execute notebooks in `tutorials/tabular/`.

Sources: [docs/conf.py:47-59]()

## API Reference Generation

API documentation is automatically generated from source code docstrings using the autodoc and autosummary extensions.

```mermaid
graph TB
    subgraph "Source Code"
        PythonModules["Python Modules<br/>autogluon.tabular<br/>autogluon.timeseries<br/>autogluon.multimodal"]
        Docstrings["Docstrings<br/>Google/NumPy Style"]
    end
    
    subgraph "Autodoc Configuration"
        Napoleon["napoleon Extension<br/>Parse Docstrings"]
        Autodoc["autodoc Extension<br/>Extract Documentation"]
        Autosummary["autosummary Extension<br/>Generate Summary Tables"]
        AutosummaryGenerate["autosummary_generate=True"]
        NumpydocConfig["numpydoc_show_class_members=False"]
    end
    
    subgraph "API Pages"
        APITemplates["_templates/<br/>autosummary templates"]
        GeneratedRST["Generated .rst files"]
        APIHTML["API Reference HTML"]
    end
    
    subgraph "Source Links"
        Viewcode["viewcode Extension<br/>Add Source Links"]
        SourceHTML["[source] Links"]
    end
    
    PythonModules --> Docstrings
    Docstrings --> Napoleon
    Napoleon --> Autodoc
    Autodoc --> Autosummary
    AutosummaryGenerate --> Autosummary
    NumpydocConfig --> Napoleon
    
    Autosummary --> APITemplates
    APITemplates --> GeneratedRST
    GeneratedRST --> APIHTML
    
    Autodoc --> Viewcode
    Viewcode --> SourceHTML
    SourceHTML --> APIHTML
```

### Configuration Details

- **autosummary_generate = True**: Automatically generates stub files for autosummary directives
- **numpydoc_show_class_members = False**: Prevents showing all class members in the summary (requires explicit listing)
- **napoleon**: Converts Google-style and NumPy-style docstrings to reStructuredText
- **viewcode**: Adds `[source]` links to the source code for each documented item

The templates for autosummary generation are stored in [docs/_templates/]().

Sources: [docs/conf.py:19-22](), [docs/conf.py:35-36](), [docs/conf.py:61-61]()

## Theme and UI Configuration

AutoGluon uses the **Furo** theme with custom configuration for branding and navigation:

### Theme Configuration

```python
html_theme = "furo"
html_theme_options = {
    "sidebar_hide_name": True,
    "light_logo": "autogluon.png",
    "dark_logo": "autogluon-w.png",
    "globaltoc_collapse": False,
}
```

### Static Assets

- **Favicon**: [docs/_static/favicon.ico]()
- **Logos**: Light and dark mode versions in [docs/_static/]()
- **Custom CSS**: [docs/_static/custom.css]()
- **Custom JavaScript**: [docs/_static/custom.js]()

### Sidebar Components

The sidebar is configured with custom components:

```python
html_sidebars = {
    "**": [
        "sidebar/brand.html",
        "sidebar/search.html",
        "sidebar/scroll-start.html",
        "sidebar/navigation.html",
        "sidebar/scroll-end.html",
        "sidebar/variant-selector.html",
    ]
}
```

The variant selector allows users to switch between documentation versions.

Sources: [docs/conf.py:77-95](), [docs/conf.py:97-101]()

## Version Management and Hosting

AutoGluon maintains multiple documentation versions simultaneously, accessible through distinct URLs.

```mermaid
graph TB
    subgraph "Version Sources"
        VersionFile["VERSION<br/>1.5.1"]
        ConfRelease["conf.py release<br/>release = '1.5.1'"]
        VersionsRST["versions.rst<br/>Version List"]
    end
    
    subgraph "Documentation Versions"
        Dev["dev<br/>Latest Development"]
        Stable["stable<br/>Current Release"]
        V140["1.4.0"]
        V131["1.3.1"]
        V130["1.3.0"]
        Older["Earlier Versions<br/>1.2.0, 1.1.1, etc."]
    end
    
    subgraph "URL Structure"
        BaseURL["https://auto.gluon.ai/"]
        DevURL["auto.gluon.ai/dev/"]
        StableURL["auto.gluon.ai/stable/"]
        VersionURL["auto.gluon.ai/X.Y.Z/"]
    end
    
    subgraph "S3 Hosting"
        S3Bucket["S3 Documentation Bucket"]
        DevFolder["dev/"]
        StableFolder["stable/"]
        VersionFolders["1.4.0/, 1.3.1/, ..."]
    end
    
    VersionFile --> ConfRelease
    ConfRelease --> Dev
    
    Dev --> DevURL
    Stable --> StableURL
    V140 --> VersionURL
    V131 --> VersionURL
    V130 --> VersionURL
    Older --> VersionURL
    
    BaseURL --> DevURL
    BaseURL --> StableURL
    BaseURL --> VersionURL
    
    DevURL --> DevFolder
    StableURL --> StableFolder
    VersionURL --> VersionFolders
    
    DevFolder --> S3Bucket
    StableFolder --> S3Bucket
    VersionFolders --> S3Bucket
```

### Version File Structure

The version is maintained in multiple locations:

1. **VERSION**: Contains the current package version (e.g., `1.5.1`)
2. **conf.py**: The `release` variable matches the VERSION file
3. **versions.rst**: Lists all available documentation versions with links

### Available Versions

The [docs/versions.rst:1-31]() file maintains a list of all published documentation versions:

| Version Type | URL Pattern | Example |
|--------------|-------------|---------|
| Development | `/dev/` | `auto.gluon.ai/dev/index.html` |
| Stable | `/stable/` | `auto.gluon.ai/stable/index.html` |
| Specific Version | `/X.Y.Z/` | `auto.gluon.ai/1.4.0/index.html` |
| Legacy | `/0.0.15/` | `auto.gluon.ai/0.0.15/index.html` |

The documentation tracks versions back to 0.0.15, with all major and minor releases documented.

Sources: [VERSION:1-1](), [docs/conf.py:7-7](), [docs/versions.rst:1-31]()

## Social Media Integration

The documentation includes Open Graph meta tags for rich social media previews:

### Open Graph Configuration

```python
ogp_site_url = "https://auto.gluon.ai/"
ogp_description_length = 300
ogp_site_name = "AutoGluon"
ogp_image = "https://auto.gluon.ai/dev/_static/autogluon-logo.jpg"
ogp_image_alt = "AutoGluon Logo"
ogp_type = "website"
ogp_custom_meta_tags = [
    '<meta name="twitter:card" content="summary_large_image">',
    '<meta name="twitter:site" content="@autogluon">',
    '<meta property="og:title" content="AutoGluon: Fast and Accurate ML in 3 Lines of Code">',
    '<meta property="og:description" content="With just a few lines of code, you can train and deploy high-accuracy machine learning and deep learning models on image, text, time series, and tabular data.">',
]
```

This configuration ensures that when documentation pages are shared on Twitter, Facebook, LinkedIn, or other platforms, they display with:
- AutoGluon logo image
- Consistent title and description
- Proper card format

Sources: [docs/conf.py:103-114](), [docs/_static/autogluon-logo.jpg:1-1363]()

## Build Dependencies

The documentation build requires specific Python packages beyond the core AutoGluon dependencies.

### Environment Configuration

The [docs/build.yml:1-16]() provides a conda environment definition:

```yaml
dependencies:
- python=3.10
- pip
- pip:
  - ruff
  - sphinx
  - furo
  - myst_parser
  - myst-nb
  - sphinx-material
  - sphinx-togglebutton
  - sphinx-copybutton
  - sphinx-design
  - sphinx-inline-tabs
  - sphinxcontrib-googleanalytics
```

### Requirements File

The [docs/requirements_doc.txt:1-11]() provides pip requirements:

```
ipykernel<7.0.0
furo
myst_nb
sphinx
sphinx-copybutton
sphinx-design
sphinx-inline-tabs
sphinx-togglebutton
sphinxext-opengraph
sphinxcontrib-googleanalytics
```

### Key Dependencies

| Package | Purpose |
|---------|---------|
| **sphinx** | Core documentation generator |
| **furo** | Documentation theme |
| **myst-nb** | Notebook execution and rendering |
| **myst_parser** | MyST Markdown parser |
| **ipykernel** | Jupyter kernel for notebook execution (pinned to <7.0.0) |
| **sphinx-copybutton** | Copy button functionality |
| **sphinx-design** | UI components (cards, grids, badges) |
| **sphinxext-opengraph** | Open Graph meta tags |
| **sphinxcontrib-googleanalytics** | Analytics integration |

The `ipykernel` version is pinned to avoid compatibility issues with notebook execution.

Sources: [docs/build.yml:1-16](), [docs/requirements_doc.txt:1-11]()

## Documentation Build Process

The complete documentation build process involves multiple stages from source files to hosted HTML.

```mermaid
graph TB
    subgraph "Source Files"
        RST["*.rst Files<br/>index.rst<br/>versions.rst"]
        MD["*.md Files<br/>Release Notes"]
        Notebooks["*.ipynb Files<br/>tutorials/"]
        PythonCode["Python Source<br/>autogluon/*/"]
    end
    
    subgraph "Sphinx Build Process"
        SphinxBuild["sphinx-build Command"]
        ReadFiles["Read Source Files"]
        ParseMyST["Parse MyST Markdown"]
        ExecuteNB["Execute Notebooks<br/>myst-nb"]
        ExtractAPI["Extract API Docs<br/>autodoc"]
        GenerateSummary["Generate Summaries<br/>autosummary"]
        RenderHTML["Render HTML<br/>Furo Theme"]
    end
    
    subgraph "Build Outputs"
        BuildDir["_build/<br/>HTML Output"]
        StaticAssets["_static/<br/>CSS, JS, Images"]
        APIPages["api/<br/>API Reference"]
        TutorialPages["tutorials/<br/>Tutorial HTML"]
        JupyterExecute["jupyter_execute/<br/>Notebook Cache"]
    end
    
    subgraph "Hosting"
        S3Upload["Upload to S3"]
        S3Bucket["S3 Documentation<br/>Bucket"]
        CDN["CloudFront/CDN"]
        PublicURL["auto.gluon.ai"]
    end
    
    RST --> ReadFiles
    MD --> ReadFiles
    Notebooks --> ReadFiles
    PythonCode --> ExtractAPI
    
    SphinxBuild --> ReadFiles
    ReadFiles --> ParseMyST
    ReadFiles --> ExecuteNB
    ReadFiles --> ExtractAPI
    
    ParseMyST --> RenderHTML
    ExecuteNB --> RenderHTML
    ExtractAPI --> GenerateSummary
    GenerateSummary --> RenderHTML
    
    RenderHTML --> BuildDir
    RenderHTML --> StaticAssets
    RenderHTML --> APIPages
    RenderHTML --> TutorialPages
    ExecuteNB --> JupyterExecute
    
    BuildDir --> S3Upload
    S3Upload --> S3Bucket
    S3Bucket --> CDN
    CDN --> PublicURL
```

### Build Command

The documentation is built using the standard Sphinx build command:

```bash
sphinx-build -b html docs/ docs/_build/html/
```

For selective notebook execution:
```bash
sphinx-build -b html -t tabular docs/ docs/_build/html/
```

### Build Stages

1. **Source Reading**: Sphinx reads all source files (RST, Markdown, notebooks)
2. **MyST Parsing**: MyST extension converts enhanced Markdown to docutils AST
3. **Notebook Execution**: myst-nb executes all notebooks (unless excluded)
4. **API Extraction**: autodoc extracts docstrings from Python source
5. **Summary Generation**: autosummary creates API reference pages
6. **HTML Rendering**: Furo theme renders final HTML with navigation and styling
7. **Asset Copying**: Static files (CSS, JS, images) copied to output
8. **S3 Upload**: Built documentation uploaded to S3 (via CI/CD)

### Excluded Patterns

The build excludes certain patterns from the output:

```python
exclude_patterns = [
    "_build",
    "_templates",
    "README.md",
    "ReleaseInstructions.md",
    "jupyter_execute",
]
```

Sources: [docs/conf.py:62-68](), [docs/conf.py:45-45]()

## Master Document and Structure

The documentation structure is controlled by the master document and various configuration options:

### Master Document Configuration

```python
master_doc = "index"
numfig = True
numfig_secnum_depth = 2
math_numfig = True
math_number_all = True
```

- **master_doc**: Sets `index` as the root document (index.rst)
- **numfig**: Enables automatic figure numbering
- **numfig_secnum_depth = 2**: Numbers figures by section up to 2 levels deep
- **math_numfig**: Enables numbering for math equations
- **math_number_all**: Numbers all equations (not just referenced ones)

### Tutorial Organization

Tutorials are organized in the `tutorials/` directory with subdirectories for each predictor type:
- `tutorials/tabular/`: TabularPredictor tutorials
- `tutorials/timeseries/`: TimeSeriesPredictor tutorials  
- `tutorials/multimodal/`: MultiModalPredictor tutorials

Each tutorial is a Jupyter notebook that gets executed during build and rendered as an HTML page.

Sources: [docs/conf.py:69-73](), [docs/conf.py:47-59]()

## Analytics and Monitoring

The documentation includes Google Analytics for usage tracking:

```python
googleanalytics_id = "G-6XDS99SP0C"
```

This tracking ID is configured through the `sphinxcontrib-googleanalytics` extension and allows the AutoGluon team to monitor:
- Page views and popular documentation pages
- User navigation patterns
- Geographic distribution of users
- Documentation version usage

The analytics data helps inform documentation improvements and understand which features are most used by the community.

Sources: [docs/conf.py:38-38]()