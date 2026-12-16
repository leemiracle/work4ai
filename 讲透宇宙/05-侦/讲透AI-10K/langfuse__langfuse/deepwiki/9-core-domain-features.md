<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 9 Core Domain Features · fetched 2026-11-19 -->

# Core Domain Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/shared/clickhouse/migrations/canonical/0054_add_audit_logs_support_access.down.sql](packages/shared/clickhouse/migrations/canonical/0054_add_audit_logs_support_access.down.sql)
- [packages/shared/clickhouse/migrations/canonical/0054_add_audit_logs_support_access.up.sql](packages/shared/clickhouse/migrations/canonical/0054_add_audit_logs_support_access.up.sql)
- [packages/shared/prisma/migrations/20261020134835_add_api_key_user_binding/migration.sql](packages/shared/prisma/migrations/20261020134835_add_api_key_user_binding/migration.sql)
- [packages/shared/prisma/schema.prisma](packages/shared/prisma/schema.prisma)
- [packages/shared/src/server/repositories/auditLogs.ts](packages/shared/src/server/repositories/auditLogs.ts)
- [web/.storybook/storybook-flat-story-titles.ts](web/.storybook/storybook-flat-story-titles.ts)
- [web/scripts/structure/census.mjs](web/scripts/structure/census.mjs)
- [web/src/__tests__/server/audit-log-in-app-agent.servertest.ts](web/src/__tests__/server/audit-log-in-app-agent.servertest.ts)
- [web/src/__tests__/server/audit-log-staging.servertest.ts](web/src/__tests__/server/audit-log-staging.servertest.ts)
- [web/src/features/audit-logs/auditLog.ts](web/src/features/audit-logs/auditLog.ts)
- [web/src/features/evals/utils/code-eval-template-completions.clienttest.ts](web/src/features/evals/utils/code-eval-template-completions.clienttest.ts)
- [web/src/features/evals/utils/code-eval-template-completions.ts](web/src/features/evals/utils/code-eval-template-completions.ts)
- [web/src/features/evals/utils/code-eval-template-hover-docs.ts](web/src/features/evals/utils/code-eval-template-hover-docs.ts)
- [web/src/features/evals/utils/code-eval-template-starter-examples.clienttest.ts](web/src/features/evals/utils/code-eval-template-starter-examples.clienttest.ts)
- [web/src/features/evals/utils/code-eval-template-starter-examples.ts](web/src/features/evals/utils/code-eval-template-starter-examples.ts)
- [web/src/features/evals/utils/code-eval-template-validation.clienttest.ts](web/src/features/evals/utils/code-eval-template-validation.clienttest.ts)
- [web/src/features/evals/utils/code-eval-template-validation.ts](web/src/features/evals/utils/code-eval-template-validation.ts)
- [web/src/server/api/root.ts](web/src/server/api/root.ts)

</details>



This page provides an overview of the core domain entities and management subsystems in Langfuse. It acts as a high-level parent page, outlining how traces, observations, scores, sessions, and related features interact across the architecture while delegating deep technical details to dedicated child pages.

Sources: [packages/shared/prisma/schema.prisma:113-113](), [packages/shared/prisma/schema.prisma:131-131]()

---

## Domain Model Overview

Langfuse organizes observability data around project-scoped entities: **Traces** (execution roots), **Observations** (spans, generations, events, and tools), **Scores** (evaluation metrics), and **Sessions** (grouping collections). These domains are managed via tRPC routers in the web application layer [web/src/server/api/root.ts:83-83](), [web/src/server/api/root.ts:87-87](), [web/src/server/api/root.ts:104-104]() which interface with shared repository modules.

Sources: [web/src/server/api/root.ts:83-83](), [web/src/server/api/root.ts:87-87](), [web/src/server/api/root.ts:104-104]()

### Entity Relationship: Domain Terms to Code Entities

The following diagram bridges natural language domain concepts to concrete code identifiers across the codebase.

**Diagram: Mapping domain concepts to code entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        NC1["Trace"]
        NC2["Observation"]
        NC3["Score"]
        NC4["Session"]
        NC5["Dataset"]
        NC6["Prompt"]
        NC7["Model"]
        NC8["Dashboard"]
        NC9["Automation"]
        NC10["Monitor"]
        NC11["Skill"]
    end
    subgraph "Code Entity Space"
        CE1["traceRouter"]
        CE2["observationsRouter"]
        CE3["scoresRouter"]
        CE4["sessionRouter"]
        CE5["datasetRouter"]
        CE6["promptRouter"]
        CE7["modelRouter"]
        CE8["dashboardRouter"]
        CE9["automationsRouter"]
        CE10["monitorsRouter"]
        CE11["skillRouter"]
    end
    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
    NC4 --> CE4
    NC5 --> CE5
    NC6 --> CE6
    NC7 --> CE7
    NC8 --> CE8
    NC9 --> CE9
    NC10 --> CE10
    NC11 --> CE11
