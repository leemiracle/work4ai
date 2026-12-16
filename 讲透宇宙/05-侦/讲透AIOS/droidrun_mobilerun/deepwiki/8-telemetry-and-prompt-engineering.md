<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobilerun · page 8 Telemetry and Prompt Engineering · fetched 2026-11-16 -->

# Telemetry and Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/telemetry.mdx](docs/features/telemetry.mdx)
- [mobilerun/telemetry/__init__.py](mobilerun/telemetry/__init__.py)

</details>



This section covers how `mobilerun` manages its observability through anonymous telemetry and its flexible prompt generation system using Jinja2 templates. These systems ensure the framework can be improved based on usage patterns while providing developers with the tools to customize agent behavior via structured prompt engineering.

## Telemetry System

The `mobilerun` telemetry system is designed to collect anonymized usage data to prioritize feature development and identify common failure points across different environments. It is built around a central tracker that dispatches structured events to a PostHog backend.

### Key Components
- **Event Types**: Telemetry is organized into specific event classes such as `MobileAgentInitEvent` and `MobileAgentFinalizeEvent` [mobilerun/telemetry/__init__.py:1-7]().
- **Opt-out Mechanism**: Users can disable all telemetry by setting the `MOBILERUN_TELEMETRY_ENABLED` environment variable to `false` [docs/features/telemetry.mdx:25-29]().
- **Lifecycle Management**: The system includes `capture` and `flush` methods to ensure data is transmitted before the process terminates [mobilerun/telemetry/__init__.py:8-12]().

For details on data collection policies and technical implementation, see [Telemetry System](#8.1).

---

## Prompt Templates and Jinja2 System

`mobilerun` utilizes a robust prompt engineering pipeline that separates prompt logic from Python code. By leveraging the Jinja2 templating engine, the system can dynamically inject device state, execution history, and application-specific context into agent system prompts.

### System Overview
The prompt resolution process bridges the gap between the internal **Code Entity Space** (where state and tools reside) and the **Natural Language Space** (the final prompt sent to the LLM).

#### Prompt Resolution Workflow
The following diagram illustrates how the `PromptLoader` and `PromptResolver` transform internal system state into a final LLM prompt.

**Prompt Generation Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["MobileAgentState"] --> B["PromptResolver"]
        C["UIState"] --> B
        D["AppCardProvider"] --> B
        E["History (ChatHistory)"] --> B
    end

    subgraph "Template Space"
        F[".jinja2 Template Files"] --> G["PromptLoader"]
        G --> B
    end

    subgraph "Natural Language Space"
        B --> H["Final System Prompt"]
        H --> I["LLM (OpenAI/Anthropic/etc)"]
    end
```
Sources: [mobilerun/telemetry/__init__.py:1-19]() (Structural reference for package organization).

### Key Features
- **Dynamic Variables**: Templates have access to `instruction`, `state`, `history`, and `app_card` variables.
- **Mode Adaptation**: The system automatically switches templates based on whether the agent is in `screenshot_only` mode or using full accessibility trees.
- **Programmatic Overrides**: Developers can override default templates by providing custom paths in the `AgentConfig`.

For details on template syntax and available variables, see [Prompt Templates and Jinja2 System](#8.2).

---

## Relationship Between Subsystems

The telemetry and prompt systems interact during the agent lifecycle to track performance and prompt effectiveness.

**Agent Lifecycle Integration**
```mermaid
graph LR
    subgraph "Execution Flow"
        Start["MobileAgent.run()"] --> Init["capture(MobileAgentInitEvent)"]
        Init --> Resolve["PromptResolver.resolve()"]
        Resolve --> Exec["Agent Execution Loop"]
        Exec --> Final["capture(MobileAgentFinalizeEvent)"]
    end

    subgraph "Telemetry System"
        Init -.-> Tracker["telemetry.tracker"]
        Final -.-> Tracker
    end

    subgraph "Prompt System"
        Resolve -.-> Jinja["Jinja2 Engine"]
    end
```
Sources: [mobilerun/telemetry/__init__.py:1-19](), [docs/features/telemetry.mdx:6-15]().

| Feature | Subsystem | Purpose |
| :--- | :--- | :--- |
| **Anonymization** | Telemetry | Ensures no sensitive PII is sent to PostHog [docs/features/telemetry.mdx:13-13](). |
| **Jinja2 Templates** | Prompt Engineering | Allows dynamic injection of `UIState` into natural language [mobilerun/telemetry/__init__.py:1-7](). |
| **Event Tracking** | Telemetry | Monitors agent success/failure rates via `MobileAgentFinalizeEvent` [mobilerun/telemetry/__init__.py:14-14](). |
| **App Cards** | Prompt Engineering | Injects app-specific knowledge into the `PromptResolver` context. |

Sources: [docs/features/telemetry.mdx:1-46](), [mobilerun/telemetry/__init__.py:1-20]().

---

