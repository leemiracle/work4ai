<!-- source: DeepWiki mcp.deepwiki.com · repo shiyu-coder/Kronos · page 6 Examples and Tutorials · fetched 2026-11-12 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prediction_batch_example.py](examples/prediction_batch_example.py)
- [examples/prediction_cn_markets_day.py](examples/prediction_cn_markets_day.py)
- [examples/prediction_example.py](examples/prediction_example.py)

</details>



This page provides an overview of practical examples and tutorials for using Kronos across different scenarios: from basic inference with pre-trained models to fine-tuning on custom datasets and production deployment. The examples demonstrate complete workflows including data preparation, model configuration, prediction generation, and performance evaluation.

## Tutorial Categories

Kronos examples are organized into several main categories:

| Category | Purpose | Key Examples |
|----------|---------|--------------|
| **Batch Prediction** | Efficient parallel prediction on multiple time series | [examples/prediction_batch_example.py:67-72]() |
| **Fine-tuning on Custom Data** | Adapting models to proprietary datasets via CSV pipeline | `finetune_csv/train_sequential.py` |
| **A-Share Market Prediction** | Working with Chinese market data using Qlib or AKShare | [examples/prediction_cn_markets_day.py:22-32]() |
| **Financial Data Handling** | Best practices for timestamps, normalization, and features | [examples/prediction_example.py:48-69]() |
| **Market Analysis Tools** | Multi-dimensional factor analysis and GUI interfaces | `prediction_new_GUI.py`, `run_backtest_kronos.py` |

Each category is covered in detail in the corresponding subsection of this chapter.

**Sources:** [README.md:85-150](), [examples/prediction_batch_example.py:1-72](), [examples/prediction_cn_markets_day.py:1-32]()

## Common Workflow Patterns

All Kronos prediction workflows follow a consistent architecture, regardless of the specific use case:

**Workflow Diagram: End-to-End Prediction Pipeline**

```mermaid
graph TD
    A["Load Pre-trained Models<br/>from Hugging Face"] --> B["Instantiate KronosPredictor"]
    B --> C["Prepare Input Data<br/>OHLCV + Timestamps"]
    C --> D["Generate Predictions<br/>Auto-regressive Inference"]
    D --> E["Post-process Results<br/>Denormalization / Price Limits"]
    E --> F["Evaluate/Visualize"]
    
    subgraph "Core Code Entities"
        G["KronosTokenizer.from_pretrained()"]
        H["Kronos.from_pretrained()"]
        I["KronosPredictor()"]
        J["predictor.predict() / predict_batch()"]
        K["apply_price_limits() / plot_result()"]
    end
    
    A --> G
    A --> H
    B --> I
    D --> J
    E --> K
```

**Sources:** [examples/prediction_example.py:41-69](), [examples/prediction_cn_markets_day.py:118-140](), [examples/prediction_batch_example.py:41-72]()

## Model Zoo and Pre-trained Models

Kronos provides four pre-trained model sizes, all available on Hugging Face Hub:

| Model Name | Parameters | Context Length | Tokenizer | Hugging Face Path |
|------------|------------|----------------|-----------|-------------------|
| `Kronos-mini` | 4.1M | 2048 | `Kronos-Tokenizer-2k` | `NeoQuasar/Kronos-mini` |
| `Kronos-small` | 24.7M | 512 | `Kronos-Tokenizer-base` | `NeoQuasar/Kronos-small` |
| `Kronos-base` | 102.3M | 512 | `Kronos-Tokenizer-base` | `NeoQuasar/Kronos-base` |
| `Kronos-large` | 499.2M | 512 | `Kronos-Tokenizer-base` | Not publicly available |

**Model Loading Pattern**

All examples use the same pattern to load models and instantiate the predictor:

```mermaid
graph LR
    A["KronosTokenizer.from_pretrained<br/>'NeoQuasar/Kronos-Tokenizer-base'"] --> C["KronosPredictor<br/>model, tokenizer, device, max_context"]
    B["Kronos.from_pretrained<br/>'NeoQuasar/Kronos-small'"] --> C
    C --> D["predict() or predict_batch()"]
```

The `max_context` parameter should match the model's context length specification (typically 512 for small/base models).

**Sources:** [README.md:74-82](), [examples/prediction_example.py:41-46](), [examples/prediction_batch_example.py:42-46]()

## Inference Modes

Kronos supports two primary inference modes for different use cases:

**Inference Mode Comparison**

```mermaid
graph TD
    subgraph "Single Series Prediction"
        A1["predictor.predict()"] --> A2["Input: 1 DataFrame"]
        A2 --> A3["Output: 1 DataFrame"]
        A3 --> A4["Use Case: Interactive forecasting"]
    end
    
    subgraph "Batch Prediction"
        B1["predictor.predict_batch()"] --> B2["Input: List of DataFrames"]
        B2 --> B3["GPU Parallel Processing"]
        B3 --> B4["Output: List of DataFrames"]
        B4 --> B5["Use Case: Large-scale backtesting"]
    end
```

