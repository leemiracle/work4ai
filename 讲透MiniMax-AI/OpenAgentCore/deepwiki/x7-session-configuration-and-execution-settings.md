<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · extra page Session Configuration and Execution Settings · fetched 2026-12-14 -->

# Session Configuration and Execution Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/agents-api/go-bindings.json](contracts/agents-api/go-bindings.json)
- [contracts/agents-api/v1/official.gen.go](contracts/agents-api/v1/official.gen.go)
- [services/core/internal/api/handler_test.go](services/core/internal/api/handler_test.go)
- [services/core/internal/api/saved_configuration.go](services/core/internal/api/saved_configuration.go)
- [services/core/internal/api/session_agent.go](services/core/internal/api/session_agent.go)
- [services/core/internal/api/session_execution_configuration.go](services/core/internal/api/session_execution_configuration.go)
- [services/core/internal/api/session_execution_configuration_test.go](services/core/internal/api/session_execution_configuration_test.go)
- [services/core/internal/api/session_model_defaults.go](services/core/internal/api/session_model_defaults.go)
- [services/core/internal/environmenttemplates/errors.go](services/core/internal/environmenttemplates/errors.go)
- [services/core/internal/persistence/postgres/sessionpg/devices.go](services/core/internal/persistence/postgres/sessionpg/devices.go)
- [services/core/internal/persistence/postgres/sessionpg/execution_environment.go](services/core/internal/persistence/postgres/sessionpg/execution_environment.go)
- [services/core/internal/persistence/postgres/sessionpg/frozen.go](services/core/internal/persistence/postgres/sessionpg/frozen.go)
- [services/core/internal/persistence/postgres/sessionpg/rows.go](services/core/internal/persistence/postgres/sessionpg/rows.go)
- [services/core/internal/persistence/postgres/templatepg/seal.go](services/core/internal/persistence/postgres/templatepg/seal.go)
- [services/core/internal/persistence/postgres/templatepg/store.go](services/core/internal/persistence/postgres/templatepg/store.go)
- [services/core/internal/persistence/postgres/templatepg/store_test.go](services/core/internal/persistence/postgres/templatepg/store_test.go)
- [services/core/tests/integration/session_reads_fixture_test.go](services/core/tests/integration/session_reads_fixture_test.go)

</details>



This page details how session execution configurations are managed within OpenAgentCore, including the resolution of agent defaults, model defaults, and the sealing of environment templates. It covers the API endpoints, the underlying logic for determining the effective configuration, and how sensitive data is handled.

## Session Execution Configuration Overview

When a new session is created, its execution configuration is determined by a hierarchy of defaults and overrides. This process involves combining settings from the session request itself, any associated saved agent, and deployment-wide defaults. The goal is to provide a flexible yet secure mechanism for defining how an agent operates within a session.

The primary entry point for retrieving a session's execution configuration is the `getSessionExecutionConfiguration` handler [services/core/internal/api/session_execution_configuration.go:55-63](). This handler serves an administrator-level read of the resolved configuration for a specific session.

### Configuration Resolution Hierarchy

The effective session execution configuration is a composite of several sources, prioritized as follows:

1.  **Session Request Overrides**: Explicit settings provided in the `CreateSessionRequest` [contracts/agents-api/v1/official.gen.go:70-79]() (specifically within `XAgentsCore` and `Agent` fields) take precedence.
2.  **Saved Agent Defaults**: If an `agent_id` is provided in the session request, the configuration of the corresponding `SavedAgent` [contracts/agents-api/v1/official.gen.go:19-29]() is used.
3.  **Deployment Defaults**: System-wide default model providers and harness configurations, if available, are applied when no other source specifies these settings.

This hierarchy is managed by the `sessionExecutionProjection` function [services/core/internal/api/session_execution_configuration.go:13-52](), which determines the `Source` of each configuration element (e.g., `ExecutionSourceSession`, `ExecutionSourceAgent`, `ExecutionSourceDeployment`, `ExecutionSourceUnknown`).

### Key Configuration Elements

The `v1.SessionExecutionConfiguration` [services/core/internal/api/session_execution_configuration.go:46-51]() structure encapsulates the resolved settings:

