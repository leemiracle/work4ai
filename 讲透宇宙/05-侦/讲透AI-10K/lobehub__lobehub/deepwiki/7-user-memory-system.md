<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 7 User Memory System · fetched 2026-11-19 -->

# User Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmrc](.npmrc)
- [apps/cli/.npmrc](apps/cli/.npmrc)
- [apps/cli/man/man1/lh.1](apps/cli/man/man1/lh.1)
- [apps/cli/package.json](apps/cli/package.json)
- [apps/cli/pnpm-workspace.yaml](apps/cli/pnpm-workspace.yaml)
- [apps/cli/src/commands/acceptance/deprecatedVerify.test.ts](apps/cli/src/commands/acceptance/deprecatedVerify.test.ts)
- [apps/cli/src/commands/acceptance/deprecatedVerify.ts](apps/cli/src/commands/acceptance/deprecatedVerify.ts)
- [apps/cli/src/index.ts](apps/cli/src/index.ts)
- [apps/desktop/.npmrc](apps/desktop/.npmrc)
- [apps/desktop/pnpm-lock.yaml](apps/desktop/pnpm-lock.yaml)
- [apps/desktop/pnpm-workspace.yaml](apps/desktop/pnpm-workspace.yaml)
- [apps/server/src/services/document/__tests__/index.test.ts](apps/server/src/services/document/__tests__/index.test.ts)
- [apps/server/src/services/document/index.ts](apps/server/src/services/document/index.ts)
- [docs/development/database-schema.dbml](docs/development/database-schema.dbml)
- [locales/en-US/editor.json](locales/en-US/editor.json)
- [locales/zh-CN/editor.json](locales/zh-CN/editor.json)
- [packages/builtin-tool-activator/package.json](packages/builtin-tool-activator/package.json)
- [packages/builtin-tool-activator/src/systemRole.ts](packages/builtin-tool-activator/src/systemRole.ts)
- [packages/builtin-tool-creds/package.json](packages/builtin-tool-creds/package.json)
- [packages/builtin-tool-creds/src/manifest.ts](packages/builtin-tool-creds/src/manifest.ts)
- [packages/builtin-tool-creds/src/systemRole.ts](packages/builtin-tool-creds/src/systemRole.ts)
- [packages/builtin-tool-memory/package.json](packages/builtin-tool-memory/package.json)
- [packages/builtin-tool-memory/src/systemRole.ts](packages/builtin-tool-memory/src/systemRole.ts)
- [packages/builtin-tool-self-iteration/package.json](packages/builtin-tool-self-iteration/package.json)
- [packages/builtin-tool-self-iteration/src/systemRole.ts](packages/builtin-tool-self-iteration/src/systemRole.ts)
- [packages/builtin-tool-skills/package.json](packages/builtin-tool-skills/package.json)
- [packages/builtin-tool-skills/src/systemRole.ts](packages/builtin-tool-skills/src/systemRole.ts)
- [packages/database/migrations/0086_video_generation_schema.sql](packages/database/migrations/0086_video_generation_schema.sql)
- [packages/database/migrations/0109_migrate_unique_constraints.sql](packages/database/migrations/0109_migrate_unique_constraints.sql)
- [packages/database/migrations/0155_document_likes.sql](packages/database/migrations/0155_document_likes.sql)
- [packages/database/migrations/0183_project_order_and_agent_signals.sql](packages/database/migrations/0183_project_order_and_agent_signals.sql)
- [packages/database/migrations/meta/_journal.json](packages/database/migrations/meta/_journal.json)
- [packages/database/src/models/__tests__/document.test.ts](packages/database/src/models/__tests__/document.test.ts)
- [packages/database/src/models/__tests__/documentLike.test.ts](packages/database/src/models/__tests__/documentLike.test.ts)
- [packages/database/src/models/__tests__/documentTransfer.test.ts](packages/database/src/models/__tests__/documentTransfer.test.ts)
- [packages/database/src/models/document.ts](packages/database/src/models/document.ts)
- [packages/database/src/schemas/__tests__/agentSignals.test.ts](packages/database/src/schemas/__tests__/agentSignals.test.ts)
- [packages/database/src/schemas/agent.ts](packages/database/src/schemas/agent.ts)
- [packages/database/src/schemas/agentEvals.ts](packages/database/src/schemas/agentEvals.ts)
- [packages/database/src/schemas/agentInboxMessage.ts](packages/database/src/schemas/agentInboxMessage.ts)
- [packages/database/src/schemas/agentMail.ts](packages/database/src/schemas/agentMail.ts)
- [packages/database/src/schemas/agentSkill.ts](packages/database/src/schemas/agentSkill.ts)
- [packages/database/src/schemas/apiKey.ts](packages/database/src/schemas/apiKey.ts)
- [packages/database/src/schemas/asyncTask.ts](packages/database/src/schemas/asyncTask.ts)
- [packages/database/src/schemas/chatGroup.ts](packages/database/src/schemas/chatGroup.ts)
- [packages/database/src/schemas/file.ts](packages/database/src/schemas/file.ts)
- [packages/database/src/schemas/generation.ts](packages/database/src/schemas/generation.ts)
- [packages/database/src/schemas/index.ts](packages/database/src/schemas/index.ts)
- [packages/database/src/schemas/message.ts](packages/database/src/schemas/message.ts)
- [packages/database/src/schemas/project.ts](packages/database/src/schemas/project.ts)
- [packages/database/src/schemas/rag.ts](packages/database/src/schemas/rag.ts)
- [packages/database/src/schemas/rbac.ts](packages/database/src/schemas/rbac.ts)
- [packages/database/src/schemas/relations.ts](packages/database/src/schemas/relations.ts)
- [packages/database/src/schemas/session.ts](packages/database/src/schemas/session.ts)
- [packages/database/src/schemas/task.ts](packages/database/src/schemas/task.ts)
- [packages/database/src/schemas/topic.ts](packages/database/src/schemas/topic.ts)
- [packages/database/src/schemas/userMemories/index.ts](packages/database/src/schemas/userMemories/index.ts)
- [packages/database/src/utils/idGenerator.ts](packages/database/src/utils/idGenerator.ts)
- [packages/locales/src/default/editor.ts](packages/locales/src/default/editor.ts)
- [packages/prompts/package.json](packages/prompts/package.json)
- [packages/types/src/index.ts](packages/types/src/index.ts)
- [packages/types/src/project/index.ts](packages/types/src/project/index.ts)
- [patches/@upstash__qstash.patch](patches/@upstash__qstash.patch)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [src/features/EditorCanvas/InternalEditor.readonly.test.tsx](src/features/EditorCanvas/InternalEditor.readonly.test.tsx)
- [src/features/EditorCanvas/InternalEditor.test.tsx](src/features/EditorCanvas/InternalEditor.test.tsx)
- [src/features/EditorCanvas/InternalEditor.tsx](src/features/EditorCanvas/InternalEditor.tsx)
- [src/features/PageEditor/EditorCanvas/useSlashItems.test.ts](src/features/PageEditor/EditorCanvas/useSlashItems.test.ts)
- [src/features/PageEditor/EditorCanvas/useSlashItems.tsx](src/features/PageEditor/EditorCanvas/useSlashItems.tsx)

