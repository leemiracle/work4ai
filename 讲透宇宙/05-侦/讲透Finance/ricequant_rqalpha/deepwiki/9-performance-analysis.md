<!-- source: DeepWiki mcp.deepwiki.com · repo ricequant/rqalpha · page 9 Performance Analysis · fetched 2026-11-12 -->

# Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/history.rst](docs/source/history.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [messages.pot](messages.pot)
- [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py](rqalpha/mod/rqalpha_mod_sys_analyser/mod.py)
- [rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.mo](rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.mo)
- [rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po](rqalpha/utils/translations/zh_Hans_CN/LC_MESSAGES/messages.po)

</details>



The Performance Analysis system in RQAlpha provides comprehensive tools for evaluating and analyzing the performance of trading strategies. This page documents the architecture, metrics, data flow, and typical usage of the performance analysis components. The system is primarily implemented as a mod (`sys_analyser`) that collects, calculates, and visualizes various performance metrics during and after strategy execution.

For information about order execution and simulation that drives the performance data, see [Order Execution & Simulation](#6).

## Core Architecture

The performance analysis system is built around the `AnalyserMod` class, which integrates with RQAlpha's event-driven architecture to collect trading data throughout the lifecycle of a strategy's execution. The system calculates standard financial performance metrics and provides visualization capabilities for results assessment.

```mermaid
graph TD
    subgraph "Performance Analysis System"
        AM["AnalyserMod"] --> DC["Data Collection"]
        AM --> MCalc["Metrics Calculation"]
        AM --> Rep["Reporting"]
        
        DC --> |"Collects"| Orders["Orders"]
        DC --> |"Collects"| Trades["Trades"]
        DC --> |"Collects"| Portfolio["Portfolio Values"]
        DC --> |"Collects"| Returns["Daily Returns"]
        DC --> |"Collects"| Benchmark["Benchmark Data"]
        
        MCalc --> BasicM["Basic Metrics"]
        MCalc --> RiskM["Risk Metrics"]
        MCalc --> RelativeM["Relative Performance"]
        
        Rep --> Plot["Plot Generation"]
        Rep --> Pickle["Pickle Output"]
        Rep --> Report["Report Generation"]
    end
    
    EventBus["EventBus"] --> |"Events"| AM
    
    Main["Main Engine"] --> EventBus
    Main --> |"Initialize"| AM
    
    AM --> |"Output"| Results["Analysis Results"]
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:54-569]()

## Data Collection Process

The performance analysis system collects data through event listeners that record information at different stages of strategy execution. This event-driven approach allows for real-time monitoring and historical analysis.

```mermaid
sequenceDiagram
    participant EventBus
    participant AnalyserMod
    participant Portfolio
    participant DataStructures
    
    EventBus->>AnalyserMod: POST_SYSTEM_INIT
    AnalyserMod->>EventBus: Subscribe to events
    
    EventBus->>AnalyserMod: BEFORE_STRATEGY_RUN
    AnalyserMod->>DataStructures: Generate benchmark data
    
    loop Strategy Execution
        EventBus->>AnalyserMod: TRADE event
        AnalyserMod->>DataStructures: Collect trade
        
        EventBus->>AnalyserMod: ORDER_CREATION_PASS
        AnalyserMod->>DataStructures: Collect order
        
        EventBus->>AnalyserMod: POST_SETTLEMENT
        AnalyserMod->>Portfolio: Get portfolio data
        AnalyserMod->>DataStructures: Collect daily performance
    end
    
    EventBus->>AnalyserMod: System EXIT
    AnalyserMod->>AnalyserMod: Calculate performance metrics
    AnalyserMod->>AnalyserMod: Generate reports/plots
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:177-206]()

## Key Performance Metrics

The system calculates and provides a comprehensive set of performance metrics to evaluate trading strategies:

| Category | Metrics | Description |
|----------|---------|-------------|
| Return Metrics | Total Returns, Annualized Returns, Unit Net Value | Measures of absolute performance |
| Risk Metrics | Volatility, Max Drawdown, Downside Risk | Measures of risk and variability |
| Risk-Adjusted | Sharpe Ratio, Sortino Ratio, Information Ratio | Metrics that balance returns against risk |
| Benchmark Relative | Alpha, Beta, Excess Returns, Tracking Error | Performance relative to benchmark |
| Trading Metrics | Win Rate, Profit-Loss Ratio, Turnover | Metrics related to trading activity |
| Time-Period Specific | Weekly/Monthly Metrics | Performance analysis across different time frames |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:354-492](), [rqalpha/mod/rqalpha_mod_sys_analyser/plot/consts.py:103-143]()

