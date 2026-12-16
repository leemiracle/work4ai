<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/day-trader-skill · extra page Order Executor (trader-broker) · fetched 2026-11-12 -->

# Order Executor (trader-broker)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trader-broker/SKILL.md](trader-broker/SKILL.md)
- [trader-broker/claude_desktop_config.example.json](trader-broker/claude_desktop_config.example.json)
- [trader-broker/ticket.py](trader-broker/ticket.py)

</details>



## Purpose and Scope
The `trader-broker` skill (`trader-broker/SKILL.md:1-18`) is the final execution gateway in the day-trading pipeline. It is the only component authorized to translate proposed trade plans into concrete broker instructions. Operating by default on paper-trading accounts, it enforces strict human-in-the-loop verification via explicit text confirmations and tool permission gates. Its core engine, `ticket.py` (`trader-broker/ticket.py:1-34`), handles ticket rendering, state evaluation (`READY` status verification against risk records), order fingerprinting, and execution result logging without ever directly connecting to a market endpoint.

Sources: `trader-broker/SKILL.md:1-18` [], `trader-broker/ticket.py:1-34` []

---

## The Three-Gate Security Model
Because execution carries financial risk, `trader-broker` relies on a mandatory three-gate validation sequence for every single order, ensuring no automated or unverified trades reach the broker [trader-broker/SKILL.md:20-31]:

1. **Rule Validation Gate**: `trader-risk` must have issued a `PASS` verdict for the exact order on the current trading day, verified via cryptographic fingerprinting (`trader-broker/SKILL.md:26`).
2. **Explicit Text Gate**: The user must enter an exact affirmative reply (e.g., `"yes"` or `"y"`) targeting the specific order index, rejecting bulk approvals or vague statements (`trader-broker/SKILL.md:27`, `trader-broker/ticket.py:13-15`).
3. **MCP Tool Permission Gate**: The underlying tool (such as `place_stock_order`) must be configured to `"Needs approval"`, requiring a manual click of "Allow once" inside the Claude interface (`trader-broker/SKILL.md:28-29`).

```mermaid
graph TD
    A["proposed_orders"] --> B["ticket.py show"]
    B --> C{trader-risk PASS?}
    C -- "No" --> D["BLOCKED"]
    C -- "Yes" --> E["READY State"]
    E --> F["ticket.py approve --reply yes"]
    F --> G["Claude Tool Permission: Needs approval"]
    G --> H["Alpaca MCP place_stock_order"]
    H --> I["Broker Execution"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `trader-broker/SKILL.md:20-31` [], `trader-broker/ticket.py:1-34` []

---

## Implementation: `ticket.py` and CLI Commands
The standalone script `ticket.py` (`trader-broker/ticket.py:1-34`) manages local order lifecycle logs and decision records without network dependencies.

### Command Line Interface
* `python3 ticket.py show`: Renders human-readable plain-English tickets alongside the raw JSON payload expected by `place_stock_order` (`trader-broker/ticket.py:7-12`).
* `python3 ticket.py approve --index N --reply "yes"`: Validates and records explicit user consent for order `N` (`trader-broker/ticket.py:13-15`).
* `python3 ticket.py result --index N --status placed --broker-id ID`: Records the post-execution status (`placed`, `denied`, or `failed`) (`trader-broker/ticket.py:17-18`).
* `python3 ticket.py fill --symbol SYM --side SIDE --qty Q --price P`: Updates portfolio cash and shares upon execution fill confirmation (`trader-broker/ticket.py:19`).
* `python3 ticket.py flatten --symbol SYM --qty Q`: Generates a liquidation ticket adhering to the session's flat-by schedule (`trader-broker/ticket.py:20-21`).
* `python3 ticket.py log`: Dumps the day's decision audit trail (`trader-broker/ticket.py:22`).

### Time Management and Fingerprinting
`ticket.py` operates using New York Eastern Time calculations (`trader-broker/ticket.py:64-112`) to correctly evaluate trading day boundaries without external timezone libraries. It computes daylight saving time rules using the second Sunday of March and first Sunday of November transitions (`trader-broker/ticket.py:70-79`).

To prevent parameter tampering between the risk check and final execution, `fingerprint(order)` generates a SHA-256 hash of core Alpaca fields (`trader-broker/ticket.py:145-149`):

```python
def fingerprint(order):
    core = {k: order[k] for k in ALPACA_FIELDS if k in order and order[k] is not None}
    blob = json.dumps(core, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]
