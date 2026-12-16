<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rliable · page 1 Overview · fetched 2026-11-24 -->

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

