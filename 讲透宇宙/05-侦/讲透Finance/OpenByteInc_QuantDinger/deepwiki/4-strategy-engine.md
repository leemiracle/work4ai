<!-- source: DeepWiki mcp.deepwiki.com · repo OpenByteInc/QuantDinger · page 4 Strategy Engine · fetched 2026-11-12 -->

# Strategy Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/routes/strategy.py](backend_api_python/app/routes/strategy.py)
- [backend_api_python/app/services/ai_generation_contracts.py](backend_api_python/app/services/ai_generation_contracts.py)
- [backend_api_python/app/services/llm.py](backend_api_python/app/services/llm.py)
- [backend_api_python/app/services/pending_order_worker.py](backend_api_python/app/services/pending_order_worker.py)
- [backend_api_python/app/services/strategy_v2/contract.py](backend_api_python/app/services/strategy_v2/contract.py)
- [backend_api_python/app/services/trading_executor.py](backend_api_python/app/services/trading_executor.py)
- [backend_api_python/tests/test_ai_generation_prompt_contracts.py](backend_api_python/tests/test_ai_generation_prompt_contracts.py)
- [backend_api_python/tests/test_llm_litellm_provider.py](backend_api_python/tests/test_llm_litellm_provider.py)
- [backend_api_python/tests/test_strategy_v2_contract.py](backend_api_python/tests/test_strategy_v2_contract.py)
- [docs/trading/STRATEGY_DEV_GUIDE.md](docs/trading/STRATEGY_DEV_GUIDE.md)
- [docs/trading/STRATEGY_DEV_GUIDE_CN.md](docs/trading/STRATEGY_DEV_GUIDE_CN.md)

</details>



The Strategy Engine is the core execution subsystem of QuantDinger, responsible for the full lifecycle of a quantitative strategy. It bridges the gap between Python-authored code and live exchange execution through a unified contract called **Strategy API V2**. The engine handles code compilation into a static manifest, manages a multi-threaded runtime for live execution, and orchestrates an asynchronous order pipeline with integrated risk controls.

## Strategy Lifecycle Overview

The following diagram illustrates the transition from a user-authored Python script to a running live session.

### From Code to Execution
```mermaid
graph TD
    subgraph "Natural Language & Authoring"
        User["User/AI Agent"] -- "Writes Python" --> Source["Strategy Source Code"]
    end

    subgraph "Code Entity Space: Compilation"
        Source -- "compile_strategy_v2()" --> Compiled["CompiledStrategyV2"]
        Compiled -- "Extracts" --> Manifest["StrategyManifest"]
        Manifest -- "Validates" --> AST["AST Validation"]
    end

    subgraph "Code Entity Space: Runtime"
        Manifest -- "start_strategy()" --> Executor["TradingExecutor"]
        Executor -- "Spawns" --> Thread["Strategy Thread"]
        Thread -- "Instantiates" --> Session["StrategyV2LiveSession"]
    end

    subgraph "Execution & Orders"
        Session -- "OrderIntent" --> Pipeline["Pending Order Pipeline"]
        Pipeline -- "place_order()" --> Broker["Exchange/Broker Adapter"]
    end
```
**Sources:** [backend_api_python/app/services/strategy_v2/contract.py:176-216](), [backend_api_python/app/services/trading_executor.py:62-94]()

---

## 4.1 Strategy API V2 Contract and Compilation
Every strategy in QuantDinger must adhere to the **Strategy API V2** contract. This contract ensures that the same source code can be used for both backtesting and live trading without modification.

*   **Contract Structure**: Requires an `initialize(context)` function and at least one handler like `handle_data(context, data)` or a scheduled callback.
*   **Compilation Pipeline**: The `compile_strategy_v2` function performs static analysis using Python's `ast` module to prevent unsafe operations (e.g., file I/O, network access) and validates API call signatures.
*   **Manifest Discovery**: During a "dry run" of `initialize`, the engine populates a `StrategyManifest` which records the required universe, data frequency, and metadata.

