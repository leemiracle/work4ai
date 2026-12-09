<!-- source: DeepWiki mcp.deepwiki.com · repo dssg/aequitas · page 9 Examples and Tutorials · fetched 2026-11-28 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples/compas_demo.ipynb](docs/source/examples/compas_demo.ipynb)
- [src/aequitas/plotting.py](src/aequitas/plotting.py)
- [src/aequitas/squarify_flipped.py](src/aequitas/squarify_flipped.py)

</details>



This page provides hands-on examples and step-by-step tutorials for using aequitas to conduct bias audits. The content demonstrates practical applications through real-world case studies and common use patterns, showing how to apply the core Group→Bias→Fairness pipeline to actual datasets.

For information about the theoretical foundations of bias metrics, see [Core Bias Detection System](#2). For detailed API reference, see [Python API](#3.1).

## Overview

The examples in this section follow a consistent three-step workflow using aequitas' core classes:

```mermaid
flowchart TD
    A["Raw Data\n(CSV/DataFrame)"] --> B["Group()\nCalculate group metrics"]
    B --> C["Bias()\nCompute disparities"]
    C --> D["Fairness()\nEvaluate fairness"]
    D --> E["Plot()\nVisualize results"]
    
    B --> F["Group metrics:\npprev, ppr, fdr, for, fpr, fnr"]
    C --> G["Disparity ratios:\nCompare groups"]
    D --> H["Parity determinations:\nPass/Fail assessments"]
    E --> I["Charts:\nBar plots, treemaps, summaries"]
```

## The COMPAS Case Study

The most comprehensive example in aequitas is the analysis of the COMPAS (Correctional Offender Management Profiling for Alternative Sanctions) dataset, which demonstrates bias detection in criminal risk assessment algorithms.

### Dataset Structure

The COMPAS dataset contains the following required columns for aequitas analysis:

| Column | Description | Example Values |
|--------|-------------|----------------|
| `entity_id` | Unique identifier | 1, 3, 4, 5, 6 |
| `score` | Prediction (0=low risk, 1=high/medium risk) | 0.0, 1.0 |
| `label_value` | Ground truth (0=no recidivism, 1=recidivism) | 0, 1 |
| `race` | Protected attribute | "African-American", "Caucasian", "Hispanic" |
| `sex` | Protected attribute | "Male", "Female" |
| `age_cat` | Protected attribute | "Less than 25", "25 - 45", "Greater than 45" |

### Complete Analysis Workflow

```python
# Step 1: Load and explore data
df = pd.read_csv("compas_for_aequitas.csv")

# Step 2: Generate group metrics
from aequitas.group import Group
g = Group()
xtab, _ = g.get_crosstabs(df)

# Step 3: Calculate bias disparities  
from aequitas.bias import Bias
b = Bias()
bdf = b.get_disparity_predefined_groups(xtab, 
    original_df=df, 
    ref_groups_dict={'race':'Caucasian', 'sex': 'Male', 'age_cat': 'Greater than 45'})

# Step 4: Determine fairness
from aequitas.fairness import Fairness
f = Fairness()
fdf = f.get_group_value_fairness(bdf)

# Step 5: Visualize results
from aequitas.plotting import Plot
p = Plot()
```

Sources: [docs/source/examples/compas_demo.ipynb:40-60](), [docs/source/examples/compas_demo.ipynb:415-425]()

## Step-by-Step Tutorial Patterns

### Pattern 1: Basic Bias Audit

```mermaid
flowchart LR
    A["DataFrame with\nscore, label_value,\nattribute columns"] --> B["Group.get_crosstabs()"]
    B --> C["Bias.get_disparity_predefined_groups()"]
    C --> D["Fairness.get_group_value_fairness()"]
    D --> E["Plot visualization methods"]
    
    B --> F["xtab: Cross-tabulation\nwith group metrics"]
    C --> G["bdf: Disparity ratios\nand reference groups"]
    D --> H["fdf: Fairness\ndeterminations"]
```

This pattern covers the most common use case where you have predictions, labels, and protected attributes.

### Pattern 2: Multi-Model Comparison

For comparing multiple models across the same bias metrics:

```python
# Assuming multiple models with different model_id values
models_to_compare = ['model_1', 'model_2', 'model_3']

# Use multimodel plotting methods
p.multimodel_plot_group_metric(group_table=xtab, 
                              group_metric='fpr', 
                              selected_models=models_to_compare)

p.multimodel_plot_fairness_disparity(fairness_table=fdf,
                                    group_metric='fpr',
                                    attribute_name='race',
                                    selected_models=models_to_compare)
```

### Pattern 3: Custom Reference Groups

```python
# Define custom reference groups for each attribute
custom_refs = {
    'race': 'Caucasian',
    'sex': 'Male', 
    'age_cat': 'Greater than 45'
}

bdf = b.get_disparity_predefined_groups(xtab, 
                                       original_df=df,
                                       ref_groups_dict=custom_refs)
```

Sources: [src/aequitas/plotting.py:309-398](), [docs/source/examples/compas_demo.ipynb:415-450]()

## Visualization Examples

### Core Plotting Classes and Methods

```mermaid
classDiagram
    class Plot {
        +default_absolute_metrics
        +default_disparities
        +plot_group_metric()
        +plot_fairness_group()
        +plot_disparity()
        +multimodel_plot_group_metric()
        +multimodel_plot_fairness_group()
        +multimodel_plot_disparity()
    }
    
    class VisualizationTypes {
        +Bar Charts: "Group metrics across attributes"
        +Treemaps: "Disparity comparisons"
        +Summary Charts: "Overall fairness status"
        +Multi-model: "Model comparison views"
    }
    
    Plot --> VisualizationTypes
```

### Available Visualization Methods

| Method | Purpose | Input Table | Output |
|--------|---------|-------------|--------|
| `plot_group_metric()` | Single metric across groups | Group table | Horizontal bar chart |
| `plot_fairness_group()` | Metric colored by parity status | Fairness table | Colored bar chart |
| `plot_disparity()` | Disparity treemap | Bias table | Treemap visualization |
| `multimodel_plot_*()` | Compare multiple models | Any table | Multi-subplot figure |

### Treemap Visualization Architecture

```mermaid
flowchart TD
    A["squarify_flipped.py"] --> B["normalize_sizes()"]
    A --> C["squarify()"]
    A --> D["squarify_plot_rects()"]
    
    B --> E["Normalize values to\ntreemap dimensions"]
    C --> F["Calculate rectangle\npositions and sizes"]
    D --> G["Render matplotlib\ntreemap with labels"]
    
    H["Plot.plot_disparity()"] --> A
    H --> I["Color mapping by\nfairness determination"]
    H --> J["Statistical significance\nasterisk annotations"]
```

Sources: [src/aequitas/plotting.py:605-641](), [src/aequitas/squarify_flipped.py:184-220](), [src/aequitas/squarify_flipped.py:259-363]()

## Common Use Case Patterns

### Data Preparation Requirements

Before using aequitas, ensure your data includes:

1. **Entity identifier**: Unique ID for each observation
2. **Prediction score**: Binary or continuous model output  
3. **Ground truth label**: Actual outcome (binary)
4. **Protected attributes**: One or more demographic/sensitive attributes

### Metric Selection Guidelines

| Metric Type | When to Use | Key Methods |
|-------------|-------------|-------------|
| **Statistical Parity** (`ppr`) | Equal positive prediction rates | Most common starting point |
| **Equalized Odds** (`fpr`, `fnr`) | Equal error rates across groups | Criminal justice applications |
| **Predictive Parity** (`precision`, `fdr`) | Equal precision across groups | Resource allocation scenarios |
| **Impact Parity** (`pprev`) | Equal base rates | Population-level fairness |

### Reference Group Selection Strategies

```python
# Strategy 1: Largest group
ref_groups = b.get_disparity_major_group(xtab, original_df=df)

# Strategy 2: Best-performing group  
ref_groups = b.get_disparity_min_metric(xtab, original_df=df)

# Strategy 3: Domain-specific choice
ref_groups = b.get_disparity_predefined_groups(xtab, 
    original_df=df, 
    ref_groups_dict={'race': 'Caucasian'})
```

### Interpretation Guidelines

Key questions the examples help answer:

1. **What biases exist?** - Compare group metrics across protected attributes
2. **How significant are disparities?** - Use disparity ratios and statistical tests
3. **Which groups are disadvantaged?** - Identify groups below parity thresholds
4. **Are models fair?** - Apply fairness criteria to make pass/fail determinations

Sources: [docs/source/examples/compas_demo.ipynb:408-425](), [docs/source/examples/compas_demo.ipynb:1-36]()

## Advanced Example Patterns

### Handling Missing Data and Edge Cases

The COMPAS example demonstrates handling:
- Missing group sizes that cause division by zero
- Groups too small for statistical significance
- Multiple protected attributes simultaneously

### Statistical Significance Integration

```python
# Enable significance testing
bdf_with_significance = b.get_disparity_predefined_groups(
    xtab, 
    original_df=df,
    ref_groups_dict=custom_refs,
    alpha=0.05,  # Significance level
    check_significance=True
)
```

### Custom Fairness Thresholds

```python
# Set custom fairness criteria
fdf = f.get_group_value_fairness(bdf, 
                                fairness_threshold=0.8,  # 80% of reference group
                                fairness_measures=['Statistical Parity', 'FPR Parity'])
```

Sources: [src/aequitas/plotting.py:510-540](), [docs/source/examples/compas_demo.ipynb:500-600]()

---

