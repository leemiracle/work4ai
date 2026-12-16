<!-- source: DeepWiki mcp.deepwiki.com · repo autogluon/autogluon · page 1 Overview · fetched 2026-11-19 -->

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

