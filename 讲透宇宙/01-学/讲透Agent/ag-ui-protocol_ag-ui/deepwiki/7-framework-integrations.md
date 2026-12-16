<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · page 7 Framework Integrations · fetched 2026-11-13 -->

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/a2a/typescript/package.json](integrations/a2a/typescript/package.json)
- [integrations/a2a/typescript/src/__tests__/agent.test.ts](integrations/a2a/typescript/src/__tests__/agent.test.ts)
- [integrations/a2a/typescript/src/__tests__/utils.test.ts](integrations/a2a/typescript/src/__tests__/utils.test.ts)
- [integrations/a2a/typescript/src/agent.ts](integrations/a2a/typescript/src/agent.ts)
- [integrations/a2a/typescript/src/utils.ts](integrations/a2a/typescript/src/utils.ts)
- [integrations/ag2/typescript/package.json](integrations/ag2/typescript/package.json)
- [integrations/agno/typescript/package.json](integrations/agno/typescript/package.json)
- [integrations/community/spring-ai/typescript/LICENSE](integrations/community/spring-ai/typescript/LICENSE)
- [integrations/community/spring-ai/typescript/package.json](integrations/community/spring-ai/typescript/package.json)
- [integrations/community/spring-ai/typescript/src/__tests__/protocol-ceiling.test.ts](integrations/community/spring-ai/typescript/src/__tests__/protocol-ceiling.test.ts)
- [integrations/community/spring-ai/typescript/src/index.ts](integrations/community/spring-ai/typescript/src/index.ts)
- [integrations/crew-ai/typescript/package.json](integrations/crew-ai/typescript/package.json)
- [integrations/llama-index/typescript/package.json](integrations/llama-index/typescript/package.json)
- [integrations/pydantic-ai/typescript/package.json](integrations/pydantic-ai/typescript/package.json)
- [integrations/server-starter-all-features/typescript/package.json](integrations/server-starter-all-features/typescript/package.json)
- [integrations/server-starter/typescript/package.json](integrations/server-starter/typescript/package.json)
- [integrations/vercel-ai-sdk/typescript/package.json](integrations/vercel-ai-sdk/typescript/package.json)
- [integrations/watsonx/typescript/package.json](integrations/watsonx/typescript/package.json)
- [middlewares/a2a-middleware/package.json](middlewares/a2a-middleware/package.json)
- [middlewares/mcp-apps-middleware/package.json](middlewares/mcp-apps-middleware/package.json)
- [middlewares/middleware-starter/package.json](middlewares/middleware-starter/package.json)

</details>



This section provides a high-level overview of the numerous agent framework integrations maintained in the AG-UI repository. Each integration adapts a particular AI or agent framework to translate its native interactions and state into AG-UI protocol events, enabling seamless interoperability with any AG-UI client or frontend.

AG-UI functions as a vendor-neutral, bi-directional protocol layer focused on the interactive Agent-User surface, complementing broader ecosystem layers like MCP (tool middleware) and A2A (agent-to-agent orchestration) [README.md:5-66]().

---

## Supported Integrations

The monorepo supports over 15 distinct framework integrations, implemented in Python, TypeScript, .NET, and beyond. These integrations vary from first-party middleware to third-party and community adapters, such as `@ag-ui/a2a` [integrations/a2a/typescript/package.json:1-60](), `@ag-ui/watsonx` [integrations/watsonx/typescript/package.json:1-62](), `@ag-ui/spring-ai` [integrations/community/spring-ai/typescript/package.json:1-57](), and `@ag-ui/llamaindex` [integrations/llama-index/typescript/package.json:1-57]().

