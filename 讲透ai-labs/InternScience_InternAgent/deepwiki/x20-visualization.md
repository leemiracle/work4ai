<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Visualization · fetched 2026-11-19 -->

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/utils/tools.py](tasks/AutoTSF/utils/tools.py)

</details>



## Purpose and Scope

This page documents the visualization capabilities in the AutoTSF task, specifically the generation of prediction plots that compare model forecasts against ground truth values. The visualization system enables qualitative assessment of time series forecasting performance by producing graphical outputs during the testing phase.

For quantitative performance metrics, see [Metrics Reference](#5.6.1). For overall result interpretation, see [Understanding Results](#5.6.2).

---

## Overview

The AutoTSF visualization system is implemented through a single utility function that generates comparative line plots of predicted vs. actual time series values. These plots are automatically generated during model evaluation and saved as image files in the results directory, providing visual confirmation of forecasting quality alongside numerical metrics.

```mermaid
graph LR
    subgraph "Experiment Execution"
        Test["Exp_Main.test()"]
        Predict["Exp_Main.predict()"]
    end
    
    subgraph "Data Processing"
        ModelOutput["Model Forward Pass<br/>Returns predictions tensor"]
        InverseTransform["StandardScaler<br/>inverse_transform()"]
        ToNumpy["Convert to NumPy arrays"]
    end
    
    subgraph "Visualization"
        VisualFunc["visual()<br/>tools.py:85-95"]
        Matplotlib["matplotlib.pyplot<br/>Figure generation"]
        SavePlot["plt.savefig()<br/>Save to disk"]
    end
    
    subgraph "Output"
        ResultsDir["./results/{setting}/<br/>prediction_plots.pdf"]
    end
    
    Test --> ModelOutput
    Predict --> ModelOutput
    ModelOutput --> InverseTransform
    InverseTransform --> ToNumpy
    ToNumpy --> VisualFunc
    VisualFunc --> Matplotlib
    Matplotlib --> SavePlot
    SavePlot --> ResultsDir
```

**Sources:**
- [tasks/AutoTSF/utils/tools.py:85-95]()

---

## The visual Function

### Function Signature

The core visualization functionality is provided by the `visual` function located in [tasks/AutoTSF/utils/tools.py:85-95]():

```python
def visual(true, preds=None, name='./pic/test.pdf'):
    """
    Results visualization
    """
```

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `true` | numpy.ndarray or list | Yes | Ground truth time series values |
| `preds` | numpy.ndarray or list | No | Model predictions (if None, only plots ground truth) |
| `name` | str | No | Output file path (default: './pic/test.pdf') |

### Implementation Details

The function executes the following steps:

1. **Figure Initialization**: Creates a new matplotlib figure [tools.py:89]()
2. **Ground Truth Plotting**: Plots the true values as a line with label "GroundTruth" and linewidth 2 [tools.py:90]()
3. **Prediction Plotting**: If predictions are provided, plots them as a line with label "Prediction" and linewidth 2 [tools.py:91-92]()
4. **Legend Addition**: Adds a legend to distinguish the two series [tools.py:93]()
5. **File Output**: Saves the figure to the specified path with tight bounding box [tools.py:94]()

### Backend Configuration

The visualization module uses the non-interactive 'agg' backend for matplotlib [tools.py:6](), enabling headless rendering on systems without display capabilities (e.g., remote servers, containerized environments). This ensures plots can be generated without requiring X11 or graphical interface support.

```mermaid
graph TB
    subgraph "Matplotlib Backend Configuration"
        Import["import matplotlib.pyplot as plt<br/>tools.py:3"]
        Backend["plt.switch_backend('agg')<br/>tools.py:6"]
        Visual["visual() function<br/>tools.py:85"]
    end
    
    subgraph "Rendering Modes"
        Interactive["Interactive backends<br/>(TkAgg, Qt5Agg, etc.)<br/>❌ Not used"]
        NonInteractive["Non-interactive backend<br/>(agg)<br/>✓ Used for headless rendering"]
    end
    
    subgraph "Execution Environments"
        Server["Remote Server<br/>No display"]
        Container["Docker Container<br/>No X11"]
        Local["Local Machine<br/>Optional display"]
    end
    
    Import --> Backend
    Backend --> NonInteractive
    NonInteractive --> Visual
    
    Visual -.->|"Supports"| Server
    Visual -.->|"Supports"| Container
    Visual -.->|"Supports"| Local
    
    Interactive -.->|"Would fail on"| Server
    Interactive -.->|"Would fail on"| Container
```

**Sources:**
- [tasks/AutoTSF/utils/tools.py:1-6]()

---

## Usage in Experiment Workflow

### Invocation Pattern

The `visual` function is typically called during the testing and prediction phases of the experiment lifecycle. The standard invocation pattern involves:

1. Running model inference to obtain predictions
2. Applying inverse scaling transformation to restore original data scale
3. Converting tensors to NumPy arrays
4. Calling `visual` with appropriate file naming

### File Naming Convention

Visualization outputs follow a structured naming convention that embeds experiment metadata:

```
./results/{model}_{data}_{features}_{seq_len}_{pred_len}/
    real_prediction.pdf
```

Where:
- `{model}`: Model name (e.g., "DLinear")
- `{data}`: Dataset name (e.g., "ETTh1")
- `{features}`: Feature type ("M" for multivariate, "S" for univariate)
- `{seq_len}`: Input sequence length
- `{pred_len}`: Prediction horizon

This convention ensures that each experiment configuration produces uniquely identifiable visualization artifacts.

```mermaid
graph TB
    subgraph "Experiment Configuration"
        Args["args.model<br/>args.data<br/>args.features<br/>args.seq_len<br/>args.pred_len"]
    end
    
    subgraph "Path Construction"
        Setting["setting = f'{model}_{data}_{features}_{seq_len}_{pred_len}'"]
        ResultsDir["results_path = f'./results/{setting}/'"]
        VisName["vis_name = results_path + 'real_prediction.pdf'"]
    end
    
    subgraph "Visualization Generation"
        GetData["Get true and pred arrays"]
        CallVisual["visual(true, preds, name=vis_name)"]
        SavedFile["./results/DLinear_ETTh1_M_96_96/real_prediction.pdf"]
    end
    
    Args --> Setting
    Setting --> ResultsDir
    ResultsDir --> VisName
    VisName --> CallVisual
    GetData --> CallVisual
    CallVisual --> SavedFile
```

**Sources:**
- [tasks/AutoTSF/utils/tools.py:85-95]()

---

## Output Artifacts

### Visual Format

The `visual` function generates PDF files containing line plots with the following characteristics:

**Plot Components:**
- **X-axis**: Time step index (0 to prediction length - 1)
- **Y-axis**: Time series values in original scale (after inverse transformation)
- **Ground Truth Line**: Blue line (default matplotlib color) with label "GroundTruth", linewidth 2
- **Prediction Line**: Orange line (default matplotlib second color) with label "Prediction", linewidth 2
- **Legend**: Positioned automatically by matplotlib to minimize overlap
- **Bounding Box**: Tight layout with minimal whitespace

### Interpretation Guidelines

When examining generated visualizations:

| Visual Pattern | Interpretation | Action |
|----------------|----------------|--------|
| Predictions closely follow ground truth | Good model performance | Review quantitative metrics to confirm |
| Predictions lag behind ground truth | Phase shift or delayed response | Consider adjusting model architecture or features |
| Predictions smoother than ground truth | Over-smoothing, missing high-frequency patterns | Increase model capacity or adjust regularization |
| Predictions more volatile than ground truth | Overfitting or noise amplification | Apply stronger regularization or ensemble methods |
| Systematic offset between curves | Scaling or bias issue | Verify data preprocessing and normalization |

### Multi-Horizon Visualization

When running experiments with multiple prediction horizons (via the `pred_len` parameter loop), separate visualization files are generated for each horizon:

```
./results/{setting}/
    real_prediction_96.pdf    # 96-step ahead predictions
    real_prediction_192.pdf   # 192-step ahead predictions
    real_prediction_336.pdf   # 336-step ahead predictions
    real_prediction_720.pdf   # 720-step ahead predictions
```

This enables horizon-specific performance assessment, as forecasting accuracy typically degrades with longer prediction windows.

**Sources:**
- [tasks/AutoTSF/utils/tools.py:85-95]()

---

## Integration with Experiment Pipeline

### Data Flow Diagram

The following diagram shows how visualization fits into the broader experiment evaluation pipeline:

```mermaid
graph TB
    subgraph "Model Evaluation"
        LoadModel["Load best_model.pth<br/>from checkpoint"]
        LoadTestData["Load test_data<br/>from DataLoader"]
        ForwardPass["model(batch_x, ...)<br/>Generate predictions"]
    end
    
    subgraph "Post-Processing"
        DetachTensor["outputs.detach().cpu().numpy()"]
        InverseScale["scaler.inverse_transform()<br/>Restore original scale"]
        SelectSample["Select sample for visualization<br/>(typically first batch or all)"]
    end
    
    subgraph "Metric Calculation"
        CalcMetrics["Calculate MAE, MSE, RMSE<br/>See metrics.py"]
        AggregateMetrics["Aggregate across batches<br/>Compute mean metrics"]
    end
    
    subgraph "Visualization Generation"
        PrepareArrays["Prepare true and preds arrays"]
        CallVisual["visual(true, preds, name)"]
        SavePDF["Save PDF to results/"]
    end
    
    subgraph "Output Artifacts"
        MetricsJSON["final_info.json<br/>Quantitative metrics"]
        VisualizationPDF["real_prediction.pdf<br/>Qualitative assessment"]
    end
    
    LoadModel --> ForwardPass
    LoadTestData --> ForwardPass
    ForwardPass --> DetachTensor
    DetachTensor --> InverseScale
    InverseScale --> SelectSample
    
    SelectSample --> CalcMetrics
    SelectSample --> PrepareArrays
    
    CalcMetrics --> AggregateMetrics
    AggregateMetrics --> MetricsJSON
    
    PrepareArrays --> CallVisual
    CallVisual --> SavePDF
    SavePDF --> VisualizationPDF
```

**Sources:**
- [tasks/AutoTSF/utils/tools.py:85-95]()

---

## Customization and Extension

### Modifying Plot Appearance

While the default `visual` function provides basic plotting functionality, customizations can be implemented by modifying [tasks/AutoTSF/utils/tools.py:85-95]():

**Common Customizations:**

| Modification | Code Change | Use Case |
|--------------|-------------|----------|
| Figure size | Add `plt.figure(figsize=(width, height))` | Larger plots for presentations |
| Line styles | Change `linewidth` or add `linestyle='--'` | Distinguish multiple series |
| Color scheme | Add `color='red'` to plot calls | Corporate branding or accessibility |
| Grid lines | Add `plt.grid(True)` | Easier value reading |
| Axis labels | Add `plt.xlabel()` and `plt.ylabel()` | Clearer axis semantics |
| Title | Add `plt.title()` | Context identification |
| DPI setting | Change `plt.savefig(..., dpi=300)` | Higher resolution outputs |

### Batch Visualization

The current implementation visualizes a single time series sample. To visualize multiple samples or all test set predictions:

1. Modify the test/predict methods to collect all predictions
2. Loop over samples calling `visual` with indexed filenames
3. Or create subplots showing multiple samples in a single figure

### Alternative Output Formats

The `name` parameter accepts any matplotlib-supported format:

- **PDF**: Vector format, scalable (default: `.pdf`)
- **PNG**: Raster format, web-friendly (`.png`)
- **SVG**: Vector format, web-compatible (`.svg`)
- **EPS**: Vector format, publication-ready (`.eps`)

Simply change the file extension in the `name` parameter to switch formats.

**Sources:**
- [tasks/AutoTSF/utils/tools.py:85-95]()

---

## Visualization Workflow Example

```mermaid
sequenceDiagram
    participant Exp as Exp_Main.test()
    participant Model as DLinear Model
    participant Scaler as StandardScaler
    participant Visual as visual()
    participant FS as File System
    
    Exp->>Model: Forward pass on test batch
    Model-->>Exp: predictions tensor
    Exp->>Exp: detach().cpu().numpy()
    Exp->>Scaler: inverse_transform(predictions)
    Scaler-->>Exp: predictions (original scale)
    Exp->>Scaler: inverse_transform(ground_truth)
    Scaler-->>Exp: ground_truth (original scale)
    
    Exp->>Visual: visual(true, preds, name)
    Visual->>Visual: plt.figure()
    Visual->>Visual: plt.plot(true, label='GroundTruth')
    Visual->>Visual: plt.plot(preds, label='Prediction')
    Visual->>Visual: plt.legend()
    Visual->>FS: plt.savefig(name)
    FS-->>Visual: File written
    Visual-->>Exp: Visualization complete
```

This sequence diagram illustrates the typical flow from model prediction through inverse scaling to final visualization output during the test phase.

**Sources:**
- [tasks/AutoTSF/utils/tools.py:85-95]()
- [tasks/AutoTSF/utils/tools.py:73-82]()

---

## Best Practices

### When to Generate Visualizations

1. **During Development**: Visualize validation set predictions to diagnose training issues
2. **During Evaluation**: Generate test set visualizations for final assessment
3. **For Debugging**: Create plots when metrics indicate unexpected behavior
4. **For Reporting**: Produce publication-quality plots with custom styling

### Performance Considerations

- **Memory**: Plotting large arrays can consume significant memory; consider sampling for very long sequences
- **Disk Space**: PDF files are typically small (tens of KB), but PNG at high DPI can be larger
- **Generation Time**: Matplotlib rendering is fast for typical time series lengths (<10k points), but may slow with millions of points

### Accessibility

- Default matplotlib colors may not be colorblind-friendly; consider using explicit color schemes
- Linewidth 2 provides good visibility on most displays
- PDF format ensures scalability for presentations and publications

**Sources:**
- [tasks/AutoTSF/utils/tools.py:1-6]()
- [tasks/AutoTSF/utils/tools.py:85-95]()

---