*   `HarnessConfig`: The configuration specific to the execution harness.
*   `Model`: The model to be used by the agent.
*   `Harness`: The identifier of the execution harness (e.g., "codex").
*   `ModelProvider`: Details about the model provider, including its protocol, base URL, and status.

### Model Provider Resolution

The `resolveSessionExecution` function [services/core/internal/api/session_model_defaults.go:54-93]() is responsible for determining the model provider for a session. It follows a specific precedence:

1.  **Session-level `model_provider`**: If `x_agents_core.model_provider` is explicitly set in the `CreateSessionRequest`, it is used.
2.  **Saved Agent `model_provider`**: If the session inherits from a `SavedAgent` and that agent has a `model_provider` configured, it is used.
3.  **Deployment Default `model_provider`**: If no session or agent-level model provider is specified, and the environment type allows it (e.g., `openai_hosted` or `none`), a deployment-wide default model provider is used.

If no model provider can be resolved and one is required for the given environment and harness, a `modelProviderRequiredError` [services/core/internal/api/session_model_defaults.go:41-52]() is returned.

```mermaid
graph TD
    A[CreateSessionRequest] --> B{Has x_agents_core.model_provider?};
    B -- Yes --> C[Use Session Model Provider];
    B -- No --> D{Has agent_id and SavedAgent has model_provider?};
    D -- Yes --> E[Use Saved Agent Model Provider];
    D -- No --> F{Environment allows Deployment Defaults?};
    F -- Yes --> G[Use Deployment Default Model Provider];
    F -- No --> H{Model Provider Required?};
    H -- Yes --> I[Error: Model Provider Required];
    H -- No --> J[No Model Provider];
    C --> K[Resolved Model Provider];
    E --> K;
    G --> K;
    K --> L[SessionExecutionConfiguration];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#bbf,stroke:#333,stroke-width:2px;
    style E fill:#bbf,stroke:#333,stroke-width:2px;
    style G fill:#bbf,stroke:#333,stroke-width:2px;
    style I fill:#f99,stroke:#333,stroke-width:2px;
    style K fill:#afa,stroke:#333,stroke-width:2px;
    style L fill:#afa,stroke:#333,stroke-width:2px;
```
**Diagram: Model Provider Resolution Flow**
Sources: [services/core/internal/api/session_model_defaults.go:54-93]()

### Saved Agent Configuration

The `resolveSavedAgent` [services/core/internal/api/saved_configuration.go:15-20]() and `resolveSavedFields` [services/core/internal/api/saved_configuration.go:23-70]() functions handle the creation and update of `SavedAgent` configurations. These functions validate input fields like `name`, `metadata`, and `XAgentsCore` extensions. The `SavedAgentConfiguration` [services/core/internal/api/saved_configuration.go:40-40]() includes fields such as `Model`, `Name`, `Instructions`, `MultiAgent`, `Reasoning`, `ServiceTier`, `Text`, and `Tools`.

When a session uses a `SavedAgent`, the `resolveSessionAgent` function [services/core/internal/api/session_agent.go:14-71]() merges the saved agent's configuration with any inline overrides provided in the session creation request. This ensures that session-specific adjustments can be made without altering the underlying saved agent.

```mermaid
graph TD
    A[CreateAgentRequest] --> B{resolveSavedAgent};
    B --> C{resolveSavedFields};
    C --> D{Validate input fields};
    D -- Valid --> E[Construct SavedAgentConfiguration];
    E --> F[Marshal to JSON];
    F --> G[agents.CreateCommand];

    H[CreateSessionRequest] --> I{resolveSessionAgent};
    I --> J{Load SavedAgent (if agent_id present)};
    J --> K{Merge SavedAgent config with inline overrides};
    K --> L{admitSessionAgent};
    L --> M[v1.Agent for Session];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#afa,stroke:#333,stroke-width:2px;
    style M fill:#afa,stroke:#333,stroke-width:2px;
```
**Diagram: Saved Agent and Session Agent Configuration Flow**
Sources: [services/core/internal/api/saved_configuration.go:15-70](), [services/core/internal/api/session_agent.go:14-71]()

### Environment Templates Sealing

Environment templates allow users to define reusable environment configurations, including files, packages, and environment variables. Sensitive information within these templates, such as environment variables or file contents, is sealed (encrypted) before being stored in the database.

