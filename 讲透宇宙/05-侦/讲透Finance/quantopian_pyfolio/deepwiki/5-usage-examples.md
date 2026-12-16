<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/pyfolio · page 5 Usage Examples · fetched 2026-11-12 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/examples/bayesian.ipynb](pyfolio/examples/bayesian.ipynb)
- [pyfolio/examples/fama_french_benchmark.ipynb](pyfolio/examples/fama_french_benchmark.ipynb)
- [pyfolio/examples/round_trip_tear_sheet_example.ipynb](pyfolio/examples/round_trip_tear_sheet_example.ipynb)
- [pyfolio/examples/sector_mappings_example.ipynb](pyfolio/examples/sector_mappings_example.ipynb)
- [pyfolio/examples/single_stock_example.ipynb](pyfolio/examples/single_stock_example.ipynb)
- [pyfolio/examples/slippage_example.ipynb](pyfolio/examples/slippage_example.ipynb)
- [pyfolio/examples/zipline_algo_example.ipynb](pyfolio/examples/zipline_algo_example.ipynb)

</details>



This page provides practical examples of how to use PyFolio for performance and risk analysis of financial portfolios. You'll learn how to analyze single stocks, trading algorithms, and more complex investment strategies using PyFolio's various tear sheet types and analysis tools.

