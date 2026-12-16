<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wondertrader · page 5 Execution System · fetched 2026-11-12 -->

# Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/ExecuteDefs.h](src/Includes/ExecuteDefs.h)
- [src/Includes/ITraderApi.h](src/Includes/ITraderApi.h)
- [src/Includes/WTSTradeDef.hpp](src/Includes/WTSTradeDef.hpp)
- [src/TraderCTP/TraderCTP.cpp](src/TraderCTP/TraderCTP.cpp)
- [src/TraderCTP/TraderCTP.h](src/TraderCTP/TraderCTP.h)
- [src/TraderCTPMini/TraderCTPMini.cpp](src/TraderCTPMini/TraderCTPMini.cpp)
- [src/TraderCTPOpt/TraderCTPOpt.cpp](src/TraderCTPOpt/TraderCTPOpt.cpp)
- [src/TraderDumper/TraderAdapter.cpp](src/TraderDumper/TraderAdapter.cpp)
- [src/TraderDumper/TraderAdapter.h](src/TraderDumper/TraderAdapter.h)
- [src/TraderFemas/TraderFemas.cpp](src/TraderFemas/TraderFemas.cpp)
- [src/WtCore/TraderAdapter.cpp](src/WtCore/TraderAdapter.cpp)
- [src/WtCore/TraderAdapter.h](src/WtCore/TraderAdapter.h)
- [src/WtCore/WtDiffExecuter.cpp](src/WtCore/WtDiffExecuter.cpp)
- [src/WtCore/WtDiffExecuter.h](src/WtCore/WtDiffExecuter.h)
- [src/WtCore/WtExecuterFactory.cpp](src/WtCore/WtExecuterFactory.cpp)
- [src/WtCore/WtExecuterFactory.h](src/WtCore/WtExecuterFactory.h)
- [src/WtCore/WtLocalExecuter.cpp](src/WtCore/WtLocalExecuter.cpp)
- [src/WtCore/WtLocalExecuter.h](src/WtCore/WtLocalExecuter.h)
- [src/WtExeFact/WtDiffMinImpactExeUnit.cpp](src/WtExeFact/WtDiffMinImpactExeUnit.cpp)
- [src/WtExeFact/WtDiffMinImpactExeUnit.h](src/WtExeFact/WtDiffMinImpactExeUnit.h)
- [src/WtExeFact/WtMinImpactExeUnit.cpp](src/WtExeFact/WtMinImpactExeUnit.cpp)
- [src/WtExeFact/WtMinImpactExeUnit.h](src/WtExeFact/WtMinImpactExeUnit.h)
- [src/WtUftCore/TraderAdapter.cpp](src/WtUftCore/TraderAdapter.cpp)
- [src/WtUftCore/TraderAdapter.h](src/WtUftCore/TraderAdapter.h)

</details>



The Execution System in WonderTrader is responsible for translating strategy-generated position targets into actual orders that are sent to trading platforms. It manages the entire order execution process including risk control, handling of orders and trades, and monitoring of position changes. This page documents the architecture and components of the execution system, how orders flow through the system, and the various execution strategies available.

