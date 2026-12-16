<!-- source: DeepWiki mcp.deepwiki.com · repo bbfamily/abu · page 8 Advanced Features and ML Integration · fetched 2026-11-19 -->

# Advanced Features and ML Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuFixes.py](abupy/CoreBu/ABuFixes.py)
- [abupy/MLBu/ABuMLPd.py](abupy/MLBu/ABuMLPd.py)
- [abupy/MarketBu/ABuDataCache.py](abupy/MarketBu/ABuDataCache.py)
- [abupy/SimilarBu/ABuCorrcoef.py](abupy/SimilarBu/ABuCorrcoef.py)
- [abupy/TradeBu/ABuTradeDrawer.py](abupy/TradeBu/ABuTradeDrawer.py)
- [abupy/UmpBu/ABuUmpEdgeDeg.py](abupy/UmpBu/ABuUmpEdgeDeg.py)
- [abupy/UmpBu/ABuUmpEdgeFull.py](abupy/UmpBu/ABuUmpEdgeFull.py)
- [abupy/UmpBu/ABuUmpEdgeMul.py](abupy/UmpBu/ABuUmpEdgeMul.py)
- [abupy/UmpBu/ABuUmpEdgePrice.py](abupy/UmpBu/ABuUmpEdgePrice.py)
- [abupy/UmpBu/ABuUmpEdgeWave.py](abupy/UmpBu/ABuUmpEdgeWave.py)
- [abupy/UmpBu/ABuUmpMainDeg.py](abupy/UmpBu/ABuUmpMainDeg.py)
- [abupy/UmpBu/ABuUmpMainFull.py](abupy/UmpBu/ABuUmpMainFull.py)

</details>