| Integration                   | Directory                         | Languages        | Representative Dojo Features                                 |
|------------------------------|----------------------------------|------------------|--------------------------------------------------------------|
| LangGraph                    | `integrations/langgraph/`         | Python, TypeScript | `agentic_chat`, `human_in_the_loop`, `subgraphs`, `predictive_state_updates` |
| Google ADK Middleware        | `integrations/adk-middleware/`    | Python           | `human_in_the_loop`, `predictive_state_updates`, `shared_state` |
| Mastra                       | `integrations/mastra/`            | TypeScript       | `agentic_chat`, `backend_tool_rendering`, `shared_state`     |
| Microsoft Agent Framework     | `integrations/microsoft-agent-framework/` | Python, .NET | `agentic_generative_ui`, `predictive_state_updates`          |
| Pydantic AI                  | `integrations/pydantic-ai/`       | Python           | `agentic_chat`, `tool_based_generative_ui`                   |
| CrewAI                       | `integrations/crew-ai/`           | Python, TypeScript | `agentic_chat`, `agentic_generative_ui`                      |
| Agno                         | `integrations/agno/`              | Python           | `agentic_chat`, `backend_tool_rendering`                      |
| LlamaIndex                   | `integrations/llama-index/`       | Python           | `agentic_chat`, `shared_state`                                |
| AG2                          | `integrations/ag2/`               | Python           | `agentic_chat`, `human_in_the_loop`                           |
| AWS Strands                  | `integrations/aws-strands/`       | Python, TypeScript | `agentic_chat`, `backend_tool_rendering`                      |
| Claude Agent SDK             | `integrations/claude-agent-sdk/` | Python, TypeScript | `agentic_chat`                                               |
| Langroid                     | `integrations/langroid/`          | Python           | `agentic_chat`                                               |
| Vercel AI SDK                | `integrations/vercel-ai-sdk/`     | TypeScript       | `agentic_chat`                                               |
| Agent Spec                   | `integrations/agent-spec/`        | Python           | `agentic_chat`                                               |

Many of these integrations are demonstrated and validated in the Dojo demo application, showcasing critical features and compatibility [apps/dojo/src/menu.ts:14-288](), [apps/dojo/src/agents.ts:40-190](), [apps/dojo/scripts/run-dojo-everything.js:58-250]().

Sources: [README.md:5-66](), [integrations/a2a/typescript/package.json:1-60](), [integrations/watsonx/typescript/package.json:1-62](), [integrations/community/spring-ai/typescript/package.json:1-57](), [integrations/llama-index/typescript/package.json:1-57](), [apps/dojo/src/menu.ts:14-288](), [apps/dojo/src/agents.ts:40-190](), [apps/dojo/scripts/run-dojo-everything.js:58-250]()

---

## Integration Patterns

AG-UI integrations typically fall into two architectural patterns based on the framework’s language and runtime characteristics:

### Pattern 1 — Standalone Python Server (EventEncoder + FastAPI)

In this pattern, the agent runtime operates as a standalone Python server exposing HTTP endpoints (usually via FastAPI) that stream events in the AG-UI protocol. The native framework emits events that the integration adapts by converting them into AG-UI event classes and serializing using the `EventEncoder` to SSE streams [integrations/langgraph/python/ag_ui_langgraph/agent.py:126-182]().

### Pattern 2 — In-Process TypeScript Middleware (`AbstractAgent` subclass)

Here, the integration runs inside the same Node.js environment as the AG-UI client stack. The agent adapter extends the `AbstractAgent` base class (as seen in `A2AAgent` [integrations/a2a/typescript/src/agent.ts:36-67]()), overriding the `run()` method to orchestrate generation, event production, and streaming. The integration uses observable event pipelines to translate from the native framework’s outputs to AG-UI events in memory.

Sources: [integrations/langgraph/python/ag_ui_langgraph/agent.py:126-182](), [integrations/a2a/typescript/src/agent.ts:36-67](), [apps/dojo/scripts/run-dojo-everything.js:58-250]()

---

## Integration Architecture

### Protocol Bridge Patterns Illustration

