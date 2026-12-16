<!-- source: DeepWiki mcp.deepwiki.com · repo next-1688/1688-shopkeeper · extra page Publish Service Layer · fetched 2026-11-17 -->

# Publish Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/capabilities/publish/service.py](scripts/capabilities/publish/service.py)

</details>



The Publish Service Layer, implemented in `scripts/capabilities/publish/service.py`, manages the core logic for distributing products from 1688 to downstream retail stores. It handles data normalization, shop validation, API communication with the 1688 AI gateway, and the persistence of execution snapshots for debugging.

## Core Data Structures

### PublishResult Dataclass
The `PublishResult` class is the primary container for the outcome of a distribution operation. It distinguishes between technical success (API connectivity) and business success (successful product listing).

[scripts/capabilities/publish/service.py:16-22]()

| Field | Type | Description |
| :--- | :--- | :--- |
| `success` | `bool` | Indicates if the operation was successful (includes partial success code 210). |
| `submitted_count` | `int` | Number of items actually sent to the API (capped by `PUBLISH_LIMIT`). |
| `error_code` | `str` | Specific error code returned by the MCD response parsing. |
| `error_message` | `str` | Human-readable explanation of the result or failure. |

**Sources:** [scripts/capabilities/publish/service.py:16-22]()

## Service Functions

### publish_with_check
The primary entry point for the publish capability. It validates the target shop's existence and authorization status before attempting to distribute items. It also prepares the metadata used for the JSON output and snapshots.

[scripts/capabilities/publish/service.py:214-239]()

### publish_items
Handles the low-level HTTP communication. It constructs the request body using `offerIdList`, `channel`, and `shopCode`, then invokes the `/1688claw/skill/distributingoffer` endpoint.

[scripts/capabilities/publish/service.py:93-174]()

### load_products_by_data_id
Resolves a `data_id` (generated during a previous `search` command) into a list of 1688 product IDs by reading from the local search snapshot directory.

[scripts/capabilities/publish/service.py:49-64]()

### save_publish_snapshot
Persists the full request and response context to `1688-skill-data/publish/1688_{timestamp}.json`. This is critical for auditing and troubleshooting failed distribution attempts.

[scripts/capabilities/publish/service.py:80-90]()

**Sources:** [scripts/capabilities/publish/service.py:49-239](), [scripts/_const.py:27-27]()

## MCD Response Parsing Strategy

The 1688 AI Gateway returns a complex "MCD" (Model Communication Data) object. The service layer uses a tiered parsing strategy to extract the most relevant error code.

### Error Code Taxonomy
The system maps specific codes to user-friendly messages via `_ERROR_MESSAGES`:

| Code | Meaning | System Behavior |
| :--- | :--- | :--- |
| `210` | Partial Success | Treated as `success=True`. Some items failed; user is directed to the 1688 AI web UI. |
| `511` | Auth Expired | Treated as `success=False`. Downstream shop token is invalid. |
| `512` | Setup Incomplete | Treated as `success=False`. User has not configured distribution templates. |
| `500` | Service Error | Treated as `success=False`. Internal gateway or third-party tool failure. |

**Sources:** [scripts/capabilities/publish/service.py:25-30]()

### Parsing Logic
The function `_parse_error_code` implements a fallback mechanism:
1. It first attempts to parse `mcd.data` as a JSON string.
2. It looks for the first error code in the `outShops` array: `mcd.data.outShops[0].errorCode`.
3. If no shop-specific error is found, it falls back to the top-level `mcd.errorCode`.

[scripts/capabilities/publish/service.py:33-46]()

**Sources:** [scripts/capabilities/publish/service.py:33-46]()

## Logic Flow Diagrams

### Distribution Execution Flow
This diagram illustrates the transition from high-level CLI intent to the low-level API request and result formatting.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Intent: Publish Items"]
    end

    subgraph "Code Entity Space"
        B["publish_with_check()"]
        C["list_bound_shops()"]
        D["publish_items()"]
        E["api_post('/1688claw/skill/distributingoffer')"]
        F["_parse_error_code()"]
        G["format_publish_result()"]
        H["save_publish_snapshot()"]
    end

    A --> B
    B --> C
    C -- "Validate Shop" --> D
    D --> E
    E -- "MCD Response" --> F
    F --> D
    D -- "PublishResult" --> G
    D -- "Payload/Response" --> H
```
**Sources:** [scripts/capabilities/publish/service.py:93-239](), [scripts/capabilities/shops/service.py:10-25]()

### Data ID Resolution and Normalization
This diagram shows how product identifiers are retrieved and cleaned before the API call.

```mermaid
graph LR
    subgraph "Storage Space"
        S1[("SEARCH_DATA_DIR/*.json")]
    end

    subgraph "Code Entity Space"
        L["load_products_by_data_id()"]
        N["normalize_item_ids()"]
        P["publish_items()"]
    end

    S1 -- "Read Snapshot" --> L
    L -- "Raw IDs" --> N
    N -- "Unique IDs" --> P
```
**Sources:** [scripts/capabilities/publish/service.py:49-76](), [scripts/_const.py:25-25]()

## Result Formatting
The `format_publish_result` function converts the `PublishResult` dataclass into a Markdown string for the CLI output. It handles:
- **Capping Warnings**: Notifies the user if the input exceeded `PUBLISH_LIMIT` (20 items).
- **Success/Failure States**: Uses emojis (✅, ⚠️, ❌) and provides actionable advice based on the `error_code`.

[scripts/capabilities/publish/service.py:177-211]()

**Sources:** [scripts/capabilities/publish/service.py:177-211](), [scripts/_const.py:30-30]()

---

