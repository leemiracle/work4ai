<!-- source: DeepWiki mcp.deepwiki.com · repo actualbudget/actual · page 12 Programmatic API & CLI · fetched 2026-11-12 -->

# Programmatic API & CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/api/methods.test.ts](packages/api/methods.test.ts)
- [packages/api/methods.ts](packages/api/methods.ts)
- [packages/api/models.ts](packages/api/models.ts)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/src/commands/accounts.test.ts](packages/cli/src/commands/accounts.test.ts)
- [packages/cli/src/commands/accounts.ts](packages/cli/src/commands/accounts.ts)
- [packages/cli/src/commands/budgets.ts](packages/cli/src/commands/budgets.ts)
- [packages/cli/src/commands/query.test.ts](packages/cli/src/commands/query.test.ts)
- [packages/cli/src/commands/query.ts](packages/cli/src/commands/query.ts)
- [packages/cli/src/config.ts](packages/cli/src/config.ts)
- [packages/cli/src/output.test.ts](packages/cli/src/output.test.ts)
- [packages/cli/src/output.ts](packages/cli/src/output.ts)
- [packages/cli/src/utils.ts](packages/cli/src/utils.ts)
- [packages/desktop-client/e2e/data/ynab5-demo-budget.json](packages/desktop-client/e2e/data/ynab5-demo-budget.json)
- [packages/docs/docs/api/cli.md](packages/docs/docs/api/cli.md)
- [packages/docs/docs/api/reference.md](packages/docs/docs/api/reference.md)
- [packages/loot-core/src/server/api-models.ts](packages/loot-core/src/server/api-models.ts)
- [packages/loot-core/src/server/api.test.ts](packages/loot-core/src/server/api.test.ts)
- [packages/loot-core/src/server/api.ts](packages/loot-core/src/server/api.ts)
- [packages/loot-core/src/server/budgetfiles/app.ts](packages/loot-core/src/server/budgetfiles/app.ts)
- [packages/loot-core/src/server/budgetfiles/backups.ts](packages/loot-core/src/server/budgetfiles/backups.ts)
- [packages/loot-core/src/server/importers/ynab4.ts](packages/loot-core/src/server/importers/ynab4.ts)
- [packages/loot-core/src/server/importers/ynab5-types.ts](packages/loot-core/src/server/importers/ynab5-types.ts)
- [packages/loot-core/src/server/importers/ynab5.test.ts](packages/loot-core/src/server/importers/ynab5.test.ts)
- [packages/loot-core/src/server/importers/ynab5.ts](packages/loot-core/src/server/importers/ynab5.ts)
- [packages/loot-core/src/types/api-handlers.ts](packages/loot-core/src/types/api-handlers.ts)

</details>



The Actual Budget ecosystem provides powerful tools for programmatic interaction and terminal-based management. This is achieved through two primary packages: `@actual-app/api`, a Node.js library for automation, and `@actual-app/cli`, a command-line interface for manual or scripted budget operations.

### Architectural Relationship

The API and CLI act as clients to the `loot-core` server logic. While the standard web UI communicates with the server via a message-passing system, the API wraps these messages into convenient asynchronous functions. The CLI, in turn, consumes the API to provide terminal commands.

#### API Communication Flow
The following diagram illustrates how programmatic calls translate from high-level methods to the core system.

**Natural Language to Code Entity Space: API Execution**
```mermaid
graph TD
    subgraph "Consumer Space"
        UserScript["User Script"]
        CLI["@actual-app/cli"]
    end

    subgraph "API Layer (@actual-app/api)"
        Methods["methods.ts"]
        Connection["connection.ts"]
    end

    subgraph "Server Space (loot-core)"
        APIHandler["server/api.ts"]
        Mutator["withMutation wrapper"]
        Handlers["server/api-handlers.ts"]
    end

    UserScript -->|calls| Methods
    CLI -->|calls| Methods
    Methods -->|send()| Connection
    Connection -->|IPC/Message| APIHandler
    APIHandler -->|wrapped by| Mutator
    Mutator -->|dispatches to| Handlers
```
**Sources:** [packages/api/methods.ts:1-20](), [packages/loot-core/src/server/api.ts:57-84](), [packages/loot-core/src/types/api-handlers.ts:36-250]()

---

## Node.js API (`@actual-app/api`)

The `@actual-app/api` package is the official Node.js library for interacting with Actual Budget. It allows developers to automate transaction imports, adjust budget allocations, and query financial data using ActualQL.

### Core Features
- **Budget Management:** Load, download, and sync budget files programmatically [packages/api/methods.ts:38-51]().
- **Transaction Operations:** Add, update, delete, and import transactions with support for deduplication [packages/api/methods.ts:163-212]().
- **Budgeting:** Set category amounts and carryover flags for specific months [packages/api/methods.ts:147-161]().
- **Querying:** Execute complex data retrievals via `aqlQuery` [packages/api/methods.ts:135-137]().
- **Import/Export:** Support for Actual zip exports and YNAB4/YNAB5 migrations [packages/api/methods.ts:59-95](), [packages/loot-core/src/server/importers/ynab5.ts:1-30]().

