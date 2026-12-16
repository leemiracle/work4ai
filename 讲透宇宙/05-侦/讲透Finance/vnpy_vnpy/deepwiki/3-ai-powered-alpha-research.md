<!-- source: DeepWiki mcp.deepwiki.com · repo vnpy/vnpy · page 3 AI-Powered Alpha Research · fetched 2026-11-12 -->

# AI-Powered Alpha Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/info/alpha.md](docs/community/info/alpha.md)
- [vnpy/alpha/__init__.py](vnpy/alpha/__init__.py)
- [vnpy/alpha/dataset/processor.py](vnpy/alpha/dataset/processor.py)
- [vnpy/alpha/lab.py](vnpy/alpha/lab.py)
- [vnpy/alpha/logger.py](vnpy/alpha/logger.py)

</details>



The Alpha Research module (`vnpy.alpha`) provides a comprehensive machine learning framework for quantitative factor research and systematic strategy development [vnpy/alpha/__init__.py:1-22](). This module implements an end-to-end research pipeline covering data management, feature engineering, model training, and strategy backtesting using modern ML techniques.

The system is designed for researchers developing data-driven trading strategies using large-scale market datasets and machine learning models. For rule-based strategy development, see [CTA Strategy Engine](#4.1). For traditional backtesting without ML components, see [Backtesting and Analysis](#5).

## System Architecture

The `vnpy.alpha` module implements a structured architecture linking core research classes, data management utilities, and preprocessing components:

```mermaid
graph TB
    subgraph "Core Classes"
        AlphaLab["AlphaLab"]
        AlphaDataset["AlphaDataset"]
        AlphaModel["AlphaModel"]
        AlphaStrategy["AlphaStrategy"]
        BacktestingEngine["BacktestingEngine"]
    end
    
    subgraph "Data Layer"
        BarData["BarDataStorage"]
        ComponentData["IndexComponents"]
        ContractSettings["ContractSettings"]
    end
    
    subgraph "Feature Layer"
        Alpha158["Alpha158"]
        DataProxy["DataProxy"]
        TSFunction["ts_function"]
        CSFunction["cs_function"]
        TAFunction["ta_function"]
    end
    
    subgraph "Model Layer"
        LassoModel["LassoModel"]
        LightGBMModel["LightGBMModel"]
        MLPModel["MLPModel"]
    end
    
    subgraph "Strategy Layer"
        EquityDemoStrategy["AlphaStrategy"]
        BacktestResults["BacktestResults"]
        TradingSignals["TradingSignals"]
    end
    
    AlphaLab --> BarData
    AlphaLab --> ComponentData
    AlphaLab --> ContractSettings
    
    AlphaDataset --> Alpha158
    AlphaDataset --> DataProxy
    DataProxy --> TSFunction
    DataProxy --> CSFunction
    DataProxy --> TAFunction
    
    AlphaModel --> LassoModel
    AlphaModel --> LightGBMModel
    AlphaModel --> MLPModel
    
    AlphaStrategy --> EquityDemoStrategy
    BacktestingEngine --> BacktestResults
    AlphaStrategy --> TradingSignals
```

**vnpy.alpha Architecture Overview**

Sources: [vnpy/alpha/__init__.py:1-18](), [vnpy/alpha/lab.py:23-49]()

## Detailed Components

The AI research workflow is divided into specialized sub-modules. For in-depth documentation, please refer to the following child pages:

### [Overview and Workflow](#3.1)
An introduction to the end-to-end AI quantitative workflow. This covers the transition from raw data acquisition via `AlphaLab` to signal generation and strategy deployment.
For details, see [Overview and Workflow](#3.1).

### [AlphaDataset and Feature Engineering](#3.2)
Documentation for the `AlphaDataset` class and the feature engineering engine. It details how to use `ts_function`, `cs_function`, and `ta_function` libraries to build factor sets like `Alpha158` and `Alpha101` using Polars-based vectorized expressions.
For details, see [AlphaDataset and Feature Engineering](#3.2).

### [Machine Learning Models](#3.3)
Details on the `AlphaModel` interface and its concrete implementations, including `LassoModel`, `LightGBMModel`, and `MLPModel`. This section explains the training (`fit`) and prediction (`predict`) workflows across different data `Segment` types.
For details, see [Machine Learning Models](#3.3).

### [Alpha Strategy Development](#3.4)
Explains how to implement trading logic using the `AlphaStrategy` template. It covers rebalancing, signal ranking, and position management for both cross-sectional and time-series strategies.
For details, see [Alpha Strategy Development](#3.4).

### [Research Lab and Notebooks](#3.5)
A guide to the `AlphaLab` environment which manages persistent storage for market data, datasets, models, and signals. It includes walkthroughs of the provided Jupyter notebooks for end-to-end research.
For details, see [Research Lab and Notebooks](#3.5).

## Research Laboratory (AlphaLab)

The `AlphaLab` class provides centralized management of research artifacts with persistent storage and retrieval capabilities [vnpy/alpha/lab.py:26-57]():

```mermaid
graph TB
    subgraph "AlphaLabFileSystem"
        lab_path["lab_path"]
        
        subgraph "MarketDataStorage"
            daily_path["daily"]
            minute_path["minute"]
            component_path["component"]
        end
        
        subgraph "ResearchArtifacts"
            dataset_path["dataset"]
            model_path["model"]
            signal_path["signal"]
        end
        
        contract_path["contract_json"]
    end
    
    subgraph "AlphaLabMethods"
        BarDataMethods["save_bar_data<br/>load_bar_data<br/>load_bar_df"]
        ComponentMethods["save_component_data<br/>load_component_data"]
        DatasetMethods["save_dataset<br/>load_dataset"]
        ModelMethods["save_model<br/>load_model"]
        SignalMethods["save_signal<br/>load_signal"]
        ContractMethods["add_contract_setting"]
    end
    
    daily_path --> BarDataMethods
    minute_path --> BarDataMethods
    component_path --> ComponentMethods
    dataset_path --> DatasetMethods
    model_path --> ModelMethods
    signal_path --> SignalMethods
    contract_path --> ContractMethods
```

**AlphaLab Data Management Architecture**

### Key Data Management Features

| Data Type | Storage Format | Key Methods | Purpose |
|-----------|---------------|-------------|---------|
| Market Data | Parquet files | `save_bar_data()`, `load_bar_df()` [vnpy/alpha/lab.py:58-210]() | OHLCV historical data |
| Index Components | Shelve database | `load_component_data()` [vnpy/alpha/lab.py:6-7]() | Time-varying universe definition |
| Datasets | Pickle files | `save_dataset()`, `load_dataset()` [vnpy/alpha/lab.py:7-7]() | Feature matrices and labels |
| Models | Pickle files | `save_model()`, `load_model()` [vnpy/alpha/lab.py:7-7]() | Trained ML models |
| Signals | Parquet files | `save_signal()`, `load_signal()` | Trading predictions |
| Contract Settings | JSON file | `add_contract_setting()` [vnpy/alpha/lab.py:5-5]() | Trading parameters |

The `load_bar_df()` method implements automatic data preprocessing including date range filtering and interval parsing for research use [vnpy/alpha/lab.py:167-210]().

Sources: [vnpy/alpha/lab.py:20-50](), [vnpy/alpha/lab.py:167-210](), [vnpy/alpha/dataset/processor.py:13-36]()

## Installation and Dependencies

The Alpha Research module requires additional dependencies beyond the core VeighNa installation. Install the complete alpha research environment using the `[alpha]` extra.

### Core Dependencies

| Package | Purpose |
|---------|---------|
| `polars` | High-performance DataFrame operations [vnpy/alpha/lab.py:15-15]() |
| `scikit-learn` | Machine learning algorithms (Lasso, etc.) |
| `lightgbm` | Gradient boosting models |
| `torch` | Neural network frameworks (MLP) |
| `alphalens-reloaded` | Factor performance analysis |

The `vnpy.alpha` module relies heavily on `polars` for vectorized dataset transformations and expression evaluations [vnpy/alpha/dataset/processor.py:8-8]().

Sources: [vnpy/alpha/lab.py:15-15](), [vnpy/alpha/dataset/processor.py:1-12]()

---

