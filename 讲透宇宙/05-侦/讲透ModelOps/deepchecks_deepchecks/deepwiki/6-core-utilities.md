<!-- source: DeepWiki mcp.deepwiki.com · repo deepchecks/deepchecks · page 6 Core Utilities · fetched 2026-11-28 -->

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/tabular/checks/model_evaluation/train_test_prediction_drift.py](deepchecks/tabular/checks/model_evaluation/train_test_prediction_drift.py)
- [deepchecks/tabular/checks/train_test_validation/train_test_feature_drift.py](deepchecks/tabular/checks/train_test_validation/train_test_feature_drift.py)
- [deepchecks/tabular/checks/train_test_validation/train_test_label_drift.py](deepchecks/tabular/checks/train_test_validation/train_test_label_drift.py)
- [deepchecks/utils/distribution/drift.py](deepchecks/utils/distribution/drift.py)
- [deepchecks/utils/distribution/plot.py](deepchecks/utils/distribution/plot.py)
- [deepchecks/utils/metrics.py](deepchecks/utils/metrics.py)
- [deepchecks/vision/checks/model_evaluation/train_test_prediction_drift.py](deepchecks/vision/checks/model_evaluation/train_test_prediction_drift.py)
- [deepchecks/vision/checks/train_test_validation/image_property_drift.py](deepchecks/vision/checks/train_test_validation/image_property_drift.py)
- [deepchecks/vision/checks/train_test_validation/train_test_label_drift.py](deepchecks/vision/checks/train_test_validation/train_test_label_drift.py)
- [tests/utils/drift_test.py](tests/utils/drift_test.py)
- [tests/vision/checks/train_test_validation/image_property_drift_test.py](tests/vision/checks/train_test_validation/image_property_drift_test.py)

</details>



The Core Utilities module provides essential functions and tools used across all Deepchecks modules. These utilities support critical operations like distribution drift detection, statistical measurements, metric calculations, and visualization capabilities. This page documents the key utilities that form the foundation of Deepchecks' validation functionality.

## Overview

Deepchecks' core utilities provide consistent implementations of statistical measures and algorithms used throughout the library. These utilities are particularly focused on:

1. **Drift Detection** - Tools for measuring and visualizing distribution differences
2. **Metric Utilities** - Functions for working with and processing performance metrics

These utilities are designed to be module-agnostic and can be used with tabular, vision, or NLP data.

Sources: [deepchecks/utils/distribution/drift.py:11-32](), [deepchecks/utils/metrics.py:11-18]()

## Drift Detection Framework

Drift detection is a fundamental capability in Deepchecks used to identify distribution shifts between datasets. The drift detection framework provides methods for both categorical and numerical data types.

```mermaid
flowchart TB
    subgraph "Drift Detection Framework"
        A["calc_drift_and_plot()"] --> B["Drift Calculation"]
        A --> C["Visualization"]
        A --> D["Condition Creation"]
        
        B --> E["Categorical Methods"]
        B --> F["Numerical Methods"]
        
        E --> G["Cramer's V"]
        E --> H["PSI"]
        
        F --> I["Earth Mover's Distance"]
        F --> J["Kolmogorov-Smirnov"]
        
        C --> K["Distribution Plot"]
        C --> L["Traffic Light Bar"]
        
        D --> M["drift_condition()"]
    end
```

The framework handles all aspects of drift detection from calculation to visualization and condition checking.

Sources: [deepchecks/utils/distribution/drift.py:34-37](), [deepchecks/utils/distribution/drift.py:373-556]()

### Categorical Drift Methods

For categorical data, Deepchecks implements two primary methods:

1. **Cramer's V** - A measure of association based on the chi-squared statistic, normalized to [0,1] range
   - Values closer to 1 indicate stronger differences between distributions
   - Supports class balancing for highly imbalanced categories
   - Includes bias correction for more accurate results

2. **Population Stability Index (PSI)** - A measure of distribution differences commonly used in risk management
   - Higher values indicate greater drift
   - Applies minimum percentage thresholds to avoid divergence

