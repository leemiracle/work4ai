<!-- source: DeepWiki mcp.deepwiki.com · repo triggerdotdev/trigger.dev · page 3 Trigger.dev SDK · fetched 2026-11-16 -->

# Trigger.dev SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webapp/app/utils/runReadAuthorization.test.ts](apps/webapp/app/utils/runReadAuthorization.test.ts)
- [apps/webapp/app/utils/runReadAuthorization.ts](apps/webapp/app/utils/runReadAuthorization.ts)
- [internal-packages/rbac/src/ability.test.ts](internal-packages/rbac/src/ability.test.ts)
- [packages/build/CHANGELOG.md](packages/build/CHANGELOG.md)
- [packages/build/package.json](packages/build/package.json)
- [packages/cli-v3/CHANGELOG.md](packages/cli-v3/CHANGELOG.md)
- [packages/cli-v3/package.json](packages/cli-v3/package.json)
- [packages/core/CHANGELOG.md](packages/core/CHANGELOG.md)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/v3/apiClientManager/index.ts](packages/core/src/v3/apiClientManager/index.ts)
- [packages/core/src/v3/index.ts](packages/core/src/v3/index.ts)
- [packages/core/src/v3/runMetadata/index.ts](packages/core/src/v3/runMetadata/index.ts)
- [packages/core/src/v3/runMetadata/manager.ts](packages/core/src/v3/runMetadata/manager.ts)
- [packages/core/src/v3/runMetadata/noopManager.ts](packages/core/src/v3/runMetadata/noopManager.ts)
- [packages/core/src/v3/runMetadata/types.ts](packages/core/src/v3/runMetadata/types.ts)
- [packages/core/src/v3/runToken.ts](packages/core/src/v3/runToken.ts)
- [packages/core/src/v3/schemas/index.ts](packages/core/src/v3/schemas/index.ts)
- [packages/core/src/v3/schemas/query.ts](packages/core/src/v3/schemas/query.ts)
- [packages/core/src/v3/utils/globals.ts](packages/core/src/v3/utils/globals.ts)
- [packages/core/src/v3/workers/index.ts](packages/core/src/v3/workers/index.ts)
- [packages/react-hooks/CHANGELOG.md](packages/react-hooks/CHANGELOG.md)
- [packages/react-hooks/package.json](packages/react-hooks/package.json)
- [packages/react-hooks/src/hooks/useApiClient.ts](packages/react-hooks/src/hooks/useApiClient.ts)
- [packages/rsc/CHANGELOG.md](packages/rsc/CHANGELOG.md)
- [packages/rsc/package.json](packages/rsc/package.json)
- [packages/trigger-sdk/CHANGELOG.md](packages/trigger-sdk/CHANGELOG.md)
- [packages/trigger-sdk/package.json](packages/trigger-sdk/package.json)
- [packages/trigger-sdk/src/v3/auth.test.ts](packages/trigger-sdk/src/v3/auth.test.ts)
- [packages/trigger-sdk/src/v3/auth.ts](packages/trigger-sdk/src/v3/auth.ts)
- [packages/trigger-sdk/src/v3/index.ts](packages/trigger-sdk/src/v3/index.ts)
- [packages/trigger-sdk/src/v3/query.ts](packages/trigger-sdk/src/v3/query.ts)

</details>



The Trigger.dev SDK (`@trigger.dev/sdk`) is the primary developer-facing library designed to enable developers to define background tasks, trigger their execution, and integrate advanced capabilities such as AI chat agents, real-time streams, and telemetry instrumentation [packages/trigger-sdk/package.json:2-4](). It serves as the bridge connecting user code with the Trigger.dev platform by exposing a comprehensive API surface that encompasses task lifecycle management, runtime validation, scheduling, telemetry, and frontend integration.

This page provides a high-level overview of the SDK's key functionalities and its role within the overall platform. Detailed technical documentation for each sub-topic is available on its respective child page.

---

## Package Structure and Exports

The SDK is published as the `@trigger.dev/sdk` package and is implemented with ES Modules support and CommonJS compatibility [packages/trigger-sdk/package.json:14-15](). It depends on the `@trigger.dev/core` package for shared APIs, types, runtime logic, and schema validation [packages/trigger-sdk/package.json:87](). The SDK exports multiple modules to encapsulate different functionalities, including core task APIs, AI workflows, chat interfaces, and skill runtimes [packages/trigger-sdk/package.json:29-40]().

Developers can selectively import from these submodules to incorporate only the required features in their projects.

### Figure 1: SDK Module Export Mapping

```mermaid
graph TB
  subgraph NaturalLanguageSpace
    SDKIntent["SDK Exports and Modules"]
  end

  subgraph CodeEntitySpace
    v3Index["packages/trigger-sdk/src/v3/index.ts"]
    aiFile["packages/trigger-sdk/src/v3/ai.ts"]
    chatFile["packages/trigger-sdk/src/v3/chat.ts"]
    coreIndex["packages/core/src/v3/index.ts"]
  end

  SDKIntent --> v3Index
  SDKIntent --> aiFile
  SDKIntent --> chatFile
  v3Index --> coreIndex
```

