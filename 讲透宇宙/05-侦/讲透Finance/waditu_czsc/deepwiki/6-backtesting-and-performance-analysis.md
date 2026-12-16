<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 6 Backtesting and Performance Analysis · fetched 2026-11-12 -->

# Backtesting and Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [czsc/__init__.py](czsc/__init__.py)
- [czsc/traders/performance.py](czsc/traders/performance.py)
- [czsc/traders/rwc.py](czsc/traders/rwc.py)
- [czsc/traders/weight_backtest.py](czsc/traders/weight_backtest.py)
- [czsc/utils/__init__.py](czsc/utils/__init__.py)
- [czsc/utils/cross.py](czsc/utils/cross.py)
- [test/test_utils.py](test/test_utils.py)

</details>



## Purpose and Scope

This page documents the comprehensive backtesting framework in CZSC, which evaluates trading strategies by simulating historical performance from position weight sequences. The core component is `WeightBacktest`, which processes weight data and generates detailed performance statistics, trade pairs, and risk metrics.

The backtesting system supports two distinct paradigms:
- **Time-Series (ts) strategies**: Each symbol trades independently with its own weight sequence
- **Cross-Sectional (cs) strategies**: Symbols compete for allocation in a market-neutral framework

For strategy definition and position management, see [Trading Strategy Orchestration](#5). For production weight publishing, see [Production Weight Management](#7). For factor-based strategy construction, see [Factor Analysis and Research Tools](#9).

---

## WeightBacktest Framework Architecture

The `WeightBacktest` class is the central backtesting engine, available in both Rust (primary) and Python (fallback) implementations. The system attempts to import from `rs_czsc` first, falling back to the Python version if unavailable.

### Dual Implementation Strategy

```mermaid
graph TB
    Import["Import WeightBacktest"]
    TryRust["Try: from rs_czsc import WeightBacktest"]
    UsePython["Fallback: from czsc.core import WeightBacktest"]
    RustAvail{Rust Available?}
    
    Import --> TryRust
    TryRust --> RustAvail
    RustAvail -->|Yes| RustImpl["Use Rust Implementation<br/>High Performance"]
    RustAvail -->|No| UsePython
    UsePython --> PythonImpl["Use Python Implementation<br/>Compatible Fallback"]
    
    RustImpl --> Execute["Execute Backtest"]
    PythonImpl --> Execute
    
    Execute --> Results["Generate Results:<br/>stats, dailys, pairs"]
```

**Diagram: WeightBacktest Import and Execution Flow**

Sources: [czsc/__init__.py:8-19](), [czsc/traders/weight_backtest.py:1-17]()

### Input Data Format Requirements

The `WeightBacktest` constructor expects a DataFrame with specific columns representing the position weight sequence:

| Column | Type | Description |
|--------|------|-------------|
| `dt` | datetime64 | K-line end time; must be continuous trading time series |
| `symbol` | str | Contract/asset code |
| `weight` | float | Position weight at the end time; independent across symbols |
| `price` | float | Execution price (close, next open, TWAP, VWAP, etc.) |

**Weight Interpretation:**
- Positive weight: long position (maximum 1.0)
- Negative weight: short position (minimum -1.0)
- Zero weight: flat position
- Weights are independent across symbols and do not need to sum to any specific value

Sources: [czsc/traders/weight_backtest.py:87-106](), [examples/test_offline/test_weight_backtest.py:13-14]()

### Weight Types: Time-Series vs Cross-Sectional

```mermaid
graph LR
    subgraph "Time-Series (ts)"
        TS_Input["Independent Weight Sequences<br/>per Symbol"]
        TS_Process["Process Each Symbol<br/>Separately"]
        TS_Output["Aggregate Returns<br/>Equal or Custom Weighted"]
    end
    
    subgraph "Cross-Sectional (cs)"
        CS_Input["Competing Weights<br/>Across Symbols"]
        CS_Process["Market-Neutral Logic<br/>Long-Short Construction"]
        CS_Output["Portfolio Returns<br/>Benchmark vs Alpha"]
    end
    
    TS_Input --> TS_Process
    TS_Process --> TS_Output
    
    CS_Input --> CS_Process
    CS_Process --> CS_Output
```

**Diagram: Time-Series vs Cross-Sectional Strategy Types**

**Time-Series (weight_type='ts')**:
- Each symbol's weight sequence represents an independent trading strategy
- Returns are calculated per symbol, then aggregated
- Suitable for CTA strategies, single-asset strategies, or multiple independent strategies

**Cross-Sectional (weight_type='cs')**:
- Weights represent relative rankings or factor scores across symbols
- Typically normalized to create market-neutral long-short portfolios
- Suitable for stock selection, factor investing, statistical arbitrage

Sources: [examples/test_offline/test_weight_backtest.py:14](), [examples/test_offline/test_weight_backtest.py:64]()

### Backtest Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant WeightBacktest
    participant Validator["Input Validator"]
    participant Calculator["Return Calculator"]
    participant PairGenerator["PairGenerator"]
    participant StatsEngine["Statistics Engine"]
    
    User->>WeightBacktest: __init__(dfw, digits, fee_rate, weight_type, n_jobs)
    WeightBacktest->>Validator: Validate DataFrame Schema
    Validator-->>WeightBacktest: Validated Data
    
    WeightBacktest->>Calculator: Calculate Returns by Symbol
    Note over Calculator: weight * price_change - fee
    Calculator-->>WeightBacktest: Symbol-level dailys
    
    WeightBacktest->>PairGenerator: Extract Trade Pairs
    Note over PairGenerator: Match weight changes to<br/>open/close events
    PairGenerator-->>WeightBacktest: Trade pairs DataFrame
    
    WeightBacktest->>StatsEngine: Calculate Statistics
    Note over StatsEngine: daily_performance()<br/>evaluate_pairs()
    StatsEngine-->>WeightBacktest: stats, alpha_stats,<br/>long_stats, short_stats
    
    WeightBacktest-->>User: results dict with<br/>绩效评价, dailys, pairs
```

**Diagram: WeightBacktest Execution Sequence**

**Key Parameters:**
- `digits`: Rounding precision for weights (default 1)
- `fee_rate`: Single-side transaction fee rate (e.g., 0.0002 = 2BP)
- `n_jobs`: Number of parallel workers for multi-symbol processing
- `weight_type`: 'ts' or 'cs' to specify strategy paradigm

Sources: [examples/test_offline/test_weight_backtest.py:14-24]()

### Results Structure

The `WeightBacktest` object exposes multiple result attributes and properties:

```python
wb = czsc.WeightBacktest(dfw, digits=1, fee_rate=0.0002, weight_type='ts')

# Primary results dictionary
wb.results  # Dict with keys: '绩效评价', symbol1, symbol2, ...

# Performance statistics
wb.stats        # Overall portfolio statistics
wb.alpha_stats  # Alpha (excess return) statistics
wb.bench_stats  # Benchmark statistics
wb.long_stats   # Long-only statistics
wb.short_stats  # Short-only statistics

# Detailed data
wb.dailys       # Daily return data per symbol
wb.symbols      # List of all symbols in backtest
```

**绩效评价 (Performance Evaluation) Structure:**

| Metric | Description |
|--------|-------------|
| 开始日期 | Start date (format: YYYYMMDD) |
| 结束日期 | End date (format: YYYYMMDD) |
| 年化 | Annualized return of equal-weighted portfolio |
| 夏普 | Sharpe ratio |
| 最大回撤 | Maximum drawdown |
| 卡玛 | Calmar ratio (年化 / 最大回撤) |
| 日胜率 | Daily win rate |
| 年化波动率 | Annualized volatility |
| 非零覆盖 | Non-zero coverage ratio |
| 盈亏平衡点 | Break-even point (typical range: 0.85-0.98) |
| 单笔收益 | Average return per trade in BP (0.01%) |
| 交易胜率 | Trade-level win rate |
| 持仓天数 | Average holding period in days |
| 持仓K线数 | Average holding period in K-line bars |

Sources: [examples/test_offline/test_weight_backtest.py:29-43](), [examples/test_offline/test_weight_backtest.py:48-49]()

---

## Performance Metrics and Statistics

### daily_performance Function

The `daily_performance` function is the core metric calculator, computing 15+ indicators from a daily return sequence. It uses simple interest calculations and is available in both Rust and Python implementations.

```mermaid
graph TB
    Input["Daily Returns Sequence<br/>[0.01, 0.02, -0.01, ...]"]
    
    Validate["Validation Checks:<br/>- Non-empty<br/>- Non-zero std<br/>- Not all zeros"]
    
    subgraph "Metric Calculations"
        Basic["Basic Metrics:<br/>绝对收益, 年化, 夏普"]
        Risk["Risk Metrics:<br/>最大回撤, 回撤风险, 年化波动率"]
        Win["Win/Loss Metrics:<br/>日胜率, 日盈亏比, 日赢面"]
        Advanced["Advanced Metrics:<br/>盈亏平衡点, 新高间隔, 新高占比"]
    end
    
    Output["Statistics Dictionary<br/>15+ metrics"]
    
    Input --> Validate
    Validate --> Basic
    Validate --> Risk
    Validate --> Win
    Validate --> Advanced
    
    Basic --> Output
    Risk --> Output
    Win --> Output
    Advanced --> Output
```

**Diagram: daily_performance Metric Calculation Flow**

**Metric Calculation Details:**

1. **年化收益率** = (sum of returns / length) × 252
2. **夏普比率** = (mean returns / std returns) × √252, capped at [-5, 10]
3. **最大回撤** = max(cummax(cumsum(returns)) - cumsum(returns))
4. **卡玛比率** = 年化 / 最大回撤 (or 10 if 最大回撤 = 0), capped at [-10, 20]
5. **日胜率** = count(returns ≥ 0) / length
6. **日盈亏比** = mean(wins) / |mean(losses)| (or 5 if no losses)
7. **日赢面** = 日胜率 × 日盈亏比 - (1 - 日胜率)
8. **下行波动率** = std(negative returns) × √252
9. **盈亏平衡点** = cal_break_even_point(returns)
10. **回撤风险** = 最大回撤 / 年化波动率

Sources: [czsc/utils/stats.py:26-122](), [czsc/__init__.py:10-19]()

### Break-Even Point Calculation

The `cal_break_even_point` function calculates the probability of profitability by analyzing the cumulative sorted return sequence:

```python
# From czsc/utils/stats.py:14-23
def cal_break_even_point(seq) -> float:
    """计算单笔收益序列的盈亏平衡点
    
    If total return < 0, returns 1.0 (break-even impossible)
    Otherwise: (count of negative cumsum + 1) / length
    """
    if sum(seq) < 0:
        return 1.0
    seq = np.cumsum(sorted(seq))
    return (np.sum(seq < 0) + 1) / len(seq)
```

This metric represents the minimum win rate needed to break even given the current return distribution. Values closer to 1.0 indicate a strategy requiring very high win rates to be profitable. Typical range for viable strategies: 0.85-0.98.

Sources: [czsc/utils/stats.py:14-23]()

### evaluate_pairs Function

The `evaluate_pairs` function analyzes trade-level performance from matched open/close pairs:

**Input DataFrame Schema:**

| Column | Description |
|--------|-------------|
| 标的代码 | Symbol code |
| 交易方向 | Trade direction (多头/空头/多空) |
| 开仓时间 | Entry datetime |
| 平仓时间 | Exit datetime |
| 开仓价格 | Entry price |
| 平仓价格 | Exit price |
| 持仓K线数 | Holding period in bars |
| 持仓天数 | Holding period in days |
| 盈亏比例 | P&L ratio |

**Output Metrics:**

| Metric | Description |
|--------|-------------|
| 交易次数 | Number of trades |
| 累计收益 | Cumulative return |
| 单笔收益 | Average return per trade |
| 盈利次数 | Number of winning trades |
| 交易胜率 | Win rate |
| 累计盈亏比 | Cumulative profit/loss ratio |
| 单笔盈亏比 | Average profit/loss ratio |
| 盈亏平衡点 | Break-even point |
| 持仓天数 | Average holding days |
| 持仓K线数 | Average holding bars |

Sources: [czsc/utils/stats.py:162-239]()

### top_drawdowns Function

The `top_drawdowns` function analyzes the largest drawdown periods, identifying peak, valley, and recovery dates:

```python
# Returns DataFrame with columns:
# 回撤开始, 回撤结束, 回撤修复, 净值回撤, 回撤天数, 恢复天数, 新高间隔
```

This function processes cumulative returns to find underwater periods, extracting the top N largest drawdowns with their duration and recovery characteristics.

Sources: [czsc/utils/stats.py:276-316](), [czsc/__init__.py:11]()

### rolling_daily_performance Function

For dynamic performance analysis, `rolling_daily_performance` calculates metrics over rolling windows:

```python
czsc.rolling_daily_performance(
    df,           # DataFrame with 'dt' and return column
    ret_col,      # Name of return column
    window=252,   # Rolling window in days
    min_periods=100,  # Minimum samples required
    yearly_days=252   # Trading days per year
)
```

This generates a time series of performance metrics, useful for analyzing strategy stability and regime changes.

Sources: [czsc/utils/stats.py:125-159]()

---

## Trade Pair Extraction and Analysis

The backtesting framework automatically extracts trade pairs from weight sequences by detecting weight direction changes. For detailed trade pair analysis, see the `PairsPerformance` class documented in [Trade Pair Analysis with PairsPerformance](#6.3).

The pair extraction logic:
1. Identifies weight sign changes (long ↔ flat ↔ short)
2. Matches entry and exit points
3. Calculates holding period and returns
4. Labels with event sequence (e.g., "开多 -> 平多")

Sources: [czsc/utils/stats.py:162-239]()

---

## Ensemble Weight Construction

The `get_ensemble_weight` function aggregates multiple `Position` objects from a `CzscTrader` into a single unified weight sequence using various combination methods.

```mermaid
graph TB
    Trader["CzscTrader Object"]
    Positions["Multiple Position Objects<br/>pos1, pos2, pos3, ..."]
    
    Extract["Extract Holds DataFrames<br/>from Each Position"]
    
    Merge["Merge by dt<br/>Create Wide DataFrame"]
    
    subgraph "Ensemble Methods"
        Mean["method='mean'<br/>Average weights"]
        Max["method='max'<br/>Maximum weight"]
        Min["method='min'<br/>Minimum weight"]
        Vote["method='vote'<br/>Sign voting"]
        Custom["method=callable<br/>Custom function"]
    end
    
    Output["Unified Weight DataFrame<br/>dt, symbol, weight, price"]
    
    Trader --> Positions
    Positions --> Extract
    Extract --> Merge
    
    Merge --> Mean
    Merge --> Max
    Merge --> Min
    Merge --> Vote
    Merge --> Custom
    
    Mean --> Output
    Max --> Output
    Min --> Output
    Vote --> Output
    Custom --> Output
```

**Diagram: Ensemble Weight Construction Flow**

**Method Descriptions:**

1. **mean**: Arithmetic average of all position weights
   - Formula: `weight = mean(pos1, pos2, ..., posN)`
   - Use case: Equal confidence in all positions

2. **max**: Maximum weight across positions
   - Formula: `weight = max(pos1, pos2, ..., posN)`
   - Use case: Optimistic aggregation, take strongest signal

3. **min**: Minimum weight across positions
   - Formula: `weight = min(pos1, pos2, ..., posN)`
   - Use case: Conservative aggregation, take weakest signal

4. **vote**: Sign-based voting
   - Formula: `weight = sign(sum(sign(pos1), sign(pos2), ..., sign(posN)))`
   - Use case: Directional consensus, ignore magnitude

5. **callable**: Custom aggregation function
   - Input: `dict` mapping position name to weight
   - Output: `float` representing aggregated weight
   - Example: `lambda x: 0.5 * x['策略A'] + 0.3 * x['策略B'] + 0.2 * x['策略C']`

**Code Example:**

```python
# Get ensemble weight from trader
dfw = czsc.get_ensemble_weight(trader, method='mean')

# Or use custom weighting
def custom_ensemble(pos_dict):
    # pos_dict example: {'多头策略A': 1, '多头策略B': 1, '空头策略A': -1}
    return 0.6 * pos_dict.get('多头策略A', 0) + 0.4 * pos_dict.get('多头策略B', 0)

dfw = czsc.get_ensemble_weight(trader, method=custom_ensemble)
```

Sources: [czsc/traders/weight_backtest.py:20-84](), [czsc/__init__.py:49]()

---

## Stop-Loss and Risk Management

The `stoploss_by_direction` function applies directional stop-loss rules to weight sequences, automatically closing positions when cumulative losses exceed a threshold.

```mermaid
graph TB
    Input["Input DataFrame<br/>dt, symbol, weight, price"]
    
    Direction["Calculate direction<br/>sign(weight)"]
    
    OrderID["Assign order_id<br/>by direction changes"]
    
    Returns["Calculate Returns<br/>n1b, hold_returns"]
    
    MinReturns["Track min_hold_returns<br/>per order_id"]
    
    StopCheck{"min_hold_returns<br/>< -stoploss?"}
    
    SetZero["Set subsequent<br/>weights to 0"]
    
    Output["Output DataFrame<br/>with stop-loss applied"]
    
    Input --> Direction
    Direction --> OrderID
    OrderID --> Returns
    Returns --> MinReturns
    MinReturns --> StopCheck
    
    StopCheck -->|Yes| SetZero
    StopCheck -->|No| Output
    SetZero --> Output
```

**Diagram: Stop-Loss by Direction Logic Flow**

**Function Behavior:**

1. **Order Identification**: Groups consecutive bars with the same weight direction into orders
2. **Return Tracking**: Calculates cumulative returns within each order
3. **Minimum Tracking**: Maintains the minimum (worst) cumulative return for each order
4. **Stop Trigger**: When `min_hold_returns < -stoploss`, marks position as stopped
5. **Weight Zeroing**: Sets all subsequent weights to 0 until direction changes

**Output Columns:**

| Column | Description |
|--------|-------------|
| dt | Original datetime |
| symbol | Original symbol |
| weight | Modified weight (0 after stop) |
| raw_weight | Original weight before stop |
| price | Original price |
| returns | Bar-level return |
| hold_returns | Cumulative return within order |
| min_hold_returns | Minimum cumulative return |
| order_id | Order identifier |
| is_stop | Boolean flag indicating stop condition |

**Usage Example:**

```python
# Apply 3% stop-loss to weight sequence
dfw = pd.DataFrame({
    'dt': [...],
    'symbol': [...],
    'weight': [...],
    'price': [...]
})

dfw_stopped = czsc.stoploss_by_direction(dfw, stoploss=0.03)

# Check stop statistics
stop_count = dfw_stopped['is_stop'].sum()
stop_rate = stop_count / len(dfw_stopped)
```

**Important Constraints:**
- Input `dt` must be monotonically increasing within each symbol
- Stop-loss is directional: only applies within same-direction orders
- Once stopped, position remains flat until weight direction changes

Sources: [czsc/traders/weight_backtest.py:87-142](), [czsc/__init__.py:48]()

---

## Portfolio Performance Analysis

The `holds_performance` function analyzes portfolio-level performance from position weight and return data:

```python
czsc.holds_performance(
    df,        # DataFrame with columns: dt, symbol, weight, n1b
    fee=15,    # Single-side fee rate in BP
    digits=2   # Rounding precision
)
```

**Input Requirements:**
- `dt`: Trading datetime
- `symbol`: Asset code
- `weight`: Position weight (rounded to `digits` decimal places)
- `n1b`: Nominal return rate (price change from this bar to next)

**Output DataFrame:**

| Column | Description |
|--------|-------------|
| date | Trading date |
| change | Turnover (sum of absolute weight changes) |
| edge_pre_fee | Gross return before fees |
| cost | Transaction cost (turnover × fee rate) |
| edge_post_fee | Net return after fees |

The function:
1. Pivots weights by symbol to create position matrix
2. Calculates turnover as sum of absolute weight changes
3. Computes weighted returns: `sum(weight × n1b)`
4. Deducts transaction costs from gross returns

Sources: [czsc/utils/stats.py:242-273]()

---

## Usage Examples and Patterns

### Basic Time-Series Backtest

```python
import czsc
import pandas as pd

# Load weight data
dfw = pd.read_feather('weight_data.feather')
# Columns: dt, symbol, weight, price

# Run backtest
wb = czsc.WeightBacktest(
    dfw,
    digits=1,           # Round weights to 1 decimal
    fee_rate=0.0002,    # 2BP single-side fee
    n_jobs=4,           # Use 4 parallel workers
    weight_type='ts'    # Time-series mode
)

# Access results
print(wb.results['绩效评价'])
print(wb.stats)        # Overall statistics
print(wb.long_stats)   # Long-only statistics
print(wb.short_stats)  # Short-only statistics

# Get daily returns
dailys = wb.dailys  # DataFrame: date, symbol, weight, n1b, return, ...

# Get trade pairs
pairs = wb.results[wb.symbols[0]]['pairs']
```

Sources: [examples/test_offline/test_weight_backtest.py:11-51]()

### Cross-Sectional Strategy Backtest

```python
import czsc
from czsc import cross_sectional_strategy

# Load factor data (factor replaces weight)
dfw = pd.read_feather('factor_data.feather')
dfw.rename({'weight': 'factor'}, axis=1, inplace=True)

# Convert to cross-sectional weights
dfw = cross_sectional_strategy(
    dfw,
    factor='factor',
    long=2,    # Top 2 as longs
    short=2,   # Bottom 2 as shorts
    norm=True  # Normalize to sum to 0
)

# Run backtest in cross-sectional mode
wb = czsc.WeightBacktest(
    dfw,
    digits=1,
    fee_rate=0.0,
    weight_type='cs'  # Cross-sectional mode
)

print(wb.alpha_stats)  # Alpha statistics
print(wb.bench_stats)  # Benchmark statistics
```

Sources: [examples/test_offline/test_weight_backtest.py:54-103]()

### Ensemble and Stop-Loss Pattern

```python
import czsc

# Create trader and get ensemble weights
trader = czsc.CzscTrader(...)
dfw = czsc.get_ensemble_weight(trader, method='mean')

# Apply stop-loss
dfw_stopped = czsc.stoploss_by_direction(dfw, stoploss=0.05)

# Backtest with stop-loss applied
wb = czsc.WeightBacktest(dfw_stopped, weight_type='ts')

# Compare original vs stopped performance
print("Original:", wb.stats)
```

Sources: [czsc/traders/weight_backtest.py:17](), [czsc/__init__.py:48-49]()

---

## Integration with Strategy Framework

The backtesting system integrates tightly with the strategy framework through the following workflow:

1. **Strategy Definition**: Create `CzscStrategyBase` with `Position` objects (see [Strategy Base Classes and Templates](#5.3))
2. **Signal Generation**: `CzscTrader` generates multi-level signals (see [CzscTrader: Strategy Execution Engine](#5.2))
3. **Weight Extraction**: `get_ensemble_weight` aggregates position weights
4. **Backtesting**: `WeightBacktest` evaluates performance
5. **Optimization**: Results feed into `OpensOptimize`/`ExitsOptimize` (see [Strategy Optimization Framework](#4.3))

This creates a complete research-to-production pipeline where strategies are defined, tested, optimized, and deployed using a consistent weight-based representation.

Sources: [czsc/__init__.py:35-52]()

---

