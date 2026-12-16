<!-- source: DeepWiki mcp.deepwiki.com · repo hugo2046/QuantsPlaybook · page 4 SignalMaker Module · fetched 2026-11-12 -->

# SignalMaker Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The SignalMaker module is a specialized component within the QuantsPlaybook repository that provides various signal generation algorithms for market timing strategies. It contains implementations of several technical indicators, mathematical transforms, and statistical methods to generate trading signals from financial market data.

This module serves as a reusable toolbox of signal generation techniques that can be applied across different market timing strategies. It focuses specifically on signal generation rather than the broader aspects of strategy implementation, backtesting, or portfolio construction (which are covered in other sections of the codebase).

For information about the broader market timing strategies that use these signals, see [Market Timing Strategies (择时类)](#2).

## Module Architecture

The SignalMaker module is organized into several specialized signal generators, each implementing different market timing methodologies derived from research papers and technical analysis techniques.

### SignalMaker Components

```mermaid
graph TB
    subgraph "SignalMaker Module"
        HHT["HHT & HT Signal<br>(hht_signal.py)"]
        NoiseArea["Noise Area Signal<br>(noise_area.py)"]
        QRS["QRS Signal<br>(qrs.py)"]
        Alligator["Alligator Indicator Signal<br>(alligator_indicator_timing.py)"]
        VMACD["VMACD MTM Signal<br>(vmacd_mtm.py)"]
        Utils["Common Utilities<br>(utils.py)"]
    end
    
    Utils -->|"sliding_window()"| HHT
    Utils -->|"sliding_window()"| QRS
    Utils -->|"sliding_window()"| Alligator
    
    Client["Client Code"] --> HHT
    Client --> NoiseArea
    Client --> QRS
    Client --> Alligator
    Client --> VMACD
    
    HHT -->|"binary_signal"| Output["Trading Signals"]
    NoiseArea -->|"signal"| Output
    QRS -->|"signal"| Output
    Alligator -->|"binary_signal"| Output
    VMACD -->|"zscore_vmacd"| Output
```

Sources: [SignalMaker/README.md:8-82](), [SignalMaker/hht_signal.py:1-232](), [SignalMaker/noise_area.py:1-172](), [SignalMaker/qrs.py:1-362](), [SignalMaker/alligator_indicator_timing.py:1-636](), [SignalMaker/vmacd_mtm.py:1-75](), [SignalMaker/utils.py:1-114]()

### Data Flow in SignalMaker

```mermaid
flowchart LR
    subgraph "Input Market Data"
        Price["Price Data<br>(open, high, low, close)"]
        Volume["Volume Data"]
    end
    
    subgraph "Signal Processing"
        Transform["Mathematical Transforms<br>(HHT, HT)"]
        TechnicalInd["Technical Indicators<br>(Alligator, MACD)"]
        StatMethod["Statistical Methods<br>(QRS, Noise Area)"]
        VolAnalysis["Volume Analysis<br>(VMACD MTM)"]
    end
    
    subgraph "Signal Output"
        Binary["Binary Signals<br>(1, 0, -1)"]
        Continuous["Continuous Signals<br>(z-scores)"]
    end
    
    Price --> Transform
    Price --> TechnicalInd
    Price --> StatMethod
    Volume --> VolAnalysis
    
    Transform --> Binary
    TechnicalInd --> Binary
    StatMethod --> Continuous
    VolAnalysis --> Continuous
```

Sources: [SignalMaker/hht_signal.py:25-175](), [SignalMaker/alligator_indicator_timing.py:83-268](), [SignalMaker/qrs.py:23-319](), [SignalMaker/noise_area.py:21-171](), [SignalMaker/vmacd_mtm.py:24-54]()

## Signal Generation Types

The SignalMaker module implements five main types of signal generation methods, each with different mathematical foundations and trading applications.

### 1. HHT and HT Signal Generation

The HHT (Hilbert-Huang Transform) and HT (Hilbert Transform) signals are based on frequency domain analysis of price data. These methods decompose price series into components to identify underlying cycles and trends.

#### Key Components:

- **Hilbert Transform (HT)**: Applies phase analysis to identify trend direction
- **Hilbert-Huang Transform (HHT)**: Combines Empirical Mode Decomposition (EMD) or Variational Mode Decomposition (VMD) with Hilbert Transform
- **Decomposition Methods**: Supports both EMD and VMD algorithms

#### Signal Generation Process:

```mermaid
flowchart TD
    Input["Price Series"] --> Decomposition["Mode Decomposition<br>(EMD or VMD)"]
    Decomposition --> IMFs["Intrinsic Mode<br>Functions (IMFs)"]
    IMFs --> SelectIMF["Select Target IMF<br>(default: IMF #2)"]
    SelectIMF --> HT["Apply Hilbert Transform"]
    HT --> Phase["Extract Instantaneous Phase"]
    Phase --> Threshold["Apply Phase Threshold<br>(±π/2)"]
    Threshold --> Binary["Generate Binary Signal<br>(1 or 0)"]
```

Sources: [SignalMaker/hht_signal.py:25-74](), [SignalMaker/hht_signal.py:89-175]()

#### Usage Example:

```python
# For Hilbert Transform (HT) signal
from SignalMaker.hht_signal import get_ht_signal
signal_df = get_ht_signal(price_df, ma_period=60, ht_period=30)

# For Hilbert-Huang Transform (HHT) signal
from SignalMaker.hht_signal import get_hht_signal
signal_df = get_hht_signal(price_df, hht_period=60, imf_index=2, max_imf=9, method="EMD")
```

Sources: [SignalMaker/README.md:12-36]()

### 2. Noise Area Signal Generation

The NoiseArea signal identifies "noise zones" in price movements where buying and selling forces are in balance. Prices outside these zones indicate potential trends.

#### Methodology:

- Calculates intraday volume-weighted average price (VWAP)
- Determines price distance from open to establish volatility
- Creates upper and lower bounds for the "noise area"
- Generates signals when price moves outside these bounds

```mermaid
flowchart TD
    Input["OHLCV Data"] --> VWAP["Calculate Intraday VWAP"]
    Input --> Distance["Calculate Price Distance<br>from Open"]
    Distance --> Sigma["Calculate Rolling<br>Volatility (σ)"]
    Sigma --> Bounds["Create Upper & Lower<br>Bounds (±σ)"]
    VWAP --> Signal["Generate Signal"]
    Bounds --> Signal
    Signal --> Output["Signal DataFrame<br>(upperbound, signal, lowerbound)"]
```

Sources: [SignalMaker/noise_area.py:21-54](), [SignalMaker/noise_area.py:78-171]()

#### Usage Example:

```python
from SignalMaker.noise_area import NoiseArea
# index_price needs OHLCV data
index_signal = NoiseArea(index_price).fit(window=14)
# Returns DataFrame with ubound, signal, lbound columns
```

Sources: [SignalMaker/README.md:38-49]()

### 3. QRS Signal Generation

The QRS signal is based on a quantitative timing strategy that uses regression analysis to identify potential market turning points.

#### Key Features:

- Calculates beta coefficient between high and low prices
- Computes correlation coefficient for adjustment
- Standardizes beta values using z-scores
- Applies correlation-based regulation

```mermaid
flowchart TD
    Input["High & Low Price Data"] --> Beta["Calculate Beta<br>(std_high/std_low × corr)"]
    Input --> Corr["Calculate Correlation<br>Coefficient"]
    Beta --> ZScore["Calculate Z-Score<br>of Beta"]
    Corr --> Regulation["Calculate Regulation<br>(corr^n)"]
    ZScore --> Multiply["Multiply"]
    Regulation --> Multiply
    Multiply --> Output["QRS Signal"]
```

Sources: [SignalMaker/qrs.py:23-168](), [SignalMaker/qrs.py:280-318]()

#### Usage Example:

```python
from SignalMaker.qrs import QRSCreator
# low_df, high_df are DataFrames with index=date, columns=code
qrs = QRSCreator(low_df, high_df)
signal_df = qrs.fit(regression_window=18, zscore_window=600)
```

Sources: [SignalMaker/README.md:50-62]()

### 4. Alligator Indicator Signal Generation

The Alligator Indicator signals are based on Bill Williams' trading system, which uses smoothed moving averages to identify market trends and turning points.

#### Components:

1. **Alligator Lines**:
   - Jaw line (13-period SMA, shifted 8 periods)
   - Teeth line (8-period SMA, shifted 5 periods)
   - Lips line (5-period SMA, shifted 3 periods)

2. **Awesome Oscillator (AO)**:
   - Median price momentum indicator

3. **MACD**:
   - Moving Average Convergence/Divergence

```mermaid
flowchart TD
    subgraph "Alligator Indicator"
        PriceData["Close Price Data"] --> SMA["Calculate 3 SMAs<br>(13, 8, 5 periods)"]
        SMA --> Shift["Apply Lags<br>(8, 5, 3 periods)"]
        Shift --> Alignment["Check Line Alignment<br>(bullish/bearish)"]
        Alignment --> AlligatorSignal["Generate Alligator Signal<br>(1, 0, -1)"]
    end
    
    subgraph "AO Indicator"
        HL["High-Low Price Data"] --> MedianPrice["Calculate Median Price<br>(high-low)/2"]
        MedianPrice --> SMADiff["SMA5 - SMA34"]
        SMADiff --> Continuity["Check Continuity<br>(up/down)"]
        Continuity --> AOSignal["Generate AO Signal<br>(1, 0, -1)"]
    end
    
    subgraph "MACD Indicator"
        ClosePrice["Close Price Data"] --> MACD_calc["Calculate MACD<br>(DIF, DEA, HIST)"]
        MACD_calc --> CrossCheck["Check Crossover<br>& Zero Zone"]
        CrossCheck --> MACDSignal["Generate MACD Signal<br>(1, 0, -1)"]
    end
```

Sources: [SignalMaker/alligator_indicator_timing.py:83-620]()

#### Usage Example:

```python
from SignalMaker.alligator_indicator_timing import get_alligator_signal, get_ao_indicator_signal, get_macd_signal

# Alligator line signal
alligator_signal = get_alligator_signal(close_df)

# Awesome Oscillator (AO) signal
ao_signal = get_ao_indicator_signal(high_df, low_df)

# MACD signal
macd_signal = get_macd_signal(close_df)
```

Sources: [SignalMaker/README.md:63-81]()

### 5. VMACD MTM Signal Generation

The VMACD MTM (Volume Moving Average Convergence Divergence Momentum) signal analyzes volume data to identify potential market turning points based on volume momentum.

#### Methodology:

1. Calculate MACD on volume data
2. Standardize VMACD using z-scores
3. Calculate momentum by summing the differences over a period

```mermaid
flowchart LR
    Volume["Volume Data"] --> VMACD["Calculate VMACD<br>(fast=12, slow=26, signal=9)"]
    VMACD --> ZScore["Calculate Z-Score<br>(VMACD - mean)/std"]
    ZScore --> Diff["Calculate Diff(1)"]
    Diff --> Sum["Rolling Sum<br>(period=60)"]
    Sum --> VMAMTMSignal["VMACD MTM Signal"]
```

Sources: [SignalMaker/vmacd_mtm.py:24-54]()

#### Usage Example:

```python
from SignalMaker.vmacd_mtm import calc_vmacd_mtm
# Calculate VMACD MTM signal
vmacd_mtm_signal = calc_vmacd_mtm(volume_df, period=60)
```

## Common Utilities

The SignalMaker module includes common utility functions used across different signal generators.

### Sliding Window Utility

The `sliding_window` function in utils.py is the core utility used by multiple signal generators for efficient windowed calculations.

```mermaid
flowchart LR
    Input["Input Array<br>(N, ...)"] --> Validation["Parameter Validation"]
    Validation --> Windows["Calculate Window Count<br>(n_samples - window) // step + 1"]
    Windows --> Stride["Create Strided View<br>Using NumPy as_strided"]
    Stride --> Yield["Yield Windows<br>(window, ...)"]
```

Sources: [SignalMaker/utils.py:61-114]()

Key features of the sliding window utility:
- Creates memory-efficient views of the input array
- Supports customizable window size and step
- Includes robust error handling for edge cases
- Used for rolling calculations in most signal generators

| Parameter | Type | Description |
|-----------|------|-------------|
| arr | np.ndarray | Input array with shape (N, ...) |
| window | int | Window length (number of time steps) |
| step | int | Window sliding step, default=1 |

Sources: [SignalMaker/utils.py:61-84]()

## Integration with Market Timing Strategies

The SignalMaker module provides the building blocks for various market timing strategies in the QuantsPlaybook. These signals can be combined or used individually to create comprehensive trading systems.

```mermaid
flowchart TD
    subgraph "SignalMaker Module"
        HHT["HHT & HT Signals"]
        NoiseArea["Noise Area Signals"]
        QRS["QRS Signals"]
        Alligator["Alligator Indicator Signals"]
        VMACD["VMACD MTM Signals"]
    end
    
    subgraph "Market Timing Strategies"
        TechnicalTiming["Technical Analysis<br>Based Timing"]
        VolatilityTiming["Volatility Based<br>Timing"]
        StatisticalTiming["Statistical & ML<br>Based Timing"]
    end
    
    HHT --> StatisticalTiming
    NoiseArea --> VolatilityTiming
    QRS --> TechnicalTiming
    Alligator --> TechnicalTiming
    VMACD --> VolatilityTiming
    
    StatisticalTiming --> Strategy["Complete<br>Trading Strategy"]
    TechnicalTiming --> Strategy
    VolatilityTiming --> Strategy
```

Sources: [SignalMaker/README.md:12-81]()

## Summary of Signal Types and Use Cases

Each signal type in the SignalMaker module has specific characteristics and applications:

| Signal Type | Mathematical Basis | Signal Range | Best Market Condition | Research Document |
|-------------|-------------------|--------------|----------------------|-------------------|
| HHT/HT | Frequency domain analysis | Binary (0, 1) | Trending markets | [结合改进HHT模型和分类算法的交易策略](https://github.com/hugo2046/QuantsPlaybook/blob/master/C-%E6%8B%A9%E6%97%B6%E7%B1%BB/%E7%BB%93%E5%90%88%E6%94%B9%E8%BF%9BHHT%E6%A8%A1%E5%9E%8B%E5%92%8C%E5%88%86%E7%B1%BB%E7%AE%97%E6%B3%95%E7%9A%84%E4%BA%A4%E6%98%93%E7%AD%96%E7%95%A5/hht_timing.ipynb) |
| Noise Area | Statistical volatility | Continuous | Range-bound markets | [另类ETF交易策略：日内动量](https://github.com/hugo2046/QuantsPlaybook/blob/master/C-%E6%8B%A9%E6%97%B6%E7%B1%BB/%E5%8F%A6%E7%B1%BBETF%E4%BA%A4%E6%98%93%E7%AD%96%E7%95%A5%EF%BC%9A%E6%97%A5%E5%86%85%E5%8A%A8%E9%87%8F/etf_mom_strategy.ipynb) |
| QRS | Regression analysis | Continuous | Volatile markets | [QRS](https://github.com/hugo2046/QuantsPlaybook/blob/master/C-%E6%8B%A9%E6%97%B6%E7%B1%BB/QRS%E6%8B%A9%E6%97%B6%E4%BF%A1%E5%8F%B7/QRS.ipynb) |
| Alligator | Moving averages | Ternary (-1, 0, 1) | Trending markets | [基于鳄鱼线的指数择时及轮动策略](https://github.com/hugo2046/QuantsPlaybook/blob/master/C-%E6%8B%A9%E6%97%B6%E7%B1%BB/%E5%9F%BA%E4%BA%8E%E9%B3%84%E9%B1%BC%E7%BA%BF%E7%9A%84%E6%8C%87%E6%95%B0%E6%8B%A9%E6%97%B6%E5%8F%8A%E8%BD%AE%E5%8A%A8%E7%AD%96%E7%95%A5/zs_timing_strategy.ipynb) |
| VMACD MTM | Momentum analysis | Continuous | High-volume markets | Volume-based timing research |

Sources: [SignalMaker/README.md:10-81]()

---

