<!-- source: DeepWiki mcp.deepwiki.com · repo shinnytech/tqsdk-python · page 5 Technical Analysis · fetched 2026-11-12 -->

# Technical Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [tqsdk/demo/ta_option.py](tqsdk/demo/ta_option.py)
- [tqsdk/ta.py](tqsdk/ta.py)
- [tqsdk/tafunc.py](tqsdk/tafunc.py)

</details>



This document covers TqSdk's comprehensive technical analysis capabilities, including fundamental mathematical functions, technical indicators, and option pricing models. The technical analysis system is implemented through two main modules: `tqsdk.tafunc` for core mathematical functions and `tqsdk.ta` for complete technical indicators.

For details on core mathematical building blocks, see [Base Functions](#5.1).
For details on standard market indicators like MACD and RSI, see [Indicators](#5.2).
For details on Greeks and Black-Scholes pricing, see [Option Analysis](#5.3).

## System Architecture

The technical analysis system follows a layered architecture where basic mathematical functions form the foundation for complex technical indicators. It heavily leverages `pandas` and `numpy` for vectorized calculations on market data series.

### Technical Analysis Module Structure

```mermaid
graph TB
    subgraph "User Interface Layer"
        UserStrategy["User Strategy Code"]
        JupyterNotebook["Jupyter Notebook Analysis"]
        Demo["tqsdk.demo.ta_option"]
    end
    
    subgraph "Technical Indicators Layer [tqsdk.ta]"
        MACD["MACD()"]
        RSI["RSI()"]
        ATR["ATR()"]
        BOLL["BOLL()"]
        KDJ["KDJ()"]
        DMI["DMI()"]
        OptionIndicators["BS_VALUE()<br/>OPTION_GREEKS()<br/>OPTION_IMPV()"]
    end
    
    subgraph "Base Functions Layer [tqsdk.tafunc]"
        BasicMath["ma(), ema(), sma()<br/>std(), ref()"]
        CrossFunctions["crossup(), crossdown()"]
        StatFunctions["hhv(), llv(), count()<br/>exist(), every()"]
        OptionPricing["get_bs_price()<br/>get_delta(), get_gamma()<br/>get_theta(), get_vega()"]
        TimeUtils["_timestamp_nano_to_str()<br/>_datetime_to_timestamp_nano()"]
    end
    
    subgraph "Data Sources [tqsdk.api]"
        MarketData["Market Data<br/>get_kline_serial()"]
        QuoteData["Quote Objects<br/>get_quote()"]
    end
    
    UserStrategy --> MACD
    UserStrategy --> RSI
    UserStrategy --> OptionIndicators
    JupyterNotebook --> BasicMath
    Demo --> OptionIndicators
    
    MACD --> BasicMath
    RSI --> BasicMath
    ATR --> BasicMath
    BOLL --> BasicMath
    KDJ --> BasicMath
    DMI --> BasicMath
    OptionIndicators --> OptionPricing
    
    BasicMath --> MarketData
    OptionPricing --> QuoteData
    StatFunctions --> MarketData
```

**Sources:** [tqsdk/tafunc.py:1-22](), [tqsdk/ta.py:1-16](), [tqsdk/demo/ta_option.py:1-36]()

### Function Categories and Data Flow

```mermaid
graph LR
    subgraph "Input Entities"
        KlineData["pandas.DataFrame<br/>(from get_kline_serial)"]
        QuoteData["TqQuote Object<br/>(from get_quote)"]
    end
    
    subgraph "tafunc Core Entities"
        MovingAverages["ma()<br/>ema()<br/>sma()<br/>ema2()"]
        Statistical["std()<br/>hhv()<br/>llv()"]
        Logical["crossup()<br/>crossdown()<br/>count()"]
        Mathematical["ref()"]
    end
    
    subgraph "ta Indicator Entities"
        TrendIndicators["MACD()<br/>DMA()<br/>EXPMA()"]
        MomentumIndicators["RSI()<br/>KDJ()<br/>WR()"]
        VolatilityIndicators["ATR()<br/>BOLL()"]
    end
    
    KlineData --> MovingAverages
    KlineData --> Statistical
    KlineData --> TrendIndicators
    KlineData --> MomentumIndicators
    QuoteData --> MovingAverages
    
    MovingAverages --> TrendIndicators
    Statistical --> VolatilityIndicators
    Logical --> MomentumIndicators
```

**Sources:** [tqsdk/tafunc.py:24-283](), [tqsdk/ta.py:18-257]()

## Base Functions (tafunc)

The `tqsdk.tafunc` module provides fundamental mathematical and statistical functions that serve as building blocks. These functions typically take `pandas.Series` as input and return `pandas.Series` to allow for easy chaining and integration with K-line dataframes.

### Core Mathematical Functions

| Function | Purpose | Parameters | Implementation |
|----------|---------|------------|----------------|
| `ma(series, n)` | Simple moving average | series, period | `series.rolling(n).mean()` |
| `ema(series, n)` | Exponential moving average | series, period | `series.ewm(span=n).mean()` |
| `sma(series, n, m)` | Extended exponential weighted MA | series, period, weight | `series.ewm(alpha=m/n).mean()` |
| `std(series, n)` | Standard deviation | series, period | `series.rolling(n).std()` |
| `ref(series, n)` | Reference (shift) function | series, shift_periods | `series.shift(n)` |

**Sources:** [tqsdk/tafunc.py:24-172]()

For a complete list of mathematical and statistical utilities, see [Base Functions](#5.1).

## Technical Indicators (ta)

The `tqsdk.ta` module provides high-level technical indicators. Unlike `tafunc`, these functions generally take a `pandas.DataFrame` (representing a K-line series) and return a `pandas.DataFrame` containing the calculated indicator components (e.g., the "diff", "dea", and "bar" columns for MACD).

### Major Indicator Categories

- **Trend Indicators**: Includes `MACD`, `DMA`, and `EXPMA` for identifying market direction. [tqsdk/ta.py:227-257]()
- **Momentum Indicators**: Includes `RSI`, `KDJ`, and `WR` for identifying overbought/oversold conditions. [tqsdk/ta.py:181-224]()
- **Volatility Indicators**: Includes `ATR` (Average True Range) and `BOLL` (Bollinger Bands). [tqsdk/ta.py:18-126]()

For details on specific indicator parameters and return columns, see [Indicators](#5.2).

## Option Analysis

TqSdk provides specialized functions for option traders, including Black-Scholes model implementations and Greeks calculations. These are split between `tafunc` (for raw calculations) and `ta` (for DataFrame-based analysis).

### Analysis Capabilities

- **Pricing Models**: Implementation of the Black-Scholes model via `BS_VALUE`. [tqsdk/demo/ta_option.py:15-16]()
- **Greeks**: Calculation of Delta, Gamma, Theta, Vega, and Rho using `OPTION_GREEKS`. [tqsdk/demo/ta_option.py:28-33]()
- **Volatility**: Support for both historical volatility (`get_his_volatility`) and implied volatility (`OPTION_IMPV`). [tqsdk/demo/ta_option.py:11-25]()

For a deep dive into option pricing and risk metrics, see [Option Analysis](#5.3).

## Integration with TqSdk Core

The technical analysis modules are designed to work directly with the data structures returned by `TqApi`.

```python
from tqsdk import TqApi, TqAuth, tafunc
from tqsdk.ta import MACD

api = TqApi(auth=TqAuth("user", "pass"))
# 1. Get K-line data (returns pandas.DataFrame)
klines = api.get_kline_serial("SHFE.cu2009", 60)

# 2. Use ta module for complex indicators
macd_data = MACD(klines, 12, 26, 9)

# 3. Use tafunc for custom logic
ma5 = tafunc.ma(klines.close, 5)
cross_up = tafunc.crossup(klines.close, ma5)
```

**Sources:** [tqsdk/tafunc.py:40-47](), [tqsdk/ta.py:230-240]()

---

