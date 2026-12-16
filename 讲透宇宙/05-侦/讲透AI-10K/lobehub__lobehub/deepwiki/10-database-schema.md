<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 10 Database Schema · fetched 2026-11-19 -->

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/services/document/__tests__/index.test.ts](apps/server/src/services/document/__tests__/index.test.ts)
- [apps/server/src/services/document/index.ts](apps/server/src/services/document/index.ts)
- [docs/development/database-schema.dbml](docs/development/database-schema.dbml)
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
- [packages/types/src/index.ts](packages/types/src/index.ts)
- [packages/types/src/project/index.ts](packages/types/src/project/index.ts)

</details>



LobeHub uses a PostgreSQL database managed with **Drizzle ORM** to store persistent data related to conversations, agents, files, user management, and workflows. The schema is designed for multi-tenant workspace support, scalable AI interaction tracking, multi-model conversations, and a sophisticated Retrieval-Augmented Generation (RAG) pipeline.

## Architecture Overview

The database is centralized within the `packages/database` package. It contains comprehensive schema definitions, entity relationships, and model layer implementations [packages/database/src/schemas/index.ts:1-56]().

The schema is logically partitioned into the following domains:

- **Conversation Management**: Hierarchical conversation entities from Sessions to Messages, supporting threads, multi-model message groups, and conversation flow.
- **Agent and Group System**: Storing AI agents' configuration, profiles, multi-agent chat groups, and scheduled cron jobs.
- **File and Knowledge Base Management**: Handling files metadata, parsed documents, chunking, embeddings, and knowledge base groupings for RAG.
- **Verification, Evaluation and Tasks**: Tables for criteria, rubrics, evaluation runs, async background tasks, and user acceptance tracking.
- **Authentication and User Management**: User profiles, external authentication providers, role-based access control (RBAC), API keys, and user-specific settings.
- **Database Migrations Tooling**: Versioned SQL migrations managed by Drizzle Kit, including a migration journal and DBML schema visualizations.

### High-Level Entity Relationship Diagram

```mermaid
erDiagram
    users ||--o{ workspaces : "owns"
    workspaces ||--o{ sessions : "contains"
    sessions ||--o{ topics : "contains"
    topics ||--o{ threads : "organizes"
    topics ||--o{ messages : "contains"
    agents ||--o{ sessions : "participates"
    agents ||--o{ agents_knowledge_bases : "uses"
    knowledge_bases ||--o{ documents : "contains"
    documents ||--o{ chunks : "fragmented_into"
    messages ||--o{ message_groups : "belongs_to"
    agents ||--o{ agent_cron_jobs : "executes"
```

Sources: [packages/database/src/schemas/relations.ts:1-43](), [docs/development/database-schema.dbml:1-190]()

### Conversation and Agent Subsystems to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ChatTopics["Chat Topics"]
        Messages["Messages"]
        Agents["Agents"]
    end

    subgraph "CodeEntitySpace"
        topicSchema["packages/database/src/schemas/topic.ts"]
        messageSchema["packages/database/src/schemas/message.ts"]
        agentSchema["packages/database/src/schemas/agent.ts"]
    end

    ChatTopics --> topicSchema
    Messages --> messageSchema
    Agents --> agentSchema
```

Sources: [packages/database/src/schemas/index.ts:1-68](), [packages/database/src/schemas/topic.ts:27-121]()

### Knowledge Base and User Management Subsystems to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        KnowledgeBase["Knowledge Base"]
        VectorChunks["Vector Chunks"]
        AuthUsers["Users and Auth"]
    end

    subgraph "CodeEntitySpace"
        fileSchema["packages/database/src/schemas/file.ts"]
        ragSchema["packages/database/src/schemas/rag.ts"]
        userSchema["packages/database/src/schemas/user.ts"]
    end

    KnowledgeBase --> fileSchema
    VectorChunks --> ragSchema
    AuthUsers --> userSchema
```

Sources: [packages/database/src/schemas/index.ts:1-68](), [packages/database/src/schemas/file.ts:70-137]()

---

## Core Conversation Tables

LobeHub structures conversations hierarchically to manage context and history efficiently across sessions, topics, threads, and individual chat turns [packages/database/src/schemas/topic.ts:27-176](), [packages/database/src/schemas/message.ts:37-177]().

