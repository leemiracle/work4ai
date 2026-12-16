<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wondertrader · page 3 Strategy Development · fetched 2026-11-12 -->

# Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/ICtaStraCtx.h](src/Includes/ICtaStraCtx.h)
- [src/Includes/IHftStraCtx.h](src/Includes/IHftStraCtx.h)
- [src/Includes/ISelStraCtx.h](src/Includes/ISelStraCtx.h)
- [src/Includes/IUftStraCtx.h](src/Includes/IUftStraCtx.h)
- [src/Share/CpuHelper.hpp](src/Share/CpuHelper.hpp)
- [src/WtBtCore/CtaMocker.cpp](src/WtBtCore/CtaMocker.cpp)
- [src/WtBtCore/CtaMocker.h](src/WtBtCore/CtaMocker.h)
- [src/WtBtCore/HftMocker.cpp](src/WtBtCore/HftMocker.cpp)
- [src/WtBtCore/HftMocker.h](src/WtBtCore/HftMocker.h)
- [src/WtBtCore/SelMocker.cpp](src/WtBtCore/SelMocker.cpp)
- [src/WtBtCore/SelMocker.h](src/WtBtCore/SelMocker.h)
- [src/WtBtCore/UftMocker.cpp](src/WtBtCore/UftMocker.cpp)
- [src/WtBtCore/UftMocker.h](src/WtBtCore/UftMocker.h)
- [src/WtCore/CtaStraBaseCtx.cpp](src/WtCore/CtaStraBaseCtx.cpp)
- [src/WtCore/CtaStraBaseCtx.h](src/WtCore/CtaStraBaseCtx.h)
- [src/WtCore/HftStraBaseCtx.cpp](src/WtCore/HftStraBaseCtx.cpp)
- [src/WtCore/HftStraBaseCtx.h](src/WtCore/HftStraBaseCtx.h)
- [src/WtCore/SelStraBaseCtx.cpp](src/WtCore/SelStraBaseCtx.cpp)
- [src/WtCore/SelStraBaseCtx.h](src/WtCore/SelStraBaseCtx.h)
- [src/WtLatencyUFT/UftLatencyTool.cpp](src/WtLatencyUFT/UftLatencyTool.cpp)
- [src/WtLatencyUFT/UftLatencyTool.h](src/WtLatencyUFT/UftLatencyTool.h)
- [src/WtUftCore/ITrdNotifySink.h](src/WtUftCore/ITrdNotifySink.h)
- [src/WtUftCore/UftDataDefs.h](src/WtUftCore/UftDataDefs.h)
- [src/WtUftCore/UftStraContext.cpp](src/WtUftCore/UftStraContext.cpp)
- [src/WtUftCore/UftStraContext.h](src/WtUftCore/UftStraContext.h)
- [src/WtUftCore/WtUftCore.vcxproj](src/WtUftCore/WtUftCore.vcxproj)
- [src/WtUftCore/WtUftCore.vcxproj.filters](src/WtUftCore/WtUftCore.vcxproj.filters)
- [src/WtUftCore/WtUftEngine.cpp](src/WtUftCore/WtUftEngine.cpp)
- [src/WtUftCore/WtUftEngine.h](src/WtUftCore/WtUftEngine.h)

</details>



