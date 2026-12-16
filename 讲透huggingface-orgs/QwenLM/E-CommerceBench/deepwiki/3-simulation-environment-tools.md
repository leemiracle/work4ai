<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/E-CommerceBench · page 3 Simulation Environment & Tools · fetched 2026-11-18 -->

# Simulation Environment & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/__init__.py](tools/__init__.py)
- [tools/base_ecommerce_tool.py](tools/base_ecommerce_tool.py)
- [tools/ecommerce_env.py](tools/ecommerce_env.py)

</details>



The simulation environment provides a 365-day multi-store merchant simulation managed by `EcommerceEnv` [tools/ecommerce_env.py:59-153]() and operated through 18 discrete asynchronous tools registered in `TOOL_REGISTRY` [tools/base_ecommerce_tool.py:4-4](). This page offers a high-level overview of the simulation mechanics and toolsuites, bridging natural language commands to codebase entities.

Sources: `tools/__init__.py:1-29`, `tools/base_ecommerce_tool.py:1-26`, `tools/ecommerce_env.py:59-153`

---

```mermaid
graph TD
    A["Natural Language Agent Action"] -->|Dispatch| B["tool_manager Module"]
    B -->|Lookup| C["ecommerce_tool_map tools/__init__.py:26-28"]
    C -->|Invoke Class| D["EcommerceBaseTool subclass tools/base_ecommerce_tool.py:18-26"]
    D -->|Mutate State| E["EcommerceEnv instance tools/ecommerce_env.py:59-153"]
    E -->|Update Balance/Inventory| F["StoreState & Warehouse lots tools/ecommerce_env.py:21-58"]
```
*Figure 1: Bridging Natural Language Tool Calls to Code Entities.*

Sources: `tools/__init__.py:26-28`, `tools/base_ecommerce_tool.py:18-26`, `tools/ecommerce_env.py:59-153`

---

## 3.1 EcommerceEnv Core Mechanics

The core simulation state is maintained by the `EcommerceEnv` class [tools/ecommerce_env.py:59-153](). It tracks financial ledgers including `bank_balance`, `platform_wallet`, and escrow settlement batches (`escrow_batches`) [tools/ecommerce_env.py:80-148](). The environment handles daily triggers, rent deductions, FIFO warehouse aging lots (`warehouse_lots`) [tools/ecommerce_env.py:117-119](), and multi-store demand and reputation dynamics (`StoreState`) [tools/ecommerce_env.py:21-58]().

For deep technical details on the state model, cash flow, escrow settlement, and bankruptcy conditions, see [EcommerceEnv Core Mechanics](#3.1).

Sources: `tools/ecommerce_env.py:21-153`

---

## 3.2 Store & Catalog Tools

Store and catalog operations allow agents to establish, configure, and monitor retail storefronts across diverse categories. These tools interact directly with `StoreState` instances [tools/ecommerce_env.py:21-58]() and modify catalog pricing and promotions. The available operations include `OpenStore`, `CloseStore`, `ListProducts`, `SetPrices`, `JoinPromotion`, `CheckStoreStatus`, and `MarketSearch` [tools/__init__.py:3-17]().

For detailed specifications on store setup fees, daily rent, catalog listings, and pricing strategies, see [Store & Catalog Tools](#3.2).

Sources: `tools/__init__.py:3-17`, `tools/ecommerce_env.py:21-58`

---

## 3.3 Inventory, Fulfilment & Finance Tools

Inventory management, warehouse logistics, and financial withdrawals are handled by a dedicated set of tools. Agents publish inventory to stores using `PublishToStore` (mapped to stock actions) [tools/__init__.py:7](), inspect warehouse stocks via `CheckWarehouse` [tools/__init__.py:12](), fulfill customer purchases with `ShipOrders` [tools/__init__.py:19](), process returns via `ReturnToWarehouse` [tools/__init__.py:9]() and `TraceReturnSources` [tools/__init__.py:20](), manage capital with `CheckBalance` [tools/__init__.py:11]() and `Withdraw` [tools/__init__.py:13](), and record strategic notes using `OperateMemory` [tools/__init__.py:16]().

For detailed mechanics on inventory allocation, shipping deadlines, FIFO stock tracking, and financial transfers, see [Inventory, Fulfilment & Finance Tools](#3.3).

Sources: `tools/__init__.py:7-20`

---

## 3.4 Supplier Negotiation Subsystem

The supplier subsystem enables agents to source wholesale inventory through market search, automated supplier discovery (`SupplierSearch`) [tools/__init__.py:18](), and interactive multi-turn negotiations via the `Chatbox` tool [tools/__init__.py:15](). It combines deterministic pricing kernels with LLM-driven NPC dialogues, handling order processing, quantity minimums, and potential supplier scams.

For detailed documentation on the negotiation kernel, dialogue parsers, scam handling, and order generation, see [Supplier Negotiation Subsystem](#3.4).

Sources: `tools/__init__.py:15-18`

---

```mermaid
graph TD
    subgraph "Natural Language & Agent Layer"
        NL1["Search Suppliers"] --> T1["SupplierSearch tools/supplier_search.py"]
        NL2["Negotiate Terms"] --> T2["Chatbox tools/chatbox.py"]
    end
    subgraph "Core Subsystems"
        T1 --> K["kernel_manager"]
        T2 --> K
        K --> OP["OrderProcessor"]
        OP --> ENV["EcommerceEnv tools/ecommerce_env.py"]
    end
```
*Figure 2: Supplier Subsystem Architecture from Natural Language to Execution.*

Sources: `tools/ecommerce_env.py:59-153`, `tools/__init__.py:15-18`

---

