<!-- source: DeepWiki mcp.deepwiki.com · repo Haehnchen/crypto-trading-bot · page 5 Technical Analysis System · fetched 2026-11-12 -->

# Technical Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/strategy/dict/indicator_builder.js](src/modules/strategy/dict/indicator_builder.js)
- [src/modules/ta.js](src/modules/ta.js)
- [src/utils/indicators.js](src/utils/indicators.js)
- [src/utils/technical_analysis.js](src/utils/technical_analysis.js)
- [test/utils/fixtures/xbt-usd-5m.json](test/utils/fixtures/xbt-usd-5m.json)
- [test/utils/resample.test.js](test/utils/resample.test.js)
- [test/utils/technical_analysis.test.js](test/utils/technical_analysis.test.js)
- [test/utils/technical_analysis_validator.test.js](test/utils/technical_analysis_validator.test.js)

</details>



This page documents the technical analysis (TA) system used in the crypto trading bot. The system provides various indicators and analysis functions that form the foundation for trading strategies and decision-making processes. For more detailed information about specific indicators, see [Available Indicators](#5.1).

## Core Components and Architecture

The technical analysis system consists of several key components that work together to process candlestick data and calculate technical indicators.

### System Architecture

```mermaid
graph TD
    subgraph "Data Sources"
        ExchangeAPI["Exchange APIs"]
        CandleRepo["Candlestick Repository"]
        ExchangeAPI --> CandleRepo
    end
    
    subgraph "Technical Analysis System"
        TA["TechnicalAnalysis<br>technical_analysis.js"]
        Indicators["Indicators<br>indicators.js"]
        IndBuilder["IndicatorBuilder<br>indicator_builder.js"]
        TAValidator["TechnicalAnalysisValidator"]
        Resample["Resample<br>resample.js"]
        
        CandleRepo --> TAValidator
        CandleRepo --> Resample
        Resample --> TA
        TAValidator --> TA
        TA --> Indicators
        IndBuilder --> TA
    end
    
    subgraph "Consumers"
        StrategyManager["Strategy Manager"]
        TradingStrategies["Trading Strategies"]
        SignalSystem["Signal System"]
        
        TA --> StrategyManager
        StrategyManager --> TradingStrategies
        TradingStrategies --> SignalSystem
    end
```

Sources: 
- [src/utils/technical_analysis.js]()
- [src/utils/indicators.js]()
- [src/modules/strategy/dict/indicator_builder.js]()
- [src/utils/resample.js]()

### Component Description

1. **TechnicalAnalysis Utility**: Core component that provides methods for calculating technical indicators on candlestick data.
2. **Indicators Module**: Contains implementations of various technical indicators using multiple libraries (tulind, talib).
3. **IndicatorBuilder**: Helper class to build and configure indicators with specific parameters.
4. **TechnicalAnalysisValidator**: Validates candlestick data to ensure it's recent and complete.
5. **Resample Utility**: Allows resampling of candlestick data to different timeframes.

## Indicator Processing Flow

```mermaid
sequenceDiagram
    participant Exchange as "Exchange API"
    participant CandleRepo as "Candlestick Repository"
    participant Resample as "Resample Utility"
    participant TAValidator as "TA Validator"
    participant TA as "Technical Analysis"
    participant IndBuilder as "Indicator Builder"
    participant Strategy as "Trading Strategy"

    Exchange->>CandleRepo: Fetch raw candlestick data
    
    alt Timeframe Conversion Needed
        CandleRepo->>Resample: Convert timeframe
        Resample->>TA: Provide resampled candles
    else No Conversion Needed
        CandleRepo->>TA: Provide original candles
    end
    
    CandleRepo->>TAValidator: Validate data recency
    TAValidator-->>TA: Validation result
    
    IndBuilder->>TA: Define indicator configuration
    
    TA->>TA: createIndicatorsLookback()
    TA->>TA: Calculate indicators
    
    TA->>Strategy: Provide calculated indicators
    Strategy->>Strategy: Make trading decisions
```

Sources:
- [src/utils/technical_analysis.js:104-124]()
- [src/utils/technical_analysis_validator.test.js]()

## Key Functions and Methods

### TechnicalAnalysis Core Functions

1. **createIndicatorsLookback**: The main entry point for calculating multiple indicators

```javascript
createIndicatorsLookback(lookbacks, indicators)
```

2. **getPredefinedIndicators**: Calculates a standard set of technical indicators 

```javascript
getPredefinedIndicators(lookbacks)
```

3. **calculateReadyIndicators**: Processes indicators when their source data is available

```javascript
calculateReadyIndicators(indicators, results)
```

4. **Additional Utility Functions**:
   - `getBollingerBandPercent`: Calculates relative position within Bollinger Bands
   - `getPivotPoints` and `getPivotPointsWithWicks`: Identify pivot highs and lows
   - `getTrendingDirection`: Determines the trend direction of an indicator
   - `candles2MarketData`: Transforms candle data to format required by indicators

Sources:
- [src/utils/technical_analysis.js:55-75]()
- [src/utils/technical_analysis.js:111-124]()
- [src/utils/technical_analysis.js:82-104]()

## Available Indicators

The system supports a wide range of technical indicators, which can be categorized as follows:

```mermaid
graph TD
    TA["Technical Analysis System"]
    
    TA --> TrendInd["Trend Indicators"]
    TA --> MomentumInd["Momentum Indicators"]
    TA --> VolatilityInd["Volatility Indicators"]
    TA --> VolumeInd["Volume Indicators"] 
    TA --> PatternInd["Pattern Recognition"]
    
    TrendInd --> MA["Moving Averages"]
    MA --> SMA["SMA - Simple"]
    MA --> EMA["EMA - Exponential"]
    MA --> WMA["WMA - Weighted"]
    MA --> DEMA["DEMA - Double Exponential"]
    MA --> TEMA["TEMA - Triple Exponential"]
    MA --> TRIMA["TRIMA - Triangular"]
    MA --> KAMA["KAMA - Kaufman Adaptive"]
    MA --> HMA["HMA - Hull"]
    MA --> VWMA["VWMA - Volume-Weighted"]
    
    TrendInd --> IC["Ichimoku Cloud"]
    TrendInd --> ADX["ADX - Directional Movement"]
    
    MomentumInd --> MACD["MACD - Moving Average Convergence Divergence"]
    MomentumInd --> RSI["RSI - Relative Strength Index"]
    MomentumInd --> Stoch["Stochastic Oscillator"]
    MomentumInd --> StochRSI["Stochastic RSI"]
    MomentumInd --> AO["AO - Awesome Oscillator"]
    MomentumInd --> CCI["CCI - Commodity Channel Index"]
    MomentumInd --> ROC["ROC - Rate of Change"]
    
    VolatilityInd --> BB["Bollinger Bands"]
    VolatilityInd --> ATR["ATR - Average True Range"]
    
    VolumeInd --> OBV["OBV - On-Balance Volume"]
    VolumeInd --> MFI["MFI - Money Flow Index"]
    VolumeInd --> VP["Volume Profile"]
    VolumeInd --> VBP["Volume by Price"]
    
    PatternInd --> PP["Pivot Points High/Low"]
    PatternInd --> ZZ["ZigZag"]
    PatternInd --> HA["Heikin Ashi"]
    PatternInd --> PSAR["Parabolic SAR"]
    PatternInd --> Wicked["Wicked (Candle Shadows)"]
```

Sources:
- [src/utils/indicators.js:136-155]()
- [test/utils/technical_analysis.test.js:23-187]()

### Indicator Source Requirements

The system categorizes indicators based on their input requirements:

| Source Type | Indicators |
|-------------|------------|
| Candle-based | CCI, Pivot Points, OBV, AO, MFI, Stochastic, VWMA, ATR, ADX, Volume Profile, Volume by Price, Ichimoku Cloud, ZigZag, Wicked, Heikin Ashi, PSAR, HMA, Candles |
| Close price only | SMA, EMA, RSI, WMA, DEMA, TEMA, TRIMA, KAMA, ROC, Bollinger Bands, MACD |
| Special combinations | MACD (close), OBV (close+volume), AO (high+low), MFI (high+low+close+volume), Stochastic (high+low+close) |

Sources:
- [src/utils/indicators.js:136-155]()
- [src/utils/indicators.js:169-175]()

## Using the TA System

### Configuration with IndicatorBuilder

The `IndicatorBuilder` class simplifies the process of configuring and building indicators:

```javascript
// Example of configuring indicators with IndicatorBuilder
const indicators = new IndicatorBuilder();
indicators.add('sma_200', 'sma', undefined, { length: 200 });
indicators.add('ema_55', 'ema', undefined, { length: 55 });
indicators.add('macd', 'macd', undefined, { 
  fast_length: 12, 
  slow_length: 26, 
  signal_length: 9 
});

// Then use them with technical analysis
const results = technicalAnalysis.createIndicatorsLookback(candles, indicators.all());
```

Sources:
- [src/utils/technical_analysis.js:55-75]()
- [src/modules/strategy/dict/indicator_builder.js]()

### Example Indicator Configurations

Here are the parameters for commonly used indicators:

| Indicator | Key | Required Options | Default Values |
|-----------|-----|----------------|---------------|
| Simple Moving Average | sma | length | 14 |
| Exponential Moving Average | ema | length | 14 |
| Bollinger Bands | bb | length, stddev | 20, 2 |
| RSI | rsi | length | 14 |
| MACD | macd | fast_length, slow_length, signal_length | 12, 26, 9 |
| Stochastic | stoch | length, k, d | 14, 3, 3 |
| Stochastic RSI | stoch_rsi | rsi_length, stoch_length, k, d | 14, 14, 3, 3 |
| Hull Moving Average | hma | length, source | 9, 'close' |
| Ichimoku Cloud | ichimoku_cloud | conversionPeriod, basePeriod, spanPeriod, displacement | 9, 26, 52, 26 |
| ZigZag | zigzag | length, deviation | 1000, 5 |
| Parabolic SAR | psar | step, max | 0.02, 0.2 |

Sources:
- [src/utils/indicators.js:177-218]()
- [src/utils/indicators.js:401-402]()
- [src/utils/indicators.js:461-495]()

## Timeframe Handling with Resample

The Resample utility allows conversion between different timeframes (e.g., 5m candles to 1h candles):

```javascript
// Convert 5-minute candles to 1-hour candles
const hourlyCandles = Resample.resampleMinutes(fiveMinuteCandles, 60);

// Convert period string to minutes
const minutes = Resample.convertPeriodToMinute('1h'); // Returns 60
```

Supported period formats:
- Minutes: '15m', '30M'
- Hours: '1h', '2H' 
- Weeks: '1w', '2W'
- Years: '1y'

Sources:
- [test/utils/resample.test.js:6-38]()
- [test/utils/resample.test.js:40-48]()

## Integration with Other Systems

### TA Module and Service Integration

The `Ta` class (`modules/ta.js`) integrates the technical analysis system with the service architecture:

```mermaid
graph TD
    CR["CandlestickRepository"] --> Ta["TA Module<br>modules/ta.js"]
    Ta --> TAUtils["TechnicalAnalysis<br>utils/technical_analysis.js"]
    Ta --> TAValidator["TechnicalAnalysisValidator"]
    Ta --> StratMan["Strategy Manager"]
    
    subgraph "External Components"
        WebInterface["Web Interface"]
        BacktestSystem["Backtesting System"]
        Tickers["Ticker Service"]
    end
    
    Ta --> WebInterface
    Ta --> BacktestSystem
    Tickers --> Ta
```

Sources:
- [src/modules/ta.js:1-170]()

### TA and Trading Strategy Interaction

```mermaid
sequenceDiagram
    participant Strategy as "Trading Strategy"
    participant IndBuilder as "IndicatorBuilder"
    participant TA as "TechnicalAnalysis"
    
    Strategy->>IndBuilder: Define required indicators
    IndBuilder->>IndBuilder: Add indicator configurations
    Strategy->>TA: Request indicators with createIndicatorsLookback()
    TA->>TA: Process indicators
    TA-->>Strategy: Return calculated indicators
    Strategy->>Strategy: Evaluate trading conditions
    Strategy->>Strategy: Generate trading signals
```

Sources:
- [src/utils/technical_analysis.js:104-124]()
- [src/modules/strategy/dict/indicator_builder.js]()

## Extending the System

New indicators can be added to the system by:

1. Adding the indicator function to the `indicators.js` file
2. If it's a candle-based indicator, adding it to the `sourceCandle` array
3. Implementing the calculation logic using one of the supported libraries (tulind, talib) or custom code

For example, implementing a new indicator:

```javascript
// Example of adding a new indicator to indicators.js
myNewIndicator: function(source, indicator) {
    return new Promise(resolve => {
        // Calculation logic here
        const result = calculateMyIndicator(source, indicator.options);
        
        // Return the result with the indicator key
        resolve({ [indicator.key]: result });
    });
}
```

Sources:
- [src/utils/indicators.js:134-156]()
- [src/utils/indicators.js:567-571]()

## Performance Considerations

When working with the technical analysis system, keep in mind:

1. Indicator calculations can be computationally intensive
2. The system calculates indicators iteratively, with up to 5 passes to resolve dependencies
3. Large lookback periods (many candles) will increase calculation time
4. Some indicators require more computation than others (e.g., ZigZag, Ichimoku Cloud)
5. Resampling adds additional computation overhead

Sources:
- [src/utils/technical_analysis.js:111-124]()
- [src/utils/indicators.js:497-508]()

---

