<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/weatherbench2 · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-build.yml](.github/workflows/ci-build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [docs/assets/wb2-logo-wide.png](docs/assets/wb2-logo-wide.png)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/submit.md](docs/source/submit.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [weatherbench2/__init__.py](weatherbench2/__init__.py)

</details>



WeatherBench2 is a comprehensive framework for evaluating and comparing weather forecasting models, including both traditional numerical weather prediction models and modern data-driven approaches. This document provides a high-level overview of the system architecture, main components, and key workflows.

For detailed information about specific evaluation metrics, see [Metrics System](#2.1). For data processing workflows, see [Data Processing Pipeline](#3). For installation and development setup, see [Installation and Development](#6).

## Purpose and Scope

WeatherBench2 serves as a standardized evaluation platform that enables:

- **Comparative evaluation** of weather forecasting models using over 94 different metrics
- **Scalable processing** of large weather datasets using Apache Beam for distributed computation
- **Standardized data formats** using Zarr and NetCDF with cloud-optimized storage
- **Reproducible benchmarks** through consistent evaluation protocols and publicly available datasets
- **Community collaboration** via open-source code and a public leaderboard website

The framework handles the complete evaluation pipeline from raw forecast data to final performance metrics and visualizations.

**Sources:** [README.md:11-26](), [docs/source/index.md:5-13](), [setup.py:15-68]()

## System Architecture

WeatherBench2 follows a modular architecture with distinct layers for evaluation, data processing, and infrastructure:

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["Command Line Scripts<br/>scripts/*.py"]
        WEB["WeatherBench Website<br/>Public Leaderboard"]
    end
    
    subgraph "Core Evaluation Engine"
        EVAL["evaluation.py<br/>EvaluationConfig"]
        METRICS["metrics.py<br/>Metric classes"]
        CONFIG["config.py<br/>Configuration system"]
    end
    
    subgraph "Data Processing Layer"
        DERIVED["derived_variables.py<br/>DerivedVariable classes"]
        SLICE["slice_dataset.py<br/>Dataset slicing"]
        REGRID["regrid.py<br/>Regridding pipeline"]
        CLIM["compute_climatology.py<br/>Climatology computation"]
    end
    
    subgraph "Processing Infrastructure"
        BEAM["Apache Beam<br/>Distributed processing"]
        XARRAY["xarray + xarray-beam<br/>Data manipulation"]
        STORAGE["Zarr/NetCDF<br/>Cloud storage"]
    end
    
    subgraph "Supporting Systems"
        VIZ["visualization.py<br/>Plotting functions"]
        UTILS["utils.py<br/>Helper functions"]
        REGIONS["regions.py<br/>Geographic regions"]
    end
    
    CLI --> EVAL
    CLI --> CONFIG
    EVAL --> METRICS
    EVAL --> DERIVED
    EVAL --> BEAM
    SLICE --> BEAM
    REGRID --> BEAM
    CLIM --> BEAM
    BEAM --> XARRAY
    XARRAY --> STORAGE
    EVAL --> VIZ
    METRICS --> REGIONS
    EVAL --> UTILS
```

**Sources:** [weatherbench2/evaluation.py:1-50](), [weatherbench2/metrics.py:1-100](), [scripts/evaluate.py:1-50](), [weatherbench2/config.py:1-50]()

## Core Components

### Evaluation Framework

The evaluation system is centered around the `evaluate.py` script which orchestrates the entire evaluation pipeline:

```mermaid
graph LR
    subgraph "Main Evaluation Pipeline"
        SCRIPT["scripts/evaluate.py<br/>main()"]
        CONFIG_CLS["config.py<br/>EvaluationConfig"]
        EVAL_CLS["evaluation.py<br/>evaluate_in_memory()<br/>evaluate_with_beam()"]
    end
    
    subgraph "Metric Computation"
        BASE["Metric base class<br/>compute()"]
        DET["Deterministic metrics<br/>MSE, MAE, ACC"]
        PROB["Probabilistic metrics<br/>CRPS, BrierScore"]
        ENS["Ensemble metrics<br/>EnsembleMetric"]
    end
    
    subgraph "Data Sources"
        FORECAST["Forecast data<br/>Zarr files"]
        OBS["Observation data<br/>Zarr files"]
        CLIMATOLOGY["Climatology data<br/>Reference baselines"]
    end
    
    SCRIPT --> CONFIG_CLS
    CONFIG_CLS --> EVAL_CLS
    EVAL_CLS --> BASE
    BASE --> DET
    BASE --> PROB
    BASE --> ENS
    EVAL_CLS --> FORECAST
    EVAL_CLS --> OBS
    EVAL_CLS --> CLIMATOLOGY
```

**Sources:** [scripts/evaluate.py:1-200](), [weatherbench2/evaluation.py:1-100](), [weatherbench2/metrics.py:1-200]()

### Data Processing Infrastructure

WeatherBench2 supports both small-scale in-memory processing and large-scale distributed processing:

| Processing Mode | Use Case | Key Components |
|---|---|---|
| **In-memory** | Small datasets, development | `evaluate_in_memory()`, local xarray operations |
| **Apache Beam** | Large datasets, production | `evaluate_with_beam()`, distributed computation |
| **Cloud-native** | Scalable storage | Zarr format, GCS integration |

The system automatically selects the appropriate processing mode based on dataset size and available resources.

**Sources:** [weatherbench2/evaluation.py:50-150](), [setup.py:18-29]()

## Key Workflows

### Standard Evaluation Workflow

```mermaid
flowchart TD
    START["Input: Forecast + Observation data"]
    PREPROCESS["Data Preprocessing<br/>slice_dataset.py<br/>regrid.py"]
    DERIVE["Compute Derived Variables<br/>derived_variables.py"]
    EVALUATE["Run Evaluation<br/>evaluate.py"]
    METRICS["Compute Metrics<br/>metrics.py classes"]
    OUTPUT["Output Results<br/>NetCDF/Zarr files"]
    VISUALIZE["Generate Visualizations<br/>visualization.py"]
    
    START --> PREPROCESS
    PREPROCESS --> DERIVE
    DERIVE --> EVALUATE
    EVALUATE --> METRICS
    METRICS --> OUTPUT
    OUTPUT --> VISUALIZE
    
    EVALUATE -.->|"Large datasets"| BEAM_PROC["Apache Beam<br/>Distributed processing"]
    EVALUATE -.->|"Small datasets"| LOCAL_PROC["In-memory<br/>Local processing"]
```

**Sources:** [scripts/evaluate.py:1-100](), [scripts/slice_dataset.py:1-50](), [scripts/regrid.py:1-50]()

### Configuration System

WeatherBench2 uses a dataclass-based configuration system that provides type safety and clear parameter definitions:

- **`EvaluationConfig`**: Main configuration for evaluation runs
- **`Selection`**: Defines which variables, regions, and time periods to evaluate
- **`Data`**: Specifies input data paths and formats  
- **`Paths`**: Output directory structure
- **`Eval`**: Evaluation-specific parameters

**Sources:** [weatherbench2/config.py:1-200]()

## Technology Stack

WeatherBench2 is built on a modern Python data science stack:

| Component | Technology | Purpose |
|---|---|---|
| **Data manipulation** | xarray, xarray-beam | Multi-dimensional array operations |
| **Distributed computing** | Apache Beam | Scalable data processing |
| **Storage formats** | Zarr, NetCDF | Cloud-optimized scientific data |
| **Scientific computing** | NumPy, SciPy, JAX | Mathematical operations |
| **Machine learning** | scikit-learn | Statistical metrics |
| **Visualization** | matplotlib | Plotting and charts |
| **Cloud integration** | gcsfs, Apache Beam[gcp] | Google Cloud Platform support |

**Sources:** [setup.py:18-50](), [.github/workflows/ci-build.yml:40-50]()

## Installation and Basic Usage

WeatherBench2 can be installed directly from the GitHub repository:

```bash
git clone https://github.com/google-research/weatherbench2.git
cd weatherbench2
pip install .
```

For distributed processing on Google Cloud Platform:
```bash
pip install .[gcp]
```

The primary entry point is the evaluation script:
```bash
python scripts/evaluate.py --config_path=path/to/config.py
```

**Sources:** [README.md:19-42](), [docs/source/index.md:17-42](), [setup.py:52-68]()

---

