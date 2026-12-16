<!-- source: DeepWiki mcp.deepwiki.com · repo shinnytech/tqsdk-python · page 4 Trading Strategies · fetched 2026-11-12 -->

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/conf.py](doc/conf.py)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/lib/__init__.py](tqsdk/lib/__init__.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)

</details>



This document covers the tools and frameworks for implementing automated trading strategies in TqSdk. The trading strategies system provides position management, algorithmic trading capabilities, and order execution frameworks that work seamlessly with both live trading and backtesting environments.

For market data access and technical analysis functions used within trading strategies, see [Technical Analysis](#5). For backtesting and simulation capabilities, see [Backtesting and Simulation](#6).

## Overview

TqSdk's trading strategy framework is built around three core concepts:

- **Position Management**: Automated adjustment of positions to target levels using `TargetPosTask`.
- **Algorithmic Trading**: Time-based execution strategies like TWAP and multi-phase schedulers.
- **Order Execution**: Underlying order management and price tracking systems.

The framework handles the complexities of different exchanges, offset priorities (today/yesterday positions), order splitting for large volumes, and price modes while providing a simple interface for strategy implementation.

## Position Management Architecture

### TargetPosTask System

The `TargetPosTask` class is the core position management tool that automatically adjusts positions to target levels. It uses a singleton pattern to ensure only one instance per account-symbol combination exists [tqsdk/lib/target_pos_task.py:22-35]().

```mermaid
graph TB
    subgraph "Position Management Layer"
        TPS["TargetPosTaskSingleton"] 
        TPT["TargetPosTask"]
        TPT_instances["TargetPosTaskSingleton._instances dict<br/>key: account_key#symbol"]
    end
    
    subgraph "Order Execution Layer"
        IOUATT["InsertOrderUntilAllTradedTask"]
        IOT["InsertOrderTask"]
        PriceCalculator["Price Calculator<br/>ACTIVE/PASSIVE/Custom"]
    end
    
    subgraph "Market Data Integration"
        Quote["Quote Object"]
        TradingTime["_is_in_trading_time"]
        LocalTime["Local Time Record"]
    end
    
    subgraph "Account Integration"
        Position["Position Object"]
        Orders["Orders Collection"]
        AccountValidation["_check_valid"]
    end
    
    TPS --> TPT_instances
    TPS --> TPT
    TPT --> IOUATT
    TPT --> Quote
    TPT --> Position
    TPT --> TradingTime
    
    IOUATT --> IOT
    IOUATT --> PriceCalculator
    
    IOT --> Quote
    IOT --> Orders
    
    Quote --> LocalTime
    Position --> AccountValidation
```

**TargetPosTask Workflow**

The `TargetPosTask` does not place orders immediately upon calling `set_target_volume`; instead, it executes actions during subsequent `wait_update` calls [tqsdk/lib/target_pos_task.py:76-76]().

```mermaid
graph LR
    subgraph "Initialization"
        Create["Create TargetPosTask"]
        Validate["Validate Parameters"]
        Register["Register in Singleton"]
    end
    
    subgraph "Position Adjustment"
        SetTarget["set_target_volume()"]
        CalcDelta["Calculate Position Delta"]
        CheckTime["Check Trading Time"]
        GenOrders["Generate Order Sequence"]
    end
    
    subgraph "Order Execution"
        CreateTask["Create InsertOrderUntilAllTradedTask"]
        TrackPrice["Track Price Changes"]
        CancelReorder["Cancel & Reorder on Price Change"]
        Complete["Wait for Completion"]
    end
    
    Create --> Validate
    Validate --> Register
    Register --> SetTarget
    SetTarget --> CalcDelta
    CalcDelta --> CheckTime
    CheckTime --> GenOrders
    GenOrders --> CreateTask
    CreateTask --> TrackPrice
    TrackPrice --> CancelReorder
    CancelReorder --> Complete
    Complete --> SetTarget
```

Sources: [tqsdk/lib/target_pos_task.py:22-63](), [tqsdk/lib/target_pos_task.py:65-124](), [tqsdk/lib/target_pos_task.py:355-408]()

### Order Execution Framework

The order execution system handles different aspects of order management:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `InsertOrderTask` | Basic order placement | Order lifecycle management, trade notifications [tqsdk/lib/target_pos_task.py:625-696]() |
| `InsertOrderUntilAllTradedTask` | Chase orders until filled | Price tracking, automatic cancel/reorder [tqsdk/lib/target_pos_task.py:503-593]() |
| `TargetPosTask` | Position-based trading | Offset priority handling, volume limits [tqsdk/lib/target_pos_task.py:65-124]() |

**Order Splitting and Volume Management**

When `min_volume` and `max_volume` are set, the system enters "large order splitting mode" [tqsdk/lib/target_pos_task.py:82-93]().

```mermaid
graph TB
    subgraph "Volume Calculation"
        TotalVol["Total Volume"]
        CheckLimit["volume >= max_volume?"]
        RandomVol["Random Volume<br/>[min_volume, max_volume]"]
        DirectVol["Direct Volume<br/>(remaining volume)"]
    end
    
    subgraph "Order Execution"
        PlaceOrder["Place Order"]
        WaitFill["Wait for Fill"]
        UpdateRemaining["Update Remaining Volume"]
        CheckComplete["Complete?"]
    end
    
    TotalVol --> CheckLimit
    CheckLimit -->|Yes| RandomVol
    CheckLimit -->|No| DirectVol
    RandomVol --> PlaceOrder
    DirectVol --> PlaceOrder
    PlaceOrder --> WaitFill
    WaitFill --> UpdateRemaining
    UpdateRemaining --> CheckComplete
    CheckComplete -->|No| CheckLimit
    CheckComplete -->|Yes| End["End"]
```

Sources: [tqsdk/lib/target_pos_task.py:82-93](), [tqsdk/lib/target_pos_task.py:503-593](), [tqsdk/lib/target_pos_task.py:625-696]()

## Algorithmic Trading Tools

### TWAP Algorithm

The `Twap` class implements Time-Weighted Average Price execution, breaking large orders into smaller pieces over a specified time duration [tqsdk/algorithm/twap.py:18-153]().

```mermaid
graph TB
    subgraph "TWAP Initialization"
        TwapCreate["Twap Constructor"]
        ValidateParams["Validate Parameters"]
        GenVolList["Generate Volume List"]
        GenTimeList["Generate Time Intervals"]
    end
    
    subgraph "Execution Engine"
        StartExec["Start Execution"]
        PassiveOrder["Place Passive Order"]
        MonitorTime["Monitor Time Progress"]
        SwitchActive["Switch to Active Price"]
        TradeTracking["Track Trades"]
    end
    
    subgraph "Time Management"
        TradingTime["Trading Time Calculation"]
        DeadlineCalc["Calculate Deadlines"]
        StrictDeadline["Strict Deadline (2/3 time)"]
        FinalDeadline["Final Deadline"]
    end
    
    TwapCreate --> ValidateParams
    ValidateParams --> GenVolList
    GenVolList --> GenTimeList
    GenTimeList --> StartExec
    
    StartExec --> PassiveOrder
    PassiveOrder --> MonitorTime
    MonitorTime --> SwitchActive
    SwitchActive --> TradeTracking
    
    MonitorTime --> TradingTime
    TradingTime --> DeadlineCalc
    DeadlineCalc --> StrictDeadline
    DeadlineCalc --> FinalDeadline
```

Sources: [tqsdk/algorithm/twap.py:18-153](), [tqsdk/algorithm/twap.py:154-242]()

### TargetPosScheduler

The `TargetPosScheduler` enables multi-phase strategy execution based on a time table with different target positions and price modes [tqsdk/lib/target_pos_scheduler.py:19-151]().

```mermaid
graph TB
    subgraph "Schedule Definition"
        DataFrame["DataFrame Input"]
        Columns["interval | target_pos | price"]
        ValidateTable["Validate Time Table"]
        CalcDeadlines["Calculate Deadlines"]
    end
    
    subgraph "Phase Execution"
        IterateRows["Iterate Table Rows"]
        CheckPrice["price != None?"]
        CreateTPT["Create TargetPosTask"]
        SetTarget["Set Target Position"]
        MonitorDeadline["Monitor Deadline"]
        CancelTPT["Cancel TargetPosTask"]
    end
    
    subgraph "Completion Logic"
        LastPhase["Last Phase?"]
        WaitComplete["Wait for Position Match"]
        NextPhase["Move to Next Phase"]
        Finished["Mark Finished"]
    end
    
    DataFrame --> Columns
    Columns --> ValidateTable
    ValidateTable --> CalcDeadlines
    CalcDeadlines --> IterateRows
    
    IterateRows --> CheckPrice
    CheckPrice -->|Yes| CreateTPT
    CheckPrice -->|No| MonitorDeadline
    CreateTPT --> SetTarget
    SetTarget --> MonitorDeadline
    MonitorDeadline --> LastPhase
    
    LastPhase -->|No| CancelTPT
    LastPhase -->|Yes| WaitComplete
    CancelTPT --> NextPhase
    WaitComplete --> Finished
    NextPhase --> IterateRows
```

Sources: [tqsdk/lib/target_pos_scheduler.py:19-151]()

## Price Modes and Order Types

### Price Mode Implementation

The trading system supports `ACTIVE`, `PASSIVE`, and custom `Callable` price modes [tqsdk/lib/target_pos_task.py:100-103]().

```mermaid
graph TB
    subgraph "Price Mode Selection"
        PriceParam["price parameter"]
        CheckType["Check Type"]
        StringMode["String Mode"]
        FunctionMode["Function Mode"]
    end
    
    subgraph "String Price Modes"
        Active["ACTIVE<br/>Aggressive Price"]
        Passive["PASSIVE<br/>Queue Price"]
        ActiveLogic["BUY: ask_price1<br/>SELL: bid_price1"]
        PassiveLogic["BUY: bid_price1<br/>SELL: ask_price1"]
    end
    
    subgraph "Custom Price Function"
        CustomFunc["Callable[[str], Union[float, int]]"]
        DirectionParam["direction: 'BUY' or 'SELL'"]
        ReturnPrice["Return: price value"]
        ValidatePrice["Validate: not NaN"]
    end
    
    subgraph "Fallback Logic"
        CheckNaN["Price is NaN?"]
        FallbackBid["Use opposite side"]
        FallbackLast["Use last_price"]
        FallbackPreClose["Use pre_close"]
    end
    
    PriceParam --> CheckType
    CheckType --> StringMode
    CheckType --> FunctionMode
    
    StringMode --> Active
    StringMode --> Passive
    Active --> ActiveLogic
    Passive --> PassiveLogic
    
    FunctionMode --> CustomFunc
    CustomFunc --> DirectionParam
    DirectionParam --> ReturnPrice
    ReturnPrice --> ValidatePrice
    
    ActiveLogic --> CheckNaN
    PassiveLogic --> CheckNaN
    ReturnPrice --> CheckNaN
    CheckNaN -->|Yes| FallbackBid
    FallbackBid --> FallbackLast
    FallbackLast --> FallbackPreClose
```

Sources: [tqsdk/lib/target_pos_task.py:100-103](), [tqsdk/lib/target_pos_task.py:594-612]()

### Offset Priority System

The `offset_priority` system handles rules for closing today's vs yesterday's positions [tqsdk/lib/target_pos_task.py:105-113]().

```mermaid
graph TB
    subgraph "Offset Priority Modes"
        Priority["offset_priority parameter"]
        TodayYesterday["今昨,开<br/>Today, Yesterday, then Open"]
        TodayYesterdayOpen["今昨开<br/>Today, Yesterday, and Open simultaneously"]
        YesterdayOpen["昨开<br/>Yesterday and Open only"]
        OpenOnly["开<br/>Open only (no closing)"]
    end
    
    subgraph "Exchange Rules"
        SHFE["SHFE/INE<br/>Distinguish Today/Yesterday"]
        CFFEX["CFFEX<br/>Auto Today/Yesterday"]
        ExchangeCheck["Exchange Check"]
    end
    
    subgraph "Position Calculation"
        GetOrder["Calculate Order Requirements"]
        TodayPos["Today Position"]
        YesterdayPos["Yesterday Position"]
        FrozenVolume["Frozen Volume"]
        AvailableVolume["Available Volume"]
    end
    
    Priority --> TodayYesterday
    Priority --> TodayYesterdayOpen
    Priority --> YesterdayOpen
    Priority --> OpenOnly
    
    TodayYesterday --> ExchangeCheck
    ExchangeCheck --> SHFE
    ExchangeCheck --> CFFEX
    
    SHFE --> GetOrder
    CFFEX --> GetOrder
    GetOrder --> TodayPos
    GetOrder --> YesterdayPos
    TodayPos --> FrozenVolume
    YesterdayPos --> FrozenVolume
    FrozenVolume --> AvailableVolume
```

Sources: [tqsdk/lib/target_pos_task.py:105-113](), [tqsdk/lib/target_pos_task.py:288-338]()

## Integration with Trading System

### Account and Multi-Account Support

`TargetPosTask` supports multiple account types including `TqSim`, `TqAccount`, and `TqCtp` [tqsdk/api.py:109-138](). In multi-account mode, the `account` parameter must be specified [tqsdk/lib/target_pos_task.py:41-41]().

```mermaid
graph TB
    subgraph "Account Validation"
        AccountParam["account parameter"]
        CheckValid["api._account._check_valid()"]
        MultiAccountMode["Multi-account mode?"]
        RequireAccount["Require account specification"]
    end
    
    subgraph "Account Types"
        TqSim["TqSim<br/>Simulation Account"]
        TqAccount["TqAccount<br/>Real Trading Account"] 
        TqKq["TqKq<br/>Kuaqi Simulation"]
        TqCtp["TqCtp<br/>Direct CTP Connection"]
    end
    
    subgraph "Position and Order Access"
        GetPosition["account.get_position(symbol)"]
        GetOrders["position.orders"]
        InsertOrder["api.insert_order(..., account=account)"]
        CancelOrder["api.cancel_order(..., account=account)"]
    end
    
    AccountParam --> CheckValid
    CheckValid --> MultiAccountMode
    MultiAccountMode -->|Yes| RequireAccount
    
    RequireAccount --> TqSim
    RequireAccount --> TqAccount
    RequireAccount --> TqKq
    RequireAccount --> TqCtp
    
    TqSim --> GetPosition
    TqAccount --> GetPosition
    GetPosition --> GetOrders
    GetPosition --> InsertOrder
    InsertOrder --> CancelOrder
```

Sources: [tqsdk/lib/target_pos_task.py:39-42](), [tqsdk/api.py:109-138]()

### Trading Time Validation

The system ensures orders are only placed during valid trading sessions using `_is_in_trading_time` [tqsdk/lib/target_pos_task.py:372-372]().

```mermaid
graph TB
    subgraph "Time Sources"
        BacktestMode["Backtest Mode"]
        LiveMode["Live Trading Mode"]
        BacktestTime["TqBacktest._current_dt"]
        QuoteTime["quote.datetime"]
        LocalTime["Local Time Record"]
    end
    
    subgraph "Trading Time Check"
        GetTradingTime["Get Trading Time Ranges"]
        DaySession["Day Session Times"]
        NightSession["Night Session Times"]
        ValidateTime["_is_in_trading_time()"]
    end
    
    subgraph "Wait Logic"
        InTradingTime["In Trading Time?"]
        WaitUpdate["Wait for Time Update"]
        ProceedTrading["Proceed with Trading"]
        UpdateTimeRecord["Update Time Record"]
    end
    
    BacktestMode --> BacktestTime
    LiveMode --> QuoteTime
    LiveMode --> LocalTime
    
    BacktestTime --> ValidateTime
    QuoteTime --> ValidateTime
    LocalTime --> ValidateTime
    
    ValidateTime --> GetTradingTime
    GetTradingTime --> DaySession
    GetTradingTime --> NightSession
    DaySession --> InTradingTime
    NightSession --> InTradingTime
    
    InTradingTime -->|No| WaitUpdate
    InTradingTime -->|Yes| ProceedTrading
    WaitUpdate --> UpdateTimeRecord
    UpdateTimeRecord --> InTradingTime
```

Sources: [tqsdk/lib/target_pos_task.py:372-382](), [tqsdk/lib/target_pos_task.py:340-353]()

---

