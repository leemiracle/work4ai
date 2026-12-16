<!-- source: DeepWiki mcp.deepwiki.com · repo next-1688/1688-shopkeeper · extra page Publish CLI & Command Flow · fetched 2026-11-17 -->

# Publish CLI & Command Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/capabilities/publish.md](references/capabilities/publish.md)
- [scripts/capabilities/publish/cmd.py](scripts/capabilities/publish/cmd.py)

</details>



The `publish` capability serves as the primary mechanism for distributing 1688 products to downstream stores (e.g., Douyin, Pinduoduo, Taobao). It is a **write-level operation** that implements a mandatory two-phase lifecycle: `dry-run` validation followed by execution. The command is defined in `scripts/capabilities/publish/cmd.py` and supports batch publishing of up to 20 items per request.

### Command Line Interface

The CLI entrypoint handles argument parsing, input normalization, and execution flow control.

#### Arguments and Options
The command requires a target shop and a source of product IDs.

| Argument | Type | Description |
| :--- | :--- | :--- |
| `--shop-code` | Required | The unique identifier for the target downstream store, obtained via the `shops` command. |
| `--data-id` | Optional* | The snapshot ID from a previous `search` execution. Loads all products from that search. |
| `--item-ids` | Optional* | A comma-separated list of specific 1688 product IDs. |
| `--dry-run` | Flag | If present, performs pre-checks (authorization, shop status, item count) without submitting. |

*\*Note: `--data-id` and `--item-ids` are mutually exclusive [scripts/capabilities/publish/cmd.py:29-31]().*

#### Logic and Constraints
- **Batch Limit**: The system enforces a maximum of 20 items per submission, defined by `PUBLISH_LIMIT` [scripts/_const.py:27-27](). If more than 20 items are provided, only the first 20 are processed [scripts/capabilities/publish/cmd.py:54-54]().
- **Normalization**: Input IDs (whether from `data-id` or raw strings) are passed through `normalize_item_ids` to ensure consistency before processing [scripts/capabilities/publish/cmd.py:44-44]().
- **Dry-Run Requirement**: Agents are instructed to never skip the `dry-run` phase. Formal execution only occurs after the `dry-run` returns a `success` state and any ambiguity in the target shop is resolved [references/capabilities/publish.md:101-117]().

Sources: [scripts/capabilities/publish/cmd.py:25-50](), [scripts/_const.py:27-27](), [references/capabilities/publish.md:22-38]()

---

### Execution Flow

The following diagram illustrates the transition from CLI invocation to service execution and final snapshot persistence.

#### Publish Command Flow
```mermaid
graph TD
    Start["main()"] --> ParseArgs["argparse.ArgumentParser"]
    ParseArgs --> CheckSource{"Source Type?"}
    
    CheckSource -- "--data-id" --> LoadData["load_products_by_data_id(data_id)"]
    CheckSource -- "--item-ids" --> SplitIDs["Split comma-separated string"]
    
    LoadData --> Norm["normalize_item_ids(item_ids)"]
    SplitIDs --> Norm
    
    Norm --> Exec{"publish_with_check()"}
    
    Exec -- "dry_run=True" --> DryRunOutput["Add confirm_prompt to data"]
    Exec -- "dry_run=False" --> SaveSnap["save_publish_snapshot()"]
    
    DryRunOutput --> FinalOutput["print_output()"]
    SaveSnap --> FinalOutput
    
    subgraph "Error Handling"
        Exec -- "Exception" --> ErrWrap["print_error(e)"]
    end
```
Sources: [scripts/capabilities/publish/cmd.py:25-90]()

---

### Data Resolution & Persistence

#### Data ID Resolution
When `--data-id` is used, the command delegates to `load_products_by_data_id` [scripts/capabilities/publish/cmd.py:35-35](). This function retrieves the search results from the local filesystem (typically `SEARCH_DATA_DIR`) and extracts the `product_id` fields. If the `data_id` does not exist or contains no items, the CLI terminates with a user-friendly error message [scripts/capabilities/publish/cmd.py:37-40]().

#### Snapshot Persistence
For non-dry-run executions, the command records the transaction details using `save_publish_snapshot` [scripts/capabilities/publish/cmd.py:71-85]().
The snapshot includes:
1. **Timestamp**: Generated with millisecond precision [scripts/capabilities/publish/cmd.py:70-70]().
2. **Network Trace**: The raw `_api_request` and `_api_response` captured during the service call [scripts/capabilities/publish/cmd.py:73-74]().
3. **Metadata**: The `shop_code` and the source `data_id` (if applicable) [scripts/capabilities/publish/cmd.py:76-78]().
4. **CLI Payload**: The exact JSON output presented to the user/agent [scripts/capabilities/publish/cmd.py:80-84]().

Sources: [scripts/capabilities/publish/cmd.py:34-40](), [scripts/capabilities/publish/cmd.py:68-85]()

---

### Output Schema & Error Wrapping

The command standardizes output into a JSON structure containing a `markdown` summary for human readability and a `data` object for agent consumption.

#### Code Entity Mapping
The following diagram maps the natural language requirements for publishing to the specific code entities in the `publish` module.

```mermaid
graph LR
    subgraph "Natural Language Intent"
        P1["'Publish these items'"]
        P2["'Is it safe to publish?'"]
        P3["'Where did it go?'"]
    end

    subgraph "Code Entity Space (scripts/capabilities/publish/)"
        E1["cmd.py: main()"]
        E2["service.py: publish_with_check()"]
        E3["service.py: save_publish_snapshot()"]
        E4["_output.py: print_output()"]
    end

    P1 --> E1
    P2 -- "dry_run=True" --> E2
    E1 --> E2
    E2 --> E3
    E3 --> E4
    P3 --> E3
```
Sources: [scripts/capabilities/publish/cmd.py:53-88](), [scripts/_output.py:11-23]()

#### Risk Level & Confirmation
The output always includes a `risk_level: "write"` field [scripts/capabilities/publish/cmd.py:61-61]().
In `dry-run` mode, if the pre-check is successful, a `confirm_prompt` is injected into the data block [scripts/capabilities/publish/cmd.py:64-67](). This prompt instructs the agent to remove the `--dry-run` flag for the next step.

#### Error Handling
Any exceptions raised during the flow (e.g., network failure, invalid `shop_code`) are caught by a global `try-except` block and passed to `print_error` [scripts/capabilities/publish/cmd.py:89-90](). This ensures that even in failure states, the output adheres to the standard JSON contract with `success: false`.

Sources: [scripts/capabilities/publish/cmd.py:55-67](), [scripts/capabilities/publish/cmd.py:89-90](), [references/capabilities/publish.md:67-85]()

---

