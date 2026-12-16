<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 10 MCP Server · fetched 2026-11-19 -->

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check_mcp.py](scripts/check_mcp.py)
- [src/logging_config.py](src/logging_config.py)
- [src/mcp/README.md](src/mcp/README.md)
- [src/mcp/__init__.py](src/mcp/__init__.py)
- [src/mcp/errors.py](src/mcp/errors.py)
- [src/mcp/horizon_adapter.py](src/mcp/horizon_adapter.py)
- [src/mcp/integration.md](src/mcp/integration.md)
- [src/mcp/run_store.py](src/mcp/run_store.py)
- [src/mcp/server.py](src/mcp/server.py)
- [src/mcp/service.py](src/mcp/service.py)
- [tests/test_balanced_digest.py](tests/test_balanced_digest.py)
- [tests/test_mcp_adapter.py](tests/test_mcp_adapter.py)
- [tests/test_mcp_run_store.py](tests/test_mcp_run_store.py)
- [tests/test_mcp_service_smoke.py](tests/test_mcp_service_smoke.py)

</details>



Horizon integrates the **Model Context Protocol (MCP)** to expose its content pipeline as a set of interoperable tools and resources. This allows LLM-based clients (like Cursor, Claude Desktop, or custom agents) to programmatically trigger fetches, inspect AI-scored items, and generate summaries using Horizon's native logic.

The MCP implementation resides in `src/mcp/` and follows a "staged execution" philosophy, where each pipeline step persists its output to a `RunStore` before the next step begins [src/mcp/README.md:3-5](), [src/mcp/README.md:58-62]().

## Architecture and Data Flow

The MCP server acts as a bridge between the MCP protocol and the native Horizon core. It uses a dynamic adapter layer to load Horizon modules without requiring the server to be installed as a global package.

### Component Relationship
The following diagram maps the MCP entities to the core Horizon codebase.

**MCP to Code Entity Mapping**
```mermaid
graph TD
    subgraph "MCP Server Layer (src/mcp/server.py)"
        [FastMCP_mcp] -- "calls" --> [HorizonPipelineService]
        [FastMCP_mcp] -- "registers" --> [hz_tools]
        [FastMCP_mcp] -- "serves" --> [horizon_resources]
    end

    subgraph "Service Layer (src/mcp/service.py)"
        [HorizonPipelineService] -- "uses" --> [RunStore]
        [HorizonPipelineService] -- "orchestrates" --> [HorizonRuntime]
        [HorizonPipelineService] -- "uses" --> [horizon_adapter_utilities]
    end

    subgraph "Horizon Core (src/)"
        [HorizonRuntime] -- "imports" --> [HorizonOrchestrator]
        [HorizonRuntime] -- "imports" --> [ContentAnalyzer]
        [HorizonRuntime] -- "imports" --> [ContentEnricher]
        [HorizonRuntime] -- "imports" --> [DailySummarizer]
    end

    [RunStore] -- "writes to" --> [mcp_runs_root]
```
**Sources:** [src/mcp/server.py:20-21](), [src/mcp/service.py:114-124](), [src/mcp/horizon_adapter.py:24-38](), [src/mcp/run_store.py:34-40]()

### Staged Execution Model
Unlike the standard CLI which runs the pipeline end-to-end, the MCP server breaks the process into discrete stages. Each stage reads from the previous stage's JSON artifact and writes its own results.

| Stage | Artifact File | Tool | Logic Entity |
| :--- | :--- | :--- | :--- |
| **Raw** | `raw_items.json` | `hz_fetch_items` | `HorizonOrchestrator.fetch_all_sources` |
| **Scored** | `scored_items.json` | `hz_score_items` | `ContentAnalyzer.analyze_batch` |
| **Filtered** | `filtered_items.json` | `hz_filter_items` | `HorizonOrchestrator.merge_topic_duplicates` |
| **Enriched** | `enriched_items.json` | `hz_enrich_items` | `ContentEnricher.enrich_item` |

**Sources:** [src/mcp/run_store.py:16-21](), [src/mcp/service.py:140-141](), [src/mcp/README.md:49-56]()

## Key Components

### HorizonPipelineService
The `HorizonPipelineService` is the high-level coordinator for MCP operations. It manages the `RunStore` and uses the `horizon_adapter` to instantiate core classes like `HorizonOrchestrator` with the correct configuration [src/mcp/service.py:114-130]().

Key methods include:
* `validate_config()`: Checks for required environment variables and validates `config.json` [src/mcp/service.py:326-361]().
* `fetch_items()`: Triggers multi-source scraping and performs cross-source deduplication [src/mcp/service.py:393-432]().
* `score_items()`: Batch-processes items through the AI analyzer [src/mcp/service.py:461-502]().
* `get_effective_config()`: Returns the configuration with secrets redacted via `_redact_config` [src/mcp/service.py:363-391](), [src/mcp/service.py:41-79]().

