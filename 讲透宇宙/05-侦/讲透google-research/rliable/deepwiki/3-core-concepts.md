<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rliable · page 3 Core Concepts · fetched 2026-11-24 -->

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