### Core Performance Metrics Calculation

The system calculates core performance metrics using the `Risk` class from `rqrisk`. This calculation process is triggered at the end of strategy execution.

```mermaid
graph TD
    subgraph "Performance Metrics Calculation"
        DR["Daily Returns"] --> Risk["Risk Class"]
        BDR["Benchmark Daily Returns"] --> Risk
        RFR["Risk-Free Rate"] --> Risk
        
        Risk --> |"Calculate"| BasicM["Basic Metrics"]
        Risk --> |"Calculate"| RiskM["Risk Metrics"]
        Risk --> |"Calculate"| BenchM["Benchmark Relative"]
        
        BasicM --> TR["Total Returns"]
        BasicM --> AR["Annualized Returns"]
        
        RiskM --> VOL["Volatility"]
        RiskM --> MD["Max Drawdown"]
        RiskM --> MDD["Max Drawdown Duration"]
        RiskM --> DSR["Downside Risk"]
        
        BenchM --> ALPHA["Alpha"]
        BenchM --> BETA["Beta"]
        BenchM --> EXRET["Excess Returns"]
        BenchM --> IR["Information Ratio"]
        
        TR --> UNV["Unit Net Value"]
    end
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:359-407]()

## Report and Visualization Generation

After calculating performance metrics, the system can generate reports and visualizations to help analyze strategy performance. The output formats include pickle files, plot images, and data frames.

```mermaid
graph TD
    subgraph "Report and Visualization Generation"
        PerfData["Performance Data"] --> Formats["Output Formats"]
        
        Formats --> Pickle["Pickle File Output"]
        Formats --> PDF["Report PDF"]
        Formats --> Plots["Visual Plots"]
        
        Pickle --> DataAnalysis["Further Data Analysis"]
        PDF --> Documentation["Performance Documentation"]
        Plots --> VisualInspection["Visual Analysis"]
        
        PerfData --> |"Extract"| TimeFrames["Time Frames"]
        TimeFrames --> DailyData["Daily Data"]
        TimeFrames --> WeeklyData["Weekly Data"]
        TimeFrames --> MonthlyData["Monthly Data"]
    end
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:513-567]()

## Benchmark Comparison

A key feature of the performance analysis system is the ability to compare strategy performance against a benchmark. The system supports both single benchmarks and weighted benchmark portfolios.

```mermaid
graph TD
    subgraph "Benchmark Comparison System"
        BConfig["Benchmark Configuration"] --> BParse["Parse Benchmark"]
        BParse --> BType["Benchmark Type"]
        
        BType --> Single["Single Instrument"]
        BType --> Weighted["Weighted Portfolio"]
        
        Single --> BData["Benchmark Data"]
        Weighted --> BPortfolio["Benchmark Portfolio"]
        
        BData --> BReturns["Benchmark Returns"]
        BPortfolio --> BReturns
        
        BReturns --> ExcessMetrics["Excess Performance Metrics"]
        Strategy["Strategy Returns"] --> ExcessMetrics
        
        ExcessMetrics --> ER["Excess Returns"]
        ExcessMetrics --> EAR["Excess Annual Returns"]
        ExcessMetrics --> EMD["Excess Drawdown"]
        ExcessMetrics --> ES["Excess Sharpe"]
    end
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:211-246](), [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:122-149]()

## Data Structures

The performance analysis system stores collected data in several key data structures:

### Internal Data Structures

| Data Structure | Purpose | Content |
|----------------|---------|---------|
| `_orders` | Store order information | List of orders placed during execution |
| `_trades` | Store trade information | List of executed trades |
| `_total_portfolios` | Store portfolio snapshots | Daily portfolio values and metrics |
| `_total_benchmark_portfolios` | Store benchmark data | Daily benchmark values |
| `_sub_accounts` | Store account-specific data | Per-account performance data |
| `_positions` | Store position data | Position information across time |
| `_daily_pnl` | Store daily P&L | Daily profit/loss values |
| `_benchmark_daily_returns` | Store benchmark returns | Daily benchmark return values |
| `_portfolio_daily_returns` | Store strategy returns | Daily strategy return values |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:60-73]()

### Output Data Structure

The system generates a comprehensive output structure containing all performance data:

```mermaid
graph TD
    subgraph "Performance Analysis Result Structure"
        Results["result_dict"] --> Summary["summary"]
        Results --> Trades["trades"]
        Results --> Portfolio["portfolio"]
        Results --> BenchP["benchmark_portfolio"]
        Results --> Accounts["*_account"]
        Results --> Positions["*_positions"]
        Results --> PosWeight["positions_weight"]
        Results --> YearlyRates["yearly_risk_free_rates"]
        Results --> Plots["plots"]
        
        Summary --> BasicM["Basic Metrics"]
        Summary --> RiskM["Risk Metrics"]
        Summary --> RelM["Relative Metrics"]
        Summary --> TimeM["Time Period Metrics"]
        
        Trades --> TradeInfo["Trade Details"]
        
        Portfolio --> PortValues["Portfolio Values"]
        Portfolio --> PortReturns["Portfolio Returns"]
        
        BenchP --> BenchValues["Benchmark Values"]
        BenchP --> BenchReturns["Benchmark Returns"]
    end
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:430-548]()

