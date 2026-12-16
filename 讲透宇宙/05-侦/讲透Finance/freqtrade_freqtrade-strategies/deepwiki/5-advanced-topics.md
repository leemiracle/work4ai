<!-- source: DeepWiki mcp.deepwiki.com · repo freqtrade/freqtrade-strategies · page 5 Advanced Topics · fetched 2026-11-12 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_data/strategies/CustomStoplossWithPSAR.py](user_data/strategies/CustomStoplossWithPSAR.py)
- [user_data/strategies/FixedRiskRewardLoss.py](user_data/strategies/FixedRiskRewardLoss.py)
- [user_data/strategies/SwingHighToSky.py](user_data/strategies/SwingHighToSky.py)
- [user_data/strategies/futures/FOttStrategy.py](user_data/strategies/futures/FOttStrategy.py)
- [user_data/strategies/futures/FSampleStrategy.py](user_data/strategies/futures/FSampleStrategy.py)
- [user_data/strategies/futures/FSupertrendStrategy.py](user_data/strategies/futures/FSupertrendStrategy.py)

</details>



## Purpose and Scope

This document covers advanced strategy development concepts for Freqtrade strategies. These topics build upon basic knowledge of the strategy framework and provide deeper techniques to enhance trading performance and risk management. For an overview of the strategy framework itself, see [Strategy Framework](#2). For implementation of specific strategy types, refer to [Trading Strategies](#3).

The advanced topics covered in this document include:
- Custom stoploss implementations
- Working with informative pairs
- Avoiding lookahead bias in strategy development

## Custom Stoploss Strategies

Custom stoploss functionality allows strategies to implement dynamic stoploss behavior beyond the simple percentage-based stoploss provided by default. This provides flexibility for implementing advanced risk management approaches like trailing stops, adaptive stoploss levels, and risk/reward-based exits.

### Implementing Custom Stoploss

To implement a custom stoploss, you need to:

1. Set `use_custom_stoploss = True` in your strategy class
2. Implement the `custom_stoploss()` method that will return a float representing a percentage relative to the current price

```mermaid
flowchart TD
    A["Strategy with use_custom_stoploss = True"] --> B["custom_stoploss() method"]
    B --> C["Return value (float)"]
    C --> D{"Value < 0?"}
    D -->|"Yes"| E["Move stoploss to\nnew position"]
    D -->|"No"| F["Maintain current\nstoploss"]
    E --> G["Execute exit if\nprice hits stoploss"]
```

Sources: [user_data/strategies/CustomStoplossWithPSAR.py:30-31](), [user_data/strategies/FixedRiskRewardLoss.py:36-37]()

### Example: PSAR-based Trailing Stoploss

The `CustomStoplossWithPSAR` strategy demonstrates using Parabolic SAR indicator as a trailing stoploss:

```mermaid
sequenceDiagram
    participant S as "Strategy"
    participant DP as "DataProvider"
    participant T as "Trade"

    S->>S: Set use_custom_stoploss = True
    S->>S: Calculate PSAR in populate_indicators()
    S->>S: Store PSAR values in custom_info
    T->>S: Calls custom_stoploss() with current trade info
    S->>DP: Get latest analyzed dataframe
    DP->>S: Return dataframe with indicators
    S->>S: Get PSAR value from last candle
    S->>S: Calculate new stoploss relative to current rate
    S->>T: Return new stoploss value
```

Sources: [user_data/strategies/CustomStoplossWithPSAR.py:34-58]()

The key components in this implementation:

1. Store indicator values in `custom_info` dictionary during `populate_indicators()`
2. Access the latest indicator values in `custom_stoploss()` method
3. Calculate a new stoploss level based on indicators
4. Return a relative value that's used by Freqtrade

### Example: Fixed Risk/Reward Stoploss

The `FixedRiskRewardLoss` strategy implements a fixed risk/reward approach:

```mermaid
flowchart TD
    A["Trade opens"] --> B["Calculate initial risk\n(distance from entry to stoploss)"]
    B --> C["Calculate reward target\n(risk * risk_reward_ratio)"]
    C --> D{"Current profit >= take_profit?"}
    D -->|"Yes"| E["Set stoploss at take_profit level"]
    D -->|"No"| F{"Current profit >= break_even?"}
    F -->|"Yes"| G["Set stoploss at break_even level"]
    F -->|"No"| H["Keep initial stoploss"]
```

Sources: [user_data/strategies/FixedRiskRewardLoss.py:40-88]()

In this implementation:
1. Initial stoploss is calculated based on ATR indicator
2. Risk is calculated as the distance between entry price and initial stoploss
3. A take-profit level is set at a multiple of this risk (risk-reward ratio)
4. A break-even level is set at a percentage of this risk
5. Stoploss moves to break-even or take-profit level when price reaches those thresholds

## Informative Pairs

Informative pairs allow strategies to use data from additional symbol pairs beyond the one being traded. This is particularly useful for:
- Using BTC trends to inform altcoin trading decisions
- Trading based on correlations between assets
- Creating relative strength strategies

### Implementing Informative Pairs

To use informative pairs:

1. Implement the `informative_pairs()` method in your strategy
2. Process the informative dataframes in `populate_indicators()`
3. Merge the informative data with the main dataframe

```mermaid
flowchart TD
    A["informative_pairs() method"] --> B["Returns list of tuples\n(pair, timeframe)"]
    B --> C["Freqtrade fetches data\nfor informative pairs"]
    C --> D["populate_indicators() receives\nmultiple dataframes"]
    D --> E["Process informative dataframes"]
    E --> F["Merge with primary dataframe"]
    F --> G["Use merged data for\nsignal generation"]
```

Sources: [user_data/strategies/SwingHighToSky.py:71-72]()

### Informative Timeframes vs. Informative Pairs

There are two main ways to use additional data:

1. **Informative Timeframes**: Using the same pair but different timeframes (e.g., using 1h data in a 5m strategy)
2. **Informative Pairs**: Using different pairs (possibly with different timeframes)

The following example shows how data flows when using both:

```mermaid
flowchart TD
    A["Main Pair Dataframe\n(e.g., ETH/USDT 5m)"] --> F["Merged Dataframe"]
    
    B["Informative Timeframe\n(e.g., ETH/USDT 1h)"] --> C["Process Indicators\non 1h timeframe"]
    C --> D["Resample to 5m"]
    D --> F
    
    E["Informative Pair\n(e.g., BTC/USDT 5m)"] --> G["Process Indicators\non BTC data"]
    G --> H["Merge with main pair data"]
    H --> F
    
    F --> I["Signal Generation"]
```

## Avoiding Lookahead Bias

Lookahead bias occurs when a strategy uses future data that wouldn't be available at the time a trading decision is made. This creates unrealistic backtesting results that won't translate to live trading.

### Common Sources of Lookahead Bias

```mermaid
flowchart LR
    A["Common Sources of\nLookahead Bias"] --> B["Using future candles\nin calculations"]
    A --> C["Incorrect shift() usage"]
    A --> D["Incorrect indicator\nparameter handling"]
    A --> E["Using .iloc[-1] in\npopulate methods"]
    A --> F["Using current_candle\nfor unrealistic decisions"]
```

### Proper DataFrame Handling

Strategies should use vectorized operations on the entire dataframe rather than processing one candle at a time. Here's the proper pattern:

```mermaid
sequenceDiagram
    participant FT as "Freqtrade"
    participant S as "Strategy"
    
    FT->>S: Call populate_indicators(dataframe)
    S->>S: Calculate indicators on entire dataframe
    S->>FT: Return dataframe with indicators
    
    FT->>S: Call populate_entry_trend(dataframe)
    S->>S: Apply vectorized conditions on dataframe
    S->>S: Set entry signals based on indicator values
    S->>FT: Return dataframe with entry signals
    
    FT->>S: Call populate_exit_trend(dataframe)
    S->>S: Apply vectorized conditions on dataframe
    S->>S: Set exit signals based on indicator values
    S->>FT: Return dataframe with exit signals
```

Sources: [user_data/strategies/futures/FSampleStrategy.py:48-62](), [user_data/strategies/futures/FSampleStrategy.py:97-128](), [user_data/strategies/futures/FSampleStrategy.py:131-162]()

### Safe Practices to Avoid Lookahead Bias

1. **Use `.shift()` for accessing previous candle data**: When comparing current values to previous candles, use `.shift(1)`, `.shift(2)`, etc.

2. **Avoid `iloc[-1]` in populate methods**: The `.iloc[-1]` syntax accesses the last row of a dataframe, which can lead to lookahead bias in `populate_*` methods. Only use it in callback methods like `custom_stoploss()`.

3. **Use `qtpylib.crossed_above()` and similar functions**: These functions correctly handle the sequence of values without introducing lookahead bias.

4. **Be careful with indicator calculations**: Ensure indicators are calculated with the appropriate timeframe and don't inadvertently include future data. Check the window size of indicators to ensure they only use data that would be available at each point.

```mermaid
flowchart TD
    A["Proper Code Patterns"] --> B["dataframe['rsi'] = ta.RSI(dataframe)"]
    A --> C["previous = dataframe['close'].shift(1)"]
    A --> D["qtpylib.crossed_above(dataframe['fast'], dataframe['slow'])"]
    
    E["Improper Patterns"] --> F["if dataframe.iloc[-1]['close'] > dataframe.iloc[-2]['close']"]
    E --> G["dataframe.iloc[-1]['signal'] = 1"]
    E --> H["for i in range(len(dataframe)): # manual looping"]
```

Sources: [user_data/strategies/futures/FSampleStrategy.py:102-103](), [user_data/strategies/CustomStoplossWithPSAR.py:46-47](), [user_data/strategies/FixedRiskRewardLoss.py:52-53]()

## Advanced Futures Trading Techniques

Strategies for futures trading have additional capabilities beyond spot trading, including leveraged short positions and more complex position management.

### Supporting Short Positions

To enable short trading in a futures strategy:

1. Set `can_short = True` in your strategy class
2. Implement both long and short entry/exit logic
3. Use `enter_long`/`exit_long` for long positions and `enter_short`/`exit_short` for shorts

```mermaid
flowchart TD
    A["Futures Strategy"] --> B["Set can_short = True"]
    
    B --> C["populate_entry_trend()"]
    C --> D["enter_long conditions"]
    C --> E["enter_short conditions"]
    
    B --> F["populate_exit_trend()"]
    F --> G["exit_long conditions"]
    F --> H["exit_short conditions"]
```

Sources: [user_data/strategies/futures/FSampleStrategy.py:34](), [user_data/strategies/futures/FSampleStrategy.py:97-126](), [user_data/strategies/futures/FSampleStrategy.py:131-160]()

The following table compares spot trading and futures trading implementations:

| Feature | Spot Trading | Futures Trading |
|---------|-------------|----------------|
| Position types | Long only | Long and short |
| Position size | Limited by available capital | Can use leverage |
| Entry signals | `enter_long` | `enter_long` and `enter_short` |
| Exit signals | `exit_long` | `exit_long` and `exit_short` |
| Risk management | Standard stoploss | Standard stoploss for both directions |

Sources: [user_data/strategies/futures/FSampleStrategy.py](), [user_data/strategies/futures/FOttStrategy.py](), [user_data/strategies/futures/FSupertrendStrategy.py]()

---

