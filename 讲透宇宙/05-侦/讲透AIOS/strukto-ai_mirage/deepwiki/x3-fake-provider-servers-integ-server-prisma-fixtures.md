<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · extra page Fake Provider Servers (integ/server & Prisma fixtures) · fetched 2026-11-16 -->

# Fake Provider Servers (integ/server & Prisma fixtures)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/cli/hf.mdx](docs/home/setup/cli/hf.mdx)
- [docs/python/cli/hf.mdx](docs/python/cli/hf.mdx)
- [docs/typescript/cli/hf.mdx](docs/typescript/cli/hf.mdx)
- [docs/typescript/setup/hf_datasets.mdx](docs/typescript/setup/hf_datasets.mdx)
- [docs/typescript/setup/hf_models.mdx](docs/typescript/setup/hf_models.mdx)
- [docs/typescript/setup/hf_spaces.mdx](docs/typescript/setup/hf_spaces.mdx)
- [integ/cli/gws.json](integ/cli/gws.json)
- [integ/fixtures/github/cli.json](integ/fixtures/github/cli.json)
- [integ/fixtures/github/v1.json](integ/fixtures/github/v1.json)
- [integ/fixtures/hf-cards/data-a/README.md](integ/fixtures/hf-cards/data-a/README.md)
- [integ/fixtures/hf-cards/data-a/rows.csv](integ/fixtures/hf-cards/data-a/rows.csv)
- [integ/fixtures/hf-cards/data-b/README.md](integ/fixtures/hf-cards/data-b/README.md)
- [integ/fixtures/hf-cards/data-b/rows.csv](integ/fixtures/hf-cards/data-b/rows.csv)
- [integ/fixtures/hf-cards/model-a/README.md](integ/fixtures/hf-cards/model-a/README.md)
- [integ/fixtures/hf-cards/model-a/config.json](integ/fixtures/hf-cards/model-a/config.json)
- [integ/fixtures/hf-hub/v1.json](integ/fixtures/hf-hub/v1.json)
- [integ/fixtures/hf-mcp/README.md](integ/fixtures/hf-mcp/README.md)
- [integ/fixtures/hf-mcp/tools.json](integ/fixtures/hf-mcp/tools.json)
- [integ/fixtures/selftest/alt.json](integ/fixtures/selftest/alt.json)
- [integ/prisma/github.prisma](integ/prisma/github.prisma)
- [integ/prisma/hf_hub.prisma](integ/prisma/hf_hub.prisma)
- [integ/resources/email/basic.json](integ/resources/email/basic.json)
- [integ/resources/hf_hub/repo.json](integ/resources/hf_hub/repo.json)
- [integ/server/databricks/store.ts](integ/server/databricks/store.ts)
- [integ/server/discord/wire.ts](integ/server/discord/wire.ts)
- [integ/server/gcs/routes.ts](integ/server/gcs/routes.ts)
- [integ/server/gcs/selftest.ts](integ/server/gcs/selftest.ts)
- [integ/server/gcs/store.ts](integ/server/gcs/store.ts)
- [integ/server/github/actions.ts](integ/server/github/actions.ts)
- [integ/server/github/compare.ts](integ/server/github/compare.ts)
- [integ/server/github/config.ts](integ/server/github/config.ts)
- [integ/server/github/contents.ts](integ/server/github/contents.ts)
- [integ/server/github/fake.ts](integ/server/github/fake.ts)
- [integ/server/github/git.ts](integ/server/github/git.ts)
- [integ/server/github/http.ts](integ/server/github/http.ts)
- [integ/server/github/issues.ts](integ/server/github/issues.ts)
- [integ/server/github/main.ts](integ/server/github/main.ts)
- [integ/server/github/pulls.ts](integ/server/github/pulls.ts)
- [integ/server/github/repos.ts](integ/server/github/repos.ts)
- [integ/server/github/search.ts](integ/server/github/search.ts)
- [integ/server/github/seed.ts](integ/server/github/seed.ts)
- [integ/server/github/selftest.ts](integ/server/github/selftest.ts)
- [integ/server/github/store.ts](integ/server/github/store.ts)
- [integ/server/github/wire.ts](integ/server/github/wire.ts)
- [integ/server/gws/calendar/event.ts](integ/server/gws/calendar/event.ts)
- [integ/server/gws/calendar/routes.ts](integ/server/gws/calendar/routes.ts)
- [integ/server/gws/calendar/zone.ts](integ/server/gws/calendar/zone.ts)
- [integ/server/gws/seed.ts](integ/server/gws/seed.ts)
- [integ/server/gws/selftest.ts](integ/server/gws/selftest.ts)
- [integ/server/gws/wire/reply.ts](integ/server/gws/wire/reply.ts)
- [integ/server/hf_hub/capture.ts](integ/server/hf_hub/capture.ts)
- [integ/server/hf_hub/card.ts](integ/server/hf_hub/card.ts)
- [integ/server/hf_hub/fake.ts](integ/server/hf_hub/fake.ts)
- [integ/server/hf_hub/mcp.ts](integ/server/hf_hub/mcp.ts)
- [integ/server/hf_hub/render.ts](integ/server/hf_hub/render.ts)
- [integ/server/hf_hub/routes.ts](integ/server/hf_hub/routes.ts)
- [integ/server/hf_hub/selftest.ts](integ/server/hf_hub/selftest.ts)
- [integ/server/hf_hub/store.ts](integ/server/hf_hub/store.ts)
- [integ/server/hf_hub/wire.ts](integ/server/hf_hub/wire.ts)
- [integ/server/kit/selftest/fake.ts](integ/server/kit/selftest/fake.ts)
- [integ/server/kit/selftest/run.ts](integ/server/kit/selftest/run.ts)
- [integ/server/kit/typescript/announce.ts](integ/server/kit/typescript/announce.ts)
- [integ/server/kit/typescript/base.ts](integ/server/kit/typescript/base.ts)
- [integ/server/kit/typescript/bind.ts](integ/server/kit/typescript/bind.ts)
- [integ/server/kit/typescript/db.ts](integ/server/kit/typescript/db.ts)
- [integ/server/kit/typescript/http.ts](integ/server/kit/typescript/http.ts)
- [integ/server/kit/typescript/index.ts](integ/server/kit/typescript/index.ts)
- [integ/server/kit/typescript/port.ts](integ/server/kit/typescript/port.ts)
- [integ/server/kit/typescript/reset.ts](integ/server/kit/typescript/reset.ts)
- [integ/server/kit/typescript/route.ts](integ/server/kit/typescript/route.ts)
- [integ/server/kit/typescript/serve.ts](integ/server/kit/typescript/serve.ts)
- [integ/server/kit/typescript/tenant.ts](integ/server/kit/typescript/tenant.ts)
- [integ/server/kit/typescript/types.ts](integ/server/kit/typescript/types.ts)
- [integ/server/mail/imap.ts](integ/server/mail/imap.ts)
- [integ/server/mail/queue.ts](integ/server/mail/queue.ts)
- [integ/server/mail/search.ts](integ/server/mail/search.ts)
- [integ/server/mail/selftest.ts](integ/server/mail/selftest.ts)
- [integ/server/mail/smtp.ts](integ/server/mail/smtp.ts)
- [integ/server/mail/store.ts](integ/server/mail/store.ts)
- [integ/server/notion/fake.ts](integ/server/notion/fake.ts)
- [integ/tsconfig.check.json](integ/tsconfig.check.json)
- [python/mirage/commands/builtin/email/grep.py](python/mirage/commands/builtin/email/grep.py)
- [python/mirage/commands/builtin/grep_pushdown.py](python/mirage/commands/builtin/grep_pushdown.py)
- [python/tests/commands/builtin/email/test_grep.py](python/tests/commands/builtin/email/test_grep.py)
- [python/tests/commands/builtin/test_grep_pushdown.py](python/tests/commands/builtin/test_grep_pushdown.py)
- [typescript/packages/core/src/commands/builtin/grep_pushdown.test.ts](typescript/packages/core/src/commands/builtin/grep_pushdown.test.ts)
- [typescript/packages/core/src/commands/builtin/grep_pushdown.ts](typescript/packages/core/src/commands/builtin/grep_pushdown.ts)
- [typescript/packages/node/src/commands/builtin/email/grep.test.ts](typescript/packages/node/src/commands/builtin/email/grep.test.ts)
- [typescript/packages/node/src/commands/builtin/email/grep.ts](typescript/packages/node/src/commands/builtin/email/grep.ts)

