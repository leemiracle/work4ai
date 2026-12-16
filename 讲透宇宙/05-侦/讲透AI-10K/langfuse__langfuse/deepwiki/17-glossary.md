<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 17 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/readme-banner.png](.github/readme-banner.png)
- [.github/watch-demo.png](.github/watch-demo.png)
- [README.cn.md](README.cn.md)
- [README.ja.md](README.ja.md)
- [README.kr.md](README.kr.md)
- [README.md](README.md)
- [packages/shared/clickhouse/migrations/canonical/0054_add_audit_logs_support_access.down.sql](packages/shared/clickhouse/migrations/canonical/0054_add_audit_logs_support_access.down.sql)
- [packages/shared/clickhouse/migrations/canonical/0054_add_audit_logs_support_access.up.sql](packages/shared/clickhouse/migrations/canonical/0054_add_audit_logs_support_access.up.sql)
- [packages/shared/prisma/migrations/20261020134835_add_api_key_user_binding/migration.sql](packages/shared/prisma/migrations/20261020134835_add_api_key_user_binding/migration.sql)
- [packages/shared/prisma/schema.prisma](packages/shared/prisma/schema.prisma)
- [packages/shared/src/server/queries/createGenerationsQuery.ts](packages/shared/src/server/queries/createGenerationsQuery.ts)
- [packages/shared/src/server/repositories/auditLogs.ts](packages/shared/src/server/repositories/auditLogs.ts)
- [packages/shared/src/server/repositories/observations.ts](packages/shared/src/server/repositories/observations.ts)
- [packages/shared/src/server/repositories/scores.ts](packages/shared/src/server/repositories/scores.ts)
- [packages/shared/src/server/repositories/traces.ts](packages/shared/src/server/repositories/traces.ts)
- [packages/shared/src/server/services/sessions-ui-table-service.ts](packages/shared/src/server/services/sessions-ui-table-service.ts)
- [packages/shared/src/server/services/traces-ui-table-service.ts](packages/shared/src/server/services/traces-ui-table-service.ts)
- [web/.storybook/storybook-flat-story-titles.ts](web/.storybook/storybook-flat-story-titles.ts)
- [web/scripts/structure/census.mjs](web/scripts/structure/census.mjs)
- [web/src/__tests__/server/audit-log-in-app-agent.servertest.ts](web/src/__tests__/server/audit-log-in-app-agent.servertest.ts)
- [web/src/__tests__/server/audit-log-staging.servertest.ts](web/src/__tests__/server/audit-log-staging.servertest.ts)
- [web/src/__tests__/server/withMiddlewares.servertest.ts](web/src/__tests__/server/withMiddlewares.servertest.ts)
- [web/src/features/audit-logs/auditLog.ts](web/src/features/audit-logs/auditLog.ts)
- [web/src/features/evals/utils/code-eval-template-completions.clienttest.ts](web/src/features/evals/utils/code-eval-template-completions.clienttest.ts)
- [web/src/features/evals/utils/code-eval-template-completions.ts](web/src/features/evals/utils/code-eval-template-completions.ts)
- [web/src/features/evals/utils/code-eval-template-hover-docs.ts](web/src/features/evals/utils/code-eval-template-hover-docs.ts)
- [web/src/features/evals/utils/code-eval-template-starter-examples.clienttest.ts](web/src/features/evals/utils/code-eval-template-starter-examples.clienttest.ts)
- [web/src/features/evals/utils/code-eval-template-starter-examples.ts](web/src/features/evals/utils/code-eval-template-starter-examples.ts)
- [web/src/features/evals/utils/code-eval-template-validation.clienttest.ts](web/src/features/evals/utils/code-eval-template-validation.clienttest.ts)
- [web/src/features/evals/utils/code-eval-template-validation.ts](web/src/features/evals/utils/code-eval-template-validation.ts)
- [web/src/features/public-api/server/clickHouseRequestTags.ts](web/src/features/public-api/server/clickHouseRequestTags.ts)
- [web/src/features/public-api/server/withMiddlewares.ts](web/src/features/public-api/server/withMiddlewares.ts)
- [web/src/features/telemetry/README.md](web/src/features/telemetry/README.md)
- [web/src/server/api/root.ts](web/src/server/api/root.ts)
- [web/src/server/api/routers/generations/db/getAllGenerationsSqlQuery.ts](web/src/server/api/routers/generations/db/getAllGenerationsSqlQuery.ts)
- [web/src/server/api/routers/generations/filterOptionsQuery.ts](web/src/server/api/routers/generations/filterOptionsQuery.ts)
- [web/src/server/api/routers/generations/getAllQueries.ts](web/src/server/api/routers/generations/getAllQueries.ts)
- [web/src/server/api/routers/observations.ts](web/src/server/api/routers/observations.ts)
- [web/src/server/api/routers/scores.ts](web/src/server/api/routers/scores.ts)
- [web/src/server/api/routers/sessions.ts](web/src/server/api/routers/sessions.ts)
- [web/src/server/api/routers/traces.ts](web/src/server/api/routers/traces.ts)
- [web/src/server/api/trpc.ts](web/src/server/api/trpc.ts)

