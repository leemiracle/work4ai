<!-- source: DeepWiki mcp.deepwiki.com · repo bbfamily/abu · page 6 Performance Analysis · fetched 2026-11-19 -->

# Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuFixes.py](abupy/CoreBu/ABuFixes.py)
- [abupy/FactorBuyBu/ABuFactorBuyDM.py](abupy/FactorBuyBu/ABuFactorBuyDM.py)
- [abupy/MLBu/ABuMLPd.py](abupy/MLBu/ABuMLPd.py)
- [abupy/MarketBu/ABuDataCache.py](abupy/MarketBu/ABuDataCache.py)
- [abupy/MetricsBu/ABuMetricsBase.py](abupy/MetricsBu/ABuMetricsBase.py)
- [abupy/SimilarBu/ABuCorrcoef.py](abupy/SimilarBu/ABuCorrcoef.py)
- [abupy/TradeBu/ABuTradeDrawer.py](abupy/TradeBu/ABuTradeDrawer.py)
- [abupy/UtilBu/ABuOsUtil.py](abupy/UtilBu/ABuOsUtil.py)

</details>



The Performance Analysis module in Abu Quantitative Trading System provides a comprehensive framework for evaluating and visualizing trading strategies. This document explains the core metrics calculation, visualization tools, and analysis techniques available for assessing strategy performance. For specific details about individual performance metrics, see [Performance Metrics](#6.1), for visualization capabilities, see [Visualization Tools](#6.2), and for technical analysis functions, see [Technical Analysis Functions](#6.3).

## System Architecture Overview

The performance analysis subsystem integrates with the wider Abu framework to provide actionable insights on trading strategies. Below is a diagram showing how performance analysis connects with other components of the system.

```mermaid
flowchart TD
    A["TradeBu Subsystem"] -- "orders_pd, action_pd" --> B["Performance Analysis"]
    C["Capital Management"] -- "capital_pd" --> B
    D["Benchmark Data"] -- "benchmark kl_pd" --> B
    
    B --> E["Metrics Calculation"] 
    B --> F["Visualization Tools"]
    B --> G["Technical Analysis"]
    
    E --> E1["Return Metrics"]
    E --> E2["Risk Metrics"]
    E --> E3["Trade Metrics"]
    E --> E4["Factor Performance"]
    
    F --> F1["Trade Visualization"]
    F --> F2["Capital Visualization"]
    F --> F3["Performance Charts"]
    
    G --> G1["Correlation Analysis"]
    G --> G2["Volatility Analysis"]
```

Sources: [abupy/MetricsBu/ABuMetricsBase.py:44-538](), [abupy/TradeBu/ABuTradeDrawer.py:1-202]()

## Core Metrics Calculation

The core of the performance analysis system is the `AbuMetricsBase` class. This class processes trade orders, actions, capital information, and benchmark data to calculate comprehensive performance metrics.

```mermaid
classDiagram
    class AbuMetricsBase {
        +orders_pd
        +action_pd
        +capital
        +benchmark
        +fit_metrics()
        +plot_returns_cmp()
        +plot_sharp_volatility_cmp()
        +plot_effect_mean_day()
        +plot_action_buy_cost()
        +plot_sell_factors()
        +plot_buy_factors()
        +plot_keep_days()
        +plot_max_draw_down()
    }
    
    class ReturnMetrics {
        +algorithm_returns
        +benchmark_returns
        +algorithm_period_returns
        +benchmark_period_returns
        +algorithm_annualized_returns
        +benchmark_annualized_returns
    }
    
    class RiskMetrics {
        +algorithm_volatility
        +benchmark_volatility
        +algorithm_sharpe
        +benchmark_sharpe
        +max_drawdown
        +information
        +alpha
        +beta
    }
    
    class TradeMetrics {
        +win_rate
        +gains_mean
        +losses_mean
        +win_loss_profit_rate
        +keep_days_mean
        +keep_days_median
    }
    
    AbuMetricsBase --> ReturnMetrics
    AbuMetricsBase --> RiskMetrics
    AbuMetricsBase --> TradeMetrics
```

Sources: [abupy/MetricsBu/ABuMetricsBase.py:44-538]()

### Metrics Calculation Flow

The `fit_metrics()` method in `AbuMetricsBase` runs the following sequence of calculations:

1. **Base Statistics** - Calculate basic performance statistics including returns, volatility, and sharpe ratio
2. **Sell Statistics** - Analyze sell orders for win rates and profitability
3. **Action Statistics** - Measure trade execution and capital utilization
4. **Extended Statistics** - Apply custom metrics calculations (can be extended by subclasses)

The class implements validation using a decorator pattern with `valid_check` to ensure that metrics are only calculated when the input data is valid.

Sources: [abupy/MetricsBu/ABuMetricsBase.py:96-107](), [abupy/MetricsBu/ABuMetricsBase.py:31-41]()

## Key Performance Metrics

The Abu system calculates a wide range of performance metrics to evaluate trading strategies. Below are the key metrics categories:

### Return Metrics
- **Total Returns**: Absolute return of the strategy and benchmark
- **Annualized Returns**: Annual equivalent return
- **Cumulative Returns**: Time series of cumulative returns

### Risk Metrics  
- **Volatility**: Standard deviation of returns annualized
- **Sharpe Ratio**: Risk-adjusted return measure
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Alpha**: Excess return compared to the benchmark
- **Beta**: Systematic risk compared to the benchmark
- **Information Ratio**: Excess return per unit of risk relative to benchmark

### Trade Metrics
- **Win Rate**: Percentage of trades that were profitable
- **Profit/Loss Ratio**: Ratio of average profit to average loss
- **Average Holding Period**: Average time positions are held
- **Position Utilization**: Percentage of capital being utilized

The following table shows the primary metrics calculated for both the strategy and the benchmark:

| Metric | Strategy | Benchmark | Description |
|--------|----------|-----------|-------------|
| Total Return | algorithm_period_returns | benchmark_period_returns | Overall percentage return |
| Annualized Return | algorithm_annualized_returns | benchmark_annualized_returns | Return normalized to annual basis |
| Volatility | algorithm_volatility | benchmark_volatility | Annualized standard deviation of returns |
| Sharpe Ratio | algorithm_sharpe | benchmark_sharpe | Return per unit of risk |
| Alpha | alpha | - | Strategy's excess return over benchmark |
| Beta | beta | - | Strategy's sensitivity to market movements |
| Maximum Drawdown | max_drawdown | - | Largest percentage drop from peak to trough |

Sources: [abupy/MetricsBu/ABuMetricsBase.py:114-179](), [abupy/MetricsBu/ABuMetricsBase.py:180-256]()

## Visualization Capabilities

Abu provides rich visualization tools to analyze trading strategy performance through `ABuTradeDrawer` and methods in `AbuMetricsBase`.

```mermaid
flowchart TD
    A["Performance Data"] --> B["Trade Visualization"]
    A --> C["Capital Visualization"]
    A --> D["Performance Comparison"]
    A --> E["Factor Analysis"]
    
    B --> B1["plot_his_trade()"]
    C --> C1["plot_capital_info()"]
    D --> D1["plot_returns_cmp()"]
    D --> D2["plot_sharp_volatility_cmp()"]
    E --> E1["plot_sell_factors()"]
    E --> E2["plot_buy_factors()"]
    
    B1 -- "Individual Trade Analysis" --> F["Performance Insights"]
    C1 -- "Capital Utilization" --> F
    D1 -- "Benchmark Comparison" --> F
    D2 -- "Risk-Return Profile" --> F
    E1 -- "Sell Signal Effectiveness" --> F
    E2 -- "Buy Signal Effectiveness" --> F
```

Sources: [abupy/TradeBu/ABuTradeDrawer.py:32-138](), [abupy/MetricsBu/ABuMetricsBase.py:330-391]()

### Historical Trade Visualization

The `plot_his_trade()` function in `ABuTradeDrawer` visualizes individual trades, showing:
- Entry and exit points
- Buy and sell prices
- Profit/loss on each trade
- Buy and sell factors that triggered the trades

This visualization helps identify which specific trades contributed most to overall performance.

Example usage:
```python
# Example of visualizing trades
from abupy import ABuTradeDrawer
ABuTradeDrawer.plot_his_trade(orders, kl_pd)
```

Sources: [abupy/TradeBu/ABuTradeDrawer.py:32-138]()

### Capital Information Visualization

The `plot_capital_info()` function visualizes capital balance over time:
- Capital balance earning curve
- Stock balance changes
- Capital balance distribution

This provides insights into capital utilization and the trajectory of the account value.

Sources: [abupy/TradeBu/ABuTradeDrawer.py:141-187]()

### Performance Comparison Visualization

The `AbuMetricsBase` class provides several methods for comparing strategy performance to benchmarks:

1. `plot_returns_cmp()` - Compares strategy returns to benchmark returns
2. `plot_sharp_volatility_cmp()` - Compares Sharpe ratios and volatility measures
3. `plot_max_draw_down()` - Visualizes the maximum drawdown period

These visualizations are critical for assessing whether a strategy outperforms the market and under what conditions.

Sources: [abupy/MetricsBu/ABuMetricsBase.py:330-391](), [abupy/MetricsBu/ABuMetricsBase.py:454-502]()

### Factor Performance Visualization

For strategies using multiple factors, Abu provides specialized visualizations:

1. `plot_sell_factors()` - Analyzes the distribution of sell factors
2. `plot_buy_factors()` - Analyzes the distribution of buy factors
3. `plot_effect_mean_day()` - Shows the average time between factor activations

These visualizations help identify which factors contribute most to strategy performance.

Sources: [abupy/MetricsBu/ABuMetricsBase.py:422-440](), [abupy/MetricsBu/ABuMetricsBase.py:393-406]()

## Correlation Analysis

Abu provides robust correlation analysis tools through the `ABuCorrcoef` module, which supports various correlation calculation methods.

```mermaid
flowchart LR
    A["Time Series Data"] --> B["Correlation Analysis"]
    
    B --> C["ECoreCorrType"]
    C --> C1["E_CORE_TYPE_PEARS<br>Pearson Correlation"]
    C --> C2["E_CORE_TYPE_SPERM<br>Spearman Correlation"]
    C --> C3["E_CORE_TYPE_SIGN<br>Sign Correlation"]
    C --> C4["E_CORE_TYPE_ROLLING<br>Rolling Correlation"]
    
    B --> D["corr_xy()"]
    B --> E["corr_matrix()"]
    B --> F["rolling_corr()"]
    
    D & E & F --> G["Correlation Results"]
    G --> H["Portfolio Analysis"]
    G --> I["Similarity Analysis"]
```

Sources: [abupy/SimilarBu/ABuCorrcoef.py:1-246]()

The correlation module provides several key functions:

1. `corr_xy()` - Calculates correlation between two time series
2. `corr_matrix()` - Calculates full correlation matrix for multiple series
3. `rolling_corr()` - Calculates time-weighted moving correlation

Abu supports multiple correlation types through the `ECoreCorrType` enum:
- Pearson correlation - Linear correlation (`E_CORE_TYPE_PEARS`)
- Spearman correlation - Rank correlation (`E_CORE_TYPE_SPERM`)
- Sign correlation - Correlation of signs (`E_CORE_TYPE_SIGN`)
- Rolling correlation - Time-weighted correlation (`E_CORE_TYPE_ROLLING`)

These correlation tools are essential for portfolio analysis, diversification, and identifying related securities.

Sources: [abupy/SimilarBu/ABuCorrcoef.py:23-39](), [abupy/SimilarBu/ABuCorrcoef.py:46-81]()

## Integration with Machine Learning

Abu integrates performance analysis with machine learning capabilities through the `ABuMLPd` module, enabling predictive performance analysis.

```mermaid
flowchart TD
    A["Historical Performance Data"] --> B["ABuMLPd"]
    B --> C["Feature Engineering"]
    C --> D["Model Training"]
    D --> E["Performance Prediction"]
    E --> F["Strategy Optimization"]
    
    B --> G["ClosePredict<br>Price Prediction"]
    B --> H["BtcBigWaveClf<br>Volatility Classification"]
    
    G --> I["Predict Future Returns"]
    H --> J["Predict Market Conditions"]
    
    I & J --> K["Enhanced Performance Analysis"]
```

Sources: [abupy/MLBu/ABuMLPd.py:24-67](), [abupy/MLBu/ABuMLPd.py:70-105](), [abupy/MLBu/ABuMLPd.py:158-289]()

The machine learning integration enables:
- Prediction of future performance based on historical patterns
- Classification of market conditions for selective strategy application
- Optimization of strategy parameters based on predicted performance

## Extending the Performance Analysis Framework

Abu's performance analysis system is designed to be extended through subclassing. The `MetricsDemo` class in `ABuMetricsBase.py` demonstrates how to add custom metrics:

```python
class MetricsDemo(AbuMetricsBase):
    def _metrics_extend_stats(self):
        # Calculate commission metrics
        commission_df = self.capital.commission.commission_df
        commission_df['commission'] = commission_df.commission.astype(float)
        commission_df['cumsum'] = commission_df.commission.cumsum()
        
        # Convert to a time-indexed series
        dates_pd = pd.to_datetime(commission_df.date)
        commission = pd.DataFrame(index=dates_pd)
        commission['cum'] = commission_df['cumsum'].values
        self.commission_cum = commission['cum']
        self.commission_sum = self.commission_cum[-1]
    
    def plot_commission(self):
        # Visualize commission vs returns
        print('回测周期内手续费共: {:.2f}'.format(self.commission_sum))
        x, y = ABuScalerUtil.scaler_xy(self.commission_cum, self.algorithm_cum_returns, 
                                      type_look='look_max', mean_how=True)
        x.plot(label='commission')
        y.plot(label='algorithm returns')
        plt.legend(loc=2)
        plt.show()
```

Sources: [abupy/MetricsBu/ABuMetricsBase.py:540-598]()

To create custom performance metrics:

1. Subclass `AbuMetricsBase`
2. Override the `_metrics_extend_stats()` method to calculate custom metrics
3. Add new visualization methods as needed

This extensibility allows for domain-specific performance analysis tailored to particular trading strategies or markets.

## Practical Usage Examples

Below are typical usage patterns for the performance analysis system:

### Basic Performance Analysis

```python
# Get basic performance metrics and visualizations
metrics = AbuMetricsBase.show_general(orders_pd, action_pd, capital, benchmark)

# Access specific metrics
print("Strategy Return: {:.2f}%".format(metrics.algorithm_period_returns * 100))
print("Sharpe Ratio: {:.2f}".format(metrics.algorithm_sharpe))
print("Max Drawdown: {:.2f}%".format(metrics.max_drawdown * 100))
```

### Detailed Trade Analysis

```python
# Visualize individual trades
from abupy import ABuTradeDrawer
ABuTradeDrawer.plot_his_trade(orders, kl_pd)

# Visualize capital changes
ABuTradeDrawer.plot_capital_info(capital)

# Analyze buy/sell factors
metrics.plot_buy_factors()
metrics.plot_sell_factors()
```

### Full Performance Dashboard

A comprehensive performance analysis would typically include:

1. Returns comparison with benchmark
2. Risk metrics visualization
3. Trade statistics
4. Factor analysis
5. Capital utilization
6. Drawdown analysis

The `AbuMetricsBase` class provides all these capabilities through its various methods.

## Conclusion

The Performance Analysis module in Abu provides a comprehensive framework for evaluating trading strategies. It integrates metrics calculation, visualization, and technical analysis to provide insights into strategy performance.

The system's strengths include:
- Comprehensive metrics covering returns, risk, and trade statistics
- Rich visualization capabilities
- Extensibility through subclassing
- Integration with other Abu components
- Support for correlation and machine learning analysis

By combining these capabilities, traders can gain deep insights into their strategies' performance and make data-driven decisions for strategy improvement.

---