```mermaid
graph TD
    subgraph PythonFastAPI["Python FastAPI Integration"]
        FastAPI_App["FastAPIApp"]
        LangGraph_FastAPI_Endpoint["LangGraphFastAPIEndpoint"]
        LangGraphAgent_Py["LangGraphAgentPy"]
        EventEncoder_Py["EventEncoderPy"]
        HttpAgent_TS["HttpAgentTS"]

        FastAPI_App --> LangGraph_FastAPI_Endpoint
        LangGraph_FastAPI_Endpoint --> LangGraphAgent_Py
        LangGraphAgent_Py --> EventEncoder_Py
        EventEncoder_Py --> HttpAgent_TS
    end

    subgraph TypeScriptMiddleware["TypeScript Node Middleware Integration"]
        Dojo_App["DojoApp"]
        LangGraphAgent_TS["LangGraphAgentTS"]
        AbstractAgent_TS["AbstractAgentTS"]
        Observable_Events["ObservableEvents"]

        Dojo_App --> LangGraphAgent_TS
        LangGraphAgent_TS --> AbstractAgent_TS
        LangGraphAgent_TS --> Observable_Events
    end

    LangGraphAgent_Py -. "defined in" .-> "integrations/langgraph/python/ag_ui_langgraph/agent.py"
    LangGraphAgent_TS -. "defined in" .-> "integrations/langgraph/typescript/src/agent.ts"
    EventEncoder_Py -. "defined in" .-> "sdks/python/ag_ui/encoder/__init__.py"
    HttpAgent_TS -. "defined in" .-> "sdks/typescript/packages/client/src/http-agent/http-agent.ts"
    AbstractAgent_TS -. "defined in" .-> "sdks/typescript/packages/client/src/abstract-agent/abstract-agent.ts"
```

Sources: [integrations/langgraph/python/ag_ui_langgraph/agent.py:126-182](), [integrations/langgraph/typescript/src/agent.ts:187-210](), [apps/dojo/scripts/run-dojo-everything.js:102-133]()

---

## Code Entity Map: Frameworks to AG-UI SDKs

### Class-Adapter to SDK Core Entity Mapping

```mermaid
graph BT
    subgraph FrameworkAdapters["Framework-Specific Adapter Agents"]
        LangGraphAgent_TS["LangGraphAgentTS"]
        LangGraphAgent_Py["LangGraphAgentPy"]
        ADKAgent["ADKAgent"]
        MastraAgent["MastraAgent"]
        PydanticAIAgent["PydanticAIAgent"]
        CrewAIAgent["CrewAIAgent"]
        AgnoAgent["AgnoAgent"]
        LlamaIndexAgent["LlamaIndexAgent"]
        Ag2Agent["Ag2Agent"]
        AWSStrandsAgent["AWSStrandsAgent"]
        ClaudeAgentSdkAgent["ClaudeAgentSdkAgent"]
        LangroidHttpAgent["LangroidHttpAgent"]
        VercelAISDKAgent["VercelAISDKAgent"]
    end

    subgraph SDKCore["AG-UI SDK Core Entities"]
        AbstractAgent["AbstractAgentTS"]
        HttpAgent["HttpAgentTS"]
        EventEncoder["EventEncoderPy"]
    end

    LangGraphAgent_TS --> AbstractAgent
    LangGraphAgent_Py --> EventEncoder
    ADKAgent --> HttpAgent
    MastraAgent --> AbstractAgent
    PydanticAIAgent --> HttpAgent
    CrewAIAgent --> HttpAgent
    AgnoAgent --> HttpAgent
    LlamaIndexAgent --> HttpAgent
    Ag2Agent --> HttpAgent
    AWSStrandsAgent --> HttpAgent
    ClaudeAgentSdkAgent --> HttpAgent
    LangroidHttpAgent --> HttpAgent
    VercelAISDKAgent --> AbstractAgent

    LangGraphAgent_TS -. "file" .-> "integrations/langgraph/typescript/src/agent.ts"
    LangGraphAgent_Py -. "file" .-> "integrations/langgraph/python/ag_ui_langgraph/agent.py"
    ADKAgent -. "src" .-> "apps/dojo/src/agents.ts"
    MastraAgent -. "src" .-> "apps/dojo/src/agents.ts"
    PydanticAIAgent -. "src" .-> "apps/dojo/src/agents.ts"
    CrewAIAgent -. "src" .-> "apps/dojo/src/agents.ts"
    AgnoAgent -. "src" .-> "apps/dojo/src/agents.ts"
    LlamaIndexAgent -. "src" .-> "apps/dojo/src/agents.ts"
    Ag2Agent -. "src" .-> "apps/dojo/src/agents.ts"
    AWSStrandsAgent -. "src" .-> "apps/dojo/src/agents.ts"
    ClaudeAgentSdkAgent -. "src" .-> "apps/dojo/scripts/run-dojo-everything.js"
    LangroidHttpAgent -. "src" .-> "apps/dojo/src/agents.ts"
    VercelAISDKAgent -. "src" .-> "apps/dojo/src/agents.ts"
```