</details>



This page defines Langfuse-specific terms and code symbols, with pointers to their implementation. It covers core tracing concepts, query and ingestion infrastructure, web and worker APIs, evaluation, storage, and newer product areas. A code pointer identifies an implementation location; it does not imply that every term is defined in that one file.

Sources: [web/package.json:1-243](), [worker/package.json:1-104](), [packages/shared/package.json:1-174]()

## Tracing and event data

| Term | Meaning in Langfuse | Code pointers |
|---|---|---|
| **Trace** | A trace groups observations belonging to one execution. In the events query field map, trace and project identifiers are represented as `trace_id` and `project_id`; trace-level query and aggregation helpers are also used by the event query builder. | [packages/shared/src/server/repositories/traces.ts:1-185](), [packages/shared/src/server/services/traces-ui-table-service.ts:1-1]() |
| **Observation** | A unit within a trace, represented in event queries by fields including `span_id`, `trace_id`, `type`, and `parent_span_id`. Observation rows are selected and converted by repository query paths. | [packages/shared/src/server/repositories/observations.ts:1-206](), [web/src/server/api/routers/observations.ts:1-1]() |
| **Score** | A scoring value associated with tracing or evaluation data. Score-aware query fragments and filters are part of the shared ClickHouse query layer. | [packages/shared/src/server/repositories/scores.ts:1-204](), [web/src/server/api/routers/scores.ts:1-1]() |
| **Session** | A grouping key for traces, represented by `session_id`. The repository defines a field set for reading trace identifiers for a session, and event-query helpers include session aggregation. | [web/src/server/api/routers/sessions.ts:1-1](), [packages/shared/src/server/services/sessions-ui-table-service.ts:1-1]() |
| **Dataset** | A collection of evaluation inputs stored in the PostgreSQL domain model. | [packages/shared/prisma/schema.prisma:544-544]() |
| **DatasetRun** | A dataset execution record used to track a run against dataset items. | [packages/shared/prisma/schema.prisma:603-603]() |
| **Experiment** | A dataset-oriented execution concept. The ClickHouse query layer exposes experiment aggregation alongside trace and session aggregations. | [packages/shared/src/server/repositories/scores.ts:80-83]() |
| **IngestionEvent** | An ingestion input envelope used to carry event data into processing. Consult the ingestion types and processing code for the precise current schema. | [packages/shared/src/server/ingestion/types.ts:1-10]() |
| **EventBodyId** | An identifier associated with an event body in ingestion/storage paths. Its exact generation and persistence semantics are defined by the ingestion implementation. | [packages/shared/src/server/ingestion/types.ts:1-10]() |
| **V4 Beta** | A user-level rollout flag represented by `User.v4BetaEnabled` in the Prisma schema. The field indicates beta enablement; it is not by itself a full description of the V4 migration or routing behavior. | [packages/shared/prisma/schema.prisma:52-70]() |
| **Transcript** | A conversation-oriented representation assembled from trace observations. The shared package contains transcript-related utilities; the package export and implementation determine the current contract. | [packages/shared/package.json:38-53]() |

Sources: [packages/shared/src/server/repositories/traces.ts:1-185](), [packages/shared/src/server/repositories/observations.ts:1-206](), [packages/shared/src/server/repositories/scores.ts:1-204](), [web/src/server/api/routers/traces.ts:1-1](), [web/src/server/api/routers/observations.ts:1-1](), [web/src/server/api/routers/scores.ts:1-1](), [web/src/server/api/routers/sessions.ts:1-1](), [packages/shared/src/server/services/traces-ui-table-service.ts:1-1](), [packages/shared/src/server/services/sessions-ui-table-service.ts:1-1](), [packages/shared/prisma/schema.prisma:52-70](), [packages/shared/prisma/schema.prisma:544-544](), [packages/shared/prisma/schema.prisma:603-603](), [packages/shared/src/server/ingestion/types.ts:1-10](), [packages/shared/package.json:38-53]()