</details>



The User Memory System in LobeHub is a background processing pipeline designed to extract and persist long-term user memories from conversation data. It processes chat content to generate structured memory artifacts organized into five distinct layers, enabling AI agents to retain a personalized and persistent understanding of the user across sessions and conversations.

This page provides a high-level overview of the User Memory System architecture, the core concepts of the five memory layers, and their integration within the larger LobeHub ecosystem. Detailed implementation and configuration information is found in the child pages:
- [Memory Storage and Extraction](#7.1)
- [Memory Configuration and Observability](#7.2)

---

## Architecture Overview

The User Memory System orchestrates asynchronous workflows that extract memory items from user conversations stored in the database. The system uses Upstash Workflow and QStash queue services to manage scalable, distributed execution with retries and progress tracking.

At the heart of the extraction process is the `MemoryExtractionExecutor` service class, which processes conversation topics and divides memory data into five layers based on predefined classification enums (`LayersEnum`). Extracted memories are persisted in the database, and overall user persona information is continuously updated to reflect the user's style and preferences.

The memory extraction workflow is tracked via database tables which record task progress states and error counts for observability and diagnostics.

### Bridging Conceptual and Code Entities

The following diagram illustrates the connection from natural language concepts about user memory to the concrete code entities and infrastructure components within LobeHub:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UC["User Conversation Data"]
        LM["Long-term Memory Items"]
        UP["User Persona and Preferences"]
    end

    subgraph "Code Entity Space"
        direction TB
        Topics["topics (DB Table: packages/database/src/schemas/topic.ts)"]
        Executor["MemoryExtractionExecutor (Service Class)"]
        Layers["LayersEnum (Activity, Context, Experience, Identity, Preference)"]
        Memories["user_memories (DB Table: packages/database/src/schemas/userMemories/index.ts)"]
        Persona["UserPersonaService (Service Class)"]
        AsyncTask["async_tasks (DB Table: packages/database/src/schemas/asyncTask.ts)"]
    end

    subgraph "Infrastructure Layer"
        Workflow["Upstash Workflow / QStash Queue"]
    end

    UC -- "stored in" --> Topics
    Topics -- "processed by" --> Executor
    Executor -- "classifies as" --> Layers
    Layers -- "persists memories" --> Memories
    Memories -- "updates" --> Persona
    Executor -. "orchestrated by" --> Workflow
    Workflow -- "progress tracked in" --> AsyncTask
```

This diagram helps developers link abstract concepts like user conversation and memory layers to concrete database tables, service classes, and workflow orchestration seen in the codebase.

**Sources:**  
- [packages/database/src/schemas/topic.ts:27-121]()  
- [packages/database/src/schemas/asyncTask.ts:1-15]()  

---

## The Five Layers of User Memory

LobeHub groups extracted memory data into five thematic layers, each representing a different aspect of the user's interactions and context:

| Layer       | Code Symbol            | Description                                                                                       |
|-------------|-----------------------|-------------------------------------------------------------------------------------------------|
| Activity    | `LayersEnum.Activity`  | Captures discrete user actions, behaviors, and activity signals detected during conversations.  |
| Context     | `LayersEnum.Context`   | Contains environmental and situational information relevant to user interactions.               |
| Experience  | `LayersEnum.Experience` | Records significant events, milestones, and past interactions referenced by the user.           |
| Identity    | `LayersEnum.Identity`  | Holds personal identity attributes such as name, roles, and demographic data.                   |
| Preference  | `LayersEnum.Preference`| Stores user preferences including likes, dislikes, and AI instruction overrides.                |

All memory records are persisted in the `user_memories` table with metadata that enables efficient querying and filtering by layer and user context.

For full technical details about the data schemas, enumerations, and memory extraction class implementation, see the child page: [Memory Storage and Extraction](#7.1).

**Sources:**  
- [packages/database/src/schemas/userMemories/index.ts:1-10]()  

---

## Memory Processing Pipeline

The memory extraction process is implemented as an asynchronous, scalable workflow to avoid impact on frontend responsiveness and to handle many users and topics efficiently. This is orchestrated using the Upstash Workflow platform with QStash for queuing and retries.

### Pipeline Execution Mapping

The following diagram bridges the natural language processing stages of user memory extraction to the concrete handler functions and service classes in the codebase:

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Trigger["Scheduled Run / Hourly Trigger"]
        NL_Fanout["Per-User Conversation Scan"]
        NL_Extract["Memory Extraction & Classification"]
    end

    subgraph "Code Entity Space"
        Cron["Cron / Trigger Source"]
        Hourly["hourlyWorkflowHandler (Service)"]
        Users["processUsersHandler (Service)"]
        UserTopics["processUserTopicsHandler (Service)"]
        Topic["processTopicHandler (Service)"]
        Executor["MemoryExtractionExecutor (Service Class)"]
        TaskModel["async_tasks (DB Table)"]
    end

    NL_Trigger --> Cron
    Cron --> Hourly
    Hourly --> Users
    Users --> UserTopics
    UserTopics --> Topic
    Topic --> Executor
    Executor --> TaskModel
```

### Key Components

- **`MemoryExtractionExecutor`**: Service class that uses AI models to parse conversations and produce JSON-formatted memory artifacts for each of the five layers.
- **Upstash Workflow and QStash Queue**: External services that manage the distributed stateful execution, retries, and scaling for memory extraction tasks.
- **`async_tasks` Table**: Database table used for tracking extraction task statuses, progress counts, errors, and timestamps.
- **`topics` Table Metadata**: Each chat topic stores extraction status in the `metadata.userMemoryExtractStatus` field to prevent redundant processing [packages/database/src/schemas/topic.ts:116-120]().

The memory extraction pipeline allows for detailed processing of conversation data without blocking user interaction, and supports continuous incremental updates as new conversations accumulate.

For detailed workflow code, task management, and extraction logic, see the child page: [Memory Storage and Extraction](#7.1).

**Sources:**  
- [packages/database/src/schemas/topic.ts:116-120]()  
- [packages/database/src/schemas/asyncTask.ts:1-15]()  

---

## Configuration and Observability

The User Memory System supports flexible configuration and observability features:

- **Model Roles**: Different AI models can be selected separately for Gatekeeper filtering and Layer Extractor roles, allowing optimized settings per extraction stage.
- **Agent Configuration**: Memory extraction can be toggled on or off per agent via their `chatConfig` settings stored in the `agents` table [packages/database/src/schemas/agent.ts:103]().
- **UI Controls**: User memory enabled state and related parameters are exposed in the agent configuration UI for adjustment.
- **Instrumentation**: The entire extraction pipeline is instrumented using OpenTelemetry (OTEL) to collect latencies, token usage, and error metrics.
- **Monitoring Dashboards**: Grafana dashboards visualize memory extraction workflow performance, helping identify issues or bottlenecks.

For comprehensive information about configuration options and monitoring setup, refer to the child page: [Memory Configuration and Observability](#7.2).

**Sources:**  
- [packages/database/src/schemas/agent.ts:84-133]()  

---

## Summary and Next Steps

This page gave a concise overview of the User Memory System’s purpose, architecture, memory layer model, asynchronous extraction pipeline, and configuration/observability features within LobeHub.

To dive deeper into the technical details, please consult the following child pages:

- [Memory Storage and Extraction](#7.1) — Covers data models, executor class, workflow orchestration, and persistence details.  
- [Memory Configuration and Observability](#7.2) — Describes agent memory settings UI, configuration, builtin memory tool, and telemetry dashboard integration.  

Together, these pages provide developers with a full understanding of how LobeHub processes conversation data into long-term, structured user memories.

---

**Sources:**  
- [packages/database/src/schemas/topic.ts:27-121]()  
- [packages/database/src/schemas/userMemories/index.ts:1-10]()  
- [packages/database/src/schemas/asyncTask.ts:1-15]()  
- [packages/database/src/schemas/agent.ts:84-133]()

---