</details>



This page documents the architecture, implementation, and data flow of the **Fake Provider Servers** used in Mirage's integration test battery. These fakes simulate real-world SaaS and API providers such as GitHub, Hugging Face Hub (HF Hub + MCP), Google Workspace (GWS), Slack, Notion, Dropbox, Box, OneDrive, Google Cloud Storage (GCS), email services, Linear, Trello, W&B, and Databricks. Their implementations rely on shared server kits, Prisma ORM schemas, fixtures, and specialized tooling for capturing real server responses or enabling advanced self-tests.

---

## Purpose and Scope

- These fake servers provide a **controlled, reproducible, and performant environment** to simulate external providers for integration tests.
- By reproducing provider APIs and state semantics, they allow Mirage's battery to exercise comprehensive use cases **without network dependency or cost**.
- They expose server endpoints that mirror real providers' REST or protocol interfaces, backed by **Prisma-powered in-memory or SQLite databases** seeded with realistic fixture data.
- The shared **server kit utilities** standardize routing, request parsing, tenant isolation, reset/fixture logic, and lifecycle management.
- The fake servers cooperate with **capture tooling for selftests**, enabling collection and replay of real server responses or MCP tool documents.
- Each provider’s fake is thoroughly exercised by dedicated selftest scripts to ensure fidelity and stable API coverage.