```

```mermaid
graph TD
    subgraph "Natural Language & CLI Space"
        A["User Command: ticket.py approve"]
        B["User Input String: yes"]
    end

    subgraph "Code Entity Space"
        C["ticket.py:parse_now"] --> D["ticket.py:fingerprint"]
        D --> E["ticket.py:read_json"]
        E --> F["ticket.py:tool_input"]
        F --> G["trader/state/broker.json"]
    end

    A --> C
    B --> C

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `trader-broker/ticket.py:1-173` []

---

## Data Flow and State Artifacts
`trader-broker` reads proposed trade rules and portfolio state files, appending all interaction decisions to an immutable decision log.

| File Path | Role in `trader-broker` | Read/Write |
| --- | --- | --- |
| `trader/orders.json` | Proposed order payloads generated by `trader-budget` (`trader-broker/SKILL.md:52`). | Read |
| `trader/state/risk.json` | Verdicts from `trader-risk`; required for an order to achieve `READY` status (`trader-broker/SKILL.md:53`). | Read |
| `trader/state/broker.json` | Append-only audit trail recording every approval, rejection, broker ID, and max loss (`trader-broker/SKILL.md:54`). | Read / Write |
| `trader/portfolio.json` | Cash and open share quantities, updated by fill events (`trader-broker/SKILL.md:55`). | Read / Write |
| `trader/plan.json` | Trading schedule constraints including flat-by times (`trader-broker/SKILL.md:56`). | Read |

Sources: `trader-broker/SKILL.md:48-57` []

---

## Broker Integration Configuration

### Setup A: Alpaca MCP Server (Claude Desktop)
The official Alpaca Model Context Protocol (MCP) server runs locally via `uvx` (`trader-broker/SKILL.md:60-67`). It connects to a paper trading account by default using environment variables defined in `claude_desktop_config.json` (`trader-broker/SKILL.md:68-88`).

Example configuration from `claude_desktop_config.example.json`:
```json
{
  "mcpServers": {
    "alpaca": {
      "command": "uvx",
      "args": ["alpaca-mcp-server"],
      "env": {
        "ALPACA_API_KEY": "YOUR_PAPER_API_KEY_TYPED_HERE_NEVER_IN_CHAT",
        "ALPACA_SECRET_KEY": "YOUR_PAPER_SECRET_KEY_TYPED_HERE_NEVER_IN_CHAT",
        "ALPACA_PAPER_TRADE": "true",
        "ALPACA_TOOLSETS": "account,trading,stock-data"
      }
    }
  }
}
```

#### Tool Permission Rules
To maintain safety guarantees, tool permissions must be explicitly configured (`trader-broker/SKILL.md:97-110`):
* `place_stock_order`: Set strictly to **Needs approval** (`trader-broker/SKILL.md:98`).
* Order modification/cancellation tools (`cancel_order_by_id`, `close_position`): Set to **Needs approval** (`trader-broker/SKILL.md:100-103`).
* High-risk multi-instrument tools (`place_option_order`, `close_all_positions`): Set to **Blocked** (`trader-broker/SKILL.md:104-107`).
* Read-only telemetry (`get_account_info`, `get_stock_snapshot`): Safe for **Always allow** (`trader-broker/SKILL.md:108-110`).

### Setup B: Interactive Brokers Connector
Alternatively, users can configure the verified Interactive Brokers MCP connector (`trader-broker/SKILL.md:127-136`). IBKR drafts instructions for review directly within the IBKR interface, requiring `"broker": "ibkr"` to be set in `trader/config.json` (`trader-broker/SKILL.md:134-136`).

Sources: `trader-broker/SKILL.md:58-137` [], `trader-broker/claude_desktop_config.example.json:1-15` []

---

