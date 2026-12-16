<!-- source: DeepWiki mcp.deepwiki.com · repo mpquant/MyTT · page 2 Core Library Architecture · fetched 2026-11-12 -->

# Core Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)
- [README.md](README.md)

</details>



The MyTT library is designed as a lightweight, high-performance implementation of technical analysis indicators compatible with Chinese trading platforms like TongDaXin (通达信) and TongHuaShun (同花顺). This page explains the overall architecture, including the three-level function hierarchy that enables efficient calculation of technical indicators with minimal code.

For installation instructions and basic usage, see [Installation and Setup](#1.1). For specific technical indicator implementations, refer to [Technical Indicators Reference](#3).

## Design Philosophy

MyTT follows several key design principles:

1. **Minimalist Implementation**: The entire core library is contained in a single file with approximately 280 lines of code.
2. **Performance-Oriented**: Leverages NumPy and Pandas for vectorized operations, avoiding loops wherever possible.
3. **Compatibility Focus**: Maintains formula compatibility with Chinese trading platforms.
4. **Hierarchical Design**: Functions are organized in three levels, allowing for code reuse and maintainability.

Sources: [MyTT.py:1-16](), [README.md:6-20]()

## Three-Level Function Hierarchy

The library is organized into a three-level hierarchy where each level builds upon functions from lower levels:

```mermaid
flowchart TD
    subgraph "Level 0: Core Utility Functions"
        L0["Basic Math & Series<br>Operations"]
    end
    
    subgraph "Level 1: Application Functions"
        L1["Pattern Detection &<br>Condition Testing"]
    end
    
    subgraph "Level 2: Technical Indicators"
        L2["Market Technical<br>Indicators"]
    end
    
    L0 --> L1
    L1 --> L2
    L0 --> L2
```

Sources: [MyTT.py:21-23](), [MyTT.py:93-94](), [MyTT.py:143-144]()

## Level 0: Core Utility Functions

Level 0 contains fundamental mathematical and series operations. These serve as building blocks for higher-level functions.

### Mathematical Operations

Basic functions that operate on numeric series:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `RD(N, D=3)` | Round to D decimal places | Numpy rounding |
| `ABS(S)` | Absolute value | Numpy absolute value |
| `MAX(S1, S2)` | Element-wise maximum | Numpy maximum |
| `MIN(S1, S2)` | Element-wise minimum | Numpy minimum |
| `LN(S)`, `POW(S, N)`, `SQRT(S)` | Mathematical transformations | Numpy logarithm, power, square root |
| `SIN(S)`, `COS(S)`, `TAN(S)` | Trigonometric functions | Numpy sine, cosine, tangent |

### Series Manipulation

Functions for manipulating time series data:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `REF(S, N=1)` | Shift series N periods | Pandas shift |
| `DIFF(S, N=1)` | Difference between values | Pandas diff |
| `SUM(S, N)` | Rolling sum over N periods | Pandas rolling sum |
| `CONST(S)` | Create constant series | Numpy full |

### Statistical Functions

Functions for statistical analysis:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `STD(S, N)` | Standard deviation | Pandas rolling std |
| `AVEDEV(S, N)` | Average absolute deviation | Pandas rolling apply |
| `SLOPE(S, N)` | Linear regression slope | Pandas rolling apply with polyfit |
| `FORCAST(S, N)` | Linear regression forecast | Pandas rolling apply with polyval |

### Moving Averages

Various types of moving averages:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `MA(S, N)` | Simple Moving Average | Pandas rolling mean |
| `EMA(S, N)` | Exponential Moving Average | Pandas ewm mean |
| `SMA(S, N, M=1)` | Smoothed Moving Average (Chinese style) | Pandas ewm with custom alpha |
| `WMA(S, N)` | Weighted Moving Average | Pandas rolling apply with weighted sum |
| `DMA(S, A)` | Dynamic Moving Average | Custom implementation with alpha parameter |

### Min/Max Operations

Functions for finding maximum and minimum values:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `HHV(S, N)` | Highest value in N periods | Pandas rolling max |
| `LLV(S, N)` | Lowest value in N periods | Pandas rolling min |
| `HHVBARS(S, N)` | Periods since highest value | Pandas rolling apply with argmax |
| `LLVBARS(S, N)` | Periods since lowest value | Pandas rolling apply with argmin |

Sources: [MyTT.py:21-91]()

```mermaid
classDiagram
    class "Core Utility Functions" {
        Mathematical Functions
        Series Manipulation
        Statistical Functions
        Moving Averages
        Min/Max Operations
    }
    
    class "Mathematical Functions" {
        +RD(N, D)
        +ABS(S)
        +LN(S)
        +POW(S, N)
        +SQRT(S)
        +SIN(S)
        +COS(S)
        +TAN(S)
        +MAX(S1, S2)
        +MIN(S1, S2)
        +IF(S, A, B)
    }
    
    class "Series Manipulation" {
        +REF(S, N)
        +DIFF(S, N)
        +SUM(S, N)
        +CONST(S)
    }
    
    class "Statistical Functions" {
        +STD(S, N)
        +AVEDEV(S, N)
        +SLOPE(S, N)
        +FORCAST(S, N)
    }
    
    class "Moving Averages" {
        +MA(S, N)
        +EMA(S, N)
        +SMA(S, N, M)
        +WMA(S, N)
        +DMA(S, A)
    }
    
    class "Min/Max Operations" {
        +HHV(S, N)
        +LLV(S, N)
        +HHVBARS(S, N)
        +LLVBARS(S, N)
    }
    
    "Core Utility Functions" --> "Mathematical Functions"
    "Core Utility Functions" --> "Series Manipulation"
    "Core Utility Functions" --> "Statistical Functions"
    "Core Utility Functions" --> "Moving Averages"
    "Core Utility Functions" --> "Min/Max Operations"
```

## Level 1: Application Functions

Level 1 functions build upon Level 0 functions to detect patterns, test conditions, and analyze market behaviors. These are the intermediate functions that bridge basic operations to technical indicators.

### Condition Testing

Functions for testing various conditions over time:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `COUNT(S, N)` | Count periods where condition is true | Uses `SUM` |
| `EVERY(S, N)` | Test if condition is true for all N periods | Uses `SUM` and `IF` |
| `EXIST(S, N)` | Test if condition is true for any period in N | Uses `SUM` and `IF` |
| `FILTER(S, N)` | Filter signal for N periods after condition | Custom implementation |

### Period Analysis

Functions for analyzing periods between conditions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `BARSLAST(S)` | Periods since condition was last true | Custom implementation |
| `BARSLASTCOUNT(S)` | Count consecutive periods condition is true | Custom implementation |
| `BARSSINCEN(S, N)` | Periods since first true condition in N periods | Pandas rolling apply |
| `LAST(S, A, B)` | Test if condition was true from A periods ago to B periods ago | Pandas rolling apply |

### Crossover Detection

Functions for detecting when series cross each other:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `CROSS(S1, S2)` | Detect when S1 crosses above S2 | Custom implementation |
| `LONGCROSS(S1, S2, N)` | Detect when S1 crosses above S2 after being below for N periods | Uses `LAST` |

### Range Functions

Functions for analyzing price ranges:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `TOPRANGE(S)` | How many periods since price was higher | Custom implementation |
| `LOWRANGE(S)` | How many periods since price was lower | Custom implementation |
| `BETWEEN(S, A, B)` | Test if S is between A and B | Custom implementation |
| `VALUEWHEN(S, X)` | Get value of X when condition S was last true | Pandas ffill |

Sources: [MyTT.py:93-140]()

```mermaid
flowchart TD
    subgraph "Level 1: Application Functions"
        direction TB
        
        subgraph "Condition Testing"
            direction LR
            COUNT["COUNT(S, N)"]
            EVERY["EVERY(S, N)"]
            EXIST["EXIST(S, N)"]
            FILTER["FILTER(S, N)"]
        end
        
        subgraph "Period Analysis"
            direction LR
            BARSLAST["BARSLAST(S)"]
            BARSLASTCOUNT["BARSLASTCOUNT(S)"]
            BARSSINCEN["BARSSINCEN(S, N)"]
            LAST["LAST(S, A, B)"]
        end
        
        subgraph "Crossover Detection"
            direction LR
            CROSS["CROSS(S1, S2)"]
            LONGCROSS["LONGCROSS(S1, S2, N)"]
        end
        
        subgraph "Range Functions"
            direction LR
            TOPRANGE["TOPRANGE(S)"]
            LOWRANGE["LOWRANGE(S)"]
            BETWEEN["BETWEEN(S, A, B)"]
            VALUEWHEN["VALUEWHEN(S, X)"]
        end
    end
```

## Level 2: Technical Indicators

Level 2 functions implement common technical indicators used in stock and cryptocurrency market analysis. These indicators combine Level 0 and Level 1 functions to create complex analytical tools.

### Trend Indicators

| Indicator | Purpose | Key Components |
|-----------|---------|----------------|
| `MACD` | Moving Average Convergence Divergence | Uses `EMA` |
| `BIAS` | Price deviation from moving average | Uses `MA` |
| `BOLL` | Bollinger Bands | Uses `MA` and `STD` |
| `TRIX` | Triple Exponential Average | Uses `EMA` |
| `DMI` | Directional Movement Index | Uses `SUM` and `IF` |
| `MTM` | Momentum | Uses `REF` |
| `ROC` | Rate of Change | Uses `REF` |
| `EXPMA` | Exponential Moving Average | Uses `EMA` |

### Oscillators

| Indicator | Purpose | Key Components |
|-----------|---------|----------------|
| `RSI` | Relative Strength Index | Uses `SMA`, `MAX`, `ABS` |
| `KDJ` | Stochastic Oscillator | Uses `EMA`, `HHV`, `LLV` |
| `CCI` | Commodity Channel Index | Uses `MA`, `AVEDEV` |
| `WR` | Williams %R | Uses `HHV`, `LLV` |
| `PSY` | Psychological Line | Uses `COUNT` |
| `MFI` | Money Flow Index | Uses `SUM`, `IF` |
| `VR` | Volume Ratio | Uses `SUM`, `IF` |
| `CR` | Price Momentum | Uses `SUM`, `MAX` |

### Volatility Indicators

| Indicator | Purpose | Key Components |
|-----------|---------|----------------|
| `ATR` | Average True Range | Uses `MAX`, `ABS`, `MA` |
| `BOLL` | Bollinger Bands | Uses `MA`, `STD` |
| `KTN` | Keltner Channel | Uses `EMA`, `ATR` |
| `TAQ` | Turtle Channel (Tang Anqi) | Uses `HHV`, `LLV` |
| `XSII` | Xue Si Channel II | Uses `MA`, `ABS`, `DMA` |

### Volume Indicators

| Indicator | Purpose | Key Components |
|-----------|---------|----------------|
| `OBV` | On-Balance Volume | Uses `SUM`, `IF` |
| `MFI` | Money Flow Index | Uses `SUM`, `IF` |
| `VR` | Volume Ratio | Uses `SUM`, `IF` |

Sources: [MyTT.py:143-281]()

```mermaid
flowchart TD
    subgraph "Level 2: Technical Indicators"
        direction TB
        
        subgraph "Trend Indicators"
            MACD["MACD(CLOSE, SHORT, LONG, M)"]
            BIAS["BIAS(CLOSE, L1, L2, L3)"]
            BOLL1["BOLL(CLOSE, N, P)"]
            TRIX["TRIX(CLOSE, M1, M2)"]
            DMI["DMI(CLOSE, HIGH, LOW, M1, M2)"]
            MTM["MTM(CLOSE, N, M)"]
            ROC["ROC(CLOSE, N, M)"]
            EXPMA["EXPMA(CLOSE, N1, N2)"]
        end
        
        subgraph "Oscillators"
            RSI["RSI(CLOSE, N)"]
            KDJ["KDJ(CLOSE, HIGH, LOW, N, M1, M2)"]
            CCI["CCI(CLOSE, HIGH, LOW, N)"]
            WR["WR(CLOSE, HIGH, LOW, N, N1)"]
            PSY["PSY(CLOSE, N, M)"]
            MFI["MFI(CLOSE, HIGH, LOW, VOL, N)"]
            VR["VR(CLOSE, VOL, M1)"]
            CR["CR(CLOSE, HIGH, LOW, N)"]
        end
        
        subgraph "Volatility Indicators"
            ATR["ATR(CLOSE, HIGH, LOW, N)"]
            BOLL2["BOLL(CLOSE, N, P)"]
            KTN["KTN(CLOSE, HIGH, LOW, N, M)"]
            TAQ["TAQ(HIGH, LOW, N)"]
            XSII["XSII(CLOSE, HIGH, LOW, N, M)"]
        end
        
        subgraph "Volume Indicators"
            OBV["OBV(CLOSE, VOL)"]
            MFI2["MFI(CLOSE, HIGH, LOW, VOL, N)"]
            VR2["VR(CLOSE, VOL, M1)"]
        end
    end
```

## Data Flow In The System

The data flow in MyTT follows a clear pattern from input data to calculated indicators. This design ensures efficient computation and minimizes redundancy.

```mermaid
flowchart LR
    subgraph "Input Data"
        OHLCV["OHLC + Volume Data"]
    end
    
    subgraph "Level 0 Processing"
        Math["Mathematical Functions"]
        Series["Series Operations"]
        MovAvg["Moving Averages"]
        MinMax["Min/Max Operations"]
        Stats["Statistical Functions"]
    end
    
    subgraph "Level 1 Processing"
        CondTest["Condition Testing"]
        PeriodAnalysis["Period Analysis"]
        CrossDet["Crossover Detection"]
        RangeFuncs["Range Functions"]
    end
    
    subgraph "Level 2 Processing"
        Trend["Trend Indicators"]
        Osc["Oscillators"]
        Vol["Volatility Indicators"]
        VolInd["Volume Indicators"]
    end
    
    subgraph "Output"
        TradingSignals["Trading Signals"]
        VisualizationData["Visualization Data"]
    end
    
    OHLCV --> Math & Series & MovAvg & MinMax & Stats
    Math & Series & MovAvg & MinMax & Stats --> CondTest & PeriodAnalysis & CrossDet & RangeFuncs
    Math & Series & MovAvg & MinMax & Stats --> Trend & Osc & Vol & VolInd
    CondTest & PeriodAnalysis & CrossDet & RangeFuncs --> Trend & Osc & Vol & VolInd
    Trend & Osc & Vol & VolInd --> TradingSignals & VisualizationData
```

Sources: [MyTT.py:1-284](), [README.md:47-60]()

## Code Example: MACD Implementation

Understanding how the three-level architecture works in practice is best illustrated with a specific example. The MACD (Moving Average Convergence Divergence) indicator demonstrates how all three levels work together:

```mermaid
flowchart TB
    subgraph "MACD Implementation"
        direction TB
        
        subgraph "Level 0 Functions Used"
            EMA1["EMA(CLOSE, SHORT)"]
            EMA2["EMA(CLOSE, LONG)"]
            EMA3["EMA(DIF, M)"]
            RD1["RD(DIF)"]
            RD2["RD(DEA)"]
            RD3["RD(MACD)"]
        end
        
        subgraph "MACD Calculation"
            D1["DIF = EMA(CLOSE, SHORT) - EMA(CLOSE, LONG)"]
            D2["DEA = EMA(DIF, M)"]
            D3["MACD = (DIF - DEA) * 2"]
        end
        
        subgraph "Output Values"
            O1["DIF Value"]
            O2["DEA Value"]
            O3["MACD Histogram"]
        end
        
        EMA1 & EMA2 --> D1
        D1 --> EMA3 --> D2
        D1 & D2 --> D3
        D1 --> RD1 --> O1
        D2 --> RD2 --> O2
        D3 --> RD3 --> O3
    end
```

Sources: [MyTT.py:144-147](), [README.md:181-185]()

## Extensibility and Customization

The three-level architecture makes MyTT highly extensible. New technical indicators can be added by combining existing Level 0 and Level 1 functions, often requiring only a few lines of code.

For example, a new oscillator indicator could be implemented by:
1. Using Level 0 functions to manipulate price data
2. Applying Level 1 functions to detect patterns or conditions
3. Combining these results to form the new indicator

Advanced users can enhance MyTT with custom indicators by following the established pattern in the [Level 2 section of MyTT.py](MyTT.py:143-281).

Sources: [MyTT.py:284](), [README.md:283-301]()

## Compatibility Considerations

MyTT provides special compatibility features:

1. **Syntax Compatibility**: Formulas from TongDaXin and TongHuaShun can be used with minor adjustments.
2. **Python 2 Support**: A special version (MyTT_python2.py) is available for legacy Python environments.
3. **Advanced Functions**: Complex cases are handled in MyTT_plus.py for advanced applications.

The library handles syntax differences between trading platforms and Python:
- Assignment uses `=` instead of `:=`
- Logical AND uses `&` instead of `AND`
- Logical OR uses `|` instead of `OR`

Sources: [MyTT.py:2-3](), [README.md:307-319]()

## Integration With External Systems

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant DataAPI as "Data API (e.g., hb_hq_api)"
    participant MyTT as "MyTT Library"
    participant Visualizer as "Visualization Tool"
    
    Client->>DataAPI: Request OHLCV data
    DataAPI-->>Client: Return DataFrame
    Client->>Client: Extract series (CLOSE, OPEN, HIGH, LOW, VOL)
    Client->>MyTT: Call indicator functions
    MyTT-->>Client: Return indicator values
    Client->>Visualizer: Send data for visualization
    Visualizer-->>Client: Display charts
```

Sources: [README.md:28-58]()

## Performance Considerations

The library achieves high performance through:

1. **Vectorized Operations**: Using NumPy and Pandas instead of loops
2. **Minimized Dependencies**: Only requiring NumPy and Pandas
3. **Efficient Algorithms**: Implementing indicators with optimal computational approaches

For most indicators, the library recommends using at least 120 periods of data for accurate results, especially with EMA and SMA calculations.

Sources: [MyTT.py:66-70](), [README.md:15-17]()

---

