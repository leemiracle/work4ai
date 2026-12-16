<!-- source: DeepWiki mcp.deepwiki.com · repo a2ui-project/a2ui · page 6 Sample Applications · fetched 2026-11-13 -->

# Sample Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/README.md](.gemini/README.md)
- [.gemini/config.yaml](.gemini/config.yaml)
- [.gemini/settings.json](.gemini/settings.json)
- [.gemini/styleguide.md](.gemini/styleguide.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [analysis_options.yaml](analysis_options.yaml)
- [samples/README.md](samples/README.md)
- [samples/agent/adk/restaurant_finder/README.md](samples/agent/adk/restaurant_finder/README.md)
- [samples/client/angular/README.md](samples/client/angular/README.md)
- [samples/client/angular/package.json](samples/client/angular/package.json)
- [samples/client/flutter/restaurant_finder/README.md](samples/client/flutter/restaurant_finder/README.md)
- [samples/client/flutter/restaurant_finder/app/lib/main.dart](samples/client/flutter/restaurant_finder/app/lib/main.dart)
- [samples/client/flutter/restaurant_finder/app/test/widget_test.dart](samples/client/flutter/restaurant_finder/app/test/widget_test.dart)
- [samples/client/flutter/restaurant_finder/e2e_test/test/session_test.dart](samples/client/flutter/restaurant_finder/e2e_test/test/session_test.dart)
- [samples/client/lit/shell/README.md](samples/client/lit/shell/README.md)
- [samples/community/README.md](samples/community/README.md)
- [samples/community/client/angular/projects/orchestrator/README.md](samples/community/client/angular/projects/orchestrator/README.md)
- [samples/community/mcp/a2ui-kanban/.gitignore](samples/community/mcp/a2ui-kanban/.gitignore)
- [samples/community/mcp/a2ui-kanban/README.md](samples/community/mcp/a2ui-kanban/README.md)
- [samples/community/mcp/a2ui-kanban/agent/.env.example](samples/community/mcp/a2ui-kanban/agent/.env.example)
- [samples/community/mcp/a2ui-kanban/agent/__init__.py](samples/community/mcp/a2ui-kanban/agent/__init__.py)
- [samples/community/mcp/a2ui-kanban/agent/__main__.py](samples/community/mcp/a2ui-kanban/agent/__main__.py)
- [samples/community/mcp/a2ui-kanban/agent/a2ui_messages.py](samples/community/mcp/a2ui-kanban/agent/a2ui_messages.py)
- [samples/community/mcp/a2ui-kanban/agent/agent.py](samples/community/mcp/a2ui-kanban/agent/agent.py)

</details>



The `samples/` directory provides a comprehensive set of reference implementations demonstrating the A2UI protocol across various agent frameworks and client technologies. These samples serve as both functional demos and integration templates for developers.

The samples are categorized into three primary domains:
1.  **Agent Samples**: Implementations using the Python Agent Development Kit (ADK).
2.  **Client Samples**: Frontend implementations in Angular, Lit, React, and Flutter.
3.  **MCP Integration Samples**: Specialized patterns for Model Context Protocol (MCP) interoperability.

### Sample Ecosystem Overview

The following diagram illustrates how the sample agents and clients interact through the A2A (Agent-to-Agent) protocol and A2UI extensions.

**A2UI Sample Connectivity Map**
```mermaid
graph TD
    subgraph "Client_Space[Renderers]"
        Angular_Shell["Angular Shell (samples/client/angular)"] -->|X-A2A-Extensions| A2A_Middleware["A2A Middleware"]
        Lit_Shell["Lit Shell (samples/client/lit/shell)"] -->|JSON-RPC| A2A_Middleware
        Flutter_App["Flutter App (samples/client/flutter/restaurant_finder)"] -->|Direct_A2A| A2A_Middleware
    end

    subgraph "Agent_Space[ADK]"
        A2A_Middleware --> RestaurantAgentExecutor["RestaurantAgentExecutor"]
        RestaurantAgentExecutor --> RestaurantAgent["RestaurantAgent (samples/agent/adk/restaurant_finder)"]
        RestaurantAgent -->|TransportFormat| BasicCatalog["BasicCatalog"]
    end

    subgraph "External_Services"
        RestaurantAgent --> Gemini_LLM["Gemini LLM"]
        RestaurantAgent -->|get_restaurants| Restaurant_Database["Restaurant Database"]
    end
```
Sources: [samples/agent/adk/restaurant_finder/README.md:1-68](), [samples/client/lit/shell/README.md:1-46]()

---

## Agent Samples (ADK)

The agent samples demonstrate how to use the `a2ui` Python packages and the Google ADK to build conversational agents that can emit dynamic UI. The primary example is the `restaurant_finder` agent.

*   **Restaurant Finder**: A reference implementation using `RestaurantAgent` and `RestaurantAgentExecutor` to handle restaurant searches and table reservations [samples/agent/adk/restaurant_finder/README.md:3](). It utilizes `TransportFormat` to manage system prompts and catalog validation. This sample is featured in the A2UI Quickstart guide [samples/agent/adk/restaurant_finder/README.md:5]().
*   **Prompt Engineering**: Demonstrates the `prompt_builder.py` logic, which uses `ROLE_DESCRIPTION` and `UI_DESCRIPTION` to guide the LLM in generating valid A2UI JSON.
*   **Custom Components**: An example showing how to extend the standard catalog with bespoke UI elements.
*   **Validation**: The `test_sample_examples_validation.py` suite ensures that all sample JSON examples conform to the A2UI schema using `A2uiValidator`.

For details, see [Agent Samples (ADK)](#6.1).

---

## Client Samples (Web & Flutter)

A2UI provides shell implementations for major web frameworks and Flutter, demonstrating how to process A2UI messages and render components.

### Web Clients
The web samples utilize `@a2ui/web_core` and specific renderer packages to display the agent's UI. The `restaurant_finder` example is available across multiple web frameworks.

| Client | Key Features | Location |
| :--- | :--- | :--- |
| **Angular** | Multi-project workspace (Restaurant, Orchestrator, Gallery, File Upload, A2A Chat Canvas) [samples/client/angular/package.json:22-49]() | `samples/client/angular` |
| **Lit** | Lightweight shell, uses `yarn dev` for local serving [samples/client/lit/shell/README.md:32]() | `samples/client/lit/shell` |
| **React** | Parity-tested components and shell implementation | `samples/client/react/shell` |

Sources: [samples/README.md:14-21](), [samples/client/lit/shell/README.md:1-46](), [samples/client/angular/package.json:22-49]()

### Flutter Clients
The Flutter samples (e.g., `restaurant_finder`, `Simple Chat`, and `Verdure`) demonstrate mobile and cross-platform Gen UI capabilities using the `genui` and `genui_a2a` packages. These include E2E tests to verify AI connectivity [samples/README.md:16, 18](). The `restaurant finder, Flutter renderer` is a common VS Code launch configuration [samples/client/flutter/restaurant_finder/README.md:10]().

For details, see [Client Samples (Web & Flutter)](#6.2).

---

## MCP Integration Samples

The MCP (Model Context Protocol) samples explore how A2UI can be used within the MCP ecosystem to provide rich interfaces for MCP tools and servers. This includes patterns for wrapping A2UI messages within MCP JSON-RPC notifications and secure isolation models.

For details, see [MCP Integration Samples](#6.3).

---

## Technical Configuration

Most samples require an environment configuration to connect to LLM providers (like Gemini) via the `GEMINI_API_KEY` environment variable [samples/agent/adk/restaurant_finder/README.md:28-29](). VS Code launch configurations are provided for easy execution of common sample combinations, such as the `restaurant finder, Python agent` and `restaurant finder, Lit renderer` [.vscode/launch.json:8-31]().

**Sample Execution Context**
```mermaid
sequenceDiagram
    participant Dev[Developer]
    participant Shell[Client Shell]
    participant Executor[RestaurantAgentExecutor]
    participant Agent[RestaurantAgent]
    participant LLM[Gemini API]

    Dev->>Agent: "uv run ." (via launch.json)
    Dev->>Shell: "yarn start restaurant" (Angular example)
    Shell->>Executor: "execute(RequestContext)"
    Executor->>Agent: "stream(query, ui_version)"
    Agent->>LLM: "Gemini(model_name).generate_content"
    LLM-->>Agent: "A2UI JSON Response"
    Agent-->>Shell: "AsyncIterable[dict]"
```
Sources: [samples/agent/adk/restaurant_finder/README.md:15-30](), [samples/client/angular/README.md:42-43](), [.vscode/launch.json:8-31]()

### Maintenance Status
Samples are divided into "Maintained" and "Community" tiers. Maintained samples are subject to E2E testing (e.g., `restaurant_finder` in Flutter) and regular updates [samples/README.md:5-21](). Community samples are self-contained and depend on published packages rather than the monorepo workspace [samples/community/README.md:1-7](). The `samples/community` folder contains code that is not actively maintained and is intended to be moved to its own repository [samples/community/README.md:17]().

Sources: [samples/README.md:1-69](), [samples/community/README.md:1-17]()

---

