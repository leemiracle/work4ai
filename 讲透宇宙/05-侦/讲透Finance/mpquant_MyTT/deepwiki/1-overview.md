<!-- source: DeepWiki mcp.deepwiki.com · repo mpquant/MyTT · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)
- [README.md](README.md)

</details>



## Purpose and Scope

MyTT (My麦语言 T通达信 T同花顺) is a lightweight Python library that implements technical indicators and formulas commonly used in Chinese trading platforms such as TongDaXin (通达信) and TongHuaShun (同花顺). The library provides precise implementations of stock market technical indicators like MACD, RSI, BOLL, KDJ, and many others, enabling quantitative analysis for stocks, digital currencies, and other financial instruments.

This compact toolkit contains just over 250 lines of core code but implements dozens of technical indicators, using numpy and pandas for efficient computation. MyTT is designed to be compatible with the indicator syntax used in Chinese trading platforms, allowing for seamless porting of trading strategies.

For installation and setup instructions, see [Installation and Setup](#1.1). For a quick introduction with examples, see [Quick Start Guide](#1.2).

Sources: [README.md:1-23](), [MyTT.py:1-4]()

## System Architecture

MyTT follows a simple, layered architecture that enables both efficiency and extensibility.

### Core Components

```mermaid
graph TD
    subgraph "Core Library Components"
        MyTT["MyTT.py<br>Core Indicator Library"]
        MyTTplus["MyTT_plus.py<br>Advanced Functions"]
        MyTTpy2["MyTT_python2.py<br>Python 2 Compatibility"]
    end
    
    subgraph "Dependencies"
        numpy["numpy<br>Array Operations"]
        pandas["pandas<br>Data Structures"]
    end

    MyTT -->|"Core functionality"| MyTTplus
    MyTT -.->|"Compatibility version"| MyTTpy2
    MyTT -->|"Uses"| numpy
    MyTT -->|"Uses"| pandas
```

The system consists of three main components:

1. **MyTT.py** - The core library file containing all essential technical indicators and utility functions
2. **MyTT_plus.py** - Advanced version with more complex functions and experimental features
3. **MyTT_python2.py** - Compatibility version for Python 2 environments

MyTT relies primarily on numpy and pandas for efficient vector operations, which enables high performance without the need for compilation-based libraries like TA-Lib.

Sources: [README.md:6-23](), [MyTT.py:1-4]()

## Function Hierarchy

The library employs a three-level hierarchical design that promotes code reuse and clear organization.

```mermaid
graph TD
    subgraph "Level 0: Core Utility Functions"
        L0A["Basic Math<br>RD, ABS, LN, etc."]
        L0B["Series Operations<br>REF, DIFF, SUM, etc."]
        L0C["Moving Averages<br>MA, EMA, SMA, WMA"]
        L0D["Min/Max<br>HHV, LLV, MAX, MIN"]
        L0E["Statistics<br>STD, AVEDEV, SLOPE"]
    end
    
    subgraph "Level 1: Application Functions"
        L1A["Condition Testing<br>COUNT, EVERY, EXIST"]
        L1B["Period Analysis<br>BARSLAST, BARSLASTCOUNT"]
        L1C["Crossover Detection<br>CROSS, LONGCROSS"]
        L1D["Range Analysis<br>TOPRANGE, LOWRANGE"]
    end
    
    subgraph "Level 2: Technical Indicators"
        L2A["Trend Indicators<br>MACD, TRIX, BIAS"]
        L2B["Oscillators<br>RSI, KDJ, CCI"]
        L2C["Volatility<br>BOLL, ATR, KTN"]
        L2D["Volume<br>OBV, MFI, VR"]
    end
    
    L0A & L0B & L0C & L0D & L0E --> L1A & L1B & L1C & L1D
    L1A & L1B & L1C & L1D --> L2A & L2B & L2C & L2D
```

### Level 0: Core Utility Functions

The foundation of MyTT consists of basic mathematical and time series operations that work on numpy arrays. These functions handle essential operations like calculating moving averages, standard deviations, and reference values.

Examples:
- `MA(S, N)` - Simple Moving Average
- `EMA(S, N)` - Exponential Moving Average
- `REF(S, N)` - Reference value N periods ago
- `STD(S, N)` - Standard Deviation

For a complete reference of these functions, see [Level 0: Core Utility Functions](#2.1).

Sources: [MyTT.py:21-89]()

### Level 1: Application Functions

Built on top of Level 0 functions, these mid-level functions implement more complex operations commonly used in technical analysis, such as crossover detection and condition testing.

Examples:
- `CROSS(S1, S2)` - Detects when S1 crosses above S2
- `COUNT(S, N)` - Counts how many periods a condition is true in the last N periods
- `EVERY(S, N)` - Tests if a condition is true for all of the last N periods

For a complete reference of these functions, see [Level 1: Application Functions](#2.2).

Sources: [MyTT.py:93-141]()

### Level 2: Technical Indicators

The highest level consists of complete technical indicators built using Level 0 and Level 1 functions. These are the main functions that end users will typically interact with.

Examples:
- `MACD(CLOSE, SHORT, LONG, M)` - Moving Average Convergence Divergence
- `KDJ(CLOSE, HIGH, LOW, N, M1, M2)` - Stochastic Oscillator
- `BOLL(CLOSE, N, P)` - Bollinger Bands

For a complete reference of these indicators, see [Level 2: Technical Indicators](#2.3).

Sources: [MyTT.py:143-281]()

## Data Flow

This diagram illustrates how data typically flows through the MyTT system:

```mermaid
flowchart LR
    subgraph "Input"
        OHLCV["OHLCV Arrays<br>OPEN, HIGH, LOW, CLOSE, VOL"]
    end
    
    subgraph "Processing"
        L0["Level 0<br>Core Functions"]
        L1["Level 1<br>Application Functions"]
        L2["Level 2<br>Technical Indicators"]
    end
    
    subgraph "Output"
        IND["Indicator Values<br>As NumPy arrays"]
        SIGNALS["Trading Signals<br>Boolean arrays"]
    end
    
    OHLCV -->|"Input data"| L0
    L0 -->|"Processed series"| L1
    L0 -->|"Direct use"| L2
    L1 -->|"Higher-level functions"| L2
    L2 -->|"Final calculations"| IND
    L2 -->|"Condition testing"| SIGNALS
```

A typical workflow involves:
1. Extracting OHLCV (Open, High, Low, Close, Volume) data as numpy arrays
2. Passing this data to technical indicator functions
3. Receiving indicator values as numpy arrays
4. Using these arrays for trading decisions or visualization

Sources: [README.md:47-60](), [MyTT.py:143-281]()

## Key Features

MyTT offers several distinctive features that set it apart from other technical analysis libraries:

1. **Lightweight Design**: The entire core library is contained in a single file with approximately 250 lines of code.

2. **No External Dependencies**: Unlike many technical analysis libraries, MyTT doesn't require TA-Lib or other compiled dependencies, relying only on numpy and pandas.

3. **Compatible Syntax**: Functions are designed to be syntactically compatible with Chinese trading platforms like TongDaXin and TongHuaShun.

4. **Vectorized Implementation**: All functions operate on numpy arrays, ensuring high performance without explicit loops.

5. **Multi-Period Input/Output**: Similar to TA-Lib, functions accept and return time series data, making it easy to visualize trends.

6. **Precision**: Indicator calculations match those of commercial platforms like TongDaXin, TongHuaShun, and Xueqiu to within 0.01.

Sources: [README.md:6-19]()

## Example Implementation of a Technical Indicator

This diagram illustrates how the MACD indicator is implemented using the hierarchical design:

```mermaid
graph TD
    subgraph "Input"
        CLOSE["CLOSE price array"]
    end
    
    subgraph "Level 0 Functions"
        EMA_SHORT["EMA(CLOSE, SHORT)"]
        EMA_LONG["EMA(CLOSE, LONG)"]
        EMA_DIF["EMA(DIF, M)"]
    end
    
    subgraph "Calculation"
        DIF["DIF = EMA_SHORT - EMA_LONG"]
        DEA["DEA = EMA_DIF"]
        MACD["MACD = (DIF - DEA) * 2"]
    end
    
    subgraph "Output"
        RESULT["Return DIF, DEA, MACD"]
    end
    
    CLOSE --> EMA_SHORT
    CLOSE --> EMA_LONG
    EMA_SHORT --> DIF
    EMA_LONG --> DIF
    DIF --> EMA_DIF
    EMA_DIF --> DEA
    DIF --> MACD
    DEA --> MACD
    DIF --> RESULT
    DEA --> RESULT
    MACD --> RESULT
```

The code implementation is remarkably concise:

```python
def MACD(CLOSE, SHORT=12, LONG=26, M=9):
    DIF = EMA(CLOSE, SHORT) - EMA(CLOSE, LONG)
    DEA = EMA(DIF, M)
    MACD = (DIF - DEA) * 2
    return RD(DIF), RD(DEA), RD(MACD)
```

This demonstrates how the layered architecture enables complex indicators to be expressed in just a few lines of code.

Sources: [MyTT.py:144-147]()

## Usage Example

Here's a basic example showing how to use MyTT with cryptocurrency data:

```python
# Import libraries
from MyTT import *
from hb_hq_api import *  # A crypto market data API

# Get price data
df = get_price('btc.usdt', count=120, frequency='1d')

# Extract necessary arrays
CLOSE = df.close.values
OPEN = df.open.values
HIGH = df.high.values
LOW = df.low.values

# Calculate indicators
MA5 = MA(CLOSE, 5)      # 5-day moving average
MA10 = MA(CLOSE, 10)     # 10-day moving average

# Check for crossover (potential buy signal)
crossover = CROSS(MA5, MA10)

# Get MACD indicator values
dif, dea, macd = MACD(CLOSE)

# Check if price has been above 10-day MA for last 5 days
strong_trend = EVERY(CLOSE > MA10, 5)
```

Sources: [README.md:28-61]()

## Summary

MyTT provides a compact yet powerful toolkit for technical analysis, especially suited for those familiar with Chinese trading platforms. Its efficient implementation and hierarchical design make it both easy to use and to extend with custom indicators.

For more detailed information about the library's architecture, see [Core Library Architecture](#2). For a comprehensive reference of all technical indicators, see [Technical Indicators Reference](#3).

---

