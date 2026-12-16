<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · page 5 AI Features · fetched 2026-11-19 -->

# AI Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/@n8n/api-types/src/index.ts](packages/@n8n/api-types/src/index.ts)
- [packages/@n8n/api-types/src/schemas/__tests__/instance-ai.schema.test.ts](packages/@n8n/api-types/src/schemas/__tests__/instance-ai.schema.test.ts)
- [packages/@n8n/api-types/src/schemas/instance-ai.schema.ts](packages/@n8n/api-types/src/schemas/instance-ai.schema.ts)
- [packages/@n8n/instance-ai/docs/tools.md](packages/@n8n/instance-ai/docs/tools.md)
- [packages/@n8n/instance-ai/src/agent/__tests__/instance-agent.test.ts](packages/@n8n/instance-ai/src/agent/__tests__/instance-agent.test.ts)
- [packages/@n8n/instance-ai/src/agent/instance-agent.ts](packages/@n8n/instance-ai/src/agent/instance-agent.ts)
- [packages/@n8n/instance-ai/src/agent/system-prompt.ts](packages/@n8n/instance-ai/src/agent/system-prompt.ts)
- [packages/@n8n/instance-ai/src/index.ts](packages/@n8n/instance-ai/src/index.ts)
- [packages/@n8n/instance-ai/src/tools/__tests__/index.test.ts](packages/@n8n/instance-ai/src/tools/__tests__/index.test.ts)
- [packages/@n8n/instance-ai/src/tools/index.ts](packages/@n8n/instance-ai/src/tools/index.ts)
- [packages/@n8n/instance-ai/src/tools/tool-ids.ts](packages/@n8n/instance-ai/src/tools/tool-ids.ts)
- [packages/@n8n/instance-ai/src/types.ts](packages/@n8n/instance-ai/src/types.ts)
- [packages/cli/src/modules/instance-ai/__tests__/instance-ai.adapter.service.security.test.ts](packages/cli/src/modules/instance-ai/__tests__/instance-ai.adapter.service.security.test.ts)
- [packages/cli/src/modules/instance-ai/__tests__/instance-ai.adapter.service.test.ts](packages/cli/src/modules/instance-ai/__tests__/instance-ai.adapter.service.test.ts)
- [packages/cli/src/modules/instance-ai/__tests__/instance-ai.controller.test.ts](packages/cli/src/modules/instance-ai/__tests__/instance-ai.controller.test.ts)
- [packages/cli/src/modules/instance-ai/__tests__/instance-ai.service.test.ts](packages/cli/src/modules/instance-ai/__tests__/instance-ai.service.test.ts)
- [packages/cli/src/modules/instance-ai/instance-ai.adapter.service.ts](packages/cli/src/modules/instance-ai/instance-ai.adapter.service.ts)
- [packages/cli/src/modules/instance-ai/instance-ai.controller.ts](packages/cli/src/modules/instance-ai/instance-ai.controller.ts)
- [packages/cli/src/modules/instance-ai/instance-ai.service.ts](packages/cli/src/modules/instance-ai/instance-ai.service.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/instanceAi.api.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/instanceAi.api.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of n8n's AI capabilities, which encompass conversational AI interfaces, AI-assisted workflow generation, autonomous instance management via intelligent agents, and embedded AI tooling within workflows. These features operate cohesively across the n8n monorepo, bridging natural language inputs with executable automation logic managed by services such as `InstanceAiService` [packages/cli/src/modules/instance-ai/instance-ai.service.ts:1-114]() and exposed via API controllers like `InstanceAiController` [packages/cli/src/modules/instance-ai/instance-ai.controller.ts:69-90]().

As a parent page, it outlines the major AI subsystems and links to dedicated child pages for detailed technical documentation.

Sources: [packages/cli/src/modules/instance-ai/instance-ai.service.ts:1-114](), [packages/cli/src/modules/instance-ai/instance-ai.controller.ts:69-90](), [packages/@n8n/api-types/src/index.ts:1-110]()

---

## Package Layout and Architecture

The AI functionality in n8n is distributed across several complementary packages and modules, each focusing on distinct aspects of AI integration:

| Package / Module               | Key Components                                          | Role and Description                                               |
|-------------------------------|---------------------------------------------------------|-------------------------------------------------------------------|
| `@n8n/ai-workflow-builder.ee` | `WorkflowBuilderAgent`                                  | AI-driven multi-agent system that generates and refines workflow JSON from natural language commands using prompt templates and code/type generation with `@n8n/workflow-sdk`. |
| `@n8n/chat-hub` / CLI chat-hub module | `ChatHubService`, `ChatHubWorkflowService`              | Backend services handling chat session lifecycle, message persistence, model routing, context window management, and runtime dynamic workflow invocation for chat interactions. |
| `@n8n/instance-ai` / CLI instance-ai module | `InstanceAiService`, `InstanceAiAdapterService`, `InstanceAiBuilderDelegateAdapterService` | Autonomous multi-agent system for deep instance-level AI orchestration, including planning, execution, and tool integration with streaming event protocols [packages/cli/src/modules/instance-ai/instance-ai.service.ts:1-135](). |
| `@n8n/api-types`              | Zod Schemas and DTOs (`InstanceAiSendMessageRequest`, etc.) | Shared type definitions and validation schemas for AI configurations, chat models, session states, and instance AI request/response payloads [packages/@n8n/api-types/src/index.ts:1-110](). |
| `@n8n/workflow-sdk`            | `generateWorkflowCode`, `parseWorkflowCode`            | Workflow code and type generation utilities for creating and validating workflows programmatically, leveraged by AI Workflow Builder and Instance AI. |

Sources: [packages/cli/src/modules/instance-ai/instance-ai.service.ts:1-135](), [packages/cli/src/modules/instance-ai/instance-ai.adapter.service.ts:1-108](), [packages/@n8n/api-types/src/index.ts:1-110]()

---

### Diagram 1: Natural Language Space to Code Entity Space (Ingress & Routing)

```mermaid
graph TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    NL["UserChatPromptAndAttachments"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    IAC["InstanceAiController\npackages/cli/src/modules/instance-ai/instance-ai.controller.ts:130-137"]
    IAS["InstanceAiService\npackages/cli/src/modules/instance-ai/instance-ai.service.ts:1-114"]
    IAA["InstanceAiAdapterService\npackages/cli/src/modules/instance-ai/instance-ai.adapter.service.ts:1-108"]
    
    NL -->|POST /instance-ai/chat/:threadId| IAC
    IAC -->|chat() execution| IAS
    IAS -->|domain operations| IAA
  end
```

Sources: [packages/cli/src/modules/instance-ai/instance-ai.controller.ts:130-137](), [packages/cli/src/modules/instance-ai/instance-ai.service.ts:1-114](), [packages/cli/src/modules/instance-ai/instance-ai.adapter.service.ts:1-108]()

---

## AI Subsystems Overview

### 5.1 AI Workflow Builder

The AI Workflow Builder enables users to design and refine workflows on the canvas interactively using natural language instructions. It leverages a multi-agent architecture powered by the `@n8n/ai-workflow-builder.ee` package to interpret prompts and generate/edit workflow JSON. The system employs prompt generation, orchestrates agents for different responsibilities, and uses the `@n8n/workflow-sdk` to produce type-safe workflow code artifacts.

For a thorough technical deep dive, see [AI Workflow Builder](#5.1).

Sources: [packages/@n8n/instance-ai/src/agent/system-prompt.ts:1-35]()

---

### 5.2 Chat Hub Backend System

The Chat Hub backend provides robust management of conversational AI sessions. The `ChatHubService` handles session lifecycle management, persistent message storage, routing across various LLM providers with unified schemas [packages/@n8n/api-types/src/index.ts:35-110](), and enforces conversation context windows. It supports dynamic generation and execution of workflows that correspond to chat interactions using the `@n8n/chat-hub` package, integrating model configurations and context limits for scalable support.

For detailed backend system design and APIs, see [Chat Hub Backend System](#5.2).

Sources: [packages/cli/src/modules/instance-ai/instance-ai.service.ts:31-114](), [packages/@n8n/api-types/src/index.ts:35-110]()

---

### 5.3 Chat Hub Frontend and User Interface

The Chat Hub frontend is a Vue 3 application module embedded within the n8n editor UI. It implements interactive chat components such as `ChatView` for conversation rendering, message streaming, model selection, and agent editing. It manages conversation trees, dynamic UI panels for artifact previews, and integrates WebSocket streaming for real-time chat updates.

For implementation details of frontend components and UX flows, see [Chat Hub Frontend and User Interface](#5.3).

Sources: [packages/cli/src/modules/instance-ai/instance-ai.service.ts:31-114]()

---

### 5.4 AI Agent and Tool Execution

Embedded AI agents execute reasoning loops inside workflow nodes, implementing techniques such as ReAct or function calling. This subsystem relies on the `@n8n/ai-node-sdk` to coordinate calls to LLM chat models, memory systems, vector stores, and external tools. A key integration is the Model Context Protocol (MCP), which allows discovery, registration, and usage of external tools and workflows as callable agents or service tools, including UI settings and client tool integration.

For comprehensive coverage of agent execution and tool calling, see [AI Agent and Tool Execution](#5.4).

Sources: [packages/cli/src/modules/instance-ai/instance-ai.service.ts:81-85]()

---

### 5.5 Instance AI — Autonomous Agent System

Instance AI implements a deep autonomous agent architecture designed to manage the entire n8n instance's AI-driven tasks. Built atop the `@n8n/agents` and `@n8n/instance-ai` packages [packages/@n8n/instance-ai/src/types.ts:1-50](), it adopts a hierarchical orchestration model featuring:

- An orchestrator agent managing sub-agents via `InstanceAiService` [packages/cli/src/modules/instance-ai/instance-ai.service.ts:1-90]().
- Planning, domain-specific execution tools, and workflow building capabilities [packages/@n8n/instance-ai/docs/tools.md:1-65]().
- Observational memory integration and streaming event protocols for incremental state updates.
- Scoped permissions and session-level grants for human-in-the-loop transitions and approvals [packages/@n8n/api-types/src/schemas/instance-ai.schema.ts:60-110]().

Its child pages cover detailed elements such as workflow orchestration tools, sandboxed per-thread environments (using `n8n-sandbox` or Daytona), rich frontend views with streaming interfaces, and evaluation harnesses with built-in LLM judge providers.

For full architecture and subsystem details, see [Instance AI — Autonomous Agent System](#5.5).

Sources: [packages/cli/src/modules/instance-ai/instance-ai.service.ts:1-90](), [packages/@n8n/instance-ai/src/types.ts:1-50](), [packages/@n8n/instance-ai/docs/tools.md:1-65](), [packages/@n8n/api-types/src/schemas/instance-ai.schema.ts:60-110]()

---

### 5.6 Agent Builder and Managed Agents

Agent Builder provides UI-based agent configuration and management capabilities. The frontend includes views like `AgentBuilderView` with editor column tabs, chat interaction panels, channel modal dialogs, and publish workflow buttons. On the backend, the `AgentsService` orchestrates agent lifecycle, knowledge base indexing, runtime state reconstruction, and integration with chat channels.

Agent permissions and knowledge services are tightly coupled to ensure controlled execution and modular, extensible agent capabilities.

For implementation and usage, see [Agent Builder and Managed Agents](#5.6).

Sources: [packages/cli/src/modules/instance-ai/instance-ai.service.ts:80-114]()

---

### Diagram 2: Natural Language Space to Tool Execution and Adapter Dispatch

```mermaid
graph TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    NLP["UserPromptAndToolIntent"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    IAS["InstanceAiService\npackages/cli/src/modules/instance-ai/instance-ai.service.ts:60-65"]
    STR["streamAgentRun\npackages/cli/src/modules/instance-ai/instance-ai.service.ts:61"]
    ADA["InstanceAiAdapterService\npackages/cli/src/modules/instance-ai/instance-ai.adapter.service.ts:1-70"]
    
    NLP -->|invokes workflow tool| IAS
    IAS -->|orchestrates runtime| STR
    STR -->|dispatches execution & builders| ADA
  end
```

Sources: [packages/cli/src/modules/instance-ai/instance-ai.service.ts:60-65](), [packages/cli/src/modules/instance-ai/instance-ai.adapter.service.ts:1-70]()

---

Each of these AI features interlinks to form a cohesive AI capability stack: the Chat Hub enables conversational interaction; AI Workflow Builder translates natural language to workflow JSON; Instance AI provides autonomous orchestration and planning; AI Agent execution embeds intelligence in workflows; and Agent Builder manages AI agents and their lifecycle.

For technical deep dives and implementation specifics, refer to the linked child pages.

# See also
- [AI Workflow Builder](#5.1)
- [Chat Hub Backend System](#5.2)
- [Chat Hub Frontend and User Interface](#5.3)
- [AI Agent and Tool Execution](#5.4)
- [Instance AI — Autonomous Agent System](#5.5)
- [Agent Builder and Managed Agents](#5.6)

---

