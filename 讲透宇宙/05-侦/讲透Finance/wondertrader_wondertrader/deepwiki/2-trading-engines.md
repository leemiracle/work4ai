<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wondertrader · page 2 Trading Engines · fetched 2026-11-12 -->

# Trading Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/IUftStraCtx.h](src/Includes/IUftStraCtx.h)
- [src/Share/CpuHelper.hpp](src/Share/CpuHelper.hpp)
- [src/WtCore/WtCtaEngine.cpp](src/WtCore/WtCtaEngine.cpp)
- [src/WtCore/WtCtaEngine.h](src/WtCore/WtCtaEngine.h)
- [src/WtCore/WtEngine.cpp](src/WtCore/WtEngine.cpp)
- [src/WtCore/WtEngine.h](src/WtCore/WtEngine.h)
- [src/WtCore/WtHftEngine.cpp](src/WtCore/WtHftEngine.cpp)
- [src/WtCore/WtHftEngine.h](src/WtCore/WtHftEngine.h)
- [src/WtCore/WtSelEngine.cpp](src/WtCore/WtSelEngine.cpp)
- [src/WtCore/WtSelEngine.h](src/WtCore/WtSelEngine.h)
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



The Trading Engines form the core execution layer of the WonderTrader framework. They provide the runtime environment for different types of trading strategies, manage market data flow, handle order execution, and implement risk management. Each engine type is optimized for a specific trading style, from standard trading strategies to ultra-low-latency execution.

