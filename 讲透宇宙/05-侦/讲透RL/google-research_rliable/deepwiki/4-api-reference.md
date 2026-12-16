<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rliable · page 4 API Reference · fetched 2026-11-13 -->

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