### Single Prediction: `predictor.predict()`

Used for forecasting a single time series. Accepts these key parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `df` | pandas.DataFrame | Yes | Historical OHLCV data with columns `['open', 'high', 'low', 'close']`. [examples/prediction_example.py:55]() |
| `x_timestamp` | pandas.Series | Yes | Timestamps corresponding to historical data [examples/prediction_example.py:56]() |
| `y_timestamp` | pandas.Series | Yes | Future timestamps to predict [examples/prediction_example.py:57]() |
| `pred_len` | int | Yes | Number of future steps to forecast [examples/prediction_example.py:53]() |
| `T` | float | No | Temperature for sampling (default: 1.0) [examples/prediction_example.py:65]() |
| `top_p` | float | No | Nucleus sampling probability (default: 0.9) [examples/prediction_example.py:66]() |
| `sample_count` | int | No | Number of samples to generate and average (default: 1) [examples/prediction_example.py:67]() |

### Batch Prediction: `predictor.predict_batch()`

Used for parallel prediction on multiple time series. Requires:
- All series must have the same `lookback` length.
- All series must have the same `pred_len`.
- Input is provided as lists: `df_list`, `x_timestamp_list`, `y_timestamp_list`.
- Returns a list of prediction DataFrames in the same order.

**Sources:** [examples/prediction_example.py:52-69](), [examples/prediction_batch_example.py:67-72]()

## Data Requirements and Formats

### Required Data Format

All prediction methods expect pandas DataFrames with specific column structure:

**Mandatory Columns:**
- `open`, `high`, `low`, `close`: Standard price data.
- `volume`, `amount`: Trading activity (amount is auto-calculated if missing in some scripts). [examples/prediction_cn_markets_day.py:101-103]()

**Timestamps:**
- Must be provided separately as `x_timestamp` (historical) and `y_timestamp` (future).
- Should be pandas Series with datetime-like values.
- Typically parsed using `pd.to_datetime()`. [examples/prediction_example.py:50]()

### Data Preparation Workflow

**Data Loading and Windowing Process**

```mermaid
graph TD
    A["Raw CSV or AKShare<br/>ak.stock_zh_a_hist"] --> B["pd.read_csv() / fetch"]
    B --> C["Parse Timestamps<br/>pd.to_datetime()"]
    C --> D["Define Windows<br/>lookback=400, pred_len=120"]
    D --> E["Slice Historical Data<br/>x_df = df.iloc[-LOOKBACK:]"]
    E --> F["Slice Timestamps<br/>x_timestamp = df.iloc[-LOOKBACK:]['date']"]
    F --> G["Define Future Timestamps<br/>pd.bdate_range()"]
    G --> H["Call predictor.predict()"]
```

**Example Code Pattern:**

```python
# Load and parse data
df = pd.read_csv("./data/XSHG_5min_600977.csv")
df['timestamps'] = pd.to_datetime(df['timestamps'])

# Define windows
lookback = 400
pred_len = 120

# Prepare inputs
x_df = df.loc[:lookback-1, ['open', 'high', 'low', 'close', 'volume', 'amount']]
x_timestamp = df.loc[:lookback-1, 'timestamps']
y_timestamp = df.loc[lookback:lookback+pred_len-1, 'timestamps']
```

**Sources:** [examples/prediction_example.py:49-57](), [examples/prediction_cn_markets_day.py:112-116]()

## Market-Specific Logic

### A-Share Price Limits
For Chinese markets, the `apply_price_limits` function in `prediction_cn_markets_day.py` demonstrates how to clip predicted prices to a ±10% range relative to the previous close to maintain realistic forecasts.

**Sources:** [examples/prediction_cn_markets_day.py:118-140]()

## Visualization Patterns

Both examples include custom plotting functions that align predicted data with ground truth:

- `plot_prediction`: Standard comparison of Price and Volume. [examples/prediction_example.py:8-38]()
- `plot_result`: Historical vs Predicted line chart. [examples/prediction_cn_markets_day.py:143-157]()

## Summary of Tutorials

- **[Batch Prediction Tutorial](#6.1)**: Efficiently run inference on multiple symbols.
- **[Fine-tuning on Custom Data](#6.2)**: Adapt Kronos to your own CSV datasets.
- **[A-Share Market Prediction](#6.3)**: Use AKShare and price-limit logic for Chinese stocks.
- **[Working with Financial Data](#6.4)**: Handling OHLCV, volumes, and business day calendars.
- **[AKShare Integration and Market Analysis](#6.5)**: Advanced analysis using `EnhancedMarketFactorAnalyzer` and GUI tools.

**Sources:** [examples/prediction_batch_example.py:58-72](), [examples/prediction_cn_markets_day.py:159-198]()

---