For information about trading strategy engines that generate position targets, see [Trading Engines](#2).

## Architecture Overview

The Execution System consists of three main layers:

1. **Trader Adapter Layer**: Interfaces with trading platforms
2. **Executer Layer**: Manages execution units and provides execution context
3. **Execution Unit Layer**: Implements specific execution strategies

```mermaid
graph TD
    subgraph "Strategy Layer (External)"
        Strategy["Trading Strategy"]
    end

    subgraph "Execution System"
        subgraph "Executer Layer"
            WtLocalExecuter["WtLocalExecuter"]
            WtDiffExecuter["WtDiffExecuter"]
        end

        subgraph "Execution Unit Layer"
            WtMinImpactExeUnit["WtMinImpactExeUnit"]
            WtDiffMinImpactExeUnit["WtDiffMinImpactExeUnit"]
        end

        subgraph "Trader Adapter Layer"
            TraderAdapter["TraderAdapter"]
            TraderCTP["TraderCTP"]
            TraderCTPMini["TraderCTPMini"]
            TraderCTPOpt["TraderCTPOpt"]
            TraderFemas["TraderFemas"]
        end
    end

    subgraph "Trading Platform Layer (External)"
        Platform["Trading Platform (CTP/FEMAS/etc.)"]
    end

    Strategy -- "Target Positions" --> WtLocalExecuter
    Strategy -- "Position Differences" --> WtDiffExecuter
    
    WtLocalExecuter --> WtMinImpactExeUnit
    WtDiffExecuter --> WtDiffMinImpactExeUnit
    
    WtMinImpactExeUnit -- "Orders" --> TraderAdapter
    WtDiffMinImpactExeUnit -- "Orders" --> TraderAdapter
    
    TraderAdapter -.- TraderCTP
    TraderAdapter -.- TraderCTPMini
    TraderAdapter -.- TraderCTPOpt
    TraderAdapter -.- TraderFemas
    
    TraderCTP -- "API Calls" --> Platform
    TraderCTPMini -- "API Calls" --> Platform
    TraderCTPOpt -- "API Calls" --> Platform
    TraderFemas -- "API Calls" --> Platform

    Platform -- "Order/Trade Feedback" -.-> TraderAdapter
    TraderAdapter -- "Notifications" -.-> WtMinImpactExeUnit
    TraderAdapter -- "Notifications" -.-> WtDiffMinImpactExeUnit
```

Sources: [src/WtCore/TraderAdapter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.cpp), [src/WtCore/WtLocalExecuter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp), [src/WtCore/WtDiffExecuter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtDiffExecuter.cpp), [src/WtExeFact/WtMinImpactExeUnit.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp)

## Order Execution Workflow

The following diagram illustrates the flow of a trade through the execution system:

```mermaid
sequenceDiagram
    participant Strategy as Strategy
    participant Executer as WtLocalExecuter
    participant ExeUnit as WtMinImpactExeUnit
    participant TrAdapter as TraderAdapter
    participant Platform as Trading Platform

    Strategy->>Executer: set_position(code, target)
    Executer->>Executer: Scale target position
    Executer->>ExeUnit: set_position(code, scaled_target)
    
    ExeUnit->>ExeUnit: Calculate difference from current position
    ExeUnit->>ExeUnit: Determine execution parameters
    Note over ExeUnit: Consider market impact, price mode, order size
    
    ExeUnit->>TrAdapter: buy/sell(code, price, qty)
    TrAdapter->>TrAdapter: Generate local order ID
    TrAdapter->>TrAdapter: Apply risk control checks
    TrAdapter->>TrAdapter: Prepare entrust object
    
    TrAdapter->>Platform: orderInsert(entrust)
    Platform-->>TrAdapter: Order feedback
    TrAdapter-->>ExeUnit: Order notification
    
    Platform-->>TrAdapter: Trade feedback
    TrAdapter-->>ExeUnit: Trade notification
    ExeUnit-->>ExeUnit: Update internal state
    ExeUnit-->>Executer: Position update notification
```

Sources: [src/WtCore/WtLocalExecuter.cpp:279-304](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp), [src/WtExeFact/WtMinImpactExeUnit.cpp:267-477](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp), [src/WtCore/TraderAdapter.cpp:483-504](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.cpp)

## Trader Adapter Layer

The Trader Adapter layer is the interface between WonderTrader and various trading platforms. It handles order submission, cancellation, and feedback processing.

### Component Structure

```mermaid
classDiagram
    class ITraderApi {
        <<interface>>
        +init(WTSVariant* params): bool
        +connect()
        +disconnect()
        +makeEntrustID(char* buffer, int length): bool
        +orderInsert(WTSEntrust* entrust): int
        +orderAction(WTSEntrustAction* action): int
        +queryAccount(): int
        +queryPositions(): int
        +queryOrders(): int
        +queryTrades(): int
    }

    class ITraderSpi {
        <<interface>>
        +handleEvent(WTSTraderEvent e, int32_t ec)
        +onLoginResult(bool bSucc, const char* msg, uint32_t tradingdate)
        +onRspEntrust(WTSEntrust* entrust, WTSError* err)
        +onRspAccount(WTSArray* ayAccounts)
        +onRspPosition(const WTSArray* ayPositions)
        +onRspOrders(const WTSArray* ayOrders)
        +onRspTrades(const WTSArray* ayTrades)
        +onPushOrder(WTSOrderInfo* orderInfo)
        +onPushTrade(WTSTradeInfo* tradeRecord)
    }

    class TraderAdapter {
        -WTSVariant* _cfg
        -ITraderApi* _trader_api
        -AdapterState _state
        -unordered_map<string, PosItem> _positions
        -OrderMap* _orders
        +init(const char* id, WTSVariant* params, IBaseDataMgr* bdMgr, ActionPolicyMgr* policyMgr): bool
        +run(): bool
        +buy(const char* stdCode, double price, double qty, int flag, bool bForceClose): OrderIDs
        +sell(const char* stdCode, double price, double qty, int flag, bool bForceClose): OrderIDs
        +cancel(uint32_t localid): bool
        +getPosition(const char* stdCode, bool bValidOnly, int32_t flag): double
    }
    
    ITraderApi <|.. TraderCTP
    ITraderApi <|.. TraderCTPMini
    ITraderApi <|.. TraderCTPOpt
    ITraderApi <|.. TraderFemas
    
    ITraderSpi <|.. TraderAdapter
    
    TraderAdapter --> ITraderApi : uses
```

Sources: [src/Includes/ITraderApi.h](https://github.com/wondertrader/wondertrader/blob/master/src/Includes/ITraderApi.h), [src/WtCore/TraderAdapter.h](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.h), [src/TraderCTP/TraderCTP.h](https://github.com/wondertrader/wondertrader/blob/master/src/TraderCTP/TraderCTP.h)

### TraderAdapter Implementations

WonderTrader provides several implementations of `TraderAdapter` for different trading platforms:

| Adapter | Description | Platform |
| ------- | ----------- | -------- |
| TraderCTP | Standard CTP trader adapter | China Financial Futures Exchange (CFFEX) standard |
| TraderCTPMini | Mini CTP trader adapter | Lightweight CTP implementation |
| TraderCTPOpt | Options CTP trader adapter | CTP for options trading |
| TraderFemas | Femas trader adapter | Femas trading platform |

The `TraderAdapter` class provides methods for buy, sell, and cancel operations, along with position and order management. It also implements risk control mechanisms to prevent excessive trading and self-matching.

Sources: [src/TraderCTP/TraderCTP.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/TraderCTP/TraderCTP.cpp), [src/TraderCTPMini/TraderCTPMini.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/TraderCTPMini/TraderCTPMini.cpp), [src/TraderCTPOpt/TraderCTPOpt.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/TraderCTPOpt/TraderCTPOpt.cpp), [src/TraderFemas/TraderFemas.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/TraderFemas/TraderFemas.cpp)

## Executer Layer

The Executer layer manages execution units and provides the execution context. It receives target positions from strategies and determines how to achieve them through the execution units.

### Main Executers

WonderTrader provides two main types of executers:

1. **WtLocalExecuter**: Manages execution based on absolute target positions
2. **WtDiffExecuter**: Manages execution based on position differences

```mermaid
classDiagram
    class IExecCommand {
        <<interface>>
        +name(): string
        +set_position(const char* stdCode, double targetPos)
        +set_position(const wt_hashmap<string, double>& targets)
        +clear_all_position(const char* stdCode)
    }
    
    class ExecuteContext {
        <<interface>>
        +getTicks(const char* code, uint32_t count): WTSTickSlice*
        +grabLastTick(const char* code): WTSTickData*
        +getPosition(const char* stdCode, bool validOnly): double
        +getUndoneQty(const char* stdCode): double
        +getOrders(const char* code): OrderMap*
        +buy(const char* code, double price, double qty): OrderIDs
        +sell(const char* code, double price, double qty): OrderIDs
        +cancel(uint32_t localid): bool
        +writeLog(const char* message)
    }
    
    class WtLocalExecuter {
        -TraderAdapter* _trader
        -double _scale
        -wt_hashmap<string, double> _target_pos
        -bool _channel_ready
        -wt_hashmap<string, ExecuteUnitPtr> _unit_map
        +init(WTSVariant* params): bool
        +set_position(const char* stdCode, double newVol)
        +set_position(const wt_hashmap<string, double>& targets)
        +on_position_changed(const char* stdCode, double diffPos)
    }
    
    class WtDiffExecuter {
        -TraderAdapter* _trader
        -double _scale
        -wt_hashmap<string, ExecuteUnitPtr> _unit_map
        -bool _channel_ready
        -wt_hashmap<string, double> _target_pos
        +init(WTSVariant* params): bool
        +set_position_directly(const char* stdCode, double newVol)
        +set_position(const wt_hashmap<string, double>& targets)
        +clear_all_position(const char* stdCode)
    }
    
    ExecuteContext <|.. WtLocalExecuter
    ExecuteContext <|.. WtDiffExecuter
    IExecCommand <|.. WtLocalExecuter
    IExecCommand <|.. WtDiffExecuter
```

Sources: [src/WtCore/WtLocalExecuter.h](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.h), [src/WtCore/WtLocalExecuter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp), [src/WtCore/WtDiffExecuter.h](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtDiffExecuter.h), [src/WtCore/WtDiffExecuter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtDiffExecuter.cpp)

### Position Management

The executers manage target positions and convert strategy signals into execution instructions:

1. **Target Position Management**:
   - WtLocalExecuter tracks absolute target positions for each instrument
   - WtDiffExecuter tracks position differences to be applied
   
2. **Scaling**:
   - Positions can be scaled by a configurable factor
   - Useful for applying partial execution or scaling up/down the position

3. **Position Groups**:
   - Instruments can be grouped for execution
   - Useful for spread trading or basket execution

Sources: [src/WtCore/WtLocalExecuter.cpp:279-318](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp), [src/WtCore/WtDiffExecuter.cpp:136-180](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtDiffExecuter.cpp)

## Execution Unit Layer

The Execution Unit layer implements specific execution strategies. These units determine how orders should be placed to achieve target positions while minimizing market impact.

### Execution Unit Types

WonderTrader provides several execution units:

1. **WtMinImpactExeUnit**: Minimizes market impact by intelligently placing orders
2. **WtDiffMinImpactExeUnit**: Similar to WtMinImpactExeUnit but operates on position differences

```mermaid
classDiagram
    class ExecuteUnit {
        <<interface>>
        +getFactName(): const char*
        +getName(): const char*
        +init(ExecuteContext* ctx, const char* stdCode, WTSVariant* cfg)
        +on_tick(WTSTickData* newTick)
        +on_order(uint32_t localid, const char* stdCode, bool isBuy, double leftover, double price, bool isCanceled)
        +on_trade(uint32_t localid, const char* stdCode, bool isBuy, double vol, double price)
        +on_entrust(uint32_t localid, const char* stdCode, bool bSuccess, const char* message)
        +on_channel_ready()
        +on_channel_lost()
        +set_position(const char* stdCode, double newVol)
        +clear_all_position(const char* stdCode)
    }
    
    class WtMinImpactExeUnit {
        -string _code
        -double _target_pos
        -WTSTickData* _last_tick
        -WTSCommodityInfo* _comm_info
        -WTSSessionInfo* _sess_info
        -int32_t _price_mode
        -int32_t _price_offset
        -uint32_t _expire_secs
        -uint32_t _cancel_cnt
        -uint32_t _cancel_times
        -uint64_t _last_place_time
        -uint64_t _last_tick_time
        -bool _in_calc
        -OrderMonitor _orders_mon
        +do_calc()
        +set_position(const char* stdCode, double newVol)
        +clear_all_position(const char* stdCode)
    }
    
    class WtDiffMinImpactExeUnit {
        -string _code
        -double _left_diff
        -WTSTickData* _last_tick
        -WTSCommodityInfo* _comm_info
        -WTSSessionInfo* _sess_info
        -int32_t _price_mode
        -int32_t _price_offset
        -uint32_t _expire_secs
        -uint32_t _cancel_cnt
        -uint32_t _cancel_times
        -uint64_t _last_place_time
        -uint64_t _last_tick_time
        -bool _in_calc
        -OrderMonitor _orders_mon
        +do_calc()
        +set_position(const char* stdCode, double newVol)
        +clear_all_position(const char* stdCode)
    }
    
    ExecuteUnit <|.. WtMinImpactExeUnit
    ExecuteUnit <|.. WtDiffMinImpactExeUnit
```

Sources: [src/WtExeFact/WtMinImpactExeUnit.h](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.h), [src/WtExeFact/WtMinImpactExeUnit.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp), [src/WtExeFact/WtDiffMinImpactExeUnit.h](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtDiffMinImpactExeUnit.h), [src/WtExeFact/WtDiffMinImpactExeUnit.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtDiffMinImpactExeUnit.cpp)

### Minimum Impact Execution Strategy

The `WtMinImpactExeUnit` implements a minimum market impact execution strategy with several configurable parameters:

| Parameter | Description |
| --------- | ----------- |
| `pricemode` | Price mode: 0=last price, -1=best price, 1=opposite price, 2=auto |
| `offset` | Price offset in ticks, can be positive or negative |
| `expire` | Order expiration time in seconds |
| `span` | Minimum time span between order placements in milliseconds |
| `byrate` | Whether to calculate order volume by rate or fixed lots |
| `lots` | Fixed order size if byrate=false |
| `rate` | Rate of visible opposite volume to use if byrate=true |
| `minopenlots` | Minimum lots for opening positions |

The execution algorithm works as follows:

1. Calculate the difference between current and target positions
2. Check if there are any undone orders that should be canceled
3. Determine the appropriate price level based on the price mode
4. Calculate the appropriate order size based on configuration
5. Apply risk controls and market conditions
6. Place the order through the trader adapter
7. Monitor order status and adjust as needed

Sources: [src/WtExeFact/WtMinImpactExeUnit.cpp:78-103](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp), [src/WtExeFact/WtMinImpactExeUnit.cpp:267-477](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp)

## Risk Management

The execution system includes comprehensive risk management mechanisms to prevent excessive trading and control trading risks.

### Risk Control Parameters

Risk control is implemented at the trader adapter level with the following parameters:

| Parameter | Description |
| --------- | ----------- |
| `cancel_total_limits` | Maximum number of cancellations allowed |
| `cancel_times_boundary` | Maximum cancellations within a time window |
| `cancel_stat_timespan` | Time window for cancel rate control (seconds) |
| `order_total_limits` | Maximum number of orders allowed |
| `order_times_boundary` | Maximum orders within a time window |
| `order_stat_timespan` | Time window for order rate control (seconds) |

### Risk Control Flow

```mermaid
flowchart TD
    Start["Order Request"] --> CheckEnabled{"Risk Control\nEnabled?"}
    CheckEnabled -- "No" --> PlaceOrder["Place Order"]
    CheckEnabled -- "Yes" --> CheckExcluded{"Is Code in\nExcluded List?"}
    
    CheckExcluded -- "Yes" --> OrderRejected["Order Rejected"]
    CheckExcluded -- "No" --> GetRiskParams["Get Risk Parameters\nfor Code"]
    
    GetRiskParams --> CheckOrderLimits{"Check Order\nLimits"}
    CheckOrderLimits -- "Passed" --> CheckOrderFrequency{"Check Order\nFrequency"}
    CheckOrderLimits -- "Failed" --> AddToExclude["Add Code to\nExclude List"]
    
    CheckOrderFrequency -- "Passed" --> PlaceOrder
    CheckOrderFrequency -- "Failed" --> AddToExclude
    
    AddToExclude --> OrderRejected
    
    subgraph "Cancel Request Flow"
        CancelStart["Cancel Request"] --> CancelCheckEnabled{"Risk Control\nEnabled?"}
        CancelCheckEnabled -- "No" --> SendCancel["Send Cancel"]
        CancelCheckEnabled -- "Yes" --> CancelCheckExcluded{"Is Code in\nExcluded List?"}
        
        CancelCheckExcluded -- "Yes" --> CancelRejected["Cancel Rejected"]
        CancelCheckExcluded -- "No" --> CancelGetRiskParams["Get Risk Parameters\nfor Code"]
        
        CancelGetRiskParams --> CheckCancelLimits{"Check Cancel\nLimits"}
        CheckCancelLimits -- "Passed" --> CheckCancelFrequency{"Check Cancel\nFrequency"}
        CheckCancelLimits -- "Failed" --> CancelAddToExclude["Add Code to\nExclude List"]
        
        CheckCancelFrequency -- "Passed" --> SendCancel
        CheckCancelFrequency -- "Failed" --> CancelAddToExclude
        
        CancelAddToExclude --> CancelRejected
    end
```

Sources: [src/WtCore/TraderAdapter.cpp:389-452](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.cpp), [src/WtCore/TraderAdapter.cpp:534-588](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.cpp)

## Order and Position Management

The execution system maintains internal state of orders and positions, and provides interfaces to query this information.

### Order States

Orders in the WonderTrader execution system can have the following states:

| State | Description |
| ----- | ----------- |
| `WOS_Submitting` | Order is being submitted |
| `WOS_Accepted` | Order has been accepted by exchange |
| `WOS_Queuing` | Order is queuing at the exchange |
| `WOS_Parttraded` | Order is partially filled |
| `WOS_Alltraded` | Order is fully filled |
| `WOS_Canceled` | Order has been canceled |
| `WOS_Rejected` | Order has been rejected |
| `WOS_Unknown` | Order status is unknown |

### Position Structure

Positions are tracked in a `PosItem` struct with the following fields:

| Field | Description |
| ----- | ----------- |
| `l_newvol` | Long position volume from today |
| `l_newavail` | Available long position volume from today |
| `l_prevol` | Long position volume from previous days |
| `l_preavail` | Available long position volume from previous days |
| `s_newvol` | Short position volume from today |
| `s_newavail` | Available short position volume from today |
| `s_prevol` | Short position volume from previous days |
| `s_preavail` | Available short position volume from previous days |

Sources: [src/WtCore/TraderAdapter.h:47-84](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.h), [src/Includes/WTSTradeDef.hpp:1171-1213](https://github.com/wondertrader/wondertrader/blob/master/src/Includes/WTSTradeDef.hpp)

## Configuration

The execution system is highly configurable through JSON configuration files. Here's an example configuration for a minimum impact execution unit:

```json
{
  "executers": {
    "exec1": {
      "active": true,
      "scale": 1.0,
      "policy": {
        "default": {
          "name": "WtMinImpactExeUnit",
          "offset": 0,
          "expire": 10,
          "pricemode": 2,
          "span": 500,
          "byrate": true,
          "rate": 0.6,
          "minopenlots": 1
        },
        "SHFE.au": {
          "name": "WtMinImpactExeUnit",
          "offset": 1,
          "expire": 20,
          "pricemode": 1,
          "span": 1000,
          "byrate": false,
          "lots": 1
        }
      },
      "clear": {
        "active": true,
        "includes": ["CFFEX.IF", "CFFEX.IC"],
        "excludes": []
      },
      "strict_sync": false,
      "channel": "ctp"
    }
  }
}
```

This configuration sets up an executer named "exec1" with a default execution policy using `WtMinImpactExeUnit` and a specific policy for the SHFE.au contract.

Sources: [src/WtCore/WtLocalExecuter.cpp:51-128](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp), [src/WtExeFact/WtMinImpactExeUnit.cpp:78-103](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp)

## Integration with Trading Strategies

The execution system integrates with trading strategies through the executer interface. Strategies can:

1. Set target positions for specific instruments
2. Set target positions for multiple instruments at once
3. Clear all positions for specific instruments

The execution system handles the translation of these high-level commands into actual orders, taking into account market conditions, risk constraints, and execution strategy parameters.

```mermaid
sequenceDiagram
    participant Strategy as Trading Strategy
    participant Engine as WtEngine
    participant Executer as WtLocalExecuter
    participant TraderMgr as TraderAdapterMgr
    
    Strategy->>Engine: on_schedule(curDate, curTime)
    Strategy->>Engine: set_position(stdCode, newVol)
    Engine->>Engine: Process signal
    Engine->>Executer: set_position(stdCode, newVol)
    Executer->>Executer: Scale position
    Executer->>TraderMgr: get_adapter(channel)
    Executer->>Executer: Get execution unit
    Executer->>ExeUnit: set_position(stdCode, scaledVol)
```

Sources: [src/WtCore/WtLocalExecuter.cpp:304-508](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp)

## Error Handling and Logging

The execution system includes comprehensive error handling and logging:

1. **Error Handling**:
   - Order placement failures
   - Cancellation failures
   - Connection issues with trading platforms
   - Risk control violations

2. **Logging**:
   - Execution actions
   - Order status changes
   - Position updates
   - Error conditions
   - Risk control events

Logs are written to the configured log directories and can be used for debugging and analysis.

Sources: [src/WtCore/TraderAdapter.cpp:734-788](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.cpp), [src/WtCore/WtLocalExecuter.cpp:249-256](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp)

## Summary

The Execution System in WonderTrader provides a flexible and robust framework for executing trading strategies:

1. **Modular Design**: Separate layers for trading platform connectivity, execution management, and execution strategy
2. **Flexible Execution Strategies**: Different execution strategies to minimize market impact
3. **Risk Management**: Comprehensive risk controls to prevent excessive trading
4. **Position Management**: Detailed tracking of positions and orders
5. **Configurability**: Highly configurable through JSON configuration files

This architecture allows for implementing sophisticated trading strategies while maintaining control over execution quality and risk.

Sources: [src/WtCore/TraderAdapter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.cpp), [src/WtCore/WtLocalExecuter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp), [src/WtExeFact/WtMinImpactExeUnit.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp)

---

