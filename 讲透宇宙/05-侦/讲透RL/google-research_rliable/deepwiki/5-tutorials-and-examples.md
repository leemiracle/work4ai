<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rliable · page 5 Tutorials and Examples · fetched 2026-11-13 -->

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

