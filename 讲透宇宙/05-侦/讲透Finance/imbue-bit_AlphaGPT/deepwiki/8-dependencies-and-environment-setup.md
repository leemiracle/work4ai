<!-- source: DeepWiki mcp.deepwiki.com · repo imbue-bit/AlphaGPT · page 8 Dependencies and Environment Setup · fetched 2026-11-12 -->

# Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements-optional.txt](requirements-optional.txt)
- [requirements.txt](requirements.txt)

</details>



This page provides practical guidance for configuring, executing, and interpreting results from the AlphaGPT quantitative trading system. It covers configuration parameters, data requirements, execution workflow, and output interpretation. For architectural details of the system components, see [System Architecture](#2.1). For detailed explanations of the training process, see [Training Loop and Reinforcement Learning](#2.5).

---

## Prerequisites

Before running AlphaGPT, ensure the following dependencies are installed:

| Dependency | Purpose | Version Requirement |
|------------|---------|-------------------|
| `tushare` | Market data acquisition from Tushare API | Latest |
| `pandas` | Data manipulation and time series processing | Latest |
| `numpy` | Numerical operations and array processing | Latest |
| `torch` | Deep learning framework for AlphaGPT model | ≥1.9 with CUDA support recommended |
| `matplotlib` | Visualization of backtest equity curves | Latest |
| `tqdm` | Progress bar display during training | Latest |

The system automatically detects CUDA availability and uses GPU acceleration when possible. CPU execution is supported but significantly slower for training.

**Sources:** [code/main.py:1-11]()

---

## Configuration Parameters

All configuration parameters are defined as global constants at the top of the main script. The following table describes each parameter and its impact on system behavior:

### Core Configuration

| Parameter | Default Value | Description | Impact on Results |
|-----------|--------------|-------------|-------------------|
| `TS_TOKEN` | `'填入 Tushare Token'` | Tushare API authentication token | **Required**: Must be replaced with valid token from tushare.pro |
| `INDEX_CODE` | `'511260.SH'` | Target security code for trading | Determines market data source (ETF/Index/Future) |
| `START_DATE` | `'20150101'` | Training data start date (YYYYMMDD) | Affects historical lookback period |
| `END_DATE` | `'20240101'` | Training data end date (YYYYMMDD) | Defines training set boundary at 80% split |
| `TEST_END_DATE` | `'20250101'` | Complete dataset end date (YYYYMMDD) | Defines out-of-sample test period |

### Training Hyperparameters

| Parameter | Default Value | Description | Tuning Guidance |
|-----------|--------------|-------------|-----------------|
| `BATCH_SIZE` | `1024` | Number of factor expressions generated per iteration | Higher = more exploration but more GPU memory |
| `TRAIN_ITERATIONS` | `400` | Total training iterations | 400-800 typical for convergence |
| `MAX_SEQ_LEN` | `8` | Maximum tokens in generated expression | Lower = simpler formulas, prevents overfitting |
| `COST_RATE` | `0.0005` | Transaction cost (round-trip basis points) | 0.0005 = 5 bps = conservative for ETF/futures |

### System Configuration

| Parameter | Default Value | Description |
|-----------|--------------|-------------|
| `DATA_CACHE_PATH` | `'data_cache_final.parquet'` | Local cache file for market data |
| `DEVICE` | Auto-detected | `cuda` if available, else `cpu` |

**Sources:** [code/main.py:13-26]()

---

## Execution Workflow

The following diagram illustrates the complete execution flow when running `python code/main.py`, showing how configuration parameters flow through each component:

```mermaid
graph TB
    Start["🚀 Script Entry Point<br/>__main__<br/>[main.py:454-459]"]
    
    Config["⚙️ Load Configuration<br/>TS_TOKEN, INDEX_CODE<br/>START_DATE, END_DATE<br/>[main.py:13-26]"]
    
    InitEngine["📊 DataEngine.__init__()<br/>ts.pro_api(TS_TOKEN)<br/>[main.py:104-105]"]
    
    LoadData["🌐 DataEngine.load()<br/>Check cache: DATA_CACHE_PATH<br/>[main.py:106-121]"]
    
    CacheCheck{"Cache<br/>Exists?"}
    
    FetchAPI["📡 pro.fund_daily()<br/>or pro.index_daily()<br/>START_DATE → TEST_END_DATE<br/>[main.py:113-115]"]
    
    ReadCache["📂 pd.read_parquet()<br/>DATA_CACHE_PATH<br/>[main.py:107-108]"]
    
    Features["🔧 Calculate Features<br/>RET, RET5, VOL_CHG<br/>V_RET, TREND<br/>[main.py:134-151]"]
    
    Normalize["📐 Robust Normalization<br/>robust_norm()<br/>Clip [-5, 5]<br/>[main.py:154-167]"]
    
    Split["✂️ Train/Test Split<br/>split_idx = 80%<br/>[main.py:179]"]
    
    InitMiner["🤖 DeepQuantMiner.__init__()<br/>AlphaGPT model<br/>AdamW optimizer<br/>[main.py:184-189]"]
    
    TrainLoop["🔄 DeepQuantMiner.train()<br/>TRAIN_ITERATIONS loops<br/>BATCH_SIZE per iteration<br/>[main.py:298-355]"]
    
    Generate["🎲 Generate Formulas<br/>MAX_SEQ_LEN tokens<br/>Grammar enforcement<br/>[main.py:305-327]"]
    
    Solve["🧮 solve_batch()<br/>Evaluate expressions<br/>Stack-based parser<br/>[main.py:235-245]"]
    
    Backtest["📈 backtest()<br/>OTO returns<br/>Sortino Ratio<br/>COST_RATE applied<br/>[main.py:246-297]"]
    
    Update["📊 Policy Gradient<br/>AdamW step<br/>Loss = -log_prob * advantage<br/>[main.py:348-353]"]
    
    FinalCheck["✅ final_reality_check()<br/>OOS validation<br/>split_idx → end<br/>[main.py:370-452]"]
    
    Visualize["📊 Plot Results<br/>strategy_performance.png<br/>matplotlib output<br/>[main.py:438-451]"]
    
    Start --> Config
    Config --> InitEngine
    InitEngine --> LoadData
    LoadData --> CacheCheck
    
    CacheCheck -->|"No"| FetchAPI
    CacheCheck -->|"Yes"| ReadCache
    
    FetchAPI --> Features
    ReadCache --> Features
    
    Features --> Normalize
    Normalize --> Split
    Split --> InitMiner
    InitMiner --> TrainLoop
    
    TrainLoop --> Generate
    Generate --> Solve
    Solve --> Backtest
    Backtest --> Update
    Update -->|"Next Iteration"| Generate
    Update -->|"After TRAIN_ITERATIONS"| FinalCheck
    
    FinalCheck --> Visualize
    Visualize --> End["🎯 Complete"]
```

**Sources:** [code/main.py:454-459](), [code/main.py:103-181](), [code/main.py:183-189](), [code/main.py:298-355](), [code/main.py:370-452]()

---

## Data Requirements and Preparation

### Tushare Token Setup

The `TS_TOKEN` parameter must be configured before execution:

1. Register at https://tushare.pro
2. Obtain API token from account settings
3. Replace `'填入 Tushare Token'` in [code/main.py:13]() with your token

### Supported Security Types

The `DataEngine` class automatically detects security type based on `INDEX_CODE` suffix and calls the appropriate API:

| Security Type | Code Pattern | API Method | Example |
|--------------|--------------|------------|---------|
| ETF | `.SH` or `.SZ` | `pro.fund_daily()` | `511260.SH` (利率债ETF) |
| Index | `.SH` or `.SZ` | `pro.index_daily()` (fallback) | `000300.SH` (沪深300) |
| Future | Other patterns | Not implemented in current version | - |

**Sources:** [code/main.py:111-115]()

### Data Caching Mechanism

```mermaid
flowchart LR
    subgraph First["First Execution"]
        direction TB
        F1["Check DATA_CACHE_PATH"]
        F2["File not found"]
        F3["Call Tushare API<br/>pro.fund_daily()"]
        F4["df.to_parquet()<br/>Save cache"]
        
        F1 --> F2
        F2 --> F3
        F3 --> F4
    end
    
    subgraph Subsequent["Subsequent Executions"]
        direction TB
        S1["Check DATA_CACHE_PATH"]
        S2["File exists"]
        S3["pd.read_parquet()<br/>Load instantly"]
        
        S1 --> S2
        S2 --> S3
    end
    
    First -.->|"Creates cache"| Subsequent
```

To force refresh data, delete `data_cache_final.parquet` before execution.

**Sources:** [code/main.py:107-121]()

### Feature Engineering Pipeline

The `DataEngine.load()` method transforms raw OHLCV data into normalized features through the following stages:

| Stage | Input | Operation | Output Feature |
|-------|-------|-----------|----------------|
| 1 | `close` prices | Daily return: `(close[t] - close[t-1]) / close[t-1]` | `RET` |
| 2 | `close` prices | 5-day return: `pct_change(5)` | `RET5` |
| 3 | `vol`, `vol_ma20` | Volume change: `vol / vol_ma20 - 1` | `VOL_CHG` |
| 4 | `RET`, `VOL_CHG` | Volume-weighted return: `RET * (VOL_CHG + 1)` | `V_RET` |
| 5 | `close`, `ma60` | Trend: `close / ma60 - 1` | `TREND` |
| 6 | All features | Robust normalization: `(x - median) / MAD`, clip[-5,5] | Normalized tensors |

The robust normalization function prevents outlier contamination:

```python
def robust_norm(x):
    median = np.nanmedian(x)
    mad = np.nanmedian(np.abs(x - median)) + 1e-6
    res = (x - median) / mad
    return np.clip(res, -5, 5).astype(np.float32)
```

**Sources:** [code/main.py:128-167]()

### Target Variable Construction

The system uses **Open-to-Open (OTO) returns** to align with realistic execution:

```
target_oto_ret[t] = (open[t+2] - open[t+1]) / open[t+1]
```

This means:
- Signal generated at close of day `t`
- Order placed at open of day `t+1`
- Position closed at open of day `t+2`

**Sources:** [code/main.py:169-174]()

---

## Running the System

### Basic Execution

Execute the main script from the repository root:

```bash
python code/main.py
```

### Expected Console Output

```mermaid
sequenceDiagram
    participant Console
    participant Script as "main.py"
    
    Script->>Console: "🌐 Fetching 511260.SH..." (if no cache)
    Script->>Console: "511260.SH Data Ready. Normalization Fixed."
    Script->>Console: "Training for Stable Profit... MAX_LEN=8"
    
    loop Training Progress
        Script->>Console: "Valid: 85.2% | BestSortino: 2.34"
    end
    
    Script->>Console: "=========================================="
    Script->>Console: "FINAL CHECK (Out-of-Sample)"
    Script->>Console: "Strategy Formula: MA20(ADD(RET,VOL_CHG))"
    Script->>Console: "Test Period: 2024-01-01 ~ 2025-01-01"
    Script->>Console: "Ann. Return: 15.23%"
    Script->>Console: "Sharpe Ratio: 1.85"
    Script->>Console: "Max Drawdown: 8.45%"
    Script->>Console: "Calmar Ratio: 1.80"
    Script->>Console: "Chart saved to 'strategy_performance.png'"
```

**Sources:** [code/main.py:180](), [code/main.py:299](), [code/main.py:355](), [code/main.py:371-452]()

### Training Progress Indicators

During training, the progress bar displays two key metrics:

| Metric | Meaning | Healthy Range |
|--------|---------|---------------|
| `Valid` | Percentage of generated formulas that parse successfully | 70%-90% |
| `BestSortino` | Best Sortino Ratio found so far in training set | 1.5-3.0 for tradable strategies |

If `Valid` drops below 50%, the grammar enforcement may be too restrictive. If `BestSortino` stays negative, consider increasing `TRAIN_ITERATIONS` or adjusting `MAX_SEQ_LEN`.

**Sources:** [code/main.py:355]()

---

## Interpreting Results

### Performance Metrics Definitions

The `final_reality_check()` function computes the following metrics on out-of-sample data:

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| **Ann. Return** | `equity[-1] ^ (252/len(equity)) - 1` | Annualized percentage return |
| **Ann. Volatility** | `std(daily_ret) * sqrt(252)` | Annualized standard deviation of returns |
| **Sharpe Ratio** | `(ann_ret - 0.02) / vol` | Risk-adjusted return (assuming 2% risk-free rate) |
| **Max Drawdown** | `max(1 - equity / cummax(equity))` | Largest peak-to-trough decline |
| **Calmar Ratio** | `ann_ret / max_drawdown` | Return per unit of drawdown risk |

**Sources:** [code/main.py:418-428]()

### Strategy Formula Decoding

The best discovered formula is displayed in prefix notation. For example:

```
MA20(ADD(RET,VOL_CHG))
```

This reads as:
1. `RET` - Daily return feature
2. `VOL_CHG` - Volume change feature  
3. `ADD(RET, VOL_CHG)` - Sum of return and volume signal
4. `MA20(...)` - 20-day weighted moving average of the combined signal

The `DeepQuantMiner.decode()` method recursively parses token sequences into human-readable expressions.

**Sources:** [code/main.py:357-368](), [code/main.py:375]()

### Visualization Output

The system generates `strategy_performance.png` containing:

- **Strategy Equity Curve**: Cumulative returns using the generated formula
- **Benchmark Equity Curve**: Buy-and-hold returns of the target security
- **Title Annotation**: Summary of Ann. Return and Sharpe Ratio

The chart uses the `bmh` matplotlib style for professional presentation.

**Sources:** [code/main.py:438-452]()

---

## Configuration Scenarios

### Scenario 1: High-Frequency ETF Trading

```python
INDEX_CODE = '511260.SH'      # Interest rate bond ETF (low volatility)
COST_RATE = 0.0003            # 3 bps (ETF transaction costs)
MAX_SEQ_LEN = 6               # Simpler formulas for stability
TRAIN_ITERATIONS = 600        # More training for subtle patterns
```

**Rationale:** Bond ETFs have lower volatility and require careful cost management. Shorter formulas reduce overfitting risk.

### Scenario 2: High Volatility Index

```python
INDEX_CODE = '000905.SH'      # CSI 500 (mid-cap index)
COST_RATE = 0.0010            # 10 bps (conservative for index futures)
MAX_SEQ_LEN = 10              # More complex formulas for capture regimes
TRAIN_ITERATIONS = 400        # Standard training
```

**Rationale:** Higher volatility allows more complex strategies. Increased cost assumption accounts for slippage.

### Scenario 3: Research Mode (CPU)

```python
BATCH_SIZE = 256              # Reduce for CPU memory
TRAIN_ITERATIONS = 100        # Quick prototyping
MAX_SEQ_LEN = 6               # Faster evaluation
```

**Rationale:** Reduced computational requirements for testing on CPU-only machines.

**Sources:** [code/main.py:13-26]()

---

## Grammar Enforcement in Practice

The `get_strict_mask()` method ensures all generated expressions are syntactically valid by tracking "open slots" in the parsing stack:

```mermaid
stateDiagram-v2
    [*] --> CheckSlots: "For each token position"
    
    CheckSlots --> Done: "open_slots == 0"
    CheckSlots --> MustFeature: "open_slots >= remaining_steps"
    CheckSlots --> CanChoose: "otherwise"
    
    Done --> [*]: "Pad with first feature"
    
    MustFeature --> EmitFeature: "Only allow FEATURES<br/>(arity=0)"
    MustFeature --> DecrementSlots: "open_slots -= 1"
    
    CanChoose --> EmitFeatureOrOp: "Allow FEATURES or OPS<br/>(mask both valid)"
    EmitFeatureOrOp --> UpdateSlots: "open_slots += (arity - 1)"
    
    EmitFeature --> [*]
    DecrementSlots --> [*]
    UpdateSlots --> [*]
```

**Key Insight:** If remaining sequence length cannot fill all open operator slots, the system forces feature selection to prevent incomplete expressions.

**Sources:** [code/main.py:191-207](), [code/main.py:319-326]()

---

## Operator and Feature Vocabulary

The complete token vocabulary is defined in `VOCAB`, combining features and operators:

### Feature Tokens (Indices 0-4)

| Index | Name | Source |
|-------|------|--------|
| 0 | `RET` | `feat_data[0]` |
| 1 | `RET5` | `feat_data[1]` |
| 2 | `VOL_CHG` | `feat_data[2]` |
| 3 | `V_RET` | `feat_data[3]` |
| 4 | `TREND` | `feat_data[4]` |

### Operator Tokens (Indices 5+)

| Index | Name | Arity | Operation |
|-------|------|-------|-----------|
| 5 | `ADD` | 2 | `x + y` |
| 6 | `SUB` | 2 | `x - y` |
| 7 | `MUL` | 2 | `x * y` |
| 8 | `DIV` | 2 | `x / (y + ε*sign(y))` |
| 9 | `NEG` | 1 | `-x` |
| 10 | `ABS` | 1 | `abs(x)` |
| 11 | `SIGN` | 1 | `sign(x)` |
| 12 | `DELTA5` | 1 | `x - delay(x, 5)` |
| 13 | `MA20` | 1 | `decay_linear(x, 20)` |
| 14 | `STD20` | 1 | `zscore(x, 20)` |
| 15 | `TS_RANK20` | 1 | `zscore(x, 20)` |

**Sources:** [code/main.py:60-79]()

---

## Troubleshooting

### Issue: "未获取到数据，请检查Token或代码是否正确"

**Cause:** Invalid `TS_TOKEN` or unsupported `INDEX_CODE`

**Solution:**
1. Verify token at https://tushare.pro
2. Check security code format (must end with `.SH` or `.SZ`)
3. Ensure date range contains valid trading days

### Issue: Very Low Valid Percentage (<50%)

**Cause:** Grammar enforcement too restrictive or model not converging

**Solution:**
1. Increase `MAX_SEQ_LEN` to allow more flexibility
2. Increase `TRAIN_ITERATIONS` for better exploration
3. Check that `FEATURES` and `OPS_CONFIG` match model vocabulary

### Issue: Negative Best Sortino Throughout Training

**Cause:** Poor signal quality or excessive transaction costs

**Solution:**
1. Reduce `COST_RATE` if overly conservative
2. Increase `BATCH_SIZE` for more diverse exploration
3. Extend training period via `START_DATE`

### Issue: CUDA Out of Memory

**Cause:** Insufficient GPU memory for `BATCH_SIZE`

**Solution:**
1. Reduce `BATCH_SIZE` (try 512 or 256)
2. Reduce `MAX_SEQ_LEN` to decrease memory per expression
3. Use `DEVICE = torch.device("cpu")` as fallback

**Sources:** [code/main.py:117-118](), [code/main.py:25-26](), [code/main.py:19-22]()

---

## Output Files

| File | Content | Location |
|------|---------|----------|
| `data_cache_final.parquet` | Cached market data from Tushare API | Repository root |
| `strategy_performance.png` | Out-of-sample equity curve visualization | Repository root |

Both files are overwritten on each execution. To preserve results, rename or move files before re-running.

**Sources:** [code/main.py:24](), [code/main.py:451]()

---

## Summary Checklist

Before running AlphaGPT, verify:

- [ ] `TS_TOKEN` configured with valid Tushare API token
- [ ] `INDEX_CODE` set to target security (format: `XXXXXX.SH/SZ`)
- [ ] Date range (`START_DATE`, `END_DATE`, `TEST_END_DATE`) covers sufficient history
- [ ] `COST_RATE` appropriate for target security type
- [ ] Sufficient disk space for `data_cache_final.parquet` (~50MB typical)
- [ ] GPU available for faster training (optional but recommended)

After execution:

- [ ] Review `Valid` percentage during training (target: 70-90%)
- [ ] Check `BestSortino` is positive and > 1.0 for practical strategies
- [ ] Examine out-of-sample Sharpe Ratio (target: > 1.0)
- [ ] Inspect `strategy_performance.png` for overfitting signs (erratic equity curve)
- [ ] Decode strategy formula for interpretability

**Sources:** [code/main.py:13-26](), [code/main.py:355](), [code/main.py:430-435]()

---