This page provides an overview of strategy development within the WonderTrader framework. It covers the types of strategies supported, the strategy context interfaces, and the development lifecycle. For information about specific trading engines, see [Trading Engines](#2), and for backtesting strategies, see [Backtesting](#6).

## Strategy Types Overview

WonderTrader supports four distinct types of trading strategies, each designed for different trading styles and timeframes:

```mermaid
graph TD
    subgraph "Strategy Types"
        CTA["CTA Strategies<br>(Commodity Trading Advisor)"]
        HFT["HFT Strategies<br>(High-Frequency Trading)"]
        SEL["SEL Strategies<br>(Selection)"]
        UFT["UFT Strategies<br>(Ultra-Fast Trading)"]
    end
    
    subgraph "Key Characteristics"
        CTA_C["- Standard timeframe<br>- Bar-based signals<br>- Position management"]
        HFT_C["- Low latency<br>- Order book based<br>- Execution optimization"]
        SEL_C["- Multi-instrument<br>- Portfolio allocation<br>- Selection models"]
        UFT_C["- Ultra-low latency<br>- Tick-by-tick execution<br>- Minimal overhead"]
    end
    
    CTA --> CTA_C
    HFT --> HFT_C
    SEL --> SEL_C
    UFT --> UFT_C
    
    subgraph "Implementation Classes"
        ICtaStraCtx["ICtaStraCtx<br>CTA Context Interface"]
        IHftStraCtx["IHftStraCtx<br>HFT Context Interface"]
        ISelStraCtx["ISelStraCtx<br>SEL Context Interface"]
        IUftStraCtx["IUftStraCtx<br>UFT Context Interface"]
    end
    
    CTA --> ICtaStraCtx
    HFT --> IHftStraCtx
    SEL --> ISelStraCtx
    UFT --> IUftStraCtx
```

Sources:
- [src/Includes/ICtaStraCtx.h]()
- [src/Includes/IHftStraCtx.h]()
- [src/Includes/ISelStraCtx.h]()
- [src/Includes/IUftStraCtx.h]()

## Strategy Context Framework

Each strategy type in WonderTrader has its own context interface that provides the necessary methods for strategy implementation. The context serves as the bridge between the strategy logic and the trading engine.

```mermaid
classDiagram
    class ICtaStraCtx {
        +on_init()
        +on_session_begin()
        +on_session_end()
        +on_tick()
        +on_bar()
        +on_calculate()
        +stra_enter_long()
        +stra_exit_long()
        +stra_enter_short()
        +stra_exit_short()
        +stra_set_position()
        +stra_get_position()
        +stra_get_price()
        +stra_get_bars()
        +stra_get_ticks()
    }
    
    class IHftStraCtx {
        +on_init()
        +on_session_begin()
        +on_session_end()
        +on_tick()
        +on_bar()
        +on_order_queue()
        +on_order_detail()
        +on_transaction()
        +on_channel_ready()
        +on_order()
        +on_trade()
        +on_entrust()
        +stra_buy()
        +stra_sell()
        +stra_cancel()
    }
    
    class ISelStraCtx {
        +on_init()
        +on_session_begin()
        +on_session_end()
        +on_tick()
        +on_bar()
        +on_calculate()
        +stra_enter_long()
        +stra_exit_long()
        +stra_enter_short()
        +stra_exit_short()
        +stra_set_position()
        +stra_get_position()
    }
    
    class IUftStraCtx {
        +on_init()
        +on_session_begin()
        +on_session_end()
        +on_tick()
        +on_order_queue()
        +on_order_detail()
        +on_transaction()
        +on_channel_ready()
        +on_channel_lost()
        +on_order()
        +on_trade()
        +on_entrust()
        +stra_buy()
        +stra_sell()
        +stra_cancel()
    }
    
    ICtaStraCtx <|-- CtaStraBaseCtx
    IHftStraCtx <|-- HftStraBaseCtx
    ISelStraCtx <|-- SelStraBaseCtx
    IUftStraCtx <|-- UftStraContext
    
    CtaStraBaseCtx <|-- CtaMocker
    HftStraBaseCtx <|-- HftMocker
    SelStraBaseCtx <|-- SelMocker
    UftStraContext <|-- UftMocker
```

Sources:
- [src/WtCore/CtaStraBaseCtx.h]()
- [src/WtCore/HftStraBaseCtx.h]()
- [src/WtCore/SelStraBaseCtx.h]()
- [src/WtUftCore/UftStraContext.h]()
- [src/WtBtCore/CtaMocker.h]()
- [src/WtBtCore/HftMocker.h]()
- [src/WtBtCore/SelMocker.h]()
- [src/WtBtCore/UftMocker.h]()

## Strategy Lifecycle

The lifecycle of a strategy in WonderTrader follows a consistent pattern across all strategy types:

```mermaid
sequenceDiagram
    participant Strategy as Trading Strategy
    participant Context as Strategy Context
    participant Engine as Trading Engine
    
    Note over Strategy,Engine: Initialization Phase
    Engine->>Context: Create context
    Context->>Strategy: Create strategy
    Engine->>Context: handle_init()
    Context->>Strategy: on_init()
    
    Note over Strategy,Engine: Trading Session Start
    Engine->>Context: handle_session_begin(tdate)
    Context->>Strategy: on_session_begin(tdate)
    
    Note over Strategy,Engine: Market Data Processing
    loop For each market update
        Engine->>Context: handle_tick()/handle_bar()
        Context->>Strategy: on_tick()/on_bar()
        Strategy->>Context: Strategy signals (entry/exit)
        Context->>Engine: Order execution
        Engine-->>Context: Order feedback
        Context-->>Strategy: Order/position updates
    end
    
    Note over Strategy,Engine: Trading Session End
    Engine->>Context: handle_session_end(tdate)
    Context->>Strategy: on_session_end(tdate)
    
    Note over Strategy,Engine: Backtesting End (only in backtest mode)
    Engine->>Context: handle_replay_done()
    Context->>Strategy: on_bactest_end()
```

Sources:
- [src/WtBtCore/CtaMocker.cpp:624-647]()
- [src/WtCore/CtaStraBaseCtx.cpp:648-671]()
- [src/WtCore/HftStraBaseCtx.cpp:131-180]()

## CTA Strategy Development

CTA (Commodity Trading Advisor) strategies are the standard trading strategies in WonderTrader, suitable for most traditional trading approaches including trend following, mean reversion, etc.

### CTA Strategy Context

The CTA strategy context (`ICtaStraCtx`) provides the following key functionalities:

1. **Market Data Access**:
   - `stra_get_bars()` - Get historical bar data
   - `stra_get_ticks()` - Get tick data
   - `stra_get_price()` - Get current price of an instrument

2. **Position Management**:
   - `stra_enter_long()` - Enter long position
   - `stra_exit_long()` - Exit long position
   - `stra_enter_short()` - Enter short position
   - `stra_exit_short()` - Exit short position
   - `stra_set_position()` - Set target position directly
   - `stra_get_position()` - Get current position

3. **Event Handlers**:
   - `on_init()` - Called upon strategy initialization
   - `on_session_begin()` - Called at trading session start
   - `on_session_end()` - Called at trading session end
   - `on_tick()` - Called on new tick data
   - `on_bar()` - Called on new bar data
   - `on_calculate()` - Called when calculation is triggered

Sources:
- [src/WtCore/CtaStraBaseCtx.cpp:649-664]()
- [src/WtCore/CtaStraBaseCtx.cpp:797-937]()
- [src/Includes/ICtaStraCtx.h:132-158]()

### CTA Strategy Implementation

CTA strategies are implemented by handling the appropriate callbacks and using the context methods to analyze market data and generate trading signals.

```
// Example CTA strategy structure (pseudo-code)
class MyCtaStrategy : public CtaStrategy
{
public:
    virtual void on_init(ICtaStraCtx* ctx) override
    {
        // Initialize strategy variables
        // Subscribe to required instruments
    }
    
    virtual void on_bar(ICtaStraCtx* ctx, const char* stdCode, const char* period, WTSBarStruct* newBar) override
    {
        // Implement trading logic based on bar data
        // Generate entry/exit signals
    }
    
    virtual void on_tick(ICtaStraCtx* ctx, const char* stdCode, WTSTickData* newTick) override
    {
        // Process tick data (optional)
    }
    
    virtual void on_session_begin(ICtaStraCtx* ctx, uint32_t uTDate) override
    {
        // Session initialization
    }
    
    virtual void on_session_end(ICtaStraCtx* ctx, uint32_t uTDate) override
    {
        // End of session cleanup/reporting
    }
};
```

### CTA Conditional Orders

CTA strategies support conditional orders, which are executed when specific price conditions are met:

```mermaid
graph TD
    subgraph "Condition Types"
        WCT_Equal["Equal (=)"]
        WCT_Larger["Larger (>)"]
        WCT_Smaller["Smaller (<)"]
        WCT_LargerOrEqual["Larger or Equal (>=)"]
        WCT_SmallerOrEqual["Smaller or Equal (<=)"]
    end
    
    subgraph "Action Types"
        OL["Open Long (OL)"]
        CL["Close Long (CL)"]
        OS["Open Short (OS)"]
        CS["Close Short (CS)"]
        SP["Set Position (SP)"]
    end
    
    Condition["Condition Creation<br>stra_conditional_entrust()"] --> WCT_Equal
    Condition --> WCT_Larger
    Condition --> WCT_Smaller
    Condition --> WCT_LargerOrEqual
    Condition --> WCT_SmallerOrEqual
    
    Condition --> OL
    Condition --> CL
    Condition --> OS
    Condition --> CS
    Condition --> SP
    
    Process["Condition Processing<br>proc_tick()"] --> Match["Condition Matching<br>Compare price with target"]
    Match --> Execute["Execute Action<br>Update positions"]
```

Sources:
- [src/WtBtCore/CtaMocker.cpp:719-892]()
- [src/WtCore/CtaStraBaseCtx.cpp:827-927]()

## HFT Strategy Development

HFT (High-Frequency Trading) strategies focus on low-latency trading with direct market access and are designed for trading based on order book dynamics.

### HFT Strategy Context

The HFT strategy context (`IHftStraCtx`) provides the following key functionalities:

1. **Market Data Access**:
   - `stra_get_ticks()` - Get tick data
   - `stra_get_order_queue()` - Get order queue data
   - `stra_get_order_detail()` - Get order detail data
   - `stra_get_transaction()` - Get transaction data

2. **Order Management**:
   - `stra_buy()` - Place buy order
   - `stra_sell()` - Place sell order
   - `stra_cancel()` - Cancel order
   - `stra_cancel_all()` - Cancel all orders

3. **Event Handlers**:
   - `on_init()` - Called upon strategy initialization
   - `on_session_begin()` - Called at trading session start
   - `on_session_end()` - Called at trading session end
   - `on_tick()` - Called on new tick data
   - `on_order_queue()` - Called on order queue update
   - `on_order_detail()` - Called on order detail update
   - `on_transaction()` - Called on transaction update
   - `on_order()` - Called on order status update
   - `on_trade()` - Called on trade execution
   - `on_entrust()` - Called on order placement confirmation

Sources:
- [src/WtCore/HftStraBaseCtx.cpp:50-182]()
- [src/WtCore/HftStraBaseCtx.cpp:183-318]()

### HFT Strategy Implementation

HFT strategies require more detailed market data processing and faster reaction to market events:

```
// Example HFT strategy structure (pseudo-code)
class MyHftStrategy : public HftStrategy
{
public:
    virtual void on_init(IHftStraCtx* ctx) override
    {
        // Initialize strategy variables
        // Subscribe to required instruments and data types
    }
    
    virtual void on_tick(IHftStraCtx* ctx, const char* stdCode, WTSTickData* newTick) override
    {
        // Process tick data
        // Generate signals based on price/volume dynamics
    }
    
    virtual void on_order_queue(IHftStraCtx* ctx, const char* stdCode, WTSOrdQueData* newOrdQue) override
    {
        // Process order queue information
        // Analyze market depth
    }
    
    virtual void on_order(IHftStraCtx* ctx, uint32_t localid, const char* stdCode, bool isBuy, double totalQty, double leftQty, double price, bool isCanceled) override
    {
        // Handle order status updates
    }
    
    virtual void on_trade(IHftStraCtx* ctx, uint32_t localid, const char* stdCode, bool isBuy, double vol, double price) override
    {
        // Handle trade executions
    }
};
```

## SEL Strategy Development

SEL (Selection) strategies are designed for portfolio management and selection across multiple instruments.

### SEL Strategy Context

The SEL strategy context (`ISelStraCtx`) provides the following key functionalities:

1. **Market Data Access**:
   - `stra_get_bars()` - Get historical bar data
   - `stra_get_ticks()` - Get tick data

2. **Position Management**:
   - `stra_enter_long()` - Enter long position
   - `stra_exit_long()` - Exit long position
   - `stra_enter_short()` - Enter short position
   - `stra_exit_short()` - Exit short position
   - `stra_set_position()` - Set target position directly
   - `stra_get_position()` - Get current position

3. **Event Handlers**:
   - `on_init()` - Called upon strategy initialization
   - `on_session_begin()` - Called at trading session start
   - `on_session_end()` - Called at trading session end
   - `on_schedule()` - Called on scheduled intervals
   - `on_tick()` - Called on new tick data
   - `on_bar()` - Called on new bar data

Sources:
- [src/WtCore/SelStraBaseCtx.cpp:55-228]()
- [src/WtBtCore/SelMocker.cpp:37-215]()

### SEL Strategy Implementation

SEL strategies focus on portfolio selection and asset allocation:

```
// Example SEL strategy structure (pseudo-code)
class MySelStrategy : public SelStrategy
{
public:
    virtual void on_init(ISelStraCtx* ctx) override
    {
        // Initialize strategy variables
        // Define universe of instruments
    }
    
    virtual void on_schedule(ISelStraCtx* ctx, uint32_t uDate, uint32_t uTime) override
    {
        // Perform selection logic
        // Allocate portfolio weights
        // Execute position changes
    }
    
    virtual void on_bar(ISelStraCtx* ctx, const char* stdCode, const char* period, WTSBarStruct* newBar) override
    {
        // Process bar data for selection metrics
    }
};
```

## UFT Strategy Development

UFT (Ultra-Fast Trading) strategies are designed for ultra-low-latency trading with minimal overhead.

### UFT Strategy Context

The UFT strategy context (`IUftStraCtx`) provides the following key functionalities:

1. **Market Data Access**:
   - Similar to HFT strategies but optimized for lower latency

2. **Order Management**:
   - Direct order execution functions optimized for speed
   - Minimal validation to reduce latency

3. **Event Handlers**:
   - Similar to HFT strategies but with specialized optimizations

Sources:
- [src/WtUftCore/UftStraContext.cpp:38-92]()
- [src/WtUftCore/UftStraContext.h:26-92]()

### UFT Strategy Implementation

UFT strategies require specialized low-latency implementations:

```
// Example UFT strategy structure (pseudo-code)
class MyUftStrategy : public UftStrategy
{
public:
    virtual void on_init(IUftStraCtx* ctx) override
    {
        // Minimal initialization
        // Register critical data subscriptions only
    }
    
    virtual void on_tick(IUftStraCtx* ctx, const char* stdCode, WTSTickData* newTick) override
    {
        // Ultra-fast tick processing
        // Immediate signal generation and execution
    }
    
    virtual void on_order(IUftStraCtx* ctx, uint32_t localid, const char* stdCode, bool isLong, uint32_t offset, double totalQty, double leftQty, double price, bool isCanceled) override
    {
        // Minimal order processing logic
    }
};
```

## Advanced Strategy Features

WonderTrader provides several advanced features for strategy development:

### 1. Strategy Parameters

Strategies can use parameters that can be configured externally:

```mermaid
graph TD
    Strategy["Strategy Implementation"] --> Params["Parameter Definition<br>watch_param(), sync_param()"]
    Params --> Config["Configuration<br>JSON/YAML Files"]
    
    Config --> Runtime["Runtime<br>Parameter Updates"]
    Runtime --> Notifier["Parameter Update Notification<br>on_params_updated()"]
    Notifier --> Strategy
```

Sources:
- [src/WtUftCore/UftStraContext.h:78-97]()

### 2. Strategy Persistence

Strategies can save and restore their state:

```mermaid
graph TD
    Strategy["Strategy Implementation"] --> UserData["User Data<br>save_userdata(), load_userdata()"]
    UserData --> StateFiles["State Files<br>JSON Format"]
    
    Strategy --> PositionData["Position Data<br>save_data(), load_data()"]
    PositionData --> PosFiles["Position Files<br>JSON Format"]
    
    StateFiles --> Restore["State Restoration<br>on_init()"]
    PosFiles --> Restore
    Restore --> Strategy
```

Sources:
- [src/WtCore/CtaStraBaseCtx.cpp:221-277]()
- [src/WtCore/CtaStraBaseCtx.cpp:279-495]()

### 3. Strategy Logging and Visualization

WonderTrader supports logging and visualization of strategy data:

```mermaid
graph TD
    Strategy["Strategy Implementation"] --> Logging["Logging Functions<br>log_info(), log_debug(), log_error()"]
    Strategy --> TradeLog["Trade Logging<br>log_trade(), log_close()"]
    Strategy --> SignalLog["Signal Logging<br>log_signal()"]
    
    Strategy --> Charts["Chart Creation<br>set_chart_kline()"]
    Strategy --> Indicators["Indicator Registration<br>register_index(), register_index_line()"]
    Strategy --> IndValues["Indicator Value Updates<br>set_index_value()"]
    
    Logging --> LogFiles["Log Files"]
    TradeLog --> CSVFiles["CSV Output Files"]
    SignalLog --> CSVFiles
    
    Charts --> ChartFiles["Chart Definition Files<br>JSON Format"]
    Indicators --> ChartFiles
    IndValues --> IndCSV["Indicator CSV Files"]
```

Sources:
- [src/WtCore/CtaStraBaseCtx.cpp:187-205]()
- [src/WtBtCore/CtaMocker.cpp:394-397]()

## Integration with Trading Engines

Strategies are integrated with the appropriate trading engines based on their type:

```mermaid
graph TD
    subgraph "Strategy Implementations"
        CtaStrategy["CTA Strategy"]
        HftStrategy["HFT Strategy"]
        SelStrategy["SEL Strategy"]
        UftStrategy["UFT Strategy"]
    end
    
    subgraph "Strategy Contexts"
        CtaCtx["CTA Strategy Context"]
        HftCtx["HFT Strategy Context"]
        SelCtx["SEL Strategy Context"]
        UftCtx["UFT Strategy Context"]
    end
    
    subgraph "Trading Engines"
        CtaEngine["WtCtaEngine"]
        HftEngine["WtHftEngine"]
        SelEngine["WtSelEngine"]
        UftEngine["WtUftEngine"]
    end
    
    CtaStrategy --> CtaCtx
    HftStrategy --> HftCtx
    SelStrategy --> SelCtx
    UftStrategy --> UftCtx
    
    CtaCtx --> CtaEngine
    HftCtx --> HftEngine
    SelCtx --> SelEngine
    UftCtx --> UftEngine
    
    subgraph "Backtesting"
        CtaMocker["CTA Mocker"]
        HftMocker["HFT Mocker"]
        SelMocker["SEL Mocker"]
        UftMocker["UFT Mocker"]
    end
    
    CtaStrategy --> CtaMocker
    HftStrategy --> HftMocker
    SelStrategy --> SelMocker
    UftStrategy --> UftMocker
```

Sources:
- [src/WtBtCore/CtaMocker.cpp:413-449]()
- [src/WtBtCore/HftMocker.cpp:213-250]()
- [src/WtUftCore/WtUftEngine.cpp:30-40]()

## Strategy Development Best Practices

Here are some best practices for developing strategies in WonderTrader:

1. **Initialization**: Keep initialization logic in `on_init()` minimal, focusing on essential setup and configuration.

2. **Event Handling**: Implement appropriate event handlers based on strategy requirements and data sensitivity.

3. **Position Management**: Use the appropriate position management methods for your strategy type:
   - CTA & SEL: Use `stra_set_position()` for target position-based approach
   - HFT & UFT: Use `stra_buy()` and `stra_sell()` for direct order control

4. **Error Handling**: Implement robust error handling and validation to prevent unexpected behavior during trading.

5. **Parameter Optimization**: Use the parameter management system for easy strategy optimization and tuning.

6. **State Persistence**: Implement proper state saving and loading for strategy continuity across sessions.

7. **Backtesting**: Ensure strategies are designed to work in both live trading and backtesting environments.

8. **Logging**: Use the logging system effectively to track strategy behavior and diagnose issues.

---