```

Sources: [web/src/server/api/root.ts:78-113]()

---

## Core Domain Subsystems

The primary domain entities and their management responsibilities are organized into the following subsystems. For comprehensive details, follow the respective child pages.

| Subsystem | Primary Code References | Description |
|---|---|---|
| Traces & Observations | `traceRouter`, `observationsRouter` | Execution trace models, observation types (`SPAN`, `GENERATION`, `EVENT`, `TOOL`), hierarchical trees, and cost aggregation. See [Traces & Observations](#9.1). |
| Scores & Scoring | `scoresRouter`, `scoreConfigsRouter` | Score definitions, `ScoreConfig`, sources, annotations, and aggregation. See [Scores & Scoring](#9.2). |
| Sessions & Users | `sessionRouter`, `userRouter` | Session grouping of traces, user tracking, metadata, and session-level metrics. See [Sessions & Users](#9.3). |
| Datasets & Experiments | `datasetRouter`, `experimentsRouter` | Dataset item versioning, runs, compare views, and experiment tracking. See [Datasets & Experiments](#9.4). |
| Prompts & Templates | `promptRouter`, `llmSchemaRouter`, `llmToolRouter` | Prompt versioning, label systems, ChatPrompt vs TextPrompt, and resolution graphs. See [Prompts & Templates](#9.5). |
| Models & Pricing | `modelRouter` | Model definitions, pricing tiers, pattern matching, and automated audits. See [Models & Pricing](#9.6). |
| Dashboard & Analytics | `dashboardRouter`, `dashboardWidgetRouter` | Dashboard models, widget types, chart libraries, and filter integration. See [Dashboard & Analytics](#9.7). |
| Automation System | `automationsRouter` | Trigger, action, and automation models with webhook/Slack dispatch. See [Automation System](#9.8). |
| Monitors & Alerting | `monitorsRouter` | Threshold-based alerting, `MonitorService`, state machines, and Slack integrations. See [Monitors & Alerting](#9.9). |
| Score Analytics Dashboard | `scoreAnalyticsRouter` | Dedicated provider/hook architecture, heatmaps, and confusion matrices. See [Score Analytics Dashboard](#9.10). |
| Skills Management | `skillRouter` | Skill editor, workspace versioning, import dialogs, and CLI instructions. See [Skills Management](#9.11). |

Sources: [web/src/server/api/root.ts:78-113]()

---

## Data Flow Between API and Repository Layers

The web application layer (`web/src/server/api/routers/`) delegates domain queries to shared repository functions (`packages/shared/src/server/repositories/`). For example, `traceRouter` handles trace-related operations, `scoresRouter` manages scores, and `sessionRouter` deals with sessions [web/src/server/api/root.ts:83-83](), [web/src/server/api/root.ts:87-87](), [web/src/server/api/root.ts:104-104]().

**Diagram: Router-to-repository execution paths**

```mermaid
graph LR
    subgraph "Web Router Space (tRPC)"
        TR["traceRouter"]
        SR["scoresRouter"]
        OR["observationsRouter"]
        SSR["sessionRouter"]
        DR["datasetRouter"]
        PR["promptRouter"]
        MR["modelRouter"]
        DBR["dashboardRouter"]
        AR["automationsRouter"]
        MOR["monitorsRouter"]
        SKR["skillRouter"]
    end
    subgraph "Prisma Schema & Services"
        PS1["Trace (Prisma)"]
        PS2["Observation (Prisma)"]
        PS3["Score (Prisma)"]
        PS4["Session (Prisma)"]
        PS5["Dataset (Prisma)"]
        PS6["Prompt (Prisma)"]
        PS7["Model (Prisma)"]
        PS8["Dashboard (Prisma)"]
        PS9["Automation (Prisma)"]
        PS10["Monitor (Prisma)"]
        PS11["Skill (Prisma)"]
    end
    TR --> PS1
    SR --> PS3
    OR --> PS2
    SSR --> PS4
    DR --> PS5
    PR --> PS6
    MR --> PS7
    DBR --> PS8
    AR --> PS9
    MOR --> PS10
    SKR --> PS11
```

Sources: [web/src/server/api/root.ts:78-113](), [packages/shared/prisma/schema.prisma:113-113](), [packages/shared/prisma/schema.prisma:131-131]()

---

## Summary

The core domain features provide a robust, project-scoped abstraction over underlying storage (PostgreSQL and ClickHouse). Web routers expose type-safe tRPC endpoints while shared packages encapsulate domain-specific querying and aggregation.

For complete technical specifications, refer to the child pages:

- [Traces & Observations](#9.1)
- [Scores & Scoring](#9.2)
- [Sessions & Users](#9.3)
- [Datasets & Experiments](#9.4)
- [Prompts & Templates](#9.5)
- [Models & Pricing](#9.6)
- [Dashboard & Analytics](#9.7)
- [Automation System](#9.8)
- [Monitors & Alerting](#9.9)
- [Score Analytics Dashboard](#9.10)
- [Skills Management](#9.11)

Sources: [web/src/server/api/root.ts:78-113]()

---

