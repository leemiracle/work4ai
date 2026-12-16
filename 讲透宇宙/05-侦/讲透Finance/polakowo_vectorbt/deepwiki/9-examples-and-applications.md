<!-- source: DeepWiki mcp.deepwiki.com · repo polakowo/vectorbt · page 9 Examples and Applications · fetched 2026-11-12 -->

# Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/BitcoinDMAC.ipynb](examples/BitcoinDMAC.ipynb)
- [examples/MACDVolume.ipynb](examples/MACDVolume.ipynb)
- [examples/PortingBTStrategy.ipynb](examples/PortingBTStrategy.ipynb)
- [examples/StopSignals.ipynb](examples/StopSignals.ipynb)
- [examples/WalkForwardOptimization.ipynb](examples/WalkForwardOptimization.ipynb)
- [tests/notebooks/generic.ipynb](tests/notebooks/generic.ipynb)
- [tests/notebooks/ohlcv.ipynb](tests/notebooks/ohlcv.ipynb)
- [tests/notebooks/plotting.ipynb](tests/notebooks/plotting.ipynb)

</details>



This document provides practical examples demonstrating how to use vectorbt for real-world trading strategy development, backtesting, and analysis. It covers complete workflows from data acquisition through strategy evaluation, showcasing vectorbt's capabilities through concrete implementations.

