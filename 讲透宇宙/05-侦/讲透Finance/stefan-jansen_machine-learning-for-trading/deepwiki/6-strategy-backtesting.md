<!-- source: DeepWiki mcp.deepwiki.com · repo stefan-jansen/machine-learning-for-trading · page 6 Strategy Backtesting · fetched 2026-11-12 -->

# Strategy Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_market_and_fundamental_data/03_data_providers/02_yfinance_demo.ipynb](02_market_and_fundamental_data/03_data_providers/02_yfinance_demo.ipynb)
- [05_strategy_evaluation/README.md](05_strategy_evaluation/README.md)
- [08_ml4t_workflow/00_data/data_prep.py](08_ml4t_workflow/00_data/data_prep.py)
- [08_ml4t_workflow/02_vectorized_backtest.ipynb](08_ml4t_workflow/02_vectorized_backtest.ipynb)
- [08_ml4t_workflow/03_backtesting_with_backtrader.ipynb](08_ml4t_workflow/03_backtesting_with_backtrader.ipynb)
- [08_ml4t_workflow/04_ml4t_workflow_with_zipline/02_backtesting_with_zipline.ipynb](08_ml4t_workflow/04_ml4t_workflow_with_zipline/02_backtesting_with_zipline.ipynb)
- [08_ml4t_workflow/04_ml4t_workflow_with_zipline/03_ml4t_with_zipline.ipynb](08_ml4t_workflow/04_ml4t_workflow_with_zipline/03_ml4t_with_zipline.ipynb)
- [08_ml4t_workflow/README.md](08_ml4t_workflow/README.md)
- [09_time_series_models/README.md](09_time_series_models/README.md)
- [10_bayesian_machine_learning/README.md](10_bayesian_machine_learning/README.md)
- [13_unsupervised_learning/README.md](13_unsupervised_learning/README.md)
- [14_working_with_text_data/README.md](14_working_with_text_data/README.md)
- [15_topic_modeling/README.md](15_topic_modeling/README.md)
- [16_word_embeddings/README.md](16_word_embeddings/README.md)
- [17_deep_learning/README.md](17_deep_learning/README.md)
- [20_autoencoders_for_conditional_risk_factors/README.md](20_autoencoders_for_conditional_risk_factors/README.md)

</details>



Strategy backtesting is the process of simulating a trading strategy using historical data to evaluate how it would have performed in the past. This is a critical step in the machine learning for trading (ML4T) workflow, allowing traders and researchers to gather evidence from historical data before deploying a strategy in live markets and risking financial resources. This page covers the key components of strategy backtesting, including different backtesting approaches, popular frameworks, integration with machine learning models, and important considerations for accurate performance evaluation.