For information about strategy development, see [Strategy Development](#3).

## Overview

WonderTrader implements four specialized trading engines, each derived from a common base engine class and optimized for different trading approaches:

```mermaid
classDiagram
    class WtEngine {
        +init()
        +run()
        +on_tick()
        +on_bar()
        +on_session_begin()
        +on_session_end()
        +handle_push_quote()
    }
    
    class WtCtaEngine {
        +addContext()
        +getContext()
        +on_schedule()
        +handle_pos_change()
    }
    
    class WtHftEngine {
        +addContext()
        +getContext()
        +handle_push_order_detail()
        +handle_push_order_queue()
        +handle_push_transaction()
    }
    
    class WtSelEngine {
        +addContext()
        +getContext()
        +on_minute_end()
        +handle_pos_change()
    }
    
    class WtUftEngine {
        +addContext()
        +getContext()
        +notify_params_update()
    }
    
    WtEngine <|-- WtCtaEngine
    WtEngine <|-- WtHftEngine
    WtEngine <|-- WtSelEngine
    WtEngine ..> WtUftEngine
```

Sources: [src/WtCore/WtEngine.h:83-334](), [src/WtCore/WtCtaEngine.h:22-95](), [src/WtCore/WtHftEngine.h:23-85](), [src/WtCore/WtSelEngine.h:43-104](), [src/WtUftCore/WtUftEngine.h:58-158]()

## Engine Types

### Base Engine (WtEngine)

The `WtEngine` serves as the foundation for all trading engines, providing common functionality for:

- Managing market data subscriptions
- Tracking positions and calculating profits
- Processing tick and bar data
- Handling trading sessions
- Implementing risk management
- Persisting trading data

It maintains a portfolio of positions (`_pos_map`), calculates dynamic profits, and provides the infrastructure for derived engines.

Sources: [src/WtCore/WtEngine.cpp:39-1218](), [src/WtCore/WtEngine.h:83-334]()

### CTA Engine (WtCtaEngine)

The CTA (Commodity Trading Advisor) engine is designed for standard trading strategies with a focus on medium to lower frequency trading. Key features include:

- Scheduling-based strategy execution via `on_schedule`
- Position change handling
- Full portfolio management
- Support for multi-threaded strategy execution
- Risk management integration

```mermaid
flowchart TD
    subgraph "WtCtaEngine Flow"
        A["Market Data\n(Ticks/Bars)"] --> B["on_tick/on_bar"]
        B --> C["Context Strategy\nProcessing"]
        C --> D["Position Change\nSignals"]
        D --> E["handle_pos_change()"]
        E --> F["Execution\nManagement"]
        
        G["Schedule\nEvents"] --> H["on_schedule()"]
        H --> C
    end
```

Sources: [src/WtCore/WtCtaEngine.cpp:34-705](), [src/WtCore/WtCtaEngine.h:22-95]()

### HFT Engine (WtHftEngine)

The High-Frequency Trading engine is designed for processing high-volume, low-latency market data including Level 2 order book information. Features include:

- Direct order placement via trader adapters
- Level 2 data processing (order queues, details, transactions)
- Optimized for high-frequency trading operations
- Lower-level market access

```mermaid
flowchart TD
    subgraph "WtHftEngine Flow"
        A["Market Data\n(Ticks/L2 Data)"] --> B["on_tick/on_order_detail\non_order_queue/on_transaction"]
        B --> C["HFT Strategy\nProcessing"]
        C --> D["Direct Order\nPlacement"]
        D --> E["Trading\nAdapter"]
    end
```

Sources: [src/WtCore/WtHftEngine.cpp:32-368](), [src/WtCore/WtHftEngine.h:23-85]()

### SEL Engine (WtSelEngine)

The SEL (Selection) engine is designed for multi-instrument selection strategies. Key features include:

- Time-based task scheduling
- Support for period-based strategy execution (daily, weekly, monthly)
- Trading session templates
- Multi-instrument portfolio management

```mermaid
flowchart TD
    subgraph "WtSelEngine Flow"
        A["Market Data"] --> B["Data\nProcessing"]
        C["Timer\nEvents"] --> D["on_minute_end()"]
        D --> E["Task\nEvaluation"]
        E --> F["Strategy\nExecution"]
        F --> G["Position\nChanges"]
        G --> H["Execution\nManagement"]
    end
```

Sources: [src/WtCore/WtSelEngine.cpp:33-484](), [src/WtCore/WtSelEngine.h:43-104]()

### UFT Engine (WtUftEngine)

The UFT (Ultra-Fast Trading) engine is designed for ultra-low-latency trading strategies with minimal overhead. Key features include:

- Separated from the main `WtCore` to minimize dependencies
- Direct trade execution with minimal layers
- Specialized data structures optimized for speed
- Simplified processing pipeline

```mermaid
flowchart TD
    subgraph "WtUftEngine Flow"
        A["Market Data"] --> B["Ultra-Fast\nProcessing"]
        B --> C["UFT Strategy\nExecution"]
        C --> D["Direct Order\nPlacement"]
        D --> E["Trading\nAdapter"]
    end
```

Sources: [src/WtUftCore/WtUftEngine.cpp:30-330](), [src/WtUftCore/WtUftEngine.h:58-158](), [src/WtUftCore/UftStraContext.cpp:38-838]()

## Engine Lifecycle

All trading engines follow a common lifecycle but with variations specific to their trading style:

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> Running: init() & run()
    
    state Running {
        [*] --> SessionBegin
        SessionBegin --> MarketDataProcessing: on_session_begin()
        MarketDataProcessing --> Scheduling: on_tick()/on_bar()
        Scheduling --> StrategyExecution: on_schedule()/on_minute_end()
        StrategyExecution --> OrderExecution
        OrderExecution --> MarketDataProcessing
        MarketDataProcessing --> SessionEnd: Day End
        SessionEnd --> SessionBegin: Next Day
        SessionEnd --> [*]: Shutdown
    }
    
    Running --> [*]: terminate()
```

The general lifecycle includes:
1. **Initialization**: Loading configuration, connecting data sources and traders
2. **Session Begin**: Start of trading day procedures
3. **Data Processing**: Processing market data updates
4. **Strategy Execution**: Running strategies based on engine type
5. **Order Execution**: Sending orders to market
6. **Session End**: End of day settlement and cleanup

Sources: [src/WtCore/WtEngine.cpp:310-356](), [src/WtCore/WtCtaEngine.cpp:211-238](), [src/WtCore/WtHftEngine.cpp:298-328](), [src/WtCore/WtSelEngine.cpp:44-56](), [src/WtUftCore/WtUftEngine.cpp:307-326]()

## Market Data Flow

The engines process market data through a common pathway with specialized handling based on engine type:

```mermaid
flowchart TD
    A["Parser Adapter"] --> B["handle_push_quote()"]
    B --> C["Data Manager\nStorage"]
    B --> D["on_tick()"]
    
    subgraph "Engine Processing"
        D --> E1["Strategy Context\n(via _tick_sub_map)"]
        D --> E2["Price Updates"]
        D --> E3["Signal Triggering"]
        D --> E4["Position Updates"]
    end
    
    E1 --> F["Strategy Callbacks"]
    E2 & E3 & E4 --> G["Position & Fund\nUpdates"]
```

Each engine type has specialized data processing:
- **CTA Engine**: Tick and bar data with optional data adjustments
- **HFT Engine**: Tick, order detail, order queue, and transaction data
- **SEL Engine**: Primarily operates on scheduled intervals with market data for reference
- **UFT Engine**: Streamlined tick processing for ultra-low latency

Sources: [src/WtCore/WtEngine.cpp:117-175](), [src/WtCore/WtCtaEngine.cpp:415-656](), [src/WtCore/WtHftEngine.cpp:109-215](), [src/WtCore/WtSelEngine.cpp:90-206](), [src/WtUftCore/WtUftEngine.cpp:214-305]()

## Strategy Context Management

Each engine type manages specialized strategy contexts:

| Engine Type | Context Type | Key Features |
|-------------|--------------|--------------|
| CTA Engine | `CtaContextPtr` | Standard trading API, position tracking, scheduling |
| HFT Engine | `HftContextPtr` | Low-latency market data access, direct order control |
| SEL Engine | `SelContextPtr` | Multi-instrument selection, time-based scheduling |
| UFT Engine | `UftContextPtr` | Ultra-fast execution, specialized memory management |

The context provides the API that strategies use to interact with the engine. Each engine maintains a map of contexts (`_ctx_map`) and routes market data and events to the appropriate contexts.

Sources: [src/WtCore/WtCtaEngine.cpp:125-138](), [src/WtCore/WtHftEngine.cpp:340-353](), [src/WtCore/WtSelEngine.cpp:373-408](), [src/WtUftCore/UftStraContext.cpp:38-92]()

## Engine Implementation Differences

### Data Structures

- **CTA Engine**: Comprehensive position management with detailed profit tracking
- **HFT Engine**: Order-focused structures for rapid order placement and tracking
- **SEL Engine**: Task scheduling structures (`TaskInfo`) for time-based execution
- **UFT Engine**: Memory-mapped position and trade structures for ultra-low latency

### Performance Optimizations

- **CTA Engine**: Optional thread pool for parallel strategy execution
- **HFT Engine**: Streamlined data flow for low latency
- **SEL Engine**: Efficient task scheduling system
- **UFT Engine**: Custom memory management and minimized code paths

Sources: [src/WtCore/WtCtaEngine.cpp:247-268](), [src/WtUftCore/UftStraContext.h:229-309](), [src/WtLatencyUFT/UftLatencyTool.cpp:166-214]()

## Integration with Other Systems

The trading engines integrate with several other WonderTrader components:

```mermaid
flowchart TD
    subgraph "Trading Engines"
        TE1["WtCtaEngine"]
        TE2["WtHftEngine"]
        TE3["WtSelEngine"]
        TE4["WtUftEngine"]
    end
    
    subgraph "Data Management"
        DM1["WtDtMgr"]
        DM2["BaseDtMgr"]
        DM3["WtUftDtMgr"]
    end
    
    subgraph "Execution"
        EM1["TraderAdapter"]
        EM2["WtExecMgr"]
    end
    
    subgraph "Risk Management"
        RM["WtRiskMonitor"]
    end
    
    TE1 & TE2 & TE3 --> DM1
    TE4 --> DM3
    TE1 & TE2 & TE3 & TE4 --> DM2
    
    TE1 & TE3 --> EM2
    TE2 & TE4 --> EM1
    
    TE1 & TE2 & TE3 --> RM
```

Key integration points:
- **Data Managers**: For market data access and storage
- **Execution Systems**: For order routing and management
- **Risk Management**: For position and order risk control
- **Base Data**: For contract and session information

Sources: [src/WtCore/WtEngine.cpp:281-311](), [src/WtCore/WtCtaEngine.cpp:108-123](), [src/WtUftCore/WtUftEngine.cpp:182-190]()

## Summary

The trading engines in WonderTrader provide specialized environments for different trading strategies and requirements:

1. **WtCtaEngine**: For standard trading strategies with a focus on schedule-based execution
2. **WtHftEngine**: For high-frequency strategies requiring low latency and Level 2 data
3. **WtSelEngine**: For selection-based strategies operating across multiple instruments
4. **WtUftEngine**: For ultra-low-latency strategies with minimal overhead

Each engine follows a common architecture with specialized optimizations for its intended use case, providing a flexible framework for a wide range of trading strategies.

---

