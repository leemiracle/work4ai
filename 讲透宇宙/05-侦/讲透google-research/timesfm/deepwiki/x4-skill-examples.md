<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · extra page Skill Examples · fetched 2026-11-24 -->

# Skill Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py](timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py)
- [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py](timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py)
- [timesfm-forecasting/examples/global-temperature/generate_gif.py](timesfm-forecasting/examples/global-temperature/generate_gif.py)
- [timesfm-forecasting/examples/global-temperature/output/forecast_output.csv](timesfm-forecasting/examples/global-temperature/output/forecast_output.csv)
- [timesfm-forecasting/examples/global-temperature/output/forecast_output.json](timesfm-forecasting/examples/global-temperature/output/forecast_output.json)
- [timesfm-forecasting/examples/global-temperature/output/forecast_visualization.png](timesfm-forecasting/examples/global-temperature/output/forecast_visualization.png)
- [timesfm-forecasting/examples/global-temperature/run_forecast.py](timesfm-forecasting/examples/global-temperature/run_forecast.py)
- [timesfm-forecasting/examples/global-temperature/visualize_forecast.py](timesfm-forecasting/examples/global-temperature/visualize_forecast.py)

</details>



## Purpose and Scope

This page provides full technical documentation for the bundled example pipelines provided in the `timesfm-forecasting` agent skill package (`timesfm-forecasting/examples/`). These examples demonstrate real-world zero-shot forecasting, anomaly detection, and exogenous covariate modeling using TimesFM. Specifically, we examine three core examples:
1. **Global Temperature Anomaly Forecasting** (`global-temperature/`) — End-to-end point and quantile forecasting using NOAA GISTEMP data, including visualization and animated GIF generation [timesfm-forecasting/examples/global-temperature/run_forecast.py:1-168](), [timesfm-forecasting/examples/global-temperature/visualize_forecast.py:1-125](), [timesfm-forecasting/examples/global-temperature/generate_gif.py:1-248]().
2. **Two-Phase Anomaly Detection** (`anomaly-detection/`) — Combining historical context Z-score analysis with TimesFM forecast prediction intervals [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:1-164]().
3. **Retail Covariates / XReg Forecasting** (`covariates-forecasting/`) — Multi-store synthetic retail sales forecasting incorporating pricing, promotions, and holidays [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:1-129]().

---

## 1. Global Temperature Anomaly Forecasting (`global-temperature`)

The global temperature example forecasts monthly land-ocean temperature anomalies using historical NOAA GISTEMP observations [timesfm-forecasting/examples/global-temperature/run_forecast.py:1-168](). It executes an inference run via `run_forecast.py`, writes structured CSV and JSON outputs [timesfm-forecasting/examples/global-temperature/output/forecast_output.csv:1-13](), [timesfm-forecasting/examples/global-temperature/output/forecast_output.json:1-188](), generates a publication-quality fan chart via `visualize_forecast.py` [timesfm-forecasting/examples/global-temperature/visualize_forecast.py:1-125](), and produces an animated evolution GIF via `generate_gif.py` [timesfm-forecasting/examples/global-temperature/generate_gif.py:1-248]().

### Pipeline Execution Flow

```mermaid
graph TD
    DataSource["NOAA GISTEMP Data Source"] --> CSVFile["temperature_anomaly.csv"]
    CSVFile --> RunForecastPy["run_forecast.py"]
    RunForecastPy -->| "timesfm.TimesFM_2p5_200M_torch.from_pretrained()" | ModelInst["TimesFM Model Instance"]
    ModelInst -->| "model.compile()" | ForecastCfg["ForecastConfig Execution Context"]
    ForecastCfg -->| "model.forecast()" | ForecastArrays["Point and Quantile Arrays"]
    ForecastArrays --> OutputFiles["forecast_output.csv & forecast_output.json"]
    OutputFiles --> VizPy["visualize_forecast.py"]
    VizPy --> VizPng["forecast_visualization.png"]
    OutputFiles --> GifPy["generate_gif.py"]
    GifPy --> GifOut["forecast_animation.gif"]

    classDef default stroke:#000,fill:none;
```
*Sources: [timesfm-forecasting/examples/global-temperature/run_forecast.py:21-131](), [timesfm-forecasting/examples/global-temperature/visualize_forecast.py:32-118](), [timesfm-forecasting/examples/global-temperature/generate_gif.py:157-234]()*

### Implementation Details

