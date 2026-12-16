<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Understanding Results · fetched 2026-11-19 -->

# Understanding Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/run_0/final_info.json](tasks/AutoTSF/run_0/final_info.json)
- [tasks/AutoTSF/utils/metrics.py](tasks/AutoTSF/utils/metrics.py)

</details>



## Purpose and Scope

This document explains how to interpret the output artifacts produced by AutoTSF experiments. It covers the structure and meaning of `final_info.json`, the primary results file, and describes other output artifacts including model checkpoints, training logs, and prediction visualizations. 

For detailed documentation of the individual metrics (MAE, MSE, RMSE, etc.), see [Metrics Reference](#5.6.1). For information on generating and interpreting prediction plots, see [Visualization](#5.6.3). For understanding the training process that produces these results, see [Training Loop (Exp_Main)](#5.4.2).

---

## Output Artifacts Overview

AutoTSF experiments generate four categories of output artifacts located in different directories within the task workspace:

```mermaid
graph TB
    Experiment["experiment.py<br/>Orchestrates multi-horizon evaluation"]
    
    subgraph OutputArtifacts["Output Artifacts"]
        FinalInfo["final_info.json<br/>(root directory)<br/>Aggregated metrics across horizons"]
        
        subgraph ResultsDir["results/ directory"]
            Predictions["pred.npy<br/>Prediction arrays"]
            TrueValues["true.npy<br/>Ground truth arrays"]
            Plots["*.png, *.pdf<br/>Visual plots"]
        end
        
        subgraph CheckpointsDir["checkpoints/ directory"]
            BestModel["best_model.pth<br/>Model state dict"]
            Checkpoint["checkpoint.pth<br/>Last epoch state"]
        end
        
        subgraph LogsDir["logs/ directory"]
            TrainLogs["train.log<br/>Epoch-by-epoch metrics"]
            TBEvents["events.out.tfevents.*<br/>TensorBoard logs"]
        end
    end
    
    Experiment --> FinalInfo
    Experiment --> ResultsDir
    Experiment --> CheckpointsDir
    Experiment --> LogsDir
    
    ExpMain["exp_main.py<br/>Exp_Main class<br/>train(), vali(), test()"]
    
    ExpMain --> BestModel
    ExpMain --> Checkpoint
    ExpMain --> TrainLogs
    ExpMain --> TBEvents
    ExpMain --> Predictions
    ExpMain --> TrueValues
```

**Sources:**
- [tasks/AutoTSF/experiment.py]()
- [tasks/AutoTSF/exp/exp_main.py]()
- Diagram 5 (Data Flow Through AutoTSF Research Pipeline)

---

## Understanding final_info.json Structure

The `final_info.json` file contains aggregated performance metrics across all evaluated prediction horizons. It is written by the `experiment.py` script after completing all horizon evaluations.

### File Structure

```mermaid
graph TB
    FinalInfo["final_info.json"]
    
    DatasetKey["Dataset Name Key<br/>(e.g., 'ETTh1', 'ETTm1')"]
    
    Means["'means' object<br/>Average metrics across horizons"]
    
    MAE["'mae': float<br/>Mean Absolute Error"]
    MSE["'mse': float<br/>Mean Squared Error"]
    RMSE["'rmse': float<br/>Root Mean Squared Error"]
    MAPE["'mape': float<br/>Mean Absolute Percentage Error"]
    MSPE["'mspe': float<br/>Mean Squared Percentage Error"]
    RSE["'rse': float<br/>Root Squared Error"]
    CORR["'corr': float<br/>Correlation Coefficient"]
    
    FinalInfo --> DatasetKey
    DatasetKey --> Means
    Means --> MAE
    Means --> MSE
    Means --> RMSE
    Means --> MAPE
    Means --> MSPE
    Means --> RSE
    Means --> CORR
```

### Example Output

```json
{
  "ETTh1": {
    "means": {
      "mae": 0.43822748214006424,
      "mse": 0.4266631305217743,
      "rmse": 0.6532,
      "mape": 0.0823,
      "mspe": 0.0067,
      "rse": 0.9234,
      "corr": 0.0156
    }
  }
}
```

**Sources:**
- [tasks/AutoTSF/run_0/final_info.json:1]()
- [tasks/AutoTSF/experiment.py]()

---

## Metric Interpretation

The `means` object contains seven metrics calculated by calling the `metric()` function from [tasks/AutoTSF/utils/metrics.py:35-44](). Each metric measures prediction quality from a different perspective:

### Metric Comparison Table

| Metric | Range | Lower is Better | Use Case | Formula Reference |
|--------|-------|-----------------|----------|-------------------|
| **mae** | [0, ∞) | Yes | Absolute error magnitude | [metrics.py:15-16]() |
| **mse** | [0, ∞) | Yes | Squared error magnitude (penalizes large errors) | [metrics.py:19-20]() |
| **rmse** | [0, ∞) | Yes | Same units as data (sqrt of mse) | [metrics.py:23-24]() |
| **mape** | [0, ∞) | Yes | Percentage error (scale-independent) | [metrics.py:27-28]() |
| **mspe** | [0, ∞) | Yes | Squared percentage error | [metrics.py:31-32]() |
| **rse** | [0, ∞) | Yes | Normalized error vs mean baseline | [metrics.py:4-5]() |
| **corr** | [-1, 1] | Higher is Better* | Linear relationship strength | [metrics.py:8-12]() |

\* Note: `corr` is scaled by 0.01 in the implementation, so typical values range from -0.01 to 0.01, with higher values indicating better correlation.

### Interpreting Metric Values

#### Absolute vs Relative Metrics

```mermaid
graph LR
    Metrics["Metrics from final_info.json"]
    
    AbsoluteMetrics["Absolute Metrics<br/>Depend on data scale"]
    RelativeMetrics["Relative Metrics<br/>Scale-independent"]
    
    MAE_MSE_RMSE["mae, mse, rmse<br/>Compare within same dataset"]
    MAPE_MSPE_RSE_CORR["mape, mspe, rse, corr<br/>Compare across datasets"]
    
    Metrics --> AbsoluteMetrics
    Metrics --> RelativeMetrics
    
    AbsoluteMetrics --> MAE_MSE_RMSE
    RelativeMetrics --> MAPE_MSPE_RSE_CORR
```

**Absolute Metrics (mae, mse, rmse):**
- Values depend on the scale and units of the target variable
- For `ETTh1` (Oil Temperature in °C), an `mae` of 0.438 means predictions are off by ~0.44 degrees on average
- Use these to compare models on the same dataset, not across different datasets
- Lower values indicate better performance

**Relative Metrics (mape, mspe):**
- Expressed as proportions of the true values
- An `mape` of 0.0823 means 8.23% average error
- Can compare across datasets with different scales
- Lower values indicate better performance

**Normalized Metrics (rse):**
- Compares prediction error to a naive mean baseline
- Values < 1.0 indicate the model outperforms simply predicting the mean
- The example `rse` of 0.9234 means errors are 92.34% of the mean baseline errors

**Correlation (corr):**
- Measures linear relationship between predictions and ground truth
- Scaled by 0.01 in implementation [metrics.py:12]()
- Values closer to 0.01 (after scaling) indicate stronger positive correlation
- The example `corr` of 0.0156 indicates moderate positive correlation

**Sources:**
- [tasks/AutoTSF/utils/metrics.py:1-45]()
- [tasks/AutoTSF/run_0/final_info.json:1]()

---

## Multi-Horizon Aggregation

The `means` values in `final_info.json` represent averages across multiple prediction horizons. The aggregation process works as follows:

```mermaid
graph TB
    ExperimentPy["experiment.py<br/>Main evaluation loop"]
    
    Horizons["Prediction Horizons<br/>[96, 192, 336, 720]<br/>(default for hourly data)"]
    
    H96["Horizon 96<br/>mae₉₆, mse₉₆, ..."]
    H192["Horizon 192<br/>mae₁₉₂, mse₁₉₂, ..."]
    H336["Horizon 336<br/>mae₃₃₆, mse₃₃₆, ..."]
    H720["Horizon 720<br/>mae₇₂₀, mse₇₂₀, ..."]
    
    ExpMainTest["Exp_Main.test()<br/>Evaluates single horizon<br/>Returns (mae, mse, rmse, ...)"]
    
    MetricFunc["metric(pred, true)<br/>Calculates 7 metrics"]
    
    Aggregation["Aggregation<br/>mean(mae₉₆, mae₁₉₂, mae₃₃₆, mae₇₂₀)<br/>for each metric"]
    
    FinalInfoJSON["final_info.json<br/>{'means': {'mae': ..., 'mse': ...}}"]
    
    ExperimentPy --> Horizons
    Horizons --> H96
    Horizons --> H192
    Horizons --> H336
    Horizons --> H720
    
    H96 --> ExpMainTest
    H192 --> ExpMainTest
    H336 --> ExpMainTest
    H720 --> ExpMainTest
    
    ExpMainTest --> MetricFunc
    MetricFunc --> Aggregation
    
    Aggregation --> FinalInfoJSON
```

### Example Calculation

For a dataset `ETTh1` with horizons [96, 192, 336, 720]:

| Horizon | mae | mse |
|---------|-----|-----|
| 96 | 0.401 | 0.382 |
| 192 | 0.438 | 0.421 |
| 336 | 0.452 | 0.448 |
| 720 | 0.462 | 0.455 |
| **Mean** | **0.438** | **0.427** |

The final `means.mae` value of 0.438 in the example output represents the average across all horizons.

**Sources:**
- [tasks/AutoTSF/experiment.py]()
- [tasks/AutoTSF/exp/exp_main.py]()

---

## Additional Output Artifacts

### Checkpoint Files

Model checkpoints are saved in the `checkpoints/` directory during training:

| File | Purpose | Written By | When |
|------|---------|------------|------|
| `best_model.pth` | State dict of best validation performance | `Exp_Main.train()` | When validation loss improves |
| `checkpoint.pth` | State dict of last epoch | `Exp_Main.train()` | End of training |

Both files contain PyTorch state dictionaries that can be loaded using:
```python
torch.load('checkpoints/best_model.pth')
```

**Sources:**
- [tasks/AutoTSF/exp/exp_main.py]()

### Training Logs

Training progress is logged in the `logs/` directory:

| File | Format | Contents | Updated |
|------|--------|----------|---------|
| `train.log` | Plain text | Epoch number, train loss, validation loss | Every epoch |
| `events.out.tfevents.*` | Binary | TensorBoard event logs | Every batch |

Use TensorBoard to visualize training curves:
```bash
tensorboard --logdir=logs/
```

**Sources:**
- [tasks/AutoTSF/exp/exp_main.py]()

### Prediction Arrays

The `results/` directory contains NumPy arrays of predictions and ground truth:

| File | Shape | Description |
|------|-------|-------------|
| `pred.npy` | (N, pred_len, features) | Model predictions |
| `true.npy` | (N, pred_len, features) | Ground truth values |

Where `N` is the number of test samples, `pred_len` is the prediction horizon, and `features` is the number of variables.

These arrays are generated by `Exp_Main.test()` and saved using the `visual()` function.

**Sources:**
- [tasks/AutoTSF/exp/exp_main.py]()
- [tasks/AutoTSF/utils/tools.py]()

---

## Comparing Experiment Results

### Comparing Different Models

When comparing different model configurations, focus on:

1. **Primary Metrics:** `mae` and `mse` for absolute performance
2. **Relative Performance:** `rse` to compare against baseline
3. **Consistency:** Lower `rmse` vs `mae` ratio indicates fewer extreme errors

### Comparing Across Datasets

When evaluating across different datasets, use scale-independent metrics:

1. **MAPE:** Most interpretable (percentage error)
2. **MSPE:** Penalizes proportional errors
3. **RSE:** Comparison to mean baseline

### Example Comparison

| Dataset | mae | mse | mape | rse | Interpretation |
|---------|-----|-----|------|-----|----------------|
| ETTh1 | 0.438 | 0.427 | 0.082 | 0.923 | Good: beats mean baseline |
| ETTm1 | 0.325 | 0.289 | 0.075 | 0.845 | Better: lower all metrics |
| Custom | 1.234 | 2.456 | 0.065 | 1.105 | Mixed: high absolute error but low MAPE |

The `Custom` dataset has higher absolute errors but lower MAPE, indicating the data has larger magnitude but the model's proportional accuracy is better.

**Sources:**
- [tasks/AutoTSF/utils/metrics.py:1-45]()
- [tasks/AutoTSF/run_0/final_info.json:1]()

---

## Result Interpretation Workflow

```mermaid
graph TB
    Start["Experiment Completes"]
    
    CheckFinal["1. Check final_info.json<br/>Are metrics reasonable?"]
    
    CompareBaseline{"2. Compare rse<br/>< 1.0?"}
    
    CheckMAPE{"3. Check mape<br/>< 10%?"}
    
    ExamineLogs["4. Examine logs/<br/>Check for overfitting"]
    
    ViewPlots["5. View results/*.png<br/>Qualitative assessment"]
    
    LoadArrays["6. Load pred.npy, true.npy<br/>Error analysis"]
    
    Good["Model performs well"]
    NeedTuning["Need hyperparameter tuning"]
    NeedRethink["Need methodology revision"]
    
    Start --> CheckFinal
    CheckFinal --> CompareBaseline
    
    CompareBaseline -->|Yes| CheckMAPE
    CompareBaseline -->|No| NeedRethink
    
    CheckMAPE -->|Yes| ExamineLogs
    CheckMAPE -->|No| NeedTuning
    
    ExamineLogs --> ViewPlots
    ViewPlots --> LoadArrays
    LoadArrays --> Good
```

**Sources:**
- [tasks/AutoTSF/experiment.py]()
- [tasks/AutoTSF/exp/exp_main.py]()
- [tasks/AutoTSF/utils/metrics.py:1-45]()

---

