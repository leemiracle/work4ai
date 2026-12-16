<!-- source: DeepWiki mcp.deepwiki.com · repo vxcontrol/pentagi · page 13 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [backend/cmd/installer/processor/docker.go](backend/cmd/installer/processor/docker.go)
- [backend/cmd/installer/wizard/controller/controller.go](backend/cmd/installer/wizard/controller/controller.go)
- [backend/cmd/installer/wizard/locale/locale.go](backend/cmd/installer/wizard/locale/locale.go)
- [backend/cmd/installer/wizard/models/docker_form.go](backend/cmd/installer/wizard/models/docker_form.go)
- [backend/cmd/installer/wizard/models/server_settings_form.go](backend/cmd/installer/wizard/models/server_settings_form.go)
- [backend/docs/config.md](backend/docs/config.md)
- [backend/docs/docker.md](backend/docs/docker.md)
- [backend/docs/installer/installer-troubleshooting.md](backend/docs/installer/installer-troubleshooting.md)
- [backend/pkg/config/config.go](backend/pkg/config/config.go)
- [backend/pkg/config/config_test.go](backend/pkg/config/config_test.go)
- [backend/pkg/controller/assistant.go](backend/pkg/controller/assistant.go)
- [backend/pkg/controller/flow.go](backend/pkg/controller/flow.go)
- [backend/pkg/database/converter/converter.go](backend/pkg/database/converter/converter.go)
- [backend/pkg/database/querier.go](backend/pkg/database/querier.go)
- [backend/pkg/docker/client.go](backend/pkg/docker/client.go)
- [backend/pkg/docker/client_test.go](backend/pkg/docker/client_test.go)
- [backend/pkg/graph/generated.go](backend/pkg/graph/generated.go)
- [backend/pkg/graph/model/models_gen.go](backend/pkg/graph/model/models_gen.go)
- [backend/pkg/graph/resolver.go](backend/pkg/graph/resolver.go)
- [backend/pkg/graph/schema.graphqls](backend/pkg/graph/schema.graphqls)
- [backend/pkg/graph/schema.resolvers.go](backend/pkg/graph/schema.resolvers.go)
- [backend/pkg/server/services/graphql.go](backend/pkg/server/services/graphql.go)
- [backend/pkg/tools/terminal.go](backend/pkg/tools/terminal.go)
- [backend/pkg/tools/terminal_test.go](backend/pkg/tools/terminal_test.go)
- [backend/pkg/tools/tools.go](backend/pkg/tools/tools.go)
- [docker-compose-langfuse.yml](docker-compose-langfuse.yml)
- [docker-compose.yml](docker-compose.yml)
- [examples/guides/installation_configuration.md](examples/guides/installation_configuration.md)
- [frontend/graphql-schema.graphql](frontend/graphql-schema.graphql)
- [frontend/src/components/shared/markdown-editor/markdown-editor-code-fence.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-code-fence.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-content-integrity.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-content-integrity.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-extensions.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-extensions.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-extensions.ts](frontend/src/components/shared/markdown-editor/markdown-editor-extensions.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-inline-scan.ts](frontend/src/components/shared/markdown-editor/markdown-editor-inline-scan.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-marked.ts](frontend/src/components/shared/markdown-editor/markdown-editor-marked.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-paste.ts](frontend/src/components/shared/markdown-editor/markdown-editor-paste.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.ts](frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-test-setup.ts](frontend/src/components/shared/markdown-editor/markdown-editor-test-setup.ts)
- [frontend/src/graphql/types.ts](frontend/src/graphql/types.ts)

</details>



## Purpose and Scope
This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the PentAGI platform. It serves as a technical reference linking the high-level penetration testing domain concepts to their concrete implementations in Go packages, database schemas, React components, and container configurations.

---

## Core Domain Concepts

### Flow
A **Flow** represents a complete penetration testing campaign, execution session, or target engagement managed by PentAGI. It acts as the root container for all tasks, subtasks, agent interactions, container instances, and execution logs.
*   **Implementation**: Coordinated by the flow worker and managed via database persistence queries [backend/pkg/graph/schema.resolvers.go:35-89]().
*   **Lifecycle State**: Flows progress through states such as created, running, finished, and stopped [backend/pkg/graph/schema.resolvers.go:148-184]().
*   **Data Flow**: Initialized via the `CreateFlow` GraphQL mutation which provisions workspace resources and assigns LLM provider contexts [backend/pkg/graph/schema.resolvers.go:35-89]().

Sources: [backend/pkg/graph/schema.resolvers.go:35-89]()

### Task & Subtask
A **Task** is a high-level operational objective within a Flow (e.g., service enumeration or vulnerability assessment). A **Subtask** is a granular, atomic step executed sequentially by specialized AI agents to fulfill a Task.
*   **Hierarchy**: Flows contain Tasks, which are further broken down into ordered Subtasks.
*   **Execution**: Handled through the tool execution engines and monitored by execution limits and detectors defined in configuration [backend/docs/config.md:195-202]().

Sources: [backend/docs/config.md:195-202]()

### Provider
A **Provider** is the modular abstraction layer connecting PentAGI to external or local Large Language Model (LLM) backends (such as OpenAI, Anthropic, Ollama, Bedrock, and custom endpoints).
*   **Configuration**: Configured via environment variables [,.env.example:75-166]() and runtime provider settings managed in the database [backend/docs/config.md:130-132]().
*   **Lifecycle**: Managed by provider controller structures that handle initialization, failover, and model selection.

