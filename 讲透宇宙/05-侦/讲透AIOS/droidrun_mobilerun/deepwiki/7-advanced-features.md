<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobilerun · page 7 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/prompts.mdx](docs/concepts/prompts.mdx)
- [docs/features/app-cards.mdx](docs/features/app-cards.mdx)
- [docs/features/credentials.mdx](docs/features/credentials.mdx)
- [docs/features/custom-variables.mdx](docs/features/custom-variables.mdx)
- [docs/features/structured-output.mdx](docs/features/structured-output.mdx)
- [docs/sdk/droid-agent.mdx](docs/sdk/droid-agent.mdx)

</details>



This page provides a high-level overview of the advanced capabilities within `mobilerun` that extend the agent's functionality beyond basic device interaction. These features allow for app-specific optimization, automated task repetition, external tool integration via the Model Context Protocol (MCP), and structured data extraction.

## Overview of Advanced Capabilities

The `mobilerun` framework is designed to be extensible through several specialized subsystems. While the core `MobileAgent` [docs/sdk/droid-agent.mdx:12-15]() handles the primary workflow, these advanced features provide the "edge" needed for production-grade automation.

### Feature Matrix

| Feature | Primary Component | Purpose |
| :--- | :--- | :--- |
| **App Cards** | `AppCardProvider` | Provides app-specific context and navigation tips to the agent. |
| **Macros** | `TrajectoryWriter` / `MacroPlayer` | Records and replays sequences of device actions. |
| **MCP Integration** | `MCPClientManager` | Connects agents to external MCP servers for additional tools. |
| **Structured Output** | `StructuredOutputAgent` | Extracts validated Pydantic models from agent results. |
| **Custom Variables** | `MobileAgentState` | Injects dynamic data into prompts and custom tools. |

---

## App Instruction Cards

App Cards are markdown-based guides that teach the agent how to navigate specific applications. When a `MobileAgent` operates in reasoning mode, it automatically detects the foreground package name and injects the corresponding card into the prompt [docs/features/app-cards.mdx:60-65]().

*   **Context Injection**: Cards help agents understand app-specific quirks, like where the "Compose" button is in Gmail [docs/features/app-cards.mdx:16-20]().
*   **Provider Modes**: Supports local file-based cards or server-side composite providers.
*   **Automatic Loading**: Enabled by default in the `MobileConfig` [docs/features/app-cards.mdx:173-180]().

For details, see [App Cards](#7.1).

---

## Macro Recording and Replay

The macro system allows users to record a "trajectory" of actions and replay them later. This is handled by the `TrajectoryWriter` during recording and the `MacroPlayer` during replay.

*   **Format**: Macros are stored in a `macro.json` format containing action sequences and screen metadata.
*   **CLI Support**: Use the `mobilerun macro` subcommand to manage and execute recordings.
*   **Deterministic Execution**: Useful for repetitive tasks like logging into a specific staging environment.

For details, see [Macro Recording and Replay](#7.2).

---

## MCP (Model Context Protocol) Integration

`mobilerun` supports the Model Context Protocol, allowing agents to use tools hosted on external MCP servers. This is managed via the `MCPClientManager`.

*   **Dynamic Tooling**: Configuration in `config.yaml` allows the agent to connect to local or remote MCP servers at runtime.
*   **Adapter Pattern**: The system uses an `mcp_to_mobilerun_tools` adapter to transform MCP tool schemas into a format the `ToolRegistry` can consume.
*   **Extended Reach**: Enables agents to interact with databases, web APIs, or local filesystems alongside the mobile device.

For details, see [MCP (Model Context Protocol) Integration](#7.3).

---

## Structured Output and Custom Variables

For developers using the SDK, `mobilerun` provides a robust way to get typed data back from an agent and pass dynamic data in.

### Structured Output
By providing a Pydantic `output_model` to the `MobileAgent` [docs/sdk/droid-agent.mdx:33-33](), the workflow enters a two-stage process. After the task is completed, a `StructuredOutputAgent` extracts the relevant data from the final natural language answer [docs/features/structured-output.mdx:46-56]().

### Custom Variables
Variables passed via the `variables` parameter [docs/sdk/droid-agent.mdx:53-53]() are stored in `shared_state.custom_variables` [docs/features/custom-variables.mdx:50-55](). These can be rendered in custom Jinja2 templates or accessed directly within custom tool functions via the `ActionContext` [docs/features/custom-variables.mdx:115-131]().

For details, see [Structured Output and Custom Variables](#7.4).

---

## Technical Architecture: Advanced Flow

The following diagram illustrates how these advanced features plug into the core `MobileAgent` workflow.

### Advanced Feature Integration Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        Goal["User Goal"]
        PydanticModel["Pydantic output_model"]
        Variables["Custom variables"]
    end

    subgraph "Code Entity Space: MobileAgent"
        Agent["MobileAgent (Workflow)"]
        State["MobileAgentState (shared_state)"]
        Resolver["PromptResolver"]
        
        Agent -->|initializes| State
        Agent -->|uses| Resolver
    end

    subgraph "Advanced Subsystems"
        AC["AppCardProvider"]
        MCP["MCPClientManager"]
        SOA["StructuredOutputAgent"]
        Registry["ToolRegistry"]
    end

    Goal --> Agent
    Variables -->|stored in| State
    State -->|rendered by| Resolver
    
    AC -->|injects app_card| Resolver
    MCP -->|registers tools| Registry
    Registry --> Agent
    
    Agent -->|finalizes with| SOA
    SOA -->|returns| PydanticModel
```

**Sources:**
- [docs/sdk/droid-agent.mdx:12-58]()
- [docs/features/app-cards.mdx:60-68]()
- [docs/features/custom-variables.mdx:48-61]()
- [docs/features/structured-output.mdx:241-265]()

---

## Stealth Mode and Security

`mobilerun` includes features for secure and "stealthy" operation:

*   **Credential Management**: Secrets are managed via `CredentialManager`. Agents use a `type_secret` tool that references a `secret_id`, ensuring actual passwords never appear in LLM logs or prompts [docs/features/credentials.mdx:93-116]().
*   **Stealth Execution**: Configuration options allow for minimizing the visibility of automation actions on the device (e.g., disabling coordinate overlays).

### Credential Flow Diagram
```mermaid
sequenceDiagram
    participant U as User/Config
    participant CM as FileCredentialManager
    participant A as MobileAgent
    participant D as DeviceDriver

    U->>CM: Store "GMAIL_PASS"
    A->>CM: resolve_key("GMAIL_PASS")
    CM-->>A: [Actual Secret Value]
    A->>D: execute("type_secret", value)
    Note over A,D: Secret value never leaves the local environment
```

**Sources:**
- [docs/features/credentials.mdx:43-75]()
- [docs/features/credentials.mdx:222-240]()

---

