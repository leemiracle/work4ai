# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The `rliable` library is an open-source Python package designed for reliable evaluation of reinforcement learning (RL) and machine learning (ML) benchmarks. It addresses the statistical challenges of benchmark evaluation, enabling researchers to make more rigorous and reproducible claims about algorithm performance, even with limited runs. This page provides a high-level overview of the library's purpose, key components, and functionality.

For detailed installation instructions, see [Installation and Setup](#2). For in-depth explanations of the statistical methods used, see [Core Concepts](#3).

## Key Features and Components

`rliable` provides three main categories of functionality:

1. **Statistical Uncertainty Quantification**: Stratified bootstrap confidence intervals to quantify uncertainty in aggregate performance metrics
2. **Performance Variability Analysis**: Performance profiles to visualize score distributions across tasks and runs
3. **Robust Aggregate Metrics**: Statistical measures that provide more reliable comparison between algorithms than traditional metrics

```mermaid
graph TD
    User["User/Researcher"] --> |"Uses"| Rliable["rliable Library"]
    
    subgraph "Core Components"
        Library["library module"]
        Metrics["metrics module"] 
        PlotUtils["plot_utils module"]
    end
    
    Rliable --> Library
    Rliable --> Metrics
    Rliable --> PlotUtils
    
    Library --> |"Provides"| Bootstrap["Stratified Bootstrap"]
    Library --> |"Calculates"| Intervals["Interval Estimates"]
    Library --> |"Creates"| Profiles["Performance Profiles"]
    
    Metrics --> |"Calculates"| AggMetrics["Aggregate Metrics"]
    
    PlotUtils --> |"Visualizes"| Visualizations["Result Visualizations"]
    
    AggMetrics --> |"Input for"| Intervals
    Intervals --> |"Input for"| Visualizations
    Profiles --> |"Input for"| Visualizations
```

**Diagram Title: High-Level Architecture of rliable Library**

Sources: [README.md:12-20]()

## Library Structure

The `rliable` library is organized into three main modules:

1. **library module** (`rliable.library`): Contains core statistical functionality including bootstrap methods and performance profile creation
2. **metrics module** (`rliable.metrics`): Provides functions for calculating aggregate performance metrics
3. **plot_utils module** (`rliable.plot_utils`): Includes visualization functions for creating informative plots

Typical import pattern:

```python
from rliable import library as rly
from rliable import metrics
from rliable import plot_utils
```

Sources: [README.md:54-60]()

## Evaluation Workflow

The typical workflow for using `rliable` to evaluate RL algorithms involves the following steps:

```mermaid
flowchart LR
    A["Algorithm Performance Data"] --> B["Score Dictionary"]
    B --> C["Statistical Analysis"]
    
    subgraph "Statistical Analysis"
        C --> D["get_interval_estimates()"]
        D --> E["Aggregate Metrics Calculation"]
        E --> F["Confidence Intervals"]
    end
    
    F --> G1["Performance Profiles"]
    F --> G2["Interval Estimates"]
    F --> G3["Sample Efficiency Curves"]
    F --> G4["Probability of Improvement"]
    
    G1 & G2 & G3 & G4 --> H["Visualization Functions"]
    H --> I["Research Conclusions"]
```

**Diagram Title: Data Flow for Algorithm Evaluation with rliable**

Sources: [README.md:62-125]()

## Statistical Methods

### Stratified Bootstrap Confidence Intervals

`rliable` uses stratified bootstrap sampling to generate confidence intervals around performance metrics. This approach:

- Treats each task as a stratum
- Resamples with replacement within each task
- Provides robust uncertainty estimates even with limited runs

### Performance Profiles

Performance profiles visualize the distribution of scores across all runs and tasks. They show:

- The fraction of runs exceeding a given performance threshold
- The variability of algorithm performance
- The tail behavior of score distributions

```mermaid
graph TD
    subgraph "Performance Profile Creation"
        Scores["Score Matrices<br/>(num_runs × num_tasks)"] --> SD["score_distributions()"]
        SD --> CPP["create_performance_profile()"]
        CPP --> PP["Performance Profiles"]
        PP --> PPV["plot_performance_profiles()"]
        PPV --> Viz["Visualization"]
    end
```

**Diagram Title: Performance Profile Generation Process**

Sources: [README.md:128-162]()

## Aggregate Metrics

`rliable` provides several robust aggregate metrics for summarizing algorithm performance:

| Metric | Function | Description |
|--------|----------|-------------|
| Interquartile Mean (IQM) | `metrics.aggregate_iqm()` | Mean of middle 50% of scores; robust to outliers but more statistically efficient than median |
| Optimality Gap | `metrics.aggregate_optimality_gap()` | Average difference from optimal score across tasks |
| Probability of Improvement | `metrics.probability_of_improvement()` | Probability that one algorithm outperforms another across all tasks and runs |
| Median | `metrics.aggregate_median()` | Traditional median across all runs |
| Mean | `metrics.aggregate_mean()` | Traditional mean across all runs |

These metrics can be computed with confidence intervals using the `get_interval_estimates()` function.

Sources: [README.md:10-20](), [README.md:62-83]()

## Visualization Functions

The `plot_utils` module provides specialized visualization functions:

```mermaid
graph LR
    subgraph "Input Data"
        Scores["Score Dictionary"] 
        PointEst["Point Estimates"]
        IntervalEst["Interval Estimates"]
        ProbEst["Probability Estimates"]
    end
    
    subgraph "Plotting Functions"
        PerfProf["plot_performance_profiles()"]
        IntEst["plot_interval_estimates()"]
        SampEff["plot_sample_efficiency_curve()"]
        ProbImp["plot_probability_of_improvement()"]
    end
    
    subgraph "Output Visualizations"
        PerfViz["Performance Profiles"]
        MetricViz["Metric Comparisons"]
        EffViz["Sample Efficiency Curves"]
        ProbViz["Probability of Improvement"]
    end
    
    Scores --> PerfProf
    PointEst --> IntEst
    IntervalEst --> IntEst
    PointEst --> SampEff
    IntervalEst --> SampEff
    ProbEst --> ProbImp
    
    PerfProf --> PerfViz
    IntEst --> MetricViz
    SampEff --> EffViz
    ProbImp --> ProbViz
```

**Diagram Title: rliable Visualization System**

Sources: [README.md:83-125](), [README.md:128-162]()

## Dependencies

`rliable` depends on the following Python packages:

- `arch` (≥5.3.1, <8.0): For statistical functions
- `scipy` (≥1.7.0): For scientific computing
- `numpy` (≥1.16.4): For numerical operations
- `absl-py` (≥0.9.0): For utilities
- `seaborn` (≥0.11.2): For visualization
- `pandas` (≥1.0): For data manipulation

Sources: [README.md:165-173]()

## Example Applications

The library has been used to evaluate algorithms on several popular RL benchmarks:

- Atari Learning Environment (ALE)
- Atari 100k
- DeepMind Control Suite
- Procgen Benchmark

An interactive Colab notebook is available to demonstrate usage with these benchmarks.

Sources: [README.md:25-34]()

## Academic Context

`rliable` was introduced in the NeurIPS 2021 Outstanding Paper "Deep Reinforcement Learning at the Edge of the Statistical Precipice." The library addresses the need for more rigorous statistical evaluation in deep reinforcement learning research.

Sources: [README.md:36-38]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and configuring the `rliable` library for reliable evaluation of reinforcement learning algorithms. For information about using the library's statistical methods, see [Core Concepts](#3). For API details, see [API Reference](#4).

## Installation Methods

### Using pip

The recommended method for installation is using pip:

```bash
# Install the latest version
pip install rliable

# Install a specific version
pip install rliable==1.2.0
```

### Installing from Source

For the latest development version:

```bash
git clone https://github.com/google-research/rliable.git
cd rliable
pip install .
```

### Installation Process

```mermaid
flowchart TD
    User["User"] --> Installation["Installation Methods"]
    Installation --> PyPI["PyPI Package"]
    Installation --> Source["Source Repository"]
    
    PyPI --> PipCommand["pip install rliable"]
    Source --> GitCommand["git clone & pip install ."]
    
    PipCommand --> SetupProcess["setup.py install"]
    GitCommand --> SetupProcess
    
    SetupProcess --> Dependencies["Install Dependencies"]
    Dependencies --> Verification["Import Verification"]
```

Sources: [setup.py:42-84]()

## Dependencies

`rliable` requires several Python packages that are automatically installed during setup:

| Package | Version Requirement | Purpose |
|---------|---------------------|---------|
| arch | >= 5.3.1, < 8.0 | Bootstrap implementation for time-series analysis |
| scipy | >= 1.7.0 | Scientific computing and statistical functions |
| numpy | >= 1.16.4 | Numerical operations and array manipulations |
| seaborn | >= 0.11.2 | Statistical data visualization |
| pandas | >= 1.0 | Data manipulation and analysis |
| absl-py | >= 0.9.0 | Google's Python utilities for flags, logging |

```mermaid
flowchart LR
    subgraph "rliable Package Dependencies"
        rliable["rliable Package"] --> StatLibs["Statistical Libraries"]
        rliable --> DataViz["Data & Visualization"]
        rliable --> Utils["Utility Libraries"]
        
        StatLibs --> arch["arch\n(Bootstrap implementation)"]
        StatLibs --> scipy["scipy\n(Statistical functions)"]
        StatLibs --> numpy["numpy\n(Array operations)"]
        
        DataViz --> seaborn["seaborn\n(Plot styling)"]
        DataViz --> pandas["pandas\n(Data frames)"]
        
        Utils --> absl["absl-py\n(Logging & flags)"]
    end
    
    arch --> Bootstrap["library.stratified_bootstrap()"]
    scipy --> Intervals["library.get_interval_estimates()"]
    numpy --> Arrays["Array operations in metrics.py"]
    
    seaborn --> Plots["plot_utils visualization functions"]
    pandas --> DataFrames["Data handling in plot_utils.py"]
```

Sources: [setup.py:29-36]()

## Python Compatibility

`rliable` supports Python 3.5 through 3.8 as specified in the package configuration:

```mermaid
flowchart LR
    subgraph "Python Version Support"
        Python["Python Requirements"] --> PY35["Python 3.5"]
        Python --> PY36["Python 3.6"]
        Python --> PY37["Python 3.7"]
        Python --> PY38["Python 3.8"]
    end
```

Sources: [setup.py:59-64]()

## Package Structure

After installation, the `rliable` package provides the following key modules:

```mermaid
flowchart TD
    subgraph "rliable Package Structure"
        rliable["rliable Package"] --> library["library.py\n(Core statistical methods)"]
        rliable --> metrics["metrics.py\n(Aggregate metrics)"]
        rliable --> plot_utils["plot_utils.py\n(Visualization)"]
        
        library --> bootstrap["stratified_bootstrap()\nBootstrap resampling"]
        library --> independentBootstrap["stratified_independent_bootstrap()\nIndependent bootstrap"]
        library --> intervals["get_interval_estimates()\nConfidence intervals"]
        library --> profiles["create_performance_profile()\nPerformance distributions"]
        
        metrics --> iqm["aggregate_iqm()\nInterquartile Mean"]
        metrics --> mean["aggregate_mean()\nMean metrics"]
        metrics --> median["aggregate_median()\nMedian metrics"]
        metrics --> optGap["aggregate_optimality_gap()\nGap metrics"]
        
        plot_utils --> perfPlots["plot_performance_profiles()\nScore distributions"]
        plot_utils --> intervalPlots["plot_interval_estimates()\nMetric comparisons"]
        plot_utils --> efficiencyPlots["plot_sample_efficiency_curve()\nLearning curves"]
    end
```

## Verification

To verify successful installation, import the package in Python:

```python
import rliable

# For more detailed verification, check key modules
from rliable import library
from rliable import metrics
from rliable import plot_utils

# Verify key functions are available
print([f for f in dir(library) if not f.startswith('_')])
```

If no errors occur, the installation was successful.

## Virtual Environment (Recommended)

To avoid dependency conflicts, it's recommended to use a virtual environment:

```bash
# Create virtual environment
python -m venv rliable_env

# Activate on Linux/Mac
source rliable_env/bin/activate

# Activate on Windows
rliable_env\Scripts\activate

# Install rliable
pip install rliable
```

## Troubleshooting

### Common Issues

1. **Dependency Conflicts**: Use a virtual environment as described above.

2. **Installation Fails**: Verify Python version compatibility (3.5-3.8).
   ```bash
   python --version
   ```

3. **Import Errors**: Update pip before installation.
   ```bash
   pip install --upgrade pip
   ```

4. **Version Compatibility**: If you encounter issues with specific dependency versions, check the required versions in [setup.py:29-36]() and ensure they're correctly installed.

### Getting Support

For unresolved issues:
- Check existing [GitHub issues](https://github.com/google-research/rliable/issues)
- Open a new issue with details about your environment and the error encountered

Sources: [setup.py:79-81]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rliable/library.py](rliable/library.py)

</details>



This document explains the fundamental statistical concepts and methodologies implemented in the rliable library. The rliable package provides tools for reliable evaluation of reinforcement learning and machine learning benchmarks, with a focus on quantifying uncertainty and analyzing performance variability across tasks and runs.

For installation instructions, see [Installation and Setup](#2).

## Statistical Foundation

The rliable library addresses three key challenges in evaluating reinforcement learning algorithms:

1. **Uncertainty Quantification**: Providing confidence intervals around aggregate performance metrics
2. **Performance Variability Analysis**: Analyzing how algorithm performance varies across different tasks and runs
3. **Robust Metrics**: Offering alternative performance metrics that are more statistically reliable than traditional ones

```mermaid
flowchart TD
    User["User Data"]
    SB["Stratified Bootstrap"]
    IE["Interval Estimates"]
    PP["Performance Profiles"]
    AM["Aggregate Metrics"]
    VI["Visualizations"]

    User -->|"Algorithm scores\n(num_runs × num_tasks)"| SB
    SB -->|"Bootstrap samples"| IE
    AM -->|"Compute metrics"| IE
    IE -->|"CIs for metrics"| VI
    User -->|"Score thresholds"| PP
    PP -->|"Performance profiles"| VI
```

Sources: [README.md:4-20](), [rliable/library.py:14-15]()

## Stratified Bootstrap

The stratified bootstrap is a resampling technique implemented in rliable to account for the hierarchical structure of reinforcement learning evaluation data (runs nested within tasks).

There are two primary bootstrap implementations in rliable:

1. **StratifiedBootstrap** - Used for resampling when evaluating a single algorithm
2. **StratifiedIndependentBootstrap** - Used when comparing multiple algorithms with potentially different numbers of runs

```mermaid
classDiagram
    class StratifiedBootstrap {
        +task_bootstrap: bool
        +data: tuple
        +update_indices()
        +conf_int()
    }
    
    class StratifiedIndependentBootstrap {
        +data: tuple
        +update_indices()
        +conf_int()
    }
    
    class arch_bs.IIDBootstrap {
        +bootstrap()
        +conf_int()
    }
    
    class arch_bs.IndependentSamplesBootstrap {
        +bootstrap()
        +conf_int()
    }
    
    arch_bs.IIDBootstrap <|-- StratifiedBootstrap
    arch_bs.IndependentSamplesBootstrap <|-- StratifiedIndependentBootstrap
```

The `task_bootstrap` parameter controls whether resampling is done:
- `task_bootstrap=False` (default): Resamples runs within the same tasks (capturing run-to-run variability)
- `task_bootstrap=True`: Resamples both runs and tasks (capturing sensitivity to task selection)

Sources: [rliable/library.py:25-207]()

### Bootstrap Process

The stratified bootstrap process preserves the hierarchical structure of the data while resampling:

```mermaid
flowchart TD
    OD["Original Data\n(num_runs × num_tasks)"]
    RI["Random Indices\nfor runs"]
    SI["Strata Indices\nfor tasks"]
    BS["Bootstrap Sample"]
    
    OD --> RI
    OD --> SI
    RI -->|"Resample runs"| BS
    SI -->|"Preserve task structure"| BS
    
    BS -->|"Repeat n times"| MC["Metric Calculation"]
    MC --> CI["Confidence Intervals"]
```

Sources: [rliable/library.py:68-123]()

## Interval Estimates

Interval estimates provide confidence bounds around point estimates of algorithm performance. The main function for calculating these is `get_interval_estimates()`.

```mermaid
flowchart LR
    SD["Score Dictionary\n{alg_name: scores}"]
    F["Aggregation Function\n(e.g., IQM, Mean)"]
    BS["Bootstrap Sampling"]
    CI["Confidence Intervals"]
    PE["Point Estimates"]
    
    SD --> BS
    F --> BS
    BS -->|"Apply function to\nbootstrap samples"| CI
    BS -->|"Apply function to\noriginal data"| PE
    
    subgraph "get_interval_estimates() Output"
        PE
        CI
    end
```

The `get_interval_estimates()` function takes:
- A dictionary mapping algorithm names to score matrices
- A function that computes the aggregate metric
- Configuration parameters for the bootstrap process

It returns:
- Point estimates for each algorithm
- Confidence intervals for each point estimate

Sources: [rliable/library.py:210-283](), [README.md:62-83]()

## Performance Profiles

Performance profiles visualize the tail distribution of scores, showing the fraction of algorithm runs (or tasks) that exceed a given performance threshold.

```mermaid
flowchart LR
    SD["Score Dictionary\n{alg_name: scores}"]
    TL["Tau List\n(Score thresholds)"]
    PF["Profile Function"]
    PP["Performance Profiles"]
    CI["Confidence Intervals"]
    
    SD --> PF
    TL --> PF
    PF -->|"create_performance_profile()"| PP
    PF -->|"get_interval_estimates()"| CI
    
    subgraph "Output"
        PP["Profiles Dictionary"]
        CI["Profile CIs"]
    end
```

Two types of performance profiles are supported:
1. **Score Distributions** (`score_distributions`) - Shows percentage of individual runs exceeding each threshold
2. **Average Score Distributions** (`average_score_distributions`) - Shows percentage of tasks whose average score exceeds each threshold

Performance profiles provide a more comprehensive view of algorithm performance than simple aggregate metrics, showing the entire distribution of scores.

Sources: [rliable/library.py:286-354](), [README.md:128-162]()

## Aggregate Metrics

Rliable recommends several aggregate metrics that are more statistically reliable than traditional ones.

```mermaid
flowchart LR
    subgraph "Traditional Metrics"
        Mean["Mean"]
        Median["Median"]
    end
    
    subgraph "Robust Metrics"
        IQM["Interquartile Mean (IQM)"]
        OG["Optimality Gap"]
        POI["Probability of Improvement"]
    end
    
    subgraph "Characteristics"
        SM["Statistical Efficiency"]
        RO["Robustness to Outliers"]
        PCG["Performance Comparison"]
    end
    
    Mean -->|"High variance"| SM
    Median -->|"Low efficiency"| SM
    
    IQM -->|"Good balance"| SM
    IQM -->|"Robust"| RO
    OG -->|"Measures distance to optimal"| PCG
    POI -->|"Direct comparisons"| PCG
```

Key metrics include:

1. **Interquartile Mean (IQM)** - Average performance on middle 50% of runs (combines robustness of median with better statistical efficiency)
2. **Optimality Gap** - Measures how far an algorithm's performance is from optimal
3. **Probability of Improvement** - Probability that one algorithm outperforms another

These metrics are designed to provide more reliable comparisons between algorithms with less sensitivity to outlier tasks or runs.

Sources: [README.md:6-20](), [README.md:12-20](), [README.md:89-100]()

## Data Flow

The complete data flow for evaluating algorithms with rliable involves these key steps:

```mermaid
flowchart TD
    Input["Algorithm Score Data\n(num_runs × num_tasks)"]
    Dict["Score Dictionary\n{alg_name: scores}"]
    BootCI["Bootstrap\nConfidence Intervals"]
    
    subgraph "Analysis Types"
        AM["Aggregate Metrics\n- IQM\n- Optimality Gap\n- Median\n- Mean"]
        PP["Performance Profiles"]
        POI["Probability of Improvement"]
        SEC["Sample Efficiency Curves"]
    end
    
    subgraph "Visualization"
        PE["plot_interval_estimates()"]
        PPP["plot_performance_profiles()"]
        PPOI["plot_probability_of_improvement()"]
        PSEC["plot_sample_efficiency_curve()"]
    end
    
    Input --> Dict
    Dict --> BootCI
    
    BootCI --> AM
    BootCI --> PP
    BootCI --> POI
    BootCI --> SEC
    
    AM --> PE
    PP --> PPP
    POI --> PPOI
    SEC --> PSEC
```

Each analysis type is supported by corresponding visualization functions to help interpret the results.

Sources: [README.md:62-125]()

## Summary

The core concepts in rliable work together to provide a comprehensive statistical framework for evaluating reinforcement learning algorithms:

1. **Stratified Bootstrap** provides the foundational statistical method for uncertainty quantification
2. **Interval Estimates** calculate confidence bounds around point estimates of performance
3. **Performance Profiles** visualize the distribution of scores across thresholds
4. **Aggregate Metrics** offer robust alternatives to traditional performance measures

This integrated approach enables more reliable, reproducible evaluation of reinforcement learning algorithms, even with a small number of runs.

Sources: [README.md:4-20](), [rliable/library.py:14-15]()

---

# Page: Stratified Bootstrap

# Stratified Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rliable/library.py](rliable/library.py)
- [tests/rliable/library_test.py](tests/rliable/library_test.py)

</details>



## Purpose and Scope

This document explains the Stratified Bootstrap methodology as implemented in the rliable library. Stratified Bootstrap is a fundamental statistical technique used to generate reliable confidence intervals and uncertainty estimates for reinforcement learning algorithm evaluations. This technique specifically preserves the multi-dimensional structure of performance data across runs and tasks.

For information about how stratified bootstrap estimates are used to create interval estimates, see [Interval Estimates](#3.2). For details on how they're applied to generate performance profiles, see [Performance Profiles](#3.3).

Sources: [rliable/library.py:25-102](). [README.md:1-20]()

## Overview of Bootstrap Sampling in rliable

```mermaid
flowchart TD
    subgraph "Performance Data"
        ScoreMatrix["Score Matrix\n(num_runs × num_tasks)"]
    end

    subgraph "Bootstrap Implementations"
        SB["StratifiedBootstrap"]
        SIB["StratifiedIndependentBootstrap"]
    end

    subgraph "Statistical Functions"
        IntervalEst["get_interval_estimates()"]
        PerfProfile["create_performance_profile()"]
    end

    ScoreMatrix --> SB
    ScoreMatrix --> SIB
    SB --> IntervalEst
    SIB --> IntervalEst
    IntervalEst --> PerfProfile
```

Stratified Bootstrap in rliable is implemented through two key classes:
- `StratifiedBootstrap`: Preserves the stratification structure in multi-dimensional data
- `StratifiedIndependentBootstrap`: Handles independent resampling when comparing multiple algorithms

Both implementations are used to provide robust uncertainty quantification for evaluation metrics.

Sources: [rliable/library.py:25-207](). [README.md:14-20]()

## Stratified Bootstrap Implementation

```mermaid
classDiagram
    class IIDBootstrap {
        +bootstrap(reps)
        +conf_int(func, method, size)
    }
    class StratifiedBootstrap {
        -_args_shape
        -_num_tasks
        -_task_bootstrap
        -_strata_indices
        +__init__(args, task_bootstrap, random_state)
        -_get_strata_indices()
        +update_indices()
    }
    class StratifiedIndependentBootstrap {
        -_args_shapes
        -_kwargs_shapes
        -_args_strata_indices
        -_kwargs_strata_indices
        +__init__(args, random_state)
        -_get_strata_indices(array_shape)
        -_get_indices(num_runs, array_shape, strata_indices)
        +update_indices()
    }
    
    IIDBootstrap <|-- StratifiedBootstrap
    IndependentSamplesBootstrap <|-- StratifiedIndependentBootstrap
```

The `StratifiedBootstrap` class extends `arch_bs.IIDBootstrap` and implements the stratified sampling methodology. This approach preserves the hierarchical structure of reinforcement learning evaluation data, which typically has scores organized in a matrix of shape (num_runs × num_tasks).

Sources: [rliable/library.py:26-102](). [rliable/library.py:125-207]()

## How Stratified Bootstrap Works

At a high level, Stratified Bootstrap works by:

1. Maintaining the task dimension while resampling runs
2. Optionally resampling tasks when `task_bootstrap=True`
3. Preserving the multi-dimensional structure of the score matrices

```mermaid
flowchart LR
    subgraph "Input Data"
        direction TB
        A["Algorithm Score Matrix\n(num_runs × num_tasks)"]
    end

    subgraph "Stratified Resampling"
        direction TB
        B["Sample runs with replacement"]
        C["Keep task dimension fixed\n(or optionally resample)"]
    end

    subgraph "Bootstrap Replicates"
        direction TB
        D["Resampled Score Matrices\nfor bootstrapped CIs"]
    end

    A --> B
    B --> C
    C --> D
```

Unlike standard bootstrap which treats all data points as independent, stratified bootstrap respects the hierarchical structure of the data. This is crucial for reinforcement learning evaluation where performance often varies significantly across different tasks.

Sources: [rliable/library.py:68-102](). [rliable/library.py:211-283]()

## When to Use Stratified Bootstrap

There are two primary use cases for stratified bootstrap in rliable:

1. **Run-only bootstrap** (`task_bootstrap=False`, default): Captures statistical uncertainty if the experiment is repeated with different runs (e.g., changing seeds) on the same set of tasks. This quantifies the variability due to stochasticity in the algorithms.

2. **Run-and-task bootstrap** (`task_bootstrap=True`): Captures sensitivity to task selection and estimates performance if using a larger unknown population of tasks. This helps assess generalization capability.

```mermaid
flowchart TD
    Start["Choose bootstrap type"]
    Q1{"Want to quantify uncertainty\ndue to stochasticity only?"}
    Q2{"Want to assess sensitivity\nto task selection?"}
    R1["Use run-only bootstrap\n(task_bootstrap=False)"]
    R2["Use run-and-task bootstrap\n(task_bootstrap=True)"]
    
    Start --> Q1
    Q1 -->|"Yes"| R1
    Q1 -->|"No"| Q2
    Q2 -->|"Yes"| R2
```

The choice between these approaches depends on the research question being addressed.

Sources: [rliable/library.py:75-93](). [tests/rliable/library_test.py:33-36]()

## Key Implementation Aspects

The implementation has several important features:

1. **Stratified Resampling**: The `update_indices()` method creates resampling indices that preserve task structure.

2. **Reproducibility**: Using the `random_state` parameter ensures reproducible results.

3. **Flexible Data Structures**: Supports various input shapes with the same (num_runs, num_tasks, ...) pattern.

4. **Independent Resampling**: The `StratifiedIndependentBootstrap` class supports cases where different algorithms have different numbers of runs or different task sets.

This implementation enables reliable statistical comparisons between reinforcement learning algorithms.

Sources: [rliable/library.py:103-122](). [rliable/library.py:142-207]()

## Using Stratified Bootstrap

Here's an example of using `StratifiedBootstrap` directly:

```python
from rliable.library import StratifiedBootstrap
from numpy.random import RandomState

# score_matrix has shape (num_runs, num_tasks)
bs = StratifiedBootstrap(score_matrix, random_state=RandomState(1234))

# Calculate 95% confidence intervals for some metric function
ci = bs.conf_int(metric_function, method='percentile', reps=50000)
```

However, most users will interact with Stratified Bootstrap through higher-level functions:

| Function | Purpose | Bootstrap Implementation |
|----------|---------|--------------------------|
| `get_interval_estimates()` | Calculate confidence intervals for aggregate metrics | `StratifiedBootstrap` or `StratifiedIndependentBootstrap` |
| `create_performance_profile()` | Generate performance profiles with confidence bands | Uses `get_interval_estimates()` with appropriate profile functions |

The stratified bootstrap approach is central to rliable's ability to provide statistically sound evaluation methodology.

Sources: [rliable/library.py:211-283](). [rliable/library.py:301-354](). [README.md:63-83]()

## Comparison with Traditional Bootstrap

Traditional bootstrap treats all data points as independent and resamples them uniformly. In contrast, stratified bootstrap:

1. Respects the hierarchical structure of RL evaluation data
2. Properly accounts for variability across runs and tasks
3. Produces more accurate confidence intervals for aggregate metrics
4. Better represents the true uncertainty in RL algorithm performance

This approach is particularly valuable when evaluating algorithms on benchmark suites with limited numbers of tasks, where traditional bootstrap methods might underestimate the true uncertainty.

Sources: [README.md:4-10](). [rliable/library.py:26-35]()

---

# Page: Interval Estimates

# Interval Estimates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/ale_interval_estimates.png](images/ale_interval_estimates.png)
- [rliable/library.py](rliable/library.py)

</details>



This document explains the interval estimation functionality in the rliable library, which allows researchers to accurately quantify uncertainty in performance metrics for reinforcement learning and machine learning benchmarks. Unlike point estimates that provide only a single value without statistical uncertainty, interval estimates provide confidence intervals that quantify the reliability of the reported results.

For information about the stratified bootstrap methodology that powers interval estimates, see [Stratified Bootstrap](#3.1). For details on visualizing interval estimates, see [Creating Visualizations](#5.2).

## 1. Purpose and Key Concepts

Interval estimates in rliable serve to:

1. Quantify statistical uncertainty in reported performance metrics
2. Enhance results reproducibility by acknowledging the inherent variability
3. Enable statistically rigorous comparisons between algorithms
4. Support decision-making with appropriate confidence levels

The primary method for generating interval estimates is the `get_interval_estimates` function, which uses stratified bootstrap confidence intervals to calculate bounds around point estimates.

Sources: [rliable/library.py:210-283]()

## 2. Implementation Details

### 2.1 The `get_interval_estimates` Function

The core function for generating interval estimates is `get_interval_estimates()`, which takes algorithm performance data and produces both point estimates and confidence intervals.

```mermaid
flowchart TD
    subgraph "Input"
        ScoreDict["score_dict: Algorithm performance matrices"]
        Func["func: Aggregation function"]
        Method["method: Bootstrap method"]
        TaskBootstrap["task_bootstrap: Bootstrap over tasks"]
        Reps["reps: Number of bootstrap replications"]
        CI["confidence_interval_size: CI coverage (default 0.95)"]
        RState["random_state: For reproducibility"]
    end
    
    subgraph "Processing"
        GetIntervals["get_interval_estimates()"]
        BS1["StratifiedBootstrap"]
        BS2["StratifiedIndependentBootstrap"]
        ConfInt["conf_int method"]
    end
    
    subgraph "Output"
        Points["point_estimates: Dictionary of point estimates"]
        Intervals["interval_estimates: Dictionary of confidence intervals"]
    end
    
    ScoreDict & Func & Method & TaskBootstrap & Reps & CI & RState --> GetIntervals
    GetIntervals --> |"For single arrays"| BS1
    GetIntervals --> |"For multiple arrays"| BS2
    BS1 & BS2 --> ConfInt
    ConfInt --> Points & Intervals
```

The function signature is:

```python
def get_interval_estimates(
    score_dict,            # Dictionary mapping algorithm names to score matrices
    func,                  # Function to compute the metric of interest
    method='percentile',   # Bootstrap method for confidence intervals
    task_bootstrap=False,  # Whether to bootstrap over tasks
    reps=50000,            # Number of bootstrap replications
    confidence_interval_size=0.95,  # Coverage of confidence interval
    random_state=None      # For reproducibility
)
```

Sources: [rliable/library.py:211-239]()

### 2.2 Input Data Structure

The `score_dict` parameter is a dictionary where:
- Keys represent algorithm names
- Values are matrices of shape `(num_runs × num_tasks × ...)` containing performance scores

For example, in an Atari benchmark evaluation:
- Each algorithm has a score matrix
- Rows represent different runs (random seeds)
- Columns represent different games
- Additional dimensions might represent evaluation points (e.g., during training)

Sources: [rliable/library.py:222-226]()

### 2.3 Aggregation Functions

The `func` parameter is a callable that computes aggregate performance. Common aggregation functions include:

- **Interquartile Mean (IQM)**: Performance on middle 50% of combined runs
- **Mean**: Average performance across all runs and tasks
- **Median**: Middle performance value
- **Optimality Gap**: Distance from optimal performance

These functions are typically imported from the metrics module.

```mermaid
flowchart LR
    subgraph "Input Score Matrix"
        Scores["Scores (num_runs × num_tasks)"]
    end
    
    subgraph "Aggregation Function"
        IQM["metrics.aggregate_iqm()"]
        Mean["metrics.aggregate_mean()"]
        Median["metrics.aggregate_median()"]
        OG["metrics.aggregate_optimality_gap()"]
    end
    
    subgraph "get_interval_estimates()"
        GIE["Bootstrapping process"]
    end
    
    Scores --> IQM & Mean & Median & OG
    IQM & Mean & Median & OG --> GIE
    GIE --> |"Point estimates"| PE["Algorithm performance values"]
    GIE --> |"Interval estimates"| CI["95% confidence intervals"]
```

Sources: [README.md:63-83]()

### 2.4 Bootstrap Methods

The `method` parameter specifies which bootstrap confidence interval method to use:

1. **`'basic'`**: Uses the estimated parameter and difference between estimated and bootstrap parameters
2. **`'percentile'`** (default): Directly uses bootstrap percentiles
3. **`'bc'`**: Bias-corrected using estimated bootstrap bias correction
4. **`'bca'`**: Bias-corrected and accelerated, adding acceleration parameter to 'bc' method

Sources: [rliable/library.py:260-266]()

### 2.5 Task Bootstrapping

The `task_bootstrap` parameter determines the bootstrap sampling strategy:

- When `False` (default): Bootstraps only over runs, capturing uncertainty if the experiment were repeated with different random seeds on the same tasks
- When `True`: Bootstraps over both runs and tasks, estimating performance on a larger unknown population of tasks

Sources: [rliable/library.py:86-92](), [rliable/library.py:234-235]()

## 3. Usage Examples

### 3.1 Computing Interval Estimates for Multiple Metrics

```python
# Dictionary mapping algorithms to score matrices (num_runs × num_games)
atari_normalized_score_dict = {...}

# Function to compute multiple aggregate metrics
aggregate_func = lambda x: np.array([
  metrics.aggregate_median(x),
  metrics.aggregate_iqm(x),
  metrics.aggregate_mean(x),
  metrics.aggregate_optimality_gap(x)])

# Get point estimates and 95% confidence intervals
aggregate_scores, aggregate_score_cis = rly.get_interval_estimates(
  atari_normalized_score_dict, aggregate_func, reps=50000)
```

Sources: [README.md:72-79]()

### 3.2 Probability of Improvement

```python
# Dictionary of score pairs for algorithm comparisons
algorithm_pairs = {'x,y': (score_x, score_y), ...}

# Calculate probability of improvement with confidence intervals
probabilities, prob_cis = rly.get_interval_estimates(
  algorithm_pairs, metrics.probability_of_improvement, reps=2000)
```

Sources: [README.md:90-96]()

### 3.3 Sample Efficiency Curves

```python
# Calculate IQM at different frame counts with confidence intervals
iqm = lambda scores: np.array([metrics.aggregate_iqm(scores[..., frame])
                              for frame in range(scores.shape[-1])])
iqm_scores, iqm_cis = rly.get_interval_estimates(
  scores_dict, iqm, reps=50000)
```

Sources: [README.md:113-116]()

## 4. Internal Implementation Process

The `get_interval_estimates` function follows this process:

```mermaid
flowchart TD
    Start["Start get_interval_estimates()"] --> Init["Initialize empty dictionaries for results"]
    Init --> Loop["For each key-score pair in score_dict"]
    Loop --> CheckType["Check if score is array or list of arrays"]
    
    CheckType --> |"Single array"| CreateSBS["Create StratifiedBootstrap\nwith scores"]
    CheckType --> |"List of arrays"| CreateSIBS["Create StratifiedIndependentBootstrap\nwith arrays as separate arguments"]
    
    CreateSBS --> CalcPoint1["Calculate point estimate:\nfunc(scores)"]
    CreateSIBS --> CalcPoint2["Calculate point estimate:\nfunc(*scores)"]
    
    CalcPoint1 & CalcPoint2 --> CalcCI["Calculate confidence intervals:\nbs.conf_int(func, reps, size, method)"]
    
    CalcCI --> StoreResults["Store results in dictionaries"]
    StoreResults --> NextKey["Next key"]
    NextKey --> |"More keys"| Loop
    NextKey --> |"No more keys"| ReturnResult["Return point_estimates and interval_estimates dictionaries"]
```

Sources: [rliable/library.py:267-283]()

## 5. Visualizing Interval Estimates

While this document focuses on generating interval estimates, it's worth noting that rliable provides dedicated plotting utilities to visualize these results. The `plot_interval_estimates` function in the `plot_utils` module creates informative visualizations showing both point estimates and confidence intervals.

```python
# Visualize interval estimates
fig, axes = plot_utils.plot_interval_estimates(
  aggregate_scores, aggregate_score_cis,
  metric_names=['Median', 'IQM', 'Mean', 'Optimality Gap'],
  algorithms=algorithms, xlabel='Human Normalized Score')
```

This creates a visualization with algorithms on the y-axis and performance metrics on the x-axis, with confidence intervals shown as horizontal error bars.

Sources: [README.md:79-83]()

## 6. Integration with Performance Profiles

Interval estimates are also used to calculate confidence intervals for performance profiles. The `create_performance_profile` function internally calls `get_interval_estimates` to generate confidence bands around performance profiles.

```python
# Generate performance profiles with confidence intervals
score_distributions, score_distributions_cis = rly.create_performance_profile(
    score_dict, thresholds)
```

The resulting confidence intervals help visualize the uncertainty in performance profiles across different score thresholds.

Sources: [rliable/library.py:347-353]()

## 7. Summary

Interval estimates provide a statistically rigorous way to quantify uncertainty in reinforcement learning benchmark results. By using stratified bootstrap confidence intervals, rliable enables researchers to:

1. Report results with appropriate confidence bounds
2. Make statistically sound comparisons between algorithms
3. Increase reproducibility of research findings
4. Present visualizations that accurately convey uncertainty

This approach addresses a critical gap in traditional evaluation methods, which often rely on point estimates alone and may lead to misleading conclusions about algorithm performance.

---

# Page: Performance Profiles

# Performance Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/ale_score_distributions_new.png](images/ale_score_distributions_new.png)
- [rliable/library.py](rliable/library.py)

</details>



## Purpose and Scope

Performance profiles in the `rliable` library provide a comprehensive way to visualize and analyze the distribution of scores across tasks and runs for reinforcement learning algorithms. While traditional evaluation approaches often rely on tables of task mean scores, performance profiles offer a more nuanced view of algorithm performance that captures the full distribution of scores. This page explains what performance profiles are, how they're implemented in `rliable`, and how to interpret them.

For information about other evaluation metrics provided by `rliable`, see [Aggregate Metrics](#3.4) and [Interval Estimates](#3.2).

## What are Performance Profiles?

Performance profiles represent the tail distribution of scores across combined runs and tasks. They show the proportion of algorithm runs that achieve a score above a specified threshold (τ), offering insights into performance variability that tables of mean scores cannot capture.

```mermaid
flowchart LR
    subgraph "Performance Profile Concept"
        direction TB
        Scores["Algorithm Scores
        (runs × tasks)"] --> Profile["Performance Profile
        P(score > τ)"]
        Thresholds["Threshold Values (τ)"] --> Profile
    end
```

Sources: [README.md:8-9]()

Performance profiles address several limitations of traditional evaluation methods:

| Traditional Approach | Performance Profile Advantage |
| --- | --- |
| Tables of mean scores become overwhelming with many tasks | Single curve representing performance across all tasks |
| Standard deviations often omitted | Shows complete distribution of performance |
| Incomplete picture for multimodal and heavy-tailed distributions | Captures full score distribution including tails |
| Difficult to compare algorithms qualitatively | Easy visual comparison of multiple algorithms |

## Types of Performance Profiles

The `rliable` library supports two primary types of performance profiles:

1. **Score distributions** - Shows the proportion of all individual runs across all tasks that exceed a threshold τ
2. **Average score distributions** - Shows the proportion of tasks where the average score across runs exceeds a threshold τ

```mermaid
graph TD
    subgraph "Performance Profile Types"
        direction LR
        Scores["Score Matrix
        (runs × tasks)"] --> SD["score_distributions()
        P(individual run > τ)"]
        Scores --> ASD["average_score_distributions()
        P(task average > τ)"]
    end
    
    SD --> |"Function"| RSD["run_score_deviation()
    np.mean(scores > τ)"]
    
    ASD --> |"Function"| MSD["mean_score_deviation()
    np.mean(np.mean(scores, axis=0) > τ)"]
```

Sources: [rliable/library.py:286-299]()

## Implementation in rliable

The core functionality for creating performance profiles is implemented in the `create_performance_profile` function in `rliable.library`. This function processes a dictionary of score matrices and evaluates them at a list of threshold values.

```mermaid
flowchart TD
    subgraph "Performance Profile Creation Flow"
        direction TB
        Inputs["Inputs:
        - score_dict (algorithm scores)
        - tau_list (thresholds)
        - use_score_distribution (boolean)"] --> CPF["create_performance_profile()"]
        
        CPF --> |"1. Define profile function"| PF["profile_function()
        Maps scores to profile values"]
        
        PF --> |"Score distributions"| SD["score_distributions()"]
        PF --> |"Average score distributions"| ASD["average_score_distributions()"]
        PF --> |"Custom"| Custom["custom_profile_func()"]
        
        SD & ASD & Custom --> |"2. Calculate profiles"| GIE["get_interval_estimates()"]
        
        GIE --> |"3. Return results"| Output["Output:
        - profiles dictionary
        - profile confidence intervals"]
    end
```

Sources: [rliable/library.py:301-354]()

### Core Functions

The implementation relies on these key functions:

1. `run_score_deviation` - Calculates the proportion of individual scores across all runs that exceed threshold τ
2. `mean_score_deviation` - Calculates the proportion of tasks where the mean score exceeds threshold τ
3. `score_distributions` and `average_score_distributions` - Vectorized versions of the above functions
4. `create_performance_profile` - Main function that creates performance profiles with confidence intervals

### Function Parameters

The `create_performance_profile` function accepts several important parameters:

- `score_dict`: Dictionary mapping algorithm names to score matrices (with shape `num_runs × num_tasks`)
- `tau_list`: Thresholds at which to evaluate performance
- `use_score_distribution`: Whether to use score distributions (default) or average score distributions
- `custom_profile_func`: Optional custom profile function for specialized analyses
- `task_bootstrap`: Whether to bootstrap over tasks or just runs (affects confidence intervals)
- `reps`: Number of bootstrap replications for confidence intervals

## Visualizing Performance Profiles

Performance profiles are typically visualized as curves showing the proportion of runs (y-axis) that achieve scores above different thresholds τ (x-axis).

```mermaid
graph TD
    subgraph "Performance Profile Visualization"
        direction TB
        Data["Performance Profile Data:
        - profiles
        - profile_cis
        - thresholds"] --> Plot["plot_performance_profiles()"]
        
        Plot --> Visual["Performance Profile Plot:
        X-axis: Score threshold (τ)
        Y-axis: Proportion of runs > τ"]
        
        subgraph "Scaling Options"
            direction LR
            Linear["Linear scaling"]
            NonLinear["Non-linear scaling
            (for wide score ranges)"]
        end
        
        Scaling["use_non_linear_scaling parameter"] --> Linear
        Scaling --> NonLinear
    end
```

Sources: [README.md:133-162]()

### Interpretation

When interpreting performance profiles:

- Higher curves indicate better overall performance
- The height of the curve at any threshold τ shows the proportion of runs that achieve a score > τ
- The area under the curve represents the overall performance across thresholds
- The width of the confidence intervals (shaded regions) indicates uncertainty in the estimates

## Usage Example

To create performance profiles, you would typically:

1. Prepare a dictionary mapping algorithm names to score matrices
2. Define threshold values at which to evaluate performance
3. Call `create_performance_profile` to generate the profiles
4. Visualize the results using `plot_utils.plot_performance_profiles`

Here's a simplified example of the workflow:

```mermaid
sequenceDiagram
    participant User
    participant Library as rliable.library
    participant PlotUtils as rliable.plot_utils
    
    User->>Library: Prepare score_dict and thresholds
    User->>Library: call create_performance_profile()
    Library-->>User: Return profiles and confidence intervals
    User->>PlotUtils: Call plot_performance_profiles()
    PlotUtils-->>User: Display performance profile visualization
```

Sources: [README.md:129-145]()

## Advanced Features

### Custom Profile Functions

For specialized analyses, you can define a custom profile function to evaluate performance according to your specific criteria. This function should take a score matrix and threshold list as inputs and return a profile array.

### Bootstrapping Options

The `task_bootstrap` parameter allows you to control how confidence intervals are estimated:

- `task_bootstrap=False` (default): Bootstrap only over runs, measuring uncertainty if the experiment was repeated with different random seeds
- `task_bootstrap=True`: Bootstrap over both runs and tasks, measuring sensitivity to the task set

## Conclusion

Performance profiles provide a powerful visualization tool for understanding the distribution of algorithm performance across tasks and runs. They offer advantages over traditional evaluation approaches by capturing the full performance distribution and enabling easy qualitative comparisons between algorithms.

Sources: [README.md:8-10](), [rliable/library.py:286-354]()

---

# Page: Aggregate Metrics

# Aggregate Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/aggregate_metric.png](images/aggregate_metric.png)
- [rliable/metrics.py](rliable/metrics.py)
- [tests/rliable/metrics_test.py](tests/rliable/metrics_test.py)

</details>



This document describes the aggregate performance metrics available in the rliable library for evaluating reinforcement learning algorithms. Aggregate metrics play a crucial role in summarizing performance across multiple runs and tasks, providing researchers with statistically robust methods to compare algorithms.

For bootstrap confidence interval calculations that use these metrics, see [Stratified Bootstrap](#3.1). For visualizing these metrics with error bars, see [Interval Estimates](#3.2).

## Overview

The rliable library provides several aggregate metrics that address different limitations of traditional evaluation approaches. These metrics enable more reliable comparisons between algorithms by focusing on performance distributions rather than point estimates.

```mermaid
flowchart TD
    subgraph "Input Data"
        ScoreMatrix["Score Matrix\n(num_runs × num_tasks)"]
    end
    
    subgraph "Aggregate Metrics"
        ScoreMatrix --> IQM["aggregate_iqm\n(Interquartile Mean)"]
        ScoreMatrix --> Mean["aggregate_mean"]
        ScoreMatrix --> Median["aggregate_median"]
        ScoreMatrix --> OG["aggregate_optimality_gap"]
        
        ScoreMatrixA["Algorithm A Scores"] --> POI["probability_of_improvement"]
        ScoreMatrixB["Algorithm B Scores"] --> POI
    end
    
    subgraph "Output"
        IQM & Mean & Median & OG --> SingleValue["Single Scalar Value"]
        POI --> ProbValue["Probability Value [0,1]"]
    end
```

Sources: [rliable/metrics.py:1-96](). [README.md:1-186]().

## Supported Metrics

### Interquartile Mean (IQM)

The Interquartile Mean (IQM) calculates the mean of the middle 50% of all runs across all tasks. It is more robust to outliers than the mean while being more statistically efficient than the median.

```
IQM = average of middle 50% of all scores
```

IQM is implemented using scipy's trim_mean function with a 25% cut on both ends of the distribution.

Sources: [rliable/metrics.py:61-70]().

### Mean

The Mean aggregate metric calculates the mean of the per-task mean scores. This gives an equal weight to each task regardless of the number of runs.

```
Mean = average of (average score per task)
```

Sources: [rliable/metrics.py:20-30]().

### Median

The Median aggregate metric calculates the median of the per-task mean scores. It is robust to outliers but less statistically efficient than IQM.

```
Median = median of (average score per task)
```

Sources: [rliable/metrics.py:33-43]().

### Optimality Gap

The Optimality Gap measures how far algorithm performance is from some threshold γ (typically set to 1). Lower values indicate better performance.

```
Optimality Gap = γ - average(min(scores, γ))
```

Where γ is the threshold parameter (default: 1).

Sources: [rliable/metrics.py:46-58]().

### Probability of Improvement

The Probability of Improvement calculates the likelihood that one algorithm outperforms another, averaged across tasks. It uses the Mann-Whitney U statistic to estimate P(X > Y).

```mermaid
flowchart LR
    subgraph "Input"
        ScoresX["Algorithm X Scores\n(num_runs_x × num_tasks)"]
        ScoresY["Algorithm Y Scores\n(num_runs_y × num_tasks)"]
    end
    
    subgraph "Calculation"
        ScoresX --> MannWhitney["Mann-Whitney U\nTest per Task"]
        ScoresY --> MannWhitney
        MannWhitney --> Average["Average Across\nAll Tasks"]
    end
    
    Average --> Output["P(X > Y)"]
```

Sources: [rliable/metrics.py:73-95]().

## Implementation Details

All aggregate metrics operate on score matrices of shape `(num_runs × num_tasks)`, where:
- `num_runs` is the number of independent runs of the algorithm
- `num_tasks` is the number of tasks or environments

The implementation of each metric is concise and leverages NumPy and SciPy for efficient computation:

```python
# IQM implementation
def aggregate_iqm(scores: np.ndarray):
  """Computes the interquartile mean across runs and tasks."""
  return scipy.stats.trim_mean(scores, proportiontocut=0.25, axis=None)

# Optimality Gap implementation  
def aggregate_optimality_gap(scores: np.ndarray, gamma=1):
  """Computes optimality gap across all runs and tasks."""
  return gamma - np.mean(np.minimum(scores, gamma))

# Probability of Improvement implementation (simplified)
def probability_of_improvement(scores_x: np.ndarray, scores_y: np.ndarray):
  """Overall Probability of improvement of algorithm X over Y."""
  # Calculate probability per task using Mann-Whitney U test
  # Then return the average probability across tasks
```

Sources: [rliable/metrics.py:20-95](). [tests/rliable/metrics_test.py:1-43]().

## Statistical Properties

The choice of aggregate metric depends on the evaluation goals:

| Metric | Robustness to Outliers | Statistical Efficiency | Use Case |
|--------|------------------------|------------------------|----------|
| IQM | High | Medium-High | General purpose, balances robustness and efficiency |
| Mean | Low | High | When all data points are equally important |
| Median | High | Low | When extreme values should be ignored completely |
| Optimality Gap | Medium | Medium | When comparing to a reference performance level |
| Probability of Improvement | N/A | Medium | Direct comparison between two algorithms |

Sources: [README.md:6-20]().

## Usage with rliable

Aggregate metrics are typically used with stratified bootstrap sampling to produce confidence intervals. The following diagram shows how metrics integrate with the rest of the rliable library:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        ScoreDict["Algorithm Score Dictionary\n{alg_name: score_matrix}"]
    end
    
    subgraph "metrics Module"
        AggFunc["Aggregate Function\n(IQM, Mean, Median, etc.)"]
    end
    
    subgraph "library Module" 
        Bootstrap["Stratified Bootstrap"]
        IntervalEst["get_interval_estimates()"]
    end
    
    subgraph "plot_utils Module"
        PlotIntervals["plot_interval_estimates()"]
    end
    
    ScoreDict --> IntervalEst
    AggFunc --> IntervalEst
    IntervalEst --> Bootstrap
    Bootstrap --> PointEstimates["Point Estimates"]
    Bootstrap --> CIs["Confidence Intervals"]
    PointEstimates --> PlotIntervals
    CIs --> PlotIntervals
    PlotIntervals --> Visualization["Aggregate Metric Visualization"]
```

A typical workflow:

1. Calculate aggregate metrics across multiple runs and tasks
2. Generate stratified bootstrap confidence intervals
3. Visualize results with error bars
4. Make statistical claims about algorithm performance

Sources: [README.md:62-82](). [rliable/metrics.py:1-96]().

## Example Use Cases

### Comparing Algorithm Performance

Aggregate metrics like IQM provide a single value that summarizes performance across multiple environments, facilitating algorithm comparison:

```python
# Example workflow
aggregate_func = lambda x: np.array([
  metrics.aggregate_median(x),
  metrics.aggregate_iqm(x),
  metrics.aggregate_mean(x),
  metrics.aggregate_optimality_gap(x)])

# Get point estimates and confidence intervals
aggregate_scores, aggregate_score_cis = rly.get_interval_estimates(
  score_dict, aggregate_func, reps=50000)

# Visualize results
plot_utils.plot_interval_estimates(
  aggregate_scores, aggregate_score_cis,
  metric_names=['Median', 'IQM', 'Mean', 'Optimality Gap'])
```

### Assessing Probability of Improvement

The probability of improvement metric directly quantifies the likelihood that one algorithm outperforms another:

```python
# Compare algorithms pairwise
algorithm_pairs = {'X vs Y': (scores_x, scores_y), ...}
probs, prob_cis = rly.get_interval_estimates(
  algorithm_pairs, metrics.probability_of_improvement, reps=2000)
```

Sources: [README.md:62-100]().

## Advantages Over Traditional Approaches

Traditional RL evaluation often uses simple mean scores, which can be misleading:

1. **Mean** can be dominated by performance on outlier tasks
2. **Median** has poor statistical efficiency and doesn't change even if an algorithm fails on nearly half the tasks
3. **Point estimates** without confidence intervals ignore statistical uncertainty

rliable's aggregate metrics address these issues:

- **IQM** balances robustness to outliers with statistical efficiency
- **Optimality Gap** reveals how far algorithms are from optimal performance
- **Probability of Improvement** directly quantifies the relative performance of algorithms
- All metrics can be paired with bootstrap confidence intervals to quantify uncertainty

Sources: [README.md:4-20]().

## Conclusion

The aggregate metrics in rliable enable more reliable and statistically sound evaluation of reinforcement learning algorithms. By providing multiple complementary metrics with confidence intervals, researchers can make stronger claims about algorithm performance and better understand the trade-offs between different approaches.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rliable/__init__.py](rliable/__init__.py)

</details>



This page provides comprehensive documentation for the rliable library's API, describing the modules, functions, and their parameters. The rliable package is organized into three main modules that work together to provide reliable evaluation methods for reinforcement learning and machine learning benchmarks. For conceptual explanations of the statistical methods used, please see [Core Concepts](#3).

```mermaid
graph TD
    User["API User"] --> |"imports"| rliable["rliable Package"]
    
    rliable --> Library["library module"]
    rliable --> Metrics["metrics module"]
    rliable --> PlotUtils["plot_utils module"]
    
    Library --> |"provides"| Bootstrap["Bootstrap Methods"]
    Library --> |"provides"| Intervals["Interval Estimates"]
    Library --> |"provides"| Profiles["Performance Profiles"]
    
    Metrics --> |"provides"| AggMetrics["Aggregate Metrics"]
    
    PlotUtils --> |"provides"| VisPlot["Visualization Functions"]
```

Sources: [README.md:1-186]()

## Module Structure

The rliable library is organized into three primary modules:

```mermaid
classDiagram
    class "rliable.library" {
        +stratified_bootstrap()
        +stratified_independent_bootstrap()
        +get_interval_estimates()
        +create_performance_profile()
        +score_distributions()
        +average_score_distributions()
    }
    
    class "rliable.metrics" {
        +aggregate_mean()
        +aggregate_median()
        +aggregate_iqm()
        +aggregate_optimality_gap()
        +probability_of_improvement()
    }
    
    class "rliable.plot_utils" {
        +plot_performance_profiles()
        +plot_interval_estimates()
        +plot_sample_efficiency_curve()
        +plot_probability_of_improvement()
        -_decorate_axis()
        -_annotate_and_decorate_axis()
        -_non_linear_scaling()
    }
    
    "rliable.library" --> "rliable.metrics" : uses
    "rliable.plot_utils" --> "rliable.library" : visualizes results from
```

Sources: [README.md:57-60]()

## 1. Library Module (`rliable.library`)

The library module contains core functions for bootstrap estimation and performance profile creation.

### 1.1 Bootstrap Functions

#### `stratified_bootstrap(scores, reps=1000, random_state=None)`
- **Purpose**: Performs stratified bootstrap sampling on the input score matrix
- **Parameters**:
  - `scores`: A score matrix of shape (num_runs, num_tasks)
  - `reps`: Number of bootstrap repetitions
  - `random_state`: Random seed for reproducibility
- **Returns**: Bootstrap sample indices of shape (reps, num_runs)

#### `stratified_independent_bootstrap(score_x, score_y, reps=1000, random_state=None)`
- **Purpose**: Performs stratified bootstrap sampling for two score matrices independently
- **Parameters**:
  - `score_x`: First score matrix of shape (num_runs_x, num_tasks)
  - `score_y`: Second score matrix of shape (num_runs_y, num_tasks)
  - `reps`: Number of bootstrap repetitions
  - `random_state`: Random seed for reproducibility
- **Returns**: Two sets of bootstrap sample indices

### 1.2 Interval Estimates

#### `get_interval_estimates(score_dict, metric_fn, reps=50000, confidence_interval_size=0.95, random_state=None)`
- **Purpose**: Calculates bootstrap confidence intervals for a given metric function
- **Parameters**:
  - `score_dict`: Dictionary mapping algorithm names to score matrices
  - `metric_fn`: Function that computes metrics from scores
  - `reps`: Number of bootstrap repetitions
  - `confidence_interval_size`: Size of the confidence interval (default: 0.95)
  - `random_state`: Random seed for reproducibility
- **Returns**: Tuple of point estimates and confidence intervals

```python
# Example usage from README
aggregate_func = lambda x: np.array([
  metrics.aggregate_median(x),
  metrics.aggregate_iqm(x),
  metrics.aggregate_mean(x),
  metrics.aggregate_optimality_gap(x)])
aggregate_scores, aggregate_score_cis = rly.get_interval_estimates(
  atari_200m_normalized_score_dict, aggregate_func, reps=50000)
```

Sources: [README.md:72-78]()

### 1.3 Performance Profiles

#### `create_performance_profile(score_dict, thresholds, reps=2000, confidence_interval_size=0.95, random_state=None)`
- **Purpose**: Creates performance profiles for comparing algorithms
- **Parameters**:
  - `score_dict`: Dictionary mapping algorithm names to score matrices
  - `thresholds`: Score thresholds for profile calculation
  - `reps`: Number of bootstrap repetitions
  - `confidence_interval_size`: Size of the confidence interval
  - `random_state`: Random seed for reproducibility
- **Returns**: Tuple of score distributions and confidence intervals

#### `score_distributions(scores, thresholds)`
- **Purpose**: Calculates empirical CDF of scores at given thresholds
- **Parameters**:
  - `scores`: Score matrix of shape (num_runs, num_tasks)
  - `thresholds`: Score thresholds
- **Returns**: Empirical CDF values at each threshold

#### `average_score_distributions(scores, thresholds)`
- **Purpose**: Calculates average score distribution across all tasks
- **Parameters**:
  - `scores`: Score matrix of shape (num_runs, num_tasks)
  - `thresholds`: Score thresholds
- **Returns**: Average score distribution

```python
# Example usage from README
atari_200m_thresholds = np.linspace(0.0, 8.0, 81)
score_distributions, score_distributions_cis = rly.create_performance_profile(
    atari_200m_normalized_score_dict, atari_200m_thresholds)
```

Sources: [README.md:133-136]()

## 2. Metrics Module (`rliable.metrics`)

The metrics module provides functions for calculating aggregate performance metrics.

```mermaid
flowchart LR
    subgraph "Score Matrix"
        Scores["Scores(num_runs, num_tasks)"]
    end
    
    subgraph "Aggregate Metrics Functions"
        Mean["aggregate_mean()"]
        Median["aggregate_median()"]
        IQM["aggregate_iqm()"]
        OptGap["aggregate_optimality_gap()"]
        ProbImprove["probability_of_improvement()"]
    end
    
    subgraph "Results"
        ScalarMetric["Scalar Metric Value"]
        Probability["Improvement Probability"]
    end
    
    Scores --> Mean & Median & IQM & OptGap --> ScalarMetric
    Scores --> ProbImprove --> Probability
```

### 2.1 Aggregate Metrics

#### `aggregate_mean(scores)`
- **Purpose**: Computes the mean score across all runs and tasks
- **Parameters**:
  - `scores`: Score matrix of shape (num_runs, num_tasks)
- **Returns**: Mean score value

#### `aggregate_median(scores)`
- **Purpose**: Computes the median score across all runs and tasks
- **Parameters**:
  - `scores`: Score matrix of shape (num_runs, num_tasks)
- **Returns**: Median score value

#### `aggregate_iqm(scores)`
- **Purpose**: Computes the Interquartile Mean (IQM) across all runs and tasks
- **Parameters**:
  - `scores`: Score matrix of shape (num_runs, num_tasks)
- **Returns**: IQM score value
  
#### `aggregate_optimality_gap(scores, reference=None)`
- **Purpose**: Computes the optimality gap across all tasks
- **Parameters**:
  - `scores`: Score matrix of shape (num_runs, num_tasks)
  - `reference`: Optional reference scores to use instead of max scores
- **Returns**: Optimality gap value

### 2.2 Probability of Improvement

#### `probability_of_improvement(score_pair)`
- **Purpose**: Computes the probability that one algorithm outperforms another
- **Parameters**:
  - `score_pair`: Tuple of two score matrices (score_x, score_y)
- **Returns**: Probability of improvement value

```python
# Example usage from README
average_probabilities, average_prob_cis = rly.get_interval_estimates(
  procgen_algorithm_pairs, metrics.probability_of_improvement, reps=2000)
```

Sources: [README.md:94-96]()

## 3. Plot Utils Module (`rliable.plot_utils`)

The plot_utils module provides visualization functions for creating performance plots.

```mermaid
flowchart TD
    subgraph "Input Data Types"
        Scores["Score Dictionary"]
        PointEst["Point Estimates"]
        CIs["Confidence Intervals"]
        Thresholds["Score Thresholds"]
        Frames["Frame Numbers"]
        Probs["Probability Values"]
    end
    
    subgraph "Plotting Functions"
        PerfPlot["plot_performance_profiles()"]
        IntPlot["plot_interval_estimates()"]
        SamplePlot["plot_sample_efficiency_curve()"]
        ProbPlot["plot_probability_of_improvement()"]
    end
    
    subgraph "Output Visualizations"
        PerfViz["Performance Profiles"]
        MetricViz["Metric Comparisons"]
        SampleViz["Sample Efficiency Curves"]
        ProbViz["Probability Comparison"]
    end
    
    Scores & Thresholds & CIs --> PerfPlot --> PerfViz
    PointEst & CIs --> IntPlot --> MetricViz
    PointEst & CIs & Frames --> SamplePlot --> SampleViz
    Probs & CIs --> ProbPlot --> ProbViz
```

### 3.1 Performance Profile Plotting

#### `plot_performance_profiles(score_distributions, thresholds, performance_profile_cis=None, colors=None, xlabel=None, ylabel=None, grid=True, legend=False, ax=None, use_non_linear_scaling=False, xticks=None)`
- **Purpose**: Plots performance profiles for comparing algorithms
- **Parameters**:
  - `score_distributions`: Dictionary mapping algorithm names to score distributions
  - `thresholds`: Score thresholds
  - `performance_profile_cis`: Optional confidence intervals
  - `colors`: Dictionary mapping algorithm names to colors
  - `xlabel`, `ylabel`: Axis labels
  - `grid`, `legend`: Plot options
  - `ax`: Matplotlib axis object
  - `use_non_linear_scaling`: Whether to use non-linear scaling for x-axis
  - `xticks`: Custom x-axis tick values
- **Returns**: Matplotlib axis object

```python
# Example usage from README
fig, ax = plt.subplots(ncols=1, figsize=(7, 5))
plot_utils.plot_performance_profiles(
  score_distributions, atari_200m_thresholds,
  performance_profile_cis=score_distributions_cis,
  colors=dict(zip(algorithms, sns.color_palette('colorblind'))),
  xlabel=r'Human Normalized Score $(\tau)$',
  ax=ax)
```

Sources: [README.md:138-144]()

### 3.2 Interval Estimates Plotting

#### `plot_interval_estimates(point_estimates, interval_estimates, metric_names=None, algorithms=None, colors=None, xlabel=None, figsize=None, title=None)`
- **Purpose**: Plots interval estimates for aggregate metrics
- **Parameters**:
  - `point_estimates`: Matrix of point estimates with shape (num_metrics, num_algorithms)
  - `interval_estimates`: Confidence intervals with shape (num_metrics, num_algorithms, 2)
  - `metric_names`: Names of the metrics
  - `algorithms`: Names of the algorithms
  - `colors`: Dictionary mapping algorithm names to colors
  - `xlabel`: X-axis label
  - `figsize`: Figure size
  - `title`: Plot title
- **Returns**: Tuple of figure and axes objects

```python
# Example usage from README
fig, axes = plot_utils.plot_interval_estimates(
  aggregate_scores, aggregate_score_cis,
  metric_names=['Median', 'IQM', 'Mean', 'Optimality Gap'],
  algorithms=algorithms, xlabel='Human Normalized Score')
```

Sources: [README.md:79-82]()

### 3.3 Sample Efficiency Curve Plotting

#### `plot_sample_efficiency_curve(frames, point_estimates, interval_estimates, algorithms=None, colors=None, xlabel=None, ylabel=None, title=None, xscale=None, ax=None)`
- **Purpose**: Plots sample efficiency curves
- **Parameters**:
  - `frames`: Array of frame numbers
  - `point_estimates`: Point estimates with shape (num_algorithms, num_frames)
  - `interval_estimates`: Confidence intervals with shape (num_algorithms, num_frames, 2)
  - `algorithms`: Names of the algorithms
  - `colors`: Dictionary mapping algorithm names to colors
  - `xlabel`, `ylabel`: Axis labels
  - `title`: Plot title
  - `xscale`: Scale for x-axis (e.g., 'log')
  - `ax`: Matplotlib axis object
- **Returns**: Matplotlib axis object

```python
# Example usage from README
plot_utils.plot_sample_efficiency_curve(
    frames+1, iqm_scores, iqm_cis, algorithms=algorithms,
    xlabel=r'Number of Frames (in millions)',
    ylabel='IQM Human Normalized Score')
```

Sources: [README.md:117-120]()

### 3.4 Probability of Improvement Plotting

#### `plot_probability_of_improvement(average_probabilities, average_probability_cis=None, figsize=None, grid=True, title=None, ax=None)`
- **Purpose**: Plots probability of improvement matrix
- **Parameters**:
  - `average_probabilities`: Matrix of improvement probabilities
  - `average_probability_cis`: Optional confidence intervals
  - `figsize`: Figure size
  - `grid`: Whether to show grid
  - `title`: Plot title
  - `ax`: Matplotlib axis object
- **Returns**: Matplotlib axis object

```python
# Example usage from README
plot_utils.plot_probability_of_improvement(average_probabilities, average_prob_cis)
```

Sources: [README.md:96]()

## Usage Examples

The following examples demonstrate how to use the rliable API for common evaluation tasks.

### Calculating and Visualizing Aggregate Metrics

```python
# Import the modules
from rliable import library as rly
from rliable import metrics
from rliable import plot_utils
import numpy as np

# Define algorithms and prepare score dictionary
algorithms = ['DQN (Nature)', 'DQN (Adam)', 'C51', 'REM', 'Rainbow', 'IQN', 'M-IQN', 'DreamerV2']
# scores_dict maps algorithm names to score matrices of shape (num_runs, num_games)

# Define the aggregate function for metrics calculation
aggregate_func = lambda x: np.array([
  metrics.aggregate_median(x),
  metrics.aggregate_iqm(x),
  metrics.aggregate_mean(x),
  metrics.aggregate_optimality_gap(x)])

# Calculate bootstrap confidence intervals
aggregate_scores, aggregate_score_cis = rly.get_interval_estimates(
  scores_dict, aggregate_func, reps=50000)

# Plot the interval estimates
fig, axes = plot_utils.plot_interval_estimates(
  aggregate_scores, aggregate_score_cis,
  metric_names=['Median', 'IQM', 'Mean', 'Optimality Gap'],
  algorithms=algorithms, xlabel='Human Normalized Score')
```

Sources: [README.md:67-82]()

### Creating Performance Profiles

```python
# Define score thresholds
thresholds = np.linspace(0.0, 8.0, 81)

# Calculate performance profiles with confidence intervals
score_distributions, score_distributions_cis = rly.create_performance_profile(
    scores_dict, thresholds)

# Plot performance profiles
fig, ax = plt.subplots(ncols=1, figsize=(7, 5))
plot_utils.plot_performance_profiles(
  score_distributions, thresholds,
  performance_profile_cis=score_distributions_cis,
  colors=dict(zip(algorithms, sns.color_palette('colorblind'))),
  xlabel=r'Human Normalized Score $(\tau)$',
  ax=ax)
```

Sources: [README.md:133-144]()

### Generating Sample Efficiency Curves

```python
# Prepare scores at different frames
frames = np.array([1, 10, 25, 50, 75, 100, 125, 150, 175, 200]) - 1
frames_scores_dict = {algorithm: score[:, :, frames] for algorithm, score
                      in all_frames_scores_dict.items()}

# Define IQM calculation function for each frame
iqm = lambda scores: np.array([metrics.aggregate_iqm(scores[..., frame])
                               for frame in range(scores.shape[-1])])

# Calculate IQM scores with confidence intervals
iqm_scores, iqm_cis = rly.get_interval_estimates(
  frames_scores_dict, iqm, reps=50000)

# Plot sample efficiency curve
plot_utils.plot_sample_efficiency_curve(
    frames+1, iqm_scores, iqm_cis, algorithms=algorithms,
    xlabel=r'Number of Frames (in millions)',
    ylabel='IQM Human Normalized Score')
```

Sources: [README.md:109-120]()

### Computing Probability of Improvement

```python
# Prepare pairs of algorithm scores to compare
algorithm_pairs = {.., 'x,y': (score_x, score_y), ..}

# Calculate probability of improvement with confidence intervals
average_probabilities, average_prob_cis = rly.get_interval_estimates(
  algorithm_pairs, metrics.probability_of_improvement, reps=2000)

# Plot probability of improvement
plot_utils.plot_probability_of_improvement(average_probabilities, average_prob_cis)
```

Sources: [README.md:93-97]()

---

# Page: Library Module

# Library Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rliable/library.py](rliable/library.py)
- [tests/rliable/library_test.py](tests/rliable/library_test.py)

</details>



The `rliable.library` module provides the core functionality for conducting reliable statistical analysis of reinforcement learning (RL) and machine learning (ML) benchmarks. This module implements stratified bootstrap resampling, interval estimation, and performance profile creation—fundamental components for quantifying uncertainty in benchmark evaluations. For information about aggregate metrics computation, see [Metrics Module](#4.2), and for visualization functions, see [Plot Utils Module](#4.3).

## Overview

The Library Module serves as the statistical foundation of the rliable package, providing tools to address key challenges in RL evaluation:

1. **Uncertainty quantification** through stratified bootstrap confidence intervals
2. **Performance variability analysis** via performance profiles
3. **Reliable comparison** between algorithms through statistical methods

Sources: [rliable/library.py:14-15]()

## Module Structure

```mermaid
classDiagram
    class "StratifiedBootstrap" {
        +__init__(args, random_state, task_bootstrap, kwargs)
        +_get_strata_indices()
        +update_indices()
    }
    
    class "StratifiedIndependentBootstrap" {
        +__init__(args, random_state, kwargs)
        +_get_strata_indices(array_shape)
        +_get_indices(num_runs, array_shape, strata_indices)
        +update_indices()
    }
    
    class "IntervalEstimation" {
        +get_interval_estimates(score_dict, func, method, task_bootstrap, reps, confidence_interval_size, random_state)
    }
    
    class "PerformanceProfiles" {
        +run_score_deviation(scores, tau)
        +mean_score_deviation(scores, tau)
        +score_distributions()
        +average_score_distributions()
        +create_performance_profile(score_dict, tau_list, use_score_distribution, custom_profile_func, method, task_bootstrap, reps, confidence_interval_size)
    }
    
    IntervalEstimation --> StratifiedBootstrap : uses
    IntervalEstimation --> StratifiedIndependentBootstrap : uses
    PerformanceProfiles --> IntervalEstimation : uses
```

Sources: [rliable/library.py:25-354]()

## Stratified Bootstrap Classes

The library implements two bootstrap classes that extend the functionality from the `arch.bootstrap` package:

### StratifiedBootstrap

`StratifiedBootstrap` performs stratified resampling across runs while maintaining the task structure. This class extends `arch_bs.IIDBootstrap` and provides functionality to create bootstrap resamples that properly account for the hierarchical nature of RL evaluation data (typically structured as runs × tasks).

Key features:
- Supports bootstrapping over runs only, or over both runs and tasks
- Maintains stratification across evaluation dimensions
- Enables reproducible bootstrap sampling via random_state

```mermaid
flowchart TD
    A["Input Data\n(num_runs × num_tasks)"] --> B["StratifiedBootstrap"]
    B -- "task_bootstrap=False" --> C["Bootstrap over runs only"]
    B -- "task_bootstrap=True" --> D["Bootstrap over runs and tasks"]
    C --> E["Confidence Intervals"]
    D --> E
    
    subgraph "StratifiedBootstrap Internals"
        F["_get_strata_indices()"] --> G["update_indices()"]
        G --> H["bootstrap() iterations"]
    end
```

Sources: [rliable/library.py:26-123](), [tests/rliable/library_test.py:36-48]()

### StratifiedIndependentBootstrap

`StratifiedIndependentBootstrap` extends the `arch_bs.IndependentSamplesBootstrap` class to independently resample multiple score arrays, possibly with different numbers of runs. This is especially useful for metrics that take multiple score arrays as input, such as probability of improvement.

Key differences from `StratifiedBootstrap`:
- Handles multiple independent data sources
- Creates independent bootstrap resamples for each input
- Useful for comparative metrics between algorithms

Sources: [rliable/library.py:125-207](), [tests/rliable/library_test.py:50-62]()

## Interval Estimation

The `get_interval_estimates` function is a central component for quantifying uncertainty in algorithm performance metrics.

### Function Details

```
get_interval_estimates(score_dict, func, method, task_bootstrap, reps, confidence_interval_size, random_state)
```

This function:
1. Takes a dictionary of algorithm scores (typically shaped as num_runs × num_tasks)
2. Applies a user-specified metric function to the scores
3. Uses stratified bootstrap to compute confidence intervals for the metric
4. Returns both point estimates and confidence intervals

Available bootstrap methods include:
- 'basic' - Basic confidence intervals
- 'percentile' - Direct use of bootstrap percentiles (default)
- 'bc' - Bias-corrected intervals
- 'bca' - Bias-corrected and accelerated intervals

```mermaid
flowchart TD
    A["Algorithm Score Dictionary"] --> B["get_interval_estimates()"]
    B --> C["Select Bootstrap Method"]
    C --> D{"Score Type?"}
    D -- "Single Array" --> E["StratifiedBootstrap"]
    D -- "Multiple Arrays" --> F["StratifiedIndependentBootstrap"]
    E --> G["Apply Metric Function"]
    F --> G
    G --> H["Generate Bootstrap Samples"]
    H --> I["Compute Confidence Intervals"]
    I --> J["Return Point & Interval Estimates"]
```

Sources: [rliable/library.py:211-283](), [tests/rliable/library_test.py:64-122]()

## Performance Profiles

Performance profiles provide a way to visualize the distribution of scores across tasks and runs. The library offers functions to create these profiles:

### Helper Functions

- `run_score_deviation(scores, tau)`: Evaluates the fraction of scores above threshold τ, averaged across runs
- `mean_score_deviation(scores, tau)`: Evaluates the fraction of average task scores above threshold τ
- `score_distributions`: Vectorized version of run_score_deviation
- `average_score_distributions`: Vectorized version of mean_score_deviation

### Performance Profile Creation

The `create_performance_profile` function generates performance profiles with confidence intervals:

```
create_performance_profile(score_dict, tau_list, use_score_distribution, custom_profile_func, method, task_bootstrap, reps, confidence_interval_size)
```

This function:
1. Takes a dictionary of algorithm scores and a list of threshold values (τ)
2. Computes the distribution of scores relative to these thresholds
3. Uses bootstrapping to compute confidence intervals around the profiles
4. Returns both profiles and their confidence intervals

```mermaid
flowchart LR
    A["Score Dictionary"] --> B["create_performance_profile()"]
    T["Threshold List (τ)"] --> B
    
    B --> C{"Profile Type"}
    C -- "use_score_distribution=True" --> D["score_distributions"]
    C -- "use_score_distribution=False" --> E["average_score_distributions"]
    C -- "custom" --> F["custom_profile_func"]
    
    D --> G["get_interval_estimates()"]
    E --> G
    F --> G
    
    G --> H["Profiles"]
    G --> I["Profile CIs"]
```

Sources: [rliable/library.py:287-354](), [tests/rliable/library_test.py:95-112]()

## Usage Examples

The Library Module is typically used as follows:

### For Interval Estimates
```python
from rliable import library as rly
from rliable import metrics

# Dictionary mapping algorithm names to score matrices (num_runs × num_tasks)
score_dict = {...}

# Define metric function
aggregate_func = lambda x: np.array([
  metrics.aggregate_median(x),
  metrics.aggregate_iqm(x),
  metrics.aggregate_mean(x),
  metrics.aggregate_optimality_gap(x)])

# Get point estimates and confidence intervals
point_estimates, interval_estimates = rly.get_interval_estimates(
  score_dict, aggregate_func, reps=50000)
```

### For Performance Profiles
```python
from rliable import library as rly

# Define threshold values
thresholds = np.linspace(0.0, 8.0, 81)

# Create performance profiles with confidence intervals
profiles, profile_cis = rly.create_performance_profile(
  score_dict, thresholds, use_score_distribution=True, reps=2000)
```

Sources: [README.md:66-82](), [README.md:130-145]()

## Integration with Other Modules

The Library Module integrates with other components of the rliable package:

```mermaid
flowchart TD
    A["rliable.library"] --> B["rliable.metrics"]
    A --> C["rliable.plot_utils"]
    
    subgraph "Typical Workflow"
        D["1. Collect algorithm performance data"] --> E["2. Organize into score dictionaries"]
        E --> F["3. Calculate confidence intervals\nusing get_interval_estimates()"]
        F --> G["4. Create performance profiles\nusing create_performance_profile()"]
        G --> H["5. Visualize results\nusing plot_utils"]
    end
```

Sources: [README.md:57-82](), [README.md:130-162]()

## Dependencies

The Library Module relies on the following external packages:
- `arch`: For bootstrap implementation (version ≥5.3.1, <8.0)
- `numpy`: For array operations
- `absl`: For logging

Sources: [rliable/library.py:18-20](), [README.md:166-172]()

---

# Page: Metrics Module

# Metrics Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rliable/metrics.py](rliable/metrics.py)
- [tests/rliable/metrics_test.py](tests/rliable/metrics_test.py)

</details>



## Purpose and Scope

The Metrics Module provides a collection of aggregate performance estimators for evaluating reinforcement learning and machine learning algorithms. These metrics help researchers quantify and compare algorithm performance across multiple runs and tasks, offering different statistical perspectives on performance data.

This module focuses exclusively on calculating aggregate metrics from score matrices. For information on using these metrics with bootstrap methods to generate confidence intervals, see [Interval Estimates](#3.2). For visualization of metrics, see [Plot Utils Module](#4.3).

## Module Overview

The Metrics Module sits at the core of the rliable library's evaluation functionality, providing the statistical measures that form the basis for reliable algorithm comparison.

```mermaid
flowchart TD
    subgraph "metrics.py"
        agg_mean["aggregate_mean()"]
        agg_median["aggregate_median()"]
        agg_iqm["aggregate_iqm()"]
        agg_og["aggregate_optimality_gap()"]
        prob_imp["probability_of_improvement()"]
    end

    scores["Score Matrix\n(num_runs × num_tasks)"] --> metrics["Metrics Module"]
    metrics --> agg_mean & agg_median & agg_iqm & agg_og & prob_imp
    
    agg_mean & agg_median & agg_iqm & agg_og --> point_est["Point Estimates"]
    prob_imp --> prob_est["Probability Estimates"]
    
    point_est --> bootstrap["Bootstrap Methods\n(Library Module)"]
    prob_est --> bootstrap
    
    bootstrap --> visualization["Result Visualization\n(Plot Utils Module)"]
```

Sources: [rliable/metrics.py]()

## Aggregate Performance Metrics

The module provides five key metrics for evaluating and comparing algorithm performance across multiple tasks and runs.

### Score Matrix Format

All metrics expect scores in a consistent format:
- A 2D numpy array (matrix) of shape `(num_runs, num_tasks)`
- Each element `scores[n][m]` represents the score achieved on run `n` of task `m`

### Available Metrics

```mermaid
classDiagram
    class AggregateMetrics {
        +aggregate_mean(scores) float
        +aggregate_median(scores) float
        +aggregate_iqm(scores) float
        +aggregate_optimality_gap(scores, gamma) float
        +probability_of_improvement(scores_x, scores_y) float
    }
    
    class ScoreMatrix {
        num_runs x num_tasks
    }
    
    ScoreMatrix --> AggregateMetrics: input
```

Sources: [rliable/metrics.py]()

#### 1. Mean

```python
aggregate_mean(scores: np.ndarray) -> float
```

Computes the mean of sample mean scores per task. This is a two-step process:
1. Calculate the mean score for each task across all runs
2. Calculate the mean of these task means

This metric gives equal weight to each task, regardless of the variance or magnitude of scores.

Sources: [rliable/metrics.py:20-30]()

#### 2. Median

```python
aggregate_median(scores: np.ndarray) -> float
```

Computes the median of sample mean scores per task, following the same two-step process as the mean:
1. Calculate the mean score for each task across all runs
2. Calculate the median of these task means

The median is more robust to outliers than the mean, making it useful when some tasks produce extreme scores.

Sources: [rliable/metrics.py:33-43]()

#### 3. Interquartile Mean (IQM)

```python
aggregate_iqm(scores: np.ndarray) -> float
```

Computes the interquartile mean across all runs and tasks. The IQM is a 25% trimmed mean, which:
1. Flattens the score matrix into a 1D array
2. Removes the bottom 25% and top 25% of scores
3. Calculates the mean of the remaining middle 50% of scores

IQM provides a robust aggregate metric that is less sensitive to outliers than the mean while using more of the data than the median.

Sources: [rliable/metrics.py:61-70]()

#### 4. Optimality Gap

```python
aggregate_optimality_gap(scores: np.ndarray, gamma=1) -> float
```

Computes the optimality gap across all runs and tasks, which is the difference between a performance threshold `gamma` and the mean of scores capped at `gamma`:

1. Cap all scores at the threshold value `gamma`
2. Calculate the mean of these capped scores
3. Subtract this mean from `gamma`

The optimality gap measures how far an algorithm's performance is from optimal performance (represented by `gamma`). A smaller gap indicates better performance.

Sources: [rliable/metrics.py:46-58]()

#### 5. Probability of Improvement

```python
probability_of_improvement(scores_x: np.ndarray, scores_y: np.ndarray) -> float
```

Calculates the probability that algorithm X outperforms algorithm Y. For each task:
1. Uses the Mann-Whitney U test to calculate the probability that a randomly selected run from algorithm X will have a higher score than a randomly selected run from algorithm Y
2. If scores are identical, assigns a probability of 0.5
3. Averages these probabilities across all tasks

This metric provides a direct comparison between two algorithms, with values above 0.5 indicating that algorithm X tends to outperform algorithm Y.

Sources: [rliable/metrics.py:73-95]()

## Usage Examples

Here is how to use the metrics module to evaluate algorithm performance:

```python
import numpy as np
from rliable.metrics import aggregate_mean, aggregate_median, aggregate_iqm, probability_of_improvement

# Example score matrices (num_runs × num_tasks)
algorithm_A_scores = np.array([[0.8, 0.7, 0.9], 
                               [0.7, 0.8, 0.8],
                               [0.9, 0.6, 0.7]])

algorithm_B_scores = np.array([[0.6, 0.8, 0.7], 
                               [0.7, 0.7, 0.8],
                               [0.5, 0.9, 0.6]])

# Calculate aggregate metrics for algorithm A
mean_A = aggregate_mean(algorithm_A_scores)
median_A = aggregate_median(algorithm_A_scores)
iqm_A = aggregate_iqm(algorithm_A_scores)

# Calculate probability of improvement of A over B
poi_A_over_B = probability_of_improvement(algorithm_A_scores, algorithm_B_scores)
```

Below is a table summarizing the key metrics and their properties:

| Metric | Function | Properties | When to Use |
|--------|----------|------------|------------|
| Mean | `aggregate_mean` | Simple average of task means | General performance summary |
| Median | `aggregate_median` | Middle value of task means | When some tasks have extreme values |
| IQM | `aggregate_iqm` | 25% trimmed mean across all data | Robust measure that uses more data than median |
| Optimality Gap | `aggregate_optimality_gap` | Distance from a performance threshold | Measuring gap to optimal performance |
| Probability of Improvement | `probability_of_improvement` | Direct comparison between algorithms | Head-to-head algorithm comparison |

Sources: [rliable/metrics.py](), [tests/rliable/metrics_test.py]()

## Data Flow Within the System

The following diagram illustrates how data flows through the metrics module and connects to other parts of the rliable system:

```mermaid
flowchart LR
    input["Algorithm Performance Data"] --> scores["Score Dictionary\n{alg_name: score_matrix}"]
    
    subgraph "Metrics Module"
        scores --> |"For each algorithm"| point_metrics["Point Metrics\n- aggregate_mean()\n- aggregate_median()\n- aggregate_iqm()\n- aggregate_optimality_gap()"]
        scores --> |"For algorithm pairs"| comparative["Comparative Metrics\n- probability_of_improvement()"]
    end
    
    point_metrics --> bootstrap["Bootstrap Methods\n(Library Module)"]
    comparative --> vis["Visualization\n(Plot Utils Module)"]
    
    bootstrap --> intervals["Interval Estimates"]
    intervals --> vis
    
    vis --> plots["Performance Plots\n- Interval plots\n- Performance profiles\n- Prob. of improvement"]
```

Sources: [rliable/metrics.py]()

## Implementation Details

The implementation of the metrics module relies on NumPy for efficient array operations and SciPy for statistical functions:

- `aggregate_mean` and `aggregate_median` use NumPy's axis-based operations
- `aggregate_iqm` uses SciPy's `trim_mean` function with a 25% cut
- `aggregate_optimality_gap` uses NumPy's array operations with thresholding
- `probability_of_improvement` uses SciPy's `mannwhitneyu` test for pairwise comparisons

The module is designed to be simple and efficient, focusing solely on calculation of metrics without side effects.

Sources: [rliable/metrics.py]()

---

# Page: Plot Utils Module

# Plot Utils Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/ale_interval_estimates.png](images/ale_interval_estimates.png)
- [images/ale_score_distributions_new.png](images/ale_score_distributions_new.png)
- [images/atari_sample_efficiency_iqm.png](images/atari_sample_efficiency_iqm.png)
- [images/procgen_probability_of_improvement.png](images/procgen_probability_of_improvement.png)
- [rliable/plot_utils.py](rliable/plot_utils.py)

</details>



The Plot Utils Module provides specialized visualization functions for interpreting and presenting reinforcement learning algorithm evaluation results. This module is a core component of rliable, offering standardized and statistically rigorous methods to visualize algorithm performance data, confidence intervals, and comparative metrics.

For general information about evaluating RL algorithms, see [Evaluating RL Algorithms](#5.1). For guidance on creating visualizations using these functions, see [Creating Visualizations](#5.2).

## Module Overview

The `plot_utils` module provides four main plotting functions, each designed to visualize a specific type of evaluation metric, along with several helper functions that support the customization and styling of these visualizations.

```mermaid
flowchart TD
    subgraph "plot_utils.py"
        subgraph "Main Plotting Functions"
            P1["plot_performance_profiles()"] 
            P2["plot_interval_estimates()"]
            P3["plot_sample_efficiency_curve()"]
            P4["plot_probability_of_improvement()"]
        end
        
        subgraph "Helper Functions"
            H1["_non_linear_scaling()"]
            H2["_decorate_axis()"]
            H3["_annotate_and_decorate_axis()"]
        end
        
        H1 --> P1
        H2 --> H3
        H3 --> P1
        H3 --> P3
        H3 --> P4
        H2 --> P2
    end
```

Sources: [rliable/plot_utils.py:1-503]()

## Main Plotting Functions

The module provides four primary plotting functions, each specializing in visualizing different aspects of algorithm performance:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `plot_performance_profiles` | Visualizes the performance profiles showing the fraction of runs exceeding threshold values | Supports confidence intervals, non-linear scaling |
| `plot_interval_estimates` | Displays point estimates with confidence intervals for multiple metrics | Supports multiple algorithms comparison across different metrics |
| `plot_sample_efficiency_curve` | Shows how performance changes with increasing environment frames | Tracks algorithm improvement over time |
| `plot_probability_of_improvement` | Visualizes the probability that one algorithm outperforms another | Compares algorithm pairs with confidence intervals |

Sources: [rliable/plot_utils.py:112-503]()

### Performance Profile Visualization

The `plot_performance_profiles` function visualizes performance profiles, which show the fraction of runs that achieve scores above different thresholds. This provides insights into algorithm robustness and consistency across multiple runs and tasks.

```mermaid
flowchart LR
    Input1["performance_profiles"] --> F["plot_performance_profiles()"]
    Input2["tau_list"] --> F
    Input3["performance_profile_cis"] --> F
    F --> Output["Performance Profile Plot"]
    
    subgraph "Implementation Details"
        F --> S["Scale x-axis (optional)"]
        S --> P["Plot profiles"]
        P --> C["Add confidence intervals"]
        C --> D["Decorate and annotate axis"]
    end
```

**Function Signature:**
```python
plot_performance_profiles(performance_profiles, tau_list, performance_profile_cis=None, 
                          use_non_linear_scaling=False, ax=None, colors=None, 
                          color_palette='colorblind', alpha=0.15, figsize=(10, 5), 
                          xticks=None, yticks=None, 
                          xlabel=r'Normalized Score ($\tau$)', 
                          ylabel=r'Fraction of runs with score $> \tau$', 
                          linestyles=None, **kwargs)
```

This function accepts performance profiles for different algorithms, a list of threshold values, and optionally confidence intervals. It can use non-linear scaling to better highlight regions with more data points.

Sources: [rliable/plot_utils.py:112-201]()

### Interval Estimates Visualization

The `plot_interval_estimates` function creates visualizations of point estimates with their corresponding confidence intervals for multiple metrics and algorithms.

```mermaid
flowchart LR
    Input1["point_estimates"] --> F["plot_interval_estimates()"]
    Input2["interval_estimates"] --> F
    Input3["metric_names"] --> F
    F --> Output["Interval Estimates Plot"]
    
    subgraph "Implementation Process"
        F --> L["Create figure layout"]
        L --> I["Plot intervals for each metric/algorithm"]
        I --> P["Add point estimates"]
        P --> D["Decorate axes"]
    end
```

**Function Signature:**
```python
plot_interval_estimates(point_estimates, interval_estimates, metric_names, 
                        algorithms=None, colors=None, color_palette='colorblind', 
                        max_ticks=4, subfigure_width=3.4, row_height=0.37, 
                        xlabel_y_coordinate=-0.1, xlabel='Normalized Score', **kwargs)
```

This function is particularly useful for comparing multiple algorithms across different evaluation metrics, providing a clear visualization of both the central tendency and uncertainty of performance estimates.

Sources: [rliable/plot_utils.py:204-289]()

### Sample Efficiency Visualization

The `plot_sample_efficiency_curve` function visualizes how algorithm performance changes with increasing environment frames, allowing researchers to evaluate learning speed and efficiency.

```mermaid
flowchart LR
    Input1["frames"] --> F["plot_sample_efficiency_curve()"]
    Input2["point_estimates"] --> F
    Input3["interval_estimates"] --> F
    F --> Output["Sample Efficiency Plot"]
    
    subgraph "Implementation Steps"
        F --> P["Plot efficiency curves"]
        P --> C["Add confidence intervals"]
        C --> D["Apply axis decoration"]
    end
```

**Function Signature:**
```python
plot_sample_efficiency_curve(frames, point_estimates, interval_estimates, 
                             algorithms=None, colors=None, color_palette='colorblind', 
                             figsize=(7, 5), 
                             xlabel=r'Number of Frames (in millions)', 
                             ylabel='Aggregate Human Normalized Score', 
                             ax=None, labelsize='xx-large', 
                             ticklabelsize='xx-large', **kwargs)
```

This function visualizes how algorithm performance improves with increased environment interaction, providing insights into learning efficiency.

Sources: [rliable/plot_utils.py:292-361]()

### Probability of Improvement Visualization

The `plot_probability_of_improvement` function visualizes the probability that one algorithm outperforms another, along with confidence intervals.

```mermaid
flowchart LR
    Input1["probability_estimates"] --> F["plot_probability_of_improvement()"]
    Input2["probability_interval_estimates"] --> F
    F --> Output["Probability of Improvement Plot"]
    
    subgraph "Implementation Steps"
        F --> T["Create twin axes"]
        T --> P["Plot bar charts"]
        P --> M["Mark point estimates"]
        M --> D["Apply custom formatting"]
    end
```

**Function Signature:**
```python
plot_probability_of_improvement(probability_estimates, probability_interval_estimates, 
                                pair_separator=',', ax=None, figsize=(4, 3), 
                                colors=None, color_palette='colorblind', alpha=0.75, 
                                xticks=None, xlabel='P(X > Y)', 
                                left_ylabel='Algorithm X', 
                                right_ylabel='Algorithm Y', **kwargs)
```

This function is particularly useful for direct comparisons between algorithm pairs, showing the likelihood that one algorithm consistently outperforms another.

Sources: [rliable/plot_utils.py:364-503]()

## Helper Functions

The module includes several helper functions that support the main plotting functions:

### Non-linear Scaling

The `_non_linear_scaling` function implements non-linear scaling for performance profiles, making the visualization more informative by allocating more space to regions with more data points.

```python
_non_linear_scaling(performance_profiles, tau_list, xticklabels=None, 
                    num_points=5, log_base=2)
```

This function transforms the x-axis scale based on the density of performance data, ensuring that regions with more runs receive proportionally more visual space.

Sources: [rliable/plot_utils.py:21-67]()

### Axis Decoration and Annotation

Two helper functions handle the styling and annotation of plot axes:

- `_decorate_axis`: Applies basic styling to a matplotlib axis
- `_annotate_and_decorate_axis`: Extends the basic decoration with labels, ticks, and other annotations

```mermaid
flowchart TD
    subgraph "Axis Decoration Flow"
        A1["_annotate_and_decorate_axis()"] --> A2["Set labels"]
        A2 --> A3["Set ticks"]
        A3 --> A4["Add grid"]
        A4 --> A5["Apply basic decoration"]
        A5 --> A6["_decorate_axis()"]
        A6 --> A7["Hide right/top spines"]
        A7 --> A8["Set line widths"]
        A8 --> A9["Adjust tick parameters"]
        A9 --> A10["Position spines"]
    end
```

These functions ensure consistent, visually appealing plots across all visualization functions in the module.

Sources: [rliable/plot_utils.py:70-109]()

## Integration with the rliable Ecosystem

The Plot Utils Module integrates with other components of rliable to provide a complete workflow from statistical analysis to visualization.

```mermaid
flowchart TD
    subgraph "rliable Ecosystem"
        Library["library.py"] -->|"Generate bootstrap\nsamples"| S1["Stratified Bootstrap"]
        Library -->|"Estimate\nintervals"| S2["Interval Estimates"]
        Library -->|"Create\nprofiles"| S3["Performance Profiles"]
        
        Metrics["metrics.py"] -->|"Calculate\nmetrics"| M1["Aggregate Metrics"]
        
        S1 --> S2
        S2 --> V1
        S3 --> V2
        M1 --> S2
        
        subgraph "plot_utils.py"
            V1["plot_interval_estimates()"]
            V2["plot_performance_profiles()"]
            V3["plot_sample_efficiency_curve()"]
            V4["plot_probability_of_improvement()"]
        end
    end
    
    Results["Analysis Results"] --> Visualization["Visualized Results"]
    S2 --> V3
    S2 --> V4
```

The module works with outputs from the `library` and `metrics` modules, visualizing their statistical results with proper uncertainty quantification.

Sources: [rliable/plot_utils.py:1-503]()

## Usage Pattern Examples

Here are typical usage patterns for the Plot Utils Module functions:

### Performance Profiles Example

```python
# After calculating performance profiles and confidence intervals
profiles = {...}  # Dictionary mapping algorithm names to performance profiles
tau_list = np.linspace(0, 1, 100)  # Threshold values
profile_cis = {...}  # Optional confidence intervals

# Create the visualization
plt.figure(figsize=(10, 6))
ax = plot_performance_profiles(
    profiles, 
    tau_list, 
    performance_profile_cis=profile_cis,
    legend=True
)
plt.show()
```

### Interval Estimates Example

```python
# With point estimates and interval estimates for multiple metrics
point_estimates = {...}  # Dictionary mapping algorithm names to point estimates
interval_estimates = {...}  # Dictionary mapping algorithm names to interval bounds
metric_names = ["IQM", "Mean", "Median", "Optimality Gap"]

# Create the visualization
fig, axes = plot_interval_estimates(
    point_estimates,
    interval_estimates,
    metric_names
)
plt.show()
```

Sources: [rliable/plot_utils.py:112-289]()

## Summary

The Plot Utils Module provides a comprehensive set of visualization tools for reinforcement learning evaluation results. These tools ensure consistent, statistically sound presentation of algorithm performance data. The module is designed to work seamlessly with other components of rliable, providing a complete pipeline from data processing to final visualization.

By standardizing visualization approaches, the module helps researchers create more comparable, reproducible evaluations of reinforcement learning algorithms and communicate results with appropriate uncertainty quantification.

Sources: [rliable/plot_utils.py:1-503]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.bib](CITATION.bib)
- [deep_rl_precipice_colab.ipynb](deep_rl_precipice_colab.ipynb)

</details>



This page provides practical tutorials and examples for using the rliable library to evaluate and compare reinforcement learning algorithms with statistical rigor. These examples demonstrate how to use rliable's core functionality for analyzing performance data, calculating metrics with confidence intervals, and creating informative visualizations.

For conceptual explanations of the statistical methods used in rliable, see [Core Concepts](#3). For detailed API documentation, refer to [API Reference](#4).

## Setting Up Your Analysis Environment

Before diving into specific examples, let's set up the basic environment for using rliable in your own analysis.

```python
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import rliable

# Import specific modules
from rliable import library as rly
from rliable import metrics
from rliable import plot_utils
```

### Data Format for rliable

The rliable library expects algorithm performance data in a specific format:

```mermaid
graph TD
    A["Score Dictionary"] --> B["{'algorithm_name': score_matrix}"]
    B --> C["score_matrix.shape = (num_runs, num_tasks)"]
    C --> D["Each element = performance score for one run on one task"]
```

This data structure represents the performance of different algorithms across multiple tasks and runs. For example:

```python
# Example of score dictionary
score_dict = {
    'Algorithm A': np.array([[0.8, 0.7, 0.9], [0.7, 0.8, 0.8]]),  # 2 runs, 3 tasks
    'Algorithm B': np.array([[0.6, 0.8, 0.7], [0.5, 0.9, 0.6]])   # 2 runs, 3 tasks
}
```

## Example 1: Evaluating RL Algorithms

This tutorial demonstrates how to calculate aggregate metrics with confidence intervals for comparing algorithm performance.

### Step 1: Prepare your performance data

```python
# Example performance data
# Each algorithm has scores for multiple runs across multiple tasks
# Shape: (num_runs, num_tasks)
scores = {
    'Algorithm1': np.random.uniform(0.0, 1.0, size=(10, 8)),  # 10 runs, 8 tasks
    'Algorithm2': np.random.uniform(0.2, 0.9, size=(10, 8)),
    'Algorithm3': np.random.uniform(0.1, 0.8, size=(10, 8))
}
```

### Step 2: Calculate aggregate metrics with confidence intervals

```python
# Get interval estimates for IQM (Interquartile Mean)
aggregate_func = metrics.aggregate_iqm
iqm_scores, iqm_cis = rly.get_interval_estimates(
    scores, aggregate_func, reps=50000)

# Get interval estimates for mean
mean_scores, mean_cis = rly.get_interval_estimates(
    scores, metrics.aggregate_mean, reps=50000)

# Get interval estimates for median
median_scores, median_cis = rly.get_interval_estimates(
    scores, metrics.aggregate_median, reps=50000)

# Get interval estimates for optimality gap
optimal_scores, optimal_cis = rly.get_interval_estimates(
    scores, metrics.aggregate_optimality_gap, reps=50000)
```

### Step 3: Visualize the results

```python
# Plot the interval estimates for different metrics
algorithms = list(scores.keys())
metric_names = ['IQM', 'Mean', 'Median', 'Optimality Gap']
point_estimates = [iqm_scores, mean_scores, median_scores, optimal_scores]
interval_estimates = [iqm_cis, mean_cis, median_cis, optimal_cis]

fig, ax = plt.subplots(figsize=(10, 6))
plot_utils.plot_interval_estimates(
    point_estimates, interval_estimates, 
    metric_names, algorithms, 
    metric_aliases=['IQM', 'Mean', 'Median', 'Opt. Gap'],
    algorithm_aliases=algorithms,
    ax=ax
)
plt.tight_layout()
```

```mermaid
flowchart TD
    subgraph "Input"
        A["Score Dictionary"]
    end
    
    subgraph "Processing with rliable"
        B["Bootstrap Sampling<br>rly.get_interval_estimates()"]
        C["Aggregate Metrics<br>metrics.aggregate_xxx()"]
        D["Confidence Intervals"]
    end
    
    subgraph "Visualization"
        E["plot_utils.plot_interval_estimates()"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: CITATION.bib

## Example 2: Creating Performance Profiles

Performance profiles help visualize the distribution of normalized scores across tasks and are useful for comparing algorithm performance across a benchmark.

### Step 1: Create performance profiles

```python
# Create performance profiles
probability_thresholds, profiles = rly.create_performance_profile(
    scores, 
    use_score_distributions=True, 
    use_bootstrap=True,
    confidence_interval_size=0.95,
    reps=50000
)
```

### Step 2: Visualize performance profiles

```python
# Plot performance profiles
fig, ax = plt.subplots(figsize=(10, 6))
plot_utils.plot_performance_profiles(
    probability_thresholds, profiles, 
    algorithm_names=list(scores.keys()),
    ax=ax
)
plt.tight_layout()
```

```mermaid
flowchart LR
    A["Score Dictionary"] --> B["rly.create_performance_profile()"]
    B --> C["probability_thresholds"]
    B --> D["profiles"]
    C & D --> E["plot_utils.plot_performance_profiles()"]
    E --> F["Performance Profile Visualization"]
```

Sources: CITATION.bib

## Example 3: Probability of Improvement Analysis

This example demonstrates how to calculate and visualize the probability that one algorithm outperforms another across a set of tasks.

### Step 1: Calculate probability of improvement

```python
# Calculate probability of improvement matrix
algorithm_names = list(scores.keys())
probabilities = np.zeros((len(algorithm_names), len(algorithm_names)))

for i, alg1 in enumerate(algorithm_names):
    for j, alg2 in enumerate(algorithm_names):
        if i != j:
            # Probability that alg1 outperforms alg2
            prob = metrics.probability_of_improvement(
                scores[alg1], scores[alg2])
            probabilities[i, j] = prob
```

### Step 2: Visualize probability of improvement

```python
# Plot probability of improvement
fig, ax = plt.subplots(figsize=(8, 6))
plot_utils.plot_probability_of_improvement(
    probabilities, 
    algorithm_names=algorithm_names,
    ax=ax
)
plt.tight_layout()
```

```mermaid
flowchart TD
    A["Score Dictionary"] --> B["metrics.probability_of_improvement()"]
    B --> C["Probability Matrix"]
    C --> D["plot_utils.plot_probability_of_improvement()"]
    D --> E["Probability of Improvement Visualization"]
```

Sources: CITATION.bib

## Example 4: Sample Efficiency Analysis

This example demonstrates how to evaluate and visualize how algorithm performance changes with increasing sample size.

### Step 1: Prepare data with different sample sizes

```python
# Create sample data with different numbers of runs
sample_sizes = [2, 5, 10, 20]
sample_results = {}

for size in sample_sizes:
    # Simulate results with different sample sizes
    sample_results[size] = {
        'Algorithm1': np.random.uniform(0.0, 1.0, size=(size, 8)),
        'Algorithm2': np.random.uniform(0.2, 0.9, size=(size, 8)),
        'Algorithm3': np.random.uniform(0.1, 0.8, size=(size, 8))
    }
```

### Step 2: Calculate metrics for each sample size

```python
# Calculate IQM for each sample size
sample_estimates = []
sample_intervals = []

for size in sample_sizes:
    # Get interval estimates for this sample size
    estimates, intervals = rly.get_interval_estimates(
        sample_results[size], 
        metrics.aggregate_iqm, 
        reps=10000
    )
    sample_estimates.append(estimates)
    sample_intervals.append(intervals)
```

### Step 3: Plot sample efficiency curve

```python
# Plot sample efficiency curves
fig, ax = plt.subplots(figsize=(10, 6))
plot_utils.plot_sample_efficiency_curve(
    sample_sizes,
    sample_estimates, 
    sample_intervals,
    algorithm_names=list(sample_results[sample_sizes[0]].keys()),
    metric_name='IQM',
    ax=ax
)
plt.tight_layout()
```

```mermaid
flowchart TD
    A["Score Dictionaries<br>with Different Sample Sizes"] --> B["Calculate Metrics for Each Size<br>rly.get_interval_estimates()"]
    B --> C["Point Estimates"]
    B --> D["Confidence Intervals"]
    C & D --> E["plot_utils.plot_sample_efficiency_curve()"]
    E --> F["Sample Efficiency Visualization"]
```

Sources: CITATION.bib

## Code Entities and Data Flow

The following diagram illustrates the key code entities in rliable and how they interact in typical analysis workflows:

```mermaid
flowchart LR
    subgraph "Input"
        input["Score Dictionary"]
    end
    
    subgraph "Statistical Analysis"
        bootstrap["rly.stratified_bootstrap()"]
        interval["rly.get_interval_estimates()"]
        profile["rly.create_performance_profile()"]
        metrics1["metrics.aggregate_iqm()"]
        metrics2["metrics.aggregate_mean()"]
        metrics3["metrics.aggregate_median()"]
        metrics4["metrics.aggregate_optimality_gap()"]
        metrics5["metrics.probability_of_improvement()"]
    end
    
    subgraph "Visualization"
        plot1["plot_utils.plot_interval_estimates()"]
        plot2["plot_utils.plot_performance_profiles()"]
        plot3["plot_utils.plot_sample_efficiency_curve()"]
        plot4["plot_utils.plot_probability_of_improvement()"]
    end
    
    input --> bootstrap
    bootstrap --> interval
    bootstrap --> profile
    metrics1 & metrics2 & metrics3 & metrics4 --> interval
    metrics5 --> |Direct calculation| viz
    
    interval --> plot1
    interval --> plot3
    profile --> plot2
    metrics5 --> plot4
    
    plot1 & plot2 & plot3 & plot4 --> viz["Visualizations"]
```

Sources: CITATION.bib

## Best Practices for Using rliable

The following table summarizes best practices when using rliable for algorithm evaluation:

| Area | Best Practice |
|------|--------------|
| Sample Size | Use at least 10 runs per task for reliable confidence intervals |
| Bootstrap Repetitions | Use at least 10,000 reps for stable confidence intervals, 50,000 for publication-quality results |
| Metrics Selection | Use IQM as primary metric for robustness to outliers, but consider multiple metrics |
| Visualization | Always show confidence intervals to represent uncertainty |
| Task Selection | Analyze performance on individual tasks and aggregated across tasks |
| Significance | Use overlapping confidence intervals to assess statistical significance |
| Normalization | Consider normalized scores (0-1 range) for performance profiles |

```mermaid
graph TD
    A["Raw Performance Data"] --> B["Data Preparation<br>- Format as score dictionary<br>- Normalize if needed"]
    B --> C["Statistical Analysis<br>- Bootstrap sampling<br>- Aggregate metrics<br>- Confidence intervals"]
    C --> D["Visualization<br>- Multiple metric comparisons<br>- Performance profiles<br>- Probability analysis"]
    D --> E["Interpretation<br>- Consider overlapping CIs<br>- Analyze across tasks<br>- Identify strengths/weaknesses"]
    E --> F["Publication-Ready Results"]
```

Sources: CITATION.bib

## Conclusion

These tutorials and examples demonstrate how to use rliable for rigorous evaluation of reinforcement learning algorithms. By applying bootstrap sampling, appropriate metrics, and informative visualizations, researchers can make more reliable comparisons between algorithms.

For more detailed information on the statistical methods used, refer to the [Core Concepts](#3) page. For comprehensive API documentation, see the [API Reference](#4) page.

---

# Page: Evaluating RL Algorithms

# Evaluating RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deep_rl_precipice_colab.ipynb](deep_rl_precipice_colab.ipynb)

</details>



## Purpose and Scope

This document provides a comprehensive guide on how to use the `rliable` library for evaluating and comparing reinforcement learning (RL) algorithms with statistical rigor. It covers the workflow for processing algorithm performance data, computing various aggregate metrics, generating performance profiles, and creating informative visualizations. For details on specific visualization techniques, see [Creating Visualizations](#5.2). For theoretical foundations of the statistical methods used, refer to [Core Concepts](#3).

## Evaluation Workflow

The process of evaluating RL algorithms using the `rliable` library follows a systematic workflow that ensures statistical validity and meaningful comparisons.

```mermaid
flowchart TD
    A["RL Algorithm Performance Data"] --> B["Format as Score Dictionary"]
    B --> C["Select Evaluation Metrics"]
    C --> D["Compute Metrics with Bootstrap CIs"]
    D --> E["Generate Visualizations"]
    E --> F["Interpret Results"]
    
    subgraph "Score Dictionary Preparation"
        B1["algorithm_name → score_matrix"]
        B2["score_matrix shape: (num_runs × num_tasks)"]
    end
    
    subgraph "Available Metrics"
        C1["IQM"]
        C2["Optimality Gap"]
        C3["Mean/Median"]
        C4["Probability of Improvement"]
        C5["Performance Profiles"]
    end
    
    B --> B1
    B1 --> B2
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
```

Sources: [README.md:63-83]()

## Data Preparation

### Score Dictionary Structure

The primary input for `rliable` evaluations is a score dictionary that maps algorithm names to their respective performance matrices.

```mermaid
classDiagram
    class ScoreDict {
        "algorithm_name_1": ScoreMatrix1
        "algorithm_name_2": ScoreMatrix2
        "algorithm_name_n": ScoreMatrixN
    }
    
    class ScoreMatrix {
        Shape: (num_runs × num_tasks)
        Contains: Normalized performance scores
    }
    
    ScoreDict --> ScoreMatrix: maps algorithm to
```

For time-series data (like learning curves), the score matrix includes an additional dimension:

```mermaid
classDiagram
    class TimeSeriesScoreMatrix {
        Shape: (num_runs × num_tasks × num_timesteps)
        Contains: Performance scores at different timesteps
    }
```

Sources: [README.md:67-72](), [README.md:105-112]()

## Computing Aggregate Metrics

The `rliable` library provides several aggregate metrics to summarize performance across runs and tasks:

| Metric | Description | When to Use | Function |
|--------|-------------|-------------|----------|
| IQM | Interquartile Mean (middle 50% of scores) | When you want robustness to outliers and better statistical efficiency than median | `metrics.aggregate_iqm()` |
| Optimality Gap | Average gap to the optimal score | When comparing to reference performance | `metrics.aggregate_optimality_gap()` |
| Mean | Average across all runs and tasks | When all tasks are of equal importance | `metrics.aggregate_mean()` |
| Median | Middle score | When extreme robustness to outliers is needed | `metrics.aggregate_median()` |
| Probability of Improvement | Probability that one algorithm outperforms another | When comparing algorithm pairs | `metrics.probability_of_improvement()` |

### Computing Metrics with Confidence Intervals

```python
# Example structure
aggregate_func = lambda x: np.array([
  metrics.aggregate_median(x),
  metrics.aggregate_iqm(x),
  metrics.aggregate_mean(x),
  metrics.aggregate_optimality_gap(x)])

aggregate_scores, aggregate_score_cis = rly.get_interval_estimates(
  score_dict, aggregate_func, reps=50000)
```

Sources: [README.md:72-78]()

## Creating Performance Profiles

Performance profiles display the empirical cumulative distribution of normalized scores, allowing researchers to visualize the full distribution of algorithm performance.

```mermaid
flowchart LR
    A["Score Dictionary"] --> B["Define Score Thresholds"]
    B --> C["create_performance_profile()"]
    C --> D["score_distributions"]
    C --> E["score_distributions_cis"]
    D --> F["plot_performance_profiles()"]
    E --> F
    F --> G["Performance Profile Visualization"]
    
    subgraph "Parameters"
        H["Colors"]
        I["Labels"]
        J["Non-linear Scaling Option"]
    end
    
    H & I & J --> F
```

The resulting performance profile shows the fraction of algorithm runs that achieve a score above each threshold value.

Sources: [README.md:129-161]()

## Sample Efficiency Analysis

Sample efficiency analysis examines how algorithm performance changes over the course of training.

```mermaid
flowchart TD
    A["Time-Series Score Dictionary"] --> B["Extract Scores at Key Timesteps"]
    B --> C["Compute Metric for Each Timestep"]
    C --> D["get_interval_estimates()"]
    D --> E["plot_sample_efficiency_curve()"]
    E --> F["Sample Efficiency Visualization"]
    
    subgraph "Metric Calculation"
        C1["lambda scores: np.array([metrics.aggregate_iqm(scores[..., frame]) for frame in range(scores.shape[-1])])"]
    end
    
    C --> C1
```

Sources: [README.md:102-125]()

## Probability of Improvement Analysis

To compare pairs of algorithms directly:

```mermaid
flowchart LR
    A["Paired Score Dictionary"] --> B["metrics.probability_of_improvement()"]
    B --> C["get_interval_estimates()"]
    C --> D["plot_probability_of_improvement()"]
    D --> E["Probability of Improvement Visualization"]
    
    subgraph "Paired Dictionary Structure"
        F["'algo1,algo2': (scores_algo1, scores_algo2)"]
    end
    
    A --> F
```

Sources: [README.md:90-100]()

## Example Evaluation Workflow

### 1. Prepare Performance Data

Organize your algorithm performance data into score dictionaries with the structure:

```python
# For point estimates
score_dict = {
    'Algorithm1': scores_matrix1,  # Shape: (num_runs, num_tasks)
    'Algorithm2': scores_matrix2,
    # ... more algorithms
}

# For sample efficiency
time_series_dict = {
    'Algorithm1': scores_timeseries1,  # Shape: (num_runs, num_tasks, num_timesteps)
    # ... more algorithms
}
```

### 2. Compute Aggregate Metrics with Confidence Intervals

```python
# Select which aggregate metrics to compute
aggregate_func = lambda x: np.array([
  metrics.aggregate_iqm(x),
  metrics.aggregate_mean(x),
  metrics.aggregate_optimality_gap(x)
])

# Compute metrics with stratified bootstrap confidence intervals
aggregate_scores, aggregate_score_cis = rly.get_interval_estimates(
  score_dict, aggregate_func, reps=50000)
```

### 3. Visualize Results

```python
# Plot interval estimates for aggregate metrics
plot_utils.plot_interval_estimates(
  aggregate_scores, aggregate_score_cis,
  metric_names=['IQM', 'Mean', 'Optimality Gap'],
  algorithms=list(score_dict.keys()),
  xlabel='Normalized Score')

# Create performance profiles
thresholds = np.linspace(0.0, 2.0, 41)
score_distributions, score_distributions_cis = rly.create_performance_profile(
    score_dict, thresholds)
plot_utils.plot_performance_profiles(
  score_distributions, thresholds,
  performance_profile_cis=score_distributions_cis,
  xlabel='Normalized Score (τ)')
```

Sources: [README.md:67-83](), [README.md:129-161]()

## Best Practices for RL Algorithm Evaluation

```mermaid
flowchart TD
    A["Best Practices"] --> B["Statistical Considerations"]
    A --> C["Reporting Standards"]
    A --> D["Visualization Guidelines"]
    
    B --> B1["Use 50000+ bootstrap repetitions for stable CIs"]
    B --> B2["Evaluate with multiple aggregate metrics"]
    B --> B3["Consider multiple runs (≥5) across diverse tasks"]
    
    C --> C1["Report confidence intervals, not just point estimates"]
    C --> C2["Include performance profiles to show score distributions"]
    C --> C3["Specify normalization scheme used"]
    
    D --> D1["Use consistent scales when comparing algorithms"]
    D --> D2["Consider non-linear scaling for performance profiles with wide score ranges"]
    D --> D3["Include all relevant algorithms in comparisons"]
```

Sources: [README.md:4-10]()

## Integration with rliable Library Components

```mermaid
flowchart TD
    A["RL Algorithm Evaluation"] --> B["rliable.library"]
    A --> C["rliable.metrics"]
    A --> D["rliable.plot_utils"]
    
    B --> B1["get_interval_estimates()"]
    B --> B2["create_performance_profile()"]
    B --> B3["stratified_bootstrap()"]
    
    C --> C1["aggregate_iqm()"]
    C --> C2["aggregate_mean()"]
    C --> C3["aggregate_median()"]
    C --> C4["aggregate_optimality_gap()"]
    C --> C5["probability_of_improvement()"]
    
    D --> D1["plot_interval_estimates()"]
    D --> D2["plot_performance_profiles()"]
    D --> D3["plot_sample_efficiency_curve()"]
    D --> D4["plot_probability_of_improvement()"]
```

Sources: [README.md:56-60]()

## Recommended Import Structure

```python
from rliable import library as rly
from rliable import metrics
from rliable import plot_utils
```

This import structure aligns with the recommended usage throughout the examples and provides easy access to the core functionality for evaluating RL algorithms.

Sources: [README.md:56-60]()

---

# Page: Creating Visualizations

# Creating Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/ale_legend.png](images/ale_legend.png)
- [images/ale_score_distributions_new.png](images/ale_score_distributions_new.png)
- [rliable/plot_utils.py](rliable/plot_utils.py)

</details>



This page provides a comprehensive guide on how to create visualizations using the rliable library for evaluating reinforcement learning algorithms. The rliable library offers several specialized plotting functions designed to visualize statistical results and algorithm comparisons in a statistically rigorous way.

For information about evaluating RL algorithms using the statistical methods provided by rliable, see [Evaluating RL Algorithms](#5.1).

## Overview of Visualization System

Rliable provides specialized visualization tools for displaying evaluation results that incorporate uncertainty quantification through confidence intervals. These visualizations are designed to communicate algorithm performance comparisons clearly and accurately.

```mermaid
flowchart TD
    subgraph "Input Data Types"
        scores["Score Matrices"]
        pointEst["Point Estimates"]
        intervalEst["Interval Estimates"]
        probEst["Probability Estimates"]
    end

    subgraph "plot_utils Module"
        perfProf["plot_performance_profiles()"]
        intEst["plot_interval_estimates()"]
        sampEff["plot_sample_efficiency_curve()"]
        probImp["plot_probability_of_improvement()"]
    end

    subgraph "Utility Functions"
        nonLinScale["_non_linear_scaling()"]
        decAxis["_decorate_axis()"]
        annDecAxis["_annotate_and_decorate_axis()"]
    end

    scores --> perfProf
    pointEst --> intEst
    intervalEst --> intEst
    pointEst --> sampEff
    intervalEst --> sampEff
    probEst --> probImp

    nonLinScale -.-> perfProf
    decAxis -.-> intEst
    annDecAxis -.-> perfProf
    annDecAxis -.-> sampEff
    annDecAxis -.-> probImp
    decAxis -.-> annDecAxis

    perfProf --> vizOutput["Visualization Output"]
    intEst --> vizOutput
    sampEff --> vizOutput
    probImp --> vizOutput
```

Sources: [rliable/plot_utils.py:14-503]()

## Visualization Types

The rliable library offers four main types of visualizations, each serving a different purpose in algorithm evaluation:

### 1. Performance Profiles

Performance profiles visualize the cumulative distribution of normalized scores across tasks, showing the fraction of runs that achieve scores above each threshold value.

```mermaid
flowchart LR
    scores["Algorithm Score Matrices"] --> createPP["create_performance_profile()"]
    createPP --> profiles["Performance Profiles"]
    profiles --> plot["plot_performance_profiles()"]
    cis["Confidence Intervals"] --> plot
    plot --> vizOutput["Performance Profile Plot"]
```

**Key Function**: `plot_performance_profiles`

This function visualizes:
- The fraction of algorithm runs that exceed a normalized score threshold
- Confidence intervals around the profile curves
- Optional non-linear scaling for better visibility of dense regions

Sources: [rliable/plot_utils.py:112-201]()

### 2. Interval Estimates

Interval estimates display point estimates of metrics with their confidence intervals for easy comparison across algorithms.

```mermaid
flowchart LR
    pointEst["Point Estimates"] --> plot["plot_interval_estimates()"]
    intervalEst["Interval Estimates"] --> plot
    metricNames["Metric Names"] --> plot
    algorithms["Algorithm Names"] --> plot
    plot --> vizOutput["Interval Estimates Plot"]
```

**Key Function**: `plot_interval_estimates`

This visualization creates a horizontal bar plot showing:
- Point estimates as vertical lines
- Confidence intervals as horizontal bars
- Multiple metrics across different algorithms

Sources: [rliable/plot_utils.py:204-289]()

### 3. Sample Efficiency Curves

Sample efficiency curves visualize how aggregate performance metrics change as algorithms receive more training data.

```mermaid
flowchart LR
    frames["Training Frames"] --> plot["plot_sample_efficiency_curve()"]
    pointEst["Point Estimates"] --> plot
    intervalEst["Interval Estimates"] --> plot
    plot --> vizOutput["Sample Efficiency Plot"]
```

**Key Function**: `plot_sample_efficiency_curve`

This plot shows:
- How performance metrics evolve with increasing environment frames
- Confidence intervals around the efficiency curves
- Comparisons across multiple algorithms

Sources: [rliable/plot_utils.py:292-361]()

### 4. Probability of Improvement

This visualization displays the probability that one algorithm performs better than another, with confidence intervals.

```mermaid
flowchart LR
    probEst["Probability Estimates"] --> plot["plot_probability_of_improvement()"]
    probIntervalEst["Probability Interval Estimates"] --> plot
    plot --> vizOutput["Probability of Improvement Plot"]
```

**Key Function**: `plot_probability_of_improvement`

This visualization shows:
- Probability that algorithm X outperforms algorithm Y
- Confidence intervals around these probability estimates
- Side-by-side comparison of algorithm pairs

Sources: [rliable/plot_utils.py:364-503]()

## Data Preparation

Before creating visualizations, you need to prepare your data appropriately for each visualization type.

### Format Requirements

```mermaid
flowchart TD
    subgraph "Performance Profiles"
        perfDict["Dictionary mapping method names to profiles"]
        tauList["List of threshold values"]
        perfCIs["Optional: Dictionary of confidence intervals"]
    end

    subgraph "Interval Estimates"
        pointDict["Dictionary mapping algorithms to point estimates"]
        intervalDict["Dictionary mapping algorithms to interval estimates"]
        metrics["List of metric names"]
    end

    subgraph "Sample Efficiency"
        frames["Array of frame counts"]
        se_pointDict["Dictionary mapping algorithms to point estimates per frame"]
        se_intervalDict["Dictionary mapping algorithms to interval estimates per frame"]
    end

    subgraph "Probability of Improvement"
        probDict["Dictionary mapping algorithm pairs to probabilities"]
        probCIs["Dictionary mapping algorithm pairs to probability CIs"]
    end
```

Sources: [rliable/plot_utils.py:112-503]()

## Usage Examples

### Performance Profiles Example

Here's how to create a performance profile visualization:

1. First, calculate the performance profiles and confidence intervals
2. Then use the plotting function:

```python
# Assuming you have:
# - performance_profiles: Dict mapping algorithm names to profiles
# - tau_list: List of threshold values
# - performance_profile_cis: Dict mapping algorithm names to CIs

import matplotlib.pyplot as plt
from rliable.plot_utils import plot_performance_profiles

fig, ax = plt.subplots(figsize=(10, 5))
plot_performance_profiles(
    performance_profiles=performance_profiles,
    tau_list=tau_list,
    performance_profile_cis=performance_profile_cis,
    ax=ax,
    xlabel=r'Normalized Score ($\tau$)',
    ylabel=r'Fraction of runs with score $> \tau$',
    legend=True
)
plt.tight_layout()
plt.show()
```

Sources: [rliable/plot_utils.py:112-201]()

### Interval Estimates Example

To visualize metrics with confidence intervals:

```python
# Assuming you have:
# - point_estimates: Dict mapping algorithm names to arrays of metric point estimates
# - interval_estimates: Dict mapping algorithm names to arrays of lower/upper bounds
# - metric_names: List of metric names (e.g., ['IQM', 'Mean', 'Median'])

from rliable.plot_utils import plot_interval_estimates

fig, axes = plot_interval_estimates(
    point_estimates=point_estimates,
    interval_estimates=interval_estimates,
    metric_names=metric_names,
    algorithms=algorithms,  # Optional: specify algorithm order
    xlabel='Normalized Score'
)
plt.tight_layout()
plt.show()
```

Sources: [rliable/plot_utils.py:204-289]()

### Sample Efficiency Example

To create a sample efficiency curve:

```python
# Assuming you have:
# - frames: Array of training frame counts (e.g., [1e6, 2e6, 5e6, 1e7])
# - point_estimates: Dict mapping algorithm names to arrays of metrics per frame
# - interval_estimates: Dict mapping algorithm names to arrays of CIs per frame

from rliable.plot_utils import plot_sample_efficiency_curve

fig, ax = plt.subplots(figsize=(7, 5))
plot_sample_efficiency_curve(
    frames=frames,
    point_estimates=point_estimates,
    interval_estimates=interval_estimates,
    xlabel='Number of Frames (in millions)',
    ylabel='Aggregate Human Normalized Score',
    ax=ax,
    legend=True
)
plt.tight_layout()
plt.show()
```

Sources: [rliable/plot_utils.py:292-361]()

### Probability of Improvement Example

To visualize the probability of improvement between algorithm pairs:

```python
# Assuming you have:
# - probability_estimates: Dict mapping algorithm pairs to probability estimates
# - probability_interval_estimates: Dict mapping algorithm pairs to CIs

from rliable.plot_utils import plot_probability_of_improvement

fig, ax = plt.subplots(figsize=(4, 3))
plot_probability_of_improvement(
    probability_estimates=probability_estimates,
    probability_interval_estimates=probability_interval_estimates,
    pair_separator=',',  # How algorithm pairs are separated in the dict keys
    xlabel='P(X > Y)',
    left_ylabel='Algorithm X',
    right_ylabel='Algorithm Y'
)
plt.tight_layout()
plt.show()
```

Sources: [rliable/plot_utils.py:364-503]()

## Customization Options

Each plotting function in rliable provides extensive customization options:

### Common Parameters

| Parameter | Description |
|-----------|-------------|
| `ax` | Matplotlib axes object to plot on |
| `figsize` | Figure size when creating a new figure |
| `colors` | Dictionary mapping methods to colors |
| `color_palette` | Seaborn color palette for automatic color mapping |
| `xlabel`, `ylabel` | Axis labels |
| `xticks`, `yticks` | Specify custom tick positions |
| `labelsize`, `ticklabelsize` | Control font sizes |
| `legend` | Whether to show a legend |

### Plot-Specific Parameters

#### Performance Profiles
- `use_non_linear_scaling`: Scale x-axis proportionally to point density
- `alpha`: Transparency of confidence interval areas

#### Interval Estimates
- `interval_height`: Height of each horizontal bar
- `wspace`: Horizontal spacing between subplots
- `max_ticks`: Maximum number of x-axis ticks

#### Sample Efficiency Curves
- `marker`: Marker style for data points
- `linewidth`: Width of line connecting points
- `alpha`: Transparency of confidence interval areas

#### Probability of Improvement
- `interval_height`: Height of each horizontal bar
- `alpha`: Transparency of confidence interval areas
- `ylabel_x_coordinate`: Position of y-axis labels

Sources: [rliable/plot_utils.py:112-503]()

## Visualization Utility Functions

The rliable library includes several utility functions that support the main visualization functions:

```mermaid
flowchart TD
    subgraph "Utility Functions"
        nonLinScale["_non_linear_scaling()"]
        decAxis["_decorate_axis()"]
        annDecAxis["_annotate_and_decorate_axis()"]
    end

    nonLinScale -->|"Used by"| perfProf["plot_performance_profiles()"]
    decAxis -->|"Used by"| intEst["plot_interval_estimates()"]
    decAxis -->|"Used by"| annDecAxis
    annDecAxis -->|"Used by"| perfProf
    annDecAxis -->|"Used by"| sampEff["plot_sample_efficiency_curve()"]
    annDecAxis -->|"Used by"| probImp["plot_probability_of_improvement()"]
```

### Key Utility Functions

1. `_non_linear_scaling`: Scales threshold values based on the density of runs, making the visualization more informative by allocating more space to regions with more data points.

2. `_decorate_axis`: Handles basic axis decoration like hiding unnecessary spines and setting tick parameters.

3. `_annotate_and_decorate_axis`: Extended version of `_decorate_axis` that also handles labels, ticks, and legends.

Sources: [rliable/plot_utils.py:21-109]()

## Integration with Statistical Analysis

The visualization functions in rliable are designed to integrate seamlessly with the statistical analysis functions:

```mermaid
flowchart LR
    subgraph "Statistical Analysis"
        bootstrap["StratifiedBootstrap()"]
        metrics["Aggregate Metrics\n(IQM, Mean, Median, etc.)"]
        intervals["get_interval_estimates()"]
        profiles["create_performance_profile()"]
        probCalc["probability_of_improvement()"]
    end

    subgraph "Visualization"
        perfProf["plot_performance_profiles()"]
        intEst["plot_interval_estimates()"]
        sampEff["plot_sample_efficiency_curve()"]
        probImp["plot_probability_of_improvement()"]
    end

    bootstrap --> intervals
    metrics --> intervals
    intervals --> intEst
    intervals --> sampEff
    profiles --> perfProf
    probCalc --> probImp
```

This integration ensures that the statistical rigor from the analysis flows through to the visualizations, making it easier to communicate results accurately.

Sources: [rliable/plot_utils.py:14-503]()

## Best Practices

When creating visualizations with rliable, consider these best practices:

1. **Include confidence intervals** whenever possible to communicate uncertainty.

2. **Use consistent color schemes** across related visualizations for better comparison.

3. **Normalize scores appropriately** before creating performance profiles.

4. **Label axes clearly** with units and what the metrics represent.

5. **Consider non-linear scaling** for performance profiles when data points are concentrated in certain regions.

6. **Save high-resolution figures** for publications (use `plt.savefig()` with appropriate DPI).

7. **Provide legends** for clarity when comparing multiple algorithms.

8. **Use appropriate metrics** for your specific evaluation context.

Sources: [rliable/plot_utils.py:14-503]()

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Empty or missing confidence intervals | Ensure your bootstrap sample size is sufficient |
| Overlapping labels in plots | Adjust figure size or font sizes |
| Too many tick marks | Use custom `xticks`/`yticks` or `max_ticks` parameter |
| Poor visibility of closely matched algorithms | Consider using non-linear scaling for performance profiles |
| Legend obscuring plot data | Adjust legend position with matplotlib's `ax.legend(loc='...')` |
| Poor resolution for publication | Increase DPI when saving figures |

Sources: [rliable/plot_utils.py:14-503]()

## Conclusion

The rliable visualization system provides specialized tools for creating statistically rigorous visualizations of reinforcement learning algorithm performance. By leveraging these visualization functions, researchers can effectively communicate algorithm comparisons while appropriately representing uncertainty.

For detailed information about the underlying statistical methods used in rliable, see the [Core Concepts](#3) section of this wiki.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides comprehensive guidelines for contributing to the rliable project. The rliable library welcomes contributions from developers, researchers, and users who are interested in improving the tools for reliable evaluation of reinforcement learning and machine learning benchmarks.

## Overview of Contributing to rliable

rliable is an open-source project licensed under the Apache License 2.0. Contributions can come in many forms, including bug reports, feature requests, documentation improvements, and code contributions.

```mermaid
flowchart TD
    subgraph "Contribution Types"
        A["Bug Reports"] 
        B["Feature Requests"]
        C["Code Contributions"]
        D["Documentation Improvements"]
    end

    subgraph "Contribution Process"
        E["Fork Repository"]
        F["Make Changes"]
        G["Submit Pull Request"]
        H["Code Review"]
        I["CLA Signing"]
        J["Merge"]
    end

    A & B & C & D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

Sources: [CONTRIBUTING.md:1-14]()

## Issue Reporting

Before submitting code contributions, you may want to report issues or propose new features through GitHub issues.

### Guidelines for Issue Reporting

When reporting issues in the rliable repository, please:

1. Tag your issue with the appropriate label:
   - `bug` for reporting functionality problems
   - `feature request` for suggesting new capabilities
   - `question` for general inquiries

2. Include version information by running `pip list | grep rliable`

3. Provide the complete command line you ran and the resulting log output

4. Describe the expected behavior and how it differs from what you observed

This information helps maintainers quickly understand and address your concerns.

Sources: [CONTRIBUTING.md:3-9]()

## Development Workflow

The following diagram illustrates the typical workflow for contributing code to rliable:

```mermaid
sequenceDiagram
    participant C as Contributor
    participant F as Forked Repo
    participant O as Original Repo
    
    C->>O: Fork repository
    O->>F: Create fork
    C->>F: Clone locally
    Note over C: Set up development environment
    C->>F: Make changes
    Note over C: Run tests
    C->>F: Commit changes
    C->>F: Push to fork
    C->>O: Create pull request
    Note over O: Code review
    Note over C: Sign CLA if not already done
    Note over C,O: Address review feedback
    O->>O: Merge contribution
```

Sources: [CONTRIBUTING.md:11-14](), [CONTRIBUTING.md:28-33]()

## Setting Up Development Environment

To contribute code to rliable, you need to set up your development environment:

1. Fork the repository on GitHub
2. Clone your fork locally
3. Install development dependencies
4. Make your changes
5. Run tests to ensure your changes don't break existing functionality
6. Commit and push your changes to your fork
7. Submit a pull request

When working with the code, it's helpful to understand the project structure and how different components relate to each other.

## Contributor License Agreement

All contributions to rliable must be accompanied by a Contributor License Agreement (CLA). This gives Google permission to use and redistribute your contributions as part of the project while you retain the copyright to your contribution.

To sign the CLA:

1. Go to https://cla.developers.google.com/
2. Sign in with your GitHub account
3. Follow the instructions to sign the CLA

You generally only need to submit a CLA once, so if you've already submitted one (even for a different Google project), you likely don't need to do it again.

Sources: [CONTRIBUTING.md:16-26]()

## Code Review Process

All submissions to rliable require code review, including submissions by project members. Code reviews are conducted through GitHub pull requests.

The review process typically includes:

1. Technical review of the code
2. Verification of test coverage
3. Documentation review
4. Consistency with project style and standards

```mermaid
flowchart LR
    A["Submit PR"] --> B["Initial Review"]
    B --> C{"Changes Needed?"}
    C -->|Yes| D["Implement Feedback"]
    D --> B
    C -->|No| E["CLA Check"]
    E --> F{"CLA Signed?"}
    F -->|No| G["Sign CLA"]
    G --> F
    F -->|Yes| H["Merge PR"]
```

Sources: [CONTRIBUTING.md:28-33]()

## Project Components and Contribution Areas

When contributing to rliable, it's helpful to understand how different components relate to potential contribution areas:

```mermaid
flowchart TD
    subgraph "rliable Components"
        A["library module"] --- A1["Bootstrap Methods"]
        A --- A2["Interval Estimates"]
        A --- A3["Performance Profiles"]
        
        B["metrics module"] --- B1["Aggregate Metrics"]
        B --- B2["Probability Functions"]
        
        C["plot_utils module"] --- C1["Visualization Functions"]
        C --- C2["Plot Decorations"]
    end
    
    subgraph "Contribution Areas"
        D["Statistical Improvements"]
        E["New Metrics"]
        F["Visualization Enhancements"]
        G["Performance Optimizations"]
        H["Documentation"]
        I["Bug Fixes"]
    end
    
    D --> A
    E --> B
    F --> C
    G --> A & B & C
    H --> A & B & C
    I --> A & B & C
```

This diagram maps the core components of rliable to potential areas for contribution, helping you identify where your contributions might best fit.

## Best Practices for Contributions

To ensure your contributions are accepted smoothly:

1. **Follow the existing code style** - Maintain consistency with the current codebase

2. **Add tests** - Include tests for new functionality or to verify bug fixes

3. **Update documentation** - Add or modify documentation to reflect your changes

4. **Keep pull requests focused** - Address one issue or feature per pull request

5. **Be responsive to feedback** - Address review comments promptly

6. **Verify compatibility** - Ensure your changes work across supported environments

## License Considerations

rliable is licensed under the Apache License 2.0. When you contribute to the project:

- You must include the appropriate license headers in new files
- Your contributions will be released under the same license
- You retain copyright to your contributions, but grant the necessary rights for the project to use and distribute your code

Sources: [LICENSE:1-201]()

## Getting Help

If you have questions about contributing to rliable that aren't answered here, you can:

1. Open an issue with the `question` tag
2. Check existing issues and pull requests for similar questions
3. Review the documentation for relevant information

Your contributions help make rliable more robust, reliable, and useful for the reinforcement learning research community!