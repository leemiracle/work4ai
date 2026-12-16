<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akquant · page 5 Order Management · fetched 2026-11-12 -->

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model/order.rs](src/model/order.rs)
- [src/order_manager.rs](src/order_manager.rs)

</details>



This page provides a high-level overview of the order management subsystem in AKQuant, which handles the complete lifecycle of trading orders from strategy submission to matching, state transitions, and trade generation. 

For deep technical details, refer to the child pages:
- **Order Types and Lifecycle**: Document Order data model, order types (`Market`, `Limit`, `Stop`, `StopTrail`, `StopTrailLimit`), status state machine, and `OrderManager` bookkeeping [Order Types and Lifecycle](#5.1).
- **Execution Models**: Explain `FillMode` and `ExecutionMode` options (`NextOpen`, `CurrentClose`, `NextClose`, `NextAverage`, `NextHighLowMid`) and `FillPolicy` configuration implications [Execution Models](#5.2).
- **Trade Execution**: Detail `SimulatedExecutionClient`, matcher, stock/futures execution paths, validation, slippage, volume limits, and `Trade` record generation [Trade Execution](#5.3).

---

## Big Picture: Order Flow Architecture

The order management architecture bridges strategy logic with market execution. When a strategy invokes a trading command (such as `buy()` or `sell()`), an `Order` is generated, validated, and registered into the Rust core via `OrderManager` [src/order_manager.rs:23-46](). The execution engine then processes active orders against incoming market data feeds based on configured fill models.

**Diagram: System Order Flow Architecture**

```mermaid
graph TD
    Strategy["Strategy (Python/Rust)"] -->|"Submits order"| OrderManager["OrderManager (src/order_manager.rs)"]
    OrderManager -->|"Validates parameters & state"| RiskManager["RiskManager (src/risk.rs)"]
    RiskManager -->|"Accepted"| ActiveOrders["Active Orders Queue"]
    ActiveOrders -->|"Matched by Market Data"| ExecClient["SimulatedExecutionClient"]
    ExecClient -->|"Generates fills"| TradeTracker["TradeTracker / Portfolio"]
```

Sources: [src/order_manager.rs:23-46](), [src/model/order.rs:126-208]()

---

## 5.1. Order Types and Lifecycle

AKQuant supports a rich set of order types, ranging from standard market and limit orders to advanced conditional triggers like trailing stops, OCO (One-Cancels-the-Other) groups, and bracket orders. The `OrderManager` tracks active versus historical orders, manages status updates, and handles complex contingent order activations.

For comprehensive documentation on the `Order` data model, available order types, the status state machine, and `OrderManager` bookkeeping, see [Order Types and Lifecycle](#5.1).

Sources: [src/model/order.rs:126-208](), [src/order_manager.rs:20-56]()

---

## 5.2. Execution Models

To accurately simulate backtest realism, AKQuant separates order timing from execution pricing through configurable `FillMode` and `ExecutionMode` enumerations. Policies govern whether orders fill at the next bar's open, current close, or via intra-bar high/low/mid calculations.

For details on execution mode configuration, fill policies, and their impact on simulation timing, see [Execution Models](#5.2).

Sources: [src/model/order.rs:182](), [src/order_manager.rs:1-15]()

---

## 5.3. Trade Execution

The trade execution layer handles simulated and live matching semantics. It performs validation checks, calculates slippage and commissions, enforces volume limits (such as percentage-of-volume caps), and converts fills into `Trade` records processed by the `TradeTracker`.

For full details on the `SimulatedExecutionClient`, stock versus futures execution paths, and trade record generation, see [Trade Execution](#5.3).

Sources: [src/analysis/tracker.rs:22-40](), [src/order_manager.rs:28-31]()

---