## Usage and Configuration

The performance analysis system is configurable through the RQAlpha configuration system. Key configuration options include:

| Option | Description |
|--------|-------------|
| `record` | Whether to record performance data |
| `plot` | Whether to generate performance plots |
| `output_file` | Path to save performance data in pickle format |
| `plot_save_file` | Path to save performance plots |
| `report_save_path` | Path to save performance report |
| `benchmark` | Benchmark specification for performance comparison |
| `plot_config.weekly_indicators` | Whether to show weekly indicators in plots |
| `plot_config.open_close_points` | Whether to show open/close points in plots |

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:98-118]()

## Integration with Event System

The performance analysis system integrates with RQAlpha's event system to collect data during strategy execution. This event-driven approach allows for real-time monitoring and analytics.

```mermaid
graph TD
    subgraph "Event-Based Data Collection"
        ESys["Event System"] --> Events["Events"]
        
        Events --> PSI["POST_SYSTEM_INIT"]
        Events --> BSR["BEFORE_STRATEGY_RUN"]
        Events --> TRADE["TRADE"]
        Events --> ORDER["ORDER_CREATION_PASS"]
        Events --> PS["POST_SETTLEMENT"]
        
        PSI --> |"Subscribe to events"| Init["Initialize Collection"]
        BSR --> |"Generate benchmark data"| BData["Benchmark Setup"]
        TRADE --> |"Collect trade info"| TCol["Trade Collection"]
        ORDER --> |"Collect order info"| OCol["Order Collection"]
        PS --> |"Collect daily data"| DCol["Daily Collection"]
        
        DCol --> PData["Portfolio Data"]
        DCol --> AccData["Account Data"]
        DCol --> PosData["Position Data"]
    end
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:177-206]()

## Performance Metrics Visualization

The system provides visualization capabilities to help analyze strategy performance, implemented through the plot module. The plots include returns comparison, drawdown analysis, and various performance indicators.

```mermaid
graph TD
    subgraph "Performance Visualization System"
        PData["Performance Data"] --> Plot["Plot Module"]
        
        Plot --> RetPlot["Returns Plot"]
        Plot --> DDPlot["Drawdown Plot"]
        Plot --> MetricsTable["Metrics Tables"]
        
        RetPlot --> StratRet["Strategy Returns"]
        RetPlot --> BenchRet["Benchmark Returns"]
        RetPlot --> ExcessRet["Excess Returns"]
        
        DDPlot --> MaxDD["Max Drawdown"]
        DDPlot --> DDDuration["Drawdown Duration"]
        
        MetricsTable --> BasicIndicators["Basic Indicators"]
        MetricsTable --> RiskIndicators["Risk Indicators"]
        MetricsTable --> RelativeIndicators["Relative Indicators"]
        
        Plot --> |"Output"| PlotOut["Plot Output"]
    end
```

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py:559-567](), [rqalpha/mod/rqalpha_mod_sys_analyser/plot/consts.py:60-185]()

## Conclusion

The Performance Analysis system in RQAlpha provides a comprehensive framework for evaluating trading strategies. It collects detailed performance data, calculates a wide range of metrics, and offers visualization tools to help users understand strategy behavior and effectiveness. The system integrates seamlessly with the event-driven architecture of RQAlpha, making it a core component of the backtesting and trading simulation process.

By using this system, traders and researchers can gain valuable insights into strategy performance, risk characteristics, and areas for improvement, ultimately leading to more informed trading decisions.

Sources: [rqalpha/mod/rqalpha_mod_sys_analyser/mod.py]()

---