Sources: [.env.example:75-166](), [backend/docs/config.md:130-132]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AGI** | Penetration Testing Artificial General Intelligence. | [README.md:1-5]() |
| **Embedder** | Service translating text strings into numerical vectors for vector database storage and retrieval. | [.env.example:167-174]() |
| **Barrier Tool** | Control tools (such as completion or user prompt hooks) that govern agent loop continuation. | [backend/pkg/tools/tools.go:198-202]() |
| **ChainAST** | Abstract Syntax Tree representation used for parsing and summarizing message conversation chains. | [backend/docs/config.md:55-60]() |
| **Graphiti** | Knowledge graph client integration supporting Neo4j temporal and semantic relationship tracking. | [backend/docs/config.md:85-89]() |
| **Langfuse** | Observability and analytics platform for LLM trace collection, cost tracking, and observation scoring. | [backend/docs/config.md:94-98]() |
| **OTEL** | OpenTelemetry collector stack used for system-wide metrics, logging, and distributed tracing. | [.env.example:43-52]() |
| **PGVector** | PostgreSQL extension enabling vector similarity searches for long-term agent memory and document retrieval. | [.env.example:27-28]() |
| **Reflector** | Specialized validation routine or agent behavior pattern ensuring LLM tool calls adhere strictly to required schemas. | [backend/pkg/tools/tools.go:194-203]() |

Sources: [README.md:1-5](), [.env.example:27-52](), [.env.example:167-174](), [backend/docs/config.md:55-60](), [backend/docs/config.md:85-98](), [backend/pkg/tools/tools.go:194-203]()

---

## System Architecture Mapping

The following diagram bridges the high-level penetration testing domain concepts to their corresponding backend Go entity structures and execution executors.

### Workflow Entity Mapping
"Mapping penetration testing domains to backend Go structures"

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserGoal["UserObjective"]
        Campaign["PenetrationTestingCampaign"]
        Step["ActionableStep"]
    end

    subgraph "Code_Entity_Space"
        FlowEntity["database.Flow"]
        TaskEntity["database.Task"]
        SubtaskEntity["database.Subtask"]
    end

    subgraph "Execution_Logic"
        FlowExec["tools.flowToolsExecutor"]
        ContextExec["tools.ContextToolsExecutor"]
    end

    UserGoal -->|"Initiates"| FlowEntity
    Campaign -->|"Orchestrates"| TaskEntity
    Step -->|"ExecutedBy"| SubtaskEntity

    FlowEntity -->|"Uses"| FlowExec
    SubtaskEntity -->|"ContextVia"| ContextExec
```

Sources: [backend/pkg/graph/schema.resolvers.go:35-89](), [backend/pkg/tools/tools.go:166-204]()

---

## Security & Identity Terms

### API Token
A cryptographically secure Bearer token used for programmatic access to the REST and GraphQL APIs, decoupled from browser session authentication.
*   **Creation & Scope**: Governed by permission checks and user role assignments [backend/pkg/graph/schema.resolvers.go:35-62]().

Sources: [backend/pkg/graph/schema.resolvers.go:35-62]()

### Agent Types
Specialized AI behavioral roles configured via the agent matrix, including primary orchestrators, pentesters, coders, memorists, and searchers [backend/pkg/tools/tools.go:58-61]().

Sources: [backend/pkg/tools/tools.go:58-61]()

### Identity & Permission Mapping
"Verification flow for security identities and permissions"

```mermaid
graph LR
    subgraph "Identity_Entities"
        User["UserID"]
        Token["ApiToken"]
    end

    subgraph "Verification_Logic"
        PermCheck["validatePermission"]
        FlowCheck["validatePermissionWithFlowID"]
    end

    subgraph "Action_Execution"
        CreateFlow["CreateFlowResolver"]
        StopFlow["StopFlowResolver"]
    end

    User --> PermCheck
    Token --> PermCheck
    PermCheck --> CreateFlow
    FlowCheck --> StopFlow
```

Sources: [backend/pkg/graph/schema.resolvers.go:35-164]()

---

## Infrastructure & Observability Components

### Pentest Docker Image
The sandboxed container environment (defaulting to Kali Linux or Debian-based images) where security tools (`nmap`, `sqlmap`, `metasploit`) execute [backend/pkg/docker/client.go:33-40]().
*   **Isolation**: Managed via the Docker API client supporting container exec attachments, volume mounts, and port forwarding ranges [backend/pkg/docker/client.go:95-111]().

Sources: [backend/pkg/docker/client.go:33-111]()

### Terminal Tooling
*   **Terminal Client**: Executes containerized shell commands with strict timeout guardrails and stream logging [backend/pkg/docker/client.go:100-108]().
*   **Anonymization**: Intercepts command inputs and outputs via the `anonymizer` package to strip sensitive strings before logging or transmission [backend/pkg/tools/tools.go:188-192]().

Sources: [backend/pkg/docker/client.go:100-108](), [backend/pkg/tools/tools.go:188-192]()

### Log Providers
Specialized persistence interfaces capturing system events:
*   **TermLogProvider**: Records terminal input/output and container state changes [backend/pkg/tools/tools.go:123-133]().
*   **SearchLogProvider**: Captures external web and vulnerability search queries and engine results [backend/pkg/tools/tools.go:110-121]().
*   **ToolCallLogProvider**: Tracks execution duration, input arguments, and success/failure states for every tool invocation [backend/pkg/tools/tools.go:149-160]().

Sources: [backend/pkg/tools/tools.go:110-160]()