---

## 1. Overall Architecture and Data Flow

Each fake provider server is compiled from these key parts:

### 1.1 Server Kit Core

- Common HTTP server runtime and routing infra live under `integ/server/kit/typescript/`.
- `Runtime` is a main abstraction wrapping a `Fake`, which itself defines Prisma `client` and configuration.
- The kit implements:

  - Request routing via `Router` and route handlers (`KitRoute`) with authentication and parameter parsing layers.
  - Support for multi-tenant and multi-run isolation (`tenant` and `run` headers).
  - Reset mechanisms (`/reset` endpoint) for resetting server state to a named fixture or cleared.
  - Standardized health check endpoints (`/_kit/health`).
  - Error wrapping and response Envelope guarantees.
  - Keep-Alive, connection lifecycle, and concurrency pooling.
  
- These utilities serve as the foundation for the provider fakes. [integ/server/kit/typescript/http.ts:1-151]()

### 1.2 Prisma ORM and Fixtures

- Prisma schemas for each provider (e.g., `integ/prisma/github.prisma`, `hf_hub.prisma`) define the database structure.
- Fixture data populates the Prisma-backed DB with realistic initial state.
- Prisma clients are configured and attached in each fake under `integ/server/[provider]/fake.ts`.
- Prisma enables transactional integrity and schema-enforced state replication, allowing consistent resets and reliable queries.

### 1.3 Provider-Specific Implementations

- Each provider has its own folder with submodules implementing:

  - Routes (handlers and routing tables)
  - Wire format serialization (e.g., JSON shapes, headers)
  - Domain-specific store access and mutations atop Prisma
  - Selftest scripts launching the fake, running queries and asserting correctness
  - Capture tooling to record real server responses for MCP replay

