<!-- source: DeepWiki mcp.deepwiki.com · repo brightdata/cli · page 8 Account and Zone Management · fetched 2026-11-17 -->

# Account and Zone Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmignore](.npmignore)
- [src/__tests__/commands/budget.test.ts](src/__tests__/commands/budget.test.ts)
- [src/__tests__/commands/search.test.ts](src/__tests__/commands/search.test.ts)
- [src/__tests__/commands/status.test.ts](src/__tests__/commands/status.test.ts)
- [src/__tests__/commands/version.test.ts](src/__tests__/commands/version.test.ts)
- [src/__tests__/utils/config.test.ts](src/__tests__/utils/config.test.ts)
- [src/commands/budget.ts](src/commands/budget.ts)
- [src/commands/status.ts](src/commands/status.ts)
- [src/commands/version.ts](src/commands/version.ts)
- [src/commands/zones.ts](src/commands/zones.ts)
- [src/index.ts](src/index.ts)

</details>



The Account and Zone Management subsystem provides commands for monitoring financial status, inspecting proxy zones, and tracking the status of asynchronous jobs. These commands interact with the Bright Data Control Panel API to provide transparency into account balance, usage costs, and infrastructure configuration.

## Budget and Cost Management

The `budget` command group allows users to check their account balance and breakdown costs by zone. It utilizes specific formatting utilities to present financial and data metrics in a human-readable format.

### Key Implementation Details
- **Balance Tracking**: `handle_budget_balance` fetches the current and pending balance from `/customer/balance` [src/commands/budget.ts:146-170]().
- **Cost Aggregation**: `handle_budget_zones` retrieves all active zones and then concurrently fetches the cost for each zone via `build_zone_cost_endpoint` [src/commands/budget.ts:172-242]().
- **Data Summation**: The `sum_zone_cost` function parses the nested API response (organized by period and item) to calculate total bandwidth (`bw`) and total `cost` [src/commands/budget.ts:67-101]().

### Formatting Utilities
The CLI provides specific helpers for account metrics:
- `format_usd`: Formats numbers to a fixed 2-decimal string prefixed with `$` [src/commands/budget.ts:53-55]().
- `format_bytes`: Converts raw byte counts into B, KB, MB, or GB strings [src/commands/budget.ts:57-65]().

### Budget Data Flow
Title: Budget Cost Aggregation Flow
```mermaid
graph TD
    subgraph "BudgetCommand"
        A["handle_budget_zones"] --> B["get('/zone/get_active_zones')"]
        B --> C["Promise.all(zone_names)"]
        C --> D["get('/zone/cost?zone=...')"]
        D --> E["sum_zone_cost(response)"]
        E --> F["rows.reduce(totals)"]
        F --> G["print_table(table_rows)"]
    end
```
Sources: [src/commands/budget.ts:67-101](), [src/commands/budget.ts:172-242]().

## Zone Management

The `zones` command provides visibility into the proxy infrastructure configured in the user's account.

- **List Zones**: `handle_list_zones` calls `/zone/get_active_zones` and displays a table containing the name and type (e.g., `static`, `residential`) of each zone [src/commands/zones.ts:27-58]().
- **Inspect Zone**: `handle_zone_info` (aliased as `brightdata zones info <name>`) fetches full configuration details for a specific zone from the `/zone` endpoint [src/commands/zones.ts:60-78]().

### Code Entity Mapping
Title: Zone Management Command Mapping
```mermaid
graph LR
    subgraph "CLI Commands"
        ZCMD["zones_command"] -- "action" --> HLZ["handle_list_zones"]
        ZCMD -- "addCommand" --> INFOCMD["info_command"]
        INFOCMD -- "action" --> HZI["handle_zone_info"]
    end

    subgraph "API Endpoints"
        HLZ -- "GET" --> EP1["/zone/get_active_zones"]
        HZI -- "GET" --> EP2["/zone?zone={name}"]
    end
```
Sources: [src/commands/zones.ts:80-93](), [src/commands/zones.ts:27-35](), [src/commands/zones.ts:60-69]().

## Async Job Status

The `status` command is primarily used to track the progress of asynchronous Web Scraper (DCA) snapshot jobs. It integrates with the core polling engine to allow users to block until a job reaches a terminal state.

### Status Lifecycle
The CLI recognizes several "running" statuses: `starting`, `building`, `running`, `pending`, and `queued` [src/commands/status.ts:9-10]().

- **One-shot Check**: By default, `handle_status` fetches the current state once from `/datasets/v3/progress/{job_id}` and prints it [src/commands/status.ts:51-57]().
- **Polling Mode**: If the `--wait` flag is provided, the command uses `poll_until` [src/utils/polling.ts](). It continues to fetch the status until the job is no longer in the `RUNNING_STATUSES` list or the timeout is reached [src/commands/status.ts:85-97]().

### Implementation Entity Space
Title: Status Polling Logic
```mermaid
graph TD
    subgraph "src/commands/status.ts"
        S_CMD["status_command"] --> H_S["handle_status"]
        H_S --> F_S["fetch_status"]
        F_S -- "API Call" --> EP["/datasets/v3/progress/:id"]
        H_S -- "if --wait" --> P_U["poll_until"]
        P_U -- "callback" --> F_S
    end
    
    subgraph "Status Parsing"
        P_U --> E_S["extract_status"]
        E_S -- "checks" --> B1["body.status"]
        E_S -- "checks" --> B2["body.state"]
    end
```
Sources: [src/commands/status.ts:38-45](), [src/commands/status.ts:47-109](), [src/commands/status.ts:27-36]().

## Version Information

The `version` command provides detailed environment information beyond just the CLI version string. This is useful for debugging platform-specific issues.

- **get_version_info**: Collects the CLI name, version (from `package.json`), Node.js version, OS platform, and CPU architecture [src/commands/version.ts:20-26]().
- **Output Modes**: 
    - **Default**: Prints a short string: `brightdata vX.Y.Z` [src/commands/version.ts:30-33]().
    - **Structured**: Using `--json` or `--pretty` triggers the `print` utility to output the full `Version_info` object [src/commands/version.ts:35]().

Sources: [src/commands/version.ts:1-46](), [src/__tests__/commands/version.test.ts:13-20]().

---

