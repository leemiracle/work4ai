<!-- source: DeepWiki mcp.deepwiki.com · repo myhhub/stock · page 3 Financial Analysis Engine · fetched 2026-11-12 -->

# Financial Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/core/indicator/calculate_indicator.py](instock/core/indicator/calculate_indicator.py)
- [instock/core/kline/__init__.py](instock/core/kline/__init__.py)
- [instock/core/kline/indicator_web_dic.py](instock/core/kline/indicator_web_dic.py)
- [instock/core/pattern/pattern_recognitions.py](instock/core/pattern/pattern_recognitions.py)

</details>



The Financial Analysis Engine is the core computational component of the InStock system responsible for technical analysis calculations, pattern recognition, and quantitative metrics generation. This engine processes historical price and volume data to produce 80+ technical indicators and identify 61+ K-line patterns for investment decision support.

For information about trading strategies that utilize these analysis outputs, see [Trading Strategies](#4). For web visualization of analysis results, see [K-line Charts and Technical Visualization](#5.3).

## Core Components Overview

The Financial Analysis Engine consists of three primary modules that work together to provide comprehensive technical analysis capabilities:

```mermaid
graph TB
    subgraph "Financial Analysis Engine"
        TechIndicators["Technical Indicators<br/>calculate_indicator.py"]
        PatternRec["Pattern Recognition<br/>pattern_recognitions.py"]
        IndicatorMeta["Indicator Metadata<br/>indicator_web_dic.py"]
    end
    
    subgraph "External Dependencies"
        TALib["TA-Lib Library<br/>80+ Technical Functions"]
        NumPy["NumPy<br/>Mathematical Operations"]
        Pandas["Pandas<br/>Data Manipulation"]
    end
    
    subgraph "Input Data"
        OHLCV["OHLCV Price Data<br/>(Open, High, Low, Close, Volume)"]
        MarketData["Market Metadata<br/>(Amount, p_change)"]
    end
    
    subgraph "Output Products"
        Indicators["Technical Indicators<br/>(MACD, RSI, BOLL, etc.)"]
        Patterns["Candlestick Patterns<br/>(Hammer, Doji, Engulfing, etc.)"]
        Signals["Trading Signals<br/>(Buy/Sell Recommendations)"]
    end
    
    OHLCV --> TechIndicators
    MarketData --> TechIndicators
    
    OHLCV --> PatternRec
    
    TechIndicators --> Indicators
    PatternRec --> Patterns
    
    Indicators --> Signals
    Patterns --> Signals
    
    TALib --> TechIndicators
    NumPy --> TechIndicators
    Pandas --> TechIndicators
    
    IndicatorMeta --> TechIndicators
```

Sources: [instock/core/indicator/calculate_indicator.py:1-453](), [instock/core/pattern/pattern_recognitions.py:1-71](), [instock/core/kline/indicator_web_dic.py:1-200]()

## Technical Indicators Module

The technical indicators module implements comprehensive calculations for market analysis through the `calculate_indicator.py` module. The primary entry point is the `get_indicators()` function which processes OHLCV data and returns a DataFrame with calculated indicators.

### Indicator Calculation Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        InputData["OHLCV DataFrame"]
        DateFilter["Date Filtering<br/>(end_date parameter)"]
        ThresholdFilter["Threshold Filtering<br/>(calc_threshold parameter)"]
    end
    
    subgraph "Calculation Engine"
        TALibCalls["TA-Lib Function Calls<br/>(tl.MACD, tl.RSI, etc.)"]
        CustomCalc["Custom Calculations<br/>(Supertrend, DMI, etc.)"]
        NaNHandling["NaN/Inf Value Handling<br/>(np.errstate context)"]
    end
    
    subgraph "Indicator Categories"
        TrendInd["Trend Indicators<br/>(MACD, TRIX, DMA)"]
        MomentumInd["Momentum Indicators<br/>(RSI, KDJ, CCI)"]
        VolumeInd["Volume Indicators<br/>(OBV, VR, MFI)"]
        VolatilityInd["Volatility Indicators<br/>(ATR, BOLL, ENE)"]
    end
    
    InputData --> DateFilter
    DateFilter --> ThresholdFilter
    ThresholdFilter --> TALibCalls
    ThresholdFilter --> CustomCalc
    
    TALibCalls --> NaNHandling
    CustomCalc --> NaNHandling
    
    NaNHandling --> TrendInd
    NaNHandling --> MomentumInd
    NaNHandling --> VolumeInd
    NaNHandling --> VolatilityInd
```

Sources: [instock/core/indicator/calculate_indicator.py:13-411]()

### Key Technical Indicators

The system implements the following major indicator categories:

| Category | Indicators | TA-Lib Functions Used |
|----------|------------|----------------------|
| **Trend Following** | MACD, TRIX, DMA, TEMA | `tl.MACD()`, `tl.TRIX()`, `tl.TEMA()` |
| **Momentum Oscillators** | RSI, KDJ, CCI, W&R | `tl.RSI()`, `tl.STOCH()`, `tl.CCI()`, `tl.WILLR()` |
| **Volume Analysis** | OBV, VR, MFI, VWMA | `tl.OBV()`, `tl.MFI()` (custom VR/VWMA) |
| **Volatility Measures** | ATR, BOLL, Supertrend | `tl.ATR()`, `tl.BBANDS()` (custom Supertrend) |
| **Directional Movement** | DMI, ADX, PDI, MDI | Custom implementation based on TA-Lib ATR |

Sources: [instock/core/indicator/calculate_indicator.py:33-404](), [instock/core/kline/indicator_web_dic.py:9-199]()

### Advanced Indicator Implementations

Several indicators use custom implementations that differ from standard TA-Lib calculations:

**Supertrend Calculation** [instock/core/indicator/calculate_indicator.py:225-278]():
- Uses custom iterative logic for dynamic support/resistance levels
- Combines ATR-based volatility with price action analysis
- Implements state-based trend following logic

**DMI (Directional Movement Index)** [instock/core/indicator/calculate_indicator.py:128-152]():
- Custom implementation following stockstats methodology
- Uses EMA smoothing instead of standard Wilder's smoothing
- Calculates PDI, MDI, DX, ADX, and ADXR components

**CR (Price Momentum)** [instock/core/indicator/calculate_indicator.py:61-77]():
- Utilizes mean price calculation (`amount/volume`)
- Implements 26-period momentum analysis
- Includes multiple moving average crossovers

Sources: [instock/core/indicator/calculate_indicator.py:61-278]()

## Pattern Recognition Module

The pattern recognition system identifies candlestick patterns and chart formations through the `pattern_recognitions.py` module. This module integrates with TA-Lib's pattern recognition functions to detect 61+ different K-line patterns.

### Pattern Recognition Architecture

```mermaid
graph TB
    subgraph "Pattern Recognition Flow"
        InputOHLC["OHLC Data Input<br/>(Open, High, Low, Close)"]
        PatternEngine["Pattern Engine<br/>get_pattern_recognitions()"]
        TALibPatterns["TA-Lib Pattern Functions<br/>(CDL functions)"]
    end
    
    subgraph "Pattern Categories"
        Reversal["Reversal Patterns<br/>(Hammer, Doji, Engulfing)"]
        Continuation["Continuation Patterns<br/>(Gap patterns, Flags)"]
        Indecision["Indecision Patterns<br/>(Spinning tops, Stars)"]
    end
    
    subgraph "Pattern Output"
        PatternSignals["Pattern Signals<br/>(0, +100, -100)"]
        StockResults["Stock-specific Results<br/>get_pattern_recognition()"]
        FilteredResults["Filtered Active Patterns"]
    end
    
    InputOHLC --> PatternEngine
    PatternEngine --> TALibPatterns
    
    TALibPatterns --> Reversal
    TALibPatterns --> Continuation  
    TALibPatterns --> Indecision
    
    Reversal --> PatternSignals
    Continuation --> PatternSignals
    Indecision --> PatternSignals
    
    PatternSignals --> StockResults
    StockResults --> FilteredResults
```

Sources: [instock/core/pattern/pattern_recognitions.py:10-70]()

### Pattern Recognition Functions

The module provides two primary functions for pattern analysis:

**`get_pattern_recognitions()`** [instock/core/pattern/pattern_recognitions.py:10-34]():
- Processes full DataFrame of OHLC data
- Applies TA-Lib pattern recognition functions via `stock_column` mapping
- Returns comprehensive pattern analysis results

**`get_pattern_recognition()`** [instock/core/pattern/pattern_recognitions.py:37-70]():
- Analyzes patterns for individual stocks
- Filters results to return only active patterns (non-zero values)
- Used in daily batch processing for pattern identification

The pattern recognition system uses a dictionary-based approach where each pattern type maps to its corresponding TA-Lib CDL function, enabling dynamic pattern detection across all supported candlestick formations.

Sources: [instock/core/pattern/pattern_recognitions.py:22-66]()

## Indicator Metadata and Web Integration

The `indicator_web_dic.py` module provides comprehensive metadata for web visualization and user interface generation. This module defines the `indicators_dic` array containing structured information about each technical indicator.

### Indicator Metadata Structure

Each indicator entry contains:
- **Title**: Display name for web interface
- **Description**: HTML description with external documentation links  
- **Data Columns**: Tuple of database column names for the indicator

```mermaid
graph LR
    subgraph "Indicator Metadata System"
        MetaDict["indicators_dic Array<br/>25+ Indicator Definitions"]
        WebInterface["Web Visualization<br/>Chart Generation"]
        Documentation["External Links<br/>Technical Analysis Guides"]
    end
    
    subgraph "Indicator Categories in Metadata"
        TrendMeta["Trend Indicators<br/>(MACD, TRIX, DMA, TEMA)"]
        OscillatorMeta["Oscillators<br/>(RSI, KDJ, CCI, W&R)"] 
        VolumeMeta["Volume Indicators<br/>(OBV, VR, MFI)"]
        VolatilityMeta["Volatility Bands<br/>(BOLL, ENE, ATR)"]
    end
    
    MetaDict --> TrendMeta
    MetaDict --> OscillatorMeta
    MetaDict --> VolumeMeta
    MetaDict --> VolatilityMeta
    
    TrendMeta --> WebInterface
    OscillatorMeta --> WebInterface
    VolumeMeta --> WebInterface
    VolatilityMeta --> WebInterface
    
    MetaDict --> Documentation
```

Sources: [instock/core/kline/indicator_web_dic.py:8-199]()

### Key Indicator Definitions

The metadata system includes comprehensive definitions for major indicators:

**MACD Configuration** [instock/core/kline/indicator_web_dic.py:10-15]():
```python
{
    "title": "MACD",
    "desc": "平滑异同移动平均指标(MACD)",
    "dic": ("macd", "macds", "macdh")
}
```

**Bollinger Bands Configuration** [instock/core/kline/indicator_web_dic.py:35-39]():
```python
{
    "title": "BOLL", 
    "desc": "布林线指标(BOLL)",
    "dic": ("close", "boll_ub", "boll", "boll_lb")
}
```

This metadata structure enables dynamic web interface generation and provides consistent indicator documentation across the system.

Sources: [instock/core/kline/indicator_web_dic.py:9-198]()

## Data Processing Pipeline

The Financial Analysis Engine integrates with the broader InStock system through a structured data processing pipeline that handles both batch and real-time analysis requirements.

### Analysis Processing Flow

```mermaid
graph TB
    subgraph "Input Data Pipeline"
        StockData["Stock Historical Data<br/>(CN_STOCK_SPOT table)"]
        RealtimeData["Real-time Market Data<br/>(Live price feeds)"]
    end
    
    subgraph "Analysis Engine Processing" 
        DataValidation["Data Validation<br/>(Length checks, NaN handling)"]
        IndicatorCalc["Indicator Calculations<br/>get_indicators()"]
        PatternAnalysis["Pattern Recognition<br/>get_pattern_recognitions()"]
        ResultAggregation["Result Aggregation<br/>(DataFrame assembly)"]
    end
    
    subgraph "Output Storage"
        IndicatorTable["CN_STOCK_INDICATORS<br/>(Technical indicators)"]
        PatternTable["CN_STOCK_KLINE_PATTERN<br/>(Pattern results)"]
        StrategyInput["Strategy Analysis Input<br/>(For trading decisions)"]
    end
    
    subgraph "Error Handling"
        ExceptionLog["Exception Logging<br/>(Code-specific errors)"]
        FallbackValues["Fallback Values<br/>(Zero values for failed calculations)"]
    end
    
    StockData --> DataValidation
    RealtimeData --> DataValidation
    
    DataValidation --> IndicatorCalc
    DataValidation --> PatternAnalysis
    
    IndicatorCalc --> ResultAggregation
    PatternAnalysis --> ResultAggregation
    
    ResultAggregation --> IndicatorTable
    ResultAggregation --> PatternTable
    ResultAggregation --> StrategyInput
    
    IndicatorCalc --> ExceptionLog
    PatternAnalysis --> ExceptionLog
    ExceptionLog --> FallbackValues
```

Sources: [instock/core/indicator/calculate_indicator.py:409-452](), [instock/core/pattern/pattern_recognitions.py:67-70]()

### Batch Processing Integration

The Financial Analysis Engine integrates with daily job processing through standardized interfaces:

**Single Stock Analysis** [instock/core/indicator/calculate_indicator.py:414-452]():
- `get_indicator()` function processes individual stock data
- Handles data validation and fallback value generation
- Returns pandas Series with calculated indicator values
- Integrates with daily indicator processing jobs

**Pattern Recognition Batch Processing** [instock/core/pattern/pattern_recognitions.py:37-70]():
- `get_pattern_recognition()` function for individual stock patterns
- Filters results to return only active pattern signals
- Provides code-specific pattern analysis for daily jobs

The engine's modular design enables both real-time analysis for web interfaces and batch processing for daily data updates, ensuring comprehensive technical analysis coverage across the InStock system.

Sources: [instock/core/indicator/calculate_indicator.py:13-452](), [instock/core/pattern/pattern_recognitions.py:10-70]()

---