For detailed API documentation of individual components used in these examples, see:
- Indicators: [Indicators](#3)
- Signals: [Signals](#4)
- Portfolio Simulation: [Portfolio Simulation](#5)
- Performance Analysis: [Records and Analysis](#6)

---

## Overview

The vectorbt library includes several comprehensive example notebooks that demonstrate end-to-end strategy development workflows. These examples illustrate:

- **Complete strategy implementations**: From data download to performance evaluation
- **Parameter optimization**: Systematic exploration of strategy parameter spaces
- **Statistical validation**: Comparing strategies against baselines and random trading
- **Visualization techniques**: Heatmaps, 3D cubes, and interactive plots
- **Walk-forward optimization**: Avoiding overfitting through proper validation

Each example follows vectorbt's core principle of vectorized operations, processing thousands of parameter combinations simultaneously rather than iterating through them sequentially.

---

## Trading Strategy Examples

This section provides an overview of key example notebooks that demonstrate various trading strategies and vectorbt features. Each example highlights specific aspects of the library, from basic indicator-based strategies to advanced optimization and comparison techniques.

For details on each example, see [Trading Strategy Examples](#9.1).

### Bitcoin DMAC Strategy

The Dual Moving Average Crossover (DMAC) strategy demonstrates fundamental vectorbt usage patterns. This example shows how to test a simple moving average crossover strategy on Bitcoin with systematic parameter exploration. It covers data acquisition, indicator calculation, signal generation, portfolio simulation, and various visualization techniques like 2D heatmaps and 3D volume plots for performance analysis across parameter combinations.

**Example Notebook**: [examples/BitcoinDMAC.ipynb]()

**Sources**: [examples/BitcoinDMAC.ipynb:1-8]()

### Stop Signals Analysis

This example focuses on large-scale parameter exploration and statistical validation of different exit strategies. It tests multiple stop types (stop loss, trailing stop, take profit) across 10 cryptocurrencies, 400 time windows, and 100 stop values each, totaling 2 million backtests. This showcases vectorbt's efficiency in handling massive parameter spaces and comparing strategy performance against random baselines.

**Example Notebook**: [examples/StopSignals.ipynb]()

**Sources**: [examples/StopSignals.ipynb:1-7]()

### Walk-Forward Optimization

The walk-forward optimization example demonstrates a robust methodology to prevent overfitting by separating training and testing periods. It illustrates how to configure and execute a walk-forward analysis, optimizing strategy parameters on historical data and validating them on unseen data across multiple windows.

**Example Notebook**: [examples/WalkForwardOptimization.ipynb]()

**Sources**: [examples/WalkForwardOptimization.ipynb:1-3]()

### MACD with Volume Strategy

This example demonstrates how to build multi-indicator strategies and implement custom signal logic. It combines the Moving Average Convergence Divergence (MACD) indicator with volume-based confirmation to generate entry and exit signals, showcasing how to integrate multiple conditions for more sophisticated trading rules.

**Example Notebook**: [examples/MACDVolume.ipynb]()

**Sources**: [examples/MACDVolume.ipynb:1-2]()

### Porting a Backtrader Strategy

This notebook provides a guide on how to port an existing strategy from the `backtrader` library to `vectorbt`. It demonstrates the process of translating strategy logic and comparing the results between the two frameworks, which is useful for users migrating from other backtesting solutions.

**Example Notebook**: [examples/PortingBTStrategy.ipynb]()

**Sources**: [examples/PortingBTStrategy.ipynb:1-22]()

---

## Interactive Dashboards

Vectorbt can be integrated into interactive applications, such as Dash dashboards, to provide dynamic visualizations and real-time analysis.

For details, see [Interactive Dashboards](#9.2).

---

## Automation and Notifications

The library supports automation of data updates and strategy execution, along with notification systems for real-time alerts.

For details, see [Automation and Notifications](#9.3).

---

## Complete Integration Example

Here's how all components work together in a typical strategy development workflow:

```mermaid
graph TB
    subgraph "1. Configuration"
        Settings["vbt.settings<br/>fees, slippage, init_cash"]
        Params["Strategy parameters<br/>arrays/ranges"]
    end
    
    subgraph "2. Data"
        Download["YFData.download()"]
        OHLCV["OHLCV DataFrames"]
    end
    
    subgraph "3. Indicators"
        IndRun["IndicatorFactory.run()"]
        IndOutput["Indicator outputs<br/>MultiIndex columns"]
    end
    
    subgraph "4. Signals"
        SigGen["Signal generation<br/>crossed_above, etc."]
        SigClean["Signal cleaning<br/>clean(), first()"]
        Entry["Entry signals"]
        Exit["Exit signals"]
    end
    
    subgraph "5. Backtest"
        PFCreate["Portfolio.from_signals()"]
        Simulate["Numba simulation<br/>all combinations"]
        PFObject["Portfolio results"]
    end
    
    subgraph "6. Analysis"
        Stats["pf.stats()"]
        Trades["pf.trades"]
        Returns["pf.returns"]
        Plots["pf.plot()"]
    end
    
    subgraph "7. Optimization"
        Best["Find best params<br/>idxmax()"]
        Validate["Walk-forward<br/>validation"]
    end
    
    subgraph "8. Comparison"
        Baseline["vs Buy & Hold"]
        Random["vs Random"]
        Statistical["Statistical tests"]
    end
    
    Settings --> PFCreate
    Params --> IndRun
    Download --> OHLCV
    OHLCV --> IndRun
    IndRun --> IndOutput
    IndOutput --> SigGen
    SigGen --> SigClean
    SigClean --> Entry
    SigClean --> Exit
    Entry --> PFCreate
    Exit --> PFCreate
    PFCreate --> Simulate
    Simulate --> PFObject
    PFObject --> Stats
    PFObject --> Trades
    PFObject --> Returns
    PFObject --> Plots
    Stats --> Best
    Best --> Validate
    PFObject --> Baseline
    PFObject --> Random
    Baseline --> Statistical
    Random --> Statistical
```

### Typical Code Flow

1.  **Setup**: Configure global settings via `vbt.settings`
2.  **Data**: Download data with buffer for indicator warmup
3.  **Indicators**: Calculate indicators with parameter broadcasting
4.  **Signals**: Generate and clean entry/exit signals
5.  **Backtest**: Run portfolio simulation with all combinations
6.  **Analysis**: Extract metrics, trades, and visualize results
7.  **Optimization**: Identify best parameters and validate
8.  **Comparison**: Compare against baselines and random strategies

**Sources**: All example notebooks demonstrate this workflow with variations

---

## Summary

The examples demonstrate vectorbt's key capabilities:

| Capability | Example | Files |
|------------|---------|-------|
| Simple strategies | Bitcoin DMAC | [examples/BitcoinDMAC.ipynb]() |
| Large-scale testing | 2M backtest study | [examples/StopSignals.ipynb]() |
| Multi-indicator logic | MACD + Volume | [examples/MACDVolume.ipynb]() |
| Proper validation | Walk-forward | [examples/WalkForwardOptimization.ipynb]() |
| Parameter optimization | Grid search + heatmaps | All notebooks |
| Statistical testing | Random baselines | [examples/StopSignals.ipynb]() |
| Visualization | Plots, heatmaps, animations | All notebooks |
| Porting strategies | Backtrader to vectorbt | [examples/PortingBTStrategy.ipynb]() |

Each example follows vectorbt's vectorized approach, processing multiple parameter combinations simultaneously for computational efficiency. The notebooks serve as templates for developing your own strategies while demonstrating best practices for avoiding overfitting and validating results.

**Sources**: [examples/BitcoinDMAC.ipynb](), [examples/StopSignals.ipynb](), [examples/MACDVolume.ipynb](), [examples/WalkForwardOptimization.ipynb](), [examples/PortingBTStrategy.ipynb]()

---

