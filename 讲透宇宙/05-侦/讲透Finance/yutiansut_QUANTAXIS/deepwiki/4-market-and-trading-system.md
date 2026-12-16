<!-- source: DeepWiki mcp.deepwiki.com · repo yutiansut/QUANTAXIS · page 4 Market and Trading System · fetched 2026-11-12 -->

# Market and Trading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAAnalysis/QAAnalysis_block.py](QUANTAXIS/QAAnalysis/QAAnalysis_block.py)
- [QUANTAXIS/QAEngine/QAEvent.py](QUANTAXIS/QAEngine/QAEvent.py)
- [QUANTAXIS/QAEngine/QATask.py](QUANTAXIS/QAEngine/QATask.py)
- [QUANTAXIS/QAEngine/QAThreadEngine.py](QUANTAXIS/QAEngine/QAThreadEngine.py)
- [QUANTAXIS/QAEngine/__init__.py](QUANTAXIS/QAEngine/__init__.py)
- [QUANTAXIS/QAFetch/Fetcher.py](QUANTAXIS/QAFetch/Fetcher.py)
- [QUANTAXIS/QAMarket/QAOrder.py](QUANTAXIS/QAMarket/QAOrder.py)
- [QUANTAXIS/QAMarket/__init__.py](QUANTAXIS/QAMarket/__init__.py)
- [QUANTAXIS/QAPubSub/__init__.py](QUANTAXIS/QAPubSub/__init__.py)
- [QUANTAXIS/QAPubSub/base.py](QUANTAXIS/QAPubSub/base.py)
- [QUANTAXIS/QAPubSub/consumer.py](QUANTAXIS/QAPubSub/consumer.py)
- [QUANTAXIS/QAPubSub/debugtoool.py](QUANTAXIS/QAPubSub/debugtoool.py)
- [QUANTAXIS/QAPubSub/declaters.py](QUANTAXIS/QAPubSub/declaters.py)
- [QUANTAXIS/QAPubSub/producer.py](QUANTAXIS/QAPubSub/producer.py)
- [QUANTAXIS/QAPubSub/setting.py](QUANTAXIS/QAPubSub/setting.py)
- [QUANTAXIS/QAUtil/QAParameter.py](QUANTAXIS/QAUtil/QAParameter.py)
- [scripts/test_backward_compatibility.py](scripts/test_backward_compatibility.py)

</details>



