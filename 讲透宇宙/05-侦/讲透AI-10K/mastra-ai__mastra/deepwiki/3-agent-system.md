<!-- source: DeepWiki mcp.deepwiki.com · repo mastra-ai/mastra · page 3 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/common-zebras-hide.md](.changeset/common-zebras-hide.md)
- [.changeset/eleven-ties-speak.md](.changeset/eleven-ties-speak.md)
- [.changeset/sunny-bushes-train.md](.changeset/sunny-bushes-train.md)
- [client-sdks/client-js/src/client.ts](client-sdks/client-js/src/client.ts)
- [client-sdks/client-js/src/resources/agent.client-tools.test.ts](client-sdks/client-js/src/resources/agent.client-tools.test.ts)
- [client-sdks/client-js/src/resources/agent.test.ts](client-sdks/client-js/src/resources/agent.test.ts)
- [client-sdks/client-js/src/resources/agent.ts](client-sdks/client-js/src/resources/agent.ts)
- [client-sdks/client-js/src/resources/observability.test.ts](client-sdks/client-js/src/resources/observability.test.ts)
- [client-sdks/client-js/src/resources/observability.ts](client-sdks/client-js/src/resources/observability.ts)
- [client-sdks/client-js/src/route-types.generated.ts](client-sdks/client-js/src/route-types.generated.ts)
- [client-sdks/client-js/src/types.ts](client-sdks/client-js/src/types.ts)
- [client-sdks/client-js/src/utils/ai-sdk-v4/ai-sdk-v4.test.ts](client-sdks/client-js/src/utils/ai-sdk-v4/ai-sdk-v4.test.ts)
- [client-sdks/client-js/src/utils/ai-sdk-v4/data-stream-parts.ts](client-sdks/client-js/src/utils/ai-sdk-v4/data-stream-parts.ts)
- [client-sdks/client-js/src/utils/ai-sdk-v4/fix-json.ts](client-sdks/client-js/src/utils/ai-sdk-v4/fix-json.ts)
- [client-sdks/client-js/src/utils/ai-sdk-v4/index.ts](client-sdks/client-js/src/utils/ai-sdk-v4/index.ts)
- [client-sdks/client-js/src/utils/ai-sdk-v4/parse-partial-json.ts](client-sdks/client-js/src/utils/ai-sdk-v4/parse-partial-json.ts)
- [client-sdks/react/src/agent/hooks.test.ts](client-sdks/react/src/agent/hooks.test.ts)
- [client-sdks/react/src/agent/hooks.ts](client-sdks/react/src/agent/hooks.ts)
- [docs/src/content/en/reference/agents/agent.mdx](docs/src/content/en/reference/agents/agent.mdx)
- [docs/src/content/en/reference/client-js/agents.mdx](docs/src/content/en/reference/client-js/agents.mdx)
- [packages/_internals/auth/src/ee/interfaces/permissions.generated.ts](packages/_internals/auth/src/ee/interfaces/permissions.generated.ts)
- [packages/cli/src/commands/api/route-metadata.generated.ts](packages/cli/src/commands/api/route-metadata.generated.ts)
- [packages/core/src/agent/agent.ts](packages/core/src/agent/agent.ts)
- [packages/core/src/agent/thread-stream-runtime.ts](packages/core/src/agent/thread-stream-runtime.ts)
- [packages/core/src/agent/types.ts](packages/core/src/agent/types.ts)
- [packages/server/src/server/handlers/agents.test.ts](packages/server/src/server/handlers/agents.test.ts)
- [packages/server/src/server/handlers/agents.ts](packages/server/src/server/handlers/agents.ts)
- [packages/server/src/server/handlers/observability.test.ts](packages/server/src/server/handlers/observability.test.ts)
- [packages/server/src/server/schemas/agents.ts](packages/server/src/server/schemas/agents.ts)
- [packages/server/src/server/server-adapter/routes/agents.ts](packages/server/src/server/server-adapter/routes/agents.ts)
- [packages/server/src/server/server-adapter/routes/observability.ts](packages/server/src/server/server-adapter/routes/observability.ts)

</details>



The Agent System is Mastra's execution engine for LLM-powered autonomous agents. It orchestrates the interaction between language models, tools, memory, processors, and multi-agent network topologies to enable robust agentic behavior. This page provides a high-level overview of the agent architecture and its subsystems. 

For detailed technical specifications, configuration options, and deep dives into individual subsystems, follow the links provided in each subsection below.

Sources: [packages/core/src/agent/agent.ts:1-200](), [packages/core/src/agent/types.ts:1-100]()

---

## Agent Architecture Overview

```mermaid
graph TB
    subgraph "Agent System Subsystems"
        Agent["AgentClass<br/>[packages/core/src/agent/agent.ts:1-200]()"]
        Loop["Agentic Loop (The Loop)<br/>[packages/core/src/llm/model/model.loop.ts:1-50]()"]
        LLM["LLM Integration & Router<br/>[packages/core/src/llm/model/router.ts:1-50]()"]
        Tools["Tools & Execution Context<br/>[packages/core/src/tools/index.ts:1-30]()"]
        Memory["Memory & MessageList<br/>[packages/core/src/memory/memory.ts:1-40]()"]
        Processors["Input/Output Processors<br/>[packages/core/src/processors/runner.ts:1-50]()"]
        Browser["Browser Automation<br/>[packages/core/src/browser/browser.ts:1-30]()"]
        Channels["Channels & Signals<br/>[packages/core/src/channels/agent-channels.ts:1-30]()"]
        Durable["Durable Agents<br/>[packages/core/src/agent/agent.ts:40-60]()"]
    end

    Agent --> Loop
    Loop --> LLM
    Loop --> Tools
    Agent --> Memory
    Loop --> Processors
    Agent --> Browser
    Agent --> Channels
    Agent --> Durable
```

