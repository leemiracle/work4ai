<!-- source: DeepWiki mcp.deepwiki.com · repo sadighian/crypto-rl · page 5 Technical Indicators · fetched 2026-12-07 -->

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indicators/ema.py](indicators/ema.py)
- [indicators/indicator.py](indicators/indicator.py)
- [indicators/rsi.py](indicators/rsi.py)
- [indicators/tests/test_indicators.py](indicators/tests/test_indicators.py)
- [indicators/tns.py](indicators/tns.py)

</details>



Technical indicators are mathematical calculations based on historical price and volume data that help identify patterns and signals for trading decisions. In the crypto-rl system, indicators serve as feature extractors that transform raw market data into meaningful signals used by reinforcement learning agents to make trading decisions.

This document covers the technical indicator framework and implementations available in the crypto-rl system. For information about how these indicators are used within trading environments, see [Trading Environments](#4).

## Indicator Framework Architecture

The indicator system is built on a flexible, extendable architecture that allows for various technical indicators to be implemented consistently and efficiently.

### Diagram: Technical Indicators Class Hierarchy

```mermaid
classDiagram
    class Indicator {
        <<abstract>>
        +__init__(label, window, alpha)
        +reset() abstract
        +step(**kwargs) abstract
        +calculate(*args, **kwargs) abstract
        +value property
        +label property
        +raw_value property
        +safe_divide(nom, denom) static
    }
    
    class RSI {
        +__init__(**kwargs)
        +reset()
        +step(price)
        +calculate()
        -last_price
        -ups
        -downs
    }
    
    class TnS {
        +__init__(**kwargs)
        +reset()
        +step(buys, sells)
        +calculate()
        -ups
        -downs
    }
    
    class ExponentialMovingAverage {
        +__init__(alpha)
        +step(value)
        +reset()
        +value property
        -_value
    }
    
    class IndicatorManager {
        +__init__()
        +get_labels()
        +add(name_and_indicator)
        +delete(index)
        +pop(index)
        +step(**kwargs)
        +reset()
        +get_value()
        -indicators
    }
    
    Indicator <|-- RSI
    Indicator <|-- TnS
    Indicator o-- ExponentialMovingAverage : "uses"
    IndicatorManager o-- Indicator : "manages"
```

Sources: 
- [indicators/indicator.py:9-125]()
- [indicators/rsi.py:6-89]()
- [indicators/tns.py:4-54]()
- [indicators/ema.py:9-52]()

## Base Indicator Class

The `Indicator` abstract base class defines the common interface for all technical indicators. It handles indicator value calculation, optional EMA smoothing, and provides utility methods.

Key features:

- **Initialization parameters**:
  - `label`: Indicator name
  - `window`: Rolling window size for calculations
  - `alpha`: Optional EMA decay rate(s) for smoothing

- **Abstract methods**:
  - `reset()`: Clears indicator values
  - `step(**kwargs)`: Updates indicator with new data
  - `calculate()`: Calculates indicator value

- **Properties**:
  - `value`: Returns the current indicator value (optionally EMA-smoothed)
  - `raw_value`: Returns the raw indicator value (without EMA smoothing)
  - `label`: Returns the indicator's label with window size and alpha (if applicable)

Sources:
- [indicators/indicator.py:9-125]()

### Diagram: Indicator Data Flow

```mermaid
flowchart TD
    Raw["Raw Market Data"] --> RSI["RSI Indicator"]
    Raw --> TnS["TnS Indicator"]
    
    RSI --> |"raw values"| RawOut["Raw Indicator Values"]
    TnS --> |"raw values"| RawOut
    
    RSI --> |"optional"| EMA["Exponential Moving Average"]
    TnS --> |"optional"| EMA
    
    EMA --> Smoothed["Smoothed Indicator Values"]
    
    RawOut --> IM["IndicatorManager"]
    Smoothed --> IM
    
    IM --> Features["Feature Vector for RL Agent"]
```

Sources:
- [indicators/indicator.py:44-59]()
- [indicators/indicator.py:61-84]()
- [indicators/indicator.py:128-223]()

## Implemented Indicators

The system currently implements two specialized technical indicators:

### Relative Strength Index (RSI)

The RSI indicator measures price momentum by comparing the magnitude of recent gains to recent losses.

Key characteristics:

- **Range**: Scaled to [-1, 1] (unlike traditional [0, 100])
- **Window**: Configurable rolling window size
- **Operation**: Tracks price changes using separate accumulators for upward and downward movements
- **Smoothing**: Optional EMA smoothing

Implementation details:
```
step(price):
    1. Calculate price percent change
    2. Add to appropriate accumulator (ups or downs)
    3. Maintain rolling window by removing oldest value
    4. Calculate current RSI value
    
calculate():
    1. Compute mean_ups and mean_downs
    2. gain = mean_ups - mean_downs
    3. loss = mean_ups + mean_downs
    4. return gain/loss (scaled to [-1, 1])
```

Sources:
- [indicators/rsi.py:6-89]()

### Time and Sales Indicator (TnS)

The TnS indicator measures trade flow imbalance by comparing buy and sell transactions.

Key characteristics:
- **Purpose**: Quantifies buying vs. selling pressure
- **Range**: Normalized to [-1, 1]
- **Interpretation**: Positive values indicate net buying pressure, negative values indicate net selling pressure
- **Smoothing**: Optional EMA smoothing

Implementation details:
```
step(buys, sells):
    1. Add current buy/sell volumes to respective accumulators
    2. Maintain rolling window by removing oldest values
    3. Calculate current TnS value
    
calculate():
    1. gain = ups - downs
    2. loss = ups + downs
    3. return gain/loss (scaled to [-1, 1])
```

Sources:
- [indicators/tns.py:4-54]()

## Exponential Moving Average (EMA)

The EMA component provides smoothing functionality for indicator values, calculating a weighted moving average where more recent values have greater weight.

Key features:
- **Performance**: O(1) time complexity for updates
- **Configuration**: Adjustable alpha parameter (decay factor)
- **Formula**: `New_EMA = (1-α) × Current_Value + α × Previous_EMA`

### Diagram: EMA Smoothing Process

```mermaid
sequenceDiagram
    participant I as "Indicator"
    participant E as "ExponentialMovingAverage"
    
    I->>I: calculate() raw value
    I->>E: step(value=raw_value)
    E->>E: Apply EMA formula
    Note right of E: New_EMA = (1-α) × Current_Value + α × Previous_EMA
    I->>I: value property access
    I->>E: value property access
    E-->>I: Return smoothed value
```

Sources:
- [indicators/indicator.py:51-59]()
- [indicators/ema.py:24-36]()

Helper functions:
- `load_ema(alpha)`: Creates appropriate EMA instance(s) based on parameters
- `apply_ema_all_data(ema, data)`: Applies EMA to an entire dataset
- `reset_ema(ema)`: Resets EMA instance(s)

Sources:
- [indicators/ema.py:55-132]()

## Indicator Manager

The `IndicatorManager` class provides a utility for managing multiple indicators simultaneously. This is particularly useful when using indicators with different window sizes or configurations.

Key features:
- Add/remove indicators
- Get labels for all managed indicators
- Update all indicators with a single function call
- Reset all indicators
- Retrieve values from all indicators as a feature vector

Usage example:
```python
# Create manager and add indicators
manager = IndicatorManager()
manager.add(('rsi_10', RSI(window=10)))
manager.add(('rsi_20', RSI(window=20)))
manager.add(('tns_10', TnS(window=10)))

# Update all indicators with new data
manager.step(price=100.0, buys=5.0, sells=3.0)

# Get all indicator values as a list
feature_vector = manager.get_value()
```

Sources:
- [indicators/indicator.py:128-223]()
- [indicators/tests/test_indicators.py:63-79]()

## Example Indicator Behavior

The table below demonstrates the expected behavior of indicators under different market conditions:

| Market Condition | RSI Value | TnS Value | Interpretation |
|------------------|-----------|-----------|----------------|
| Strong uptrend   | Near +1   | N/A       | Strong buying momentum |
| Strong downtrend | Near -1   | N/A       | Strong selling momentum |
| Heavy buy volume | N/A       | Near +1   | More buys than sells |
| Heavy sell volume| N/A       | Near -1   | More sells than buys |
| Balanced market  | Near 0    | Near 0    | No clear direction |

Sources:
- [indicators/tests/test_indicators.py:14-61]()

## Integration with Trading Environments

Technical indicators serve as feature extractors for the trading environments. The indicators process raw market data to generate signals that are incorporated into the observation space for reinforcement learning agents.

Integration workflow:
1. Indicators are instantiated and added to an `IndicatorManager`
2. Trading environments call `manager.step()` with new market data
3. The environment calls `manager.get_value()` to retrieve current indicator values
4. These values become part of the observation vector provided to the agent

This allows agents to base trading decisions on technical signals rather than raw price data alone.

Sources:
- [indicators/tests/test_indicators.py:109-130]()

## Adding New Indicators

To add a new technical indicator:

1. Create a new class that inherits from `Indicator`
2. Implement the required abstract methods:
   - `reset()`
   - `step(**kwargs)`
   - `calculate()`
3. Add the new indicator to an `IndicatorManager` for use in trading environments

This modular design allows for easy extension of the indicator framework.

Sources:
- [indicators/indicator.py:9-125]()

## Technical Considerations

Important technical points about the indicator implementation:

1. Indicators require a warm-up period equal to their window size before producing meaningful values
2. All indicators are normalized to [-1, 1] range for consistent scaling
3. The system supports both raw indicator values and EMA-smoothed values
4. Indicators are designed for incremental updates to support real-time trading environments

Sources:
- [indicators/indicator.py:22-25]()
- [indicators/rsi.py:37-40]()
- [indicators/tns.py:34-36]()

---