### Safety and Transactions
Most API operations that modify data are wrapped in a `withMutation` helper. This ensures that:
1. The operation is atomic.
2. Undo history is disabled for programmatic changes to prevent cluttering the UI's undo stack [packages/loot-core/src/server/api.ts:57-82]().
3. Sync events are broadcast to other connected clients (e.g., if the web UI is open) [packages/loot-core/src/server/api.ts:72-77]().

For details on specific methods and data models, see [Node.js & Browser API](#12.1).

**Sources:** [packages/loot-core/src/server/api.ts:57-84](), [packages/api/methods.ts:1-272]()

---

## CLI Tool (`@actual-app/cli`)

The `@actual-app/cli` package provides a terminal interface for users who prefer the command line or need to integrate Actual into shell scripts. Unlike the internal Server CLI used for hosting, this tool is a client that connects to a running Actual sync server [packages/docs/docs/api/cli.md:5-11]().

### Configuration & Security
The CLI supports multiple configuration methods, resolved in the following priority:
1. **CLI Flags:** `--server-url`, `--sync-id`, `--password`, etc [packages/docs/docs/api/cli.md:42-53]().
2. **Environment Variables:** `ACTUAL_SERVER_URL`, `ACTUAL_PASSWORD`, `ACTUAL_SESSION_TOKEN` [packages/docs/docs/api/cli.md:33-38]().
3. **Config Files:** Supports `.actualrc` or `actual.config.json` via `cosmiconfig` [packages/docs/docs/api/cli.md:54-72]().

### Command Overview
| Category | Example Commands |
| :--- | :--- |
| **Accounts** | `list`, `create`, `balance`, `close`, `reopen` [packages/docs/docs/api/cli.md:97-120]() |
| **Budgets** | `list`, `download`, `sync`, `set-amount`, `hold-next-month` [packages/docs/docs/api/cli.md:122-151]() |
| **Transactions** | `list`, `add`, `import`, `update`, `delete` [packages/docs/docs/api/cli.md:185-205]() |
| **Metadata** | `categories list`, `payees merge`, `tags create`, `rules list` [packages/docs/docs/api/cli.md:153-238]() |

**Sources:** [packages/docs/docs/api/cli.md:95-238](), [packages/cli/README.md:105-121]()

### Data Handling
The CLI uses **integer cents** for all monetary inputs (e.g., `5000` for $50.00) to ensure precision [packages/cli/README.md:151-158](). It also implements a local caching layer for budget data to improve performance during rapid sequential requests [packages/cli/README.md:164-165]().

For details on installation and command syntax, see [CLI Tool](#12.2).

---

## Entity Mapping

The API and CLI interact with entities defined in the `loot-core` server models. The following diagram maps the high-level API concepts to the underlying code entities.

**Natural Language to Code Entity Space: Entity Models**
```mermaid
graph LR
    subgraph "API Entities (api-models.ts)"
        AA["APIAccountEntity"]
        AC["APICategoryEntity"]
        AS["APIScheduleEntity"]
        AF["APIFileEntity"]
    end

    subgraph "Core Models (types/models.ts)"
        RA["AccountEntity"]
        RC["CategoryEntity"]
        RS["ScheduleEntity"]
        RF["RemoteFile"]
    end

    AA -- "accountModel.toExternal" --> RA
    AC -- "categoryModel.toExternal" --> RC
    AS -- "scheduleModel.toExternal" --> RS
    AF -- "remoteFileModel.toExternal" --> RF
```
**Sources:** [packages/loot-core/src/server/api-models.ts:14-245](), [packages/loot-core/src/types/models.ts:1-28]()

### Comparison of Access Methods

| Feature | @actual-app/api | @actual-app/cli |
| :--- | :--- | :--- |
| **Primary Use** | Custom JS/TS scripts, integrations | Manual terminal use, shell scripts |
| **Environment** | Node.js, Browser | Terminal (via Node.js) |
| **Data Format** | JSON Objects / TypeScript Types | JSON, Table, or CSV [packages/docs/docs/api/cli.md:51]() |
| **Authentication** | API methods (`loadBudget`, `downloadBudget`) | Env vars, Flags, or Config file |
| **Querying** | `aqlQuery(query)` [packages/api/methods.ts:135]() | `actual query run --table ...` [packages/cli/README.md:144]() |

**Sources:** [packages/api/methods.ts:78-137](), [packages/docs/docs/api/cli.md:29-53](), [packages/cli/README.md:144-147]()

---

