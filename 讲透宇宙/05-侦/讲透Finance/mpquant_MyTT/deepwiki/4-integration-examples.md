<!-- source: DeepWiki mcp.deepwiki.com · repo mpquant/MyTT · page 4 Integration Examples · fetched 2026-11-12 -->

# Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)
- [example1.py](example1.py)
- [hb_hq_api.py](hb_hq_api.py)

</details>



This page documents practical integration examples of the MyTT library with external data sources and trading systems. This guide focuses on demonstrating how to connect MyTT's technical indicators with market data providers and how to implement trading signal generation. For detailed documentation of individual indicators, see [Technical Indicators Reference](#3).

## Data Integration Architecture

When integrating MyTT with external systems, the typical data flow follows a consistent pattern: data acquisition from an external source, transformation into compatible arrays, application of technical indicators, and finally generating actionable insights or signals.

```mermaid
flowchart LR
    subgraph "External Data Sources"
        A1["Crypto Exchanges (Huobi)"]
        A2["Stock Market APIs"]
        A3["CSV/Local Files"]
    end
    
    subgraph "Data Transformation"
        B1["Pandas DataFrame"]
        B2["OHLCV NumPy Arrays"]
    end
    
    subgraph "Technical Analysis (MyTT)"
        C1["Level 0: Core Functions"]
        C2["Level 1: Application Functions"]
        C3["Level 2: Indicators (MACD, KDJ, etc.)"]
    end
    
    subgraph "Output & Application"
        D1["Trading Signals"]
        D2["Visualization"]
        D3["Automated Trading"]
    end
    
    A1 & A2 & A3 --> B1
    B1 --> B2
    B2 --> C1 --> C2 --> C3
    C3 --> D1 & D2 & D3
```

Sources: [MyTT.py:16-20](), [example1.py:1-8](), [hb_hq_api.py:1-20]()

## Huobi Market Data Integration

MyTT includes a built-in integration with the Huobi cryptocurrency exchange through the `hb_hq_api.py` module. This integration allows fetching price data for cryptocurrencies and applying technical indicators directly.

### Integration Workflow

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant HBAPI as "hb_hq_api.py"
    participant Huobi as "Huobi API"
    participant MyTT as "MyTT.py"
    
    Client->>HBAPI: get_price('btc.usdt', count=120, frequency='1d')
    HBAPI->>Huobi: HTTPS Request
    Huobi-->>HBAPI: JSON Response
    HBAPI-->>Client: Pandas DataFrame
    Client->>Client: Extract OHLC arrays
    Client->>MyTT: Pass arrays to indicator functions
    MyTT-->>Client: Return indicator values
```

Sources: [hb_hq_api.py:10-20](), [example1.py:1-8]()

### Implementation Example

The following example shows how to fetch 120 days of Bitcoin price data and calculate moving averages and MACD using MyTT:

1. Fetch price data using the `get_price` function from `hb_hq_api` module
2. Extract OHLC values as NumPy arrays
3. Apply technical indicators from MyTT

Sources: [example1.py:1-18]()

## Data Transformation Patterns

### DataFrame to NumPy Array Conversion

MyTT functions operate on NumPy arrays rather than Pandas DataFrames directly. When integrating with data sources that return DataFrames, you must extract the relevant price arrays before applying indicators.

```mermaid
graph TD
    A["Pandas DataFrame<br>from Data Source"] --> B["Extract price columns<br>df.close.values, df.open.values, etc."]
    B --> C["NumPy Arrays<br>CLOSE, OPEN, HIGH, LOW"]
    C --> D["Apply MyTT Functions<br>MA(CLOSE, 5), MACD(CLOSE), etc."]
    D --> E["Indicator Results<br>as NumPy Arrays"]
```

Sources: [example1.py:6-7]()

### Common Transformation Pattern

The standard pattern for extracting the required data from a DataFrame is:

```
CLOSE = df.close.values
OPEN = df.open.values
HIGH = df.high.values
LOW = df.low.values
```

This pattern enables seamless integration with MyTT's indicator functions which expect NumPy arrays as inputs.

Sources: [example1.py:7]()

## Generating Trading Signals

MyTT provides several functions that can be used to generate trading signals by analyzing technical indicators. These functions can be integrated into trading strategies.

### Signal Generation Components

```mermaid
graph TD
    subgraph "Technical Indicators"
        A1["Moving Averages<br>MA, EMA, SMA"]
        A2["Oscillators<br>RSI, KDJ, CCI"]
        A3["Trend Indicators<br>MACD, BIAS"]
        A4["Volatility<br>BOLL, ATR"]
    end
    
    subgraph "Condition Detection"
        B1["CROSS Function<br>Detects crossovers"]
        B2["EXIST Function<br>Condition exists in timeframe"]
        B3["EVERY Function<br>Condition persists"]
        B4["BARSLAST Function<br>Time since condition"]
    end
    
    subgraph "Signal Generation"
        C1["Buy Signals"]
        C2["Sell Signals"]
        C3["Exit Signals"]
    end
    
    A1 & A2 & A3 & A4 --> B1 & B2 & B3 & B4
    B1 & B2 & B3 & B4 --> C1 & C2 & C3