The `templatepg.Store` [services/core/internal/persistence/postgres/templatepg/store.go]() is responsible for persisting and retrieving environment templates. The `seal` method [services/core/internal/persistence/postgres/templatepg/seal.go:23-70]() encrypts sensitive fields using a `credentialcrypto.Cipher` [services/core/internal/persistence/postgres/templatepg/store.go:30-30](). This ensures that data like `env`, `setup_commands`, `skills`, `plugins`, and `fileContents` are stored securely.

The `openSetup` method [services/core/internal/persistence/postgres/templatepg/seal.go:72-84]() decrypts these fields when an environment template is retrieved. The encryption uses specific bindings (`setupBinding` [services/core/internal/persistence/postgres/templatepg/seal.go:86-88]() and `fileBinding` [services/core/internal/persistence/postgres/templatepg/seal.go:90-92]()) that include the tenant ID, resource type, owner ID, and field name, providing context for the encryption key derivation.

The `requireSealed` test helper [services/core/internal/persistence/postgres/templatepg/store_test.go:75-83]() verifies that confidential columns are indeed sealed and not stored in plaintext.

```mermaid
graph TD
    A[environmenttemplates.Input] --> B{templatepg.Store.seal};
    B --> C{json.Marshal sensitive fields};
    C --> D{credentialcrypto.Cipher.SealEnvironmentFile};
    C --> E{credentialcrypto.Cipher.SealEnvironmentSetup};
    D --> F[Sealed fileContents];
    E --> G[Sealed env, commands, skills, plugins];
    F & G --> H[Store in PostgreSQL (environment_templates table)];

    I[Retrieve from PostgreSQL] --> J{templatepg.Store.openSetup};
    J --> K{credentialcrypto.Cipher.OpenEnvironmentSetup};
    K --> L[Decrypted environmenttemplates.Input];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#afa,stroke:#333,stroke-width:2px;
    style H fill:#bbf,stroke:#333,stroke-width:2px;
```
**Diagram: Environment Template Sealing Process**
Sources: [services/core/internal/persistence/postgres/templatepg/seal.go:23-70](), [services/core/internal/persistence/postgres/templatepg/seal.go:72-84]()

## Persistence and Retrieval

Session and environment configurations are persisted in a PostgreSQL database. The `sessionpg.Store` [services/core/internal/persistence/postgres/sessionpg/devices.go:19-20]() handles database interactions for sessions, turns, and execution devices.

*   `sessionFromRow` [services/core/internal/persistence/postgres/sessionpg/rows.go:68-86]() maps a database row to a `sessions.Session` struct, including deserializing its `Configuration` and `Metadata`.
*   `environmentFromRow` [services/core/internal/persistence/postgres/sessionpg/rows.go:104-120]() maps a database row to a `sessions.Environment` struct, also handling configuration deserialization.

The `ResourceLookup` [services/core/internal/persistence/postgres/sessionpg/rows.go:48-56]() and `TurnLookup` [services/core/internal/persistence/postgres/sessionpg/rows.go:32-43]() functions are used to parse and validate resource IDs for database queries.

Sources:
* [contracts/agents-api/v1/go-bindings.json]()
* [contracts/agents-api/v1/official.gen.go]()
* [services/core/internal/api/handler_test.go]()
* [services/core/internal/api/saved_configuration.go]()
* [services/core/internal/api/session_agent.go]()
* [services/core/internal/api/session_execution_configuration.go]()
* [services/core/internal/api/session_execution_configuration_test.go]()
* [services/core/internal/api/session_model_defaults.go]()
* [services/core/internal/environmenttemplates/errors.go]()
* [services/core/internal/persistence/postgres/sessionpg/devices.go]()
* [services/core/internal/persistence/postgres/sessionpg/execution_environment.go]()
* [services/core/internal/persistence/postgres/sessionpg/frozen.go]()
* [services/core/internal/persistence/postgres/sessionpg/rows.go]()
* [services/core/internal/persistence/postgres/templatepg/seal.go]()
* [services/core/internal/persistence/postgres/templatepg/store.go]()
* [services/core/internal/persistence/postgres/templatepg/store_test.go]()
* [services/core/tests/integration/session_reads_fixture_test.go]()

---

