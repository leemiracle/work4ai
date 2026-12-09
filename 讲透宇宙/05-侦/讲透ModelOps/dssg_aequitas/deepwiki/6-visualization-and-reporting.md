<!-- source: DeepWiki mcp.deepwiki.com · repo dssg/aequitas · page 6 Visualization and Reporting · fetched 2026-11-28 -->

# Visualization and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples/compas_demo.ipynb](docs/source/examples/compas_demo.ipynb)
- [src/aequitas/plot/bubble_concatenation_chart.py](src/aequitas/plot/bubble_concatenation_chart.py)
- [src/aequitas/plot/bubble_disparity_chart.py](src/aequitas/plot/bubble_disparity_chart.py)
- [src/aequitas/plot/bubble_metric_chart.py](src/aequitas/plot/bubble_metric_chart.py)
- [src/aequitas/plot/commons/legend.py](src/aequitas/plot/commons/legend.py)
- [src/aequitas/plot/commons/scales.py](src/aequitas/plot/commons/scales.py)
- [src/aequitas/plot/commons/style/classes.py](src/aequitas/plot/commons/style/classes.py)
- [src/aequitas/plot/commons/style/sizes.py](src/aequitas/plot/commons/style/sizes.py)
- [src/aequitas/plot/commons/style/text.py](src/aequitas/plot/commons/style/text.py)
- [src/aequitas/plot/summary_chart.py](src/aequitas/plot/summary_chart.py)
- [src/aequitas/plot/xy_metrics_chart.py](src/aequitas/plot/xy_metrics_chart.py)
- [src/aequitas/plotting.py](src/aequitas/plotting.py)
- [src/aequitas/squarify_flipped.py](src/aequitas/squarify_flipped.py)
- [viz_testing_notebook.ipynb](viz_testing_notebook.ipynb)

</details>



This document covers aequitas' visualization and reporting capabilities, which transform bias analysis results into interactive charts and comprehensive reports. The visualization system provides multiple chart types for exploring fairness metrics, disparities, and group comparisons through both matplotlib-based legacy plotting and modern Altair-based interactive visualizations.