This page describes the advanced machine learning (ML) capabilities in the Abu Quantitative Trading System, detailing how ML is integrated into trading strategies, how to implement custom ML models, and how to utilize advanced features like similarity analysis and grid search optimization. For basic trading strategy components, see [Trading Strategy Framework](#4).

## Machine Learning Framework Overview

Abu implements ML integration through the `AbuMLPd` base class, which provides a standardized interface for machine learning models. This framework allows traders to build custom ML models for price prediction, volatility classification, and trading signal filtering.

```mermaid
classDiagram
    class AbuML {
        +fit()
        +predict()
        +cross_val_score()
        +feature_selection()
        +plot_learning_curve()
        +plot_decision_function()
    }
    
    class AbuMLPd {
        <<abstract>>
        +make_xy()
        +__getattr__()
        +__call__()
    }
    
    class ClosePredict {
        +make_xy()
    }
    
    class BtcBigWaveClf {
        +make_xy()
        +btc_siblings_df()
    }
    
    class UmpDegFiter {
        +make_xy()
    }
    
    AbuMLPd "has" --> AbuML : fiter
    AbuMLPd <|-- ClosePredict
    AbuMLPd <|-- BtcBigWaveClf
    AbuMLPd <|-- UmpDegFiter
```

Sources: [abupy/MLBu/ABuMLPd.py:24-66](), [abupy/CoreBu/ABuFixes.py:193-328]()

## ML Model Implementation

Abu provides several ML model implementations that demonstrate different applications:

### Price Prediction Model

The `ClosePredict` class implements a regression model for predicting stock closing prices based on other price data and market features:

```python
# Example usage
close_predict = ClosePredict()
close_predict.adaboost_regressor_best()  # Select best AdaBoost regressor
close_predict.fit()  # Train the model
predictions = close_predict.predict(new_data)  # Make predictions
close_predict.feature_selection()  # Analyze feature importance
```

### Volatility Classification Model

The `BtcBigWaveClf` class demonstrates a classification approach for identifying high-volatility Bitcoin trading days:

```python
# How volatility is defined in the model
btc['big_wave'] = (btc.high - btc.low) / btc.pre_close > 0.055
```

This model applies innovative feature engineering by combining data from three consecutive trading days to create a rich feature set for prediction.

Sources: [abupy/MLBu/ABuMLPd.py:70-105](), [abupy/MLBu/ABuMLPd.py:158-289]()

## The Umpire Decision System

One of Abu's most innovative ML applications is the Umpire Decision System, which uses trained ML models to evaluate and filter trading signals.

```mermaid
flowchart TD
    A["Trading Signal"] --> B["Main Umpire"]
    B -- "Pass" --> C["Edge Umpire"]
    B -- "Block" --> D["Signal Rejected"]
    C -- "Pass" --> E["Execute Trade"]
    C -- "Block" --> F["Signal Rejected"]
    
    subgraph "Main Umpires"
    M1["AbuUmpMainDeg<br>(Trend Angles)"]
    M2["AbuUmpMainFull<br>(All Features)"]
    end
    
    subgraph "Edge Umpires"
    E1["AbuUmpEdgeDeg<br>(Trend Angles)"]
    E2["AbuUmpEdgePrice<br>(Price Ranking)"]
    E3["AbuUmpEdgeWave<br>(Wave Scoring)"]
    E4["AbuUmpEdgeMul<br>(Mixed Features)"]
    E5["AbuUmpEdgeFull<br>(All Features)"]
    end
    
    B --- M1
    B --- M2
    C --- E1
    C --- E2
    C --- E3
    C --- E4
    C --- E5
```

Sources: [abupy/UmpBu/ABuUmpMainDeg.py:17-146](), [abupy/UmpBu/ABuUmpMainFull.py:17-180]()

### Main Umpires

Main Umpires make primary decisions on whether to block or allow a trading signal. They're trained on historical trade results to recognize patterns associated with successful trades.

Key Main Umpire implementations:

| Umpire Class | Features Used | Purpose |
|--------------|---------------|---------|
| `AbuUmpMainDeg` | Trend fitting angles | Evaluate signals based on price trend directions |
| `AbuUmpMainFull` | Comprehensive feature set | Evaluate signals using all available features |

Sources: [abupy/UmpBu/ABuUmpMainDeg.py:95-146](), [abupy/UmpBu/ABuUmpMainFull.py:143-180]()

### Edge Umpires

Edge Umpires provide secondary filtering for trades that pass the Main Umpire. They focus on specific aspects of the signal to refine the decision.

Key Edge Umpire implementations:

| Umpire Class | Features Used | Purpose |
|--------------|---------------|---------|
| `AbuUmpEdgeDeg` | Trend angles | Evaluate trade based on price trend angles |
| `AbuUmpEdgePrice` | Price ranking | Evaluate relative price position |
| `AbuUmpEdgeWave` | Wave scores | Evaluate price oscillation patterns |
| `AbuUmpEdgeMul` | Mixed feature subset | Evaluate using a single feature from each category |
| `AbuUmpEdgeFull` | All features | Comprehensive evaluation using all features |

Sources: [abupy/UmpBu/ABuUmpEdgeDeg.py:97-148](), [abupy/UmpBu/ABuUmpEdgePrice.py:99-123](), [abupy/UmpBu/ABuUmpEdgeWave.py:98-122](), [abupy/UmpBu/ABuUmpEdgeMul.py:101-129](), [abupy/UmpBu/ABuUmpEdgeFull.py:120-157]()

## Feature Engineering

Abu provides extensive feature engineering capabilities that power both the Umpire system and custom ML models. These features extract meaningful signals from raw price data.

```mermaid
classDiagram
    class AbuMLFeature {
        +get_feature_ump_keys()
    }
    
    class AbuFeatureDeg {
        +buy_deg_ang21
        +buy_deg_ang42
        +buy_deg_ang60
        +buy_deg_ang252
    }
    
    class AbuFeaturePrice {
        +buy_price_rank60
        +buy_price_rank90
        +buy_price_rank120
        +buy_price_rank252
    }
    
    class AbuFeatureWave {
        +buy_wave_score1
        +buy_wave_score2
        +buy_wave_score3
    }
    
    class AbuFeatureAtr {
        +buy_atr_std
    }
    
    class AbuFeatureJump {
        +buy_jump_up_power
        +buy_jump_down_power
        +buy_diff_up_days
        +buy_diff_down_days
    }
    
    AbuMLFeature <|-- AbuFeatureDeg
    AbuMLFeature <|-- AbuFeaturePrice
    AbuMLFeature <|-- AbuFeatureWave
    AbuMLFeature <|-- AbuFeatureAtr
    AbuMLFeature <|-- AbuFeatureJump
```

Key feature categories include:

1. **Trend Angle Features** (`AbuFeatureDeg`)
   - Measure the slope angle of price trends over various time periods
   - Example: `buy_deg_ang21` calculates the slope of the 21-day price trend

2. **Price Ranking Features** (`AbuFeaturePrice`)
   - Calculate the current price's relative position within historical ranges
   - Example: `buy_price_rank252` measures where today's price ranks in the last 252 days

3. **Wave Score Features** (`AbuFeatureWave`)
   - Assess price oscillation patterns and wave characteristics
   - Example: `buy_wave_score1`, `buy_wave_score2`, `buy_wave_score3` score different aspects of price waves

4. **Volatility Features** (`AbuFeatureAtr`)
   - Measure price volatility using Average True Range (ATR)
   - Example: `buy_atr_std` standardizes the ATR for comparison

5. **Jump Features** (`AbuFeatureJump`)
   - Detect significant price jumps or gaps
   - Example: `buy_jump_up_power` measures the strength of upward price jumps

Sources: [abupy/UmpBu/ABuUmpMainFull.py:40-52](), [abupy/UmpBu/ABuUmpEdgeFull.py:40-52]()

## Similarity Analysis

Abu implements a powerful similarity analysis system to identify securities with similar price patterns. This functionality is valuable for diversification, correlation trading, and finding historical analogs.

```mermaid
flowchart LR
    A["Price Data"] --> B["Correlation Methods"]
    B --> C["Similarity Matrix"]
    C --> D["Find Similar Securities"]
    
    subgraph "Correlation Methods"
    B1["Pearson Correlation<br>ECoreCorrType.E_CORE_TYPE_PEARS"]
    B2["Spearman Correlation<br>ECoreCorrType.E_CORE_TYPE_SPERM"]
    B3["Sign Correlation<br>ECoreCorrType.E_CORE_TYPE_SIGN"]
    B4["Rolling Correlation<br>ECoreCorrType.E_CORE_TYPE_ROLLING"]
    end
```

The similarity analysis system offers multiple correlation calculation methods:

1. **Pearson Correlation** - Standard linear correlation
2. **Spearman Correlation** - Rank-based correlation for non-linear relationships
3. **Sign Correlation** - Direction-only correlation (ignores magnitude)
4. **Rolling Correlation** - Time-weighted correlation with higher weights on recent data

Key functions include:

- `corr_xy` - Calculate correlation between two time series
- `corr_matrix` - Generate correlation matrix for multiple securities 
- `rolling_corr` - Calculate weighted correlation with time decay

Example applications:
- Identifying related stocks for sector analysis
- Finding substitute securities for unavailable markets
- Building diversified portfolios based on correlation structures

Sources: [abupy/SimilarBu/ABuCorrcoef.py:23-44](), [abupy/SimilarBu/ABuCorrcoef.py:46-81](), [abupy/SimilarBu/ABuCorrcoef.py:122-205]()

## Grid Search Optimization

Abu includes a grid search module for systematic optimization of strategy parameters. This approach explores parameter combinations to identify optimal settings.

The grid search process:

```mermaid
flowchart TD
    A["Define Parameter Grid"] --> B["Generate Parameter Combinations"]
    B --> C["Execute Backtest for Each Combination"]
    C --> D["Evaluate Performance Metrics"]
    D --> E["Identify Optimal Parameters"]
```

Grid search optimization helps:
- Find optimal parameter values systematically
- Reduce overfitting by evaluating performance across multiple metrics
- Discover non-obvious parameter interactions
- Create more robust strategies

## Visualization and Analysis Tools

Abu provides comprehensive tools for visualizing and analyzing ML-based trading strategies.

Key visualization functions in `ABuTradeDrawer`:

1. `plot_his_trade` - Visualizes individual trades with buy/sell points and highlights profit/loss regions
2. `plot_capital_info` - Displays capital changes over time with trend analysis
3. `plot_bk_xd` and `plot_kp_xd` - Visualize breakout points and key price levels

For ML model analysis, Abu integrates with scikit-learn's visualization capabilities:

- Feature importance analysis
- Decision tree visualization
- Learning curve analysis
- Decision boundary visualization

Sources: [abupy/TradeBu/ABuTradeDrawer.py:32-138](), [abupy/TradeBu/ABuTradeDrawer.py:141-187]()

## Integration Example: Combining Umpires with Trading Strategies

To demonstrate how to integrate ML components with trading strategies, here's a conceptual example:

```python
from abupy import ABuPickTimeWorker, ABuUmpManager
from abupy import AbuUmpMainDeg, AbuUmpEdgePrice

# Create strategy
strategy = ABuPickTimeWorker(...)

# Create and configure Umpire manager
ump_manager = ABuUmpManager()

# Add main umpire for primary filtering
ump_manager.add_ump_main(AbuUmpMainDeg)

# Add edge umpire for secondary refinement
ump_manager.add_ump_edge(AbuUmpEdgePrice)

# Attach umpire manager to strategy
strategy.set_ump_manager(ump_manager)

# Run backtest with ML-enhanced strategy
result = strategy.run_pick_time_work()
```

This integration allows traditional technical analysis strategies to benefit from ML-based filtering, significantly improving performance by removing potentially unsuccessful trades.

## Summary

Abu's advanced features and ML integration provide powerful tools for developing sophisticated trading strategies. The combination of:

1. A flexible ML framework with `AbuMLPd`
2. Innovative Umpire system for ML-based trade filtering
3. Extensive feature engineering capabilities
4. Similarity analysis for finding correlated securities
5. Grid search for systematic parameter optimization
6. Comprehensive visualization and analysis tools

Creates a robust environment for developing, testing, and implementing ML-enhanced trading strategies.

To learn more about specific ML models used in Abu, see [Machine Learning Models](#8.1). For grid search optimization techniques, see [Grid Search Optimization](#8.2). To explore similarity analysis in depth, see [Similarity Analysis](#8.3).

---