Both methods include preprocessing to handle rare categories by binning them into an "Other" category if they fall below the minimum size ratio.

```mermaid
flowchart LR
    subgraph "Categorical Drift Methods"
        A["Input Distributions"] --> B["Preprocess Categories"]
        B --> C{"Method?"}
        C --> |"Cramer's V"| D["cramers_v()"]
        C --> |"PSI"| E["psi()"]
        
        D --> F["Chi-Square Test"]
        F --> G["Bias Correction"]
        G --> H["Normalized Score"]
        
        E --> I["Calculate Category Percentages"]
        I --> J["Apply Min Percentage"]
        J --> K["Sum of Weighted Log Ratios"]
        
        H --> L["Drift Score"]
        K --> L
    end
```

The categorical drift functions handle the preprocessing of categorical data and calculate appropriate drift scores based on the selected method.

Sources: [deepchecks/utils/distribution/drift.py:98-241]()

### Numerical Drift Methods

For numerical data, Deepchecks implements two primary methods:

1. **Earth Mover's Distance (EMD)** - Also known as Wasserstein distance, measures the minimum "cost" to transform one distribution into another
   - Normalized to [0,1] range for easier interpretation
   - Supports margin filtering to reduce the impact of outliers

2. **Kolmogorov-Smirnov (KS)** - Measures the maximum absolute difference between the cumulative distribution functions
   - Also normalized to [0,1] range
   - More sensitive to differences in the shape of distributions

```mermaid
flowchart LR
    subgraph "Numerical Drift Methods"
        A["Input Distributions"] --> B{"Method?"}
        
        B --> |"EMD"| C["earth_movers_distance()"]
        B --> |"KS"| D["kolmogorov_smirnov()"]
        
        C --> E["Apply Margin Filter"]
        E --> F["Scale Values"]
        F --> G["Calculate Wasserstein Distance"]
        
        D --> H["Sort Values"]
        H --> I["Calculate CDFs"]
        I --> J["Find Maximum Difference"]
        
        G --> K["Drift Score"]
        J --> K
    end
```

Both numerical methods provide standardized drift scores that can be used to detect and quantify distribution shifts.

Sources: [deepchecks/utils/distribution/drift.py:244-369]()

### Drift Calculation and Visualization

The `calc_drift_and_plot()` function serves as the main entry point for drift detection and visualization. It:

1. Takes train and test columns as input
2. Determines the appropriate drift method based on the column type
3. Calculates drift scores
4. Generates visualizations including a traffic light bar and distribution comparison

```mermaid
sequenceDiagram
    participant C as "Check"
    participant D as "calc_drift_and_plot()"
    participant M as "Drift Methods"
    participant V as "Visualization"
    
    C->>D: train_column, test_column, column_type
    
    alt column_type == 'categorical'
        D->>M: cramers_v() or psi()
    else column_type == 'numerical'
        D->>M: earth_movers_distance() or kolmogorov_smirnov()
    end
    
    M->>D: drift_score
    
    D->>V: drift_score_bar_traces()
    D->>V: feature_distribution_traces()
    
    V->>D: bar_traces, dist_traces
    D->>C: drift_score, method_name, figure
```

This function is used by various checks across all Deepchecks modules, providing a consistent approach to drift detection.

Sources: [deepchecks/utils/distribution/drift.py:373-556](), [deepchecks/utils/distribution/plot.py:62-123]()

### Drift Condition Creation

Deepchecks provides a utility for creating drift conditions that can be used in checks:

```python
drift_condition(max_allowed_categorical_score, max_allowed_numeric_score, subject_single, subject_multi)
```

This function returns a condition function that checks if drift scores are below specified thresholds.

The condition evaluates:
1. Whether categorical drift scores exceed `max_allowed_categorical_score`
2. Whether numerical drift scores exceed `max_allowed_numeric_score`
3. How many properties/features exceed these thresholds

The returned condition is used in checks like `ImagePropertyDrift`, `FeatureDrift`, etc.

Sources: [deepchecks/utils/distribution/drift.py:587-641](), [deepchecks/vision/checks/train_test_validation/image_property_drift.py:235-258]()

