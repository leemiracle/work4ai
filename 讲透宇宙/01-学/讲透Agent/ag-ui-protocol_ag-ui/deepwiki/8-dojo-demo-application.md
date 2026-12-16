<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · page 8 Dojo Demo Application · fetched 2026-11-13 -->

# Dojo Demo Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dojo/e2e/aimock-setup.ts](apps/dojo/e2e/aimock-setup.ts)
- [apps/dojo/package.json](apps/dojo/package.json)
- [apps/dojo/scripts/generate-content-json.ts](apps/dojo/scripts/generate-content-json.ts)
- [apps/dojo/src/agents.ts](apps/dojo/src/agents.ts)
- [apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts](apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts)
- [apps/dojo/src/config.ts](apps/dojo/src/config.ts)
- [apps/dojo/src/files.json](apps/dojo/src/files.json)
- [apps/dojo/src/menu.ts](apps/dojo/src/menu.ts)
- [apps/dojo/src/types/integration.ts](apps/dojo/src/types/integration.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose and Scope

The Dojo Demo Application provides a comprehensive feature demonstration and integration testing platform for the AG-UI protocol [apps/dojo/package.json:1-15](). It serves two primary purposes:

1. **Interactive Showcase**: Offers a user-facing web interface showcasing AG-UI capabilities spanning over 15 agent framework integrations (such as LangGraph, Mastra, CrewAI, and AWS Strands).
2. **End-to-End Testing**: Functions as the principal end-to-end (E2E) test harness for the AG-UI protocol, where automated Playwright tests validate correctness and interoperability across multiple runtime environments.

As a parent page, this section provides a high-level overview. For deep technical details, refer to the child pages:
- [Dojo Architecture](#8.1) — Covers the multi-service architecture, menu/agents configuration, content generation, and CopilotKit API routing [apps/dojo/src/menu.ts:15-126]().
- [Running and Developing with Dojo](#8.2) — Covers local execution, orchestration scripts like `run-dojo-everything.js`, the `LLMock` server, and development workflows [apps/dojo/package.json:13]().
- [Feature Demonstrations](#8.3) — Covers individual feature categories ranging from `agentic_chat` to human-in-the-loop, tool approval, and A2UI streaming [apps/dojo/src/config.ts:19-191]().

Sources: [apps/dojo/package.json:1-15](), [apps/dojo/src/menu.ts:15-126](), [apps/dojo/src/config.ts:19-191]()

---

## Architecture Overview

Dojo is structured around a multi-service architecture where a Next.js application frontend interacts with independent backend agent services running across multiple ports [apps/dojo/src/agents.ts:113-170](). Communication uses the AG-UI protocol over HTTP/SSE, backed by the `CopilotRuntime` and single-route endpoint handlers [apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts:88-115]().

Integration menus and feature availability are governed by a single source of truth configuration file (`apps/dojo/src/menu.ts`), which maps out supported capabilities per integration [apps/dojo/src/menu.ts:15-126](). Furthermore, a code generation script (`apps/dojo/scripts/generate-content-json.ts`) aggregates frontend source files and backend implementation references into `apps/dojo/src/files.json` for in-UI code inspection [apps/dojo/scripts/generate-content-json.ts:1-15]().

For detailed architectural breakdowns, see [Dojo Architecture](#8.1).

Title: Dojo Component Topology
```mermaid
graph TB
    subgraph "Frontend Layer"
        DojoUI["Dojo Next.js App<br/>apps/dojo/"]
        Runtime["CopilotRuntime<br/>apps/dojo/src/app/api/copilotkit/.../route.ts"]
        MenuConfig["Menu Configuration<br/>apps/dojo/src/menu.ts"]
    end

    subgraph "Backend Agent Services"
        AgentsMap["agentsIntegrations Map<br/>apps/dojo/src/agents.ts"]
        LangGraph["LangGraphAgent :8005"]
        Mastra["MastraAgent :8008"]
        ADK["ADKAgent :8010"]
    end

    subgraph "Testing Infrastructure"
        LLMock["LLMock Server :5555<br/>@copilotkit/aimock"]
        GenScript["generate-content-json.ts<br/>apps/dojo/scripts/"]
    end

    DojoUI --> Runtime
    Runtime --> AgentsMap
    DojoUI --> MenuConfig
    AgentsMap --> LangGraph
    AgentsMap --> Mastra
    AgentsMap --> ADK
    LangGraph -.-> LLMock
    GenScript --> Files["files.json<br/>apps/dojo/src/files.json"]
```
Sources: [apps/dojo/src/menu.ts:15-126](), [apps/dojo/src/agents.ts:113-170](), [apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts:88-115]()

---

## Running and Developing with Dojo

Local development and test execution rely on orchestration scripts defined in `apps/dojo/package.json` [apps/dojo/package.json:5-15](). The environment coordinates launching the mock LLM server (`@copilotkit/aimock`), starting all required framework integration backend services, and booting the Next.js development server.

Developers can use commands such as `npm run dev` to start the frontend UI, or `npm run run-everything` to spin up the complete local test stack. 

For complete setup guides, run scripts, and troubleshooting, see [Running and Developing with Dojo](#8.2).

Sources: [apps/dojo/package.json:5-15](), [apps/dojo/e2e/aimock-setup.ts:65-92]()

---

## Feature Demonstrations

Dojo showcases the breadth of the AG-UI protocol through specialized feature categories. Each demo pairs an agent implementation with a targeted React UI interface [apps/dojo/src/config.ts:19-191](). Core feature demonstrations include:
- **`agentic_chat`**: Conversational interfaces with frontend tool execution (e.g., UI background color updates) [apps/dojo/src/files.json:2-21]().
- **`human_in_the_loop` & `interrupt`**: Workflows supporting task planning, step approval, and mid-execution suspension/resumption [apps/dojo/src/config.ts:33-46]().
- **`tool_based_generative_ui` & `a2ui_dynamic_schema`**: Dynamic generation and streaming of A2UI surfaces based on conversational context [apps/dojo/src/config.ts:54-58]().
- **`shared_state` & `predictive_state_updates`**: Collaborative real-time data synchronization between the agent and the UI workspace [apps/dojo/src/config.ts:60-72]().

For full documentation on each feature category, implementation details, and sample interactions, see [Feature Demonstrations](#8.3).

Sources: [apps/dojo/src/config.ts:19-191](), [apps/dojo/src/files.json:2-21]()

---

# Summary Diagram: Mapping Natural Language "Dojo" Features to Code Entities

Title: Natural Language to Code Entity Mapping
```mermaid
graph TD
    NL_Dojo["Dojo Demo Platform (Natural Language)"]

    NL_Architecture["Architecture Overview"]
    NL_Running["Running Locally"]
    NL_Features["Feature Categories"]

    NL_Dojo --> NL_Architecture
    NL_Dojo --> NL_Running
    NL_Dojo --> NL_Features

    NL_Architecture --- RouteTS["CopilotRuntime Endpoint<br/>apps/dojo/src/app/api/copilotkit/.../route.ts"]
    NL_Architecture --- MenuTS["Menu Configuration<br/>apps/dojo/src/menu.ts"]
    NL_Running --- PkgJSON["Package Scripts<br/>apps/dojo/package.json"]
    NL_Features --- AgenticChatTSX["Agentic Chat UI<br/>apps/dojo/src/files.json"]
    NL_Features --- ConfigTS["Feature Config<br/>apps/dojo/src/config.ts"]

    NL_Architecture -->|"Instantiates Agents"| AgentsTS["agentsIntegrations Map<br/>apps/dojo/src/agents.ts"]
    NL_Running -->|"Orchestrates Stack"| RunScript["run-dojo-everything.js<br/>apps/dojo/scripts/"]
```
Sources: [apps/dojo/src/menu.ts:15-126](), [apps/dojo/src/agents.ts:113-170](), [apps/dojo/src/config.ts:19-191](), [apps/dojo/package.json:5-15]()

---

# Summary Diagram: Agentic Chat Execution Flow

Title: Agentic Chat Execution Flow
```mermaid
graph TD
  UserMsg["User Message: 'Change background'"] --> ChatUI["React Chat Component<br/>agent-spec-langgraph::agentic_chat/page.tsx"]
  ChatUI --> FrontendTool["Frontend Tool Action<br/>useFrontendTool('change_background')"]
  FrontendTool --> RuntimeEndpoint["CopilotRuntime Endpoint<br/>route.ts"]
  RuntimeEndpoint --> BackendAgent["Agent Backend Execution<br/>AbstractAgent subclass in agents.ts"]
  BackendAgent --> LLMock["LLMock Service<br/>@copilotkit/aimock"]
```
Sources: [apps/dojo/src/files.json:2-21](), [apps/dojo/src/agents.ts:1-11](), [apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts:88-115]()

---

## Summary

The Dojo Demo Application serves as the primary showcase and testing platform for the AG-UI protocol, integrating multiple framework adapters, mock LLM infrastructure, and interactive UI components [apps/dojo/package.json:1-15](). By providing high-level integration mapping, automated test workflows, and robust feature demonstrations, Dojo ensures protocol compliance and inter-framework interoperability.

Sources: [apps/dojo/package.json:1-15](), [apps/dojo/src/menu.ts:15-126](), [apps/dojo/src/agents.ts:113-170]()

---