- For example, GitHub fake is implemented in `integ/server/github/` with rich commit-tree abstractions and REST mappings.
- The hf_hub fake includes MCP support for model context protocol tool interactions.

### 1.4 Integration Test Battery Usage

- Selftest modules (e.g., `integ/server/github/selftest.ts`, `hf_hub/selftest.ts`) automate:

  - Starting a fresh fake in a child process dynamically assigned a free port.
  - Resetting the server into a fixture state.
  - Executing a suite of HTTP requests against the API.
  - Validating responses exactly match expectations in structure and content.
  - Exercising complex scenarios (e.g., commit creation, branching, search filters).
  - Verifying client behavioral expectations such as handling dangling commits or ordered card lists.

---

## 2. Key Classes and Functions

### 2.1 Launching and Managing a Fake

- `launch(): Promise<Fake>` — Spawns the provider server as a child process using `tsx` to run the main server file with a dynamically assigned port.
- The child process outputs an announce line of the form `http://127.0.0.1:PORT` matched by `ANNOUNCE_RE`.
- The `Fake` object aggregates the child process handle and the resolved endpoint URL.
- For example, `launch()` is implemented in `integ/server/github/selftest.ts` and similarly in other fakes. [integ/server/github/selftest.ts:50-80](), [integ/server/hf_hub/selftest.ts:69-99]()

### 2.2 Route Definition and Dispatching

- Route handlers are declared as functions taking a typed `Ctx` context, including database client (`db`), tenant info, minter, and request parameters.
- Routing tables (`KitRoute[]`) are created using the kit's `route()` function, specifying HTTP methods, paths, auth requirements, and handler functions.
- Each provider defines routes reflecting its real REST API paths (e.g., `/repos/:owner/:repo` for GitHub).
- The kit's `Router` instance manages dispatching requests matched to routes.
- Request bodies are parsed as JSON and wrapped for error-enforced processing.
- For example, GitHub routes are declared in `integ/server/github/repos.ts` and `contents.ts`. [integ/server/github/repos.ts:83-181](), [integ/server/github/contents.ts:40-205]()

### 2.3 Prisma Accessor and Business Logic

- Business logic interacts with Prisma models generated from provider schemas.
- For example, GitHub commit creation involves `recordCommit()` which computes SHA, manages commit metadata, and updates branch heads atomically.
- Board and card management in the selftest "selftestFake" uses ordered queries and explicit seeding.
- The strategy includes faithful mirroring of API semantics, such as commit author/committer defaults, dangling commits, and repository metadata.
- Example function: `recordCommit(db, tenant, repo, message, paths, branch, tree, people, parent, advance)` [integ/server/github/contents.ts:111-171]()

### 2.4 Reset and Fixture Application

- The `/reset` endpoint accepts a JSON body instructing to reset particular tenants or runs to a named fixture.
- Fixture data is loaded from JSON files under `integ/fixtures/` and injected into the Prisma DB.
- Reset logic is housed in `integ/server/kit/typescript/reset.ts` and called from runtime on demand.
- Multiple tenants and runs allow parallel isolated test scenarios.
- Fixture application replaces in-memory or SQLite DB contents atomically, ensuring deterministic states.
- The approach is verified by selftests calling `/reset` and validating read endpoints react accordingly.
- Example from `integ/server/kit/selftest/run.ts`. [integ/server/kit/typescript/reset.ts:20-80](), [integ/server/kit/selftest/run.ts:148-174]()

### 2.5 Selftest Pattern

- Selftests launch the fake server, reset to a fixture, then perform HTTP requests asserting status codes and response JWT, JSON keys, or structure.
- Utilities `check()` and `eq()` annotate success or throw verbose errors.
- Tests cover small features (write-then-read commits, cards creation, multi-run isolation).
- This pattern is consistent across providers, making the battery automated and uniform.
- For example, the GitHub selftest [integ/server/github/selftest.ts] and HF Hub selftest [integ/server/hf_hub/selftest.ts].