```

Sources: [MyTT.py:93-140](), [example1.py:9-14]()

### Common Signal Patterns

MyTT supports several common signal generation patterns:

1. **Crossover Signals**: Using the `CROSS` function to detect when one line crosses another
   ```
   MA5 = MA(CLOSE, 5)
   MA10 = MA(CLOSE, 10)
   BUY_SIGNAL = CROSS(MA5, MA10)  # Bullish crossover
   SELL_SIGNAL = CROSS(MA10, MA5)  # Bearish crossover
   ```

2. **Threshold Signals**: Using comparison operators and conditional functions
   ```
   OVERBOUGHT = EVERY(RSI(CLOSE, 14) > 70, 3)  # Overbought for 3 consecutive periods
   OVERSOLD = EVERY(RSI(CLOSE, 14) < 30, 3)    # Oversold for 3 consecutive periods
   ```

3. **Divergence Detection**: Comparing price movement with indicator movement

Sources: [MyTT.py:120-124](), [example1.py:9-14]()

## Advanced Integration Examples

### Building a Complete Indicator System

The following example demonstrates integrating multiple MyTT indicators to create a comprehensive analysis system:

```mermaid
graph TD
    subgraph "Input Data"
        A["Market Data<br>OHLCV from Huobi API"]
    end
    
    subgraph "Trend Analysis"
        B1["MA(CLOSE, 5)<br>MA(CLOSE, 10)<br>MA(CLOSE, 20)"]
        B2["MACD(CLOSE)"]
        B3["BOLL(CLOSE)"]
    end
    
    subgraph "Momentum Analysis"
        C1["RSI(CLOSE, 14)"]
        C2["KDJ(CLOSE, HIGH, LOW)"]
    end
    
    subgraph "Volume Analysis"
        D1["OBV(CLOSE, VOL)"]
        D2["MFI(CLOSE, HIGH, LOW, VOL)"]
    end
    
    subgraph "Signal Generation"
        E1["CROSS Detection"]
        E2["Overbought/Oversold"]
        E3["Price Breakouts"]
    end
    
    A --> B1 & B2 & B3
    A --> C1 & C2
    A --> D1 & D2
    B1 & B2 & B3 --> E1 & E3
    C1 & C2 --> E2
    D1 & D2 --> E3
```

Sources: [MyTT.py:144-281](), [example1.py:1-18]()

### Combining MyTT with Custom Logic

MyTT indicators can be combined with custom trading logic to create sophisticated trading systems:

```mermaid
flowchart LR
    subgraph "Data Input"
        A1["Huobi API<br>get_price()"]
    end
    
    subgraph "Technical Analysis"
        B1["MyTT Indicators"]
    end
    
    subgraph "Custom Logic"
        C1["Risk Management"]
        C2["Position Sizing"]
        C3["Entry/Exit Rules"]
    end
    
    subgraph "Output"
        D1["Trading Decisions"]
    end
    
    A1 --> B1 --> C1 & C2 & C3 --> D1
```

Sources: [example1.py:1-18](), [MyTT.py:16-20]()

## Integration with External Visualization Systems

MyTT indicator values can be easily integrated with popular visualization libraries to create trading charts:

```mermaid
flowchart TD
    subgraph "Data Source"
        A["Huobi API<br>get_price()"]
    end
    
    subgraph "MyTT Processing"
        B1["Extract Arrays"]
        B2["Calculate Indicators<br>MA, MACD, BOLL, etc."]
    end
    
    subgraph "Visualization Libraries"
        C1["Matplotlib"]
        C2["Plotly"]
        C3["mplfinance"]
    end
    
    A --> B1 --> B2 --> C1 & C2 & C3
```

Sources: [example1.py:1-18]()

## Integration Considerations

When integrating MyTT with external systems, consider these important factors:

| Consideration | Description | Impact |
|--------------|-------------|--------|
| Data Frequency | Time frame of the data (1m, 15m, 1h, 1d) | Affects indicator sensitivity and signal timing |
| Historical Data Length | Number of candles/bars to fetch | Must be sufficient for the longest indicator calculation period |
| Data Preprocessing | Handling missing data, splits, adjustments | Ensures indicator accuracy |
| Array Alignment | Ensuring inputs and outputs align correctly | Prevents off-by-one errors in signal generation |
| Performance | Batch calculation vs. real-time updates | Impacts system responsiveness |

Sources: [example1.py:6](), [hb_hq_api.py:11-13]()

## Error Handling in Integration Scenarios

When integrating MyTT with external data sources, proper error handling is crucial:

```mermaid
flowchart TD
    A["External API Call"] -->|Success| B["Process Data"]
    A -->|Failure| C["Error Handling"]
    B -->|Valid Data| D["Apply MyTT Indicators"]
    B -->|Invalid/Missing Values| C
    C -->|Retry| A
    C -->|Fallback| E["Use Alternative Data Source"]
    C -->|Log & Skip| F["Continue with Partial Data"]
```

Sources: [hb_hq_api.py:10-20]()

## Summary

MyTT provides a flexible framework for integrating technical analysis capabilities with external data sources and trading systems. By following the patterns described in this guide, you can effectively incorporate MyTT's indicators into your trading infrastructure, whether for manual analysis, automated trading, or backtesting systems.

For detailed information on specific integrations, refer to:
- [Working with Huobi API](#4.1) for cryptocurrency-specific integration
- [Creating Trading Signals](#4.2) for signal generation examples
- [Technical Indicators Reference](#3) for comprehensive indicator documentation

---

