<!-- source: DeepWiki mcp.deepwiki.com · repo hugo2046/QuantsPlaybook · page 6 Implementation Examples · fetched 2026-11-12 -->

# Implementation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SignalMaker/README.md](SignalMaker/README.md)
- [SignalMaker/__init__.py](SignalMaker/__init__.py)
- [SignalMaker/alligator_indicator_timing.py](SignalMaker/alligator_indicator_timing.py)
- [SignalMaker/hht_signal.py](SignalMaker/hht_signal.py)
- [SignalMaker/noise_area.py](SignalMaker/noise_area.py)
- [SignalMaker/qrs.py](SignalMaker/qrs.py)
- [SignalMaker/requirements.txt](SignalMaker/requirements.txt)
- [SignalMaker/utils.py](SignalMaker/utils.py)
- [SignalMaker/vmacd_mtm.py](SignalMaker/vmacd_mtm.py)

</details>



This page provides concrete examples of how to use the various quantitative trading components in the QuantsPlaybook repository. We focus primarily on showing practical implementation of market timing strategies and factor construction approaches. For a general overview of the repository structure, see [Repository Structure](#1.1). For detailed explanations of specific algorithms and methodologies, refer to the respective wiki pages under [Market Timing Strategies](#2) and [Factor Construction](#3).

## SignalMaker Module Implementation

The SignalMaker module serves as a unified framework for generating various types of trading signals. This section demonstrates how to implement each signal generation approach in the module.

### SignalMaker Architecture

Below is the architecture of the SignalMaker module, showing its key components and their relationships.

```mermaid
flowchart TB
    User["Client Code"] --> |"imports and uses"| SignalMaker

    subgraph "SignalMaker System"
        Utils["utils.py"] --> |"provides utilities for"| HHT & NoiseArea & QRS & Alligator & VMACD
        
        HHT["HHT/HT Signal Module"]
        NoiseArea["Noise Area Module"]
        QRS["QRS Module"]
        Alligator["Alligator Indicator Module"]
        VMACD["VMACD MTM Module"]
    end
    
    MarketData["Market Data"] --> |"input to"| SignalMaker
    SignalMaker --> |"generates"| Signals["Trading Signals"]
```

Sources: [SignalMaker/README.md:8-83](), [SignalMaker/__init__.py]()

### HHT/HT Signal Implementation

The Hilbert-Huang Transform (HHT) and Hilbert Transform (HT) signals are used for trend identification. These implementations provide methods to detect market trends by analyzing the phase information of price series.

```mermaid
flowchart TB
    Data["Price Data\n(DataFrame with close)"] --> HT["get_ht_signal()"]
    Data --> HHT["get_hht_signal()"]
    
    HT --> |"ma_period, ht_period"| HTProcess["1. Smooth price\n2. Take difference\n3. Apply Hilbert transform\n4. Check phase in threshold"]
    HHT --> |"hht_period, imf_index, max_imf, method"| HHTProcess["1. Decompose using EMD/VMD\n2. Select IMF component\n3. Apply Hilbert transform\n4. Check phase in threshold"]
    
    HTProcess --> Signal["Binary Signal\n(0 or 1)"]
    HHTProcess --> Signal
```

To implement HT signal generation:

```python
from SignalMaker.hht_signal import get_ht_signal

# Assuming hs300_df has a 'close' column
signal_df = get_ht_signal(hs300_df, ma_period=60, ht_period=30)
```

To implement HHT signal generation:

```python
from SignalMaker.hht_signal import get_hht_signal

# Using EMD algorithm
signal_df = get_hht_signal(hs300_df, hht_period=60, imf_index=2, max_imf=9, method="EMD")

# Using VMD algorithm
signal_df = get_hht_signal(hs300_df, hht_period=60, imf_index=2, max_imf=9, method="VMD")
```

The generated signal will be 1 when the market is in an uptrend and 0 otherwise, based on the phase information derived from the transforms.

Sources: [SignalMaker/README.md:12-36](), [SignalMaker/hht_signal.py:24-232]()

### Noise Area Implementation

The Noise Area module is designed to identify price ranges where market noise dominates and no clear trend exists. This is particularly useful for intraday momentum strategies.

```python
from SignalMaker.noise_area import NoiseArea

# Using minute-level price data with OHLCV columns
index_signal = NoiseArea(index_price).fit(window=14)
# Returns DataFrame with columns: ubound, signal, lbound
```

The implementation calculates upper and lower bounds around a volume-weighted average price (VWAP). When price breaks out of these bounds, it signals the potential start of a trend.

Sources: [SignalMaker/README.md:38-49](), [SignalMaker/noise_area.py:1-171]()

### QRS Signal Implementation

QRS (Quantitative Resistance Support) signal is an enhanced version of the RSRS (Resistance Support Relative Strength) model. It evaluates the relative strength between support and resistance levels.

```python
from SignalMaker.qrs import QRSCreator

# low_df and high_df are DataFrames with index=date, columns=code
qrs = QRSCreator(low_df, high_df)
signal_df = qrs.fit(regression_window=18, zscore_window=600)
```

The QRS implementation uses linear regression between low and high prices, calculating the beta coefficient and standardizing it with a z-score to generate trading signals.

Sources: [SignalMaker/README.md:51-63](), [SignalMaker/qrs.py:1-362]()

### Alligator Indicator Implementation

The Alligator indicator combines several smoothed moving averages to identify market trends and potential trading opportunities.

```python
from SignalMaker.alligator_indicator_timing import get_alligator_signal, get_ao_indicator_signal, get_macd_signal

# Alligator line signal
alligator_signal = get_alligator_signal(close_df)

# Awesome Oscillator signal (AO)
ao_signal = get_ao_indicator_signal(high_df, low_df)

# MACD signal
macd_signal = get_macd_signal(close_df)
```

The Alligator indicator consists of three lines (jaw, teeth, and lips) that represent different moving averages. The relative positions of these lines signal market conditions:
- When lines are intertwined: no clear trend (sleeping alligator)
- When lines separate in order (jaw, teeth, lips from bottom to top): uptrend
- When lines separate in reverse order: downtrend

Sources: [SignalMaker/README.md:64-82](), [SignalMaker/alligator_indicator_timing.py:1-634]()

## Implementation Workflow Examples

The following diagram illustrates the typical workflow for implementing a quantitative strategy using the components in this repository:

```mermaid
flowchart LR
    Research["Research Phase\n(Review papers/reports)"] --> |"Understand methodology"| Implementation["Implementation Phase"]
    Implementation --> |"Import modules"| SignalGeneration["Signal Generation\n(Using SignalMaker)"]
    SignalGeneration --> |"Generate signals"| Strategy["Strategy Definition"]
    Strategy --> |"Define entry/exit rules"| Backtest["Backtesting"]
    Backtest --> |"Analyze results"| Refinement["Refinement"]
    Refinement --> |"Adjust parameters"| SignalGeneration
    Backtest --> |"If satisfactory"| Deployment["Deployment"]
```

Sources: [SignalMaker/README.md:1-83](), [README.md:12-17]()

### Implementation Example: HHT-based Market Timing

The following example demonstrates a complete implementation workflow for an HHT-based market timing strategy.

```mermaid
sequenceDiagram
    participant Data as "Market Data"
    participant HHT as "HHT Signal Module"
    participant Strategy as "Trading Strategy"
    participant Evaluation as "Performance Evaluation"
    
    Data->>HHT: Load index price data
    HHT->>HHT: Decompose using EMD/VMD
    HHT->>HHT: Apply Hilbert Transform
    HHT->>HHT: Calculate phase and generate signal
    HHT->>Strategy: Provide binary signal
    Strategy->>Strategy: Define entry/exit based on signal
    Strategy->>Evaluation: Backtest strategy
    Evaluation->>Strategy: Provide performance metrics
    Strategy->>HHT: Adjust parameters if needed
```

Implementation code using SignalMaker:

```python
# 1. Import required modules
import pandas as pd
from SignalMaker.hht_signal import get_hht_signal

# 2. Load market data
index_data = pd.read_csv('path_to_data.csv')
index_data['date'] = pd.to_datetime(index_data['date'])
index_data = index_data.set_index('date')

# 3. Generate HHT signal
signal_df = get_hht_signal(
    index_data, 
    hht_period=60,   # Window size for HHT
    imf_index=2,     # IMF component to use
    max_imf=9,       # Maximum number of IMFs to extract
    method="EMD"     # Decomposition method (EMD or VMD)
)

# 4. Implement trading strategy
def backtest_strategy(prices, signals):
    # Simple buy when signal=1, sell when signal=0 strategy
    position = signals['binary_signal'].shift(1)  # Use previous day's signal
    returns = prices.pct_change() * position
    return returns.cumsum()

# 5. Backtest and evaluate
strategy_returns = backtest_strategy(index_data['close'], signal_df)
```

Sources: [SignalMaker/hht_signal.py:118-145](), [SignalMaker/README.md:12-36]()

### Implementation Example: QRS Market Timing

Below is an example of implementing the QRS market timing strategy:

```python
# 1. Import required modules
import pandas as pd
from SignalMaker.qrs import QRSCreator

# 2. Prepare high and low price data
# Data should be in format: index=date, columns=securities
low_df = pd.read_csv('low_prices.csv', index_col='date', parse_dates=True)
high_df = pd.read_csv('high_prices.csv', index_col='date', parse_dates=True)

# 3. Create QRS instance and generate signals
qrs = QRSCreator(low_df, high_df)
signal_df = qrs.fit(
    regression_window=18,    # N parameter in the paper
    zscore_window=600,       # M parameter in the paper
    n=2,                     # Power for correlation adjustment
    adjust_regulation=False, # Whether to adjust the regulation term
    use_simple_beta=False    # Whether to use simple beta without correlation
)

# 4. Implementation of trading strategy
def qrs_strategy(signal_df, threshold=1.0):
    # Buy when signal > threshold, sell when signal < -threshold
    position = pd.Series(0, index=signal_df.index)
    position[signal_df > threshold] = 1 
    position[signal_df < -threshold] = -1
    return position

# 5. Generate trading positions
positions = qrs_strategy(signal_df['security_code'], threshold=1.0)
```

Sources: [SignalMaker/qrs.py:87-319](), [SignalMaker/README.md:51-63]()

### Implementation Example: Alligator Indicator Market Timing

The following example demonstrates how to implement a strategy based on the Alligator indicator for market timing:

```python
# 1. Import required modules
import pandas as pd
from SignalMaker.alligator_indicator_timing import get_alligator_signal, get_ao_indicator_signal

# 2. Load market data
close_df = pd.read_csv('close_prices.csv', index_col='date', parse_dates=True)
high_df = pd.read_csv('high_prices.csv', index_col='date', parse_dates=True)
low_df = pd.read_csv('low_prices.csv', index_col='date', parse_dates=True)

# 3. Generate Alligator and AO signals
alligator_signal = get_alligator_signal(
    close_df,
    periods=(13, 8, 5),   # Jaw, Teeth, Lips periods
    lag=(8, 5, 3),        # Jaw, Teeth, Lips lag periods
    keep_pre_status=True  # Maintain previous position when no signal
)

ao_signal = get_ao_indicator_signal(
    high_df, 
    low_df,
    window=3,             # Window for consecutive up/down movements
    keep_pre_status=True  # Maintain previous position when no signal
)

# 4. Combine signals for enhanced strategy
combined_signal = pd.DataFrame(index=close_df.index)
combined_signal['position'] = 0

# Buy when both signals are positive, sell when both negative
combined_signal['position'][(alligator_signal == 1) & (ao_signal == 1)] = 1
combined_signal['position'][(alligator_signal == -1) & (ao_signal == -1)] = -1
```

Sources: [SignalMaker/alligator_indicator_timing.py:81-268](), [SignalMaker/alligator_indicator_timing.py:270-349](), [SignalMaker/README.md:64-82]()

## Data Requirements and Processing

Implementing these strategies requires specific data structures. The table below outlines the data requirements for each signal type in the SignalMaker module:

| Signal Type | Required Data | Format | Minimum History | Key Parameters |
|-------------|---------------|--------|----------------|----------------|
| HHT/HT | Close prices | DataFrame with 'close' column | 60+ days | hht_period, imf_index, max_imf |
| Noise Area | OHLCV data | DataFrame with OHLCV columns | 14+ days | window |
| QRS | Low & High prices | Two DataFrames: index=date, columns=code | 618+ days (18+600) | regression_window, zscore_window |
| Alligator | Close, High, Low | DataFrame: index=date, columns=code | 13+ days | periods, lag |
| AO | High & Low prices | Two DataFrames | 34+ days | window |
| MACD | Close prices | DataFrame | 26+ days | - |

Sources: [SignalMaker/hht_signal.py:118-145](), [SignalMaker/noise_area.py:53-77](), [SignalMaker/qrs.py:87-319](), [SignalMaker/alligator_indicator_timing.py:81-268]()

## Integration Examples

The power of the SignalMaker module comes from its ability to combine multiple signals for enhanced trading strategies. Below is an example of integrating multiple signals:

```python
# 1. Generate individual signals
hht_signal = get_hht_signal(close_df, 60, 2, 9, "EMD")
qrs_signal = QRSCreator(low_df, high_df).fit(18, 600)
alligator_signal = get_alligator_signal(close_df)
ao_signal = get_ao_indicator_signal(high_df, low_df)

# 2. Normalize signals to common scale (-1 to 1)
normalized_signals = pd.DataFrame(index=close_df.index)
normalized_signals['hht'] = hht_signal['binary_signal'] * 2 - 1  # Convert 0/1 to -1/1
normalized_signals['qrs'] = qrs_signal.apply(lambda x: min(max(x, -1), 1))  # Clip to [-1, 1]
normalized_signals['alligator'] = alligator_signal
normalized_signals['ao'] = ao_signal

# 3. Define signal combination logic
def combine_signals(row):
    # Example: Majority voting
    signals = [row['hht'], row['qrs'], row['alligator'], row['ao']]
    valid_signals = [s for s in signals if not np.isnan(s)]
    if not valid_signals:
        return 0
    return 1 if sum(valid_signals) > 0 else -1

# 4. Apply combination logic
normalized_signals['combined'] = normalized_signals.apply(combine_signals, axis=1)
```

This integration approach allows for more robust signal generation by combining the strengths of multiple methodologies.

Sources: [SignalMaker/README.md:1-83]()

## Factor Construction Implementation Examples

While the SignalMaker module primarily focuses on market timing, the repository also includes implementations for factor construction. Below is an example of implementing the volume-based factor from the repository:

```python
# Example implementation of a volume-based factor
import pandas as pd
import numpy as np

# 1. Load price and volume data
price_df = pd.read_csv('price_data.csv', index_col='date', parse_dates=True)
volume_df = pd.read_csv('volume_data.csv', index_col='date', parse_dates=True)

# 2. Calculate volume momentum factor
def calculate_volume_momentum(price, volume, window=20):
    # Calculate price-volume correlation
    rolling_corr = pd.DataFrame(index=price.index, columns=price.columns)
    
    for ticker in price.columns:
        # Calculate rolling correlation between price changes and volume
        price_changes = price[ticker].pct_change()
        rolling_corr[ticker] = price_changes.rolling(window).corr(volume[ticker])
    
    # Calculate z-score of correlation
    zscore = (rolling_corr - rolling_corr.rolling(252).mean()) / rolling_corr.rolling(252).std()
    
    return zscore

# 3. Generate factor values
volume_momentum_factor = calculate_volume_momentum(price_df, volume_df, window=20)

# 4. Rank stocks based on factor
def rank_stocks(factor_df, date):
    # Get factor values for specific date
    factors = factor_df.loc[date].dropna()
    
    # Rank stocks (higher value is better)
    ranks = factors.rank(ascending=False)
    
    # Normalize ranks to [0, 1]
    normalized_ranks = (ranks - ranks.min()) / (ranks.max() - ranks.min())
    
    return normalized_ranks

# 5. Select top stocks based on factor ranking
selected_date = '2023-01-15'
ranked_stocks = rank_stocks(volume_momentum_factor, selected_date)
top_stocks = ranked_stocks[ranked_stocks > 0.8].index.tolist()
```

For more detailed factor construction examples, see [Factor Construction Implementation Examples](#6.2).

Sources: [README.md:224-385]()

## Summary

This page demonstrated practical implementation examples for various quantitative strategies in the QuantsPlaybook repository. The SignalMaker module provides a unified framework for generating trading signals based on different methodologies, including HHT/HT, QRS, Alligator indicators, and more.

Key implementation steps typically include:
1. Importing the appropriate modules from SignalMaker
2. Preparing the required market data in the correct format
3. Generating signals using the chosen methodology
4. Implementing trading rules based on the signals
5. Backtesting and refining the strategy

By combining multiple signal types, users can create more robust trading strategies that capture different market aspects. Additionally, factor construction implementations provide alternative approaches to security selection and portfolio construction.

For more detailed information about specific market timing methodologies, see [Market Timing Strategies](#2). For in-depth exploration of factor construction, refer to [Factor Construction](#3).

---

