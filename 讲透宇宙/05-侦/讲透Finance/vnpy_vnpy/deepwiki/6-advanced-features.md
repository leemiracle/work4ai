<!-- source: DeepWiki mcp.deepwiki.com · repo vnpy/vnpy · page 6 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vnpy/event/engine.py](vnpy/event/engine.py)
- [vnpy/rpc/client.py](vnpy/rpc/client.py)
- [vnpy/rpc/common.py](vnpy/rpc/common.py)
- [vnpy/rpc/server.py](vnpy/rpc/server.py)
- [vnpy/trader/app.py](vnpy/trader/app.py)
- [vnpy/trader/converter.py](vnpy/trader/converter.py)

</details>



This document covers advanced functionality designed for production trading systems. These features address real-world requirements encountered when deploying VeighNa in professional environments: handling complex exchange position rules, distributed system architecture, automated process management, persistent data storage, risk controls, and commercial enhancements.

**Scope**: This page provides a high-level overview of VeighNa's advanced features. For detailed implementation guides, refer to the child pages:
- [Order Management and Position Conversion](#6.1) — Detail `OffsetConverter`, `PositionHolding`, and exchange-specific offset handling (SHFE/INE today/yesterday rules).
- [RPC Service and Distributed Deployment](#6.2) — Explain `RpcServer`, `RpcClient` over ZeroMQ, client-server examples, and distributed architecture patterns.
- [Data Management and Storage](#6.3) — Document `BaseDatabase`/`BaseDatafeed` adapters, settings-driven driver loading, DataRecorder and DataManager apps.
- [Risk Management System](#6.4) — Explain pre-trade risk checks, flow control, position limits, and `RiskManager` app configuration.
- [VeighNa Fusion — Packaged Trading Terminal](#6.5) — Document VeighNa Fusion, the packaged brokerage terminal: install/login, CTP connectivity, AI agent (智策) workflow, and its strategy/backtester modules.
- [VeighNa Elite Edition](#6.6) — Overview of the commercial Elite edition documentation: elite trader terminal, elite strategy modules (CTA, portfolio, spread, option, risk), extensions, and how they differ from community edition.

---

## Overview of Advanced Features

VeighNa's advanced features extend the core trading platform with production-grade capabilities across execution, distribution, data persistence, and risk mitigation:

| Feature | Purpose | Key Components | Use Case |
|---------|---------|----------------|----------|
| **Position Conversion** | Handle exchange-specific position rules | `OffsetConverter`, `PositionHolding` [vnpy/trader/converter.py:22-312]() | Chinese futures markets with `CLOSETODAY`/`CLOSEYESTERDAY` requirements |
| **RPC Service** | Distributed system architecture | `RpcClient`, `RpcServer` [vnpy/rpc/client.py:30](), [vnpy/rpc/server.py:16]() | Separate trading engine from client applications over ZeroMQ |
| **Data Infrastructure** | Persistent storage and historical data | `BaseDatabase`, `BaseDatafeed` | Multi-database support, vendor data integration |
| **Risk Management** | Pre-trade safety checks | `RiskManagerApp` | Order flow control and position limit enforcement |

Sources: [vnpy/trader/converter.py:22-312](), [vnpy/rpc/client.py:30-188](), [vnpy/rpc/server.py:16-158]()

---

## Advanced Features System Architecture

```mermaid
graph TB
    subgraph "Core Trading System"
        ME["MainEngine"]
        EE["EventEngine"]
        OMS["OmsEngine"]
    end
    
    subgraph "Order Management Layer"
        OC["OffsetConverter<br/>(vnpy/trader/converter.py)"]
        PH["PositionHolding<br/>(vnpy/trader/converter.py)"]
        OC --> PH
    end
    
    subgraph "Distributed Communication"
        RS["RpcServer<br/>(vnpy/rpc/server.py)"]
        RC["RpcClient<br/>(vnpy/rpc/client.py)"]
    end
    
    subgraph "Data & Risk Infrastructure"
        DB["BaseDatabase"]
        RM["RiskManagerApp"]
    end
    
    ME --> OC
    OMS --> OC
    ME --> RS
    RS -.->|"ZeroMQ REQ/REP & PUB/SUB"| RC
    
    ME --> DB
    ME --> RM
```

**Advanced Features System Integration**

This diagram illustrates how VeighNa's advanced features integrate with the core trading infrastructure. The `OffsetConverter` manages position states via `PositionHolding` [vnpy/trader/converter.py:22-188](), while `RpcServer` and `RpcClient` facilitate remote procedure calls and event broadcasting over ZeroMQ [vnpy/rpc/server.py:51-140](), [vnpy/rpc/client.py:95-163]().

Sources: [vnpy/trader/converter.py:22-188](), [vnpy/rpc/server.py:51-140](), [vnpy/rpc/client.py:95-163]()

---

## 6.1. Order Management and Position Conversion

Chinese futures exchanges (particularly SHFE and INE) enforce strict position management rules distinguishing between today's positions (`long_td`/`short_td`) and yesterday's positions (`long_yd`/`short_yd`) [vnpy/trader/converter.py:36-63](). When closing positions, orders must explicitly target the correct offset (`Offset.CLOSETODAY` or `Offset.CLOSEYESTERDAY`).

```mermaid
classDiagram
    class PositionHolding {
        +str vt_symbol
        +float long_pos
        +float long_yd
        +float long_td
        +float long_pos_frozen
        +float long_yd_frozen
        +float long_td_frozen
        +update_position(position: PositionData)
        +update_order(order: OrderData)
        +update_trade(trade: TradeData)
        +calculate_frozen()
    }
    
    class OffsetConverter {
        +dict holdings
        +update_position(position: PositionData)
        +update_trade(trade: TradeData)
        +convert_order_request(req: OrderRequest)
    }
    
    OffsetConverter "1" --> "*" PositionHolding : "manages"
```

**Position Conversion Class Structure**

The `OffsetConverter` maintains a collection of `PositionHolding` instances [vnpy/trader/converter.py:22-188](), tracking active orders, position snapshots, and fills to automatically resolve and convert generic close requests into exchange-compliant offset instructions.

For details, see [Order Management and Position Conversion](#6.1).

Sources: [vnpy/trader/converter.py:22-188]()

---

## 6.2. RPC Service and Distributed Deployment

VeighNa's RPC subsystem utilizes ZeroMQ to decouple execution engines from user interfaces or remote risk monitoring systems. `RpcServer` [vnpy/rpc/server.py:16-158]() binds to REQ/REP and PUB/SUB sockets to handle synchronous remote method execution and asynchronous event distribution, while `RpcClient` [vnpy/rpc/client.py:30-188]() connects remotely to invoke services and receive heartbeat-monitored broadcasts [vnpy/rpc/client.py:142-163]().

For details, see [RPC Service and Distributed Deployment](#6.2).

Sources: [vnpy/rpc/client.py:30-188](), [vnpy/rpc/server.py:16-158]()

---

## 6.3. Data Management and Storage

VeighNa provides unified database adapters (`BaseDatabase`) and market datafeed adapters (`BaseDatafeed`) loaded dynamically via configuration settings. Applications such as `DataRecorder` and `DataManager` build upon these adapters to capture tick/bar streams and manage historical time-series storage across SQLite, MySQL, PostgreSQL, and TDengine backends.

For details, see [Data Management and Storage](#6.3).

Sources: [vnpy/trader/app.py:14-25]()

---

## 6.4. Risk Management System

The `RiskManagerApp` hooks directly into the order routing pipeline to enforce pre-trade risk controls. It monitors order submission frequencies, total active order counts, single-order volume caps, and cumulative net position limits per contract to prevent fat-finger errors or runaway algorithmic loops.

For details, see [Risk Management System](#6.4).

Sources: [vnpy/trader/app.py:14-25]()

---

## 6.5. VeighNa Fusion — Packaged Trading Terminal

VeighNa Fusion is a specialized packaged desktop terminal tailored for Chinese futures brokerage clients. It integrates native CTP connectivity, streamlined account login workflows, an integrated AI quantitative strategy agent (智策), and pre-configured strategy and backtester modules into a single installer.

For details, see [VeighNa Fusion — Packaged Trading Terminal](#6.5).

Sources: [vnpy/trader/app.py:14-25]()

---

## 6.6. VeighNa Elite Edition

VeighNa Elite Edition is the commercial tier providing advanced enterprise capabilities. It includes professional trading desk layouts, specialized Elite strategy engines (CTA, portfolio, spread, option, and advanced risk modules), extended execution widgets (such as order ladders), and notification integrations (Feishu and DingTalk) distinct from the community distribution.

For details, see [VeighNa Elite Edition](#6.6).

Sources: [vnpy/trader/app.py:14-25]()

---