The Market and Trading System is the core component in QUANTAXIS that handles order management, broker integration, and market simulation. This system facilitates the execution of trading operations and maintains the state of orders throughout their lifecycle. For information about performance analysis of trades, see [Analysis and Backtesting](#6).

## System Overview

The Market and Trading System consists of several key components that work together to enable trading operations:

```mermaid
flowchart TD
    subgraph "Order Management"
        QA_Order["QA_Order"]
        QA_OrderQueue["QA_OrderQueue"]
    end
    
    subgraph "Market System"
        QA_Market["QA_Market"]
        QA_Broker["QA_Broker"]
        QA_Dealer["QA_Dealer"]
    end
    
    subgraph "Engine System"
        QA_Engine["QA_Engine"]
        QA_Thread["QA_Thread"]
        QA_Task["QA_Task"]
        QA_Event["QA_Event"]
    end
    
    subgraph "Persistence Layer"
        QA_SU_save_order["QA_SU_save_order"]
        QA_SU_save_deal["QA_SU_save_deal"]
        QA_SU_save_order_queue["QA_SU_save_order_queue"]
        MongoDB["MongoDB"]
    end
    
    QA_Order -- "Managed by" --> QA_OrderQueue
    QA_OrderQueue -- "Sent to" --> QA_Market
    QA_Market -- "Routes to" --> QA_Broker
    QA_Broker -- "Matches with" --> QA_Dealer
    
    QA_Market -- "Uses" --> QA_Engine
    QA_Engine -- "Manages" --> QA_Thread
    QA_Thread -- "Processes" --> QA_Task
    QA_Task -- "Contains" --> QA_Event
    
    QA_OrderQueue -- "Persisted via" --> QA_SU_save_order_queue
    QA_Order -- "Persisted via" --> QA_SU_save_order
    QA_Dealer -- "Generates deals persisted via" --> QA_SU_save_deal
    
    QA_SU_save_order -- "Saves to" --> MongoDB
    QA_SU_save_deal -- "Saves to" --> MongoDB
    QA_SU_save_order_queue -- "Saves to" --> MongoDB
```

Sources: 
- [QUANTAXIS/QAMarket/QAOrder.py:68-147]()
- [QUANTAXIS/QAMarket/QAOrder.py:180-210]()
- [QUANTAXIS/QAEngine/QAThreadEngine.py:131-218]()
- [QUANTAXIS/QAMarket/__init__.py:127-153]()

## Order Management

The order management component is responsible for defining and tracking orders throughout their lifecycle. It utilizes the QIFI protocol standards to ensure compatibility across different execution environments.

### QA_Order Class

The `QA_Order` class is the fundamental building block of the trading system, representing a trade instruction. Each order is initialized with parameters like price, amount, and market type, and it maintains its own internal state machine.

```mermaid
classDiagram
    class QA_Order {
        +price: float
        +date: str
        +datetime: str
        +sending_time: str
        +trade_time: list
        +amount: float
        +trade_amount: float
        +cancel_amount: float
        +towards: int
        +code: str
        +user_cookie: str
        +account_cookie: str
        +order_id: str
        +status: str
        +direction: str
        +offset: str
        +market_preset: dict
    }
```

Sources:
- [QUANTAXIS/QAMarket/QAOrder.py:68-147]()
- [QUANTAXIS/QAMarket/QAOrder.py:149-215]()

An order can have various properties defining its behavior, many of which are standardized in `QAParameter.py`:

| Property | Description | Code Reference |
|----------|-------------|----------------|
| `price` | The price at which the order is placed | [QUANTAXIS/QAMarket/QAOrder.py:149-149]() |
| `amount` | The quantity of the asset to be traded | [QUANTAXIS/QAMarket/QAOrder.py:167-167]() |
| `towards` | The direction of the order (buy/sell/open/close) | [QUANTAXIS/QAUtil/QAParameter.py:31-54]() |
| `order_model` | The execution model (LIMIT, MARKET, etc.) | [QUANTAXIS/QAUtil/QAParameter.py:102-121]() |
| `status` | Current status of the order | [QUANTAXIS/QAUtil/QAParameter.py:124-158]() |
| `market_type` | Market category (STOCK_CN, FUTURE_CN, etc.) | [QUANTAXIS/QAUtil/QAParameter.py:219-247]() |

### Order States and Lifecycle

Orders transition through various states, from creation to settlement. For a detailed breakdown of the lifecycle and logic, see [Order System](#4.1).

```mermaid
stateDiagram-v2
    [*] --> NEW: NEW
    NEW --> QUEUED: QUEUED
    QUEUED --> SUCCESS_PART: SUCCESS_PART
    QUEUED --> SUCCESS_ALL: SUCCESS_ALL
    QUEUED --> CANCEL_ALL: CANCEL_ALL
    SUCCESS_PART --> CANCEL_PART: CANCEL_PART
    SUCCESS_PART --> SUCCESS_ALL: SUCCESS_ALL
    SUCCESS_ALL --> SETTLED: SETTLED
    CANCEL_ALL --> SETTLED: SETTLED
    CANCEL_PART --> SETTLED: SETTLED
    NEW --> FAILED: FAILED
    FAILED --> [*]
    SETTLED --> [*]
```

Sources:
- [QUANTAXIS/QAMarket/QAOrder.py:139-147]()
- [QUANTAXIS/QAUtil/QAParameter.py:124-158]()

## Asynchronous Execution Engine

The Market and Trading System is powered by a thread-based engine (`QAEngine`) that enables asynchronous task distribution and execution.

### Threading Architecture

The engine architecture allows for specialized kernels (threads) to handle different aspects of the trading system (e.g., a dedicated thread for order matching, another for market data).

```mermaid
classDiagram
    class QA_Thread {
        +queue: Queue
        +run()
        +put(task)
        +stop()
    }
    
    class QA_Engine {
        +kernels_dict: dict
        +create_kernel(name)
        +run_job(task)
    }
    
    class QA_Task {
        +worker: QA_Worker
        +event: QA_Event
        +do()
    }
    
    class QA_Worker {
        <<interface>>
        +run(event)
    }
    
    QA_Engine --|> QA_Thread
    QA_Engine "1" *-- "n" QA_Thread : manages
    QA_Thread "1" o-- "n" QA_Task : queue
    QA_Task --> QA_Worker : executes
```

Sources:
- [QUANTAXIS/QAEngine/QAThreadEngine.py:36-129]()
- [QUANTAXIS/QAEngine/QAThreadEngine.py:131-185]()
- [QUANTAXIS/QAEngine/QAEvent.py:31-52]()
- [QUANTAXIS/QAEngine/QATask.py:28-50]()

For a deep dive into the task scheduling and real-time messaging via RabbitMQ, see [Thread Engine](#4.2).

## Strategy and Web Interface

Trading logic is encapsulated within strategy base classes, while a web server provides external access to the Order Management System (OMS).

*   **Strategy Framework**: Provides base classes like `QAStrategyCtaBase` for implementing trading logic that interacts with the `QA_Account` and `QA_Market`.
*   **Web Server**: A Tornado-based server (`QAWebServer`) that handles QIFI protocol requests, command execution, and real-time monitoring.

For implementation details on strategies and the web interface, see [Strategy Framework and Web Server](#4.3).

## Market Data Integration

The trading system relies on the `QA_Fetcher` gateway to retrieve market data for order validation and backtesting. It supports a hybrid `DATASOURCE.AUTO` mode that prioritizes local MongoDB data and falls back to online sources like TDX.

Sources:
- [QUANTAXIS/QAFetch/Fetcher.py:61-96]()
- [QUANTAXIS/QAFetch/Fetcher.py:125-174]()

## Real-time Messaging (Pub/Sub)

QUANTAXIS uses a RabbitMQ-based Pub/Sub system to broadcast order updates and market events across distributed components. The `base_ps` class provides the foundation for producers and consumers to communicate using the `QAPubSub` infrastructure.

Sources:
- [QUANTAXIS/QAPubSub/base.py:14-53]()
- [QUANTAXIS/QAPubSub/setting.py:3-6]()

---

