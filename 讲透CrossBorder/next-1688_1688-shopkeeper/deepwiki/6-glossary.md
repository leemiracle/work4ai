<!-- source: DeepWiki mcp.deepwiki.com · repo next-1688/1688-shopkeeper · page 6 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [cli.py](cli.py)
- [references/common/data-contracts.md](references/common/data-contracts.md)
- [scripts/_auth.py](scripts/_auth.py)
- [scripts/_const.py](scripts/_const.py)
- [scripts/capabilities/publish/service.py](scripts/capabilities/publish/service.py)
- [scripts/capabilities/shop_daily/service.py](scripts/capabilities/shop_daily/service.py)

</details>



This glossary defines the technical terms, e-commerce jargon, and codebase-specific identifiers used within the `1688-shopkeeper` project. It serves as a reference for understanding the domain logic and data flow between capabilities.

## 1. Core Technical Terms

### Access Key (AK)
The primary credential used to authenticate requests to the 1688 AI gateway. It is a composite string containing an `AccessKeyID` and an `AccessKeySecret` [scripts/_auth.py:19-28](). In the codebase, it is typically handled as the `ALI_1688_AK` environment variable or stored in `openclaw.json` [scripts/_auth.py:62-67]().

### Canonicalization
The process of converting a request's URI and headers into a standard (canonical) format before signing. This ensures that the signature remains valid regardless of parameter order [scripts/_auth.py:78-107]().

### Skill Version
A version string (`1.0.1`) included in the `x-csk-version` header of every API request to identify the client version to the backend [scripts/_const.py:29](), [scripts/_auth.py:143]().

### Capability Discovery
The dynamic mechanism in `cli.py` that scans the `scripts/capabilities/` directory for `cmd.py` files to automatically register CLI subcommands [cli.py:36-56]().

## 2. E-commerce & Domain Jargon

### 铺货 (Publish / Distributing)
The process of selecting products from the 1688 wholesale marketplace and listing them on downstream retail platforms (Douyin, Pinduoduo, etc.) [scripts/capabilities/publish/service.py:2]().

### Downstream Shop (下游店铺)
The retail store bound to the user's 1688 account where products are published. Supported platforms include Douyin (`douyin`), Pinduoduo (`pinduoduo`), Taobao (`thyny`), and Xiaohongshu (`xiaohongshu`) [scripts/_const.py:12-26]().

### 商机 (Business Opportunity)
High-demand, low-supply market signals identified by 1688. The `opportunities` capability fetches these "Hotlists" to suggest trending products [SKILL.md:42-43]().

### 动销 (Sales Velocity / Active Items)
Refers to products that have generated actual sales within a specific period. In the `shop_daily` report, `qty_1` refers to items sold yesterday, and `qty_7` refers to items sold in the last 7 days [scripts/capabilities/shop_daily/service.py:45-46]().

### GMV (Gross Merchandise Volume)
The total monetary value of orders placed. The codebase tracks daily (`gmv_1`) and weekly (`gmv_7`) metrics [scripts/capabilities/shop_daily/service.py:42-44]().

## 3. Code Identifiers & Data Contracts

The following table maps natural language concepts to their specific code representations and data types.

| Concept | Code Entity / Key | Data Type | Source |
| :--- | :--- | :--- | :--- |
| **Search Snapshot ID** | `data_id` | `YYYYMMDD_HHMMSS_mmm` | [references/common/data-contracts.md:9]() |
| **1688 Item ID** | `product_id` / `offerId` | `str` (Numeric) | [references/common/data-contracts.md:10]() |
| **Shop Identifier** | `shop_code` | `str` (Numeric) | [references/common/data-contracts.md:11]() |
| **Platform Channel** | `channel` | `enum` (e.g., `thyny`) | [scripts/_const.py:12-18]() |
| **Signature Header** | `x-csk-sign` | `str` (Base64) | [scripts/_auth.py:173]() |

### System Name to Code Entity Mapping

The diagram below bridges the operational concepts found in the documentation with the specific classes and functions in the source code.

**Diagram: Operational to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Find Products'"]
        B["'Sync to Store'"]
        C["'Check Status'"]
    end

    subgraph "Code Entity Space"
        A -->|invokes| D["search_products()"]
        B -->|invokes| E["publish_with_check()"]
        C -->|invokes| F["check_shop_status()"]
        
        D -.->|defines in| D_FILE["scripts/capabilities/search/service.py"]
        E -.->|defines in| E_FILE["scripts/capabilities/publish/service.py"]
        F -.->|defines in| F_FILE["scripts/capabilities/shops/service.py"]
    end
```
**Sources:** [scripts/capabilities/shop_daily/service.py:14-17](), [scripts/capabilities/publish/service.py:214]()

## 4. Data Flow and Storage

The system relies on a specific directory structure for inter-capability communication, primarily using JSON files to pass state between `search` and `publish`.

**Diagram: Data ID Flow**
```mermaid
sequenceDiagram
    participant CLI as "cli.py search"
    participant SVC as "search_products()"
    participant FS as "SEARCH_DATA_DIR"
    participant PUB as "cli.py publish"

    CLI->>SVC: Request search results
    SVC->>FS: Save 1688_{data_id}.json
    Note over FS: Contains products: {id: {...}}
    PUB->>FS: load_products_by_data_id(data_id)
    FS-->>PUB: List of item_ids
    PUB->>PUB: publish_items(item_ids, shop_code)
```
**Sources:** [scripts/capabilities/publish/service.py:49-64](), [references/common/data-contracts.md:7-11](), [scripts/_const.py:56-58]()

### Directory Constants
*   `WORKSPACE_DIR`: The root for all skill data, defaulting to `~/.openclaw/workspace` [scripts/_const.py:51-54]().
*   `SEARCH_DATA_DIR`: Stores search snapshots used for subsequent publishing [scripts/_const.py:56]().
*   `PUBLISH_DATA_DIR`: Stores execution logs (snapshots) of formal publish actions for troubleshooting [scripts/_const.py:58]().

## 5. Error Taxonomy

The codebase uses a standardized error mapping for the AI agent to handle failures gracefully.

| Code | Label | Code Reference | Description |
| :--- | :--- | :--- | :--- |
| `210` | Partial Success | `_ERROR_MESSAGES["210"]` | Some items failed to publish; check 1688 backend [scripts/capabilities/publish/service.py:26](). |
| `511` | Auth Expired | `_ERROR_MESSAGES["511"]` | Downstream shop authorization has expired [scripts/capabilities/publish/service.py:27](). |
| `512` | Config Missing | `_ERROR_MESSAGES["512"]` | Publish settings not completed in 1688 AI App [scripts/capabilities/publish/service.py:28](). |
| `401` | Auth Error | `SkillError` | AK is missing or signature is invalid [SKILL.md:69](). |
| `429` | Rate Limit | `SkillError` | Too many requests; user should wait [SKILL.md:72](). |

**Sources:** [scripts/capabilities/publish/service.py:25-30](), [SKILL.md:60-75]()