## Ingestion, queues, and workers

| Term | Meaning in Langfuse | Code pointers |
|---|---|---|
| **`processEventBatch`** | Ingestion batch-processing entry point. Use its implementation to inspect validation, deduplication, storage, and dispatch details for the current version. | [packages/shared/src/server/ingestion/processEventBatch.ts:1-1]() |
| **`OtelIngestionProcessor`** | Worker-side OpenTelemetry ingestion processor. Its implementation defines how incoming spans are mapped into Langfuse event data. | [worker/src/queues/otelIngestionQueue.ts:1-1]() |
| **BullMQ** | Redis-backed queue technology used for background processing. The repository architecture separates the web application from asynchronous worker processing. | [web/package.json:116-116](), [worker/package.json:66-66]() |
| **`QueueName`** | Queue-name registry used to identify background job queues. Inspect its enum or constants for the current queue inventory. | [packages/shared/src/server/queues.ts:1-10]() |
| **`WorkerManager`** | Worker-side component for managing queue workers and their lifecycle. | [worker/src/app.ts:28-52]() |
| **`ClickhouseWriter`** | Worker-side ClickHouse writing component. Its implementation is the reference for write buffering and insert behavior. | [worker/src/services/ClickhouseWriter/index.ts:1-14]() |
| **`backgroundMigration`** | Background migration mechanism for asynchronous data changes. The migration model and worker implementation define the supported migration lifecycle. | [packages/shared/prisma/schema.prisma:1132-1132]() |

Sources: [web/package.json:116-116](), [worker/package.json:66-66](), [packages/shared/src/server/ingestion/processEventBatch.ts:1-1](), [worker/src/queues/otelIngestionQueue.ts:1-1](), [packages/shared/src/server/queues.ts:1-10](), [worker/src/app.ts:28-52](), [worker/src/services/ClickhouseWriter/index.ts:1-14](), [packages/shared/prisma/schema.prisma:1132-1132]()

### Natural-language-to-code map: ingestion and storage

This diagram connects ingestion vocabulary to named code entry points. The arrows indicate a conceptual lookup path, not a claim about a particular call sequence.

**Diagram: Ingestion terms and code entities**

```mermaid
flowchart LR
    subgraph "Natural Language"
        API["Ingestion batch"]
        BODY["Event body identifier"]
        QUEUE["Background queue"]
        STORE["ClickHouse write"]
    end
    subgraph "Code Entities"
        PROCESS["processEventBatch"]
        EVENT_ID["EventBodyId"]
        QNAME["QueueName"]
        MANAGER["WorkerManager"]
        WRITER["ClickhouseWriter"]
    end
    API --> PROCESS
    BODY --> EVENT_ID
    QUEUE --> QNAME
    QNAME --> MANAGER
    STORE --> WRITER
    PROCESS --> EVENT_ID
    PROCESS --> QNAME
    MANAGER --> WRITER
```

Sources: [packages/shared/src/server/ingestion/processEventBatch.ts:1-1](), [packages/shared/src/server/ingestion/types.ts:1-10](), [packages/shared/src/server/queues.ts:1-10](), [worker/src/app.ts:28-52](), [worker/src/services/ClickhouseWriter/index.ts:1-14]()

## ClickHouse query construction