Sources: [apps/dojo/src/agents.ts:40-190](), [integrations/langgraph/typescript/src/agent.ts:187-187](), [integrations/langgraph/python/ag_ui_langgraph/agent.py:126-126](), [apps/dojo/scripts/run-dojo-everything.js:222-248]()

---

## Feature Support Matrix

The Dojo demo application functions as a living feature matrix showcasing and validating integration capabilities through end-to-end tests [apps/dojo/src/menu.ts:14-288]().

| Feature                   | Description                               | Representative Implementations                           |
|---------------------------|-----------------------------------------|---------------------------------------------------------|
| `agentic_chat`            | Basic conversational chat with streaming | LangGraph, Mastra, CrewAI, Pydantic AI, Claude SDK      |
| `human_in_the_loop`       | User interrupts and decision workflows  | LangGraph, Google ADK, AG2                              |
| `predictive_state_updates`| Real-time incremental state streaming   | LangGraph, Google ADK, Microsoft Agent Framework        |
| `subgraphs`               | Multi-agent or task handoff management   | LangGraph                                                |
| `reasoning_extraction`    | Streaming internal reasoning traces      | LangGraph                                                |
| `backend_tool_rendering`  | Agent tool invocation and UI integration | Mastra, AWS Strands                                     |
| `shared_state`            | Streamed shared memory or context state  | LangGraph, Google ADK, Microsoft Agent Framework        |
| `tool_based_generative_ui`| Structured dynamic UI from tools         | Mastra, Pydantic AI, Claude Managed Agents              |

Sources: [apps/dojo/src/menu.ts:14-288](), [apps/dojo/src/files.json:2-21](), [integrations/langgraph/typescript/src/types.ts:144-148]()

---

## Subsection Guide

For comprehensive details, configuration, and code examples, please refer to the respective child pages:

- **[Integration Patterns and Architecture](#7.1)** — Common integration styles, partnership vs first-party middleware, `AbstractAgent` subclasses, and endpoint helpers.
- **[LangGraph Integration](#7.2)** — LangGraph adapters in both TypeScript and Python, streaming modes, message conversion, subgraph management, interrupts, and middleware.
- **[Google ADK Middleware Integration](#7.3)** — Google ADK middleware system, `ADKAgent`, event translation mechanisms, session handling, and HTTP endpoints.
- **[AWS Strands Integration](#7.4)** — AWS Strands integration including `StrandsAgent` adapter, session reconciliation, multi-agent orchestration, and frontend tools.
- **[Mastra Integration](#7.5)** — `MastraAgent` class, chunk processing, working memory, tool approval gates, and message conversion.
- **[CrewAI Integration](#7.6)** — CrewAI Python integration including server endpoints, SDK usage, and shared-state streaming.
- **[Claude Agent SDK and Claude Managed Agents](#7.7)** — Anthropic Claude Agent SDK adapters and managed agents ecosystem across TypeScript, Python, and .NET.
- **[Microsoft Agent Framework Integration](#7.8)** — Python and .NET integrations for Microsoft's Agent Framework and Dojo example scenarios.
- **[Agno, LlamaIndex, Pydantic AI, and Other Integrations](#7.9)** — Agno, LlamaIndex, Pydantic AI, AG2, Langroid, LangChain, Vercel AI SDK, Agent Spec, and server-starter templates.
- **[Community and Emerging Integrations](#7.10)** — Community-supported adapters such as Cloudflare Agents, Firebase Genkit (Go), Spring AI, IBM Watsonx, and the A2A protocol integration.
- **[Antigravity Integration](#7.11)** — Integrations/antigravity Python and TypeScript packages: agent run loop, harness pool, UI bridge, session manager, and event translator.

Sources: [apps/dojo/src/menu.ts:14-288](), [apps/dojo/src/agents.ts:6-50](), [integrations/langgraph/typescript/src/agent.ts:187-187](), [integrations/langgraph/python/ag_ui_langgraph/agent.py:126-126]()

---

