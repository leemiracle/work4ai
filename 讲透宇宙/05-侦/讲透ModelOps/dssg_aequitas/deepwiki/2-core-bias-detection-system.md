<!-- source: DeepWiki mcp.deepwiki.com · repo dssg/aequitas · page 2 Core Bias Detection System · fetched 2026-11-28 -->

# Core Bias Detection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aequitas/bias.py](src/aequitas/bias.py)
- [src/aequitas/fairness.py](src/aequitas/fairness.py)
- [src/aequitas/group.py](src/aequitas/group.py)
- [src/aequitas/preprocessing.py](src/aequitas/preprocessing.py)

</details>



This document covers the mathematical and algorithmic foundation of aequitas: the Group→Bias→Fairness pipeline that forms the heart of all bias analysis. This system takes raw model predictions and protected attribute data, calculates group-level statistics, computes bias disparities between groups, and evaluates fairness according to configurable thresholds.

For information about user interfaces that interact with this core system, see [User Interfaces](#3). For details about Fair ML methods and bias mitigation techniques, see [Fair ML Methods and Experiments](#4). For visualization of the outputs from this system, see [Visualization and Reporting](#6).

## Architecture Overview

The core bias detection system implements a three-stage pipeline where each stage transforms the data and passes results to the next stage. The system is designed around three main classes that correspond to the pipeline stages.

**Core Bias Detection Pipeline**

```mermaid
flowchart LR
    subgraph "Input"
        RawData["Raw Data<br/>• score<br/>• label_value<br/>• protected attributes"]
    end
    
    subgraph "Preprocessing Stage"
        PreprocessFunc["preprocess_input_df()"]
        ValidatedData["Validated Data<br/>• Required columns<br/>• Discretized attributes<br/>• Type conversions"]
    end
    
    subgraph "Group Analysis Stage"
        GroupClass["Group class"]
        GetCrosstabs["get_crosstabs()"]
        MetricsData["Group Metrics<br/>• Confusion matrices<br/>• TPR, FPR, etc.<br/>• Group sizes"]
    end
    
    subgraph "Bias Calculation Stage"
        BiasClass["Bias class"]
        DisparityMethods["get_disparity_*()"]
        DisparityData["Disparity Metrics<br/>• Bias ratios<br/>• Reference groups<br/>• Statistical significance"]
    end
    
    subgraph "Fairness Evaluation Stage"
        FairnessClass["Fairness class"]
        FairnessEval["get_group_value_fairness()"]
        FinalResults["Fairness Results<br/>• Pass/fail determinations<br/>• Parity measures<br/>• Overall fairness"]
    end
    
    RawData --> PreprocessFunc
    PreprocessFunc --> ValidatedData
    ValidatedData --> GetCrosstabs
    GetCrosstabs --> MetricsData
    MetricsData --> DisparityMethods
    DisparityMethods --> DisparityData
    DisparityData --> FairnessEval
    FairnessEval --> FinalResults
```

Sources: [src/aequitas/preprocessing.py:58-86](), [src/aequitas/group.py:277-395](), [src/aequitas/bias.py:44-178](), [src/aequitas/fairness.py:98-143]()

## Data Preprocessing Stage

The preprocessing stage validates input data and prepares it for group analysis. The `preprocess_input_df()` function handles data validation, type checking, and discretization of continuous variables.

**Data Preprocessing Components**

```mermaid
graph TB
    subgraph "Input Validation"
        CheckCols["check_required_cols()<br/>Validates required columns exist"]
        RequiredCols["Required columns:<br/>• score (always)<br/>• label_value (for supervised)<br/>• protected attributes"]
    end
    
    subgraph "Column Classification"
        GetAttrCols["get_attr_cols()<br/>Identifies protected attributes"]
        NonAttrCols["Non-attribute columns:<br/>• model_id, entity_id<br/>• score, label_value<br/>• rank_abs, rank_pct"]
        AttrCols["Attribute columns:<br/>All remaining columns"]
    end
    
    subgraph "Data Processing"
        Discretize["discretize()<br/>Converts continuous to categorical"]
        TypeConvert["Type conversion<br/>String/object dtype enforcement"]
    end
    
    CheckCols --> GetAttrCols
    RequiredCols --> CheckCols
    GetAttrCols --> NonAttrCols
    GetAttrCols --> AttrCols
    AttrCols --> Discretize
    Discretize --> TypeConvert
```

The system automatically identifies protected attributes by excluding known non-attribute columns defined in `non_attr_cols` [src/aequitas/preprocessing.py:75]() and discretizes any continuous attribute columns using quantile-based binning [src/aequitas/preprocessing.py:43]().

Sources: [src/aequitas/preprocessing.py:11-86]()

## Group Analysis Stage

The `Group` class calculates confusion matrices and bias metrics for each combination of protected attribute values and score thresholds. This stage forms the foundation for all subsequent bias analysis.

**Group Analysis Data Flow**

```mermaid
flowchart TD
    subgraph "Input Processing"
        InputDF["Input DataFrame<br/>score, label_value, attributes"]
        ThresholdCheck["Score threshold processing<br/>• Binary scores (no threshold)<br/>• rank_abs, rank_pct, score_val"]
    end
    
    subgraph "Core Calculation"
        GenMetrics["gen_metrics_df()<br/>For each attribute value:<br/>• Generate confusion matrix<br/>• Calculate all metrics"]
        ConfusionMatrix["Confusion Matrix Elements<br/>• TP, TN, FP, FN<br/>• Group sizes"]
    end
    
    subgraph "Metric Calculation"
        BaseMetrics["Base Metrics Calculation<br/>• TPR, FPR, TNR, FNR<br/>• Precision, NPV<br/>• PPR, PPREV<br/>• Accuracy"]
        GroupDF["Group Metrics DataFrame<br/>Rows: attribute_name, attribute_value<br/>Columns: all calculated metrics"]
    end
    
    InputDF --> ThresholdCheck
    ThresholdCheck --> GenMetrics
    GenMetrics --> ConfusionMatrix
    ConfusionMatrix --> BaseMetrics
    BaseMetrics --> GroupDF
```

The `get_crosstabs()` method [src/aequitas/group.py:277-395]() handles multiple score threshold types and generates comprehensive metrics. The `gen_metrics_df()` static method [src/aequitas/group.py:55-176]() performs the core confusion matrix calculations for each protected group.

| Metric | Formula | Description |
|--------|---------|-------------|
| `tpr` | TP / (TP + FN) | True Positive Rate (Sensitivity) |
| `fpr` | FP / (FP + TN) | False Positive Rate |
| `precision` | TP / (TP + FP) | Positive Predictive Value |
| `ppr` | (TP + FP) / k | Predicted Positive Rate |
| `pprev` | (TP + FP) / (TP + FP + TN + FN) | Predicted Prevalence |

Sources: [src/aequitas/group.py:55-395]()

## Bias Calculation Stage

The `Bias` class computes disparity ratios between protected groups using three different reference group selection methods. Each method implements a different approach to identifying which group serves as the baseline for comparison.

**Bias Calculation Methods**

```mermaid
graph LR
    subgraph "Reference Group Selection Methods"
        MinMetric["get_disparity_min_metric()<br/>Reference: group with minimum<br/>value for each metric"]
        MajorGroup["get_disparity_major_group()<br/>Reference: largest group<br/>by population size"]
        PredefinedGroups["get_disparity_predefined_groups()<br/>Reference: user-specified<br/>groups per attribute"]
    end
    
    subgraph "Disparity Calculation"
        DisparityFormula["Disparity = Group Metric / Reference Metric<br/>• Values > 1: group performs worse<br/>• Values < 1: group performs better<br/>• Capped at fill_divbyzero (default 10.0)"]
    end
    
    subgraph "Statistical Significance"
        SigTest["_get_statistical_significance()<br/>• Two-sample t-tests<br/>• Equal variance testing<br/>• P-value calculation"]
    end
    
    MinMetric --> DisparityFormula
    MajorGroup --> DisparityFormula  
    PredefinedGroups --> DisparityFormula
    DisparityFormula --> SigTest
```

Each disparity method produces columns with suffixes `_disparity`, `_ref_group_value`, and optionally `_significance` when statistical testing is enabled [src/aequitas/bias.py:44-178]().

**Statistical Significance Testing Process**

The bias calculation includes optional statistical significance testing that compares groups using appropriate statistical tests:

1. **Sample Extraction**: `_get_measure_sample()` converts DataFrame to binary samples for each group [src/aequitas/bias.py:455-471]()
2. **Variance Testing**: `_check_equal_variance()` determines whether to use equal or unequal variance t-tests [src/aequitas/bias.py:474-538]()  
3. **Significance Testing**: `_calculate_significance()` performs two-sample t-tests between each group and reference group [src/aequitas/bias.py:541-604]()

Sources: [src/aequitas/bias.py:13-801]()

## Fairness Evaluation Stage

The `Fairness` class applies configurable thresholds to disparity metrics to determine pass/fail fairness evaluations. The system implements hierarchical fairness measures that build from individual metrics to high-level determinations.

**Fairness Evaluation Hierarchy**

```mermaid
graph TB
    subgraph "Individual Fairness Measures"
        IndividualMeasures["Statistical Parity, Impact Parity<br/>FPR Parity, TPR Parity<br/>Precision Parity, etc.<br/><br/>fair_eval(tau) applied to each disparity"]
    end
    
    subgraph "Type-level Fairness"
        TypeI["TypeI Parity<br/>FDR Parity AND FPR Parity"]
        TypeII["TypeII Parity<br/>FOR Parity AND FNR Parity"] 
        EqualizedOdds["Equalized Odds<br/>FPR Parity AND TPR Parity"]
    end
    
    subgraph "High-level Fairness"
        Unsupervised["Unsupervised Fairness<br/>Statistical Parity AND Impact Parity"]
        Supervised["Supervised Fairness<br/>TypeI Parity AND TypeII Parity"]
        Overall["Overall Fairness<br/>Unsupervised AND Supervised"]
    end
    
    IndividualMeasures --> TypeI
    IndividualMeasures --> TypeII
    IndividualMeasures --> EqualizedOdds
    TypeI --> Supervised
    TypeII --> Supervised
    IndividualMeasures --> Unsupervised
    Unsupervised --> Overall
    Supervised --> Overall
```

The default fairness evaluation function implements the "80% rule" where disparity values between `tau` and `1/tau` are considered fair [src/aequitas/fairness.py:32-33](). The system supports three levels of fairness aggregation through `get_group_value_fairness()`, `get_group_attribute_fairness()`, and `get_overall_fairness()` [src/aequitas/fairness.py:98-223]().

Sources: [src/aequitas/fairness.py:11-234]()

## Data Transformations Through the Pipeline

The following table shows how data structures evolve through each stage of the core bias detection system:

| Stage | Input Structure | Output Structure | Key Transformations |
|-------|----------------|------------------|-------------------|
| **Preprocessing** | Raw predictions with attributes | Clean DataFrame + attribute list | Column validation, discretization, type conversion |
| **Group Analysis** | Clean DataFrame | Confusion matrix metrics by group | Groupby operations, metric calculations per protected group |
| **Bias Calculation** | Group metrics DataFrame | Metrics + disparity columns | Ratio calculations, reference group identification |
| **Fairness Evaluation** | Disparity DataFrame | Disparity + fairness boolean columns | Threshold application, hierarchical aggregation |

**Complete Data Flow with Column Evolution**

```mermaid
flowchart TD
    subgraph "Stage 1: Preprocessing"
        Input1["Columns: score, label_value,<br/>race, gender, age, income"]
        Output1["Columns: score, label_value,<br/>race, gender, age_binned"]
        Input1 --> Output1
    end
    
    subgraph "Stage 2: Group Analysis"  
        Input2["Same as Stage 1 output"]
        Output2["Columns: model_id, score_threshold,<br/>attribute_name, attribute_value,<br/>tpr, fpr, precision, ppr, etc."]
        Input2 --> Output2
    end
    
    subgraph "Stage 3: Bias Calculation"
        Input3["Same as Stage 2 output"]
        Output3["Previous columns plus:<br/>tpr_disparity, tpr_ref_group_value,<br/>fpr_disparity, fpr_ref_group_value, etc."]
        Input3 --> Output3
    end
    
    subgraph "Stage 4: Fairness Evaluation"
        Input4["Same as Stage 3 output"]
        Output4["Previous columns plus:<br/>Statistical Parity, FPR Parity,<br/>TypeI Parity, Supervised Fairness, etc."]
        Input4 --> Output4
    end
    
    Output1 --> Input2
    Output2 --> Input3  
    Output3 --> Input4
```

Sources: [src/aequitas/preprocessing.py:58-86](), [src/aequitas/group.py:277-395](), [src/aequitas/bias.py:44-178](), [src/aequitas/fairness.py:98-143]()

---