For information about strategy evaluation and portfolio optimization after backtesting, see [Portfolio Optimization and Performance Evaluation](#5).

## Backtesting Approaches

There are two primary approaches to strategy backtesting, each with its own advantages and use cases:

```mermaid
flowchart LR
    A["Backtesting Approaches"] --> B["Vectorized Backtesting"]
    A --> C["Event-Driven Backtesting"]
    
    B --> B1["Simplified & Fast"]
    B --> B2["Matrix Operations"]
    B --> B3["Limited Realism"]
    
    C --> C1["Realistic Simulation"]
    C --> C2["Event-Based Processing"]
    C --> C3["Market Mechanics"]
    C --> C4["Computationally Intensive"]
```

Sources: [08_ml4t_workflow/README.md:93-103]()</code>

### Vectorized Backtesting

Vectorized backtesting is the most basic approach, using matrix operations to quickly simulate strategy performance:

- **Implementation**: Multiplies a signal vector (target position sizes) with asset return vectors
- **Advantages**: Fast, simple, and memory-efficient
- **Limitations**: Doesn't account for realistic trading constraints like liquidity, execution details, or market impact

```python
# Simplified vectorized backtest example
signals * returns = strategy_returns
```

Sources: [08_ml4t_workflow/README.md:97-99](), [08_ml4t_workflow/02_vectorized_backtest.ipynb]()

### Event-Driven Backtesting

Event-driven backtesting simulates the actual trading process by iterating through historical data chronologically and reacting to events (e.g., new price data, executions):

- **Implementation**: Processes market events one at a time and executes the trading logic at each step
- **Advantages**: More realistic simulation that can account for execution details, slippage, and market impact
- **Limitations**: Computationally intensive and more complex to implement

Event-driven frameworks like Zipline and Backtrader handle the iteration over historical data, allowing your strategy to react to market events as they would occur in real-time trading.

Sources: [08_ml4t_workflow/README.md:93-96]()

## Key Components of a Backtesting System

```mermaid
flowchart TD
    A["Backtesting System"] --> B["Data Management"]
    A --> C["Strategy Logic"]
    A --> D["Execution Engine"]
    A --> E["Performance Evaluation"]
    
    B --> B1["Historical Data"]
    B --> B2["Asset Universe"]
    B --> B3["Point-in-Time Data"]
    
    C --> C1["Signal Generation"]
    C --> C2["Position Sizing"]
    C --> C3["Risk Management"]
    
    D --> D1["Order Generation"]
    D --> D2["Simulated Execution"]
    D --> D3["Portfolio Tracking"]
    
    E --> E1["Performance Metrics"]
    E --> E2["Risk Analysis"]
    E --> E3["Strategy Visualization"]
```

Sources: [08_ml4t_workflow/README.md:107-115]()

## Popular Backtesting Frameworks

Two widely used Python frameworks for backtesting are Backtrader and Zipline. Each has its own architecture and approach to handling backtests.

### Backtrader

Backtrader is a flexible, user-friendly Python library for local backtests with a large and active community.

```mermaid
flowchart TB
    subgraph "Backtrader Cerebro Architecture"
        Cerebro["Cerebro
        Orchestrates Overall Process"] --> DataFeeds["Data Feeds
        OHLCV + Custom Data"]
        Cerebro --> Strategy["Strategy
        Trading Logic & Rules"]
        Cerebro --> Broker["Broker
        Order Execution & Position Management"]
        Cerebro --> Analyzers["Analyzers
        Performance Evaluation"]
        
        Strategy --> buy["buy()"]
        Strategy --> sell["sell()"]
        Strategy --> order_target["order_target()"]
        
        Analyzers --> PyFolio["PyFolio Analyzer
        Performance Metrics"]
    end
```

**Key Components:**
- **Cerebro**: The central "brain" that orchestrates the backtesting process
- **Data Feeds**: Providers of OHLCV and other data
- **Strategy**: Defines trading logic and rules
- **Broker**: Handles order execution and position management
- **Analyzers**: Evaluate performance metrics

**Implementation Example:**
```python
# Basic Backtrader workflow
cerebro = bt.Cerebro()  # Create "brain" instance
cerebro.adddata(data)   # Add data
cerebro.addstrategy(MyStrategy)  # Add strategy
cerebro.run()  # Run backtest
```

Sources: [08_ml4t_workflow/README.md:118-132](), [08_ml4t_workflow/03_backtesting_with_backtrader.ipynb]()

### Zipline

Zipline is an event-driven backtesting system maintained by Quantopian that facilitates algorithm development and live trading.

```mermaid
flowchart TB
    subgraph "Zipline Pipeline Architecture"
        run_algorithm["run_algorithm()
        Main Entry Point"] --> initialize["initialize()
        Setup & Configuration"]
        run_algorithm --> before_trading_start["before_trading_start()
        Daily Pre-Market Logic"]
        run_algorithm --> handle_data["handle_data()
        Bar-by-Bar Logic"]
        
        initialize --> attach_pipeline["attach_pipeline()
        Connect Pipeline to Algorithm"]
        initialize --> schedule_function["schedule_function()
        Schedule Trading Activities"]
        
        Pipeline["Pipeline
        Factor Computation"] --> CustomFactor["CustomFactor
        Custom Alpha Calculations"]
        Pipeline --> Filters["Filters
        Asset Selection"]
        
        before_trading_start --> pipeline_output["pipeline_output()
        Get Pipeline Results"]
    end
```

**Key Components:**
- **Pipeline API**: Computes alpha factors for a cross-section of securities
- **Factors**: Compute values from historical data
- **Filters**: Select securities based on criteria
- **Algorithm**: Contains the trading logic through lifecycle methods (initialize, before_trading_start, etc.)

**Implementation Example:**
```python
# Basic Zipline workflow
def initialize(context):
    attach_pipeline(make_pipeline(), 'my_pipeline')
    schedule_function(rebalance, date_rules.every_day(), time_rules.market_open())

def before_trading_start(context, data):
    context.pipeline_output = pipeline_output('my_pipeline')

def rebalance(context, data):
    # Trading logic based on pipeline output
```

Sources: [08_ml4t_workflow/README.md:146-151](), [08_ml4t_workflow/04_ml4t_workflow_with_zipline/02_backtesting_with_zipline.ipynb]()

## Integrating ML Models with Backtests

Machine learning models generate signals that can be used to drive trading decisions in a backtest. The integration process generally follows these steps:

```mermaid
flowchart LR
    A["Feature Engineering"] --> B["ML Model Training"]
    B --> C["Signal Generation"]
    C --> D["Trading Rules"]
    D --> E["Position Sizing"]
    E --> F["Order Execution"]
    F --> G["Performance Evaluation"]
```

Sources: [08_ml4t_workflow/README.md:37-45]()

### With Zipline

In Zipline, ML models can be integrated using the Pipeline API by creating custom factors that incorporate model predictions:

```mermaid
flowchart TB
    subgraph "ML Integration with Zipline"
        DataFrameLoader["DataFrameLoader
        Loads Prediction Data"] --> SignalData["SignalData
        Custom Dataset"]
        
        SignalData --> MLSignal["MLSignal
        Custom Factor"]
        
        MLSignal --> Pipeline["Pipeline
        Combines Signals"]
        
        Pipeline --> LongSignals["Long Signals
        Top N Positive Predictions"]
        Pipeline --> ShortSignals["Short Signals
        Bottom N Negative Predictions"]
        
        LongSignals --> Rebalance["rebalance()
        Position Management"]
        ShortSignals --> Rebalance
    end
```

The integration process involves:
1. Creating a custom dataset to hold predictions
2. Using `DataFrameLoader` to load predictions into the Pipeline
3. Creating a custom factor to process and rank predictions
4. Generating long/short signals based on predicted returns
5. Executing trades based on signals

Sources: [08_ml4t_workflow/04_ml4t_workflow_with_zipline/02_backtesting_with_zipline.ipynb:316-437]()

### With Backtrader

In Backtrader, ML model predictions can be loaded as custom data columns and accessed within a strategy:

```mermaid
flowchart TB
    subgraph "ML Integration with Backtrader"
        SignalData["SignalData
        Custom PandasData Class"] --> MLStrategy["MLStrategy
        Trading Logic"]
        
        MLStrategy --> next["next()
        Bar-by-Bar Logic"]
        
        next --> predicted["data.predicted[0]
        Access Prediction"]
        
        predicted --> LongPositions["Long Positions
        Positive Predictions"]
        predicted --> ShortPositions["Short Positions
        Negative Predictions"]
        
        LongPositions --> order_target_percent["order_target_percent()
        Position Management"]
        ShortPositions --> order_target_percent
    end
```

The integration process involves:
1. Creating a custom data class that extends `PandasData` to include predictions
2. Loading predictions alongside price data
3. Creating a strategy that accesses predictions through the data object
4. Generating trading signals based on predictions
5. Managing positions using order methods

Sources: [08_ml4t_workflow/03_backtesting_with_backtrader.ipynb:165-276]()

## Common Pitfalls and Best Practices

Backtesting involves several potential pitfalls that can lead to misleading results. Understanding and addressing these issues is critical for obtaining reliable insights from your backtests.

### Data-Related Pitfalls

- **Look-ahead bias**: Using information not available at the time of decision-making
- **Survivorship bias**: Testing only on assets that survived to the present
- **Data snooping/overfitting**: Excessive strategy optimization on the same dataset

### Simulation-Related Pitfalls

- **Market impact**: Not accounting for how trades affect market prices
- **Execution assumptions**: Unrealistic assumptions about trade execution
- **Transaction costs**: Inadequate modeling of commissions, slippage, and other costs

### Statistical Pitfalls

- **Multiple testing bias**: Running many strategy variants on the same data leads to false discoveries
- **Sample specificity**: Strategy performs well only on the sample period used for development

Sources: [08_ml4t_workflow/README.md:52-72]()

## Evaluating Backtest Performance

```mermaid
flowchart LR
    A["Backtest Results"] --> B["Return Metrics"]
    A --> C["Risk Metrics"]
    A --> D["Risk-Adjusted Metrics"]
    
    B --> B1["Total Return"]
    B --> B2["Annual Return"]
    B --> B3["Win Rate"]
    
    C --> C1["Volatility"]
    C --> C2["Maximum Drawdown"]
    C --> C3["Downside Deviation"]
    
    D --> D1["Sharpe Ratio"]
    D --> D2["Sortino Ratio"]
    D --> D3["Calmar Ratio"]
```

Common performance metrics include:

| Metric | Description |
|--------|-------------|
| Sharpe Ratio | Return per unit of risk (volatility) |
| Maximum Drawdown | Largest peak-to-trough decline |
| Annual Return | Annualized performance |
| Volatility | Standard deviation of returns |
| Win Rate | Percentage of profitable trades |
| Sortino Ratio | Return per unit of downside risk |
| Calmar Ratio | Return per unit of maximum drawdown |

Pyfolio is a popular tool for evaluating backtest performance, offering comprehensive tearsheets and visualizations.

Sources: [05_strategy_evaluation/README.md:34-48](), [08_ml4t_workflow/04_ml4t_workflow_with_zipline/02_backtesting_with_zipline.ipynb:708-715]()

## The ML4T Backtesting Workflow

The complete machine learning for trading backtesting workflow integrates data preparation, feature engineering, model training, signal generation, and performance evaluation:

```mermaid
flowchart TD
    A["Market Data"] --> B["Feature Engineering"]
    B --> C["ML Model Training"]
    C --> D["Signal Generation"]
    D --> E["Strategy Implementation"]
    E --> F["Backtesting"]
    F --> G["Performance Evaluation"]
    G --> H["Strategy Refinement"]
    H -->|Iteration| B
    
    subgraph "Data Preparation"
        A
        B
    end
    
    subgraph "Model Development"
        C
        D
    end
    
    subgraph "Strategy Simulation"
        E
        F
    end
    
    subgraph "Analysis & Optimization"
        G
        H
    end
```

Sources: [08_ml4t_workflow/README.md:36-45]()

## Conclusion

Strategy backtesting is a critical step in the trading strategy development process, providing insights into how strategies might perform in real markets without risking actual capital. By understanding the different approaches, frameworks, potential pitfalls, and evaluation methods, you can create more robust and reliable backtests for your algorithmic trading strategies.

When moving from backtesting to live trading, remember that past performance is not indicative of future results. Always validate strategies with out-of-sample testing and paper trading before deploying with real capital.

---