For information about the core bias detection pipeline that generates the data visualized here, see [Core Bias Detection System](#2). For details about data requirements and input formats, see [Data and Datasets](#5).

## Architecture Overview

The visualization system operates as the output layer of aequitas' bias detection pipeline, consuming results from the Group→Bias→Fairness analysis chain and producing interactive charts and reports.

```mermaid
graph TB
    subgraph "Core Analysis Pipeline"
        GroupAnalysis["Group Analysis<br/>get_crosstabs()"]
        BiasAnalysis["Bias Analysis<br/>get_disparity_*()"]
        FairnessAnalysis["Fairness Analysis<br/>get_fairness()"]
    end
    
    subgraph "Visualization Layer"
        PlotClass["Plot Class<br/>plotting.py"]
        AltairCharts["Altair Charts<br/>plot/"]
        LegacyPlots["Legacy Matplotlib<br/>plotting.py methods"]
    end
    
    subgraph "Chart Types"
        SummaryChart["Summary Chart<br/>summary_chart.py"]
        BubbleCharts["Bubble Charts<br/>bubble_*_chart.py"]
        TreeMaps["TreeMaps<br/>squarify_flipped.py"]
        ScatterPlots["XY Scatter<br/>xy_metrics_chart.py"]
    end
    
    subgraph "Output Formats"
        InteractiveHTML["Interactive HTML"]
        StaticImages["Static Images"]
        Reports["Bias Reports"]
    end
    
    GroupAnalysis --> BiasAnalysis
    BiasAnalysis --> FairnessAnalysis
    
    FairnessAnalysis --> PlotClass
    BiasAnalysis --> PlotClass
    GroupAnalysis --> PlotClass
    
    PlotClass --> AltairCharts
    PlotClass --> LegacyPlots
    
    AltairCharts --> SummaryChart
    AltairCharts --> BubbleCharts
    AltairCharts --> ScatterPlots
    LegacyPlots --> TreeMaps
    
    SummaryChart --> InteractiveHTML
    BubbleCharts --> InteractiveHTML
    TreeMaps --> StaticImages
    ScatterPlots --> InteractiveHTML
    
    PlotClass --> Reports
```

**Sources:** [src/aequitas/plotting.py:91-148](), [src/aequitas/plot/summary_chart.py:1-28](), [docs/source/examples/compas_demo.ipynb:50-60]()

## Core Plotting Components

The visualization system centers around the `Plot` class, which provides both legacy matplotlib-based plotting and integration with the modern Altair-based chart system.

### Plot Class Architecture

```mermaid
graph TB
    subgraph "Plot Class Structure"
        PlotInit["Plot.__init__()<br/>default_absolute_metrics<br/>default_disparities"]
        
        subgraph "Legacy Matplotlib Methods"
            PlotGroupMetric["plot_group_metric()"]
            PlotFairnessGroup["plot_fairness_group()"]
            PlotDisparity["plot_disparity()"]
            MultiModelMethods["multimodel_plot_*()"]
        end
        
        subgraph "Helper Methods"
            AssembleRefGroups["assemble_ref_groups()"]
            LocateRefIndices["_locate_ref_group_indices()"]
            GenerateAxes["generate_axes()"]
            IterateSubplots["iterate_subplots()"]
        end
        
        subgraph "Styling Utilities"
            ColorMapping["_metric_parity_mapping"]
            SignificanceMapping["_significance_disparity_mapping"]
            BrightnessUtils["_check_brightness()<br/>_brightness_threshold()"]
            ColormapUtils["_truncate_colormap()"]
        end
    end
    
    PlotInit --> PlotGroupMetric
    PlotInit --> PlotFairnessGroup
    PlotInit --> PlotDisparity
    PlotInit --> MultiModelMethods
    
    AssembleRefGroups --> PlotGroupMetric
    LocateRefIndices --> PlotDisparity
    GenerateAxes --> MultiModelMethods
    IterateSubplots --> MultiModelMethods
    
    ColorMapping --> PlotFairnessGroup
    SignificanceMapping --> PlotDisparity
    BrightnessUtils --> PlotDisparity
    ColormapUtils --> PlotDisparity
```

**Sources:** [src/aequitas/plotting.py:90-148](), [src/aequitas/plotting.py:277-305](), [src/aequitas/plotting.py:140-148]()

### Default Metrics and Configuration

The `Plot` class defines standard metric sets for consistent visualization:

| Metric Set | Metrics | Purpose |
|------------|---------|---------|
| `default_absolute_metrics` | `('pprev', 'ppr', 'fdr', 'for', 'fpr', 'fnr')` | Group-level absolute values |
| `default_disparities` | `('pprev_disparity', 'ppr_disparity', 'fdr_disparity', 'for_disparity', 'fpr_disparity', 'fnr_disparity')` | Relative disparity measurements |

**Sources:** [src/aequitas/plotting.py:97-101]()

## Chart Types and Implementations

The visualization system provides multiple chart types, each optimized for different aspects of bias analysis.

### Altair-Based Interactive Charts

```mermaid
graph TB
    subgraph "Modern Altair Charts"
        SummaryChartComp["Summary Chart<br/>summary_chart.py"]
        BubbleDisparity["Bubble Disparity Chart<br/>bubble_disparity_chart.py"]
        BubbleMetric["Bubble Metric Chart<br/>bubble_metric_chart.py"]
        BubbleConcat["Concatenated Bubbles<br/>bubble_concatenation_chart.py"]
        XYMetrics["XY Metrics Chart<br/>xy_metrics_chart.py"]
    end
    
    subgraph "Common Infrastructure"
        Helpers["commons/helpers.py<br/>no_axis(), transform_ratio()"]
        Scales["commons/scales.py<br/>get_color_scale(), get_shape_scale()"]
        Legend["commons/legend.py<br/>draw_legend()"]
        Tooltips["commons/tooltips.py<br/>get_tooltip_text_*()"]
        Styling["commons/style/<br/>classes.py, sizes.py, text.py"]
    end
    
    subgraph "Public API Functions"
        PlotSummary["plot.summary()"]
        PlotDisparity["plot.disparity()"]
        PlotAbsolute["plot.absolute()"]
        PlotScatter["plot.scatter()"]
        PlotDisparityAbsolute["plot.disparity_absolute()"]
    end
    
    SummaryChartComp --> PlotSummary
    BubbleDisparity --> PlotDisparity
    BubbleMetric --> PlotAbsolute
    XYMetrics --> PlotScatter
    BubbleConcat --> PlotDisparityAbsolute
    
    Helpers --> SummaryChartComp
    Helpers --> BubbleDisparity
    Helpers --> BubbleMetric
    Helpers --> XYMetrics
    
    Scales --> BubbleDisparity
    Scales --> BubbleMetric
    Scales --> XYMetrics
    
    Legend --> BubbleConcat
    Legend --> BubbleDisparity
    
    Tooltips --> SummaryChartComp
    Tooltips --> BubbleDisparity
    Tooltips --> BubbleMetric
    
    Styling --> SummaryChartComp
    Styling --> BubbleDisparity
    Styling --> BubbleMetric
    Styling --> XYMetrics
```

**Sources:** [src/aequitas/plot/summary_chart.py:1-28](), [src/aequitas/plot/bubble_disparity_chart.py:1-32](), [src/aequitas/plot/commons/helpers.py:1-10]()

### Chart Type Specifications

| Chart Type | File | Purpose | Key Features |
|------------|------|---------|--------------|
| Summary Chart | `summary_chart.py` | Multi-attribute overview | Parity results, population bars, group circles |
| Bubble Disparity | `bubble_disparity_chart.py` | Disparity visualization | Scaled disparities, threshold bands, reference rules |
| Bubble Metric | `bubble_metric_chart.py` | Absolute metric values | Metric ranges, threshold visualization |
| XY Scatter | `xy_metrics_chart.py` | Two-metric comparison | Correlation analysis, threshold regions |
| Concatenated | `bubble_concatenation_chart.py` | Side-by-side comparison | Combined disparity and absolute views |

**Sources:** [src/aequitas/plot/summary_chart.py:34-78](), [src/aequitas/plot/bubble_disparity_chart.py:40-80](), [src/aequitas/plot/xy_metrics_chart.py:25-41]()

### Legacy Matplotlib TreeMaps

The system includes specialized treemap functionality for multi-model comparisons using a modified squarify algorithm:

```mermaid
graph LR
    subgraph "TreeMap Implementation"
        SquarifyFlipped["squarify_flipped.py"]
        NormalizeSizes["normalize_sizes()"]
        SquarifyAlgo["squarify() algorithm"]
        LayoutFunctions["layoutrow(), layoutcol()"]
        PlotRects["squarify_plot_rects()"]
    end
    
    subgraph "Plot Integration"
        MultiModelPlot["multimodel_plot_disparity()"]
        PlotDisparity["plot_disparity()"]
        TreemapCalls["plot_disparity() calls"]
    end
    
    NormalizeSizes --> SquarifyAlgo
    LayoutFunctions --> SquarifyAlgo
    SquarifyAlgo --> PlotRects
    
    MultiModelPlot --> TreemapCalls
    PlotDisparity --> TreemapCalls
    TreemapCalls --> SquarifyFlipped
```

**Sources:** [src/aequitas/squarify_flipped.py:17-32](), [src/aequitas/squarify_flipped.py:184-220](), [src/aequitas/plotting.py:506-541]()

## Styling and Configuration System

The visualization system uses a hierarchical styling configuration that enables consistent appearance across all chart types.

### Style Architecture

```mermaid
graph TB
    subgraph "Style Configuration"
        StyleClasses["style/classes.py<br/>Title, Bubble, Axis, Legend"]
        StyleColors["style/color.py<br/>Color palettes, themes"]
        StyleText["style/text.py<br/>FONT, font sizes, weights"]
        StyleSizes["style/sizes.py<br/>Chart dimensions, padding"]
    end
    
    subgraph "Style Classes"
        Bubble["Bubble<br/>opacity, color_faded, center_size"]
        Title["Title<br/>font_size, font_weight, font_color"]
        Axis["Axis<br/>title_color, label_font_size, grid_color"]
        Legend["Legend<br/>margin, font_color, symbol_size"]
        ThresholdRule["Threshold_Rule<br/>stroke, opacity, stroke_width"]
        ParityResult["Parity_Result<br/>font_size, color_palette"]
    end
    
    StyleClasses --> Bubble
    StyleClasses --> Title
    StyleClasses --> Axis
    StyleClasses --> Legend
    StyleClasses --> ThresholdRule
    StyleClasses --> ParityResult
    
    StyleColors --> ParityResult
    StyleText --> Title
    StyleSizes --> Bubble
```

**Sources:** [src/aequitas/plot/commons/style/classes.py:1-118](), [src/aequitas/plot/commons/style/text.py:1-11](), [src/aequitas/plot/commons/style/sizes.py:1-52]()

### Color and Theme System

The styling system defines consistent color schemes and accessibility modes:

| Style Element | Configuration | Location |
|---------------|---------------|----------|
| Font | `FONT = "Roboto, Arial, sans-serif"` | `style/text.py` |
| Color Palettes | `CATEGORICAL_COLOR_PALETTE`, `PARITY_RESULT_PALETTE` | `style/color.py` |
| Accessibility | `accessibility_mode` parameter | Chart functions |
| Threshold Colors | `Threshold_Rule.stroke_accessible` | `style/classes.py` |

**Sources:** [src/aequitas/plot/commons/style/text.py:1-11](), [src/aequitas/plot/commons/style/classes.py:53-89]()

## Report Generation

The system supports comprehensive bias report generation through integration with the core analysis pipeline:

### Report Integration Flow

```mermaid
graph TB
    subgraph "Report Generation Pipeline"
        AnalysisResults["Group/Bias/Fairness Tables"]
        PlotGeneration["Plot Generation<br/>Various chart types"]
        ReportAssembly["Report Assembly<br/>Markdown/HTML/PDF"]
    end
    
    subgraph "Report Components"
        ExecutiveSummary["Executive Summary"]
        MetricTables["Metric Tables"]
        VisualizationCharts["Interactive Charts"]
        StatisticalTests["Statistical Significance"]
        Recommendations["Fairness Recommendations"]
    end
    
    subgraph "Output Formats"
        MarkdownReport["Markdown (.md)"]
        HTMLReport["HTML (.html)"]
        PDFReport["PDF (.pdf)"]
        InteractiveNotebook["Jupyter Notebook"]
    end
    
    AnalysisResults --> PlotGeneration
    PlotGeneration --> ReportAssembly
    
    ReportAssembly --> ExecutiveSummary
    ReportAssembly --> MetricTables
    ReportAssembly --> VisualizationCharts
    ReportAssembly --> StatisticalTests
    ReportAssembly --> Recommendations
    
    ExecutiveSummary --> MarkdownReport
    MetricTables --> HTMLReport
    VisualizationCharts --> PDFReport
    StatisticalTests --> InteractiveNotebook
```

**Sources:** [docs/source/examples/compas_demo.ipynb:1-60](), [viz_testing_notebook.ipynb:145-230]()

### Example Usage Patterns

The visualization system integrates seamlessly with the analysis workflow:

```python
# Core analysis pipeline
g = Group()
xtab, _ = g.get_crosstabs(df, attr_cols=["race", "sex", "age_cat"])

b = Bias()
disparity_df = b.get_disparity_predefined_groups(
    xtab, 
    original_df=df,
    ref_groups_dict={"race": "Caucasian", "sex": "Male"}
)

# Visualization generation
plot.summary(disparity_df, attributes_list=["race", "sex"], metrics_list=["fpr", "fdr"])
plot.disparity(disparity_df, ["fpr", "fdr"], "race")
plot.absolute(disparity_df, ["fpr", "fdr"], "race")
```

**Sources:** [viz_testing_notebook.ipynb:77-183](), [docs/source/examples/compas_demo.ipynb:50-55]()

---