| Term | Meaning in Langfuse | Code pointers |
|---|---|---|
| **`query-ast`** | Server-only query-builder layer providing a Kysely-based ClickHouse compiler, validation passes, physical table registry, and execution integration. Its README documents the supported compiler boundary and query constraints. | [packages/shared/src/server/query-ast/README.md:1-14]() |
| **`compileClickhouseQuery`** | Supported entry point for compiling a query and required project scope into SQL and parameters. The repository layer passes the result to ClickHouse execution. | [packages/shared/src/server/repositories/scores.ts:84-84]() |
| **Tenancy injection** | A mandatory compiler pass that adds the project scope to tenanted relations. Callers supply `projectId`; query callers should not add their own `project_id` predicate for this purpose. | [packages/shared/src/server/query-ast/README.md:10-14]() |
| **Soft-delete filtering** | The compiler applies soft-delete behavior based on the table registry. The README cautions against manually filtering `is_deleted` on physical tables managed by the compiler. | [packages/shared/src/server/query-ast/README.md:27-39]() |
| **Dedup lowering** | Compiler behavior driven by per-table dedup specifications in the physical registry. | [packages/shared/src/server/query-ast/README.md:27-39]() |
| **`EventsQueryBuilder`** | Query-builder family for events-backed reads, including query and aggregation builders. It is exported through the shared queries module. | [packages/shared/src/server/queries/createGenerationsQuery.ts:1-1]() |
| **Field sets** | Named field selections used to keep event query projections organized. The builder imports `FIELD_SETS` and `orderedFieldKeys`; repository code also imports event field-set keys. | [packages/shared/src/server/queries/createGenerationsQuery.ts:1-1]() |
| **ClickHouse extensions** | Typed Kysely helpers and plugins for ClickHouse constructs that Kysely does not natively represent, including `ARRAY JOIN`, `LIMIT BY`, `FINAL`, map access, and aggregates. | [packages/shared/src/server/repositories/scores.ts:88-93]() |
| **Golden query tests** | SQL baselines used to compare generated queries. The query-ast README describes the harness and the need to keep snapshots aligned with the pinned `clickhouse format` version. | [packages/shared/src/server/query-ast/README.md:44-78]() |

The logical `events` relation is routed by the compiler: the README describes `events_core` as the default and `events_full` when selected columns require data truncated from the core relation. Code should query the logical relation rather than name those physical tables directly. [packages/shared/src/server/query-ast/README.md:90-104]()

Sources: [packages/shared/src/server/query-ast/README.md:1-14](), [packages/shared/src/server/query-ast/README.md:27-39](), [packages/shared/src/server/query-ast/README.md:44-78](), [packages/shared/src/server/query-ast/README.md:90-104](), [packages/shared/src/server/repositories/scores.ts:84-84](), [packages/shared/src/server/repositories/scores.ts:88-93](), [packages/shared/src/server/queries/createGenerationsQuery.ts:1-1]()

### Natural-language-to-code map: ClickHouse query path

The query-ast README identifies the compiler as the supported boundary and describes registry-driven tenancy, soft deletion, and deduplication. This diagram maps those concepts to the relevant implementation files.

**Diagram: Query intent and compiler entities**

```mermaid
flowchart LR
    subgraph "Natural Language"
        INTENT["Project-scoped query"]
        EVENTS["Read event data"]
        SAFETY["Tenant and deletion safety"]
    end
    subgraph "Code Entities"
        BUILDER["EventsQueryBuilder"]
        ENTRY["compileClickhouseQuery"]
        REGISTRY["schema.ts"]
        TENANCY["tenancy.ts"]
        DELETE["softDelete.ts"]
        DEDUP["dedup.ts"]
        DIALECT["compiler.ts"]
        EXEC["queryClickhouse"]
    end
    INTENT --> BUILDER
    EVENTS --> BUILDER
    BUILDER --> ENTRY
    ENTRY --> REGISTRY
    ENTRY --> TENANCY
    ENTRY --> DELETE
    ENTRY --> DEDUP
    TENANCY --> DIALECT
    DELETE --> DIALECT
    DEDUP --> DIALECT
    DIALECT --> EXEC
    SAFETY --> TENANCY
    SAFETY --> DELETE
```

Sources: [packages/shared/src/server/query-ast/README.md:20-39](), [packages/shared/src/server/query-ast/README.md:80-89](), [packages/shared/src/server/queries/createGenerationsQuery.ts:1-1]()

## APIs, filters, and access control

