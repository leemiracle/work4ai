# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides detailed instructions for installing and configuring the MyTT (My麦语言 T通达信 T同花顺) library in your Python environment. MyTT is a lightweight technical indicator library designed for quantitative trading with particular focus on compatibility with Chinese trading platforms.

For a general overview of the MyTT library and its purpose, see [Overview](#1). For practical usage examples after installation, refer to the [Quick Start Guide](#1.2).

## Installation Prerequisites

Before installing MyTT, ensure you have the following prerequisites:

- Python (compatible with both Python 2 and 3, though Python 3 is recommended)
- Pandas library (primary dependency for data handling)
- NumPy library (used for numerical operations)

```mermaid
flowchart TD
    subgraph "Prerequisites"
        python["Python Environment"]
        pandas["pandas Library"]
        numpy["NumPy Library"]
    end
    
    python --> install["Install MyTT"]
    pandas --> install
    numpy --> install
```

Sources: [README.md:347-348]()

## Installation Methods

MyTT provides two simple installation methods:

### Method 1: Direct File Copy (Recommended for Customization)

This method involves downloading the MyTT.py file directly and placing it in your project directory. This approach gives you the freedom to modify the code as needed.

1. Download the MyTT.py file from the GitHub repository
2. Place it in your project directory
3. Import the library in your code with `from MyTT import *`

### Method 2: Standard pip Installation

For a traditional Python package installation:

```
pip install MyTT
```

After installation, import the library in your code with `from MyTT import *`

```mermaid
flowchart LR
    subgraph "Installation Options"
        direct["Direct File Copy
        - Full customization
        - Single file solution
        - No setup required"]
        
        pip["pip Installation
        - Standard method
        - Easier updates
        - Package management"]
    end
    
    user["User"] --> choice["Choose Installation Method"]
    choice --> direct
    choice --> pip
    
    direct --> usage["Import and Use
    from MyTT import *"]
    pip --> usage
```

Sources: [README.md:62-71]()

## Selecting the Right Version

MyTT offers three versions to accommodate different needs:

1. **Standard Version (MyTT.py)** - Core functionality for most use cases
2. **Advanced Version (MyTT_plus.py)** - Enhanced features and experimental functions
3. **Python 2 Compatibility Version (MyTT_python2.py)** - For legacy Python 2 environments

Choose the appropriate version based on your requirements:

| Version | File | Use Case | Features |
|---------|------|----------|----------|
| Standard | MyTT.py | Most common scenarios | Core indicators, compact implementation |
| Advanced | MyTT_plus.py | Advanced trading strategies | Additional functions, experimental features |
| Python 2 | MyTT_python2.py | Legacy environments | Compatibility with older Python versions |

Sources: [README.md:21-23]()

## Basic Setup and Configuration

After installation, setting up MyTT in your project involves these steps:

### 1. Import the Library

```python
from MyTT import *  # Import all functions from MyTT
```

### 2. Prepare Your Data

MyTT works with price series data, typically from:
- Stock market APIs
- Cryptocurrency exchanges
- CSV files or other data sources

The data should include OHLCV (Open, High, Low, Close, Volume) information:

```mermaid
flowchart TD
    subgraph "Data Flow Setup"
        data["Market Data
        - Stock prices
        - Cryptocurrency prices
        - Historical OHLCV data"]
        
        preprocess["Data Preprocessing
        - Convert to pandas DataFrame
        - Extract OHLCV arrays"]
        
        mytt["MyTT Processing
        - Apply technical indicators
        - Generate trading signals"]
    end
    
    data --> preprocess
    preprocess --> mytt
    
    subgraph "Code Implementation"
        import["from MyTT import *"]
        extract["CLOSE = df.close.values
        OPEN = df.open.values
        HIGH = df.high.values
        LOW = df.low.values"]
        apply["MA5 = MA(CLOSE, 5)
        MACD_DIF, MACD_DEA, MACD_HIST = MACD(CLOSE)"]
    end
    
    import --> extract
    extract --> apply
```

Sources: [README.md:30-51]()

## Verification

To verify your installation is working correctly, run this simple test:

```python
from MyTT import *
import numpy as np

# Create a simple test series
test_series = np.random.randint(1, 100, [10])  # 10 random numbers between 1-99

# Calculate a 5-period moving average
result = MA(test_series, 5)

# Print the result
print(result)
```

If successful, you should see a numpy array containing the 5-period moving average of your test series.

Sources: [README.md:67-71]()

## System Integration

MyTT is designed to integrate with various data sources and analysis workflows:

```mermaid
flowchart LR
    subgraph "External Data Sources"
        stocks["Stock Market Data"]
        crypto["Cryptocurrency Data"]
        csv["CSV/File Data"]
    end
    
    subgraph "MyTT System"
        mytt_core["MyTT Core Library"]
        mytt_plus["MyTT Plus (Advanced)"]
        mytt_py2["MyTT Python2 (Legacy)"]
    end
    
    subgraph "Applications"
        analysis["Technical Analysis"]
        trading["Trading Signals"]
        backtest["Backtesting"]
        viz["Visualization"]
    end
    
    stocks --> pandas["pandas DataFrame"]
    crypto --> pandas
    csv --> pandas
    
    pandas --> mytt_core
    pandas --> mytt_plus
    pandas --> mytt_py2
    
    mytt_core --> analysis
    mytt_core --> trading
    mytt_core --> backtest
    mytt_core --> viz
    
    mytt_plus -.-> analysis
    mytt_py2 -.-> analysis
```

Sources: [README.md:6-23](), [README.md:322-342]()

## Dependency Management

MyTT has minimal dependencies, making it easy to integrate into existing projects:

| Dependency | Purpose | Importance |
|------------|---------|------------|
| pandas | Data handling and manipulation | Required |
| numpy | Numerical operations | Required (usually installed with pandas) |
| matplotlib | Visualization (optional) | Only needed for plotting indicators |

Unlike many technical analysis libraries, MyTT does not require the ta-lib C library, which can be difficult to install.

Sources: [README.md:11](), [README.md:347-348]()

## Common Installation Issues

### Problem: ImportError when importing MyTT

**Solution**: Ensure the MyTT.py file is in your current working directory or in a directory listed in your Python path.

### Problem: Missing dependencies

**Solution**: Install the required dependencies:
```
pip install pandas numpy
```

### Problem: Version compatibility issues

**Solution**: If using Python 2, make sure to use the MyTT_python2.py version instead of the standard library.

## Next Steps

After successfully installing MyTT, refer to the [Quick Start Guide](#1.2) for practical examples of how to use the library for technical analysis and trading signal generation.

For more advanced usage, explore the technical indicators reference [Technical Indicators Reference](#3) or integration examples [Integration Examples](#4).

Sources: [README.md:73-86]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)
- [README.md](README.md)
- [example1.py](example1.py)

</details>



This guide provides a practical introduction to using the MyTT library for technical analysis indicators. MyTT is a lightweight Python implementation of technical indicators compatible with Chinese trading platforms like 通达信 (TongDaXin) and 同花顺 (TongHuaShun). For detailed system architecture, see [Core Library Architecture](#2).

## Installation

There are two ways to install MyTT:

1. **Direct file usage**: Copy the `MyTT.py` file to your project directory
   ```python
   from MyTT import *  # Import all functions
   ```

2. **Standard pip installation**:
   ```python
   pip install MyTT
   from MyTT import *
   ```

Sources: [README.md:62-68]()

## Basic Concepts

MyTT requires data in the form of NumPy arrays or sequences. All functions accept sequences as input and return sequences as output. This enables easy visualization and trend analysis.

### Data Flow

```mermaid
flowchart LR
    subgraph "Input Data"
        A["Price Data"]
    end
    
    subgraph "Extract Arrays"
        B1["CLOSE Array"]
        B2["OPEN Array"]
        B3["HIGH Array"]
        B4["LOW Array"]
        B5["VOL Array"]
    end
    
    subgraph "Indicators"
        C1["Core Functions"]
        C2["Application Functions"]
        C3["Technical Indicators"]
    end
    
    subgraph "Analysis/Actions"
        D["Signals/Results"]
    end
    
    A --> B1 & B2 & B3 & B4 & B5
    B1 & B2 & B3 & B4 & B5 --> C1 --> C2 --> C3 --> D
```

Sources: [MyTT.py:16-18](), [README.md:49-52]()

## Your First Example

The following example shows how to get cryptocurrency data and calculate simple indicators:

```python
# Import libraries
from MyTT import *                # MyTT functions
# Get price data (use your preferred data source)
# Example with sample data:
import numpy as np
# Sample price data (normally you would get this from an API or file)
CLOSE = np.array([100, 102, 104, 103, 105, 107, 108, 107, 106, 105])
OPEN = np.array([99, 100, 102, 105, 103, 105, 107, 108, 107, 104])

# Calculate indicators
MA5 = MA(CLOSE, 5)               # 5-day moving average
MA10 = MA(CLOSE, 10)             # 10-day moving average

# Get the latest values
print('Latest 5-day MA:', MA5[-1])
print('Latest 10-day MA:', MA10[-1])

# Check for crossover
is_crossing = RET(CROSS(MA5, MA10))  # RET() gets the last value
print('5-day crossed above 10-day:', is_crossing)
```

Sources: [example1.py:1-15](), [README.md:49-60]()

## Working with Price Data

MyTT works with array sequences. Here's how to prepare your data:

```mermaid
flowchart LR
    A["Data Source<br>(API/CSV/etc)"] --> B["DataFrame"]
    B --> C1["CLOSE = df.close.values"]
    B --> C2["OPEN = df.open.values"]
    B --> C3["HIGH = df.high.values"]
    B --> C4["LOW = df.low.values"]
    B --> C5["VOL = df.volume.values"]
    
    C1 & C2 & C3 & C4 & C5 --> D["MyTT Indicators"]
```

Sources: [README.md:35-52](), [example1.py:6-7]()

### Using External Data

For demonstration, the example file uses cryptocurrency data:

```python
from hb_hq_api import *
df = get_price('btc.usdt', count=120, frequency='1d')
```

You can substitute your own data source, as long as you convert to NumPy arrays:

```python
CLOSE = df.close.values
OPEN = df.open.values
HIGH = df.high.values
LOW = df.low.values
VOL = df.volume.values  # or df.vol.values depending on your source
```

Sources: [example1.py:2-7]()

## Function Hierarchy

MyTT is organized in three levels of functions:

```mermaid
flowchart TB
    subgraph "Level 0: Core Functions"
        L0["Mathematical & Time Series Functions<br>MA, EMA, SMA, REF, STD, etc."]
    end
    
    subgraph "Level 1: Application Functions"
        L1["Condition & Analysis Functions<br>CROSS, COUNT, EVERY, EXIST, etc."]
    end
    
    subgraph "Level 2: Technical Indicators"
        L2["Complete Indicators<br>MACD, KDJ, RSI, BOLL, etc."]
    end
    
    L0 --> L1 --> L2
```

Sources: [MyTT.py:21-22](), [MyTT.py:93-94](), [MyTT.py:143-144]()

## Common Level 0 Functions

These form the foundation for building indicators:

| Function | Description | Example |
|----------|-------------|---------|
| `MA(S, N)` | N-period simple moving average | `MA(CLOSE, 5)` |
| `EMA(S, N)` | N-period exponential moving average | `EMA(CLOSE, 12)` |
| `SMA(S, N, M=1)` | Chinese-style SMA calculation | `SMA(CLOSE, 5)` |
| `REF(S, N=1)` | Value N periods ago | `REF(CLOSE, 1)` |
| `STD(S, N)` | N-period standard deviation | `STD(CLOSE, 20)` |
| `HHV(S, N)` | Highest value in N periods | `HHV(HIGH, 20)` |
| `LLV(S, N)` | Lowest value in N periods | `LLV(LOW, 20)` |
| `SUM(S, N)` | Sum over N periods | `SUM(VOL, 5)` |

Sources: [MyTT.py:22-80](), [README.md:89-101]()

## Common Level 1 Functions

These functions perform conditional analysis:

| Function | Description | Example |
|----------|-------------|---------|
| `CROSS(S1, S2)` | S1 crosses above S2 | `CROSS(MA5, MA10)` |
| `COUNT(S, N)` | Number of true values in N periods | `COUNT(CLOSE > OPEN, 10)` |
| `EVERY(S, N)` | True if condition is true for all N periods | `EVERY(CLOSE > MA10, 5)` |
| `EXIST(S, N)` | True if condition is true at least once in N periods | `EXIST(CLOSE > OPEN, 5)` |
| `BARSLAST(S)` | Periods since condition was last true | `BARSLAST(CLOSE/REF(CLOSE,1) >= 1.1)` |

Sources: [MyTT.py:93-140](), [README.md:118-145]()

## Popular Technical Indicators (Level 2)

MyTT provides many built-in technical indicators ready to use:

| Indicator | Usage | Return Values |
|-----------|-------|---------------|
| `MACD(CLOSE)` | Moving Average Convergence Divergence | `DIF, DEA, MACD` |
| `KDJ(CLOSE, HIGH, LOW)` | Stochastic Oscillator | `K, D, J` |
| `RSI(CLOSE)` | Relative Strength Index | `RSI` |
| `BOLL(CLOSE)` | Bollinger Bands | `UPPER, MID, LOWER` |
| `ATR(CLOSE, HIGH, LOW)` | Average True Range | `ATR` |
| `CCI(CLOSE, HIGH, LOW)` | Commodity Channel Index | `CCI` |

Sources: [MyTT.py:143-283](), [README.md:179-242]()

### Calculating MACD Example

Here's how MACD is calculated:

```mermaid
flowchart TB
    A["CLOSE Array"] --> B1["EMA(CLOSE, 12)"]
    A --> B2["EMA(CLOSE, 26)"]
    B1 --> C["DIF = EMA12 - EMA26"]
    B2 --> C
    C --> D["DEA = EMA(DIF, 9)"]
    C --> E["MACD = (DIF - DEA) * 2"]
    D --> E
    E & D & C --> F["Return DIF, DEA, MACD"]
```

Usage:
```python
DIF, DEA, MACD = MACD(CLOSE)
print('Latest MACD values:', DIF[-1], DEA[-1], MACD[-1])
```

Sources: [MyTT.py:144-147](), [example1.py:17-18]()

## Working with Results

Results in MyTT are returned as NumPy arrays. You can:

1. Get the latest value using indexing: `MA5[-1]`
2. Use the convenience function `RET()`: `RET(CROSS(MA5, MA10))`
3. Check conditions: `EVERY(CLOSE > MA10, 5)`

Sources: [README.md:56-59]()

## Practical Examples

### Trend Following Signals

```python
# Simple MA cross strategy
MA20 = MA(CLOSE, 20)
MA60 = MA(CLOSE, 60)
BUY_SIGNAL = CROSS(MA20, MA60)  # True when 20-day MA crosses above 60-day MA
SELL_SIGNAL = CROSS(MA60, MA20)  # True when 60-day MA crosses above 20-day MA

# Find where the last signal occurred
DAYS_SINCE_BUY = BARSLAST(BUY_SIGNAL)
```

### Bollinger Band Strategy

```python
UPPER, MID, LOWER = BOLL(CLOSE)
OVERBOUGHT = CLOSE > UPPER
OVERSOLD = CLOSE < LOWER
```

Sources: [MyTT.py:169-173](), [README.md:216-221]()

## Syntax Differences from TongDaXin/TongHuaShun

If you're converting indicators from Chinese trading platforms:

- Replace `=:` with `=`
- Use `&` for logical AND instead of `AND`
- Use `|` for logical OR instead of `OR`

Examples:
- TongDaXin: `VAR1:=(C>REF(C,1) AND C>REF(C,2))`
- Python: `VAR1 = (CLOSE>REF(CLOSE,1)) & (CLOSE>REF(CLOSE,2))`

Sources: [README.md:307-319]()

## Advanced Usage

For more advanced functionality:

- See MyTT_plus for advanced functions: [MyTT_plus.py](https://github.com/mpquant/MyTT/blob/main/MyTT_plus.py)
- For Python 2 compatibility: [MyTT_python2.py](https://github.com/mpquant/MyTT/blob/main/MyTT_python2.py)

For more information on the complete library architecture, refer to the [Core Library Architecture](#2) wiki page.

Sources: [README.md:21-23]()

---

# Page: Core Library Architecture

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

# Page: Level 0: Core Utility Functions

# Level 0: Core Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)

</details>



## Overview

The Level 0 functions serve as the fundamental building blocks of the MyTT library. These core utility functions provide essential mathematical operations, time series manipulations, and statistical calculations that form the foundation for all higher-level technical indicators in the system.

These functions are designed to be highly efficient, vectorized operations that work directly with numpy arrays and pandas Series objects, offering optimal performance for financial time series analysis.

For information about application-level functions built on top of these core utilities, see [Level 1: Application Functions](#2.2). For the technical indicators that use both Level 0 and Level 1 functions, see [Level 2: Technical Indicators](#2.3).

Sources: [MyTT.py:16-91]()

## Function Categories

The Level 0 utility functions are organized into five primary categories:

```mermaid
flowchart TD
    L0["Level 0: Core Utility Functions"]
    L0 --> M["Basic Mathematical<br>Operations"]
    L0 --> T["Time Series<br>Operations"]
    L0 --> A["Moving Average<br>Functions"]
    L0 --> H["High/Low Value<br>Functions"]
    L0 --> S["Statistical<br>Functions"]
    
    M --> |"Examples"| M1["RD, ABS, LN,<br>POW, SQRT, etc."]
    T --> |"Examples"| T1["REF, DIFF, SUM,<br>CONST, etc."]
    A --> |"Examples"| A1["MA, EMA, SMA,<br>WMA, DMA"]
    H --> |"Examples"| H1["HHV, LLV,<br>HHVBARS, LLVBARS"]
    S --> |"Examples"| S1["STD, AVEDEV,<br>SLOPE, FORCAST"]
```

Sources: [MyTT.py:21-91]()

## Basic Mathematical Operations

These functions provide fundamental mathematical transformations of numerical sequences. All functions operate on numpy arrays or lists and return array-like results.

| Function | Description | Implementation |
|----------|-------------|----------------|
| `RD(N, D=3)` | Round to D decimal places | Uses `np.round()` |
| `RET(S, N=1)` | Return the Nth-to-last value | Array indexing |
| `ABS(S)` | Absolute value | Uses `np.abs()` |
| `LN(S)` | Natural logarithm | Uses `np.log()` |
| `POW(S, N)` | Power function - S raised to power N | Uses `np.power()` |
| `SQRT(S)` | Square root | Uses `np.sqrt()` |
| `SIN(S)` | Sine function (radians) | Uses `np.sin()` |
| `COS(S)` | Cosine function (radians) | Uses `np.cos()` |
| `TAN(S)` | Tangent function (radians) | Uses `np.tan()` |
| `MAX(S1, S2)` | Element-wise maximum of two sequences | Uses `np.maximum()` |
| `MIN(S1, S2)` | Element-wise minimum of two sequences | Uses `np.minimum()` |
| `IF(S, A, B)` | Conditional selection based on boolean S | Uses `np.where()` |

Sources: [MyTT.py:22-33]()

## Time Series Operations

These functions manipulate time series data, providing operations like shifts, differences, and accumulations that are essential for technical analysis.

| Function | Description | Implementation |
|----------|-------------|----------------|
| `REF(S, N=1)` | Shift sequence N periods earlier (lag) | Uses `pd.Series.shift()` |
| `DIFF(S, N=1)` | Difference between current and N periods ago | Uses `pd.Series.diff()` |
| `SUM(S, N)` | Rolling sum over N periods (N>0) or cumulative sum (N=0) | Uses `rolling().sum()` or `cumsum()` |
| `CONST(S)` | Creates a constant sequence with the last value of S | Uses `np.full()` |

Sources: [MyTT.py:36-49]()

## High/Low Value Functions

These functions analyze extremes within a data series, finding highest/lowest values and their relative positions.

| Function | Description | Implementation |
|----------|-------------|----------------|
| `HHV(S, N)` | Highest value in the last N periods | Uses `rolling().max()` |
| `LLV(S, N)` | Lowest value in the last N periods | Uses `rolling().min()` |
| `HHVBARS(S, N)` | Number of periods since the highest value in N periods | Custom implementation with `rolling().apply()` |
| `LLVBARS(S, N)` | Number of periods since the lowest value in N periods | Custom implementation with `rolling().apply()` |

Sources: [MyTT.py:51-61]()

## Moving Average Functions

Moving averages are core to many technical indicators. The MyTT library provides multiple moving average variants with different weighting schemes.

```mermaid
flowchart LR
    subgraph "Moving Average Types"
        MA["MA()<br>Simple Moving<br>Average"]
        EMA["EMA()<br>Exponential<br>Moving Average"]
        SMA["SMA()<br>Chinese-style<br>Smoothed MA"]
        WMA["WMA()<br>Weighted<br>Moving Average"]
        DMA["DMA()<br>Dynamic<br>Moving Average"]
    end
    
    Input["Price Series<br>(CLOSE, HIGH, etc.)"] --> MA & EMA & SMA & WMA & DMA
    
    MA --> |"Equal weights"| Output["Output Series"]
    EMA --> |"Exponential decay<br>weights"| Output
    SMA --> |"Chinese-style<br>smoothed weights"| Output
    WMA --> |"Linear increasing<br>weights"| Output
    DMA --> |"Dynamic alpha<br>parameter"| Output
```

| Function | Description | Implementation |
|----------|-------------|----------------|
| `MA(S, N)` | Simple moving average over N periods | Uses `rolling().mean()` |
| `EMA(S, N)` | Exponential moving average with span N | Uses `ewm().mean()` |
| `SMA(S, N, M=1)` | "Chinese-style" smoothed moving average | Uses `ewm()` with custom alpha |
| `WMA(S, N)` | Weighted moving average with linearly increasing weights | Custom implementation with `rolling().apply()` |
| `DMA(S, A)` | Dynamic moving average with smoothing factor A | Custom implementation, supports A as constant or series |

Sources: [MyTT.py:63-79]()

## Statistical Functions

These functions provide statistical analyses of time series data, supporting advanced technical indicators that rely on statistical properties.

| Function | Description | Implementation |
|----------|-------------|----------------|
| `STD(S, N)` | Standard deviation over N periods | Uses `rolling().std()` |
| `AVEDEV(S, N)` | Average absolute deviation from mean | Custom implementation with `rolling().apply()` |
| `SLOPE(S, N)` | Linear regression slope over N periods | Uses `rolling().apply()` with `np.polyfit()` |
| `FORCAST(S, N)` | Predicted value from linear regression | Uses `rolling().apply()` with `np.polyval()` |
| `LAST(S, A, B)` | Test if condition S is true from A-B periods ago | Uses `rolling().apply()` with custom logic |

Sources: [MyTT.py:42-91]()

## Implementation and Design Characteristics

The Level 0 functions are implemented with several key design principles:

1. **Vectorized Operations**: Nearly all functions use vectorized numpy and pandas operations, avoiding loops for maximum performance.

2. **Pandas Rolling Windows**: Many functions leverage pandas' efficient rolling window functions.

3. **Functional Design**: Functions are pure and side-effect free, taking inputs and returning new arrays.

4. **Consistent Interface**: All functions follow a consistent pattern, typically accepting a sequence S and parameters.

```mermaid
flowchart TD
    subgraph "Vectorized Data Flow"
        direction LR
        Input["Input Array<br>(numpy/list)"] --> Conversion["Convert to<br>pandas Series<br>(if needed)"]
        Conversion --> Operation["Apply Vectorized<br>Operation"]
        Operation --> Extraction["Extract Values<br>Array"]
        Extraction --> Output["Output<br>numpy Array"]
    end
```

Sources: [MyTT.py:21-91]()

## Function Dependencies and Relationships

The Level 0 functions have minimal dependencies, primarily relying on numpy and pandas. They provide the foundation for Level 1 application functions and Level 2 technical indicators.

```mermaid
flowchart TD
    subgraph "External Dependencies"
        numpy["numpy<br>Array Operations"]
        pandas["pandas<br>Time Series"]
    end
    
    subgraph "Level 0: Core Utility Functions"
        math["Mathematical<br>Functions"]
        ts["Time Series<br>Functions"]
        ma["Moving Average<br>Functions"]
        stat["Statistical<br>Functions"]
        hl["High/Low<br>Functions"]
    end
    
    subgraph "Higher Levels"
        l1["Level 1:<br>Application Functions"]
        l2["Level 2:<br>Technical Indicators"]
    end
    
    numpy --> math & ts & ma & stat & hl
    pandas --> ts & ma & stat & hl
    
    math & ts & ma & stat & hl --> l1
    l1 --> l2
```

Sources: [MyTT.py:16-91]()

## Usage Examples

The Level 0 functions are used as building blocks for higher-level functions. Here's how some common technical indicators use these core functions:

### Example: MACD Calculation

The MACD (Moving Average Convergence Divergence) indicator relies on several Level 0 functions:

```mermaid
flowchart TD
    subgraph "MACD Implementation"
        CLOSE["CLOSE Price<br>Input Series"]
        EMA1["EMA(CLOSE, SHORT)"]
        EMA2["EMA(CLOSE, LONG)"]
        DIFF["DIF = EMA1 - EMA2"]
        DEA["DEA = EMA(DIF, M)"]
        MACD["MACD = (DIF-DEA)*2"]
        OUTPUT["Return DIF, DEA, MACD"]
    end
    
    CLOSE --> EMA1 & EMA2
    EMA1 & EMA2 --> DIFF
    DIFF --> DEA
    DIFF & DEA --> MACD
    DIF & DEA & MACD --> OUTPUT
```

Sources: [MyTT.py:144-147]()

### Example: RSI Calculation

The RSI (Relative Strength Index) calculation demonstrates using multiple Level 0 functions together:

1. `CLOSE` - Input price series
2. `REF(CLOSE, 1)` - Previous period's price
3. `DIFF = CLOSE - REF(CLOSE, 1)` - Price change
4. `MAX(DIF, 0)` - Positive price changes
5. `ABS(DIF)` - Absolute price changes
6. `SMA(MAX(DIF, 0), N)` - Average upward movement
7. `SMA(ABS(DIF), N)` - Average total movement
8. Calculate ratio and multiply by 100

Sources: [MyTT.py:154-156]()

## Performance Considerations

When using Level 0 functions, keep these performance considerations in mind:

1. Most functions require a minimum number of data points equal to the specified period (N)
2. Some functions like EMA recommend at least 4*N periods for accurate results
3. Functions return arrays with potential NaN values at the beginning, corresponding to the initiation period
4. Chaining multiple functions leads to cumulative NaN periods, which may need to be handled

Sources: [MyTT.py:66-67]()

---

# Page: Level 1: Application Functions

# Level 1: Application Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)

</details>



## Purpose and Scope

Level 1 Application Functions in the MyTT library serve as an intermediate layer that builds upon the core utility functions (Level 0) to provide more complex analytical capabilities for technical analysis. These functions implement common technical analysis operations such as condition testing, period analysis, crossover detection, and range analysis. They are designed to be compatible with Chinese trading platforms like TongDaXin (通达信) and TongHuaShun (同花顺).

For information about the foundational mathematical and time series operations that these functions rely on, see [Level 0: Core Utility Functions](#2.1). For details on how these application functions are used to build technical indicators, see [Level 2: Technical Indicators](#2.3).

Sources: [MyTT.py:17-18](), [MyTT.py:93]()

## Hierarchical Position in the MyTT Architecture

```mermaid
flowchart TD
    subgraph "Level 0: Core Utility Functions"
        L0["Basic Math & Series Operations<br>MA, EMA, SMA, REF, DIFF, SUM, etc."]
    end
    
    subgraph "Level 1: Application Functions"
        L1["Condition Testing & Period Analysis<br>COUNT, EVERY, EXIST, CROSS, etc."]
    end
    
    subgraph "Level 2: Technical Indicators"
        L2["Complete Technical Indicators<br>MACD, KDJ, RSI, BOLL, etc."]
    end
    
    L0 -->|"Builds upon"| L1
    L1 -->|"Supports"| L2
```

**Function Flow in Technical Analysis**

Sources: [MyTT.py:21-140](), [MyTT.py:143-282]()

## Categories of Application Functions

The Level 1 functions can be grouped into four main categories based on their functional purpose:

```mermaid
flowchart LR
    subgraph "Level 1: Application Functions"
        direction TB
        
        subgraph "Condition Testing"
            CT["COUNT<br>EVERY<br>EXIST<br>FILTER<br>BETWEEN"]
        end
        
        subgraph "Period Analysis"
            PA["BARSLAST<br>BARSLASTCOUNT<br>BARSSINCEN<br>VALUEWHEN"]
        end
        
        subgraph "Crossover Detection"
            CD["CROSS<br>LONGCROSS"]
        end
        
        subgraph "Range Analysis"
            RA["TOPRANGE<br>LOWRANGE"]
        end
    end
```

Sources: [MyTT.py:94-140]()

## Condition Testing Functions

These functions evaluate boolean conditions over multiple periods, providing various ways to analyze when specific criteria are met in price or indicator data.

| Function | Description | Syntax | Example Use Case |
|----------|-------------|--------|-----------------|
| `COUNT` | Counts periods where condition is true within N periods | `COUNT(S, N)` | Count days with positive returns in last 10 days |
| `EVERY` | Checks if condition is true for all N periods | `EVERY(S, N)` | Check if price closed above MA for 5 consecutive days |
| `EXIST` | Checks if condition is true at least once in N periods | `EXIST(S, N)` | Check if price reached a specific level in last 20 days |
| `FILTER` | After condition is true, zeros out the next N periods | `FILTER(S, N)` | Prevent repeated signals after a condition triggers |
| `BETWEEN` | Checks if value is between two bounds | `BETWEEN(S, A, B)` | Check if price is within a specific range |

Sources: [MyTT.py:94-105](), [MyTT.py:129-130]()

## Period Analysis Functions

These functions analyze how many periods have passed since specific conditions were met, allowing for time-based pattern recognition.

| Function | Description | Syntax | Example Use Case |
|----------|-------------|--------|-----------------|
| `BARSLAST` | Periods since condition was last true | `BARSLAST(S)` | Find days since last golden cross |
| `BARSLASTCOUNT` | Count consecutive periods condition is true | `BARSLASTCOUNT(S)` | Count consecutive up days |
| `BARSSINCEN` | Periods since first true condition within N periods | `BARSSINCEN(S, N)` | Periods since first breakout in last 30 days |
| `VALUEWHEN` | Value of X when condition S was last true | `VALUEWHEN(S, X)` | Price when RSI last crossed above 70 |

Sources: [MyTT.py:107-118](), [MyTT.py:126-127]()

## Implementation Details

Let's examine the implementation approach of key Level 1 functions:

### Crossover Detection Functions

```mermaid
flowchart TD
    S1["Series 1<br>(e.g., Fast MA)"]
    S2["Series 2<br>(e.g., Slow MA)"]
    
    CS["Cross Detection"]
    
    S1 -->|"Input"| CS
    S2 -->|"Input"| CS
    
    subgraph "CROSS Function"
        CR["1. Compare current values (S1 > S2)<br>2. Compare previous values<br>3. Return true when previous is false<br>and current is true"]
    end
    
    subgraph "LONGCROSS Function"
        LC["1. Check S1 < S2 for N periods<br>2. Check current S1 > S2<br>3. Return true when both conditions met"]
    end
    
    CS --> CR
    CS --> LC
    
    SIG["Signal (Boolean Series)"]
    
    CR --> SIG
    LC --> SIG
```

The CROSS function is implemented without loops by using array operations to detect when one series crosses above another. The implementation in [MyTT.py:120-121]() uses logical operations on shifted arrays to efficiently detect the crossing points.

The LONGCROSS function extends this concept by requiring the condition to be maintained for a specified number of periods before the cross occurs, making it useful for detecting more significant trend changes. See [MyTT.py:123-124]().

Sources: [MyTT.py:120-124]()

### Range Analysis Functions

The TOPRANGE and LOWRANGE functions are particularly important for identifying significant price formations:

```mermaid
flowchart LR
    P["Price Series"] --> TR["TOPRANGE"]
    P --> LR["LOWRANGE"]
    
    subgraph "TOPRANGE Implementation"
        T1["For each price point"]
        T2["Find how many periods back<br>you need to go to find<br>a higher price"]
        T3["Return that count"]
        T1 --> T2 --> T3
    end
    
    subgraph "LOWRANGE Implementation"
        L1["For each price point"]
        L2["Find how many periods back<br>you need to go to find<br>a lower price"]
        L3["Return that count"]
        L1 --> L2 --> L3
    end
    
    TR --> R1["High value indicates<br>significant peak"]
    LR --> R2["High value indicates<br>significant trough"]
```

These functions use a loop-based implementation to identify how many periods back you need to look to find a higher/lower value. They help identify significant highs and lows in price series.

Sources: [MyTT.py:132-140]()

## Usage Examples

Level 1 functions are typically used to:

1. Create entry/exit conditions for trading strategies
2. Detect specific market conditions (e.g., overbought/oversold)
3. Filter signals to reduce noise
4. Build more complex technical indicators (Level 2)

### Example: Golden Cross Detection

```python
# Detect when 5-day MA crosses above 20-day MA
FAST_MA = MA(CLOSE, 5)
SLOW_MA = MA(CLOSE, 20)
GOLDEN_CROSS = CROSS(FAST_MA, SLOW_MA)

# Stronger signal: 5-day MA crosses above 20-day MA after being below for at least 10 days
STRONG_GOLDEN_CROSS = LONGCROSS(FAST_MA, SLOW_MA, 10)
```

### Example: Finding Significant Price Movements

```python
# Identify periods where price is making new N-day highs
NEW_HIGH = COUNT(CLOSE > REF(HHV(CLOSE, 20), 1), 1) > 0

# Count days since significant drop (>3%)
BIG_DROP = CLOSE < REF(CLOSE, 1) * 0.97
DAYS_SINCE_DROP = BARSLAST(BIG_DROP)
```

Sources: [MyTT.py:94-140]()

## Integration with Level 0 and Level 2

In the MyTT architecture, Level 1 functions occupy a middle ground, transforming raw calculations into meaningful analytical tools:

```mermaid
flowchart TD
    subgraph "Technical Analysis Workflow"
        direction TB
        
        PD["Price Data"]
        
        subgraph "Level 0 Functions"
            L0A["MA(CLOSE, 5)"]
            L0B["MA(CLOSE, 20)"]
            L0C["REF(CLOSE, 1)"]
        end
        
        subgraph "Level 1 Functions"
            L1A["CROSS(MA5, MA20)"]
            L1B["BARSLAST(CLOSE > REF(CLOSE, 1))"]
        end
        
        subgraph "Level 2 Indicators"
            L2A["MACD()"]
            L2B["KDJ()"]
        end
        
        PD --> L0A & L0B & L0C
        L0A & L0B --> L1A
        L0C --> L1B
        L1A & L1B --> L2A & L2B
    end
```

For example, the MACD indicator ([MyTT.py:144-147]()) relies on Level 0 functions like EMA for its core calculations, while indicators like PSY ([MyTT.py:175-178]()) directly leverage Level 1 functions like COUNT.

Sources: [MyTT.py:144-282]()

## Performance Considerations

The library optimizes performance by:

1. Avoiding loops where possible in favor of vectorized operations
2. Using NumPy and pandas for efficient array calculations
3. Implementing calculations with minimum computational complexity

Some Level 1 functions (like TOPRANGE and LOWRANGE) still use loops due to the complexity of their calculations, which may impact performance on very large datasets.

Sources: [MyTT.py:132-140]()

---

# Page: Level 2: Technical Indicators

# Level 2: Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)
- [README.md](README.md)

</details>



## Introduction

This page documents the Level 2 Technical Indicators in the MyTT library. These indicators represent the highest level of abstraction in the three-tier function hierarchy and are built on top of [Level 0: Core Utility Functions](#2.1) and [Level 1: Application Functions](#2.2). These indicators are widely used in quantitative trading strategies and technical analysis of financial markets.

Level 2 Technical Indicators are complete, ready-to-use implementations that match the functionality found in Chinese trading platforms like 通达信 (TongDaXin) and 同花顺 (TongHuaShun). For comprehensive indicator reference including detailed usage guidance, see [Technical Indicators Reference](#3).

Sources: [MyTT.py:143-143](), [README.md:178-179]()

## Hierarchical Design of Technical Indicators

Technical indicators in MyTT are designed in a hierarchical structure where Level 2 indicators utilize the functions from Level 0 and Level 1 to implement complete indicators.

```mermaid
flowchart TD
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
        L1D["Range Functions<br>TOPRANGE, LOWRANGE"]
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

Sources: [MyTT.py:21-92](), [MyTT.py:93-140](), [MyTT.py:143-281]()

## Categories of Technical Indicators

MyTT implements a wide range of technical indicators that can be categorized based on their analytical purpose:

```mermaid
graph TD
    subgraph "Technical Indicators"
        TI["Level 2 Technical Indicators"]
        
        TI --> TR["Trend Indicators"]
        TI --> OS["Oscillators"]
        TI --> VO["Volatility Indicators"]
        TI --> VL["Volume Indicators"]
        TI --> OT["Other Specialized Indicators"]
        
        TR --> TR1["MACD: Moving Average Convergence Divergence"]
        TR --> TR2["BBI: Bull and Bear Index"]
        TR --> TR3["BIAS: Bias Ratio"]
        TR --> TR4["TRIX: Triple Exponential"]
        TR --> TR5["DPO: Detrended Price Oscillator"]
        TR --> TR6["DFMA: Difference Moving Average"]
        
        OS --> OS1["RSI: Relative Strength Index"]
        OS --> OS2["KDJ: Stochastic Oscillator"]
        OS --> OS3["CCI: Commodity Channel Index"]
        OS --> OS4["WR: Williams %R"]
        OS --> OS5["PSY: Psychological Line"]
        
        VO --> VO1["BOLL: Bollinger Bands"]
        VO --> VO2["ATR: Average True Range"]
        VO --> VO3["KTN: Keltner Channel"]
        VO --> VO4["TAQ: Turtle Trading Channel"]
        
        VL --> VL1["OBV: On-Balance Volume"]
        VL --> VL2["MFI: Money Flow Index"]
        VL --> VL3["VR: Volume Ratio"]
        
        OT --> OT1["DMI: Directional Movement Index"]
        OT --> OT2["EMV: Ease of Movement"]
        OT --> OT3["CR: Price Momentum Indicator"]
        OT --> OT4["ASI: Accumulation Swing Index"]
        OT --> OT5["MASS: Mass Index"]
    end
```

Sources: [MyTT.py:144-281](), [README.md:179-301]()

## Implementation Approach

All technical indicators in MyTT are implemented as Python functions that take price arrays (and sometimes volume) as input and return one or more arrays as output. The functions follow consistent implementation patterns:

1. Each indicator is implemented without loops, relying entirely on vectorized operations via NumPy and pandas
2. Technical indicators typically use the CLOSE price series, often combined with HIGH, LOW, or OPEN
3. Many indicators allow customizable parameters with sensible defaults
4. Results are often rounded to match the precision of traditional Chinese trading platforms

### Example: MACD Calculation Flow

```mermaid
flowchart LR
    subgraph "Input"
        CLOSE["CLOSE Price Array"]
    end
    
    subgraph "MACD Calculation"
        EMA1["EMA(CLOSE, SHORT)"]
        EMA2["EMA(CLOSE, LONG)"]
        DIF["DIF = EMA1 - EMA2"]
        DEA["DEA = EMA(DIF, M)"]
        MACD["MACD = (DIF-DEA) * 2"]
    end
    
    subgraph "Output"
        OUT["Return DIF, DEA, MACD"]
    end
    
    CLOSE --> EMA1
    CLOSE --> EMA2
    EMA1 --> DIF
    EMA2 --> DIF
    DIF --> DEA
    DIF --> MACD
    DEA --> MACD
    DIF --> OUT
    DEA --> OUT
    MACD --> OUT
```

Sources: [MyTT.py:144-147](), [README.md:181-184]()

## Key Technical Indicators

The following table lists the most commonly used technical indicators implemented in MyTT:

| Indicator | Function Signature | Description | Common Use Cases |
|-----------|-------------------|-------------|------------------|
| MACD | `MACD(CLOSE, SHORT=12, LONG=26, M=9)` | Moving Average Convergence/Divergence | Trend direction and strength, signal crossovers |
| KDJ | `KDJ(CLOSE, HIGH, LOW, N=9, M1=3, M2=3)` | Stochastic Oscillator | Overbought/oversold conditions, momentum changes |
| RSI | `RSI(CLOSE, N=24)` | Relative Strength Index | Overbought/oversold conditions, trend confirmation |
| BOLL | `BOLL(CLOSE, N=20, P=2)` | Bollinger Bands | Price volatility, potential reversal points |
| ATR | `ATR(CLOSE, HIGH, LOW, N=20)` | Average True Range | Volatility measurement, stop-loss placement |
| CCI | `CCI(CLOSE, HIGH, LOW, N=14)` | Commodity Channel Index | Identifying cyclical trends |
| DMI | `DMI(CLOSE, HIGH, LOW, M1=14, M2=6)` | Directional Movement Index | Trend strength and direction |
| OBV | `OBV(CLOSE, VOL)` | On-Balance Volume | Volume confirming price movements |

Sources: [MyTT.py:144-267](), [README.md:179-266]()

### Detailed Implementation Examples

Here are some key technical indicators and their implementation details:

#### MACD (Moving Average Convergence Divergence)

MACD is one of the most widely used technical indicators. It uses three exponential moving averages (EMAs) to generate signals.

Implementation in MyTT:
```python
def MACD(CLOSE, SHORT=12, LONG=26, M=9):
    DIF = EMA(CLOSE, SHORT) - EMA(CLOSE, LONG)
    DEA = EMA(DIF, M)
    MACD = (DIF-DEA) * 2
    return RD(DIF), RD(DEA), RD(MACD)
```

Sources: [MyTT.py:144-147](), [README.md:181-184]()

#### KDJ (Stochastic Oscillator)

KDJ is a momentum oscillator that helps identify overbought and oversold conditions.

Implementation in MyTT:
```python
def KDJ(CLOSE, HIGH, LOW, N=9, M1=3, M2=3):
    RSV = (CLOSE - LLV(LOW, N)) / (HHV(HIGH, N) - LLV(LOW, N)) * 100
    K = EMA(RSV, (M1*2-1))
    D = EMA(K, (M2*2-1))
    J = K*3 - D*2
    return K, D, J
```

Sources: [MyTT.py:149-152](), [README.md:188-191]()

#### BOLL (Bollinger Bands)

Bollinger Bands measure price volatility based on standard deviations from a moving average.

Implementation in MyTT:
```python
def BOLL(CLOSE, N=20, P=2):
    MID = MA(CLOSE, N)
    UPPER = MID + STD(CLOSE, N) * P
    LOWER = MID - STD(CLOSE, N) * P
    return RD(UPPER), RD(MID), RD(LOWER)
```

Sources: [MyTT.py:169-173](), [README.md:216-220]()

## Technical Indicator Usage Flow

The following diagram illustrates how technical indicators are typically used within a trading system:

```mermaid
sequenceDiagram
    participant Data as "Market Data"
    participant Level0 as "Level 0 Functions"
    participant Level1 as "Level 1 Functions"
    participant Level2 as "Level 2 Indicators"
    participant Strategy as "Trading Strategy"
    
    Data->>Level0: Price & Volume Arrays (CLOSE, HIGH, LOW, OPEN, VOL)
    Level0->>Level0: Core operations (MA, EMA, HHV, LLV, etc.)
    Level0->>Level1: Results from core operations
    Level1->>Level1: Application processing (CROSS, EXIST, etc.)
    Level1->>Level2: Processed inputs
    Level2->>Level2: Calculate Technical Indicators
    Level2->>Strategy: Indicator values (MACD, RSI, KDJ, etc.)
    Strategy->>Strategy: Generate trading signals
```

Sources: [MyTT.py:21-281](), [README.md:47-61]()

## Using Technical Indicators

To use any technical indicator from the MyTT library, follow these general steps:

1. Import the MyTT library: `from MyTT import *`
2. Define your price arrays (CLOSE, OPEN, HIGH, LOW) and volume array (VOL)
3. Call the desired technical indicator function with appropriate parameters
4. Use the returned values for analysis or signal generation

Example for MACD:

```python
from MyTT import *
# Assume CLOSE contains your closing price array
DIF, DEA, MACD = MACD(CLOSE)
# For the latest values
latest_dif = DIF[-1]
latest_dea = DEA[-1]
latest_macd = MACD[-1]
# Check for a bullish signal
is_bullish_crossover = CROSS(DIF, DEA)[-1]
```

Sources: [README.md:47-61](), [README.md:120-121]()

## Advantages of MyTT Technical Indicators

1. **High Performance**: All indicators use vectorized operations via NumPy and pandas, avoiding loops
2. **Precision**: Results match those from Chinese trading platforms to 2 decimal places
3. **Familiarity**: Function signatures and calculation methods are compatible with TongDaXin and TongHuaShun
4. **Customization**: Most indicators have adjustable parameters with sensible defaults
5. **Integration**: All indicators work with the same input data format, enabling easy combination of multiple indicators

Sources: [README.md:15-19](), [MyTT.py:1-4]()

## Related Pages

- For fundamental building blocks, see [Level 0: Core Utility Functions](#2.1)
- For intermediate functions, see [Level 1: Application Functions](#2.2)
- For detailed documentation of each indicator, see [Technical Indicators Reference](#3)
- For practical examples, see [Integration Examples](#4)

---

# Page: Technical Indicators Reference

# Technical Indicators Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)
- [README.md](README.md)

</details>



This page provides a comprehensive reference for all technical indicators available in the MyTT library. For information about the library's architecture and function hierarchy, see [Core Library Architecture](#2). For implementation details of core functions used by these indicators, see [Level 0: Core Utility Functions](#2.1) and [Level 1: Application Functions](#2.2).

## Introduction

MyTT implements a wide range of technical indicators commonly used in stock market analysis. These indicators are designed to be compatible with Chinese trading platforms like TongDaXin (通达信) and TongHuaShun (同花顺), making it easy to port indicator formulas from these platforms to Python.

All indicators in the library are built on a three-level hierarchical architecture, with Level 2 (technical indicators) being implemented using Level 0 (core utility functions) and Level 1 (application functions).

## Indicator Organization

The technical indicators in MyTT are organized into four main categories:

| Category | Purpose | Examples |
|----------|---------|----------|
| Trend Indicators | Identify and follow market trends | MACD, DMI, BIAS, TRIX |
| Oscillators | Show overbought/oversold conditions | RSI, KDJ, CCI, WR |
| Volatility Indicators | Measure the rate of price movement | BOLL, ATR, KTN |
| Volume Indicators | Use volume data to confirm price movements | OBV, MFI, VR |

## Technical Indicator Architecture

### Indicator Category Hierarchy

```mermaid
flowchart TD
    subgraph "Technical Indicator Categories"
        root["MyTT Indicators"]
        
        trend["Trend Indicators"]
        oscillators["Oscillators"]
        volatility["Volatility Indicators"]
        volume["Volume Indicators"]
        
        root --> trend
        root --> oscillators
        root --> volatility
        root --> volume
        
        trend1["MACD, BIAS, TRIX, DMI"]
        trend2["BBI, DFMA, MTM, ROC, EXPMA"]
        trend --> trend1
        trend --> trend2
        
        osc1["RSI, KDJ, CCI, WR"]
        osc2["PSY, DPO, BRAR, ASI"]
        oscillators --> osc1
        oscillators --> osc2
        
        vol1["BOLL, ATR, KTN"]
        vol2["TAQ, MASS, XSII"]
        volatility --> vol1
        volatility --> vol2
        
        vm1["OBV, MFI, VR"]
        vm2["EMV, CR"]
        volume --> vm1
        volume --> vm2
    end
```

Sources: [MyTT.py:143-283]()

### Implementation Building Blocks

```mermaid
flowchart TD
    subgraph "Input Data"
        ID["OHLCV Price Data"]
    end
    
    subgraph "Level 0: Core Functions"
        L0A["Mathematical Functions<br>RD, ABS, LN, etc."]
        L0B["Series Operations<br>REF, DIFF, SUM, etc."]
        L0C["Moving Averages<br>MA, EMA, SMA, WMA"]
        L0D["Min/Max Functions<br>HHV, LLV, MAX, MIN"]
    end
    
    subgraph "Level 1: Application Functions"
        L1A["Condition Testing<br>COUNT, EVERY, EXIST"]
        L1B["Crossover Detection<br>CROSS, LONGCROSS"]
        L1C["Period Analysis<br>BARSLAST, TOPRANGE"]
    end
    
    subgraph "Level 2: Technical Indicators"
        L2A["MACD()"]
        L2B["KDJ()"]
        L2C["RSI()"]
        L2D["BOLL()"]
        L2E["ATR()"]
        L2F["OBV()"]
    end
    
    ID --> L0A & L0B & L0C & L0D
    L0A & L0B & L0C & L0D --> L1A & L1B & L1C
    L1A & L1B & L1C --> L2A & L2B & L2C & L2D & L2E & L2F
```

Sources: [MyTT.py:21-141](), [MyTT.py:143-283]()

## Trend Indicators

Trend indicators help traders identify and follow the direction of market trends.

### MACD (Moving Average Convergence Divergence)

A trend-following momentum indicator showing the relationship between two moving averages.

**Calculation:**
```
DIF = EMA(CLOSE, SHORT) - EMA(CLOSE, LONG)
DEA = EMA(DIF, M)
MACD = (DIF - DEA) * 2
```

**Parameters:**
- `CLOSE`: Price series (usually close prices)
- `SHORT`: Short-term period (default: 12)
- `LONG`: Long-term period (default: 26)
- `M`: Signal line period (default: 9)

**Returns:**
- `DIF`: Difference line
- `DEA`: Signal line
- `MACD`: Histogram

**Implementation:** [MyTT.py:144-147]()

### BIAS (Bias Ratio)

Measures the deviation of the current price from its moving average.

**Calculation:**
```
BIAS1 = (CLOSE - MA(CLOSE, L1)) / MA(CLOSE, L1) * 100
BIAS2 = (CLOSE - MA(CLOSE, L2)) / MA(CLOSE, L2) * 100
BIAS3 = (CLOSE - MA(CLOSE, L3)) / MA(CLOSE, L3) * 100
```

**Parameters:**
- `CLOSE`: Price series
- `L1`, `L2`, `L3`: Time periods (defaults: 6, 12, 24)

**Returns:**
- `BIAS1`, `BIAS2`, `BIAS3`: Bias ratios for different periods

**Implementation:** [MyTT.py:163-167]()

### TRIX (Triple Exponential Average)

A momentum oscillator showing the percentage rate of change of a triple exponentially smoothed moving average.

**Calculation:**
```
TR = EMA(EMA(EMA(CLOSE, M1), M1), M1)
TRIX = (TR - REF(TR, 1)) / REF(TR, 1) * 100
TRMA = MA(TRIX, M2)
```

**Parameters:**
- `CLOSE`: Price series
- `M1`: EMA period (default: 12)
- `M2`: MA period (default: 20)

**Returns:**
- `TRIX`: TRIX line
- `TRMA`: TRIX moving average

**Implementation:** [MyTT.py:211-215]()

### DMI (Directional Movement Index)

Helps determine trend direction and strength through multiple components.

**Calculation:**
```
TR = SUM(MAX(MAX(HIGH - LOW, ABS(HIGH - REF(CLOSE, 1))), ABS(LOW - REF(CLOSE, 1))), M1)
HD = HIGH - REF(HIGH, 1)
LD = REF(LOW, 1) - LOW
DMP = SUM(IF((HD > 0) & (HD > LD), HD, 0), M1)
DMM = SUM(IF((LD > 0) & (LD > HD), LD, 0), M1)
PDI = DMP * 100 / TR
MDI = DMM * 100 / TR
ADX = MA(ABS(MDI - PDI) / (PDI + MDI) * 100, M2)
ADXR = (ADX + REF(ADX, M2)) / 2
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `M1`: DI period (default: 14)
- `M2`: ADX period (default: 6)

**Returns:**
- `PDI`: Positive Directional Indicator
- `MDI`: Negative Directional Indicator
- `ADX`: Average Directional Index
- `ADXR`: Average Directional Index Rating

**Implementation:** [MyTT.py:191-199]()

### BBI (Bull and Bear Index)

Combines multiple moving averages to reflect market trends.

**Calculation:**
```
BBI = (MA(CLOSE, M1) + MA(CLOSE, M2) + MA(CLOSE, M3) + MA(CLOSE, M4)) / 4
```

**Parameters:**
- `CLOSE`: Price series
- `M1`, `M2`, `M3`, `M4`: Periods (defaults: 3, 6, 12, 20)

**Returns:**
- `BBI`: Bull and Bear Index value

**Implementation:** [MyTT.py:188-189]()

### DFMA (Difference Moving Average)

Calculates the difference between two moving averages and smooths it.

**Calculation:**
```
DIF = MA(CLOSE, N1) - MA(CLOSE, N2)
DIFMA = MA(DIF, M)
```

**Parameters:**
- `CLOSE`: Price series
- `N1`, `N2`, `M`: Periods (defaults: 10, 50, 10)

**Returns:**
- `DIF`: Difference between moving averages
- `DIFMA`: Smoothed difference

**Implementation:** [MyTT.py:240-242]()

### MTM (Momentum)

Measures the amount that a security's price has changed over a given time period.

**Calculation:**
```
MTM = CLOSE - REF(CLOSE, N)
MTMMA = MA(MTM, M)
```

**Parameters:**
- `CLOSE`: Price series
- `N`, `M`: Periods (defaults: 12, 6)

**Returns:**
- `MTM`: Momentum
- `MTMMA`: Smoothed momentum

**Implementation:** [MyTT.py:244-246]()

### ROC (Rate of Change)

Measures the percentage change in price from one period to the next.

**Calculation:**
```
ROC = 100 * (CLOSE - REF(CLOSE, N)) / REF(CLOSE, N)
MAROC = MA(ROC, M)
```

**Parameters:**
- `CLOSE`: Price series
- `N`, `M`: Periods (defaults: 12, 6)

**Returns:**
- `ROC`: Rate of Change
- `MAROC`: Smoothed Rate of Change

**Implementation:** [MyTT.py:253-255]()

### EXPMA (Exponential Moving Average)

Calculates two exponential moving averages of different periods.

**Calculation:**
```
EXPMA1 = EMA(CLOSE, N1)
EXPMA2 = EMA(CLOSE, N2)
```

**Parameters:**
- `CLOSE`: Price series
- `N1`, `N2`: Periods (defaults: 12, 50)

**Returns:**
- `EXPMA1`: First exponential moving average
- `EXPMA2`: Second exponential moving average

**Implementation:** [MyTT.py:257-258]()

Sources: [MyTT.py:144-147](), [MyTT.py:163-167](), [MyTT.py:211-215](), [MyTT.py:191-199](), [MyTT.py:188-189](), [MyTT.py:240-242](), [MyTT.py:244-246](), [MyTT.py:253-255](), [MyTT.py:257-258]()

## Oscillators

Oscillators move between two extremes to indicate overbought or oversold conditions.

### RSI (Relative Strength Index)

Measures the magnitude of recent price changes to evaluate overbought or oversold conditions.

**Calculation:**
```
DIF = CLOSE - REF(CLOSE, 1)
RSI = SMA(MAX(DIF, 0), N) / SMA(ABS(DIF), N) * 100
```

**Parameters:**
- `CLOSE`: Price series
- `N`: Period (default: 24)

**Returns:**
- `RSI`: Relative Strength Index value

**Implementation:** [MyTT.py:154-156]()

### KDJ (Stochastic Oscillator)

A technical indicator used to analyze overbought or oversold conditions.

**Calculation:**
```
RSV = (CLOSE - LLV(LOW, N)) / (HHV(HIGH, N) - LLV(LOW, N)) * 100
K = EMA(RSV, (M1*2-1))
D = EMA(K, (M2*2-1))
J = K*3 - D*2
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`: RSV period (default: 9)
- `M1`, `M2`: Smoothing factors (defaults: 3, 3)

**Returns:**
- `K`, `D`, `J`: KDJ indicator lines

**Implementation:** [MyTT.py:149-152]()

### CCI (Commodity Channel Index)

Measures the current price level relative to an average price level over a given period.

**Calculation:**
```
TP = (HIGH + LOW + CLOSE) / 3
CCI = (TP - MA(TP, N)) / (0.015 * AVEDEV(TP, N))
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`: Period (default: 14)

**Returns:**
- `CCI`: Commodity Channel Index value

**Implementation:** [MyTT.py:180-182]()

### WR (Williams %R)

Shows the current closing price in relation to the high and low of the past N days.

**Calculation:**
```
WR = (HHV(HIGH, N) - CLOSE) / (HHV(HIGH, N) - LLV(LOW, N)) * 100
WR1 = (HHV(HIGH, N1) - CLOSE) / (HHV(HIGH, N1) - LLV(LOW, N1)) * 100
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`, `N1`: Periods (defaults: 10, 6)

**Returns:**
- `WR`, `WR1`: Williams %R values for different periods

**Implementation:** [MyTT.py:158-161]()

### PSY (Psychological Line)

Measures the ratio of rising periods to the total number of periods.

**Calculation:**
```
PSY = COUNT(CLOSE > REF(CLOSE, 1), N) / N * 100
PSYMA = MA(PSY, M)
```

**Parameters:**
- `CLOSE`: Price series
- `N`, `M`: Periods (defaults: 12, 6)

**Returns:**
- `PSY`: Psychological Line
- `PSYMA`: Smoothed Psychological Line

**Implementation:** [MyTT.py:175-178]()

### DPO (Detrended Price Oscillator)

Designed to remove trend from price to better identify cycles.

**Calculation:**
```
DPO = CLOSE - REF(MA(CLOSE, M1), M2)
MADPO = MA(DPO, M3)
```

**Parameters:**
- `CLOSE`: Price series
- `M1`, `M2`, `M3`: Periods (defaults: 20, 10, 6)

**Returns:**
- `DPO`: Detrended Price Oscillator
- `MADPO`: Smoothed DPO

**Implementation:** [MyTT.py:231-233]()

### BRAR (BR and AR)

Calculates BR (Buy Ratio) and AR (Activity Ratio) to measure market sentiment.

**Calculation:**
```
AR = SUM(HIGH - OPEN, M1) / SUM(OPEN - LOW, M1) * 100
BR = SUM(MAX(0, HIGH - REF(CLOSE, 1)), M1) / SUM(MAX(0, REF(CLOSE, 1) - LOW), M1) * 100
```

**Parameters:**
- `OPEN`, `CLOSE`, `HIGH`, `LOW`: Price series
- `M1`: Period (default: 26)

**Returns:**
- `AR`: Activity Ratio
- `BR`: Buy Ratio

**Implementation:** [MyTT.py:235-238]()

### ASI (Accumulative Swing Index)

A momentum indicator that shows the long-term trend of a security's price.

**Calculation:**
```
LC = REF(CLOSE, 1)
AA = ABS(HIGH - LC)
BB = ABS(LOW - LC)
CC = ABS(HIGH - REF(LOW, 1))
DD = ABS(LC - REF(OPEN, 1))
R = IF((AA > BB) & (AA > CC), AA + BB/2 + DD/4, IF((BB > CC) & (BB > AA), BB + AA/2 + DD/4, CC + DD/4))
X = (CLOSE - LC + (CLOSE - OPEN)/2 + LC - REF(OPEN, 1))
SI = 16 * X/R * MAX(AA, BB)
ASI = SUM(SI, M1)
ASIT = MA(ASI, M2)
```

**Parameters:**
- `OPEN`, `CLOSE`, `HIGH`, `LOW`: Price series
- `M1`, `M2`: Periods (defaults: 26, 10)

**Returns:**
- `ASI`: Accumulative Swing Index
- `ASIT`: Smoothed ASI

**Implementation:** [MyTT.py:268-274]()

Sources: [MyTT.py:154-156](), [MyTT.py:149-152](), [MyTT.py:180-182](), [MyTT.py:158-161](), [MyTT.py:175-178](), [MyTT.py:231-233](), [MyTT.py:235-238](), [MyTT.py:268-274]()

## Volatility Indicators

Volatility indicators measure the rate of price movement, regardless of direction.

### BOLL (Bollinger Bands)

Consists of a middle band and two outer bands that expand and contract based on volatility.

**Calculation:**
```
MID = MA(CLOSE, N)
UPPER = MID + STD(CLOSE, N) * P
LOWER = MID - STD(CLOSE, N) * P
```

**Parameters:**
- `CLOSE`: Price series
- `N`: Period (default: 20)
- `P`: Standard deviation factor (default: 2)

**Returns:**
- `UPPER`: Upper Bollinger Band
- `MID`: Middle Bollinger Band
- `LOWER`: Lower Bollinger Band

**Implementation:** [MyTT.py:169-173]()

### ATR (Average True Range)

Measures market volatility by decomposing the entire range of an asset price for that period.

**Calculation:**
```
TR = MAX(MAX((HIGH - LOW), ABS(REF(CLOSE, 1) - HIGH)), ABS(REF(CLOSE, 1) - LOW))
ATR = MA(TR, N)
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`: Period (default: 20)

**Returns:**
- `ATR`: Average True Range value

**Implementation:** [MyTT.py:184-186]()

### KTN (Keltner Channel)

A volatility-based envelope indicator that uses ATR to set channel width.

**Calculation:**
```
MID = EMA((HIGH + LOW + CLOSE) / 3, N)
ATRN = ATR(CLOSE, HIGH, LOW, M)
UPPER = MID + 2 * ATRN
LOWER = MID - 2 * ATRN
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`: EMA period (default: 20)
- `M`: ATR period (default: 10)

**Returns:**
- `UPPER`: Upper Keltner Channel
- `MID`: Middle Keltner Channel
- `LOWER`: Lower Keltner Channel

**Implementation:** [MyTT.py:205-209]()

### TAQ (Turtles' Trading Channel)

Represents the Turtle Trading Channel, commonly used in trend-following trading systems.

**Calculation:**
```
UP = HHV(HIGH, N)
DOWN = LLV(LOW, N)
MID = (UP + DOWN) / 2
```

**Parameters:**
- `HIGH`, `LOW`: Price series
- `N`: Period (default parameter position)

**Returns:**
- `UP`: Upper Channel
- `MID`: Middle Channel
- `DOWN`: Lower Channel

**Implementation:** [MyTT.py:201-203]()

### MASS (Mass Index)

Identifies trend reversals by measuring the narrowing and widening of the range between high and low prices.

**Calculation:**
```
MASS = SUM(MA(HIGH - LOW, N1) / MA(MA(HIGH - LOW, N1), N1), N2)
MA_MASS = MA(MASS, M)
```

**Parameters:**
- `HIGH`, `LOW`: Price series
- `N1`, `N2`, `M`: Periods (defaults: 9, 25, 6)

**Returns:**
- `MASS`: Mass Index
- `MA_MASS`: Smoothed Mass Index

**Implementation:** [MyTT.py:248-251]()

### XSII (XueSi Channel II)

A channel indicator based on dynamic moving averages.

**Calculation:**
```
AA = MA((2*CLOSE + HIGH + LOW)/4, 5)
TD1 = AA*N/100
TD2 = AA*(200-N)/100
CC = ABS((2*CLOSE + HIGH + LOW)/4 - MA(CLOSE, 20))/MA(CLOSE, 20)
DD = DMA(CLOSE, CC)
TD3 = (1+M/100)*DD
TD4 = (1-M/100)*DD
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`: Channel width parameter (default: 102)
- `M`: Percentage factor (default: 7)

**Returns:**
- `TD1`, `TD2`, `TD3`, `TD4`: Channel lines

**Implementation:** [MyTT.py:276-281]()

Sources: [MyTT.py:169-173](), [MyTT.py:184-186](), [MyTT.py:205-209](), [MyTT.py:201-203](), [MyTT.py:248-251](), [MyTT.py:276-281]()

## Volume Indicators

Volume indicators use volume data to confirm price movements.

### OBV (On-Balance Volume)

A technical trading momentum indicator that uses volume flow to predict changes in stock price.

**Calculation:**
```
OBV = SUM(IF(CLOSE > REF(CLOSE, 1), VOL, IF(CLOSE < REF(CLOSE, 1), -VOL, 0)), 0) / 10000
```

**Parameters:**
- `CLOSE`: Close price series
- `VOL`: Volume series

**Returns:**
- `OBV`: On-Balance Volume value

**Implementation:** [MyTT.py:260-261]()

### MFI (Money Flow Index)

A technical oscillator that uses price and volume to identify overbought or oversold conditions.

**Calculation:**
```
TYP = (HIGH + LOW + CLOSE) / 3
V1 = SUM(IF(TYP > REF(TYP, 1), TYP * VOL, 0), N) / SUM(IF(TYP < REF(TYP, 1), TYP * VOL, 0), N)
MFI = 100 - (100 / (1 + V1))
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`, `VOL`: Price and volume series
- `N`: Period (default: 14)

**Returns:**
- `MFI`: Money Flow Index value

**Implementation:** [MyTT.py:263-266]()

### VR (Volume Ratio)

Shows the ratio of rising volume to falling volume.

**Calculation:**
```
LC = REF(CLOSE, 1)
VR = SUM(IF(CLOSE > LC, VOL, 0), M1) / SUM(IF(CLOSE <= LC, VOL, 0), M1) * 100
```

**Parameters:**
- `CLOSE`: Close price series
- `VOL`: Volume series
- `M1`: Period (default: 26)

**Returns:**
- `VR`: Volume Ratio value

**Implementation:** [MyTT.py:217-219]()

### EMV (Ease of Movement)

Relates an asset's price change to its volume, emphasizing the relationship between the two.

**Calculation:**
```
VOLUME = MA(VOL, N) / VOL
MID = 100 * (HIGH + LOW - REF(HIGH + LOW, 1)) / (HIGH + LOW)
EMV = MA(MID * VOLUME * (HIGH - LOW) / MA(HIGH - LOW, N), N)
MAEMV = MA(EMV, M)
```

**Parameters:**
- `HIGH`, `LOW`, `VOL`: Price and volume series
- `N`, `M`: Periods (defaults: 14, 9)

**Returns:**
- `EMV`: Ease of Movement Value
- `MAEMV`: Smoothed EMV

**Implementation:** [MyTT.py:225-228]()

### CR (Capacity Ratio)

A momentum indicator that measures the strength of buying and selling pressure.

**Calculation:**
```
MID = REF(HIGH + LOW + CLOSE, 1) / 3
CR = SUM(MAX(0, HIGH - MID), N) / SUM(MAX(0, MID - LOW), N) * 100
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`: Period (default: 20)

**Returns:**
- `CR`: Capacity Ratio value

**Implementation:** [MyTT.py:221-223]()

Sources: [MyTT.py:260-261](), [MyTT.py:263-266](), [MyTT.py:217-219](), [MyTT.py:225-228](), [MyTT.py:221-223]()

## Using Technical Indicators

### Data Preparation

To use the technical indicators in MyTT, first prepare your price data:

```python
from MyTT import *

# Extract price arrays from your DataFrame
CLOSE = df.close.values  # NumPy array of close prices
HIGH = df.high.values
LOW = df.low.values
OPEN = df.open.values
VOL = df.volume.values  # Volume data
```

### Calculation Example

```python
# Calculate MACD indicator
DIF, DEA, MACD = MACD(CLOSE)

# Calculate KDJ indicator
K, D, J = KDJ(CLOSE, HIGH, LOW)

# Calculate Bollinger Bands
UPPER, MID, LOWER = BOLL(CLOSE)

# Print the most recent values
print(f"MACD: DIF={DIF[-1]:.2f}, DEA={DEA[-1]:.2f}, MACD={MACD[-1]:.2f}")
print(f"KDJ: K={K[-1]:.2f}, D={D[-1]:.2f}, J={J[-1]:.2f}")
print(f"BOLL: UPPER={UPPER[-1]:.2f}, MID={MID[-1]:.2f}, LOWER={LOWER[-1]:.2f}")
```

### Trading Signal Example

```python
# Generate buy/sell signals using MACD and RSI
DIF, DEA, MACD = MACD(CLOSE)
RSI_VALUE = RSI(CLOSE)

# Buy when MACD crosses above signal line and RSI is below 30 (oversold)
BUY_SIGNAL = CROSS(DIF, DEA) & (RSI_VALUE < 30)

# Sell when MACD crosses below signal line and RSI is above 70 (overbought)
SELL_SIGNAL = CROSS(DEA, DIF) & (RSI_VALUE > 70)

# Count recent signals
RECENT_BUY = COUNT(BUY_SIGNAL, 5)  # Number of buy signals in last 5 periods
RECENT_SELL = COUNT(SELL_SIGNAL, 5)  # Number of sell signals in last 5 periods
```

### Indicator Visualization Framework

```mermaid
flowchart LR
    subgraph "Data Source"
        data["Price & Volume Data"]
    end
    
    subgraph "Indicator Calculation"
        calc["MyTT Indicators<br>MACD(), RSI(), BOLL(), etc."]
    end
    
    subgraph "Applications"
        vis["Visualization<br>Charts & Plots"]
        sig["Signal Generation<br>Buy/Sell Signals"]
        anal["Technical Analysis<br>Market Condition Assessment"]
    end
    
    data --> calc
    calc --> vis
    calc --> sig
    calc --> anal
```

Sources: [README.md:49-61](), [MyTT.py:143-147](), [MyTT.py:154-156](), [MyTT.py:169-173]()

For more detailed information about specific indicators and their implementation, you can explore the source code in MyTT.py or refer to the detailed category pages: [Trend Indicators](#3.1), [Oscillators](#3.2), [Volatility Indicators](#3.3), and [Volume Indicators](#3.4).

---

# Page: Trend Indicators

# Trend Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the trend indicators implemented in the MyTT library. Trend indicators help traders identify and measure the direction and strength of price movements in financial markets. Unlike oscillators ([Oscillators](#3.2)) or volatility indicators ([Volatility Indicators](#3.3)), trend indicators primarily focus on determining the overall direction of market movement over time.

Sources: [MyTT.py:143-143]()

## Overview of Trend Indicators

The MyTT library implements several common trend indicators that are compatible with Chinese trading platforms like 通达信 (TongDaXin) and 同花顺 (TongHuaShun). These indicators follow a consistent implementation pattern, using the core Level 0 and Level 1 functions described in [Core Library Architecture](#2).

### Available Trend Indicators

| Indicator | Function | Description | Implementation |
|-----------|----------|-------------|----------------|
| MACD | `MACD(CLOSE, SHORT, LONG, M)` | Moving Average Convergence Divergence | [MyTT.py:144-147]() |
| DMI | `DMI(CLOSE, HIGH, LOW, M1, M2)` | Directional Movement Index | [MyTT.py:191-199]() |
| BIAS | `BIAS(CLOSE, L1, L2, L3)` | Bias Ratio | [MyTT.py:163-167]() |
| TRIX | `TRIX(CLOSE, M1, M2)` | Triple Exponential Moving Average | [MyTT.py:211-215]() |
| EXPMA | `EXPMA(CLOSE, N1, N2)` | Exponential Moving Average | [MyTT.py:257-258]() |
| DFMA | `DFMA(CLOSE, N1, N2, M)` | Difference of Moving Averages | [MyTT.py:240-242]() |
| MTM | `MTM(CLOSE, N, M)` | Momentum | [MyTT.py:244-246]() |
| ROC | `ROC(CLOSE, N, M)` | Rate of Change | [MyTT.py:253-255]() |

Sources: [MyTT.py:144-258]()

## System Architecture for Trend Indicators

### Trend Indicators in MyTT Architecture

```mermaid
flowchart TD
    subgraph "Input Data"
        PRICE["Price Data"]
    end

    subgraph "Level 0 Core Functions"
        MA["MA()"]
        EMA["EMA()"]
        REF["REF()"]
        SUM["SUM()"]
    end

    subgraph "Level 1 Functions"
        CROSS["CROSS()"]
    end

    subgraph "Level 2: Trend Indicators"
        MACD["MACD(CLOSE,SHORT,LONG,M)"]
        DMI["DMI(CLOSE,HIGH,LOW,M1,M2)"]
        BIAS["BIAS(CLOSE,L1,L2,L3)"]
        TRIX["TRIX(CLOSE,M1,M2)"]
        EXPMA["EXPMA(CLOSE,N1,N2)"]
        DFMA["DFMA(CLOSE,N1,N2,M)"]
        MTM["MTM(CLOSE,N,M)"]
        ROC["ROC(CLOSE,N,M)"]
    end

    PRICE --> Level 0 Core Functions
    Level 0 Core Functions --> Level 1 Functions
    Level 0 Core Functions --> Level 2: Trend Indicators
    Level 1 Functions --> Level 2: Trend Indicators
```

Sources: [MyTT.py:20-143](), [MyTT.py:144-258]()

### Trend Indicator Calculation Flow

```mermaid
flowchart LR
    subgraph "Input Processing"
        CLOSE["CLOSE Price"]
        HIGH["HIGH Price"]
        LOW["LOW Price"]
        Parameters["Indicator Parameters"]
    end

    subgraph "Calculation Layer"
        MovingAverages["Moving Averages<br>MA(), EMA(), SMA()"]
        DiffOperations["Differential Operations<br>DIFF(), REF()"]
        AggOperations["Aggregation Operations<br>SUM(), STD()"]
    end

    subgraph "Output"
        SignalLines["Signal Lines"]
        TrendDirection["Trend Direction"]
        CrossoverPoints["Crossover Points"]
    end

    CLOSE --> MovingAverages
    HIGH --> AggOperations
    LOW --> AggOperations
    Parameters --> MovingAverages
    Parameters --> DiffOperations
    Parameters --> AggOperations

    MovingAverages --> SignalLines
    DiffOperations --> TrendDirection
    AggOperations --> SignalLines
    MovingAverages --> CrossoverPoints
    DiffOperations --> CrossoverPoints
```

Sources: [MyTT.py:20-92](), [MyTT.py:144-258]()

## Detailed Trend Indicator Explanations

### MACD (Moving Average Convergence Divergence)

The MACD is one of the most popular trend indicators, consisting of three components:
- DIF (Difference Line): The difference between fast and slow EMA
- DEA (Signal Line): EMA of the DIF
- MACD (Histogram): Amplified difference between DIF and DEA

```mermaid
flowchart TD
    CLOSE["CLOSE Price"]
    SHORT_EMA["EMA(CLOSE, SHORT)"]
    LONG_EMA["EMA(CLOSE, LONG)"]
    DIF["DIF = SHORT_EMA - LONG_EMA"]
    DEA["DEA = EMA(DIF, M)"]
    MACD_LINE["MACD = (DIF-DEA)*2"]
    
    CLOSE --> SHORT_EMA
    CLOSE --> LONG_EMA
    SHORT_EMA --> DIF
    LONG_EMA --> DIF
    DIF --> DEA
    DIF --> MACD_LINE
    DEA --> MACD_LINE
```

**Implementation:**
```
def MACD(CLOSE,SHORT=12,LONG=26,M=9):
    DIF = EMA(CLOSE,SHORT)-EMA(CLOSE,LONG)
    DEA = EMA(DIF,M)
    MACD=(DIF-DEA)*2
    return RD(DIF),RD(DEA),RD(MACD)
```

**Parameters:**
- `CLOSE`: Closing price series
- `SHORT`: Short-term EMA period (default: 12)
- `LONG`: Long-term EMA period (default: 26) 
- `M`: Signal line EMA period (default: 9)

**Return Values:**
- `DIF`: Difference line (SHORT EMA - LONG EMA)
- `DEA`: Signal line (EMA of DIF)
- `MACD`: Histogram value ((DIF-DEA)*2)

Sources: [MyTT.py:144-147](), [MyTT.py:66-67]()

### DMI (Directional Movement Index)

The DMI indicator measures the strength of a trend. It consists of four components:
- PDI (Plus Directional Indicator): Measures upward price movement
- MDI (Minus Directional Indicator): Measures downward price movement
- ADX (Average Directional Index): Measures trend strength
- ADXR (Average Directional Index Rating): Smoothed ADX

```mermaid
flowchart TD
    INPUTS["CLOSE, HIGH, LOW"]
    TR["True Range Calculation"]
    HD["HIGH - REF(HIGH, 1)"]
    LD["REF(LOW, 1) - LOW"]
    DMP["Directional Movement Plus"]
    DMM["Directional Movement Minus"]
    PDI["PDI = DMP*100/TR"]
    MDI["MDI = DMM*100/TR"]
    ADX["ADX = MA(ABS(MDI-PDI)/(PDI+MDI)*100, M2)"]
    ADXR["ADXR = (ADX + REF(ADX, M2))/2"]
    
    INPUTS --> TR
    INPUTS --> HD
    INPUTS --> LD
    HD --> DMP
    LD --> DMM
    TR --> PDI
    TR --> MDI
    DMP --> PDI
    DMM --> MDI
    PDI --> ADX
    MDI --> ADX
    ADX --> ADXR
```

**Implementation:**
```
def DMI(CLOSE,HIGH,LOW,M1=14,M2=6):
    TR = SUM(MAX(MAX(HIGH - LOW, ABS(HIGH - REF(CLOSE, 1))), ABS(LOW - REF(CLOSE, 1))), M1)
    HD = HIGH - REF(HIGH, 1)
    LD = REF(LOW, 1) - LOW
    DMP = SUM(IF((HD > 0) & (HD > LD), HD, 0), M1)
    DMM = SUM(IF((LD > 0) & (LD > HD), LD, 0), M1)
    PDI = DMP * 100 / TR
    MDI = DMM * 100 / TR
    ADX = MA(ABS(MDI - PDI) / (PDI + MDI) * 100, M2)
    ADXR = (ADX + REF(ADX, M2)) / 2
    return PDI, MDI, ADX, ADXR
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price data series
- `M1`: DI calculation period (default: 14)
- `M2`: ADX smoothing period (default: 6)

**Return Values:**
- `PDI`: Plus Directional Indicator
- `MDI`: Minus Directional Indicator
- `ADX`: Average Directional Index
- `ADXR`: Average Directional Index Rating

Sources: [MyTT.py:191-199](), [MyTT.py:36-37](), [MyTT.py:31-33](), [MyTT.py:45-46]()

### BIAS (Bias Ratio)

The BIAS indicator measures the percentage deviation of the current price from its moving average, identifying overbought or oversold conditions.

```mermaid
flowchart TD
    CLOSE["CLOSE Price"]
    MA1["MA(CLOSE, L1)"]
    MA2["MA(CLOSE, L2)"]
    MA3["MA(CLOSE, L3)"]
    BIAS1["BIAS1 = (CLOSE-MA1)/MA1*100"]
    BIAS2["BIAS2 = (CLOSE-MA2)/MA2*100"]
    BIAS3["BIAS3 = (CLOSE-MA3)/MA3*100"]
    
    CLOSE --> MA1
    CLOSE --> MA2
    CLOSE --> MA3
    CLOSE --> BIAS1
    CLOSE --> BIAS2
    CLOSE --> BIAS3
    MA1 --> BIAS1
    MA2 --> BIAS2
    MA3 --> BIAS3
```

**Implementation:**
```
def BIAS(CLOSE,L1=6, L2=12, L3=24):
    BIAS1 = (CLOSE - MA(CLOSE, L1)) / MA(CLOSE, L1) * 100
    BIAS2 = (CLOSE - MA(CLOSE, L2)) / MA(CLOSE, L2) * 100
    BIAS3 = (CLOSE - MA(CLOSE, L3)) / MA(CLOSE, L3) * 100
    return RD(BIAS1), RD(BIAS2), RD(BIAS3)
```

**Parameters:**
- `CLOSE`: Closing price series
- `L1`, `L2`, `L3`: Moving average periods (defaults: 6, 12, 24)

**Return Values:**
- `BIAS1`, `BIAS2`, `BIAS3`: Percentage deviations from respective moving averages

Sources: [MyTT.py:163-167](), [MyTT.py:63-64]()

### TRIX (Triple Exponential Moving Average)

TRIX is a momentum oscillator that shows the percentage rate of change of a triple-smoothed exponential moving average.

```mermaid
flowchart TD
    CLOSE["CLOSE Price"]
    EMA1["First EMA(CLOSE, M1)"]
    EMA2["Second EMA(EMA1, M1)"]
    EMA3["Triple EMA(EMA2, M1)"]
    TRIX_LINE["TRIX = (TR-REF(TR,1))/REF(TR,1)*100"]
    TRMA["TRMA = MA(TRIX, M2)"]
    
    CLOSE --> EMA1
    EMA1 --> EMA2
    EMA2 --> EMA3
    EMA3 --> TRIX_LINE
    TRIX_LINE --> TRMA
```

**Implementation:**
```
def TRIX(CLOSE,M1=12, M2=20):
    TR = EMA(EMA(EMA(CLOSE, M1), M1), M1)
    TRIX = (TR - REF(TR, 1)) / REF(TR, 1) * 100
    TRMA = MA(TRIX, M2)
    return TRIX, TRMA
```

**Parameters:**
- `CLOSE`: Closing price series
- `M1`: EMA period (default: 12)
- `M2`: Signal line period (default: 20)

**Return Values:**
- `TRIX`: TRIX line
- `TRMA`: Signal line (MA of TRIX)

Sources: [MyTT.py:211-215](), [MyTT.py:66-67](), [MyTT.py:36-37](), [MyTT.py:63-64]()

### DFMA (Difference of Moving Averages)

DFMA (also called DMA in some platforms) shows the difference between two moving averages of different periods.

```mermaid
flowchart TD
    CLOSE["CLOSE Price"]
    MA1["MA(CLOSE, N1)"]
    MA2["MA(CLOSE, N2)"]
    DIF["DIF = MA1 - MA2"]
    DIFMA["DIFMA = MA(DIF, M)"]
    
    CLOSE --> MA1
    CLOSE --> MA2
    MA1 --> DIF
    MA2 --> DIF
    DIF --> DIFMA
```

**Implementation:**
```
def DFMA(CLOSE,N1=10,N2=50,M=10):
    DIF=MA(CLOSE,N1)-MA(CLOSE,N2)
    DIFMA=MA(DIF,M)
    return DIF,DIFMA
```

**Parameters:**
- `CLOSE`: Closing price series
- `N1`: Short-term MA period (default: 10)
- `N2`: Long-term MA period (default: 50)
- `M`: Signal line MA period (default: 10)

**Return Values:**
- `DIF`: Difference between two moving averages
- `DIFMA`: Signal line (MA of DIF)

Sources: [MyTT.py:240-242](), [MyTT.py:63-64]()

### MTM (Momentum)

MTM measures the change in price over a specific period, providing insights into market momentum.

```mermaid
flowchart TD
    CLOSE["CLOSE Price"]
    REF_CLOSE["REF(CLOSE, N)"]
    MTM_LINE["MTM = CLOSE - REF_CLOSE"]
    MTMMA["MTMMA = MA(MTM, M)"]
    
    CLOSE --> MTM_LINE
    REF_CLOSE --> MTM_LINE
    MTM_LINE --> MTMMA
```

**Implementation:**
```
def MTM(CLOSE,N=12,M=6):
    MTM=CLOSE-REF(CLOSE,N)
    MTMMA=MA(MTM,M)
    return MTM,MTMMA
```

**Parameters:**
- `CLOSE`: Closing price series
- `N`: Momentum period (default: 12)
- `M`: Signal line MA period (default: 6)

**Return Values:**
- `MTM`: Momentum line
- `MTMMA`: Signal line (MA of MTM)

Sources: [MyTT.py:244-246](), [MyTT.py:36-37](), [MyTT.py:63-64]()

### ROC (Rate of Change)

ROC calculates the percentage change in price over a specific period, quantifying momentum as a percentage.

```mermaid
flowchart TD
    CLOSE["CLOSE Price"]
    REF_CLOSE["REF(CLOSE, N)"]
    ROC_LINE["ROC = 100*(CLOSE-REF_CLOSE)/REF_CLOSE"]
    MAROC["MAROC = MA(ROC, M)"]
    
    CLOSE --> ROC_LINE
    REF_CLOSE --> ROC_LINE
    ROC_LINE --> MAROC
```

**Implementation:**
```
def ROC(CLOSE,N=12,M=6):
    ROC=100*(CLOSE-REF(CLOSE,N))/REF(CLOSE,N)
    MAROC=MA(ROC,M)
    return ROC,MAROC
```

**Parameters:**
- `CLOSE`: Closing price series
- `N`: ROC period (default: 12)
- `M`: Signal line MA period (default: 6)

**Return Values:**
- `ROC`: Rate of Change line
- `MAROC`: Signal line (MA of ROC)

Sources: [MyTT.py:253-255](), [MyTT.py:36-37](), [MyTT.py:63-64]()

### EXPMA (Exponential Moving Average)

EXPMA provides two exponential moving averages of different periods for trend analysis.

```mermaid
flowchart TD
    CLOSE["CLOSE Price"]
    EMA1["EMA(CLOSE, N1)"]
    EMA2["EMA(CLOSE, N2)"]
    
    CLOSE --> EMA1
    CLOSE --> EMA2
```

**Implementation:**
```
def EXPMA(CLOSE,N1=12,N2=50):
    return EMA(CLOSE,N1),EMA(CLOSE,N2)
```

**Parameters:**
- `CLOSE`: Closing price series
- `N1`: Short-term EMA period (default: 12)
- `N2`: Long-term EMA period (default: 50)

**Return Values:**
- Two EMA lines with different periods

Sources: [MyTT.py:257-258](), [MyTT.py:66-67]()

## Relationships Between Trend Indicators

```mermaid
flowchart TD
    subgraph "Moving Average Based"
        MACD["MACD<br>Trending Direction & Momentum"]
        EXPMA["EXPMA<br>Price Smoothing"]
        DFMA["DFMA<br>MA Differences"]
        TRIX["TRIX<br>Triple Smoothed Momentum"]
    end
    
    subgraph "Price Comparison Based"
        BIAS["BIAS<br>Price Deviation from MA"]
        MTM["MTM<br>Absolute Price Change"]
        ROC["ROC<br>Percentage Price Change"]
    end
    
    subgraph "Complex Multi-factor"
        DMI["DMI<br>Trend Direction & Strength"]
    end

    MACD --- EXPMA
    MACD --- DFMA
    EXPMA --- TRIX
    TRIX --- DFMA
    
    MTM --- ROC
    BIAS --- ROC
    
    DMI --- MACD
    DMI --- ROC
```

Sources: [MyTT.py:144-258]()

## Usage Guidelines

When using trend indicators from the MyTT library, consider the following:

1. **Input Data Format**: All trend indicators accept numpy arrays or pandas Series as inputs.

2. **Indicator Integration**: 
   ```python
   import numpy as np
   from MyTT import *
   
   # Example price data
   CLOSE = np.array([...])  # Closing prices
   HIGH = np.array([...])   # High prices
   LOW = np.array([...])    # Low prices
   
   # Calculate trend indicators
   dif, dea, macd = MACD(CLOSE)
   bias1, bias2, bias3 = BIAS(CLOSE)
   ```

3. **Indicator Combinations**: For more robust trend analysis, consider using multiple indicators:
   - MACD + DMI: Confirms trend direction and strength
   - BIAS + ROC: Identifies overbought/oversold conditions with momentum
   - EXPMA + TRIX: Provides trend direction with reduced noise

4. **Performance Considerations**: All trend indicators in MyTT are implemented using vectorized operations through NumPy and pandas, ensuring efficient calculations even with large datasets.

Sources: [MyTT.py:16-19](), [MyTT.py:143-258]()

---

# Page: Oscillators

# Oscillators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)

</details>



Oscillators are technical indicators that fluctuate within a bounded range, helping traders identify overbought and oversold conditions in financial markets. This page documents the oscillator indicators implemented in the MyTT library, their purpose, implementation details, and usage patterns. For information about trend indicators, see [Trend Indicators](#3.1).

## Overview

Oscillators in MyTT are Level 2 technical indicators built on top of the library's Level 0 and Level 1 functions. Unlike trend indicators that follow the price direction, oscillators measure the momentum and strength of price movements relative to their own historical values, typically within a fixed range.

```mermaid
flowchart TD
    subgraph "Level 0: Core Functions"
        direction LR
        L0A["REF"]
        L0B["ABS"]
        L0C["MAX/MIN"]
        L0D["SMA/EMA"]
        L0E["HHV/LLV"]
    end

    subgraph "Level 1: Application Functions"
        direction LR
        L1A["CROSS"]
        L1B["COUNT"]
    end

    subgraph "Level 2: Oscillators"
        direction LR
        RSI["RSI"]
        KDJ["KDJ"]
        CCI["CCI"]
        WR["WR"]
        MFI["MFI"]
    end

    L0A --> RSI & KDJ & CCI & WR & MFI
    L0B --> RSI & CCI
    L0C --> RSI & KDJ & WR & MFI
    L0D --> RSI & KDJ & CCI
    L0E --> KDJ & WR
    
    L1A -.-> "Signal Generation"
    L1B -.-> "Signal Generation"
```

Sources: [MyTT.py:16-18](), [MyTT.py:143-144]()

## Key Characteristics of Oscillators

Oscillators in MyTT share several common characteristics:

1. They typically oscillate between fixed values or around a centerline
2. They help identify overbought/oversold conditions
3. They can signal potential price reversals
4. They work best in range-bound (sideways) markets

The following table summarizes the oscillators available in MyTT:

| Oscillator | Function | Range | Overbought | Oversold | Primary Use |
|------------|----------|-------|------------|----------|-------------|
| RSI | `RSI(CLOSE, N)` | 0-100 | >70 | <30 | Momentum strength |
| KDJ | `KDJ(CLOSE,HIGH,LOW, N,M1,M2)` | Typically 0-100 | K,D > 80 | K,D < 20 | Momentum and trend |
| CCI | `CCI(CLOSE,HIGH,LOW, N)` | Typically ±100 | >100 | <-100 | Price deviation |
| Williams %R | `WR(CLOSE,HIGH,LOW, N,N1)` | 0-100 | >80 | <20 | Momentum reversal |
| MFI | `MFI(CLOSE,HIGH,LOW,VOL, N)` | 0-100 | >80 | <20 | Volume-adjusted momentum |

Sources: [MyTT.py:149-182](), [MyTT.py:263-266]()

## Implemented Oscillators

### RSI (Relative Strength Index)

The Relative Strength Index measures the speed and change of price movements, indicating momentum, overbought, and oversold conditions.

```mermaid
flowchart TD
    CLOSE["CLOSE Price"] --> DIFF["Calculate Price Changes<br>DIF = CLOSE - REF(CLOSE,1)"]
    DIFF --> UP["Calculate Upward Changes<br>MAX(DIF,0)"]
    DIFF --> DOWN["Calculate Downward Changes<br>ABS(DIF)"]
    UP --> SMA_UP["Average Upward Changes<br>SMA(UP,N)"]
    DOWN --> SMA_DOWN["Average Downward Changes<br>SMA(DOWN,N)"]
    SMA_UP & SMA_DOWN --> RS["Calculate Relative Strength<br>RS = SMA_UP / SMA_DOWN"]
    RS --> RSI["RSI = RS * 100"]
```

**Implementation Details:**
- Function: `RSI(CLOSE, N=24)`
- Default period: 24 days
- Range: 0-100, with values above 70 indicating overbought and below 30 indicating oversold
- Uses `SMA` for calculating average gains and losses

Sources: [MyTT.py:154-156]()

### KDJ Indicator

The KDJ indicator (also known as the Stochastic Oscillator) is a versatile momentum indicator that shows the relationship between closing price and its high-low range over a period.

```mermaid
flowchart TD
    INPUT["CLOSE, HIGH, LOW Prices"] --> RSV["Calculate RSV<br>(CLOSE-LLV(LOW,N))/(HHV(HIGH,N)-LLV(LOW,N))*100"]
    RSV --> K["K Value<br>EMA(RSV, M1*2-1)"]
    K --> D["D Value<br>EMA(K, M2*2-1)"]
    K & D --> J["J Value<br>3*K - 2*D"]
```

**Implementation Details:**
- Function: `KDJ(CLOSE,HIGH,LOW, N=9,M1=3,M2=3)`
- Parameters:
  - N=9: Look-back period for highest high and lowest low
  - M1=3, M2=3: Smoothing factors for K and D lines
- Returns three components: K, D, and J
- K and D typically range from 0 to 100
- J can exceed this range, amplifying signals

Sources: [MyTT.py:149-152]()

### CCI (Commodity Channel Index)

The Commodity Channel Index measures the current price level relative to an average price level over a given period, helping identify cyclical trends.

```mermaid
flowchart TD
    INPUT["CLOSE, HIGH, LOW Prices"] --> TP["Calculate Typical Price<br>TP = (HIGH + LOW + CLOSE)/3"]
    TP --> MATP["Moving Average of Typical Price<br>MA(TP,N)"]
    TP & MATP --> DEV["Mean Deviation<br>AVEDEV(TP,N)"]
    TP & MATP & DEV --> CCI["CCI = (TP - MA(TP,N))/(0.015 * AVEDEV(TP,N))"]
```

**Implementation Details:**
- Function: `CCI(CLOSE,HIGH,LOW, N=14)`
- Default period: 14 days
- Typical range: -100 to +100, though values can exceed this range
- Values above +100 suggest overbought conditions, while values below -100 suggest oversold conditions
- Uses typical price and mean deviation in its calculation

Sources: [MyTT.py:180-182]()

### Williams %R

Williams %R is a momentum oscillator that measures overbought and oversold levels, similar to the Stochastic oscillator but with an inverted scale.

```mermaid
flowchart TD
    INPUT["CLOSE, HIGH, LOW Prices"] --> HH["Highest High<br>HHV(HIGH,N)"]
    INPUT --> LL["Lowest Low<br>LLV(LOW,N)"]
    CLOSE & HH & LL --> WR["WR = (HHV(HIGH,N) - CLOSE) / (HHV(HIGH,N) - LLV(LOW,N)) * 100"]
    CLOSE & HH & LL --> WR1["WR1 = (HHV(HIGH,N1) - CLOSE) / (HHV(HIGH,N1) - LLV(LOW,N1)) * 100"]
```

**Implementation Details:**
- Function: `WR(CLOSE, HIGH, LOW, N=10, N1=6)`
- Parameters:
  - N=10: Primary look-back period
  - N1=6: Secondary look-back period for the faster WR line
- Returns two components: WR and WR1
- Range: 0-100, with values above 80 indicating oversold and below 20 indicating overbought (inverted scale)
- Provides two timeframes for comparison (N and N1)

Sources: [MyTT.py:158-161]()

### MFI (Money Flow Index)

The Money Flow Index is a volume-weighted relative strength index that measures buying and selling pressure through analyzing both price and volume.

```mermaid
flowchart TD
    INPUT["CLOSE, HIGH, LOW, VOL"] --> TP["Calculate Typical Price<br>TP = (HIGH + LOW + CLOSE)/3"]
    TP --> DIFF["Compare with Previous Period<br>TYP > REF(TYP,1)"]
    DIFF & TP & VOL --> POS["Positive Money Flow<br>SUM(IF(TYP>REF(TYP,1), TYP*VOL, 0), N)"]
    DIFF & TP & VOL --> NEG["Negative Money Flow<br>SUM(IF(TYP<REF(TYP,1), TYP*VOL, 0), N)"]
    POS & NEG --> RATIO["Money Flow Ratio<br>V1 = POS/NEG"]
    RATIO --> MFI["MFI = 100 - (100/(1+V1))"]
```

**Implementation Details:**
- Function: `MFI(CLOSE,HIGH,LOW,VOL, N=14)`
- Default period: 14 days
- Range: 0-100, with values above 80 indicating overbought and below 20 indicating oversold
- Incorporates volume data, unlike RSI which only uses price
- Considered "volume-weighted RSI"

Sources: [MyTT.py:263-266]()

## Oscillator Signal Generation

Oscillators can generate various trading signals based on their values and movements:

```mermaid
flowchart TD
    subgraph "Oscillator Signals"
        direction TB
        S1["Overbought/Oversold"]
        S2["Centerline Crossovers"]
        S3["Divergence"]
        S4["Failure Swings"]
    end

    subgraph "Implementation Methods"
        direction TB
        M1["Direct Threshold Comparison<br>RSI > 70 || RSI < 30"]
        M2["Crossover Detection<br>CROSS(RSI, 30)"]
        M3["Slope Analysis<br>RSI > REF(RSI,1)"]
        M4["Pattern Recognition<br>Complex logic"]
    end

    S1 --> M1
    S2 --> M2
    S3 --> M3 & M4
    S4 --> M4

    M1 & M2 & M3 & M4 --> TRADE["Trading Decision"]
```

Sources: [MyTT.py:120-124]()

## Usage Examples

The following examples demonstrate how to generate signals using oscillators in MyTT:

1. **Overbought/Oversold Signal**
   ```python
   # Identify oversold conditions using RSI
   buy_signal = RSI(CLOSE, 14) < 30
   
   # Identify overbought conditions using RSI
   sell_signal = RSI(CLOSE, 14) > 70
   ```

2. **KDJ Crossover Signal**
   ```python
   # Generate buy signal when K crosses above D
   K, D, J = KDJ(CLOSE, HIGH, LOW)
   buy_signal = CROSS(K, D)
   
   # Generate sell signal when K crosses below D
   sell_signal = CROSS(D, K)
   ```

3. **Combined Oscillator Strategy**
   ```python
   # Combined strategy using RSI and CCI
   rsi_signal = RSI(CLOSE, 14) < 30
   cci_signal = CCI(CLOSE, HIGH, LOW, 20) < -100
   strong_buy_signal = rsi_signal & cci_signal
   ```

## Considerations for Using Oscillators

- Oscillators perform best in range-bound markets and may give false signals in strongly trending markets
- Consider using oscillators in conjunction with trend indicators for better results
- Divergence between price and oscillator can be a powerful signal but requires careful interpretation
- Most oscillators are based on similar mathematical principles but have different sensitivities and characteristics

For more detailed information on implementing trading strategies with these oscillators, see [Creating Trading Signals](#4.2).

Sources: [MyTT.py:149-182](), [MyTT.py:263-266]()

---

# Page: Volatility Indicators

# Volatility Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)

</details>



## Purpose and Scope

This document details the volatility indicators implemented in the MyTT library. Volatility indicators measure the rate and magnitude of price changes, helping traders identify potential market reversals, breakouts, and periods of consolidation. Unlike trend indicators ([Trend Indicators](#3.1)) or oscillators ([Oscillators](#3.2)), volatility indicators focus specifically on measuring the degree of price variation over time, regardless of direction.

The MyTT library implements three primary volatility indicators:
- Bollinger Bands (BOLL)
- Average True Range (ATR)
- Keltner Channels (KTN)

Sources: [MyTT.py:169-173](), [MyTT.py:184-186](), [MyTT.py:205-209]()

## Volatility Indicators in MyTT Hierarchy

Volatility indicators are part of the Level 2 technical indicators in the MyTT library, building upon Level 0 core functions and Level 1 application functions.

```mermaid
flowchart TD
    subgraph "Level 0: Core Functions"
        MA["MA() - Moving Average"]
        STD["STD() - Standard Deviation"]
        EMA["EMA() - Exponential MA"]
        ABS["ABS() - Absolute Value"]
        MAX["MAX() - Maximum Value"]
        REF["REF() - Reference Prior Value"]
    end

    subgraph "Level 2: Volatility Indicators"
        BOLL["BOLL() - Bollinger Bands"]
        ATR["ATR() - Average True Range"]
        KTN["KTN() - Keltner Channels"]
    end

    MA --> BOLL
    STD --> BOLL
    MAX --> ATR
    ABS --> ATR
    REF --> ATR
    MA --> ATR
    EMA --> KTN
    ATR --> KTN
```

Sources: [MyTT.py:16-18](), [MyTT.py:143-144]()

## Bollinger Bands (BOLL)

Bollinger Bands are a volatility indicator consisting of three lines:
- A middle band (typically a 20-period simple moving average)
- An upper band (middle band + a multiple of standard deviation)
- A lower band (middle band - a multiple of standard deviation)

### Implementation

```mermaid
flowchart LR
    CLOSE["Price Series (CLOSE)"] --> MA
    CLOSE --> STD
    MA["MA(CLOSE, N)"] --> MID["Middle Band"]
    STD["STD(CLOSE, N)"] --> MULT["Multiply by P"]
    MID --> UPPER["Upper Band = MID + STD*P"]
    MID --> LOWER["Lower Band = MID - STD*P"]
    MULT --> UPPER
    MULT --> LOWER
```

The BOLL function in MyTT calculates Bollinger Bands with the following parameters:
- `CLOSE`: Price series (typically closing prices)
- `N`: Period for the moving average and standard deviation calculation (default: 20)
- `P`: Number of standard deviations (default: 2)

The implementation calculates:
1. The middle band (MID) as a simple moving average of prices
2. The upper band as MID plus P standard deviations
3. The lower band as MID minus P standard deviations

Sources: [MyTT.py:169-173]()

### Usage and Interpretation

- Wide bands indicate high volatility, narrow bands indicate low volatility
- Price touching or exceeding bands may indicate overbought or oversold conditions
- Prices tend to return to the middle band during consolidation periods
- "Band squeeze" (very narrow bands) often precedes significant price movements

## Average True Range (ATR)

Average True Range measures market volatility by averaging the true range over a specified period. Unlike standard range (high-low), true range accounts for gaps between trading sessions.

### Implementation

```mermaid
flowchart TD
    HIGH["HIGH Price Series"] --> TR1["HIGH - LOW"]
    LOW["LOW Price Series"] --> TR1
    CLOSE["CLOSE Price Series"] --> TR2["|REF(CLOSE,1) - HIGH|"]
    HIGH --> TR2
    CLOSE --> TR3["|REF(CLOSE,1) - LOW|"]
    LOW --> TR3
    TR1 & TR2 & TR3 --> MAXTR["MAX(TR1, TR2, TR3)"]
    MAXTR --> MA["Moving Average N periods"]
    MA --> ATR["ATR Result"]
```

The ATR function in MyTT calculates the Average True Range with the following parameters:
- `CLOSE`: Closing price series
- `HIGH`: High price series
- `LOW`: Low price series 
- `N`: Period for the moving average calculation (default: 20)

The implementation:
1. Calculates the true range (TR) as the maximum of:
   - Current high minus current low
   - Absolute value of previous close minus current high
   - Absolute value of previous close minus current low
2. Takes an N-period simple moving average of the TR values

Sources: [MyTT.py:184-186]()

### Usage and Interpretation

- Higher ATR values indicate higher volatility
- Lower ATR values indicate lower volatility
- ATR is non-directional (does not indicate price direction, only volatility)
- Commonly used for setting stop-loss levels (e.g., 2 × ATR below entry price)
- Used in calculating other indicators like Keltner Channels

## Keltner Channels (KTN)

Keltner Channels are volatility-based bands that use the Average True Range (ATR) to set channel width. Unlike Bollinger Bands which use standard deviation, Keltner Channels provide a more consistent measure of volatility.

### Implementation

```mermaid
flowchart TD
    HIGH["HIGH Price Series"] --> TP["Typical Price (HIGH+LOW+CLOSE)/3"]
    LOW["LOW Price Series"] --> TP
    CLOSE["CLOSE Price Series"] --> TP
    TP --> EMA["EMA(TP, N)"]
    HIGH & LOW & CLOSE --> ATRFUNC["ATR(CLOSE, HIGH, LOW, M)"]
    EMA --> MID["Middle Band"]
    ATRFUNC --> MULT["Multiply by 2"]
    MID --> UPPER["Upper Band = MID + 2*ATR"]
    MID --> LOWER["Lower Band = MID - 2*ATR"]
    MULT --> UPPER
    MULT --> LOWER
```

The KTN function in MyTT calculates Keltner Channels with the following parameters:
- `CLOSE`: Closing price series
- `HIGH`: High price series
- `LOW`: Low price series
- `N`: Period for the EMA calculation (default: 20)
- `M`: Period for the ATR calculation (default: 10)

The implementation:
1. Calculates the middle band as an EMA of the typical price (High+Low+Close)/3
2. Calculates the ATR using a period of M
3. Sets the upper band as middle band + 2 × ATR
4. Sets the lower band as middle band - 2 × ATR

Sources: [MyTT.py:205-209]()

### Usage and Interpretation

- Price approaching the upper band may indicate overbought conditions
- Price approaching the lower band may indicate oversold conditions
- Channel width indicates market volatility
- Breakouts above or below the channels may signal trend changes
- Comparing Keltner Channels with Bollinger Bands can identify squeeze setups (when Bollinger Bands are inside Keltner Channels)

## Comparison of Volatility Indicators

| Indicator | Key Components | Default Periods | Width Measurement | Key Difference |
|-----------|----------------|----------------|-------------------|---------------|
| Bollinger Bands | Simple MA | 20 | Standard Deviation | Adapts to changing volatility using standard deviation |
| Keltner Channels | Exponential MA | 20 (EMA), 10 (ATR) | ATR multiple | More stable channel width using ATR |
| ATR | True Range | 20 | N/A | Pure volatility measure, not bands |

Sources: [MyTT.py:169-173](), [MyTT.py:184-186](), [MyTT.py:205-209]()

## Integration with Core Functions

The volatility indicators in MyTT build upon several core Level 0 functions:

```mermaid
graph TD
    subgraph "Level 0: Core Functions"
        direction LR
        MA["MA() - Simple Moving Average"]
        EMA["EMA() - Exponential Moving Average"]
        STD["STD() - Standard Deviation"]
        ABS["ABS() - Absolute Value"]
        MAX["MAX() - Maximum Value"]
        REF["REF() - Reference Prior Value"]
    end

    subgraph "Volatility Calculations"
        direction LR
        TR["True Range Calculation"]
        BAND["Band Width Calculation"]
    end

    subgraph "Level 2: Volatility Indicators"
        direction LR
        BOLL["BOLL() - Bollinger Bands"]
        ATR["ATR() - Average True Range"]
        KTN["KTN() - Keltner Channels"]
    end

    MA --> BOLL
    STD --> BAND
    BAND --> BOLL
    
    MAX --> TR
    ABS --> TR
    REF --> TR
    TR --> ATR
    MA --> ATR
    
    EMA --> KTN
    ATR --> KTN
```

Sources: [MyTT.py:22-35](), [MyTT.py:42-64](), [MyTT.py:169-173](), [MyTT.py:184-186](), [MyTT.py:205-209]()

## Example Usage Pattern

The typical pattern for using volatility indicators in a trading strategy involves:

1. Calculate the volatility indicator (BOLL, ATR, or KTN)
2. Identify volatility conditions (expanding, contracting)
3. Use the indicators to set stop-loss levels or identify potential breakouts

```mermaid
sequenceDiagram
    participant PD as "Price Data (OHLC)"
    participant VI as "Volatility Indicator"
    participant TS as "Trading Strategy"
    
    PD->>VI: Input OHLC data
    Note over VI: Calculate BOLL, ATR, or KTN
    VI->>TS: Provide volatility measurement
    Note over TS: Determine volatility condition
    TS->>TS: Set stop-loss levels based on ATR
    TS->>TS: Identify potential breakouts when price crosses bands
    TS->>TS: Detect volatility contraction (band squeeze)
    TS->>TS: Adjust position sizing based on volatility
```

Sources: [MyTT.py:169-173](), [MyTT.py:184-186](), [MyTT.py:205-209]()

## Summary

The MyTT library provides three primary volatility indicators (BOLL, ATR, and KTN) that measure market volatility in different ways. These indicators are built using Level 0 core functions and can be used to identify potential market reversals, breakouts, and to set appropriate stop-loss levels. Each indicator has unique characteristics that make it suitable for different market conditions and trading strategies.

---

# Page: Volume Indicators

# Volume Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)

</details>



This page documents the volume-based technical indicators implemented in the MyTT library. Volume indicators analyze trading volume data alongside price information to assess market strength, confirm price trends, and identify potential reversals.

For information about other indicator types, see [Trend Indicators](#3.1), [Oscillators](#3.2), or [Volatility Indicators](#3.3).

## Overview

Volume indicators are crucial technical analysis tools that interpret volume data in relation to price movements. The MyTT library implements three primary volume indicators as Level 2 functions (built on top of Level 0 core utility functions and Level 1 application functions):

- OBV (On-Balance Volume)
- MFI (Money Flow Index)
- VR (Volume Ratio)

These indicators help traders determine whether price movements are supported by corresponding volume, providing insight into the conviction behind market trends.

Sources: [MyTT.py:16-18](), [MyTT.py:143]()

## Volume Indicators Architecture

Below is a diagram showing how volume indicators are organized within the MyTT function hierarchy:

```mermaid
graph TD
    subgraph "Level 2: Volume Indicators"
        OBV["OBV(CLOSE, VOL)"]
        MFI["MFI(CLOSE, HIGH, LOW, VOL, N=14)"]
        VR["VR(CLOSE, VOL, M1=26)"]
    end
    
    subgraph "Level 0/1: Core Functions"
        SUM["SUM(S, N)"]
        IF["IF(S, A, B)"]
        REF["REF(S, N=1)"]
        ABS["ABS(S)"]
    end
    
    subgraph "Input Data"
        CLOSE["CLOSE Array"]
        HIGH["HIGH Array"]
        LOW["LOW Array"]
        VOL["VOL Array"]
    end
    
    OBV -->|uses| SUM
    OBV -->|uses| IF
    OBV -->|uses| REF
    
    MFI -->|uses| SUM
    MFI -->|uses| IF
    MFI -->|uses| REF
    
    VR -->|uses| SUM
    VR -->|uses| IF
    VR -->|uses| REF
    
    CLOSE --> OBV
    CLOSE --> MFI
    CLOSE --> VR
    VOL --> OBV
    VOL --> MFI
    VOL --> VR
    HIGH --> MFI
    LOW --> MFI
```

Sources: [MyTT.py:260-266](), [MyTT.py:217-219]()

## OBV (On-Balance Volume)

On-Balance Volume (OBV) is a cumulative indicator that adds volume on up days and subtracts volume on down days. It helps identify whether volume is flowing in or out of a security.

### Implementation

```python
def OBV(CLOSE, VOL):
    return SUM(IF(CLOSE>REF(CLOSE,1),VOL,IF(CLOSE<REF(CLOSE,1),-VOL,0)),0)/10000
```

The OBV calculation:
1. Compares current close with previous close
2. If price increased, adds the volume
3. If price decreased, subtracts the volume
4. If price unchanged, adds zero
5. Takes a running sum of these values
6. Scales the result by dividing by 10,000

### Parameters

| Parameter | Description |
|-----------|-------------|
| `CLOSE`   | Array of closing prices |
| `VOL`     | Array of volume data |

### Return Value

A single array representing the cumulative OBV values, scaled by dividing by 10,000.

Sources: [MyTT.py:260-261]()

## MFI (Money Flow Index)

Money Flow Index (MFI) is an oscillator that uses both price and volume to measure buying and selling pressure. It's often referred to as volume-weighted RSI.

### Implementation

```python
def MFI(CLOSE, HIGH, LOW, VOL, N=14):
    TYP = (HIGH + LOW + CLOSE)/3
    V1 = SUM(IF(TYP>REF(TYP,1),TYP*VOL,0),N)/SUM(IF(TYP<REF(TYP,1),TYP*VOL,0),N)
    return 100-(100/(1+V1))
```

The MFI calculation:
1. Computes typical price (TYP) as the average of high, low, and close
2. Calculates positive money flow when typical price rises
3. Calculates negative money flow when typical price falls
4. Computes the money flow ratio (V1)
5. Converts to an oscillator value between 0 and 100

### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `CLOSE`   | Array of closing prices | - |
| `HIGH`    | Array of high prices | - |
| `LOW`     | Array of low prices | - |
| `VOL`     | Array of volume data | - |
| `N`       | Calculation period | 14 |

### Return Value

A single array with MFI values ranging from 0 to 100. Values above 80 typically indicate overbought conditions, while values below 20 indicate oversold conditions.

Sources: [MyTT.py:263-266]()

## VR (Volume Ratio)

Volume Ratio (VR) compares up-volume to down-volume to gauge buying and selling pressure over a specified period.

### Implementation

```python
def VR(CLOSE, VOL, M1=26):
    LC = REF(CLOSE, 1)
    return SUM(IF(CLOSE > LC, VOL, 0), M1) / SUM(IF(CLOSE <= LC, VOL, 0), M1) * 100
```

The VR calculation:
1. Identifies up days (current close > previous close)
2. Sums volume on up days over M1 periods
3. Sums volume on down days over M1 periods
4. Calculates the ratio and converts to percentage

### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `CLOSE`   | Array of closing prices | - |
| `VOL`     | Array of volume data | - |
| `M1`      | Calculation period | 26 |

### Return Value

A single array of VR values expressed as percentages. Values above 100% indicate more volume on up days than down days, suggesting bullish pressure.

Sources: [MyTT.py:217-219]()

## Volume Indicator Calculation Flow

The following diagram illustrates how the three volume indicators process data differently:

```mermaid
graph TD
    subgraph "Input Data"
        D["Market Data"]
        D -->|Extract| P["Price Arrays"]
        D -->|Extract| V["Volume Arrays"]
    end
    
    subgraph "OBV Calculation"
        OBV1["Compare CLOSE with REF(CLOSE,1)"]
        OBV2["Conditional Volume Assignment"]
        OBV3["Running Sum / 10000"]
    end
    
    subgraph "MFI Calculation"
        MFI1["Calculate TYP=(HIGH+LOW+CLOSE)/3"]
        MFI2["Separate Positive/Negative Money Flow"]
        MFI3["Calculate Money Flow Ratio"]
        MFI4["Convert to 0-100 Scale"]
    end
    
    subgraph "VR Calculation"
        VR1["Identify Up/Down Days"]
        VR2["Sum Volume by Direction"]
        VR3["Calculate Up/Down Volume Ratio * 100"]
    end
    
    subgraph "Output Indicators"
        R1["OBV: Cumulative Volume Flow"]
        R2["MFI: Money Flow Oscillator (0-100)"]
        R3["VR: Volume Ratio (%)"]
    end
    
    P --> OBV1
    V --> OBV2
    OBV1 --> OBV2
    OBV2 --> OBV3
    OBV3 --> R1
    
    P --> MFI1
    V --> MFI2
    MFI1 --> MFI2
    MFI2 --> MFI3
    MFI3 --> MFI4
    MFI4 --> R2
    
    P --> VR1
    V --> VR2
    VR1 --> VR2
    VR2 --> VR3
    VR3 --> R3
```

Sources: [MyTT.py:260-261](), [MyTT.py:263-266](), [MyTT.py:217-219]()

## Usage Comparison

Each volume indicator provides a different perspective on market activity:

| Indicator | Primary Focus | Interpretation | Common Usage |
|-----------|---------------|----------------|--------------|
| OBV | Cumulative volume flow | Confirms price trends when OBV moves in same direction as price | Trend confirmation |
| MFI | Money flow as oscillator | Overbought (>80) or oversold (<20) conditions | Identify potential reversals |
| VR | Up/down volume ratio | Values >100% indicate bullish pressure, <100% bearish pressure | Gauge market sentiment |

Sources: [MyTT.py:260-266](), [MyTT.py:217-219]()

## Implementation Notes

- All volume indicators are implemented as Level 2 functions, built on top of Level 0 and Level 1 functions
- The indicators require at minimum price and volume data as inputs
- MFI requires the most input data, needing high, low, and close prices in addition to volume
- OBV divides the final result by 10,000 to scale the values to a more manageable range
- All indicators use the `IF()` function for conditional logic and `SUM()` for aggregation
- These indicators are designed to be compatible with Chinese trading platforms like 通达信 (TongDaXin) and 同花顺 (TongHuaShun)

Sources: [MyTT.py:17-18](), [MyTT.py:260-266](), [MyTT.py:217-219]()

---

# Page: Integration Examples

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

# Page: Working with Huobi API

# Working with Huobi API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example1.py](example1.py)
- [hb_hq_api.py](hb_hq_api.py)

</details>



This page provides a technical guide for integrating MyTT's technical analysis functions with cryptocurrency market data from the Huobi exchange. This document focuses specifically on fetching and processing market data from Huobi for use with technical indicators.

For information about the technical indicators themselves, see [Technical Indicators Reference](#3). For creating trading signals based on this data, see [Creating Trading Signals](#4.2).

## Huobi API Client Architecture

The MyTT codebase includes a lightweight Huobi API client in `hb_hq_api.py` that provides essential market data retrieval functions. The client is designed to be simple and focuses only on public market data endpoints, which don't require authentication.

```mermaid
classDiagram
    class Context {
        +current_dt: datetime
        +__init__()
    }
    
    class API_Functions {
        +get_price(code, end_date, count, frequency, fields)
        +get_last_price(code)
        +attribute_history(security, count, unit, fields)
    }
    
    API_Functions ..> Context : uses
```

Sources: [hb_hq_api.py:6-26]()

## API Configuration and Setup

The Huobi API client connects to the `api.huobi.de.com` endpoint by default. This domain is configured at the top of the `hb_hq_api.py` file:

```python
huobi_domain='api.huobi.de.com'   #API address alternatives: 'api.huobi.pro', 'api.huobi.be'
```

The client uses the `requests` library for HTTP communication and `pandas` for data processing.

Sources: [hb_hq_api.py:2-4]()

## Data Retrieval Functions

The API client provides the following primary functions:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `get_price()` | Fetches historical price data | `code, end_date, count, frequency, fields` |
| `get_last_price()` | Gets the most recent price | `code` |
| `attribute_history()` | Alternative history function | `security, count, unit, fields` |

Sources: [hb_hq_api.py:11-26]()

## Using `get_price()` Function

The `get_price()` function is the primary method used to retrieve historical price data:

```mermaid
sequenceDiagram
    participant "User" as User Script
    participant "get_price()" as API
    participant "Huobi API" as Huobi
    
    User->>API: get_price('btc.usdt', count=120, frequency='1d')
    API->>API: Format symbol and frequency
    API->>Huobi: GET /market/history/kline
    Huobi-->>API: JSON Response
    API->>API: Convert to DataFrame
    API->>API: Format time and set index
    API-->>User: Return DataFrame
```

### Parameters

- `code`: Cryptocurrency symbol (e.g., 'btc.usdt')
- `end_date`: End date (defaults to current date)
- `count`: Number of data points to retrieve
- `frequency`: Time interval ('1d', '4h', '60m', '15m', etc.)
- `fields`: Data fields to include (default is ['close'])

Sources: [hb_hq_api.py:11-20]()

## Time Frequency Options

When using `get_price()`, you can specify different time intervals using the `frequency` parameter:

| Parameter Value | Description | Internal Conversion |
|-----------------|-------------|---------------------|
| '1d' | Daily data | 'day' |
| '4h' | 4-hour intervals | 'hour' |
| '60m' | 60-minute intervals | 'min' |
| '15m' | 15-minute intervals | 'min' |

The function will automatically convert these to the format required by the Huobi API.

Sources: [hb_hq_api.py:13](), [example1.py:6]()

## Response Format

The `get_price()` function returns a pandas DataFrame with the following structure:

| Column | Description |
|--------|-------------|
| time (index) | Timestamp (Beijing time, UTC+8) |
| open | Opening price |
| close | Closing price |
| high | Highest price |
| low | Lowest price |
| vol | Trading volume |

Sources: [hb_hq_api.py:16-19]()

## Data Processing Workflow

A typical workflow for using Huobi data with MyTT involves these steps:

```mermaid
flowchart TD
    A["1. Fetch Data"] --> B["2. Extract Arrays"]
    B --> C["3. Apply Indicators"]
    C --> D["4. Generate Signals"]
    
    A --> |"get_price('btc.usdt', count=120, frequency='1d')"| B
    B --> |"CLOSE=df.close.values"| C
    C --> |"MA5=MA(CLOSE,5)"| D
    D --> |"CROSS_TODAY=RET(CROSS(MA5,MA10))"| E["Trading Signals"]
```

Sources: [example1.py:6-14]()

## Example: Moving Average Analysis

This example demonstrates how to fetch BTC/USDT data and calculate moving averages to detect crossovers:

1. Import required modules and fetch price data:
   ```python
   from hb_hq_api import *
   from MyTT import *
   
   df = get_price('btc.usdt', count=120, frequency='1d')
   ```

2. Extract OHLC arrays:
   ```python
   CLOSE = df.close.values
   OPEN = df.open.values
   HIGH = df.high.values
   LOW = df.low.values
   ```

3. Calculate moving averages and detect crossovers:
   ```python
   MA5 = MA(CLOSE, 5)
   MA10 = MA(CLOSE, 10)
   CROSS_TODAY = RET(CROSS(MA5, MA10))
   ```

4. Check results:
   ```python
   print(f'BTC5日均线{MA5[-1]}    BTC10日均线 {MA10[-1]}')
   print('今天5日线是否上穿10日线', CROSS_TODAY)
   ```

Sources: [example1.py:1-14]()

## Example: MACD Calculation

This example shows how to calculate the MACD (Moving Average Convergence Divergence) indicator:

```python
# After getting CLOSE data as shown above
DIF, DEA, MACD = MACD(CLOSE)
print('MACD值', DIF, DEA, MACD)
```

Sources: [example1.py:17-18]()

## Integration With MyTT Technical Indicators

After fetching cryptocurrency data from Huobi, you can directly apply any technical indicator from the MyTT library:

```mermaid
graph TD
    subgraph "Huobi API Integration"
        A["get_price()"] -->|"Returns"| B["DataFrame"]
        B -->|"Extract"| C["NumPy Arrays"]
    end
    
    subgraph "MyTT Processing"
        C -->|"Input to"| D["Level 0 Functions"]
        D -->|"Build"| E["Level 1 Functions"]
        E -->|"Compose"| F["Level 2 Indicators"]
    end
    
    C -->|"CLOSE"| G["MA, EMA, MACD"]
    C -->|"HIGH, LOW"| H["BOLL, KDJ, ATR"]
    C -->|"VOLUME"| I["OBV, MFI"]
```

Sources: [example1.py:9-17]()

## Best Practices

When working with the Huobi API in MyTT:

1. **Consistent Array Extraction**: Extract arrays in a consistent order:
   ```python
   CLOSE = df.close.values
   OPEN = df.open.values
   HIGH = df.high.values
   LOW = df.low.values
   ```

2. **Symbol Format**: Use lowercase with a dot separator (e.g., 'btc.usdt' not 'BTC/USDT')

3. **API Rate Limits**: Be mindful of Huobi's API rate limits when making frequent requests

Sources: [example1.py:7](), [hb_hq_api.py:12]()

## Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Connection errors | Try alternative domains: 'api.huobi.pro' or 'api.huobi.be' |
| Empty response | Check symbol format (lowercase, with dot) |
| Incorrect timestamp | Note that timestamps are converted to Beijing time (UTC+8) |

Sources: [hb_hq_api.py:4](), [hb_hq_api.py:17]()

---

# Page: Creating Trading Signals

# Creating Trading Signals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)
- [example1.py](example1.py)

</details>



## Purpose and Scope

This document explains how to create and implement trading signals using the MyTT library. It covers the process of generating actionable buy and sell signals by combining technical indicators and conditional functions. For information about specific technical indicators and their implementations, see [Technical Indicators Reference](#3).

## Understanding Trading Signal Generation

Trading signals are specific technical conditions that suggest potential market entry or exit points. The MyTT library provides a hierarchical system of functions that can be combined to create various types of trading signals.

```mermaid
flowchart LR
    subgraph "Data Input"
        A1["External API Data"] --> A2["OHLCV Arrays"]
        A3["CSV/File Data"] --> A2
    end
    
    subgraph "Signal Generation Pipeline"
        A2 --> B1["Level 0: Core Calculations"]
        B1 --> B2["Level 1: Condition Detection"]
        B2 --> B3["Level 2: Indicator Application"]
        B3 --> C1["Trading Signals"]
    end
    
    subgraph "Signal Application"
        C1 --> D1["Buy/Sell Decisions"]
        C1 --> D2["Position Management"]
    end
```

Sources: [MyTT.py:16-18](), [example1.py:1-8]()

### MyTT Function Hierarchy for Signals

MyTT uses a three-level function hierarchy that allows for efficient signal generation:

```mermaid
flowchart TB
    subgraph "Level0_CoreUtilityFunctions"
        L0A["MA, EMA, SMA (Moving Averages)"]
        L0B["REF, DIFF, SUM (Series Operations)"]
        L0C["HHV, LLV, MAX, MIN (Min/Max)"]
    end
    
    subgraph "Level1_ApplicationFunctions"
        L1A["CROSS, LONGCROSS (Crossover Detection)"]
        L1B["EXIST, EVERY, COUNT (Condition Testing)"]
        L1C["BARSLAST, FILTER (Period Analysis)"]
    end
    
    subgraph "Level2_TechnicalIndicators"
        L2A["MACD, KDJ, RSI (Indicators)"]
        L2B["BOLL, ATR, DMI (Indicators)"]
    end
    
    L0A & L0B & L0C --> L1A & L1B & L1C
    L1A & L1B & L1C --> L2A & L2B
```

Sources: [MyTT.py:21-92](), [MyTT.py:93-140](), [MyTT.py:143-282]()

## Basic Trading Signal Examples

### Moving Average Crossover Signals

Moving average crossovers are perhaps the most widely used trading signals:

```mermaid
flowchart LR
    subgraph "MA_Crossover_Signal"
        A["CLOSE Price Array"] --> B["MA(CLOSE, 5)"]
        A --> C["MA(CLOSE, 10)"]
        B & C --> D["CROSS(MA5, MA10)"]
        D --> E["RET(CROSS_SIGNAL)"]
    end
```

Implementation example:

```
MA5 = MA(CLOSE, 5)
MA10 = MA(CLOSE, 10)
CROSS_SIGNAL = CROSS(MA5, MA10)  # Buy when short MA crosses above long MA
TODAY_SIGNAL = RET(CROSS_SIGNAL)  # Check if signal is active today
```

Sources: [MyTT.py:63-64](), [MyTT.py:120-122](), [example1.py:9-11]()

### MACD Signal Generation

The MACD indicator can provide several types of signals:

```mermaid
flowchart TB
    subgraph "MACD_Signal_Generation"
        A["CLOSE Price Array"] --> B["MACD(CLOSE)"]
        B --> C["DIF, DEA, MACD Arrays"]
        C --> D["CROSS(DIF, DEA)"]
        C --> E["CROSS(DEA, DIF)"]
        D --> F["Buy Signal"]
        E --> G["Sell Signal"]
    end
```

Implementation example:

```
DIF, DEA, MACD = MACD(CLOSE)
BUY_SIGNAL = CROSS(DIF, DEA)  # DIF crosses above DEA (bullish)
SELL_SIGNAL = CROSS(DEA, DIF)  # DIF crosses below DEA (bearish)
```

Sources: [MyTT.py:144-147](), [MyTT.py:120-122](), [example1.py:17-18]()

## Trend and Oscillator-Based Signals

### RSI Overbought/Oversold Signals

The Relative Strength Index (RSI) is commonly used to identify overbought or oversold conditions:

```mermaid
flowchart TB
    subgraph "RSI_Signal_Generation"
        A["CLOSE Price Array"] --> B["RSI(CLOSE, 14)"]
        B --> C["CROSS(RSI, 30)"]
        B --> D["CROSS(70, RSI)"]
        C --> E["Oversold Buy Signal"]
        D --> F["Overbought Sell Signal"]
    end
```

Implementation example:

```
RSI14 = RSI(CLOSE, 14)
BUY_SIGNAL = CROSS(RSI14, 30)  # RSI crosses above 30 (exiting oversold)
SELL_SIGNAL = CROSS(70, RSI14)  # RSI crosses below 70 (exiting overbought)
```

Sources: [MyTT.py:154-156](), [MyTT.py:120-122]()

### Bollinger Band Breakout Signals

Bollinger Bands can identify volatility breakouts:

```mermaid
flowchart TB
    subgraph "Bollinger_Breakout_Signal"
        A["CLOSE, HIGH, LOW Arrays"] --> B["BOLL(CLOSE)"]
        B --> C["UPPER, MID, LOWER"]
        C --> D["CLOSE > UPPER"]
        C --> E["CLOSE < LOWER"]
        D --> F["Upper Band Breakout Signal"]
        E --> G["Lower Band Breakout Signal"]
    end
```

Implementation example:

```
UPPER, MID, LOWER = BOLL(CLOSE)
UPPER_BREAKOUT = CLOSE > UPPER  # Price breaks above upper band
LOWER_BREAKOUT = CLOSE < LOWER  # Price breaks below lower band
```

Sources: [MyTT.py:169-173]()

## Advanced Signal Combinations

### Multi-Indicator Confirmation

Combining multiple indicators can reduce false signals:

```mermaid
flowchart LR
    subgraph "Multi_Indicator_Confirmation"
        A["CLOSE, HIGH, LOW Arrays"] --> B["MACD(CLOSE)"]
        A --> C["KDJ(CLOSE, HIGH, LOW)"]
        B --> D["CROSS(DIF, DEA)"]
        C --> E["CROSS(K, D)"]
        D & E --> F["D & E (Combined Signal)"]
    end
```

Implementation example:

```
# Calculate indicators
DIF, DEA, MACD_BAR = MACD(CLOSE)
K, D, J = KDJ(CLOSE, HIGH, LOW)

# Generate signals from each indicator
MACD_BUY = CROSS(DIF, DEA)
KDJ_BUY = CROSS(K, D)

# Combined signal (both must be true)
STRONG_BUY = MACD_BUY & KDJ_BUY
```

Sources: [MyTT.py:144-152](), [MyTT.py:120-122](), [MyTT.py:32-33]()

### Signal Filtering Techniques

#### Using FILTER to Prevent Signal Clustering

The FILTER function can prevent excessive signal generation in a short time:

```mermaid
flowchart TB
    subgraph "Signal_Filtering"
        A["Basic Signal"] --> B["FILTER(Signal, N)"]
        B --> C["Filtered Signal"]
        D["Original Signal Timeline"] --> E["Signal gaps enforced"]
    end
```

Implementation example:

```
# Basic signal
MA5 = MA(CLOSE, 5)
MA20 = MA(CLOSE, 20)
BASIC_SIGNAL = CROSS(MA5, MA20)

# Filter signal (no new signals for 5 bars after a signal)
FILTERED_SIGNAL = FILTER(BASIC_SIGNAL, 5)
```

Sources: [MyTT.py:103-105]()

#### Using LONGCROSS for More Reliable Crossovers

The LONGCROSS function ensures a condition persisted for a minimum period before generating a signal:

```
MA5 = MA(CLOSE, 5)
MA20 = MA(CLOSE, 20)
RELIABLE_SIGNAL = LONGCROSS(MA5, MA20, 3)  # MA5 must be below MA20 for at least 3 bars before crossing
```

Sources: [MyTT.py:123-124]()

## Trend Confirmation Signals

### Using EVERY and EXIST Functions

```mermaid
flowchart LR
    subgraph "Trend_Confirmation"
        A["CLOSE Array"] --> B["MA(CLOSE, 20)"]
        A & B --> C["CLOSE > MA20"]
        C --> D["EVERY(CLOSE > MA20, 5)"]
        C --> E["EXIST(CLOSE < MA20, 5)"]
        D --> F["Strong Uptrend"]
        E --> G["Possible Trend Reversal"]
    end
```

Implementation example:

```
MA20 = MA(CLOSE, 20)
PRICE_ABOVE_MA = CLOSE > MA20

# Strong uptrend confirmation - price above MA20 for 5 consecutive bars
STRONG_UPTREND = EVERY(PRICE_ABOVE_MA, 5)

# Trend reversal warning - at least one bar below MA20 in last 5 bars
TREND_REVERSAL_WARNING = EXIST(CLOSE < MA20, 5)
```

Sources: [MyTT.py:97-101](), [example1.py:15]()

## Signal Detection Table

Common signal patterns implemented with MyTT:

| Signal Type | Implementation | Description |
|-------------|----------------|-------------|
| MA Crossover | `CROSS(MA(CLOSE, 5), MA(CLOSE, 20))` | Short-term MA crosses above long-term MA |
| MACD Crossover | `CROSS(DIF, DEA)` from `MACD(CLOSE)` | MACD line crosses above signal line |
| RSI Oversold | `CROSS(RSI(CLOSE, 14), 30)` | RSI exits oversold territory |
| Bollinger Breakout | `CLOSE > UPPER` from `BOLL(CLOSE)` | Price breaks above upper Bollinger Band |
| Consecutive Up Days | `EVERY(CLOSE > REF(CLOSE, 1), 3)` | Three consecutive days of higher closes |
| Volume Confirmation | `VOL > MA(VOL, 20) * 1.5` | Volume significantly above average |
| Price Channel Breakout | `CLOSE > HHV(HIGH, 20)` | Price breaks above 20-day high |
| Momentum Reversal | `CROSS(MTM(CLOSE), 0)` | Momentum changes from negative to positive |

Sources: [MyTT.py:120-122](), [MyTT.py:143-282](), [MyTT.py:97-98]()

## Practical Implementation Example

### Complete Signal Generation System

```mermaid
flowchart TB
    subgraph "Complete_Signal_Generation_System"
        A["get_price('btc.usdt')"] --> B["OHLCV Arrays"]
        B --> C["Calculate Multiple Indicators"]
        C --> D["Generate Individual Signals"]
        D --> E["Apply Signal Filters"]
        E --> F["Create Combined Signals"]
        F --> G["Trading Decision Logic"]
    end
```

Implementation example:

```python
from hb_hq_api import get_price
from MyTT import *

# 1. Get market data
df = get_price('btc.usdt', count=120, frequency='1d')
CLOSE = df.close.values
HIGH = df.high.values
LOW = df.low.values
VOL = df.volume.values

# 2. Calculate indicators
MA5 = MA(CLOSE, 5)
MA10 = MA(CLOSE, 10)
MA20 = MA(CLOSE, 20)
DIF, DEA, MACD = MACD(CLOSE)
RSI14 = RSI(CLOSE, 14)
K, D, J = KDJ(CLOSE, HIGH, LOW)

# 3. Generate basic signals
MA_CROSS_BUY = CROSS(MA5, MA10)
MACD_CROSS_BUY = CROSS(DIF, DEA)
RSI_BUY = CROSS(RSI14, 30)
KDJ_BUY = CROSS(K, D)

# 4. Create combined signals with filtering
BASIC_BUY = MA_CROSS_BUY | MACD_CROSS_BUY
STRONG_BUY = BASIC_BUY & (RSI_BUY | KDJ_BUY)
FILTERED_BUY = FILTER(STRONG_BUY, 5)  # No repeating signals for 5 days

# 5. Check for today's signal
TODAY_SIGNAL = RET(FILTERED_BUY)
print(f"Buy signal today: {TODAY_SIGNAL}")
```

Sources: [example1.py:1-18](), [MyTT.py:22](), [MyTT.py:103-105]()

## Conclusion

The MyTT library provides a comprehensive toolkit for creating trading signals based on technical analysis. By understanding how to effectively combine the Level 0, Level 1, and Level 2 functions, you can create sophisticated trading signals tailored to your specific strategy.

For detailed information about each individual technical indicator, refer to the [Technical Indicators Reference](#3).

Sources: [MyTT.py:16-18](), [MyTT.py:21-282]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)
- [README.md](README.md)

</details>



This document provides a comprehensive reference of all functions available in the MyTT library. MyTT (My-麦语言-T通达信-T同花顺) is a Python library that implements technical indicators commonly used in stock market analysis, with particular focus on compatibility with Chinese trading platforms like 通达信 (TongDaXin) and 同花顺 (TongHuaShun).

For a general overview of the library, see [Overview](#1). For specific examples of using these functions in practice, refer to [Quick Start Guide](#1.2).

## Function Hierarchy Overview

The MyTT library is organized in a three-level hierarchical structure:

```mermaid
flowchart TD
    subgraph "Level 0: Core Utility Functions"
        L0A["Math Operations<br>(RD, ABS, LN, etc.)"]
        L0B["Series Operations<br>(REF, DIFF, SUM, etc.)"]
        L0C["Moving Averages<br>(MA, EMA, SMA, WMA)"]
        L0D["Min/Max Functions<br>(HHV, LLV, MAX, MIN)"]
        L0E["Statistics<br>(STD, AVEDEV, SLOPE)"]
    end
    
    subgraph "Level 1: Application Functions"
        L1A["Condition Testing<br>(COUNT, EVERY, EXIST)"]
        L1B["Period Analysis<br>(BARSLAST, BARSLASTCOUNT)"]
        L1C["Crossover Detection<br>(CROSS, LONGCROSS)"]
        L1D["Range Functions<br>(TOPRANGE, LOWRANGE)"]
    end
    
    subgraph "Level 2: Technical Indicators"
        L2A["Trend Indicators<br>(MACD, TRIX, BIAS)"]
        L2B["Oscillators<br>(RSI, KDJ, CCI)"]
        L2C["Volatility<br>(BOLL, ATR, KTN)"]
        L2D["Volume<br>(OBV, MFI, VR)"]
    end
    
    L0A & L0B & L0C & L0D & L0E --> L1A & L1B & L1C & L1D
    L1A & L1B & L1C & L1D --> L2A & L2B & L2C & L2D
```

Sources: [MyTT.py:21-143](), [README.md:87-146]()

## Function Call Flow

This diagram illustrates how data flows through the MyTT function hierarchy when calculating technical indicators:

```mermaid
sequenceDiagram
    participant UD as "User Data<br>(OHLCV Arrays)"
    participant L0 as "Level 0<br>Core Functions"
    participant L1 as "Level 1<br>Application Functions"
    participant L2 as "Level 2<br>Indicators"
    participant UR as "User Results"

    Note over UD: Example: df.close.values
    UD->>L0: Input to basic operations
    Note over L0: e.g., MA(CLOSE, 5)
    L0->>L1: Processed by Level 1
    Note over L1: e.g., CROSS(MA5, MA10)
    L1->>L2: Used in indicators
    Note over L2: e.g., MACD, RSI, BOLL
    L2->>UR: Return indicator values
    Note over UR: Typically multiple<br>series as tuple
```

Sources: [MyTT.py:143-282](), [README.md:180-301]()

## Level 0: Core Utility Functions

These are the fundamental functions that serve as building blocks for all higher-level functions.

### Mathematical Operations

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `RD(N, D=3)` | Round to D decimal places | N: value or array, D: decimal places | Rounded value or array |
| `RET(S, N=1)` | Return the Nth-to-last value in array S | S: array, N: position from end | Single value |
| `ABS(S)` | Absolute value | S: value or array | Absolute value or array |
| `LN(S)` | Natural logarithm | S: value or array | Log value or array |
| `POW(S, N)` | Power function | S: base value/array, N: exponent | Power result |
| `SQRT(S)` | Square root | S: value or array | Square root result |
| `SIN(S)` | Sine function | S: value or array (radians) | Sine value or array |
| `COS(S)` | Cosine function | S: value or array (radians) | Cosine value or array |
| `TAN(S)` | Tangent function | S: value or array (radians) | Tangent value or array |
| `MAX(S1, S2)` | Maximum of two arrays | S1, S2: arrays of same length | Array of maximums |
| `MIN(S1, S2)` | Minimum of two arrays | S1, S2: arrays of same length | Array of minimums |
| `IF(S, A, B)` | Conditional choice | S: boolean array, A: true result, B: false result | Array of selections |

Sources: [MyTT.py:22-33]()

### Series Operations

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `REF(S, N=1)` | Reference to previous value | S: array, N: periods back | Shifted array with NaN |
| `DIFF(S, N=1)` | Difference between values | S: array, N: difference interval | Differenced array |
| `SUM(S, N)` | N-period sum or cumulative sum | S: array, N: periods (0 for cumulative) | Sum array |
| `CONST(S)` | Create constant array | S: array | Array filled with S's last value |

Sources: [MyTT.py:36-49]()

### Min/Max and Range Functions

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `HHV(S, N)` | Highest high value | S: array, N: periods | N-period maximum array |
| `LLV(S, N)` | Lowest low value | S: array, N: periods | N-period minimum array |
| `HHVBARS(S, N)` | Periods since highest value | S: array, N: lookback periods | Periods count array |
| `LLVBARS(S, N)` | Periods since lowest value | S: array, N: lookback periods | Periods count array |

Sources: [MyTT.py:51-61]()

### Moving Averages

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `MA(S, N)` | Simple moving average | S: array, N: periods | N-period MA array |
| `EMA(S, N)` | Exponential moving average | S: array, N: periods | N-period EMA array |
| `SMA(S, N, M=1)` | Chinese-style SMA | S: array, N: periods, M: weight | SMA array |
| `WMA(S, N)` | Weighted moving average | S: array, N: periods | WMA array |
| `DMA(S, A)` | Dynamic moving average | S: array, A: alpha or alpha array | DMA array |

Sources: [MyTT.py:63-79]()

### Statistics Functions

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `STD(S, N)` | Standard deviation | S: array, N: periods | STD array |
| `AVEDEV(S, N)` | Average absolute deviation | S: array, N: periods | AVEDEV array |
| `SLOPE(S, N)` | Linear regression slope | S: array, N: periods | Slope array |
| `FORCAST(S, N)` | Linear regression forecast | S: array, N: periods | Forecast array |
| `LAST(S, A, B)` | Test if condition held from A to B periods ago | S: bool array, A: start, B: end | Boolean array |

Sources: [MyTT.py:42-92]()

## Level 1: Application Functions

These functions build on Level 0 functions to provide more complex analysis capabilities.

### Condition Testing

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `COUNT(S, N)` | Count of True in last N periods | S: boolean array, N: periods | Count array |
| `EVERY(S, N)` | Test if True for all of last N periods | S: boolean array, N: periods | Boolean array |
| `EXIST(S, N)` | Test if True for any of last N periods | S: boolean array, N: periods | Boolean array |
| `FILTER(S, N)` | Filter out signals for next N periods after S is True | S: boolean array, N: periods | Filtered boolean array |
| `BETWEEN(S, A, B)` | Test if S is between A and B | S, A, B: arrays | Boolean array |

Sources: [MyTT.py:94-130]()

### Period Analysis

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `BARSLAST(S)` | Periods since last True | S: boolean array | Periods count array |
| `BARSLASTCOUNT(S)` | Count of consecutive True periods | S: boolean array | Count array |
| `BARSSINCEN(S, N)` | Periods since first True in N periods | S: boolean array, N: periods | Periods count array |
| `TOPRANGE(S)` | Periods since value was exceeded | S: array | Periods count array |
| `LOWRANGE(S)` | Periods since value was undercut | S: array | Periods count array |

Sources: [MyTT.py:107-140]()

### Crossover Detection

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `CROSS(S1, S2)` | True when S1 crosses above S2 | S1, S2: arrays | Boolean array |
| `LONGCROSS(S1, S2, N)` | True when S1 crosses above S2 after being below for N periods | S1, S2: arrays, N: periods | Boolean array |
| `VALUEWHEN(S, X)` | Value of X when S was last True | S: boolean array, X: value array | Value array |

Sources: [MyTT.py:120-127]()

## Level 2: Technical Indicators

These are complete technical indicators built using Level 0 and Level 1 functions. They typically return multiple values (often as tuples).

### Trend Indicators

```mermaid
graph TD
    subgraph "Trend Indicators Implementation"
        MACD_fn["MACD(CLOSE, SHORT, LONG, M)"]
        BIAS_fn["BIAS(CLOSE, L1, L2, L3)"]
        TRIX_fn["TRIX(CLOSE, M1, M2)"]
        BBI_fn["BBI(CLOSE, M1, M2, M3, M4)"]
        DMI_fn["DMI(CLOSE, HIGH, LOW, M1, M2)"]
        MTM_fn["MTM(CLOSE, N, M)"]
        ROC_fn["ROC(CLOSE, N, M)"]
        EXPMA_fn["EXPMA(CLOSE, N1, N2)"]
        DPO_fn["DPO(CLOSE, M1, M2, M3)"]
        DFMA_fn["DFMA(CLOSE, N1, N2, M)"]
    end
    
    subgraph "Core Functions Used"
        EMA_fn["EMA()"]
        MA_fn["MA()"]
        SUM_fn["SUM()"]
        REF_fn["REF()"]
        MAX_fn["MAX()"]
        ABS_fn["ABS()"]
    end
    
    EMA_fn --> MACD_fn
    EMA_fn --> TRIX_fn
    MA_fn --> BIAS_fn
    MA_fn --> BBI_fn
    MA_fn --> DMI_fn
    MA_fn --> MTM_fn
    MA_fn --> ROC_fn
    EMA_fn --> EXPMA_fn
    MA_fn --> DPO_fn
    MA_fn --> DFMA_fn
    REF_fn --> MTM_fn
    REF_fn --> ROC_fn
    REF_fn --> MACD_fn
    MAX_fn --> DMI_fn
    ABS_fn --> DMI_fn
    SUM_fn --> DMI_fn
```

Sources: [MyTT.py:144-147](), [MyTT.py:163-167](), [MyTT.py:188-189](), [MyTT.py:191-199](), [MyTT.py:211-215](), [MyTT.py:231-242](), [MyTT.py:244-246](), [MyTT.py:253-258]()

| Indicator | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `MACD(CLOSE, SHORT=12, LONG=26, M=9)` | Moving Average Convergence Divergence | CLOSE: array, SHORT/LONG/M: periods | (DIF, DEA, MACD) |
| `BIAS(CLOSE, L1=6, L2=12, L3=24)` | Bias ratio (price deviation) | CLOSE: array, L1/L2/L3: periods | (BIAS1, BIAS2, BIAS3) |
| `TRIX(CLOSE, M1=12, M2=20)` | Triple Exponential Average | CLOSE: array, M1/M2: periods | (TRIX, TRMA) |
| `BBI(CLOSE, M1=3, M2=6, M3=12, M4=20)` | Bull and Bear Index | CLOSE: array, M1-M4: periods | BBI array |
| `DMI(CLOSE, HIGH, LOW, M1=14, M2=6)` | Directional Movement Index | CLOSE/HIGH/LOW: arrays, M1/M2: periods | (PDI, MDI, ADX, ADXR) |
| `MTM(CLOSE, N=12, M=6)` | Momentum | CLOSE: array, N/M: periods | (MTM, MTMMA) |
| `ROC(CLOSE, N=12, M=6)` | Rate of Change | CLOSE: array, N/M: periods | (ROC, MAROC) |
| `EXPMA(CLOSE, N1=12, N2=50)` | Exponential Moving Average | CLOSE: array, N1/N2: periods | (EMA1, EMA2) |
| `DPO(CLOSE, M1=20, M2=10, M3=6)` | Detrended Price Oscillator | CLOSE: array, M1/M2/M3: periods | (DPO, MADPO) |
| `DFMA(CLOSE, N1=10, N2=50, M=10)` | Difference of Moving Averages | CLOSE: array, N1/N2/M: periods | (DIF, DIFMA) |

### Oscillators and Momentum Indicators

| Indicator | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `RSI(CLOSE, N=24)` | Relative Strength Index | CLOSE: array, N: periods | RSI array |
| `KDJ(CLOSE, HIGH, LOW, N=9, M1=3, M2=3)` | KDJ Stochastic Oscillator | CLOSE/HIGH/LOW: arrays, N/M1/M2: parameters | (K, D, J) |
| `WR(CLOSE, HIGH, LOW, N=10, N1=6)` | Williams %R | CLOSE/HIGH/LOW: arrays, N/N1: periods | (WR, WR1) |
| `CCI(CLOSE, HIGH, LOW, N=14)` | Commodity Channel Index | CLOSE/HIGH/LOW: arrays, N: periods | CCI array |
| `PSY(CLOSE, N=12, M=6)` | Psychological Line | CLOSE: array, N/M: periods | (PSY, PSYMA) |
| `BRAR(OPEN, CLOSE, HIGH, LOW, M1=26)` | BR and AR Index | OPEN/CLOSE/HIGH/LOW: arrays, M1: periods | (AR, BR) |
| `CR(CLOSE, HIGH, LOW, N=20)` | Continuation Rate | CLOSE/HIGH/LOW: arrays, N: periods | CR array |
| `ASI(OPEN, CLOSE, HIGH, LOW, M1=26, M2=10)` | Accumulation Swing Index | OPEN/CLOSE/HIGH/LOW: arrays, M1/M2: periods | (ASI, ASIT) |

Sources: [MyTT.py:149-152](), [MyTT.py:154-156](), [MyTT.py:158-161](), [MyTT.py:175-182](), [MyTT.py:221-223](), [MyTT.py:235-238](), [MyTT.py:268-274]()

### Volatility Indicators

| Indicator | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `BOLL(CLOSE, N=20, P=2)` | Bollinger Bands | CLOSE: array, N: periods, P: std multiplier | (UPPER, MID, LOWER) |
| `ATR(CLOSE, HIGH, LOW, N=20)` | Average True Range | CLOSE/HIGH/LOW: arrays, N: periods | ATR array |
| `KTN(CLOSE, HIGH, LOW, N=20, M=10)` | Keltner Channel | CLOSE/HIGH/LOW: arrays, N/M: periods | (UPPER, MID, LOWER) |
| `TAQ(HIGH, LOW, N)` | Turtle Trading Channel | HIGH/LOW: arrays, N: periods | (UP, MID, DOWN) |
| `EMV(HIGH, LOW, VOL, N=14, M=9)` | Ease of Movement | HIGH/LOW/VOL: arrays, N/M: periods | (EMV, MAEMV) |
| `MASS(HIGH, LOW, N1=9, N2=25, M=6)` | Mass Index | HIGH/LOW: arrays, N1/N2/M: periods | (MASS, MA_MASS) |
| `XSII(CLOSE, HIGH, LOW, N=102, M=7)` | XS II Channel | CLOSE/HIGH/LOW: arrays, N/M: parameters | (TD1, TD2, TD3, TD4) |

Sources: [MyTT.py:169-173](), [MyTT.py:184-186](), [MyTT.py:201-203](), [MyTT.py:205-209](), [MyTT.py:225-228](), [MyTT.py:248-251](), [MyTT.py:276-281]()

### Volume Indicators

| Indicator | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `OBV(CLOSE, VOL)` | On-Balance Volume | CLOSE/VOL: arrays | OBV array |
| `MFI(CLOSE, HIGH, LOW, VOL, N=14)` | Money Flow Index | CLOSE/HIGH/LOW/VOL: arrays, N: periods | MFI array |
| `VR(CLOSE, VOL, M1=26)` | Volume Ratio | CLOSE/VOL: arrays, M1: periods | VR array |

Sources: [MyTT.py:260-266](), [MyTT.py:217-219]()

## Usage Examples

### Basic Function Usage

```python
# Access the last value of an indicator
MA5 = MA(CLOSE, 5)
last_value = RET(MA5)  # Same as MA5[-1]

# Check for a crossover
is_golden_cross = RET(CROSS(MA(CLOSE, 5), MA(CLOSE, 10)))

# Test if conditions have been true
bullish_5days = EVERY(CLOSE > OPEN, 5)
```

### Technical Indicator Examples

```python
# Calculate MACD values
DIF, DEA, MACD_line = MACD(CLOSE)

# Get Bollinger Bands
upper, middle, lower = BOLL(CLOSE)

# Calculate RSI
rsi = RSI(CLOSE, 14)
```

Sources: [README.md:48-61](), [README.md:180-301]()

## Compatibility Notes

The library is designed to be compatible with formulas from Chinese trading platforms:

1. Python syntax differences from trading platforms:
   - Use `=` instead of `:=` for assignment
   - Use `&` for logical AND instead of `AND`
   - Use `|` for logical OR instead of `OR`

2. Formula conversion examples:
   ```
   # TongDaXin: VAR1:=(C>REF(C,1) AND C>REF(C,2))
   # Python: VAR1 = (CLOSE>REF(CLOSE,1)) & (CLOSE>REF(CLOSE,2))
   
   # TongDaXin: C > MA(C, 10) AND MA(C, 10) > MA(C, 20)
   # Python: (CLOSE > MA(CLOSE, 10)) & (MA(CLOSE, 10) > MA(CLOSE, 20))
   ```

Sources: [README.md:307-319]()

The implementation aims to produce identical results to TongDaXin and TongHuaShun platforms, typically matching to two decimal places.

Sources: [README.md:19](), [MyTT.py:1-4]()

---

# Page: Utility Functions API

# Utility Functions API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)

</details>



This document provides a comprehensive reference for the utility functions in the MyTT library. These functions form the foundation of all technical indicator calculations and are organized into two distinct levels: core utility functions (Level 0) and application functions (Level 1). 

For documentation on the technical indicators built using these utility functions, see [Technical Indicators API](#5.2).

## Function Hierarchy

```mermaid
flowchart TD
    subgraph "Level 0: Core Utility Functions"
        L0A["Basic Math Functions<br>RD, ABS, LN, etc."]
        L0B["Series Operations<br>REF, DIFF, SUM, etc."]
        L0C["Moving Averages<br>MA, EMA, SMA, WMA, DMA"]
        L0D["Min/Max Functions<br>HHV, LLV, MAX, MIN"]
        L0E["Statistical Functions<br>STD, AVEDEV, SLOPE"]
    end
    
    subgraph "Level 1: Application Functions"
        L1A["Condition Testing<br>COUNT, EVERY, EXIST"]
        L1B["Period Analysis<br>BARSLAST, BARSLASTCOUNT"]
        L1C["Crossover Detection<br>CROSS, LONGCROSS"]
        L1D["Range Functions<br>TOPRANGE, LOWRANGE"]
    end
    
    L0A & L0B & L0C & L0D & L0E --> L1A & L1B & L1C & L1D
```

Sources: [MyTT.py:16-140]()

## Level 0: Core Utility Functions

These functions provide fundamental mathematical and time series operations for technical analysis. They operate directly on NumPy arrays or lists and follow naming conventions compatible with Chinese trading platforms like TongDaXin and TongHuaShun.

### Basic Mathematical Functions

| Function | Description | Parameters |
|----------|-------------|------------|
| `RD(N, D=3)` | Round N to D decimal places | N: value(s), D: decimal places |
| `RET(S, N=1)` | Return Nth value from end of series | S: series, N: position from end |
| `ABS(S)` | Absolute value | S: series |
| `LN(S)` | Natural logarithm | S: series |
| `POW(S, N)` | Power function | S: series, N: exponent |
| `SQRT(S)` | Square root | S: series |
| `SIN(S)` | Sine function (radians) | S: series |
| `COS(S)` | Cosine function (radians) | S: series |
| `TAN(S)` | Tangent function (radians) | S: series |
| `MAX(S1, S2)` | Element-wise maximum | S1, S2: series |
| `MIN(S1, S2)` | Element-wise minimum | S1, S2: series |
| `IF(S, A, B)` | Conditional selection | S: boolean series, A,B: values |

Sources: [MyTT.py:21-33]()

```mermaid
flowchart LR
    Input["Input Series"] --> Math["Basic Mathematical Operations"]
    Math --> |"RD()"| Round["Rounding"]
    Math --> |"ABS()"| Abs["Absolute Value"]
    Math --> |"LN()"| Log["Logarithm"]
    Math --> |"POW(), SQRT()"| Power["Power Functions"]
    Math --> |"SIN(),COS(),TAN()"| Trig["Trigonometric Functions"]
    Math --> |"MAX(),MIN()"| MinMax["Min/Max Operations"]
    Math --> |"IF()"| Cond["Conditional Selection"]
```

### Series Operations

| Function | Description | Parameters |
|----------|-------------|------------|
| `REF(S, N=1)` | Reference value N periods ago | S: series, N: periods back |
| `DIFF(S, N=1)` | Difference with value N periods ago | S: series, N: periods |
| `STD(S, N)` | Standard deviation over N periods | S: series, N: periods |
| `SUM(S, N)` | Rolling sum over N periods (N=0 for cumulative) | S: series, N: window size |
| `CONST(S)` | Create constant series with last value | S: series |

Sources: [MyTT.py:36-49]()

### High/Low Value Functions

| Function | Description | Parameters |
|----------|-------------|------------|
| `HHV(S, N)` | Highest value in last N periods | S: series, N: periods |
| `LLV(S, N)` | Lowest value in last N periods | S: series, N: periods |
| `HHVBARS(S, N)` | Periods since highest value in N periods | S: series, N: periods |
| `LLVBARS(S, N)` | Periods since lowest value in N periods | S: series, N: periods |

Sources: [MyTT.py:51-61]()

### Moving Averages

| Function | Description | Parameters |
|----------|-------------|------------|
| `MA(S, N)` | Simple moving average | S: series, N: periods |
| `EMA(S, N)` | Exponential moving average | S: series, N: periods |
| `SMA(S, N, M=1)` | Smoothed moving average (Chinese style) | S: series, N: periods, M: smoothing |
| `WMA(S, N)` | Weighted moving average | S: series, N: periods |
| `DMA(S, A)` | Dynamic moving average | S: series, A: smoothing factor (can be series) |

Sources: [MyTT.py:63-79]()

```mermaid
flowchart LR
    Input["Price Series"] --> MA["Moving Average Functions"]
    MA --> |"MA()"| SMA["Simple Moving Average"]
    MA --> |"EMA()"| EMA["Exponential Moving Average"]
    MA --> |"SMA()"| SMMA["Smoothed Moving Average"]
    MA --> |"WMA()"| WMA["Weighted Moving Average"]
    MA --> |"DMA()"| DMA["Dynamic Moving Average"]
```

### Statistical and Forecasting Functions

| Function | Description | Parameters |
|----------|-------------|------------|
| `AVEDEV(S, N)` | Average absolute deviation | S: series, N: periods |
| `SLOPE(S, N)` | Linear regression slope | S: series, N: periods |
| `FORCAST(S, N)` | Linear regression forecast | S: series, N: periods |
| `LAST(S, A, B)` | Test if condition true from A to B periods ago | S: boolean series, A,B: periods |

Sources: [MyTT.py:81-91]()

## Level 1: Application Functions

These functions build on Level 0 functions to provide higher-level operations useful in technical analysis.

### Condition Testing Functions

| Function | Description | Parameters |
|----------|-------------|------------|
| `COUNT(S, N)` | Count occurrences in N periods | S: boolean series, N: periods |
| `EVERY(S, N)` | Test if condition is true for all N periods | S: boolean series, N: periods |
| `EXIST(S, N)` | Test if condition is true for any period within N | S: boolean series, N: periods |
| `FILTER(S, N)` | Filter signals for N periods after occurrence | S: boolean series, N: periods |

Sources: [MyTT.py:94-105]()

### Period Analysis Functions

| Function | Description | Parameters |
|----------|-------------|------------|
| `BARSLAST(S)` | Periods since condition last true | S: boolean series |
| `BARSLASTCOUNT(S)` | Count consecutive true conditions | S: boolean series |
| `BARSSINCEN(S, N)` | Periods since first true condition within N periods | S: boolean series, N: periods |

Sources: [MyTT.py:107-118]()

```mermaid
flowchart TD
    subgraph "Period Analysis Functions"
        B1["BARSLAST()"]
        B2["BARSLASTCOUNT()"]
        B3["BARSSINCEN()"]
    end
    
    Input["Boolean Condition Series"] --> B1
    Input --> B2
    Input --> B3
    
    B1 --> Result1["Periods Since Last True"]
    B2 --> Result2["Count of Consecutive True Values"]
    B3 --> Result3["Periods Since First True in N Periods"]
```

### Crossover and Range Functions

| Function | Description | Parameters |
|----------|-------------|------------|
| `CROSS(S1, S2)` | Detect crossover between two series | S1, S2: series |
| `LONGCROSS(S1, S2, N)` | Detect crossover after N periods of non-crossing | S1, S2: series, N: periods |
| `VALUEWHEN(S, X)` | Value of X when condition S was last true | S: boolean series, X: series |
| `BETWEEN(S, A, B)` | Test if value is between A and B | S: series, A,B: bounds |
| `TOPRANGE(S)` | Periods since highest value | S: series |
| `LOWRANGE(S)` | Periods since lowest value | S: series |

Sources: [MyTT.py:120-140]()

## Implementation Details

The MyTT utility functions are implemented using NumPy and Pandas for efficient numerical operations:

```mermaid
flowchart TD
    subgraph "Core Dependencies"
        numpy["numpy - Array Operations"]
        pandas["pandas - Series Processing"]
    end
    
    subgraph "Function Implementation"
        basic["Basic Math Functions<br>(Direct NumPy Operations)"]
        series["Series Functions<br>(Pandas Series Methods)"]
        moving["Moving Averages<br>(Rolling & EWM Methods)"]
        stats["Statistical Functions<br>(Rolling Apply Methods)"]
    end
    
    numpy --> basic
    numpy --> series
    pandas --> series
    pandas --> moving
    pandas --> stats
    
    series & basic & moving & stats --> Level1["Level 1 Functions"]
```

Sources: [MyTT.py:19]()

Key implementation characteristics:

1. The functions all operate on NumPy arrays as inputs and outputs
2. Pandas Series objects are used internally for time series operations (like rolling windows)
3. Most functions are vectorized for performance, avoiding explicit loops
4. NaN values are typically produced for the initial periods where insufficient data exists

## Usage Examples

### Basic Math and Series Operations

```python
import numpy as np
from MyTT import RD, REF, DIFF, SUM

# Price series
prices = np.array([10.126, 11.845, 12.432, 12.125, 11.856])

# Round to 2 decimal places
rounded = RD(prices, 2)  # [10.13, 11.84, 12.43, 12.13, 11.86]

# Get previous day's price
prev_prices = REF(prices, 1)  # [nan, 10.126, 11.845, 12.432, 12.125]

# Calculate price changes
changes = DIFF(prices)  # [nan, 1.719, 0.587, -0.307, -0.269]

# 3-day rolling sum of changes
sum_changes = SUM(DIFF(prices), 3)  # [nan, nan, nan, 1.999, 0.011]
```

### Moving Averages and Crossovers

```python
import numpy as np
from MyTT import MA, EMA, CROSS

# Price series
prices = np.array([10, 11, 12, 11, 10, 11, 12, 13, 14, 15])

# Simple moving averages
sma5 = MA(prices, 5)  # 5-period simple moving average
sma10 = MA(prices, 10)  # 10-period simple moving average

# Exponential moving average
ema5 = EMA(prices, 5)  # 5-period exponential moving average

# Detect golden cross (short-term MA crosses above long-term MA)
golden_cross = CROSS(sma5, sma10)

# Detect death cross (short-term MA crosses below long-term MA)
death_cross = CROSS(sma10, sma5)
```

### Condition Testing and Period Analysis

```python
import numpy as np
from MyTT import COUNT, BARSLAST, EXIST

# Price series
prices = np.array([10, 11, 12, 11, 10, 11, 12, 13, 14, 15])
changes = DIFF(prices)  # [nan, 1, 1, -1, -1, 1, 1, 1, 1, 1]

# Count number of up days in last 5 days
up_days = COUNT(changes > 0, 5)

# Find bars since last down day
bars_since_down = BARSLAST(changes < 0)

# Check if any price above 14 in last 3 bars
any_high_price = EXIST(prices > 14, 3)
```

---

# Page: Technical Indicators API

# Technical Indicators API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive reference for all technical indicator functions available in the MyTT library. These functions are designed to be compatible with Chinese trading platforms like TongDaXin (通达信) and TongHuaShun (同花顺), while leveraging Python's numerical computation capabilities. For information on the core utility functions underlying these indicators, see [Utility Functions API](#5.1).

The technical indicators documented here represent Level 2 functions in the library's hierarchical design, built on top of Level 0 and Level 1 functions described in [Core Library Architecture](#2).

Sources: [MyTT.py:143-281](), [README.md:178-301]()

## API Structure and Organization

The technical indicators in MyTT are organized into a hierarchical structure that promotes code reuse and maintainability. All indicators are implemented using the core utility functions and application functions.

```mermaid
flowchart TD
    subgraph "Level 0: Core Utility Functions"
        L0A["Basic Math (RD, ABS, LN, etc.)"]
        L0B["Series Operations (REF, DIFF, SUM, etc.)"]
        L0C["Moving Averages (MA, EMA, SMA, WMA)"]
        L0D["Min/Max Functions (HHV, LLV, MAX, MIN)"]
        L0E["Statistics (STD, AVEDEV, SLOPE)"]
    end
    
    subgraph "Level 1: Application Functions"
        L1A["Condition Testing (COUNT, EVERY, EXIST)"]
        L1B["Period Analysis (BARSLAST, BARSLASTCOUNT)"]
        L1C["Crossover Detection (CROSS, LONGCROSS)"]
        L1D["Range Functions (TOPRANGE, LOWRANGE)"]
    end
    
    subgraph "Level 2: Technical Indicators"
        L2A["Trend Indicators"]
        L2B["Oscillator Indicators"]
        L2C["Volatility Indicators"]
        L2D["Volume Indicators"]
    end
    
    L0A & L0B & L0C & L0D & L0E --> L1A & L1B & L1C & L1D
    L1A & L1B & L1C & L1D --> L2A & L2B & L2C & L2D
```

Sources: [MyTT.py:21-140](), [MyTT.py:143-281]()

## Function Signature Pattern

All technical indicator functions follow a consistent pattern:

1. Input parameters are primarily numpy arrays or lists (typically price and volume data)
2. Optional parameters for period lengths have sensible defaults
3. Return values are either single arrays or tuples of arrays for indicators with multiple components
4. All functions are designed to operate on time series data (sequence in, sequence out)

The typical indicator function usage looks like:

```python
# Example usage pattern
CLOSE = df.close.values  # Define price arrays
HIGH = df.high.values
LOW = df.low.values
VOL = df.volume.values

# Calculate indicator
indicator1, indicator2 = INDICATOR_FUNCTION(CLOSE, HIGH, LOW, param1=value1)
```

Sources: [MyTT.py:143-281](), [README.md:48-60]()

## Technical Indicators by Category

### Trend Indicators

```mermaid
graph TD
    subgraph "Trend Indicators"
        MACD["MACD(CLOSE, SHORT, LONG, M)"]
        TRIX["TRIX(CLOSE, M1, M2)"]
        BIAS["BIAS(CLOSE, L1, L2, L3)"]
        BBI["BBI(CLOSE, M1, M2, M3, M4)"]
        DMI["DMI(CLOSE, HIGH, LOW, M1, M2)"]
        DFMA["DFMA(CLOSE, N1, N2, M)"]
        DPO["DPO(CLOSE, M1, M2, M3)"]
        MTM["MTM(CLOSE, N, M)"]
        ROC["ROC(CLOSE, N, M)"]
        EXPMA["EXPMA(CLOSE, N1, N2)"]
    end
    
    PRICE["Price Data (CLOSE, HIGH, LOW)"] --> MACD & TRIX & BIAS & BBI & DMI & DFMA & DPO & MTM & ROC & EXPMA
```

Sources: [MyTT.py:144-147](), [MyTT.py:211-215](), [MyTT.py:163-167](), [MyTT.py:188-189](), [MyTT.py:191-199](), [MyTT.py:240-242](), [MyTT.py:231-233](), [MyTT.py:244-246](), [MyTT.py:253-255](), [MyTT.py:257-258]()

### Oscillator Indicators

```mermaid
graph TD
    subgraph "Oscillator Indicators"
        RSI["RSI(CLOSE, N)"]
        KDJ["KDJ(CLOSE, HIGH, LOW, N, M1, M2)"]
        CCI["CCI(CLOSE, HIGH, LOW, N)"]
        WR["WR(CLOSE, HIGH, LOW, N, N1)"]
        PSY["PSY(CLOSE, N, M)"]
        ASI["ASI(OPEN, CLOSE, HIGH, LOW, M1, M2)"]
        BRAR["BRAR(OPEN, CLOSE, HIGH, LOW, M1)"]
        CR["CR(CLOSE, HIGH, LOW, N)"]
    end
    
    PRICE["Price Data (CLOSE, HIGH, LOW, OPEN)"] --> RSI & KDJ & CCI & WR & PSY & ASI & BRAR & CR
```

Sources: [MyTT.py:154-156](), [MyTT.py:149-152](), [MyTT.py:180-182](), [MyTT.py:158-161](), [MyTT.py:175-178](), [MyTT.py:268-274](), [MyTT.py:235-238](), [MyTT.py:221-223]()

### Volatility Indicators

```mermaid
graph TD
    subgraph "Volatility Indicators"
        BOLL["BOLL(CLOSE, N, P)"]
        ATR["ATR(CLOSE, HIGH, LOW, N)"]
        TAQ["TAQ(HIGH, LOW, N)"]
        KTN["KTN(CLOSE, HIGH, LOW, N, M)"]
        MASS["MASS(HIGH, LOW, N1, N2, M)"]
        XSII["XSII(CLOSE, HIGH, LOW, N, M)"]
    end
    
    PRICE["Price Data (CLOSE, HIGH, LOW)"] --> BOLL & ATR & TAQ & KTN & MASS & XSII
```

Sources: [MyTT.py:169-173](), [MyTT.py:184-186](), [MyTT.py:201-203](), [MyTT.py:205-209](), [MyTT.py:248-251](), [MyTT.py:276-281]()

### Volume Indicators

```mermaid
graph TD
    subgraph "Volume Indicators"
        OBV["OBV(CLOSE, VOL)"]
        MFI["MFI(CLOSE, HIGH, LOW, VOL, N)"]
        VR["VR(CLOSE, VOL, M1)"]
        EMV["EMV(HIGH, LOW, VOL, N, M)"]
    end
    
    PRICE["Price Data (CLOSE, HIGH, LOW)"] --> OBV & MFI & VR & EMV
    VOLUME["Volume Data (VOL)"] --> OBV & MFI & VR & EMV
```

Sources: [MyTT.py:260-261](), [MyTT.py:263-266](), [MyTT.py:217-219](), [MyTT.py:225-228]()

## Detailed API Reference

### Trend Indicators

#### MACD (Moving Average Convergence Divergence)

```
MACD(CLOSE, SHORT=12, LONG=26, M=9)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `SHORT`: Short period for EMA calculation (default: 12)
- `LONG`: Long period for EMA calculation (default: 26)
- `M`: Signal line period (default: 9)

**Returns:**
- `DIF`: MACD line (difference between short and long EMAs)
- `DEA`: Signal line (EMA of DIF)
- `MACD`: Histogram (DIF-DEA)*2

**Implementation:**
[MyTT.py:144-147]()

#### TRIX (Triple Exponential Average)

```
TRIX(CLOSE, M1=12, M2=20)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `M1`: Period for triple EMA (default: 12)
- `M2`: Period for MA of TRIX (default: 20)

**Returns:**
- `TRIX`: Triple EMA percentage change
- `TRMA`: Moving average of TRIX

**Implementation:**
[MyTT.py:211-215]()

#### BIAS (Bias Ratio)

```
BIAS(CLOSE, L1=6, L2=12, L3=24)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `L1`: Short period (default: 6)
- `L2`: Medium period (default: 12)
- `L3`: Long period (default: 24)

**Returns:**
- `BIAS1`: Short-term bias
- `BIAS2`: Medium-term bias
- `BIAS3`: Long-term bias

**Implementation:**
[MyTT.py:163-167]()

#### BBI (Bull and Bear Index)

```
BBI(CLOSE, M1=3, M2=6, M3=12, M4=20)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `M1`, `M2`, `M3`, `M4`: Periods for moving averages (defaults: 3, 6, 12, 20)

**Returns:**
- Average of four moving averages

**Implementation:**
[MyTT.py:188-189]()

#### DMI (Directional Movement Index)

```
DMI(CLOSE, HIGH, LOW, M1=14, M2=6)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `M1`: Period for indicators (default: 14)
- `M2`: Period for ADX smoothing (default: 6)

**Returns:**
- `PDI`: Positive directional indicator
- `MDI`: Negative directional indicator
- `ADX`: Average directional movement index
- `ADXR`: Smoothed ADX

**Implementation:**
[MyTT.py:191-199]()

#### DFMA (Difference of Moving Average)

```
DFMA(CLOSE, N1=10, N2=50, M=10)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `N1`: Short period (default: 10)
- `N2`: Long period (default: 50)
- `M`: Signal line period (default: 10)

**Returns:**
- `DIF`: Difference between short and long MA
- `DIFMA`: Moving average of DIF

**Note:** This is known as DMA in TongDaXin and New DMA in TongHuaShun.

**Implementation:**
[MyTT.py:240-242]()

#### DPO (Detrended Price Oscillator)

```
DPO(CLOSE, M1=20, M2=10, M3=6)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `M1`: MA period (default: 20)
- `M2`: Displacement (default: 10)
- `M3`: Signal line period (default: 6)

**Returns:**
- `DPO`: Detrended price oscillator
- `MADPO`: Signal line

**Implementation:**
[MyTT.py:231-233]()

#### MTM (Momentum)

```
MTM(CLOSE, N=12, M=6)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `N`: Momentum period (default: 12)
- `M`: Signal line period (default: 6)

**Returns:**
- `MTM`: Momentum line
- `MTMMA`: Signal line

**Implementation:**
[MyTT.py:244-246]()

#### ROC (Rate of Change)

```
ROC(CLOSE, N=12, M=6)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `N`: Rate of change period (default: 12)
- `M`: Signal line period (default: 6)

**Returns:**
- `ROC`: Rate of change
- `MAROC`: Signal line

**Implementation:**
[MyTT.py:253-255]()

#### EXPMA (Exponential Moving Average)

```
EXPMA(CLOSE, N1=12, N2=50)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `N1`: Short period (default: 12)
- `N2`: Long period (default: 50)

**Returns:**
- Short-term EMA
- Long-term EMA

**Implementation:**
[MyTT.py:257-258]()

### Oscillator Indicators

#### RSI (Relative Strength Index)

```
RSI(CLOSE, N=24)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `N`: RSI period (default: 24)

**Returns:**
- RSI value (0-100)

**Implementation:**
[MyTT.py:154-156]()

#### KDJ (Stochastic Oscillator)

```
KDJ(CLOSE, HIGH, LOW, N=9, M1=3, M2=3)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `N`: Lookback period (default: 9)
- `M1`: K smoothing (default: 3)
- `M2`: D smoothing (default: 3)

**Returns:**
- `K`: K line
- `D`: D line
- `J`: J line

**Implementation:**
[MyTT.py:149-152]()

#### CCI (Commodity Channel Index)

```
CCI(CLOSE, HIGH, LOW, N=14)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `N`: CCI period (default: 14)

**Returns:**
- CCI value

**Implementation:**
[MyTT.py:180-182]()

#### WR (Williams %R)

```
WR(CLOSE, HIGH, LOW, N=10, N1=6)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `N`: Main period (default: 10)
- `N1`: Secondary period (default: 6)

**Returns:**
- `WR`: Main Williams %R
- `WR1`: Secondary Williams %R

**Implementation:**
[MyTT.py:158-161]()

#### PSY (Psychological Line)

```
PSY(CLOSE, N=12, M=6)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `N`: Psychological line period (default: 12)
- `M`: Signal line period (default: 6)

**Returns:**
- `PSY`: Psychological line
- `PSYMA`: Signal line

**Implementation:**
[MyTT.py:175-178]()

#### ASI (Accumulation Swing Index)

```
ASI(OPEN, CLOSE, HIGH, LOW, M1=26, M2=10)
```

**Parameters:**
- `OPEN`: Array of opening prices
- `CLOSE`: Array of closing prices
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `M1`: ASI period (default: 26)
- `M2`: Signal line period (default: 10)

**Returns:**
- `ASI`: Accumulation swing index
- `ASIT`: Signal line

**Implementation:**
[MyTT.py:268-274]()

#### BRAR (BR and AR)

```
BRAR(OPEN, CLOSE, HIGH, LOW, M1=26)
```

**Parameters:**
- `OPEN`: Array of opening prices
- `CLOSE`: Array of closing prices
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `M1`: Calculation period (default: 26)

**Returns:**
- `AR`: AR value
- `BR`: BR value

**Implementation:**
[MyTT.py:235-238]()

#### CR (Price Momentum)

```
CR(CLOSE, HIGH, LOW, N=20)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `N`: CR period (default: 20)

**Returns:**
- CR value

**Implementation:**
[MyTT.py:221-223]()

### Volatility Indicators

#### BOLL (Bollinger Bands)

```
BOLL(CLOSE, N=20, P=2)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `N`: Bollinger Bands period (default: 20)
- `P`: Standard deviation multiplier (default: 2)

**Returns:**
- `UPPER`: Upper band
- `MID`: Middle band (simple moving average)
- `LOWER`: Lower band

**Implementation:**
[MyTT.py:169-173]()

#### ATR (Average True Range)

```
ATR(CLOSE, HIGH, LOW, N=20)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `N`: ATR period (default: 20)

**Returns:**
- ATR value

**Implementation:**
[MyTT.py:184-186]()

#### TAQ (Turtle Trading Channel/Donchian Channel)

```
TAQ(HIGH, LOW, N)
```

**Parameters:**
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `N`: Channel period

**Returns:**
- `UP`: Upper channel line
- `MID`: Middle channel line
- `DOWN`: Lower channel line

**Note:** Also known as the Turtle Trading Channel, this indicator is described in the source as "大道至简，能穿越牛熊" (simple but profound, can traverse bull and bear markets).

**Implementation:**
[MyTT.py:201-203]()

#### KTN (Keltner Channel)

```
KTN(CLOSE, HIGH, LOW, N=20, M=10)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `N`: Keltner channel period (default: 20)
- `M`: ATR period (default: 10)

**Returns:**
- `UPPER`: Upper channel line
- `MID`: Middle channel line
- `LOWER`: Lower channel line

**Implementation:**
[MyTT.py:205-209]()

#### MASS (Mass Index)

```
MASS(HIGH, LOW, N1=9, N2=25, M=6)
```

**Parameters:**
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `N1`: First EMA period (default: 9)
- `N2`: Mass index period (default: 25)
- `M`: Signal line period (default: 6)

**Returns:**
- `MASS`: Mass index
- `MA_MASS`: Signal line

**Implementation:**
[MyTT.py:248-251]()

#### XSII (Xueqiu Trend Channel II)

```
XSII(CLOSE, HIGH, LOW, N=102, M=7)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `N`: Channel parameter (default: 102)
- `M`: Channel width parameter (default: 7)

**Returns:**
- `TD1`: First channel line
- `TD2`: Second channel line
- `TD3`: Third channel line
- `TD4`: Fourth channel line

**Implementation:**
[MyTT.py:276-281]()

### Volume Indicators

#### OBV (On Balance Volume)

```
OBV(CLOSE, VOL)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `VOL`: Array of volume data

**Returns:**
- OBV value (scaled by 10000)

**Implementation:**
[MyTT.py:260-261]()

#### MFI (Money Flow Index)

```
MFI(CLOSE, HIGH, LOW, VOL, N=14)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `VOL`: Array of volume data
- `N`: MFI period (default: 14)

**Returns:**
- MFI value (0-100)

**Note:** Described in the source as "volume-based RSI".

**Implementation:**
[MyTT.py:263-266]()

#### VR (Volume Ratio)

```
VR(CLOSE, VOL, M1=26)
```

**Parameters:**
- `CLOSE`: Array of closing prices
- `VOL`: Array of volume data
- `M1`: VR period (default: 26)

**Returns:**
- VR value

**Implementation:**
[MyTT.py:217-219]()

#### EMV (Ease of Movement)

```
EMV(HIGH, LOW, VOL, N=14, M=9)
```

**Parameters:**
- `HIGH`: Array of high prices
- `LOW`: Array of low prices
- `VOL`: Array of volume data
- `N`: EMV period (default: 14)
- `M`: Signal line period (default: 9)

**Returns:**
- `EMV`: Ease of movement value
- `MAEMV`: Signal line

**Implementation:**
[MyTT.py:225-228]()

## Example of Indicator Calculation Flow

The following diagram illustrates the calculation flow for the MACD indicator, demonstrating how the technical indicators are built upon lower-level functions:

```mermaid
graph TD
    subgraph "Input Data"
        CLOSE["CLOSE Price Array"]
    end
    
    subgraph "Level 0 Function Calls"
        EMA_SHORT["EMA(CLOSE, SHORT)"]
        EMA_LONG["EMA(CLOSE, LONG)"]
        EMA_DIF["EMA(DIF, M)"]
    end
    
    subgraph "MACD Calculation"
        DIF["DIF = EMA_SHORT - EMA_LONG"]
        DEA["DEA = EMA(DIF, M)"]
        MACD["MACD = (DIF-DEA) * 2"]
    end
    
    subgraph "Output"
        RET["Return DIF, DEA, MACD"]
    end
    
    CLOSE --> EMA_SHORT
    CLOSE --> EMA_LONG
    EMA_SHORT --> DIF
    EMA_LONG --> DIF
    DIF --> EMA_DIF
    EMA_DIF --> DEA
    DIF --> MACD
    DEA --> MACD
    DIF --> RET
    DEA --> RET
    MACD --> RET
```

Sources: [MyTT.py:144-147](), [README.md:181-184]()

## Usage Guidelines

1. All indicators are designed to process multiple days of data simultaneously (sequence in, sequence out)
2. For better precision, ensure you have sufficient historical data (at least 120 days recommended for EMA-based indicators)
3. Results are precise to 2 decimal places, matching TongDaXin and TongHuaShun platforms
4. To access only the latest value of an indicator, use `RET(indicator)` or `indicator[-1]`

Sources: [README.md:56-58](), [MyTT.py:24]()