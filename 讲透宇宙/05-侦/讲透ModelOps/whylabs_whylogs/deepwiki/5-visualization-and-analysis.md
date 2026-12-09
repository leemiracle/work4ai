<!-- source: DeepWiki mcp.deepwiki.com · repo whylabs/whylogs · page 5 Visualization and Analysis · fetched 2026-11-28 -->

# Visualization and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/core/constraints/__init__.py](python/tests/core/constraints/__init__.py)
- [python/tests/viz/test_profile_visualizer.py](python/tests/viz/test_profile_visualizer.py)
- [python/tests/viz/utils/__init__.py](python/tests/viz/utils/__init__.py)
- [python/tests/viz/utils/test_descriptive_stats.py](python/tests/viz/utils/test_descriptive_stats.py)
- [python/tests/viz/utils/test_profile_viz_calculations.py](python/tests/viz/utils/test_profile_viz_calculations.py)
- [python/tests/viz/utils/test_quantile_stats.py](python/tests/viz/utils/test_quantile_stats.py)
- [python/whylogs/viz/utils/__init__.py](python/whylogs/viz/utils/__init__.py)
- [python/whylogs/viz/utils/descriptive_stats.py](python/whylogs/viz/utils/descriptive_stats.py)
- [python/whylogs/viz/utils/profile_viz_calculations.py](python/whylogs/viz/utils/profile_viz_calculations.py)
- [python/whylogs/viz/utils/quantile_stats.py](python/whylogs/viz/utils/quantile_stats.py)

</details>



This document describes the visualization and analysis capabilities of whylogs, which allow users to explore, understand, and extract insights from generated dataset profiles. It covers both single-profile visualization and comparative analysis between profiles, with a focus on drift detection and feature-level statistical analysis.

For information about integrating whylogs with external visualization tools, see [Integrations](#6).

## Overview

The whylogs visualization system enables users to generate interactive HTML visualizations from `DatasetProfileView` objects. These visualizations help data scientists and ML engineers understand their data distributions, detect drift between datasets, and identify potential issues.

```mermaid
flowchart TD
    A["DatasetProfileView"] --> B["NotebookProfileVisualizer"]
    B --> C["HTML Visualizations"]
    
    subgraph "Core Components"
        A
    end
    
    subgraph "Visualization System"
        B
        D["Visualization Calculations"]
        E["Statistical Utilities"]
        B --> D
        D --> E
    end
    
    subgraph "Output Types"
        C
        F["Feature Statistics"]
        G["Distribution Charts"]
        H["Histograms"]
        I["Drift Reports"]
        J["Constraints Reports"]
        
        C --> F
        C --> G
        C --> H
        C --> I
        C --> J
    end
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py](), [python/tests/viz/test_profile_visualizer.py]()

## Visualization Components

The whylogs visualization system consists of several core components that work together to transform profile data into meaningful visualizations:

```mermaid
classDiagram
    class NotebookProfileVisualizer {
        +set_profiles()
        +feature_statistics()
        +double_histogram()
        +distribution_chart()
        +difference_distribution_chart()
        +profile_summary()
        +summary_drift_report()
        +constraints_report()
        +write()
    }
    
    class DatasetProfileView {
        +get_columns()
    }
    
    class ColumnProfileView {
        +get_metric()
    }
    
    class FeatureStats {
        +total_count
        +missing
        +distinct
        +min
        +max
        +range
        +quantile_statistics
        +descriptive_statistics
    }
    
    class DescriptiveStatistics {
        +stddev
        +coefficient_of_variation
        +sum
        +variance
        +mean
    }
    
    class QuantileStats {
        +iqr
        +q1
        +q3
        +ninety_fifth_percentile
        +fifth_percentile
        +median
    }
    
    NotebookProfileVisualizer --> DatasetProfileView: uses
    DatasetProfileView --> ColumnProfileView: contains
    ColumnProfileView --> FeatureStats: generates
    FeatureStats --> DescriptiveStatistics: contains
    FeatureStats --> QuantileStats: contains
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:34-43](), [python/whylogs/viz/utils/descriptive_stats.py:9-18](), [python/whylogs/viz/utils/quantile_stats.py:17-25]()

