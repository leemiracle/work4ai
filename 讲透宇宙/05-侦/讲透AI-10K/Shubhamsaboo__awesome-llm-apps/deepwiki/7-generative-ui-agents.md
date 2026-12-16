<!-- source: DeepWiki mcp.deepwiki.com · repo Shubhamsaboo/awesome-llm-apps · page 7 Generative UI Agents · fetched 2026-11-19 -->

# Generative UI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generative_ui_agents/ai-dashboard-canvas-agent/README.md](generative_ui_agents/ai-dashboard-canvas-agent/README.md)
- [generative_ui_agents/ai-dashboard-canvas-agent/agent/agent.py](generative_ui_agents/ai-dashboard-canvas-agent/agent/agent.py)
- [generative_ui_agents/ai-dashboard-canvas-agent/package.json](generative_ui_agents/ai-dashboard-canvas-agent/package.json)
- [generative_ui_agents/ai-dashboard-canvas-agent/pnpm-lock.yaml](generative_ui_agents/ai-dashboard-canvas-agent/pnpm-lock.yaml)
- [generative_ui_agents/ai-dashboard-canvas-agent/src/components/chat/layout/user-message.tsx](generative_ui_agents/ai-dashboard-canvas-agent/src/components/chat/layout/user-message.tsx)
- [generative_ui_agents/ai-deep-research-agent/README.md](generative_ui_agents/ai-deep-research-agent/README.md)
- [generative_ui_agents/ai-deep-research-agent/agent/agent.py](generative_ui_agents/ai-deep-research-agent/agent/agent.py)
- [generative_ui_agents/ai-deep-research-agent/agent/tools.py](generative_ui_agents/ai-deep-research-agent/agent/tools.py)
- [generative_ui_agents/ai-financial-coach-agent/README.md](generative_ui_agents/ai-financial-coach-agent/README.md)
- [generative_ui_agents/ai-financial-coach-agent/agent/main.py](generative_ui_agents/ai-financial-coach-agent/agent/main.py)
- [generative_ui_agents/ai-mcp-app-builder/.env.example](generative_ui_agents/ai-mcp-app-builder/.env.example)
- [generative_ui_agents/ai-mcp-app-builder/README.md](generative_ui_agents/ai-mcp-app-builder/README.md)
- [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/copilotkit/route.ts](generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/copilotkit/route.ts)
- [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts](generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts)
- [generative_ui_agents/ai-mcp-app-builder/render.yaml](generative_ui_agents/ai-mcp-app-builder/render.yaml)
- [generative_ui_agents/ai-shadcn-component-generator/README.md](generative_ui_agents/ai-shadcn-component-generator/README.md)
- [generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py](generative_ui_agents/ai-shadcn-component-generator/apps/agent/main.py)
- [generative_ui_agents/generative-ui-starter-project/README.md](generative_ui_agents/generative-ui-starter-project/README.md)
- [generative_ui_agents/mcp-apps-generative-ui-showcase/README.md](generative_ui_agents/mcp-apps-generative-ui-showcase/README.md)
- [generative_ui_agents/mcp-apps-generative-ui-showcase/package.json](generative_ui_agents/mcp-apps-generative-ui-showcase/package.json)
- [generative_ui_agents/mcp-apps-generative-ui-showcase/pnpm-lock.yaml](generative_ui_agents/mcp-apps-generative-ui-showcase/pnpm-lock.yaml)

</details>



Generative UI Agents represent a shift from plain-text LLM interactions to interactive, component-based user interfaces. These agents leverage frameworks like **CopilotKit**, **AG-UI**, and **Google ADK** to render live charts, dashboards, and even entire sandboxed applications directly within the user's workspace.

## High-Level Architecture

Generative UI applications in this repository typically follow a multi-tier architecture where the agent orchestrates UI state and tool execution, while the frontend dynamically mounts components based on agent instructions.

### Natural Language to UI Execution Space

The following diagram illustrates how natural language intents are translated into specific code entities and UI components across the stack.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Create a tech portfolio'"]
    end

    subgraph "Agent Logic (Python/TypeScript)"
        Agent["MastraAgent / LangGraphAgent"]
        ToolCall["tools/call: create-portfolio"]
        UIResource["_meta['ui/resourceUri']"]
    end

    subgraph "UI Rendering (React/Next.js)"
        CK_Runtime["CopilotRuntime"]
        AG_UI["AG-UI Protocol"]
        Iframe["Sandboxed Iframe (MCP App)"]
        Shadcn["Shadcn/UI Components"]
    end

    UserIntent --> Agent
    Agent --> ToolCall
    ToolCall --> UIResource
    UIResource --> CK_Runtime
    CK_Runtime --> AG_UI
    AG_UI --> Iframe
    AG_UI --> Shadcn