| Term | Meaning in Langfuse | Code pointers |
|---|---|---|
| **tRPC** | Type-safe internal API framework used by the web application. Router registration and procedure definitions are documented as web entry points. | [web/package.json:108-111](), [web/src/server/api/trpc.ts:1-36]() |
| **`protectedProjectProcedure`** | Project-protected tRPC procedure. Its implementation is the reference for authentication, project access, and permission checks. | [web/src/server/api/trpc.ts:1-36]() |
| **`FilterState`** | Typed representation of filter state used by query-building paths. It is consumed by filter conversion and ClickHouse repository code. | [packages/shared/src/server/repositories/traces.ts:32-32](), [packages/shared/src/server/repositories/scores.ts:49-49](), [packages/shared/src/server/repositories/observations.ts:19-19]() |
| **`TableViewPreset`** | Persisted user-facing table view configuration model, including creator/updater relations in the Prisma user model. | [packages/shared/prisma/schema.prisma:52-80]() |
| **RBAC** | Role-based access control: authorization based on assigned roles and permissions. Membership and role models in the schema are the starting point for tracing the implementation. | [packages/shared/prisma/schema.prisma:63-96](), [packages/shared/prisma/schema.prisma:98-100]() |
| **SSO** | Single sign-on. Organization authentication configuration and provider behavior are implemented in the authentication feature; inspect the schema and feature service for exact rules. | [packages/shared/prisma/schema.prisma:112-132](), [packages/shared/prisma/schema.prisma:1034-1034]() |
| **Entitlement** | A plan or organization capability check used to gate feature access. The entitlement definitions and evaluation code specify the actual feature-to-plan mapping. | [ee/package.json:1-1]() |

The shared query module exports filter classes, filter conversion, search helpers, and event query builders. This is the main code area to consult when a UI filter must be translated into a ClickHouse predicate. [packages/shared/src/server/repositories/traces.ts:111-115](), [packages/shared/src/server/repositories/scores.ts:50-53](), [packages/shared/src/server/repositories/observations.ts:27-27]()

Sources: [web/package.json:108-111](), [web/src/server/api/trpc.ts:1-36](), [packages/shared/src/server/repositories/traces.ts:32-32](), [packages/shared/src/server/repositories/traces.ts:111-115](), [packages/shared/src/server/repositories/scores.ts:49-49](), [packages/shared/src/server/repositories/scores.ts:50-53](), [packages/shared/src/server/repositories/observations.ts:19-19](), [packages/shared/src/server/repositories/observations.ts:27-27](), [packages/shared/prisma/schema.prisma:52-80](), [packages/shared/prisma/schema.prisma:63-96](), [packages/shared/prisma/schema.prisma:98-100](), [packages/shared/prisma/schema.prisma:112-132](), [packages/shared/prisma/schema.prisma:1034-1034](), [ee/package.json:1-1]()

## Evaluation, prompts, and scoring

| Term | Meaning in Langfuse | Code pointers |
|---|---|---|
| **`ScoreConfig`** | Score configuration schema describing supported score forms and validation. | [packages/shared/src/domain/score-configs.ts:1-1]() |
| **`JobConfiguration`** | Persistent configuration for scheduled or triggered evaluation jobs. Consult its model and evaluation code for target, filtering, and sampling details. | [packages/shared/prisma/schema.prisma:418-418]() |
| **`EvaluatorV2`** | Evaluator model/version terminology used by the newer evaluator system. The schema is the authoritative source for its stored shape. | [packages/shared/prisma/schema.prisma:1060-1060]() |
| **`AnnotationQueue`** | Human annotation queue model for organizing work items and assignment/status workflows. | [packages/shared/prisma/schema.prisma:821-821]() |
| **`LlmApiKey`** | Stored LLM-provider credential model. Credential handling and encryption behavior should be read from the relevant server-side implementation, not inferred from the model name alone. | [packages/shared/prisma/schema.prisma:394-394]() |
| **`LLMAdapter`** | Adapter abstraction for provider-specific LLM calls. The adapter implementation defines supported providers and request/response behavior. | [packages/shared/src/server/llm/llmAdapter.ts:1-1]() |
| **`PromptService`** | Prompt-related service entry point. Inspect the service implementation for prompt resolution, retrieval, and rendering behavior. | [packages/shared/src/server/services/PromptService.ts:1-1]() |

Sources: [packages/shared/prisma/schema.prisma:394-394](), [packages/shared/prisma/schema.prisma:418-418](), [packages/shared/prisma/schema.prisma:821-821](), [packages/shared/prisma/schema.prisma:1060-1060](), [packages/shared/src/domain/score-configs.ts:1-1](), [packages/shared/src/server/llm/llmAdapter.ts:1-1](), [packages/shared/src/server/services/PromptService.ts:1-1]()

## Product, analytics, and automation