### Key Statistics Types

whylogs calculates and visualizes several types of statistics:

| Statistic Type | Description | Contained In |
|----------------|-------------|--------------|
| Descriptive Statistics | Basic statistical measures including mean, variance, standard deviation | `DescriptiveStatistics` |
| Quantile Statistics | Percentile-based measures including median, quartiles, IQR | `QuantileStats` |
| Cardinality Metrics | Distinct value counts and ratios | Feature Statistics |
| Distribution Metrics | Min, max, range values from distributions | Feature Statistics |
| Count Metrics | Total counts, null/missing values | Feature Statistics |

Sources: [python/whylogs/viz/utils/descriptive_stats.py](), [python/whylogs/viz/utils/quantile_stats.py]()

## Using the NotebookProfileVisualizer

The primary interface for creating visualizations is the `NotebookProfileVisualizer` class. The typical workflow is:

```mermaid
sequenceDiagram
    participant User
    participant Profiles as "DatasetProfileView(s)"
    participant Visualizer as "NotebookProfileVisualizer"
    participant HTML as "HTML Visualization"
    
    User->>Profiles: Generate profile(s)
    User->>Visualizer: Create visualizer
    User->>Visualizer: set_profiles(target_profile_view, reference_profile_view)
    Note over Visualizer: Reference profile is optional
    
    alt Single Profile Visualization
        User->>Visualizer: profile_summary()
        User->>Visualizer: feature_statistics(feature_name)
        User->>Visualizer: distribution_chart(feature_name)
        User->>Visualizer: double_histogram(feature_name)
    else Two Profile Comparison
        User->>Visualizer: summary_drift_report()
        User->>Visualizer: difference_distribution_chart(feature_name)
    end
    
    User->>Visualizer: write(rendered_html, html_file_name)
    Visualizer->>HTML: Write HTML file
    User->>HTML: View in browser
```

Sources: [python/tests/viz/test_profile_visualizer.py:17-28](), [python/tests/viz/test_profile_visualizer.py:30-52]()

## Feature Statistics Visualization

The `feature_statistics()` method provides a detailed view of statistics for a specific feature:

```mermaid
flowchart TD
    A["feature_statistics(feature_name, profile)"] --> B["add_feature_statistics()"]
    B --> C["_get_count_metrics_from_column_view()"]
    B --> D["_get_cardinality_metrics_from_column_view()"]
    B --> E["get_distribution_metrics()"]
    B --> F["_calculate_quantile_statistics()"]
    B --> G["_calculate_descriptive_statistics()"]
    
    C --> H["Count Statistics"]
    D --> I["Cardinality Statistics"]
    E --> J["Min, Max, Range"]
    F --> K["Quantile Statistics"]
    G --> L["Descriptive Statistics"]
    
    H --> M["FeatureStats"]
    I --> M
    J --> M
    K --> M
    L --> M
    
    M --> N["HTML Visualization"]
```

The Feature Statistics visualization shows:
- Basic counts (total, missing values)
- Cardinality (distinct values percentage)
- Range information (min, max, range)
- Quantile statistics (median, quartiles, percentiles)
- Descriptive statistics (mean, standard deviation, variance)

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:57-87](), [python/tests/viz/test_profile_visualizer.py:17-28]()

## Histogram and Distribution Visualization

whylogs provides several methods for visualizing distributions:

1. **double_histogram()** - For numerical features, shows the distribution as a histogram
2. **distribution_chart()** - For categorical features, shows frequency of each value
3. **difference_distribution_chart()** - Shows the difference between two distributions

The histogram generation process:

```mermaid
flowchart TD
    A["double_histogram(feature_name)"] --> B["target_column_view.get_metric('distribution')"]
    A --> C["reference_column_view.get_metric('distribution')"]
    
    B --> D["histogram_from_view()"]
    C --> E["histogram_from_view()"]
    
    D --> F["_calculate_bins()"]
    E --> F
    
    F --> G["Generate histogram visualization"]
    
    H["distribution_chart(feature_name)"] --> I["column_view.get_metric('frequent_items')"]
    I --> J["frequent_items_from_view()"]
    J --> K["Generate distribution chart"]
```

