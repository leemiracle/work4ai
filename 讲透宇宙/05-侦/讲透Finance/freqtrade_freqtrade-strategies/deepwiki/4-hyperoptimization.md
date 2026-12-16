<!-- source: DeepWiki mcp.deepwiki.com · repo freqtrade/freqtrade-strategies · page 4 Hyperoptimization · fetched 2026-11-12 -->

# Hyperoptimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [README.md](README.md)
- [user_data/hyperopts/GodStraHo.py](user_data/hyperopts/GodStraHo.py)
- [user_data/strategies/berlinguyinca/AverageStrategy.py](user_data/strategies/berlinguyinca/AverageStrategy.py)

</details>



Hyperoptimization in the Freqtrade Strategies repository is a systematic process for finding optimal parameters for trading strategies. This document covers the hyperoptimization framework, its implementation, and how to use it to optimize strategy performance.

For information on specific hyperopt implementations like GodStraHo, see [GodStraHo Hyperoptimization](#4.1). For guidance on running backtests with optimized strategies, see [Backtesting and Optimization](#6.2).

## Introduction to Hyperoptimization

Hyperoptimization is a technique that automates the process of finding optimal strategy parameters through machine learning approaches. In Freqtrade, hyperoptimization uses genetic algorithms to search through a parameter space, evaluating different combinations by running backtests and measuring performance metrics.

Most strategies in the repository were designed using hyperopt calculations that systematically tested thousands of parameter combinations to find the most effective settings for various market conditions.

Sources: [README.md:46-47](), [user_data/hyperopts/GodStraHo.py:1-7]()

## Hyperoptimization Process

The hyperoptimization process involves defining parameter spaces, generating strategies with different parameter combinations, evaluating performance through backtesting, and selecting the best parameters.

### Hyperoptimization Workflow

```mermaid
flowchart TD
    A["Define Strategy with Hyperoptable Parameters"] --> B["Define Parameter Space"]
    B --> C["Generate Strategy Variants"]
    C --> D["Backtest Strategies"]
    D --> E["Evaluate Performance Metrics"]
    E --> F["Select Best Parameters"]
    F --> G["Apply to Final Strategy"]
    E -->|"Not Optimal"| C
    
    subgraph "Performance Metrics"
        PM1["Profit"]
        PM2["Sharpe Ratio"]
        PM3["Drawdown"]
        PM4["Win Rate"]
        PM5["Trade Count"]
    end
    
    E --- PM1
    E --- PM2
    E --- PM3
    E --- PM4
    E --- PM5
```

Sources: [user_data/hyperopts/GodStraHo.py:56-96](), [README.md:78-92]()

## Hyperoptable Parameters

Strategies in the repository implement hyperoptable parameters that can be optimized to improve performance. These parameters typically include:

1. **Technical Indicator Parameters** - Periods, thresholds, and values for technical indicators
2. **Entry Signal Parameters** - Conditions for entering trades
3. **Exit Signal Parameters** - Conditions for exiting trades
4. **Risk Management Parameters** - Stoploss, ROI table values
5. **Timeframe Parameters** - Optimal timeframes for the strategy

### Parameter Types

Freqtrade supports multiple parameter types for hyperoptimization:

| Parameter Type | Class | Description | Example |
|----------------|-------|-------------|---------|
| Categorical | `CategoricalParameter` | Selection from predefined values | Indicator selection |
| Integer | `IntParameter` | Integer within a range | MA periods |
| Decimal | `DecimalParameter` | Floating point within a range | Thresholds |
| Real | `Real` (in hyperopt space) | Floating point with higher precision | Signal thresholds |

Sources: [user_data/strategies/berlinguyinca/AverageStrategy.py:35-36](), [user_data/hyperopts/GodStraHo.py:62-72]()

## Hyperopt Implementation

Hyperoptimization in Freqtrade is implemented through the `IHyperOpt` interface. Strategy-specific hyperopt classes inherit from this interface and define parameter spaces and strategy generators.

### Core Components of a Hyperopt Implementation

```mermaid
classDiagram
    class "IHyperOpt" {
        +indicator_space() List[Dimension]
        +sell_indicator_space() List[Dimension]
        +buy_strategy_generator(params) Callable
        +sell_strategy_generator(params) Callable
    }
    
    class "GodStraHo" {
        +indicator_space() List[Dimension]
        +sell_indicator_space() List[Dimension]
        +buy_strategy_generator(params) Callable
        +sell_strategy_generator(params) Callable
    }
    
    class "Strategy" {
        +populate_indicators(dataframe, metadata) DataFrame
        +populate_entry_trend(dataframe, metadata) DataFrame
        +populate_exit_trend(dataframe, metadata) DataFrame
    }
    
    class "Dimension" {
        +Categorical
        +Integer
        +Real
    }
    
    "IHyperOpt" <|-- "GodStraHo"
    "IHyperOpt" --> "Dimension"
    "IHyperOpt" --> "Strategy"
```

Sources: [user_data/hyperopts/GodStraHo.py:54-199]()

### Parameter Space Definition

The parameter space defines the range of values hyperoptimization can explore. Each hyperoptable parameter is defined with:

1. A type (Categorical, Integer, Real)
2. A range of possible values
3. A name for identification

For example, in GodStraHo:

```mermaid
flowchart TD
    subgraph "Parameter Space Definition"
        A["DNA_SIZE = 1"]
        B["indicator_space()"]
        C["sell_indicator_space()"]
        
        B --> B1["Buy Indicator (Categorical)"]
        B --> B2["Buy Cross (Categorical)"]
        B --> B3["Buy Integer (Integer -1 to 101)"]
        B --> B4["Buy Real (Real -1.1 to 1.1)"]
        B --> B5["Buy Operation (Categorical)"]
        
        C --> C1["Sell Indicator (Categorical)"]
        C --> C2["Sell Cross (Categorical)"]
        C --> C3["Sell Integer (Integer -1 to 101)"]
        C --> C4["Sell Real (Real -0.01 to 1.01)"]
        C --> C5["Sell Operation (Categorical)"]
    end
```

Sources: [user_data/hyperopts/GodStraHo.py:56-145]()

### Strategy Generation

Hyperopt implementations provide strategy generators that create dynamic strategies based on parameter combinations. These generators create the `populate_entry_trend` and `populate_exit_trend` functions that incorporate the optimized parameters.

In GodStraHo, the strategy generators create complex conditions based on indicators, operations, and thresholds:

```mermaid
flowchart TD
    A["buy_strategy_generator(params)"] --> B["Create populate_entry_trend"]
    B --> C["For each DNA element"]
    C --> D["Extract parameters (OPR, IND, CRS, INT, REAL)"]
    D --> E["Create condition based on operation type"]
    E --> F["Combine conditions with logical AND"]
    F --> G["Set entry signal where conditions are met"]
    
    subgraph "Operation Types"
        OP1[">: Greater than"]
        OP2["<: Less than"]
        OP3["=: Equal to"]
        OP4["CA: Crossed Above"]
        OP5["CB: Crossed Below"]
        OP6[">I: Greater than Integer"]
        OP7["<I: Less than Integer"]
        OP8[">R: Greater than Real"]
    end
```

Sources: [user_data/hyperopts/GodStraHo.py:76-126](), [user_data/hyperopts/GodStraHo.py:148-199]()

## Using Hyperoptimization

To use hyperoptimization with Freqtrade strategies, you need to:

1. Create a hyperopt class that implements `IHyperOpt`
2. Define parameter spaces for entry and exit conditions
3. Define strategy generators for entry and exit logic
4. Run hyperopt with the appropriate command and parameters

### Running Hyperoptimization

Hyperoptimization is run using the Freqtrade CLI with the `hyperopt` command. For example:

```
freqtrade hyperopt --hyperopt GodStraHo --hyperopt-loss SharpeHyperOptLossDaily --spaces all --strategy GodStra --config config.json -e 100
```

This command runs the GodStraHo hyperopt with:
- SharpeHyperOptLossDaily as the optimization metric
- All parameter spaces included in the optimization
- The GodStra strategy as the base strategy
- 100 epochs of optimization

The result of hyperoptimization is a set of optimized parameters that can be applied to the strategy for improved performance.

Sources: [user_data/hyperopts/GodStraHo.py:6](), [README.md:46-47]()

## Advanced Hyperoptimization Concepts

### Parameter Space Segmentation

For efficient optimization, parameter spaces can be segmented and optimized separately:

```mermaid
flowchart TD
    A["Complete Parameter Space"] --> B["Buy Parameters"]
    A --> C["Sell Parameters"]
    A --> D["ROI Parameters"]
    A --> E["Stoploss Parameters"]
    A --> F["Trailing Parameters"]
    
    B --> B1["Run Hyperopt on Buy Space"]
    C --> C1["Run Hyperopt on Sell Space"]
    D --> D1["Run Hyperopt on ROI Space"]
    E --> E1["Run Hyperopt on Stoploss Space"]
    F --> F1["Run Hyperopt on Trailing Space"]
    
    B1 --> G["Combine Optimized Parameters"]
    C1 --> G
    D1 --> G
    E1 --> G
    F1 --> G
```

Sources: [user_data/hyperopts/GodStraHo.py:6]()

### Loss Functions

Hyperoptimization uses loss functions to evaluate strategy performance. Different loss functions prioritize different aspects of performance:

| Loss Function | Description | Optimization Priority |
|---------------|-------------|------------------------|
| SharpeHyperOptLossDaily | Maximizes Sharpe ratio | Risk-adjusted returns |
| SortinoHyperOptLossDaily | Maximizes Sortino ratio | Downside risk-adjusted returns |
| MaxDrawDownHyperOptLoss | Minimizes maximum drawdown | Capital preservation |
| ProfitDrawDownHyperOptLoss | Balances profit and drawdown | Balance between returns and risk |
| OnlyProfitHyperOptLoss | Maximizes total profit | Absolute returns |

Sources: [user_data/hyperopts/GodStraHo.py:6]()

## Implementation Examples

The repository includes several hyperopt implementations:

1. **GodStraHo** - A genetic approach to optimizing the GodStra strategy with a flexible "DNA" concept
2. **HeraclesHo** - Hyperopt for the Heracles strategy
3. **AverageHyperopt** - Optimizes the AverageStrategy parameters
4. **HO-SwingHighToSky** - Hyperopt for the SwingHighToSky strategy

Each implementation customizes the parameter space and strategy generation to suit the specific needs of the associated strategy.

Sources: [user_data/hyperopts/GodStraHo.py:1-199](), [README.md:46-47]()

---