1. **Data Ingestion & Preparation**: `run_forecast.py` loads `temperature_anomaly.csv`, parses date columns, and extracts the target series into a 1D `numpy.float32` array (`anomaly_c`) representing 36 months of historical observations [timesfm-forecasting/examples/global-temperature/run_forecast.py:21-37]().
2. **Model Loading & Compilation**: The script initializes `timesfm.TimesFM_2p5_200M_torch` from Hugging Face weights and compiles the graph using a `timesfm.ForecastConfig` object specifying a context length of `512`, a horizon of `12`, input normalization (`normalize_inputs=True`), continuous quantiles (`use_continuous_quantile_head=True`), and quantile crossing corrections (`fix_quantile_crossing=True`) [timesfm-forecasting/examples/global-temperature/run_forecast.py:42-52]().
3. **Inference**: Calling `model.forecast(horizon=12, inputs=[input_series])` yields point forecasts and experimental quantile tensors of shapes `(1, horizon)` and `(1, horizon, num_quantiles)` respectively [timesfm-forecasting/examples/global-temperature/run_forecast.py:58-64]().
4. **Visualization & Animation**: 
   - `visualize_forecast.py` reads `forecast_output.json` and plots historical data alongside 60% and 80% confidence interval bands (`fill_between` using quantiles `q10`, `q20`, `q80`, and `q90`), outputting `forecast_visualization.png` [timesfm-forecasting/examples/global-temperature/visualize_forecast.py:33-118]().
   - `generate_gif.py` creates multi-step frame captures showing how forecasts evolve over expanding historical windows, compiling them into `forecast_animation.gif` using `PIL.Image` [timesfm-forecasting/examples/global-temperature/generate_gif.py:26-234]().

Sources: [timesfm-forecasting/examples/global-temperature/run_forecast.py:1-168](), [timesfm-forecasting/examples/global-temperature/visualize_forecast.py:1-125](), [timesfm-forecasting/examples/global-temperature/generate_gif.py:1-248]()

---

## 2. Two-Phase Anomaly Detection (`anomaly-detection`)

The anomaly detection example (`detect_anomalies.py`) implements a hybrid methodology separating historical context evaluation from future horizon anomaly classification [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:1-15]().

### Anomaly Detection Architecture

```mermaid
graph TD
    subgraph Phase1 ["Phase 1: Context Anomaly Detection"]
        CtxVals["Historical Context Values"] --> PolyFit["detect_context_anomalies() np.polyfit"]
        PolyFit --> ResComp["Compute Residuals & Residual StdDev"]
        ResComp --> ZCalc["Calculate Z-Scores"]
        ZCalc --> Classify1["Classify: CRITICAL >= 3.0, WARNING >= 2.0"]
    end

    subgraph Phase2 ["Phase 2: Forecast Horizon Anomaly Detection"]
        SynFut["build_synthetic_future()"] --> InjectAnom["Inject Anomalies at Indices 3, 8, 11"]
        InjectAnom --> QuantPI["detect_forecast_anomalies() TimesFM Quantiles"]
        QuantPI --> Classify2["Check against q10-q90 (CRITICAL) & q20-q80 (WARNING)"]
    end

    Phase1 --> Phase2

    classDef default stroke:#000,fill:none;
```
*Sources: [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:50-164]()*

### Technical Implementation

- **Phase 1 (`detect_context_anomalies`)**: Fits a 1D linear regression via `np.polyfit` over context observations, calculates residuals (`values - trend_line`), and derives standard deviation `res_std`. Absolute Z-scores exceeding `CRITICAL_Z = 3.0` or `WARNING_Z = 2.0` flag severe historical anomalies (e.g., the September 2023 spike) [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:50-90]().
- **Phase 2 (`detect_forecast_anomalies`)**: Generates a synthetic 12-month future series with injected anomalies at indices `3` (+0.7 spike), `8` (-0.65 dip), and `11` (+0.45 spike) [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:98-119](). It classifies each forecast point based on whether actual values fall outside the model's 80% prediction interval (`q10` to `q90` for `CRITICAL`) or 60% interval (`q20` to `q80` for `WARNING`) [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:121-164]().

Sources: [timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:1-164]()

---

## 3. Retail Covariates / XReg Forecasting (`covariates-forecasting`)

The covariates example (`demo_covariates.py`) demonstrates exogenous variable integration across multiple entities (stores) using synthetic weekly retail sales data [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:1-26]().

### Covariate Data Flow & Decomposition

```mermaid
graph TD
    GenSales["generate_sales_data()"] --> BaseTrend["Base Sales Trend & Seasonality"]
    GenSales --> ExogCov["Exogenous Covariates: Price, Promotion, Holiday, DOW"]
    BaseTrend --> CombinedSales["Combined Store Sales (Base + Covariate Effects)"]
    ExogCov --> CombinedSales
    CombinedSales --> VisGrid["create_visualization() 2x2 Grid"]
    VisGrid --> ExportData["Compact CSV (108 rows) & Metadata JSON"]

    classDef default stroke:#000,fill:none;
```
*Sources: [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:49-129]()*

### Key Design Aspects

- **Component Decomp**: Generates baseline sales alongside additive price, promotion, and holiday effects, enabling isolated visibility into what sales would look like without exogenous regressors [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:49-114]().
- **Variable Shadowing Prevention**: Employs per-store array accumulation (`prices_by_store`, `promos_by_store`, etc.) prior to assembling the final covariates dictionary to prevent bugs where loop variables overwrite shared references across stores [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:76-128]().
- **Multi-Panel Visualization**: Generates a 2x2 layout sharing a common week x-axis (weeks 0–23 for context, weeks 24–35 for forecast horizon) to illustrate store sales curves, price covariate trajectories, and stacked covariate effect decompositions [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:132-142]().

Sources: [timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:1-129]()

---