Sources: [packages/core/src/agent/agent.ts:1-200](), [packages/core/src/llm/model/model.loop.ts:1-50]()

---

## 3.1. Agent Configuration and Execution
The `Agent` class serves as the primary entry point for managing agent lifecycle operations, constructor parameters, and execution triggers such as `generate()` and `stream()` [packages/core/src/agent/agent.ts:1-200](). It accepts a rich set of configuration options covering instructions, models, tools, memory, and processors.

For details on constructor options, method signatures, and execution flow, see [Agent Configuration and Execution](#3.1).

Sources: [packages/core/src/agent/agent.ts:1-200]()

---

## 3.2. LLM Integration and Model Router
Mastra integrates with various language model providers using the Vercel AI SDK and custom compatibility wrappers. The model router system handles model selection, fallback chains, and AI SDK version interoperability (v1, v2, v3) through `MastraLLMVNext` [packages/core/src/llm/model/model.loop.ts:1-50]().

For details on model routing, fallbacks, and version compatibility, see [LLM Integration and Model Router](#3.2).

Sources: [packages/core/src/llm/model/model.loop.ts:1-50](), [packages/core/src/llm/model/router.ts:1-50]()

---

## 3.3. Tool Integration and Execution
Agents can invoke tools defined via `CoreToolBuilder`, client-side tools, and Model Context Protocol (MCP) servers. The tool execution subsystem handles tool validation, execution context resolution, and interactive tool approval or suspension workflows.

For details on tool calling, builders, and approval mechanisms, see [Tool Integration and Execution](#3.3).

Sources: [packages/core/src/tools/index.ts:1-30]()

---

## 3.4. Agent Memory System
Conversation persistence and context management are handled by the agent memory system [packages/core/src/memory/memory.ts:1-40](). It utilizes `MessageList` to manage thread-based conversation state, resource scoping, semantic recall, and memory processors.

For details on thread scoping, message storage, and recall flows, see [Agent Memory System](#3.4).

Sources: [packages/core/src/agent/message-list/index.ts:1-30](), [packages/core/src/memory/memory.ts:1-40]()

---

## 3.5. Input and Output Processors
The processor pipeline inspects and transforms messages before and after LLM execution. Components like `PrepareStepProcessor` and the `TripWire` mechanism enable content moderation, early termination, and state management.

For details on the processor pipeline and TripWire semantics, see [Input and Output Processors](#3.5).

Sources: [packages/core/src/processors/runner.ts:1-50]()

---

## 3.6. Structured Output and Schema Validation
Agents support structured output generation by enforcing Zod schemas or JSON Schema definitions. This subsystem handles schema conversion, validation, and JSON repair routines for tool calls and model responses.

For details on structured output modes and schema validation, see [Structured Output and Schema Validation](#3.6).

Sources: [packages/core/src/schema/index.ts:1-16]()

---

## 3.7. Agent Networks and Multi-Agent Collaboration
Multi-agent systems allow agents to collaborate via network topologies and tool-based agent invocation. The network runner coordinates agent-to-agent communication, delegation hooks, and task completion evaluation.

For details on multi-agent routing and network topologies, see [Agent Networks and Multi-Agent Collaboration](#3.7).

Sources: [packages/core/src/loop/network/index.ts:1-50]()

---

## 3.8. Agentic Execution Loop (The Loop)
The agentic loop drives multi-turn reasoning, controlling the iteration cycle between LLM execution steps, tool calls, and stream processing.

For a deep dive into loop architecture and iteration control, see [Agentic Execution Loop (The Loop)](#3.8).

Sources: [packages/core/src/llm/model/model.loop.ts:50-200]()

---

## 3.9. Browser Automation and Web Interaction
Mastra provides a browser abstraction layer (`MastraBrowser`) alongside integrations with tools like AgentBrowser, Stagehand, and Firecrawl. Browser sessions are scoped to threads and resources for secure web interaction.

For details on browser sessions and tool surfaces, see [Browser Automation and Web Interaction](#3.9).

Sources: [packages/core/src/browser/browser.ts:1-30]()

---

## 3.10. Agent Channels and Signal System
Agent channels enable communication across external messaging platforms (Slack, Telegram, Discord) and inter-agent signaling via the `sendSignal` API and `AgentChannels` interface.

For details on channel providers and agent signals, see [Agent Channels and Signal System](#3.10).

Sources: [packages/core/src/channels/agent-channels.ts:1-30]()

---

## 3.11. Agent SDK Wrappers (Claude, Cursor, OpenAI)
The `agent-sdks` packages wrap third-party agent runtimes as Mastra-compatible SubAgents (`ClaudeSDKAgent`, `CursorSDKAgent`, `OpenAISDKAgent`), bridging external run loops into standard Mastra generate and stream pipelines.

For details on third-party SDK integration, see [Agent SDK Wrappers (Claude, Cursor, OpenAI)](#3.11).

Sources: [packages/core/src/agent/subagent.ts:1-50]()

---

## 3.12. AgentController and Interactive Sessions
`AgentController` manages interactive, long-running agent sessions with workspace resolution, thread locking, and built-in task tools.

For details on interactive session identity and workspace binding, see [AgentController and Interactive Sessions](#3.12).

Sources: [packages/core/src/agent/agent.ts:150-220]()

---

## 3.13. Durable Agents
Durable agents provide fault-tolerant execution via durable workflow steps (`llm-execution`, `tool-call`, `llm-mapping`), snapshot pruning, run recovery, and Inngest durable agent variants.

For details on durable agent runtimes and run recovery, see [Durable Agents](#3.13).

Sources: [packages/core/src/agent/agent.ts:40-60]()

---