## Metric Utilities

Deepchecks includes several utility functions for working with metrics across different modules:

```mermaid
flowchart LR
    subgraph "Metric Utilities"
        A["get_gain()"] --> B["Calculate Relative Improvement"]
        
        C["get_scorer_name()"] --> D["Extract Readable Name"]
        
        E["averaging_mechanism()"] --> F{"Averaging Method?"}
        F --> |"binary"| G["Score for Positive Class"]
        F --> |"per_class"| H["Array of Class Scores"]
        F --> |"macro"| I["Mean of Class Scores"]
        F --> |"weighted"| J["Weighted Mean by Class Frequency"]
        
        K["is_label_none()"] --> L["Check if Label is NA/None"]
    end
```

### Key Metric Functions

1. **`get_gain(base_score, score, perfect_score, max_gain)`**
   - Calculates the relative improvement of a score compared to a baseline
   - Normalized to a range determined by `max_gain`

2. **`get_scorer_name(scorer)`**
   - Extracts a readable name from a scorer object
   - Handles different types of scorers (string, function, `_BaseScorer`)

3. **`averaging_mechanism(averaging_method, scores_per_class, weights)`**
   - Applies different averaging methods to class scores
   - Supports 'binary', 'per_class', 'macro', and 'weighted' methods

4. **`is_label_none(label)`**
   - Utility to check if a label is None/NA
   - Handles both scalar and array inputs

Sources: [deepchecks/utils/metrics.py:23-96]()

## Integration with Checks

The core utilities are used extensively throughout Deepchecks' checks across all modules. Here's how these utilities are integrated:

```mermaid
flowchart TD
    subgraph "Core Utilities"
        A["Drift Detection Utilities"]
        B["Metric Utilities"]
    end
    
    subgraph "Checks"
        C["Tabular Checks"]
        D["Vision Checks"]
        E["NLP Checks"]
    end
    
    A --> |"calc_drift_and_plot()"| C1["FeatureDrift"]
    A --> |"calc_drift_and_plot()"| C2["LabelDrift"]
    A --> |"calc_drift_and_plot()"| C3["PredictionDrift"]
    
    A --> |"calc_drift_and_plot()"| D1["ImagePropertyDrift"]
    A --> |"calc_drift_and_plot()"| D2["LabelDrift"]
    A --> |"calc_drift_and_plot()"| D3["PredictionDrift"]
    
    A --> |"calc_drift_and_plot()"| E1["TextPropertyDrift"]
    A --> |"calc_drift_and_plot()"| E2["LabelDrift"]
    A --> |"calc_drift_and_plot()"| E3["PredictionDrift"]
    
    B --> |"averaging_mechanism()"| C4["ModelPerformance"]
    B --> |"averaging_mechanism()"| D4["ModelPerformance"]
    B --> |"averaging_mechanism()"| E4["ModelPerformance"]
    
    C --> C1 & C2 & C3 & C4
    D --> D1 & D2 & D3 & D4
    E --> E1 & E2 & E3 & E4
```

This integration ensures consistent calculation and representation of drift and metrics across all Deepchecks modules.

Sources: [deepchecks/vision/checks/train_test_validation/image_property_drift.py:172-188](), [deepchecks/tabular/checks/train_test_validation/train_test_feature_drift.py:1-35](), [deepchecks/tabular/checks/train_test_validation/train_test_label_drift.py:1-30](), [deepchecks/tabular/checks/model_evaluation/train_test_prediction_drift.py:1-31]()

## Summary

The Core Utilities module provides essential functionality used across all Deepchecks modules. The drift detection utilities offer a comprehensive framework for identifying and quantifying distribution shifts between datasets, while the metric utilities provide tools for working with model performance metrics.

These utilities are designed to be:
- **Consistent** - Providing standardized implementations across modules
- **Flexible** - Supporting different data types and use cases
- **Extensible** - Easily integrated into new checks and modules

For more information about how these utilities are used in specific modules, see:
- [Tabular Module](#3)
- [Vision Module](#4)
- [NLP Module](#5)

---

