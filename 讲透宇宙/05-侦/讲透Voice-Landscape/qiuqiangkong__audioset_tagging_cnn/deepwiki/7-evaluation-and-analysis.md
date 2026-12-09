<!-- source: DeepWiki mcp.deepwiki.com · repo qiuqiangkong/audioset_tagging_cnn · page 7 Evaluation and Analysis · fetched 2026-12-09 -->

# Evaluation and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/plot_statistics.py](utils/plot_statistics.py)

</details>



This page documents the evaluation and analysis infrastructure used to measure model performance, generate training visualizations, and create publication-ready figures for the PANNs system. The evaluation system provides comprehensive tools for analyzing model convergence, comparing architectures, and understanding class-wise performance across the 527 AudioSet classes.

For information about the training system that generates the metrics analyzed here, see [Training System](#5). For details about model architectures being evaluated, see [Model Architectures](#4).

## Evaluation Architecture Overview

The evaluation system centers around the `plot_statistics.py` utility, which loads training statistics and generates various types of analysis plots and performance reports.

```mermaid
graph TB
    subgraph "Training Output"
        STATS["statistics.pkl<br/>Training metrics"]
        CHECKPTS["Model Checkpoints<br/>Saved weights"]
    end
    
    subgraph "Evaluation Engine"
        PLOT_STATS["plot_statistics.py<br/>Main evaluation script"]
        LOAD_METRICS["_load_metrics()<br/>Statistics loader"]
        EVALUATOR["Evaluator class<br/>mAP/AUC computation"]
    end
    
    subgraph "Analysis Types"
        TRAIN_CURVES["Training Curves<br/>plot() function"]
        ARCH_COMPARE["Architecture Comparison<br/>plot_for_paper()"]
        CLASS_ANALYSIS["Class-wise Analysis<br/>plot_class_iteration()"]
        FLOPS_ANALYSIS["Efficiency Analysis<br/>plot_flops()"]
    end
    
    subgraph "Output Formats"
        PDF_PLOTS["PDF Figures<br/>results/*.pdf"]
        PAPER_FIGS["Publication Figures<br/>paper_*.pdf"]
        STATS_SUMMARY["Statistics Summary<br/>stats_for_paper.pkl"]
    end
    
    STATS --> LOAD_METRICS
    CHECKPTS --> EVALUATOR
    LOAD_METRICS --> PLOT_STATS
    EVALUATOR --> PLOT_STATS
    
    PLOT_STATS --> TRAIN_CURVES
    PLOT_STATS --> ARCH_COMPARE
    PLOT_STATS --> CLASS_ANALYSIS
    PLOT_STATS --> FLOPS_ANALYSIS
    
    TRAIN_CURVES --> PDF_PLOTS
    ARCH_COMPARE --> PAPER_FIGS
    CLASS_ANALYSIS --> PDF_PLOTS
    FLOPS_ANALYSIS --> STATS_SUMMARY
```

Sources: [utils/plot_statistics.py:1-2034]()

## Core Metrics and Statistics Loading

The evaluation system works with statistics files generated during training, containing performance metrics computed at regular intervals.

### Statistics File Structure

Training statistics are stored in pickle files with the following structure:

| Metric Type | Description | Data Structure |
|-------------|-------------|----------------|
| `average_precision` | Per-class Average Precision | Array (iterations, 527 classes) |
| `auc` | Per-class Area Under Curve | Array (iterations, 527 classes) |
| `bal` | Balanced validation metrics | List of metric dictionaries |
| `test` | Test set evaluation metrics | List of metric dictionaries |

### Metrics Loading Functions

The system provides several functions for loading and processing statistics:

```mermaid
graph LR
    subgraph "Statistics Loading Pipeline"
        STATS_PATH["Statistics Path<br/>workspace/statistics/"]
        LOAD_MAIN["_load_metrics()<br/>Main loader"]
        LOAD_CLASS["_load_metrics_classwise()<br/>Class-wise loader"]
        LOAD_OLD["_load_old_metrics()<br/>Legacy format loader"]
    end
    
    subgraph "Metric Computation"
        MAP_CALC["mAP Calculation<br/>np.mean(average_precision)"]
        AUC_CALC["mAUC Calculation<br/>np.mean(auc)"]
        DPRIME_CALC["D-prime Calculation<br/>d_prime(mAUC)"]
    end
    
    STATS_PATH --> LOAD_MAIN
    STATS_PATH --> LOAD_CLASS
    STATS_PATH --> LOAD_OLD
    
    LOAD_MAIN --> MAP_CALC
    LOAD_CLASS --> AUC_CALC
    LOAD_OLD --> DPRIME_CALC
```

Sources: [utils/plot_statistics.py:17-139](), [utils/plot_statistics.py:76-94](), [utils/plot_statistics.py:1490-1508]()

## Training Curve Visualization

The `plot()` function generates training curves for various experimental configurations, supporting multiple comparison scenarios.

### Supported Comparison Types

| Selection | Purpose | Models Compared |
|-----------|---------|-----------------|
| `1_cnn13` | CNN architecture variants | Cnn13, Cnn13_no_dropout, Cnn13_no_specaug |
| `1_resnet` | ResNet architecture family | ResNet18, ResNet34, ResNet50 |
| `1_mobilenet` | MobileNet variants | MobileNetV1, MobileNetV2 |
| `1_waveform` | Raw waveform models | Cnn1d_LeeNet, Cnn1d_ResNet34, Cnn1d_DaiNet |
| `1_decision_level` | Pooling strategies | DecisionLevelMax, DecisionLevelAvg, DecisionLevelAtt |
| `1_aug` | Data augmentation effects | Various balanced/mixup combinations |

### Training Curve Generation Process

```mermaid
flowchart TD
    subgraph "Configuration Selection"
        SELECT["Select comparison type<br/>(args.select)"]
        PARAMS["Model parameters<br/>sample_rate, mel_bins, etc."]
    end
    
    subgraph "Data Loading"
        METRICS["Load metrics for each model<br/>_load_metrics()"]
        BAL_MAP["Extract balanced mAP<br/>statistics_dict['bal']"]
        TEST_MAP["Extract test mAP<br/>statistics_dict['test']"]
    end
    
    subgraph "Plot Generation"
        SETUP["Setup matplotlib figure<br/>figsize=(15, 8)"]
        PLOT_BAL["Plot balanced curves<br/>alpha=0.3"]
        PLOT_TEST["Plot test curves<br/>alpha=1.0"]
        LEGEND["Add legend and labels"]
    end
    
    SELECT --> PARAMS
    PARAMS --> METRICS
    METRICS --> BAL_MAP
    METRICS --> TEST_MAP
    
    BAL_MAP --> SETUP
    TEST_MAP --> SETUP
    SETUP --> PLOT_BAL
    PLOT_BAL --> PLOT_TEST
    PLOT_TEST --> LEGEND
```

Sources: [utils/plot_statistics.py:96-703](), [utils/plot_statistics.py:120-139]()

## Publication-Quality Figure Generation

The system includes specialized functions for creating publication-ready figures with consistent formatting and layout.

### Paper Figure Types

The `plot_for_paper()` and `plot_for_paper2()` functions generate figures suitable for research publications:

```mermaid
graph TB
    subgraph "Publication Figure Types"
        ARCH_COMP["Architecture Comparison<br/>CNN14 vs MobileNet vs Wavegram"]
        TRAIN_COMP["Training Strategy Comparison<br/>Balanced vs unbalanced, mixup effects"]
        EMB_COMP["Embedding Size Comparison<br/>32, 128, 2048 dimensions"]
        DATA_COMP["Training Data Comparison<br/>Full vs partial datasets"]
        SR_COMP["Sample Rate Comparison<br/>8kHz, 16kHz, 32kHz"]
        MEL_COMP["Mel Bins Comparison<br/>32, 64, 128 mel bins"]
    end
    
    subgraph "Figure Layout"
        GRID["2x3 Subplot Grid<br/>6 comparison panels"]
        CONSISTENT["Consistent Formatting<br/>Same axes, labels, styles"]
        COMPACT["Compact Layout<br/>figsize=(6, 4) or (14, 7)"]
    end
    
    ARCH_COMP --> GRID
    TRAIN_COMP --> GRID
    EMB_COMP --> GRID
    DATA_COMP --> CONSISTENT
    SR_COMP --> CONSISTENT
    MEL_COMP --> COMPACT
```

Sources: [utils/plot_statistics.py:705-962](), [utils/plot_statistics.py:965-1257]()

## Class-wise Performance Analysis

The evaluation system provides detailed analysis of per-class performance across the 527 AudioSet classes.

### Class Performance Visualization

The `plot_class_iteration()` function creates detailed class-wise performance plots:

```mermaid
flowchart LR
    subgraph "Class Analysis Pipeline"
        LOAD_STATS["Load training statistics<br/>statistics_dict"]
        EXTRACT_MAP["Extract mAP matrix<br/>(iterations, classes)"]
        SORT_CLASSES["Sort by sample count<br/>config.full_samples_per_class"]
    end
    
    subgraph "Visualization Layout"
        PANELS["Three panels<br/>High/Medium/Low frequency"]
        RANGES["Class ranges<br/>0-10, 250-260, 517-527"]
        LABELS["Crop long labels<br/>crop_label() function"]
    end
    
    subgraph "Plot Elements"
        CURVES["Performance curves<br/>AP over iterations"]
        SAMPLE_COUNT["Sample counts<br/>In legend"]
        GRID["Grid layout<br/>3 subplots"]
    end
    
    LOAD_STATS --> EXTRACT_MAP
    EXTRACT_MAP --> SORT_CLASSES
    SORT_CLASSES --> PANELS
    
    PANELS --> RANGES
    RANGES --> LABELS
    LABELS --> CURVES
    CURVES --> SAMPLE_COUNT
    SAMPLE_COUNT --> GRID
```

Sources: [utils/plot_statistics.py:1432-1488](), [utils/plot_statistics.py:1410-1422]()

## Comprehensive Performance Reporting

The system generates comprehensive performance reports that summarize model capabilities across multiple dimensions.

### Performance Metrics Summary

The `table_values()` function extracts specific performance values for different model configurations:

| Model Type | Function Call | Metrics Extracted |
|------------|---------------|-------------------|
| CNN14 | `_load_metrics('Cnn14', ...)` | mAP, mAUC, d-prime |
| MobileNetV1 | `_load_metrics('MobileNetV1', ...)` | At optimal iteration |
| ResNet variants | `_load_metrics('ResNet34', ...)` | Comparative performance |
| Waveform models | `_load_metrics('Cnn1d_*', ...)` | Raw audio processing |

### Statistics Aggregation

The `summary_stats()` function creates comprehensive statistics summaries:

```mermaid
graph TB
    subgraph "Data Sources"
        OFFICIAL["Official AudioSet<br/>bal_num, unbal_num, eval_num"]
        DOWNLOADED["Downloaded samples<br/>config.full_samples_per_class"]
        QUALITY["Label quality<br/>get_label_quality()"]
    end
    
    subgraph "Performance Data"
        OLD_METRICS["Legacy metrics<br/>_load_old_metrics()"]
        NEW_METRICS["Current metrics<br/>CNN14, MobileNet results"]
        AVG_PROBS["Averaged probabilities<br/>Multiple iterations"]
    end
    
    subgraph "Output Summary"
        STATS_PKL["stats_for_paper.pkl<br/>Comprehensive statistics"]
        SORTED_IDX["Sorted class indices<br/>Performance ranking"]
        CORRELATIONS["Spearman correlations<br/>Quality vs performance"]
    end
    
    OFFICIAL --> STATS_PKL
    DOWNLOADED --> STATS_PKL
    QUALITY --> STATS_PKL
    
    OLD_METRICS --> STATS_PKL
    NEW_METRICS --> SORTED_IDX
    AVG_PROBS --> CORRELATIONS
```

Sources: [utils/plot_statistics.py:1614-1676](), [utils/plot_statistics.py:1593-1611]()

## Computational Efficiency Analysis

The evaluation system includes tools for analyzing the computational efficiency of different model architectures.

### FLOPs vs Performance Analysis

The `plot_flops()` function generates scatter plots showing the trade-off between computational cost and performance:

```mermaid
graph LR
    subgraph "Model Efficiency Data"
        MODELS["Model Types<br/>15 architectures"]
        FLOPS["FLOPs Count<br/>Million multiply-adds"]
        MAP_SCORES["mAP Scores<br/>Performance metrics"]
    end
    
    subgraph "Analysis Features"
        SCATTER["Scatter plot<br/>FLOPs vs mAP"]
        ANNOTATIONS["Model annotations<br/>With positioning shifts"]
        TRENDS["Trend lines<br/>Architecture families"]
    end
    
    subgraph "Architecture Families"
        CNN_FAMILY["CNN6, CNN10, CNN14<br/>Connected trend line"]
        RESNET_FAMILY["ResNet22, 38, 54<br/>Connected trend line"]
        MOBILE_FAMILY["MobileNetV1, V2<br/>Connected trend line"]
    end
    
    MODELS --> SCATTER
    FLOPS --> SCATTER
    MAP_SCORES --> ANNOTATIONS
    
    SCATTER --> TRENDS
    ANNOTATIONS --> CNN_FAMILY
    TRENDS --> RESNET_FAMILY
    CNN_FAMILY --> MOBILE_FAMILY
```

Sources: [utils/plot_statistics.py:1852-1897](), [utils/plot_statistics.py:1864-1870]()

## Statistical Correlation Analysis

The system provides tools for analyzing correlations between different factors and model performance.

### Spearman Correlation Analysis

The `spearman()` function computes correlations between training data characteristics and performance:

| Correlation Type | Description | Statistical Test |
|------------------|-------------|-----------------|
| Training samples | Sample count vs mAP | `scipy.stats.spearmanr()` |
| Label quality | Quality rating vs mAP | Spearman rank correlation |
| Class frequency | Occurrence vs performance | Rank-based analysis |

### Performance vs Data Quality

```mermaid
flowchart TD
    subgraph "Input Variables"
        SAMPLES["Training Samples<br/>Per-class count"]
        QUALITY["Label Quality<br/>Manual annotation scores"]
        PERFORMANCE["Model Performance<br/>Class-wise mAP"]
    end
    
    subgraph "Correlation Analysis"
        RANK["Rank Transformation<br/>Spearman correlation"]
        SAMPLES_CORR["Samples-Performance<br/>Correlation coefficient"]
        QUALITY_CORR["Quality-Performance<br/>Correlation coefficient"]
    end
    
    subgraph "Results"
        SAMPLES_IMPACT["Training data impact<br/>Quantified relationship"]
        QUALITY_IMPACT["Label quality impact<br/>Quantified relationship"]
        INSIGHTS["Performance insights<br/>Data-driven conclusions"]
    end
    
    SAMPLES --> RANK
    QUALITY --> RANK
    PERFORMANCE --> RANK
    
    RANK --> SAMPLES_CORR
    RANK --> QUALITY_CORR
    
    SAMPLES_CORR --> SAMPLES_IMPACT
    QUALITY_CORR --> QUALITY_IMPACT
    SAMPLES_IMPACT --> INSIGHTS
    QUALITY_IMPACT --> INSIGHTS
```

Sources: [utils/plot_statistics.py:1900-1921](), [utils/plot_statistics.py:1911-1918]()

## Usage Examples

The evaluation system is typically used through command-line interfaces with different modes:

### Basic Training Curve Plotting
```bash
python utils/plot_statistics.py plot \
    --dataset_dir /path/to/dataset \
    --workspace /path/to/workspace \
    --select 1_cnn13
```

### Publication Figure Generation
```bash
python utils/plot_statistics.py plot_for_paper \
    --dataset_dir /path/to/dataset \
    --workspace /path/to/workspace \
    --select 2_all
```

### Performance Statistics Extraction
```bash
python utils/plot_statistics.py summary_stats \
    --workspace /path/to/workspace
```

The evaluation system supports over 10 different analysis modes, each designed for specific research and development needs.

Sources: [utils/plot_statistics.py:1963-2034]()

---