For detailed schema columns, constraints, and relationships, see [Core Conversation Tables](#10.1).

Sources: [packages/database/src/schemas/topic.ts:27-176](), [packages/database/src/schemas/message.ts:37-177]()

---

## Agent, Task and Operation Tables

The Agent subsystem manages AI assistants, multi-agent chat groups, tasks, and operational metadata within tables such as `agents`, `chatGroups`, and `agentCronJobs` [packages/database/src/schemas/agent.ts:36-129](), [packages/database/src/schemas/task.ts:31-142]().

For full details on foreign keys and unique constraints, see [Agent, Task and Operation Tables](#10.2).

Sources: [packages/database/src/schemas/agent.ts:36-129](), [packages/database/src/schemas/task.ts:31-142]()

---

## File and Knowledge Base Tables

The persistent knowledge management and RAG pipeline revolve around `files`, `documents`, `knowledgeBases`, `chunks`, and `embeddings` schemas [packages/database/src/schemas/file.ts:70-185](), [packages/database/src/schemas/rag.ts:1-100]().

See [File and Knowledge Base Tables](#10.3) for column definitions and document tree operations.

Sources: [packages/database/src/schemas/file.ts:70-185](), [packages/database/src/schemas/rag.ts:1-100]()

---

## Verification and Evaluation Tables

Tables supporting quality assurance, acceptance testing, and background evaluation include evaluation criteria, acceptance comments, `agentEvals`, and `asyncTasks` progress tracking [packages/database/src/schemas/asyncTask.ts:1-39](), [docs/development/database-schema.dbml:1-190]().

Please refer to [Verification and Evaluation Tables](#10.4) for details.

Sources: [packages/database/src/schemas/asyncTask.ts:1-39](), [docs/development/database-schema.dbml:1-190]()

---

## Authentication and User Management

User accounts, workspace membership, OIDC integration, and API keys are managed through tables like `users`, `user_settings`, and `apiKey` [packages/database/src/schemas/user.ts:1-50](), [packages/database/src/schemas/apiKey.ts:1-42]().

Integration includes Better Auth and auth middleware. Documentation is in [Authentication and User Management](#10.5).

Sources: [packages/database/src/schemas/user.ts:1-50](), [packages/database/src/schemas/apiKey.ts:1-42]()

---

## Database Migrations and Tooling

Schema evolution is handled by Drizzle Kit with migration journals, snapshots, ID generator conventions, and DBML schema visualizations [packages/database/migrations/meta/_journal.json:1-287](), [packages/database/src/utils/idGenerator.ts:1-59]().

For a full overview, see [Database Migrations and Tooling](#10.6).

Sources: [packages/database/migrations/meta/_journal.json:1-287](), [packages/database/src/utils/idGenerator.ts:1-59]()

---

## Natural Language to Code Entity Mapping

This table aligns user-facing concepts with the database tables and primary schema files for easier code navigation.

| Natural Language Concept | Drizzle Table Name | Primary Schema File Path |
|---|---|---|
| Agent | `agents` | [packages/database/src/schemas/agent.ts:36-129]() |
| Chat Topic | `topics` | [packages/database/src/schemas/topic.ts:27-94]() |
| Thread | `threads` | [packages/database/src/schemas/topic.ts:141-176]() |
| AI Message | `messages` | [packages/database/src/schemas/message.ts:95-177]() |
| Message Group | `messageGroups` | [packages/database/src/schemas/message.ts:37-87]() |
| Knowledge Base | `knowledgeBases` | [packages/database/src/schemas/file.ts:206-235]() |
| File | `files` | [packages/database/src/schemas/file.ts:180-198]() |
| Document | `documents` | [packages/database/src/schemas/file.ts:70-176]() |
| Background Job | `asyncTasks` | [packages/database/src/schemas/asyncTask.ts]() |
| Workspace | `workspaces` | [packages/database/src/schemas/workspace.ts]() |
| User Memory | `userMemories` | [packages/database/src/schemas/userMemories.ts]() |
| Scheduled Task | `agentCronJobs` | [packages/database/src/schemas/agentCronJob.ts:95]() |

Sources:
- [packages/database/src/schemas/index.ts:1-56]()
- [packages/database/src/schemas/agent.ts:36-129]()
- [packages/database/src/schemas/topic.ts:27-176]()
- [packages/database/src/schemas/message.ts:37-177]()
- [packages/database/src/schemas/file.ts:70-235]()
- [packages/database/migrations/meta/_journal.json:1-287]()
- [docs/development/database-schema.dbml:1-190]()
- [packages/database/src/utils/idGenerator.ts:1-59]()

---

This page provides a high-level map of the PostgreSQL schema managed by Drizzle ORM for LobeHub. Detailed information on each table's columns, indexes, relationships, and internal model uses are covered in child pages:

- See [Core Conversation Tables](#10.1) for conversation-related tables.
- See [Agent, Task and Operation Tables](#10.2) for agent and operation data.
- See [File and Knowledge Base Tables](#10.3) for content storage and RAG.
- See [Verification and Evaluation Tables](#10.4) for QA and benchmarking.
- See [Authentication and User Management](#10.5) for user access control.
- See [Database Migrations and Tooling](#10.6) for migration workflows.

---