For details, see [Strategy API V2 Contract and Compilation](#4.1).

**Sources:** [backend_api_python/app/services/strategy_v2/contract.py:35-41](), [backend_api_python/app/services/strategy_v2/contract.py:176-186](), [backend_api_python/app/services/ai_generation_contracts.py:3-69]()

---

## 4.2 Strategy Runtime and Execution Loop
The `TradingExecutor` is the supervisor for all active live strategies. It manages a pool of worker threads, each running a `StrategyV2LiveSession`.

*   **Preflight Checks**: Before starting, the engine verifies account balances, exchange connectivity, and checks for conflicting strategies on the same instrument.
*   **The Polling Loop**: The runtime operates on a heartbeat. In each cycle, it performs:
    1.  **Position Sync**: Aligning internal state with the exchange.
    2.  **Protection Evaluation**: Checking Stop-Loss, Take-Profit, and Trailing Stops.
    3.  **Signal Generation**: Executing the user's `handle_data` or scheduled tasks.
    4.  **Intent Dispatch**: Converting strategy signals into `OrderIntent` objects.

For details, see [Strategy Runtime and Execution Loop](#4.2).

**Sources:** [backend_api_python/app/services/trading_executor.py:51-61](), [backend_api_python/app/services/trading_executor.py:96-167](), [backend_api_python/app/services/trading_executor.py:194-250]()

---

## 4.3 Pending Order Pipeline and Fill Reconciliation
QuantDinger uses an asynchronous, durable order pipeline to ensure execution reliability even during network instability.

*   **Pending Orders**: Strategy intents are persisted in the `pending_orders` table.
*   **Worker Model**: The `PendingOrderWorker` polls this table, claims orders, and dispatches them using specific execution algorithms (e.g., `MarketOrderExecutor`, `LimitThenMarketExecutor`).
*   **Reconciliation**: The system monitors order status and performs "fill recovery" to handle partial fills and calculate precise fees and cost basis.

For details, see [Pending Order Pipeline and Fill Reconciliation](#4.3).

**Sources:** [backend_api_python/app/services/pending_order_worker.py:1-7](), [backend_api_python/app/services/pending_order_worker.py:38-42](), [backend_api_python/app/services/pending_order_worker.py:169-185]()

---

## 4.4 Risk Controls and Protection System
The engine implements a multi-layer risk architecture to protect capital at both the strategy and account levels.

*   **Server-Side Protections**: Implements Stop-Loss (SL), Take-Profit (TP), and Trailing Stops that are monitored by the `TradingExecutor` even if the exchange doesn't support native bracket orders.
*   **Direction Guards**: Prevents "flipping" positions or opening opposite-side trades in one-way margin accounts.
*   **Reduce-Only Semantics**: Ensures that exit orders can only decrease a position size, never accidentally open a new one.

For details, see [Risk Controls and Protection System](#4.4).

**Sources:** [backend_api_python/app/services/trading_executor.py:105-123](), [backend_api_python/app/services/pending_order_worker.py:139-155](), [backend_api_python/app/services/pending_order_worker.py:46-46]()

---

## 4.5 Grid and DCA Bot Runtimes
In addition to general-purpose CTA strategies, the engine provides specialized runtimes for high-frequency or structured trading.

*   **Grid Engine**: Managed by `GridRestingRunner`, it handles thousands of resting limit orders across multiple "cells" and manages the ledger reconciliation as they are filled.
*   **DCA Logic**: Optimized for Dollar-Cost Averaging with specific logic for base orders, safety orders, and volume multipliers.

For details, see [Grid and DCA Bot Runtimes](#4.5).

**Sources:** [backend_api_python/app/services/trading_executor.py:126-135](), [backend_api_python/app/services/pending_order_worker.py:77-77]()

---

### System Entity Mapping
The following diagram maps high-level engine concepts to their specific implementations in the codebase.

```mermaid
classDiagram
    class StrategyAPI {
        <<Contract>>
        initialize(context)
        handle_data(context, data)
        compile_strategy_v2()
    }
    class Runtime {
        <<Process>>
        TradingExecutor
        StrategyV2LiveSession
        RuntimeStateStore
    }
    class OrderPipeline {
        <<Worker>>
        PendingOrderWorker
        MarketOrderExecutor
        LimitThenMarketExecutor
    }
    class Persistence {
        <<Database>>
        qd_strategies_trading
        pending_orders
        qd_strategy_runtime_leases
    }

    StrategyAPI ..> Runtime : Compiles for
    Runtime ..> OrderPipeline : Dispatches to
    OrderPipeline ..> Persistence : Reads/Writes
    Runtime ..> Persistence : Leases/Heartbeats
```
**Sources:** [backend_api_python/app/services/strategy_v2/contract.py:1-32](), [backend_api_python/app/services/trading_executor.py:51-58](), [backend_api_python/app/services/pending_order_worker.py:169-172]()

---