### RunStore
The `RunStore` manages persistence for intermediate artifacts. Every run is assigned a unique `run_id` and stored in `data/mcp-runs/` [src/mcp/run_store.py:42-51]().

It provides atomic operations for:
* `save_items()`: Handles JSON serialization and invalidates downstream artifacts to maintain consistency [src/mcp/run_store.py:62-65](), [src/mcp/run_store.py:67-78]().
* `update_meta()`: Updates `meta.json` with timestamps and custom metadata [src/mcp/run_store.py:123-128]().
* `save_summary()`: Stores the final Markdown output for a specific language [src/mcp/run_store.py:111-115]().

### horizon_adapter
The adapter utility dynamically loads the Horizon codebase. It adds `horizon_path` to `sys.path` and imports core modules like `src.orchestrator` and `src.ai.analyzer` [src/mcp/horizon_adapter.py:102-145](). It also includes `_load_mcp_secrets` to load API keys from `mcp.secrets.json` files [src/mcp/horizon_adapter.py:113]().

## MCP Interface

### Tools
The server uses `FastMCP` to register tools prefixed with `hz_`.

| Function | Parameters | Description |
| :--- | :--- | :--- |
| `hz_validate_config` | `horizon_path`, `config_path`, `sources`, `check_env` | Verifies environment and configuration [src/mcp/server.py:136-153](). |
| `hz_fetch_items` | `hours`, `run_id`, `sources` | Fetches new content from scrapers [src/mcp/server.py:157-175](). |
| `hz_score_items` | `run_id`, `source_stage` | Scores items in a run [src/mcp/server.py:179-196](). |
| `hz_filter_items` | `run_id`, `threshold`, `topic_dedup` | Filters scored items [src/mcp/server.py:199-220](). |
| `hz_enrich_items` | `run_id`, `source_stage` | Enriches filtered items [src/mcp/server.py:223-240](). |
| `hz_run_pipeline` | `hours`, `language`, `sources` | Executes full pipeline [src/mcp/server.py:265-288](). |
| `hz_get_metrics` | None | Returns in-memory server metrics [src/mcp/server.py:327-331](). |

### Resources
Resources provide a URI-based way to read data from the server.

* `horizon://runs`: List of all runs [src/mcp/server.py:364-367]().
* `horizon://runs/{run_id}/meta`: Metadata for a specific run [src/mcp/server.py:370-373]().
* `horizon://runs/{run_id}/items/{stage}`: The item list for a stage [src/mcp/server.py:376-380]().
* `horizon://runs/{run_id}/summary/{language}`: The generated Markdown summary [src/mcp/server.py:383-387]().
* `horizon://config/effective`: The current redacted configuration [src/mcp/server.py:390-394]().

## Data Flow: Tool Execution
The following diagram illustrates how a tool call flows from the MCP client through the service to the storage layer.

**Tool Execution Sequence**
```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as src/mcp/server.py
    participant Service as src/mcp/service.py
    participant Adapter as src/mcp/horizon_adapter.py
    participant Store as src/mcp/run_store.py
    participant Core as src/orchestrator.py

    Client->>Server: call hz_fetch_items(hours=24)
    Server->>Server: _run_tool("hz_fetch_items", runner)
    Server->>Service: fetch_items(hours=24)
    Service->>Adapter: load_runtime(horizon_path)
    Adapter-->>Service: HorizonRuntime
    Service->>Store: create_run()
    Store-->>Service: run_id
    Service->>Core: HorizonOrchestrator.fetch_all_sources(since)
    Core-->>Service: List[ContentItem]
    Service->>Store: save_items(run_id, "raw", items)
    Service-->>Server: Run Summary (run_id, count)
    Server->>Server: _record_metrics(tool, ok=True, duration)
    Server-->>Client: JSON Response
```
**Sources:** [src/mcp/server.py:99-111](), [src/mcp/service.py:393-432](), [src/mcp/run_store.py:42-51](), [src/mcp/horizon_adapter.py:102-145]()

## Metrics and Error Handling
The server tracks internal metrics in a global `METRICS` dictionary [src/mcp/server.py:24-33](). This includes:
* `tool_calls_total`, `tool_calls_success`, `tool_calls_failed` [src/mcp/server.py:78-82]().
* `tool_last_duration_ms`: Execution time for the last call of each tool [src/mcp/server.py:87]().
* `tool_errors_by_code`: Frequency of specific error codes like `HZ_RUN_NOT_FOUND` [src/mcp/server.py:90-91]().

Errors are returned as structured JSON objects via `_err()` containing a stable `code`, a human-readable `message`, and optional `details` [src/mcp/server.py:50-74]().

**Sources:** [src/mcp/server.py:24-33](), [src/mcp/server.py:77-97](), [src/mcp/errors.py:9-15]()

---