```
**Sources:** [generative_ui_agents/mcp-apps-generative-ui-showcase/README.md:59-75](), [generative_ui_agents/ai-mcp-app-builder/apps/web/app/api/mastra-agent/route.ts:84-98]()

## Core Implementation Patterns

### 1. Canvas-Based Collaboration
Unlike standard chatbots, these agents often operate on a persistent **Canvas**. The agent treats UI elements (KPIs, charts, panels) as addressable artifacts that it can place, update, and rearrange across multiple conversation turns.

*   **Frameworks:** Google ADK, CopilotKit, AG-UI.
*   **Key Concept:** The agent writes into a sidecar workspace rather than just streaming text.
*   **For details, see [Dashboard Canvas and Financial Coach Agents](#7.1).**

### 2. Runtime App Generation
A more advanced pattern involves the agent authoring entire applications at runtime. The system provisions a sandbox (e.g., E2B) to host a new MCP (Model Context Protocol) server generated by the agent, which then renders as a functional UI.

*   **Technologies:** E2B Sandboxes, Mastra, `mcp-use-server`.
*   **Key Concept:** The "component" emitted by the agent is a complete, sandboxed application.
*   **For details, see [MCP App Builder and Shadcn Component Generator](#7.2).**

### 3. Shared Agent State
In these implementations, the UI state (such as a Kanban board or a research filesystem) is hosted within the agent's memory (e.g., LangGraph state) and synchronized bidirectionally with the React frontend using hooks like `useAgent()`.

*   **Technologies:** LangGraph, CopilotKit `useAgent()`, A2UI.
*   **Key Concept:** Bidirectional state sync ensures the user and the agent are working on the same data structures.
*   **For details, see [Generative UI Starter and Deep Research Agent](#7.3).**

## System Entity Mapping

This diagram maps system-level concepts to the specific code implementations found in the `generative_ui_agents` directory.

```mermaid
graph LR
    subgraph "Code Entity Space"
        direction LR
        subgraph "Backend Agents"
            ADK["Google ADK Agent"]
            LG["LangGraph Agent"]
            MA["Mastra Agent"]
        end

        subgraph "Middleware & Runtime"
            CKR["CopilotRuntime"]
            AGUIM["AG-UI Middleware"]
            E2B["E2B Sandbox"]
        end

        subgraph "Frontend Components"
            A2UI["A2UI Declarative UI"]
            Shad["Shadcn Primitives"]
            MCP_App["MCP UI Resource"]
        end
    end

    ADK -- "streams to" --> CKR
    LG -- "uses" --> AGUIM
    MA -- "provisions" --> E2B
    CKR -- "renders" --> A2UI
    AGUIM -- "mounts" --> Shad
    E2B -- "serves" --> MCP_App
```
**Sources:** [generative_ui_agents/ai-dashboard-canvas-agent/README.md:7-9](), [generative_ui_agents/ai-deep-research-agent/README.md:62-78](), [generative_ui_agents/ai-mcp-app-builder/README.md:3-7](), [generative_ui_agents/generative-ui-starter-project/README.md:95-100]()

## Project Categories

| Category | Key Implementations | Primary Stack |
| :--- | :--- | :--- |
| **Persistent Workspaces** | AI Dashboard Canvas, Financial Coach | Google ADK, CopilotKit, Next.js |
| **On-the-Fly Apps** | AI MCP App Builder, Shadcn Generator | E2B, Mastra, LangGraph, Shadcn/UI |
| **Stateful Collaboration** | Generative UI Starter, Deep Research | LangGraph, Tavily, A2UI |

---

### Sub-Pages
*   **[Dashboard Canvas and Financial Coach Agents](#7.1)**: Persistent canvas agents using Google ADK and CopilotKit.
*   **[MCP App Builder and Shadcn Component Generator](#7.2)**: Dynamic runtime app generation and schema-driven UI composition.
*   **[Generative UI Starter and Deep Research Agent](#7.3)**: Shared state patterns, A2UI declarative rendering, and deep research workflows.

---