| Term | Meaning in Langfuse | Code pointers |
|---|---|---|
| **`Monitor`** | Persistent model for monitor configuration. The monitor service and scheduler define evaluation and alerting behavior. | [packages/shared/prisma/schema.prisma:749-749]() |
| **`Automation`** | Automation configuration connecting event triggers to actions. The schema and feature implementation define supported triggers and dispatch behavior. | [packages/shared/prisma/schema.prisma:925-950]() |
| **`Dashboard`** | Persistent dashboard model for organizing analytics views. | [packages/shared/prisma/schema.prisma:763-763]() |
| **`Widget`** | A dashboard component represented in the schema as `DashboardWidget`. | [packages/shared/prisma/schema.prisma:72-80](), [packages/shared/prisma/schema.prisma:775-775]() |
| **`Skill`** | Skill feature data and behavior. The skills feature defines the current skill model and its links to traces or execution. | [packages/shared/prisma/schema.prisma:1000-1000]() |
| **Topics** | Conversation-clustering feature area. The web agent guidance identifies the Topics page and router, feature gating, and worker-side pipeline documentation. | [packages/shared/prisma/schema.prisma:788-788]() |
| **Facet** | A configured dimension used in Topics analysis. Topics setup and server code define its stored schema and processing semantics. | [packages/shared/prisma/schema.prisma:788-788]() |

Sources: [packages/shared/prisma/schema.prisma:72-80](), [packages/shared/prisma/schema.prisma:749-788](), [packages/shared/prisma/schema.prisma:925-950](), [packages/shared/prisma/schema.prisma:1000-1000]()

## Agent, blob storage, and platform terms

| Term | Meaning in Langfuse | Code pointers |
|---|---|---|
| **`InAppAgent`** | In-product agent feature with persisted conversations and runs. The user schema declares relations to the conversation and run models. | [packages/shared/prisma/schema.prisma:85-96]() |
| **AG-UI** | Agent-to-UI event protocol terminology. The shared agent contracts and web watch/UI implementation define the protocol details. | [web/package.json:38-39](), [worker/package.json:35-35]() |
| **MicroVM** | Virtualized sandbox terminology for isolated agent execution. Consult the sandbox runtime package and its lifecycle implementation for security and execution details. | [pnpm-lock.yaml:25-27]() |
| **`BlobStorageIntegration`** | Persistent configuration for exporting data to external blob storage. | [packages/shared/prisma/schema.prisma:1090-1090]() |
| **`StorageService`** | Storage abstraction used by blob export code. Its implementation defines supported providers and read/write semantics. | [packages/shared/src/server/services/StorageService.ts:1-1]() |
| **`BatchExport`** | On-demand export feature and related persisted job data. | [packages/shared/prisma/schema.prisma:1120-1120]() |
| **AI Gateway** | Gateway subsystem comprising gateway-side code and a Langfuse control plane. The repository workspace and feature code provide the concrete implementation boundaries. | [pnpm-workspace.yaml:5-5]() |
| **`@langfuse/native`** | Rust `napi-rs` addon loaded in-process by the worker. Its documented responsibilities include native worker functionality; inspect the package README for the current API surface. | [worker/package.json:39-39]() |
| **FIPS mode** | In this repository, the Prisma schema notes that the `rhel-openssl-3.0.x` engine target supports UBI9 runtime images whose OpenSSL module is FIPS-validated for PostgreSQL TLS. This is distinct from a general claim that all application cryptography runs in FIPS mode. | [packages/shared/prisma/schema.prisma:4-17]() |

Sources: [packages/shared/prisma/schema.prisma:4-17](), [packages/shared/prisma/schema.prisma:85-96](), [packages/shared/prisma/schema.prisma:1090-1090](), [packages/shared/prisma/schema.prisma:1120-1120](), [web/package.json:38-39](), [worker/package.json:35-35](), [worker/package.json:39-39](), [pnpm-workspace.yaml:5-5](), [pnpm-lock.yaml:25-27](), [packages/shared/src/server/services/StorageService.ts:1-1]()

## Reading the pointers

The repository is a monorepo with separate `web`, `worker`, and shared packages. `web` owns the UI and API surfaces; `worker` owns asynchronous processing; `@langfuse/shared` contains shared domain, database, queue, and repository code. For server-side query behavior, follow the repository call site into the query builder and then the query-ast compiler. [web/package.json:1-243](), [worker/package.json:1-104](), [packages/shared/package.json:1-174]()

Sources: [web/package.json:1-243](), [worker/package.json:1-104](), [packages/shared/package.json:1-174]()