Sources: [packages/trigger-sdk/package.json:29-40](), [packages/core/package.json:33-65]()

---

## Task Definition API

At the core of the SDK is the declarative API for background task definition via the `task()` function. This API abstracts the creation of background jobs that can handle asynchronous workloads, state tracking, and automatic retries.

Tasks are defined with rich configuration including input validation with Zod schemas, machine presets for execution behaviors, concurrency controls (including named limits and `perKey` caps), and lifecycle event hooks [packages/react-hooks/CHANGELOG.md:77-96](). The task definitions are internally managed and validated by the underlying packages [packages/trigger-sdk/package.json:2-87]().

This design enables strong typing, validation enforcement, and integration with the platform’s stateful run engine.

For details, see [Task Definition API](#3.1).

### Figure 2: Task Registration and Execution Pipeline

```mermaid
graph LR
  subgraph NaturalLanguageSpace
    UserTaskDef["Define Task and AI Agents"]
  end

  subgraph CodeEntitySpace
    TF["packages/trigger-sdk/src/v3/index.ts"]
    AF["packages/trigger-sdk/src/v3/ai.ts"]
    RC["packages/core/src/v3/workers/index.ts"]
    WC["packages/core/src/v3/runEngineWorker/index.ts"]
  end

  UserTaskDef --> TF
  UserTaskDef --> AF
  TF --> RC
  AF --> RC
  RC --> WC
```

Sources: [packages/trigger-sdk/package.json:31-33](), [packages/core/package.json:58-60]()

---

## Task Triggering and Scheduling

After task definitions, the SDK provides `trigger()`, `batchTrigger()`, and `runs.replay()` functions to initiate and manage task executions either individually, in bulk, or replaying with modified options. These APIs manage payload serialization, large data offloading, concurrency keying, and debounce mechanisms.

Additionally, the SDK supports cron-based scheduling through `schedules.task()`, enabling declarative time-based triggers.

For details, see [Task Triggering and Scheduling](#3.2).

Sources: [packages/trigger-sdk/package.json:2-87]()

---

## CLI Tools

The Trigger.dev CLI (`trigger` executable) is the command-line tool offering developers commands for local development (`trigger dev`), deployment (`trigger deploy`), authentication (`trigger login`), and project management [packages/cli-v3/package.json:34-36]().

Implemented in the `cli-v3` package, the CLI tightly integrates with the SDK and platform APIs to streamline development workflows, perform build steps, and facilitate deployment with build extensions. The CLI also hosts a Model Context Protocol (MCP) server to support AI integration and assist coding agents [packages/cli-v3/package.json:15-15]().

For details, see [CLI Tools](#3.3).

Sources: [packages/cli-v3/package.json:15-36]()

---

## Lifecycle Hooks

Within task definitions, developers can specify lifecycle hooks to respond to various task execution events, including `onStartAttempt`, `onSuccess`, `onFailure`, `onComplete`, and `onCancel`.

These hook handlers integrate with the core execution engine which orchestrates run processing and state transitions, providing access to context and cancellation signals.

For details, see [Lifecycle Hooks](#3.4).

Sources: [packages/core/package.json:58-65]()

---

## Build Extensions

The SDK can be augmented with build extensions provided in the `@trigger.dev/build` package [packages/build/package.json:2-13](). These extensions customize packaging and deployment by adding Prisma support (`prismaExtension`), synchronizing environment variables with support for secrets [packages/build/CHANGELOG.md:204-206](), bundling support for browser automation tools like Playwright and Puppeteer [packages/build/package.json:35-36](), audio waveform processing [packages/build/package.json:33-33](), and language support extensions [packages/build/package.json:34-34]().

For details, see [Build Extensions](#3.5).

Sources: [packages/build/package.json:27-38](), [packages/build/CHANGELOG.md:204-206]()

---

## Frontend Integration

The `@trigger.dev/react-hooks` package provides React hooks to enable integration of Trigger.dev tasks and runs into frontend applications [packages/react-hooks/package.json:2-26](). Key hooks include `useRealtimeRun`, `useRealtimeStream`, and `useSessionStream` for streaming live feedback and side channels [packages/react-hooks/CHANGELOG.md:147-158]().

For details, see [Frontend Integration](#3.6).

Sources: [packages/react-hooks/package.json:2-42](), [packages/react-hooks/CHANGELOG.md:147-158]()

---

## OpenTelemetry Integration

The SDK supports OpenTelemetry instrumentation out of the box, leveraging `@opentelemetry/api` for tracing and metrics [packages/trigger-sdk/package.json:85-86](). Key features include automatic span creation per run attempt, external trace propagation, custom metrics configuration, and configurable telemetry capturing with context propagation.

For details, see [OpenTelemetry Integration](#3.7).

Sources: [packages/trigger-sdk/package.json:85-89]()

---

## Realtime Streams

Trigger.dev offers a powerful stream abstraction for bidirectional communication between tasks and external clients. The SDK defines `streams.input<T>()` to declare strongly typed input streams that tasks can consume, alongside named output streams and side channels created via session and metadata APIs [packages/react-hooks/CHANGELOG.md:147-158]().

For details, see [Realtime Streams](#3.8).

Sources: [packages/trigger-sdk/package.json:2-87](), [packages/react-hooks/CHANGELOG.md:147-158]()

---

## AI Chat and Agent Sessions

The SDK includes advanced facilities for durable, multi-turn AI conversations powered by the `chat.agent()` API. Features include session lifecycle management, session-scoped concurrency and named limits (`concurrencyKey`) [packages/react-hooks/CHANGELOG.md:77-96](), transcript storage adapters, Agent Skills integration via `skills.define()` [packages/build/CHANGELOG.md:235-245](), and session compaction.

For details, see [AI Chat and Agent Sessions](#3.9).

Sources: [packages/trigger-sdk/package.json:2-87](), [packages/build/CHANGELOG.md:235-245]()

---

## Framework and Platform Integrations

Trigger.dev provides dedicated packages and guides to seamlessly embed background jobs and realtime features into external frameworks and platforms such as Convex, Python runtimes, Slack, Linear, Next.js, Supabase, and Bun [packages/cli-v3/package.json:27-28]().

For details, see [Framework and Platform Integrations](#3.10).

Sources: [packages/cli-v3/package.json:27-28]()

---

# Summary Diagram of SDK Relations

```mermaid
graph LR
  subgraph NaturalLanguageSpace
    User["Developer"]
    TaskDef["DefineTasks"]
    Trigger["TriggerExecution"]
    CLI["UseCLITools"]
    Hooks["ImplementLifecycleHooks"]
    Extensions["AddBuildExtensions"]
    Frontend["IntegrateFrontend"]
    Telemetry["ConfigureTelemetry"]
    Streams["UseRealtimeStreams"]
    AIChat["BuildAIAgents"]
  end

  subgraph CodeEntitySpace
    SDK["@trigger.dev/sdk"]
    CORE["@trigger.dev/core"]
    CLI_PKG["packages/cli-v3"]
    BUILD_EXT["packages/build"]
    REACT_HOOKS["packages/react-hooks"]
    TASK_FN["packages/trigger-sdk/src/v3/index.ts"]
    CHAT_AGENT["packages/trigger-sdk/src/v3/chat.ts"]
    TASK_EXEC["packages/core/src/v3/workers/index.ts"]
  end

  User -->|Defines| TaskDef
  User -->|Triggers| Trigger
  User -->|Commands| CLI
  User -->|Hooks| Hooks
  User -->|Extends| Extensions
  User -->|Integrates| Frontend
  User -->|Observes| Telemetry
  User -->|Streams| Streams
  User -->|Chats| AIChat

  TaskDef -->|Uses| TASK_FN
  Trigger -->|Uses| TASK_FN
  Hooks -->|ManagedBy| TASK_EXEC
  AIChat -->|ImplementedIn| CHAT_AGENT
  Extensions -->|ProvidedBy| BUILD_EXT
  CLI -->|ImplementedIn| CLI_PKG
  Frontend -->|ImplementedIn| REACT_HOOKS
  SDK -->|DependsOn| CORE
  SDK -->|Exports| TASK_FN
```

Sources: Aggregated from all cited files and changelogs.

---

For detailed technical documentation and API references, explore the following child pages:

- [Task Definition API](#3.1) — Document the task() function, schema validation, machine presets, and configuration options
- [Task Triggering and Scheduling](#3.2) — Explain trigger(), batchTrigger(), schedules.task(), and query.execute()
- [CLI Tools](#3.3) — Document the trigger CLI commands (dev, deploy, login, init), their options and workflows
- [Lifecycle Hooks](#3.4) — Explain onStartAttempt, onSuccess, onFailure, onComplete, onCancel and middleware hooks
- [Build Extensions](#3.5) — Document build extensions like prismaExtension, syncVercelEnvVars, playwright, and the Python runtime extension
- [Frontend Integration](#3.6) — Explain React hooks (useRealtimeRun, streams hooks) for frontend integration
- [OpenTelemetry Integration](#3.7) — Document SDK OpenTelemetry instrumentation, external traces, custom metrics, and telemetry configuration
- [Realtime Streams](#3.8) — Explain streams.input<T>(), metadata.streams.create(), and stream-based patterns
- [AI Chat and Agent Sessions](#3.9) — Document chat.agent() durable multi-turn AI conversations, transports, compaction, transcript storage, and the dashboard agent
- [Framework and Platform Integrations](#3.10) — Document the convex, python, slack, and linear packages plus framework guides (Next.js, Supabase, Bun) that integrate Trigger.dev into other platforms

---