### 2.6 Capture and Replay Tooling (HF Hub MCP)

- The HF Hub fake supports the Model Context Protocol (MCP), which dynamically exposes API tools as part of the test surface.
- Tools are pinned as JSON documents captured verbatim from the live service (`tools.json`) and replayed without modification.
- The MCP server launches alongside the REST arm and proxies requests internally through router dispatch.
- This ensures the agent under measurement sees identical document shapes regardless of which arm serves the request.
- Capture scripts (`hf_mcp:capture`) rebuild fixtures from live data.
- Main MCP server use is in `integ/server/hf_hub/mcp.ts`, with routing and rendering helpers in `routes.ts` and `render.ts`. [integ/server/hf_hub/mcp.ts]()

---

## 3. Mermaid Diagrams

### 3.1 Natural Language to Code Entity Mapping

```mermaid
graph TD
  GitHub["GitHub Server (fake)"] -->|REST API routes| GitHub_Routes["integ/server/github/repos.ts & contents.ts"]
  GitHub_Routes --> |DB Operations| Prisma_GitHub["Prisma DB / Client"]
  GitHub_Routes --> |HTTP Server| Kit_Router["Server Kit Router (integ/server/kit/typescript/route.ts)"]
  
  HF_Hub["HF Hub Server (fake)"] --> |MCP & REST| HF_Hub_Routes["integ/server/hf_hub/routes.ts"]
  HF_Hub_Routes --> |DB Operations| Prisma_HF_Hub["Prisma DB / Client (HF Hub)"]
  HF_Hub_Routes --> |Uses| MCP_Server["MCP Server (integ/server/hf_hub/mcp.ts)"]
  MCP_Server --> |Tool Documents| Tools_Fixture["Captured tool docs (tools.json)"]
  
  Server_Kit["Common Server Kit"] -.-> |Handles| Kit_Router
  Server_Kit -.-> |Handles| HF_Hub_Routes
  
  Battery["Integration Battery"] --> |Runs| GitHub
  Battery --> |Runs| HF_Hub
  Battery --> |Resets| Fixtures["Prisma Fixtures (integ/fixtures/)"]
  
  style GitHub fill:#ddd,stroke:#000,stroke-width:1px
  style HF_Hub fill:#ddd,stroke:#000,stroke-width:1px
  style Server_Kit fill:#eee,stroke:#000,stroke-width:1px,stroke-dasharray: 5 5
```

### 3.2 Data Flow in a Fake Server Lifecycle

```mermaid
sequenceDiagram
  participant Battery as Integration Test Battery
  participant Fake as Fake Server Process
  participant Router as Kit Router
  participant DB as Prisma DB
  participant Fixture as Fixture Loader
  
  Battery->>Fake: Spawn via tsx, get announce endpoint
  Battery->>Fake: POST /reset with fixture name
  Fake->>Fixture: Load fixture JSON and apply to DB
  Fixture-->>DB: Write seed data
  Fake->>Router: Start listening on assigned port
  Battery->>Fake: Send HTTP requests (GET, POST, etc.)
  Router->>DB: Query and mutate data per route handler
  DB-->>Router: Return results
  Router-->>Battery: Respond JSON, status codes
  Battery->>Battery: Assertions on responses
```

---

## 4. Implementation Details

### 4.1 Shared Server Kit (`integ/server/kit/typescript/`)

- **`makeRuntime()`** creates a runtime wrapping a `Fake` with:

  - Connection pooling (`makePool(fake)`),
  - Run and tenant state tracking,
  - Reset logic applying fixture state to the DB.
  
- **`send()`** formats HTTP responses with appropriate headers for JSON/buffer bodies.
- **`parseResetBody()`** and **`applyReset()`** read reset requests, enforce schema, load fixtures, and seed the DB.
- **`Router`** is a minimal HTTP routing engine matching method+path to handler specs.

### 4.2 GitHub Fake Highlights