For information about the underlying architecture and components of PyFolio, see [Core Architecture](#2).

## Available Example Notebooks

PyFolio includes several example notebooks in the `pyfolio/examples/` directory:

| Example Notebook | Description |
|------------------|-------------|
| `single_stock_example.ipynb` | Simple analysis of a single stock's returns |
| `zipline_algo_example.ipynb` | Analysis of a Zipline trading algorithm |
| `bayesian.ipynb` | Bayesian performance analysis for uncertainty quantification |
| `round_trip_tear_sheet_example.ipynb` | Analysis of round-trip trades (entry and exit) |
| `slippage_example.ipynb` | Impact of trading costs on strategy performance |
| `fama_french_benchmark.ipynb` | Using Fama-French factors as benchmarks |

## Common Analysis Workflow

The typical workflow for using PyFolio follows these steps:

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Import PyFolio"]
    B --> C["Load/Prepare Returns Data"]
    C --> D["Create Tear Sheet"]
    D --> E["Analyze Results"]
    
    subgraph "Data Sources"
    F["Single Stock"] --> A
    G["Zipline Algorithm"] --> A
    H["Custom Strategy"] --> A
    end
    
    subgraph "Tear Sheet Types"
    D --> I["pf.create_returns_tear_sheet()"]
    D --> J["pf.create_full_tear_sheet()"]
    D --> K["pf.create_bayesian_tear_sheet()"]
    D --> L["pf.create_round_trip_tear_sheet()"]
    D --> M["pf.create_perf_attrib_tear_sheet()"]
    end
```

Sources: [pyfolio/examples/single_stock_example.ipynb](), [pyfolio/examples/zipline_algo_example.ipynb](), [pyfolio/examples/bayesian.ipynb]()

## Single Stock Analysis

The simplest use case is analyzing a single stock's performance.

### Basic Usage

```python
import pyfolio as pf
%matplotlib inline

# Fetch the daily returns for a stock
stock_rets = pf.utils.get_symbol_rets('FB')

# Create a returns tear sheet
pf.create_returns_tear_sheet(stock_rets)
```

### Key Outputs

The returns tear sheet provides:

1. **Performance statistics table** with metrics like:
   - Annual return, Sharpe ratio, Sortino ratio
   - Volatility, max drawdown, Calmar ratio
   - Alpha, beta to benchmark

2. **Worst drawdowns table** showing:
   - Net drawdown percentage
   - Peak, valley, and recovery dates
   - Drawdown duration

3. **Returns visualization plots** including:
   - Cumulative returns
   - Annual/monthly returns
   - Rolling statistics
   - Drawdowns

This analysis gives a comprehensive view of the stock's risk and return characteristics.

Sources: [pyfolio/examples/single_stock_example.ipynb:24-47]()

## Zipline Algorithm Analysis

For users who develop trading algorithms with Zipline, PyFolio offers seamless integration.

### Basic Usage

```python
import pyfolio as pf
import zipline
%matplotlib inline

# Run a Zipline algorithm
# ...

# Extract analysis data
returns, positions, transactions = pf.utils.extract_rets_pos_txn_from_zipline(results)

# Create a full tear sheet
pf.create_full_tear_sheet(
    returns, 
    positions=positions, 
    transactions=transactions
)
```

### Zipline-PyFolio Integration

The integration between Zipline and PyFolio is illustrated in this diagram:

```mermaid
flowchart LR
    subgraph "Zipline"
        algo["Trading Algorithm"] --> backtest["Backtest Results"]
    end
    
    subgraph "Data Extraction"
        backtest --> extract["pf.utils.extract_rets_pos_txn_from_zipline()"]
        extract --> returns["Returns Time Series"]
        extract --> positions["Positions DataFrame"]
        extract --> transactions["Transactions DataFrame"]
    end
    
    subgraph "PyFolio Analysis"
        returns --> tear_sheet["pf.create_full_tear_sheet()"]
        positions --> tear_sheet
        transactions --> tear_sheet
        tear_sheet --> analysis["Complete Performance Analysis"]
    end
```

The full tear sheet provides comprehensive analysis including:
- Returns analysis (performance metrics, drawdowns)
- Position analysis (exposures, concentrations)
- Transaction analysis (turnover, costs)
- Risk metrics (factor exposures)

Sources: [pyfolio/examples/zipline_algo_example.ipynb:48-71]()

## Bayesian Analysis

PyFolio provides Bayesian performance analysis for uncertainty quantification through the `create_bayesian_tear_sheet()` function.

### Basic Usage

```python
import pyfolio as pf
%matplotlib inline

# Fetch returns for a stock
stock_rets = pf.utils.get_symbol_rets('FB')

# Optional: Define an out-of-sample period
out_of_sample = stock_rets.index[-40]

# Create a Bayesian tear sheet
pf.create_bayesian_tear_sheet(stock_rets, out_of_sample=out_of_sample)
```

### Key Benefits

The Bayesian tear sheet includes:
- Posterior distributions of alpha and beta
- Bayesian BEST analysis (Bayesian Estimation Supersedes the t-Test)
- Posterior predictive performance
- Bayesian VaR estimates

The key advantage of Bayesian analysis is uncertainty quantification. Traditional performance metrics like the Sharpe ratio are point estimates, but Bayesian analysis provides probability distributions that express the uncertainty in these estimates.

Sources: [pyfolio/examples/bayesian.ipynb:30-71]()

## Round Trip Trade Analysis

Round trip analysis helps evaluate the frequency, duration, and profitability of individual trades.

### Basic Usage

```python
import pyfolio as pf
%matplotlib inline

# Create round trip tear sheet
pf.create_round_trip_tear_sheet(
    returns, 
    positions, 
    transactions, 
    sector_mappings=sect_map
)
```

### Key Insights

The round trip tear sheet provides:

1. **Trade statistics**:
   - Total number of round trips
   - Percent profitable
   - Winning/losing/even round trips

2. **PnL statistics**:
   - Total profit
   - Gross profit/loss
   - Profit factor
   - Average trade profit
   - Average winning/losing trade

3. **Duration statistics**:
   - Average/median duration
   - Longest/shortest duration

4. **Sector analysis** (if sector mappings provided):
   - PnL by sector
   - Returns by sector
   - Number of trades by sector

This analysis helps distinguish strategies that profited from a few lucky trades versus those with consistent alpha generation.

Sources: [pyfolio/examples/round_trip_tear_sheet_example.ipynb:44-70]()

## Slippage Analysis

To evaluate the impact of trading costs on strategy performance, PyFolio allows incorporating slippage into the analysis.

### Basic Usage

```python
import pyfolio as pf
%matplotlib inline

# Create tear sheet with slippage analysis
pf.create_full_tear_sheet(
    returns, 
    positions=positions, 
    transactions=transactions, 
    slippage=5  # 5 basis points of slippage
)
```

The slippage parameter (in basis points) allows analysis of how different levels of implementation shortfall affect strategy performance. This is particularly important for high-frequency strategies or those trading less liquid securities.

The slippage plots in the transactions tear sheet will display returns with slippage added to the unadjusted returns, showing how sensitive performance is to trading costs.

Sources: [pyfolio/examples/slippage_example.ipynb:15-20]()

## Performance Attribution with Fama-French Factors

For factor-based performance attribution, PyFolio can decompose returns into factor exposures as demonstrated in the `fama_french_benchmark.ipynb` notebook.

### Basic Usage

```python
import pyfolio as pf
%matplotlib inline

# Fetch returns for a stock
stock_rets = pf.utils.get_symbol_rets('FB')

# Plot rolling factor betas
pf.plotting.plot_rolling_fama_french(stock_rets)
```

This analysis helps understand:
- Which factors are driving returns
- How factor exposures change over time
- Whether alpha exists after accounting for factor exposures

Sources: [pyfolio/examples/fama_french_benchmark.ipynb:67-70]()

## PyFolio Analysis Process

This diagram illustrates how the different components of PyFolio's analysis process work together:

```mermaid
flowchart TD
    subgraph "Input Data"
        returns["Returns Time Series"]
        positions["Position Values"]
        transactions["Trade Executions"]
        benchmark["Benchmark Returns"]
        factors["Factor Returns"]
    end
    
    subgraph "PyFolio Tear Sheet Functions"
        returns --> full["pf.create_full_tear_sheet()"]
        positions --> full
        transactions --> full
        benchmark --> full
        
        returns --> returns_ts["pf.create_returns_tear_sheet()"]
        benchmark --> returns_ts
        
        returns --> bayesian["pf.create_bayesian_tear_sheet()"]
        
        returns --> perf_attrib["pf.create_perf_attrib_tear_sheet()"]
        positions --> perf_attrib
        factors --> perf_attrib
        
        returns --> round_trip["pf.create_round_trip_tear_sheet()"]
        positions --> round_trip
        transactions --> round_trip
    end
    
    subgraph "Analysis Outputs"
        full --> metrics["Performance Metrics"]
        returns_ts --> metrics
        
        full --> drawdowns["Drawdown Analysis"]
        returns_ts --> drawdowns
        
        full --> exposure["Position Exposure"]
        
        full --> turnover["Turnover Analysis"]
        
        bayesian --> uncertainty["Uncertainty Quantification"]
        
        perf_attrib --> attribution["Factor Attribution"]
        
        round_trip --> trade_stats["Trade Statistics"]
    end
```

Sources: [pyfolio/examples/single_stock_example.ipynb](), [pyfolio/examples/zipline_algo_example.ipynb](), [pyfolio/examples/bayesian.ipynb](), [pyfolio/examples/round_trip_tear_sheet_example.ipynb](), [pyfolio/examples/slippage_example.ipynb](), [pyfolio/examples/fama_french_benchmark.ipynb]()

## Summary

These examples demonstrate PyFolio's versatility for analyzing different types of investment strategies. The library provides tools for both simple descriptive statistics and sophisticated statistical analyses like Bayesian inference.

For more detailed information on specific analysis components:
- For position analysis details, see [Position Analysis](#3.1)
- For transaction analysis details, see [Transaction Analysis](#3.2)
- For round trip analysis details, see [Round Trip and Capacity Analysis](#3.3)
- For performance attribution details, see [Performance Attribution](#3.4)

---