Sources: [python/tests/viz/test_profile_visualizer.py:30-92](), [python/whylogs/viz/utils/profile_viz_calculations.py:214-238]()

## Profile Summary and Drift Analysis

### Profile Summary

The `profile_summary()` method generates an overview of the entire profile, showing statistics for all columns:

```mermaid
flowchart TD
    A["profile_summary()"] --> B["generate_profile_summary()"]
    B --> C["add_overall_statistics()"]
    C --> D["OverallStats (observations, missing)"]
    
    B --> E["For each column"]
    E --> F["add_feature_statistics()"]
    E --> G["histogram_from_view() or frequent_items_from_view()"]
    
    F --> H["ColumnSummary"]
    G --> H
    D --> I["DatasetSummary"]
    H --> I
    
    I --> J["JSON"]
    J --> K["HTML Visualization"]
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:109-150](), [python/tests/viz/test_profile_visualizer.py:95-105]()

### Drift Analysis

The `summary_drift_report()` method enables comparison between two profiles to detect data drift:

```mermaid
flowchart TD
    A["summary_drift_report()"] --> B["generate_summaries_with_drift_score()"]
    B --> C["add_overall_statistics()"]
    B --> D["calculate_drift_scores()"]
    
    C --> E["OverallStats"]
    D --> F["Drift Values"]
    
    B --> G["For each column"]
    G --> H["add_feature_statistics()"]
    G --> I["Calculate histograms/distributions"]
    G --> J["Add drift information"]
    
    H --> K["Target ColumnSummary"]
    I --> K
    H --> L["Reference ColumnSummary"]
    I --> L
    J --> L
    
    E --> M["Target DatasetSummary"]
    K --> M
    E --> N["Reference DatasetSummary"]
    L --> N
    F --> N
    
    M --> O["JSON"]
    N --> O
    O --> P["HTML Visualization"]
```

Sources: [python/whylogs/viz/utils/profile_viz_calculations.py:159-245](), [python/tests/viz/test_profile_visualizer.py:116-134]()

## Constraints Visualization

The `constraints_report()` method visualizes constraint violations from a `Constraints` object:

```mermaid
flowchart TD
    A["constraints_report(constraints)"] --> B["Evaluate constraints"]
    B --> C["Generate visualization"]
    C --> D["HTML Visualization"]
```

This visualization shows which constraints are passing or failing based on the profile data.

Sources: [python/tests/viz/test_profile_visualizer.py:137-148]()

## Utility Calculations

The visualization system relies on several utility functions to calculate statistics and prepare data for visualization:

### Descriptive Statistics Calculation

```mermaid
flowchart TD
    A["_calculate_descriptive_statistics()"] --> B["_get_dist_metrics_from_column_view()"]
    A --> C["_get_count_metrics_from_column_view()"]
    
    B --> D["Extract stddev, mean, variance"]
    C --> E["Extract counts"]
    
    D --> F["Calculate coefficient of variation"]
    D --> G["Calculate sum"]
    
    F --> H["DescriptiveStatistics"]
    G --> H
    D --> H
```

Sources: [python/whylogs/viz/utils/descriptive_stats.py:44-70]()

### Quantile Statistics Calculation

```mermaid
flowchart TD
    A["_calculate_quantile_statistics()"] --> B["column_view.get_metric('distribution')"]
    B --> C["distribution_metric.kll.value.get_quantiles()"]
    C --> D["Calculate IQR"]
    C --> E["Extract quantiles"]
    D --> F["QuantileStats"]
    E --> F
```

Sources: [python/whylogs/viz/utils/quantile_stats.py:26-46]()

## Integration with Jupyter Notebooks

The `NotebookProfileVisualizer` is specifically designed to work well in Jupyter notebook environments, making it easy to explore data and profiles interactively. The HTML visualizations can be rendered directly in notebook cells or saved to external files for sharing.

Sources: [python/tests/viz/test_profile_visualizer.py]()

---

