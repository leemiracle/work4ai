<!-- source: DeepWiki mcp.deepwiki.com · repo mastra-ai/mastra · page 2 Mastra Core and Configuration · fetched 2026-11-19 -->

# Mastra Core and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/en/docs/harness/durable-agents.mdx](docs/src/content/en/docs/harness/durable-agents.mdx)
- [docs/src/content/en/reference/agents/durable-agent.mdx](docs/src/content/en/reference/agents/durable-agent.mdx)
- [docs/src/content/en/reference/core/mastra-class.mdx](docs/src/content/en/reference/core/mastra-class.mdx)
- [packages/core/src/agent/durable/__tests__/durable-agent-execution-fence.test.ts](packages/core/src/agent/durable/__tests__/durable-agent-execution-fence.test.ts)
- [packages/core/src/agent/durable/__tests__/recover-active-runs.test.ts](packages/core/src/agent/durable/__tests__/recover-active-runs.test.ts)
- [packages/core/src/mastra/fs-agent-schedules.test.ts](packages/core/src/mastra/fs-agent-schedules.test.ts)
- [packages/core/src/mastra/index.ts](packages/core/src/mastra/index.ts)
- [packages/core/src/mastra/recover-all-durable-agents.test.ts](packages/core/src/mastra/recover-all-durable-agents.test.ts)
- [packages/core/src/mastra/scheduler-integration.test.ts](packages/core/src/mastra/scheduler-integration.test.ts)
- [packages/core/src/mastra/workers-filter.test.ts](packages/core/src/mastra/workers-filter.test.ts)
- [packages/core/src/notifications/dispatch-lazy.test.ts](packages/core/src/notifications/dispatch-lazy.test.ts)
- [packages/core/src/notifications/dispatch-snapshot-retention.test.ts](packages/core/src/notifications/dispatch-snapshot-retention.test.ts)
- [packages/core/src/notifications/workflow.ts](packages/core/src/notifications/workflow.ts)
- [packages/core/src/schedules/integration.test.ts](packages/core/src/schedules/integration.test.ts)
- [packages/core/src/schedules/schedules.ts](packages/core/src/schedules/schedules.ts)
- [packages/core/src/storage/domains/schedules/__tests__/inmemory.test.ts](packages/core/src/storage/domains/schedules/__tests__/inmemory.test.ts)
- [packages/core/src/storage/domains/schedules/base.ts](packages/core/src/storage/domains/schedules/base.ts)
- [packages/core/src/worker/workers/scheduler-worker.ts](packages/core/src/worker/workers/scheduler-worker.ts)
- [packages/core/src/workflows/evented/workflow-event-processor/dispatch.test.ts](packages/core/src/workflows/evented/workflow-event-processor/dispatch.test.ts)
- [packages/core/src/workflows/scheduler/definition-hash.test.ts](packages/core/src/workflows/scheduler/definition-hash.test.ts)
- [packages/core/src/workflows/scheduler/definition-hash.ts](packages/core/src/workflows/scheduler/definition-hash.ts)
- [packages/core/src/workflows/scheduler/index.ts](packages/core/src/workflows/scheduler/index.ts)
- [packages/core/src/workflows/scheduler/scheduler.test.ts](packages/core/src/workflows/scheduler/scheduler.test.ts)
- [packages/core/src/workflows/scheduler/scheduler.ts](packages/core/src/workflows/scheduler/scheduler.ts)
- [packages/core/src/workflows/scheduler/types.ts](packages/core/src/workflows/scheduler/types.ts)
- [stores/_test-utils/src/domains/schedules/index.ts](stores/_test-utils/src/domains/schedules/index.ts)
- [stores/libsql/src/storage/domains/schedules/index.test.ts](stores/libsql/src/storage/domains/schedules/index.test.ts)
- [stores/libsql/src/storage/domains/schedules/index.ts](stores/libsql/src/storage/domains/schedules/index.ts)
- [stores/pg/src/storage/domains/schedules/index.ts](stores/pg/src/storage/domains/schedules/index.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of the `Mastra` class, its configuration system, and its core abstractions, which together form the central orchestration layer for Mastra applications [packages/core/src/mastra/index.ts:109-120](). The `Mastra` instance acts as a dependency injection container and registry that wires together agents, workflows, tools, memory systems, and storage adapters [packages/core/src/mastra/index.ts:69-85](). 

This is a **PARENT page**. Detailed technical breakdowns of configuration schemas, initialization parameters, tenant isolation, and dynamic runtime context are delegated to child pages:
- For comprehensive configuration properties and initialization options, see [Configuration Schema and Options](#2.1).
- For tenant isolation, dynamic agent configuration, and authorization rules, see [RequestContext and Dynamic Configuration](#2.2).

Sources: [packages/core/src/mastra/index.ts:69-120]()

---

## The Mastra Class and Application Lifecycle

The `Mastra` class serves as the primary entry point for constructing and running AI applications [packages/core/src/mastra/index.ts:109-120](). It coordinates initialization, validation, registration, and runtime orchestration across the framework. 

During initialization, the container sets up internal event systems, context storage, logging adapters [packages/core/src/mastra/index.ts:21-41](), and background task infrastructure such as the `SchedulerWorker` and `OrchestrationWorker` [packages/core/src/mastra/index.ts:90-91](). At runtime, it provides a stable registry that the server layer queries to handle HTTP endpoints and background execution.

### Runtime Component to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language / System Space"
        CoreApp["Mastra Application"]
        StorageSystem["Persistence Store"]
        TaskWorker["Background Workers"]
    end

    subgraph "Code Entity Space"
        MastraInst["class Mastra"]
        CompositeStore["type MastraCompositeStore"]
        SchedWorker["class SchedulerWorker"]
        OrchWorker["class OrchestrationWorker"]
    end

    CoreApp -.-> MastraInst
    StorageSystem -.-> CompositeStore
    TaskWorker -.-> SchedWorker
    TaskWorker -.-> OrchWorker

    MastraInst --> CompositeStore
    MastraInst --> SchedWorker
    MastraInst --> OrchWorker
```

Sources: [packages/core/src/mastra/index.ts:109-120](), [packages/core/src/mastra/index.ts:69-87](), [packages/core/src/mastra/index.ts:90-91]()

---

## Configuration Architecture

The configuration system governs how a Mastra instance is set up, linking top-level definitions to underlying classes and TypeScript types [packages/core/src/mastra/index.ts:114-130](). It accepts configurations for agents, workflows, tools, storage engines, vector databases, and logging utilities, ensuring end-to-end type safety across packages [packages/core/src/mastra/index.ts:41-85]().

### Configuration to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language / Config Space"
        ConfigArg["Config Interface"]
        AgentsField["agents option"]
        WorkflowsField["workflows option"]
        StorageField["storage option"]
    end

    subgraph "Code Entity Space"
        MastraConfig["interface Config"]
        AgentClass["class Agent"]
        WorkflowClass["class Workflow"]
        StoreType["type MastraCompositeStore"]
    end

    ConfigArg -.-> MastraConfig
    AgentsField -.-> AgentClass
    WorkflowsField -.-> WorkflowClass
    StorageField -.-> StoreType

    MastraConfig --> AgentsField
    MastraConfig --> WorkflowsField
    MastraConfig --> StorageField
```

For detailed information on configuration schemas, optional initialization parameters, and build-time options, see [Configuration Schema and Options](#2.1).

Sources: [packages/core/src/mastra/index.ts:114-130](), [packages/core/src/mastra/index.ts:41-85]()

---

## Request Context and Dynamic Configuration

Mastra utilizes a modular context architecture centered around `RequestContext` to manage runtime data, environment overrides, and tenant-specific configurations without modifying static definitions [docs/src/content/en/docs/server/request-context.mdx:10-14](). 

This mechanism enables dynamic behavior such as injecting tenant-specific credentials, scoping memory threads and resources, and enforcing runtime authorization rules as requests pass through the server layer and execution loop.

```mermaid
graph LR
    subgraph "Execution Request"
        HTTPReq["HTTP Request / API Call"]
        ReqCtx["class RequestContext"]
    end

    subgraph "Dynamic Entity Space"
        AgentExec["Agent Execution"]
        MemoryScope["Thread & Resource Scoping"]
        TenantIsolation["Tenant Isolation"]
    end

    HTTPReq --> ReqCtx
    ReqCtx --> AgentExec
    ReqCtx --> MemoryScope
    ReqCtx --> TenantIsolation
```

For detailed documentation on how to use `RequestContext` for tenant isolation and runtime modifications, see [RequestContext and Dynamic Configuration](#2.2).

Sources: [docs/src/content/en/docs/server/request-context.mdx:10-14](), [packages/core/src/mastra/index.ts:109-112]()

---