- Implements GitHub’s core REST API subset.
- Supports commits, trees, branches, repos, users with repository metadata.
- `createTree()`, `createCommit()` handle staged file trees and commit ancestry with SHA computation to mimic git.
- Data is stored in Prisma models (repositories, commits, files).
- Routes guarded by `authedRoute()` which checks Bearer token authorization.
- Commit mutations advance branch heads or create dangling commits.
- See `integ/server/github/git.ts` for commit and tree manipulations.

### 4.3 HF Hub & MCP Fake Highlights

- MCP implementation leverages the MCP Node SDK server, exposing MCP methods over `/mcp` endpoint.
- MCP tool document is loaded from a captured JSON fixture and served verbatim.
- REST routes mirror HF Hub endpoints, tied to a Prisma-backed DB.
- Requests internally dispatch through MCP for tool calls, ensuring API parity.
- The HFHub fake thus acts as a double-arm system: REST arm + MCP arm answering the same state.
- Rendering for Markdown and API responses matches upstream closely to ensure test fidelity.
- See `integ/server/hf_hub/mcp.ts`, `routes.ts`, and render.ts for deep details.

### 4.4 Selftest Scripts

- Script modules launch their respective fakes via `tsx` with `--port 0` for automatic port picking.
- They await the announce line from stdout, parse the endpoint, and perform scripted requests.
- Responses are checked with deep equality or field assertions.
- Tests include reset to fixture v1, write-read loops, and state stability validation.
- Errors trigger exceptions causing CI failure.
- The test pattern is uniform for all providers. Examples: GitHub selftest [integ/server/github/selftest.ts], and HF Hub selftest [integ/server/hf_hub/selftest.ts].

---

## 5. Summary Table of Core Files per Provider

| Provider    | Main Fake Entry Point           | Routes                         | Selftest                     | Prisma Schema Location          |
|-------------|--------------------------------|--------------------------------|------------------------------|--------------------------------|
| GitHub      | `integ/server/github/fake.ts`  | `integ/server/github/repos.ts` & `contents.ts` | `integ/server/github/selftest.ts` | `integ/prisma/github.prisma`    |
| HF Hub      | `integ/server/hf_hub/fake.ts`  | `integ/server/hf_hub/routes.ts` | `integ/server/hf_hub/selftest.ts` | `integ/prisma/hf_hub.prisma`    |
| Kit Shared  | `integ/server/kit/typescript/` | Core infra, reset, runtime     | `integ/server/kit/selftest/run.ts` | Shared in server kit            |
| Selftest Base | `integ/server/kit/selftest/fake.ts` | Test fake for generic selftest | `integ/server/kit/selftest/run.ts` | Selftest DB schema               |

---

# Conclusion

The fake provider servers in Mirage's integration environment provide a **robust and faithful simulation** of many popular SaaS and API services through:

- **Prisma database-backed implementations with rich domain logic**
- **A common server kit enabling consistent routing, state management, and fixture resets**
- **Selftests and capture tooling ensuring high fidelity and continuous correctness**
- **Parallel tenancy and run isolation supporting complex multi-tenant scenarios and concurrent tests**

This design allows Mirage’s battery to confidently verify behaviors across a comprehensive set of providers and client capabilities under fully reproducible conditions, avoiding network flakiness and external dependencies.

---

## Sources

- `integ/server/hf_hub/selftest.ts:1-163`  
- `integ/server/github/selftest.ts:1-169`  
- `integ/server/hf_hub/mcp.ts:1-190`  
- `integ/server/github/git.ts:1-160`  
- `integ/server/kit/selftest/run.ts:1-174`  
- `integ/server/hf_hub/routes.ts:1-180`  
- `integ/server/github/contents.ts:1-205`  
- `integ/server/hf_hub/render.ts:1-182`  
- `integ/server/kit/typescript/http.ts:1-151`  
- `integ/server/kit/selftest/fake.ts:1-196`

---

