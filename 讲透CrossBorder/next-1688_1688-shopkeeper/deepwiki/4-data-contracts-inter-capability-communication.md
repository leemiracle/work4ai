<!-- source: DeepWiki mcp.deepwiki.com · repo next-1688/1688-shopkeeper · page 4 Data Contracts & Inter-Capability Communication · fetched 2026-11-17 -->

# Data Contracts & Inter-Capability Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/common/data-contracts.md](references/common/data-contracts.md)
- [scripts/_const.py](scripts/_const.py)

</details>



This page documents the formal protocols and data exchange mechanisms between the different capabilities of the `1688-shopkeeper` system. It defines the core identifiers, the filesystem-based persistence layer, and the dependency graph that governs how capabilities interact to complete e-commerce workflows.

## Overview of Data Flow

The system operates on a "decoupled-but-linked" architecture. While each capability (e.g., `search`, `publish`, `shops`) is an independent command, they share state through a standardized set of identifiers and local JSON snapshots stored in the workspace directory.

For details on how errors are communicated across these boundaries, see [Error Handling Reference](#4.1).

## Core Data Identifiers

Capabilities exchange data using three primary identifiers. These keys are the "glue" that allows an AI agent to chain multiple CLI calls into a coherent business process.

| Identifier | Producer | Consumer | Format | Description |
| :--- | :--- | :--- | :--- | :--- |
| `data_id` | `search` | `publish` | `YYYYMMDD_HHMMSS_mmm` | A timestamped ID representing a specific search result snapshot. |
| `product_id` | `search` | `publish` | Numeric String | The canonical 1688 Item ID found in `data.products[].id`. |
| `shop_code` | `shops` | `publish` | Numeric String | The unique identifier for a downstream store found in `data.shops[].code`. |

**Sources:**
- [references/common/data-contracts.md:5-12]()

## Capability Dependency Graph

The following diagram illustrates the functional dependencies between capabilities. No capability can function without the initial `configure` step (which establishes the Access Key), and the `publish` capability acts as a sink for data produced by `search` and `shops`.

### System Dependency Map
```mermaid
graph TD
    subgraph "Setup Phase"
        [configure] --> [openclaw.json]
    end

    subgraph "Discovery Phase"
        [search] -- "produces data_id" --> [Search_Snapshots]
        [shops] -- "provides shop_code" --> [Shop_List]
    end

    subgraph "Execution Phase"
        [Search_Snapshots] -- "product_id" --> [publish]
        [Shop_List] -- "target shop_code" --> [publish]
        [openclaw.json] -- "AK Auth" --> [search]
        [openclaw.json] -- "AK Auth" --> [shops]
        [openclaw.json] -- "AK Auth" --> [publish]
    end

    [publish] -- "writes results" --> [Publish_Snapshots]
```

**Sources:**
- [references/common/data-contracts.md:22-31]()
- [scripts/_const.py:40-42]()

## Filesystem Storage & Persistence

Capabilities persist state to specific directories within the `WORKSPACE_DIR` to ensure that data remains available between CLI invocations and to provide an audit trail for AI-driven actions.

### Data Directories
The root workspace is determined by the `OPENCLAW_WORKSPACE_DIR` environment variable, falling back to `~/.openclaw/workspace` [scripts/_const.py:51-54]().

| Data Type | Storage Path | Format/Structure |
| :--- | :--- | :--- |
| **Search Snapshots** | `{SEARCH_DATA_DIR}/1688_{data_id}.json` | Contains `query`, `channel`, `timestamp`, and a map of `products`. |
| **Publish Snapshots** | `{PUBLISH_DATA_DIR}/1688_{time}.json` | Only written during **actual** publish (non-dry-run). Contains request/response logs. |
| **Product Details** | `{PROD_DETAIL_DATA_DIR}/` | Cached metadata for specific item IDs. |

### Path Resolution Logic
The system uses `scripts/_const.py` as the single source of truth for these paths:
- `SEARCH_DATA_DIR`: `1688-skill-data/products` [scripts/_const.py:56]()
- `PUBLISH_DATA_DIR`: `1688-skill-data/publish` [scripts/_const.py:58]()
- `PROD_DETAIL_DATA_DIR`: `1688-skill-data/prod_detail` [scripts/_const.py:57]()

**Sources:**
- [scripts/_const.py:46-58]()
- [references/common/data-contracts.md:13-21]()

## Inter-Capability Communication Pattern

The transition from a search result to a published product follows a strict "Code Entity" flow. The `publish` command does not call the `search` function directly; instead, it retrieves data from the filesystem using the `data_id`.

### Search-to-Publish Data Handoff
```mermaid
sequenceDiagram
    participant CLI as cli.py
    participant S as capabilities/search
    participant FS as Filesystem (SEARCH_DATA_DIR)
    participant P as capabilities/publish

    CLI->>S: run(query="kettle", channel="douyin")
    S->>FS: Save 1688_20231027_103000_123.json
    S-->>CLI: Return JSON {data_id: "20231027_103000_123"}
    
    Note over CLI, P: AI Agent extracts data_id and product_id
    
    CLI->>P: run(data_id="20231027_103000_123", item_ids="12345")
    P->>FS: Load 1688_20231027_103000_123.json
    FS-->>P: Return Product Metadata
    P->>P: Execute Publish Logic
```

**Sources:**
- [references/common/data-contracts.md:7-11]()
- [scripts/_const.py:56-58]()

## Rules for Registering New Capabilities

To maintain system integrity, any new capability that shares data or relies on existing capabilities must adhere to these rules:
1. **Identifier Registration**: New cross-capability identifiers must be registered in `references/common/data-contracts.md` [references/common/data-contracts.md:3-5]().
2. **Constant Usage**: All filesystem paths must be defined in `scripts/_const.py` and must not be hardcoded in the capability logic [scripts/_const.py:5]().
3. **Dependency Declaration**: The dependency on `configure` (for AK/Auth) is mandatory for any capability making network requests.

---

## Child Pages
- [Error Handling Reference](#4.1) — Detailed mapping of error codes and recovery strategies for inter-capability failures.

---

