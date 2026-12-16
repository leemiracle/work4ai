<!-- source: DeepWiki mcp.deepwiki.com · repo mpquant/Ashare · page 3 Technical Analysis with MyTT · fetched 2026-11-12 -->

# Technical Analysis with MyTT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Demo2.py](Demo2.py)
- [MyTT.py](MyTT.py)

</details>



MyTT (My Technical Tools) is a Python library for technical analysis of stock market data, providing a comprehensive set of functions to calculate common technical indicators used in financial trading. It works in conjunction with the Ashare data retrieval module to analyze stock price data and generate actionable insights. For information about retrieving stock data, see [Ashare Library](#2).

## Library Overview

MyTT implements a hierarchical structure of functions organized into three logical layers, with each higher level building upon the functions provided by lower levels. This design enables both simplicity for common use cases and flexibility for advanced applications.

```mermaid
flowchart TD
    subgraph "MyTT Function Hierarchy"
        direction TB
        L0["Level 0: Core Utility Functions"]
        L1["Level 1: Application Functions"]
        L2["Level 2: Technical Indicators"]
        
        L0 --> L1
        L0 --> L2
        L1 --> L2
    end
    
    subgraph "Level 0 Examples"
        MA["MA() - Moving Average"]
        EMA["EMA() - Exponential Moving Average"]
        REF["REF() - Reference/Shift Values"]
        SUM["SUM() - Summation"]
    end
    
    subgraph "Level 1 Examples"
        CROSS["CROSS() - Price Crossing"]
        COUNT["COUNT() - Condition Counting"]
        EVERY["EVERY() - Condition Check"]
    end
    
    subgraph "Level 2 Examples"
        MACD["MACD() - Moving Average Convergence Divergence"]
        KDJ["KDJ() - Stochastic Oscillator"]
        BOLL["BOLL() - Bollinger Bands"]
    end
    
    L0 --> Level0["Level 0 Examples"]
    L1 --> Level1["Level 1 Examples"]
    L2 --> Level2["Level 2 Examples"]
    
    Level0 --- MA & EMA & REF & SUM
    Level1 --- CROSS & COUNT & EVERY
    Level2 --- MACD & KDJ & BOLL
```

Sources: [MyTT.py:7-183]()

## Function Layer Architecture

### Core Utility Functions (Level 0)

These are the fundamental building blocks used to construct more complex indicators. They perform basic mathematical and data manipulation operations on price series.

| Function | Description | Example Usage |
|----------|-------------|---------------|
| `MA(S, N)` | Moving average of series S over N periods | `MA(CLOSE, 5)` for 5-day moving average |
| `EMA(S, N)` | Exponential moving average | `EMA(CLOSE, 12)` for 12-day EMA |
| `REF(S, N)` | References value N periods ago | `REF(CLOSE, 1)` for previous close |
| `SUM(S, N)` | Sum of values over N periods | `SUM(VOL, 5)` for 5-day volume sum |
| `HHV(S, N)` | Highest value over N periods | `HHV(HIGH, 10)` for 10-day high |
| `LLV(S, N)` | Lowest value over N periods | `LLV(LOW, 10)` for 10-day low |
| `STD(S, N)` | Standard deviation over N periods | `STD(CLOSE, 20)` for price volatility |
| `DIFF(S, N)` | Difference between current and past value | `DIFF(CLOSE)` for daily price change |

Sources: [MyTT.py:7-54]()

### Application Functions (Level 1)

These functions implement common technical analysis logic using the core utility functions as building blocks. They handle conditional logic and pattern recognition.

| Function | Description | Example Usage |
|----------|-------------|---------------|
| `CROSS(S1, S2)` | Detects when one series crosses above another | `CROSS(MA(CLOSE,5), MA(CLOSE,10))` for golden cross |
| `COUNT(S_BOOL, N)` | Counts how many times a condition is true | `COUNT(CLOSE>OPEN, 10)` counts positive days |
| `EVERY(S_BOOL, N)` | Tests if condition is true for all N periods | `EVERY(CLOSE>OPEN, 3)` checks for 3 up days |
| `EXIST(S_BOOL, N)` | Tests if condition is true at least once | `EXIST(CLOSE>3000, 5)` checks price threshold |
| `BARSLAST(S_BOOL)` | Periods since condition last occurred | `BARSLAST(CLOSE/REF(CLOSE)>=1.1)` days since 10% rise |

Sources: [MyTT.py:56-83]()

### Technical Indicators (Level 2)

These functions implement complete technical indicators used by traders to analyze market trends, momentum, and volatility.

```mermaid
graph TD
    subgraph "Technical Indicators Categories"
        Trend["Trend Indicators"]
        Momentum["Momentum Indicators"]
        Volatility["Volatility Indicators"]
        Volume["Volume Indicators"]
    end
    
    Trend --> MACD["MACD()"]
    Trend --> BBI["BBI()"]
    Trend --> DMA["DMA()"]
    
    Momentum --> RSI["RSI()"]
    Momentum --> KDJ["KDJ()"]
    Momentum --> ROC["ROC()"]
    Momentum --> MTM["MTM()"]
    
    Volatility --> BOLL["BOLL()"]
    Volatility --> ATR["ATR()"]
    
    Volume --> VR["VR()"]
    Volume --> EMV["EMV()"]
    
    MACD --> MACDDesc["Moving Average Convergence Divergence"]
    BOLL --> BOLLDesc["Bollinger Bands"]
    RSI --> RSIDesc["Relative Strength Index"]
    KDJ --> KDJDesc["Stochastic Oscillator"]
```

Sources: [MyTT.py:86-183]()

#### Common Technical Indicators

| Indicator | Function | Parameters | Description |
|-----------|----------|------------|-------------|
| MACD | `MACD(CLOSE, SHORT, LONG, M)` | SHORT=12, LONG=26, M=9 | Moving Average Convergence Divergence |
| Bollinger Bands | `BOLL(CLOSE, N, P)` | N=20, P=2 | Price volatility bands |
| RSI | `RSI(CLOSE, N)` | N=24 | Relative Strength Index |
| KDJ | `KDJ(CLOSE, HIGH, LOW, N, M1, M2)` | N=9, M1=3, M2=3 | Stochastic oscillator |
| DMI | `DMI(CLOSE, HIGH, LOW, M1, M2)` | M1=14, M2=6 | Directional Movement Index |
| CCI | `CCI(CLOSE, HIGH, LOW, N)` | N=14 | Commodity Channel Index |
| BIAS | `BIAS(CLOSE, L1, L2, L3)` | L1=6, L2=12, L3=24 | Bias ratio/deviation |

Sources: [MyTT.py:87-183]()

## Integration with Ashare

The MyTT library is designed to work seamlessly with data retrieved through the Ashare module. The typical workflow involves:

1. Retrieving price data using Ashare's `get_price()` function
2. Extracting price series (OPEN, HIGH, LOW, CLOSE) from the DataFrame
3. Applying MyTT technical indicators to these series
4. Analyzing or visualizing the results

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Ashare as "Ashare Module"
    participant MyTT as "MyTT Module"
    participant Visual as "Visualization (matplotlib)"
    
    App->>Ashare: Call get_price()
    Ashare-->>App: Return DataFrame with price data
    App->>App: Extract OHLC series
    App->>MyTT: Calculate technical indicators
    MyTT-->>App: Return indicator values
    App->>Visual: Plot price and indicators
    Visual-->>App: Display chart
```

Sources: [Demo2.py:2-3](), [Demo2.py:8-17]()

## Usage Example

The following example illustrates how to use MyTT with Ashare to calculate and visualize Bollinger Bands for the Shanghai Composite Index:

1. Import required modules:
```python
from Ashare import *
from MyTT import *
```

2. Retrieve stock data using Ashare:
```python
df = get_price('000001.XSHG', frequency='1d', count=120)
```

3. Extract price series:
```python
CLOSE = df.close.values
OPEN = df.open.values
HIGH = df.high.values
LOW = df.low.values
```

4. Calculate technical indicators using MyTT:
```python
MA5 = MA(CLOSE, 5)                # 5-day moving average
MA10 = MA(CLOSE, 10)              # 10-day moving average
up, mid, lower = BOLL(CLOSE)      # Bollinger Bands
```

5. Visualize results (using matplotlib):
```python
import matplotlib.pyplot as plt
plt.figure(figsize=(15, 8))
plt.plot(CLOSE, label='SHZS')
plt.plot(up, label='UP')
plt.plot(mid, label='MID')
plt.plot(lower, label='LOW')
plt.legend()
plt.grid()
plt.show()
```

Sources: [Demo2.py:2-27]()

## Implementation Details

The MyTT library provides a clean implementation of technical indicators that mirrors the syntax used in popular Chinese trading platforms like TongDaXin and TongHuaShun. This familiar syntax makes it easier for traders transitioning from these platforms to Python-based analysis.

Key implementation principles:

1. **Vectorized operations**: Leverages NumPy and pandas for efficient calculations on entire price series
2. **Consistent parameter interfaces**: Similar parameter order and naming across indicators
3. **Default parameters**: Sensible defaults for common indicators based on standard practice
4. **Precision control**: Rounding function `RD()` to maintain consistent decimal precision

Sources: [MyTT.py:1-4](), [MyTT.py:185-185]()

## Performance Considerations

Some technical indicators require a minimum amount of historical data to produce accurate results:

| Function | Minimum Recommended Data Points |
|----------|--------------------------------|
| EMA | 4 × N periods (e.g., 48 data points for EMA(12)) |
| SMA | 120 periods for optimal precision |

The library documentation notes that at least 120 periods of data are recommended for accurate calculations of exponential averages. When working with indicators that use these functions (like MACD), ensure you retrieve sufficient historical data.

Sources: [MyTT.py:38-44]()

## See Also

- [Ashare Library](#2) - For details on retrieving stock market data
- [Technical Indicators](#3.3) - For in-depth documentation of individual indicators
- [Technical Analysis and Visualization (Demo2)](#4.2) - For practical examples of using MyTT

---

