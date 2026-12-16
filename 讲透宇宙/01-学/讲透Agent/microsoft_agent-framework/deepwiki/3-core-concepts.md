<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · page 3 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/004-python-function-calling-loop.md](docs/specs/004-python-function-calling-loop.md)
- [python/packages/anthropic/README.md](python/packages/anthropic/README.md)
- [python/packages/anthropic/agent_framework_anthropic/__init__.py](python/packages/anthropic/agent_framework_anthropic/__init__.py)
- [python/packages/anthropic/agent_framework_anthropic/_chat_client.py](python/packages/anthropic/agent_framework_anthropic/_chat_client.py)
- [python/packages/anthropic/tests/test_anthropic_client.py](python/packages/anthropic/tests/test_anthropic_client.py)
- [python/packages/core/agent_framework/_agents.py](python/packages/core/agent_framework/_agents.py)
- [python/packages/core/agent_framework/_clients.py](python/packages/core/agent_framework/_clients.py)
- [python/packages/core/agent_framework/_compaction.py](python/packages/core/agent_framework/_compaction.py)
- [python/packages/core/agent_framework/_serialization.py](python/packages/core/agent_framework/_serialization.py)
- [python/packages/core/agent_framework/_tools.py](python/packages/core/agent_framework/_tools.py)
- [python/packages/core/agent_framework/_types.py](python/packages/core/agent_framework/_types.py)
- [python/packages/core/agent_framework/observability.py](python/packages/core/agent_framework/observability.py)
- [python/packages/core/tests/core/test_agents.py](python/packages/core/tests/core/test_agents.py)
- [python/packages/core/tests/core/test_clients.py](python/packages/core/tests/core/test_clients.py)
- [python/packages/core/tests/core/test_compaction.py](python/packages/core/tests/core/test_compaction.py)
- [python/packages/core/tests/core/test_function_invocation_logic.py](python/packages/core/tests/core/test_function_invocation_logic.py)
- [python/packages/core/tests/core/test_observability.py](python/packages/core/tests/core/test_observability.py)
- [python/packages/core/tests/core/test_serializable_mixin.py](python/packages/core/tests/core/test_serializable_mixin.py)
- [python/packages/core/tests/core/test_tools.py](python/packages/core/tests/core/test_tools.py)
- [python/packages/core/tests/core/test_types.py](python/packages/core/tests/core/test_types.py)
- [python/samples/02-agents/compaction/README.md](python/samples/02-agents/compaction/README.md)

</details>



## Purpose and Scope

This document introduces the fundamental abstractions and systems that form the foundation of the Microsoft Agent Framework. These core concepts are consistent across both Python and .NET implementations, providing a unified mental model for building AI agents and multi-agent workflows.

**Scope**: This page provides high-level conceptual overviews and shows how the main components relate to each other. For detailed implementation specifics, see the child pages linked throughout this document and at the bottom.

Sources:  
[python/packages/core/agent_framework/_agents.py:20-24]()  
[python/packages/core/agent_framework/_clients.py:92-140]()

---

## Framework Architecture Overview

The Agent Framework is designed with a layered architecture that distinctly separates responsibilities, enhancing modularity and extensibility. At the top, agents coordinate conversations utilizing chat clients that provide access to LLM providers. Supporting systems like tools, memory, and observability enrich interactions and state management. Middleware and cross-cutting concerns operate throughout these layers.

Title: "CoreFrameworkComponentsAndLayerRelations"
```mermaid
graph TB
    subgraph "AgentLayer"
        AgentProto["SupportsAgentRun"]
        ChatAgent["Agent"]
    end
    
    subgraph "ChatClientLayer"
        ChatClientProto["SupportsChatGetResponse"]
        BaseChatClient["BaseChatClient"]
    end
    
    subgraph "MessageLayer"
        ChatMessage["Message"]
        ChatResponse["ChatResponse"]
        ChatResponseUpdate["ChatResponseUpdate"]
        AgentResponse["AgentResponse"]
    end
    
    subgraph "ToolSystem"
        ToolProto["ToolTypes"]
        FunctionTool["FunctionTool"]
        MCPTool["MCPTool"]
    end
    
    subgraph "MemoryAndState"
        AgentSession["AgentSession"]
        HistoryProvider["HistoryProvider"]
        ContextProvider["ContextProvider"]
    end
    
    subgraph "CrossCutting"
        Middleware["FunctionMiddleware"]
        Observability["AgentTelemetryLayer"]
    end
    
    ChatAgent --> AgentProto
    ChatAgent --> ChatClientProto
    BaseChatClient --> ChatClientProto
    
    ChatAgent --> ChatMessage
    ChatClientProto --> ChatResponse
    ChatClientProto --> ChatResponseUpdate
    ChatAgent --> AgentResponse
    ChatAgent --> ToolProto
    FunctionTool --> ToolProto
    MCPTool --> ToolProto
    ChatAgent --> AgentSession
    AgentSession --> HistoryProvider
    AgentSession --> ContextProvider
    ChatAgent --> Middleware
    ChatAgent --> Observability
    ChatClientProto --> Observability
```

Sources:  
[python/packages/core/agent_framework/_agents.py:20-24]()  
[python/packages/core/agent_framework/_clients.py:92-140]()  
[python/packages/core/agent_framework/_tools.py:26-40]()  
[python/packages/core/agent_framework/_sessions.py:37-45]()  
[python/packages/core/agent_framework/_middleware.py:30-37]()

---

## Fundamental Concepts Overview

### Agents and Chat Clients
Agents are the central abstraction representing AI-powered entities that engage in conversations or workflows. They encapsulate conversation logic, state management, and orchestration. Chat clients abstract underlying LLM provider interactions, handling requests, responses, streaming, and middleware layering.
For details, see [Agents and Chat Clients](#3.1).

Sources:  
[python/packages/core/agent_framework/_agents.py:20-24]()  
[python/packages/core/agent_framework/_clients.py:92-140]()

### Provider Integrations
The framework integrates with a wide breadth of AI platforms and LLM providers—including OpenAI, Azure OpenAI, Azure AI Foundry, Anthropic, Gemini, Ollama, Bedrock, and Mistral—exposing a uniform client interface while respecting platform-specific features.
For details, see [Provider Integrations](#3.2).

Sources:  
[python/packages/anthropic/agent_framework_anthropic/_chat_client.py:50-56]()

### Tools and Function Calling
Tools extend agent capabilities by enabling execution of local functions (`@tool` in Python, `AIFunction` in C#), hosted cloud tools (like Code Interpreter and Web Search), and dynamic Model Context Protocol (MCP) tool servers.
For details, see [Tools and Function Calling](#3.3).

Sources:  
[python/packages/core/agent_framework/_tools.py:26-90]()

### Memory and Context Management
Maintaining conversation state, history, and contextual enrichment is handled via sessions (`AgentSession`), context providers (`ContextProvider`), and history persistence providers backed by stores like Redis, Cosmos DB, or vector databases.
For details, see [Memory and Context Management](#3.4).

Sources:  
[python/packages/core/agent_framework/_sessions.py:37-55]()

### Agent-to-Agent Communication (A2A)
The framework supports structured Agent-to-Agent (A2A) communication protocols, allowing autonomous agents to delegate tasks, exchange messages, and integrate seamlessly via ASP.NET Core or FastAPI endpoints.
For details, see [Agent-to-Agent Communication (A2A)](#3.5).

Sources:  
[python/packages/core/agent_framework/_agents.py:20-24]()

### Observability and Monitoring
Comprehensive OpenTelemetry integration tracks agent invocations, chat client requests, and tool execution lifecycles through standardized spans (`OtelAttr`), metric histograms for latency/tokens, and structured logging.
For details, see [Observability and Monitoring](#3.6).

Sources:  
[python/packages/core/agent_framework/observability.py:55-75]()  
[python/packages/core/agent_framework/observability.py:155-188]()

### Middleware System
Middleware layers provide interception points for agent hooks, function invocation execution (`FunctionInvocationLayer`), and telemetry tracing (`ChatTelemetryLayer`) without altering core agent logic.
For details, see [Middleware System](#3.7).

Sources:  
[python/packages/core/agent_framework/_middleware.py:30-40]()

### Data Governance with Purview
Microsoft Purview integration provides enterprise data governance, real-time policy evaluation, and content auditing across .NET and Python agent applications.
For details, see [Data Governance with Purview](#3.8).

Sources:  
[python/packages/core/agent_framework/_types.py:1-10]()

### CodeAct and Code Execution
The CodeAct pattern allows LLMs to drive dynamic code execution securely across backends like Hyperlight, LocalCodeAct, and shell tool environments.
For details, see [CodeAct and Code Execution](#3.9).

Sources:  
[python/packages/anthropic/agent_framework_anthropic/_chat_client.py:67-74]()

### Security and Prompt Injection Defense
The FIDES prompt injection defense system and security modules offer content trust levels and security hardening to safeguard agent executions.
For details, see [Security and Prompt Injection Defense](#3.10).

Sources:  
[python/packages/core/agent_framework/_tools.py:140-160]()

---

## Summary Matrix

| Concept | Role | Relevant Code Entities |
| --- | --- | --- |
| Agent | Coordinators of conversation, tooling, and state | `Agent`, `SupportsAgentRun`, `AIAgent` |
| Chat Client | Interface to LLM provider APIs | `SupportsChatGetResponse`, `BaseChatClient`, `IChatClient` |
| Message & Content | Unified conversation turn and payload model | `Message`, `Content` |
| Tools & Function Call | Mechanisms to extend LLM interaction with external code | `FunctionTool`, `MCPTool`, `FunctionInvocationContext` |
| Memory & Context | Conversation session and dynamic context management | `AgentSession`, `HistoryProvider`, `ContextProvider` |
| Observability | Instrumentation for telemetry and diagnostics | `AgentTelemetryLayer`, `ChatTelemetryLayer`, `OtelAttr` |
| Middleware | Interception layers for extensibility | `FunctionInvocationLayer`, `ChatMiddlewareLayer` |

Sources:  
[python/packages/core/agent_framework/_agents.py:20-24]()  
[python/packages/core/agent_framework/_clients.py:92-140]()  
[python/packages/core/agent_framework/_tools.py:26-90]()  
[python/packages/core/agent_framework/_sessions.py:37-45]()  
[python/packages/core/agent_framework/observability.py:55-75]()  

---

## Child Pages

- [Agents and Chat Clients](#3.1) — Explain the agent abstraction and chat client architecture
- [Provider Integrations](#3.2) — Overview of AI provider integrations
- [Tools and Function Calling](#3.3) — Explain the tool system including function tools, hosted tools, and MCP
- [Memory and Context Management](#3.4) — Overview of session management, context providers, and chat history
- [Agent-to-Agent Communication (A2A)](#3.5) — Explain the A2A protocol for agent communication
- [Observability and Monitoring](#3.6) — Document OpenTelemetry integration, tracing, and metrics
- [Middleware System](#3.7) — Explain the middleware architecture and hooks
- [Data Governance with Purview](#3.8) — Document Microsoft Purview integration
- [CodeAct and Code Execution](#3.9) — Document the CodeAct pattern for LLM-driven code execution
- [Security and Prompt Injection Defense](#3.10) — Document the FIDES prompt injection defense system

---

# Supplementary Diagrams Bridging Natural Language Space to Code Entity Space

### Diagram 1: Agent and Chat Client Natural Language to Python Code Entities

Title: "AgentAndChatClientMapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NLAgent["AgentEntity"]
        NLChatClient["ChatClientInterface"]
    end
    
    subgraph "CodeEntitySpace"
        AgentProto["SupportsAgentRun"]
        AgentClass["Agent"]
        ChatClientProto["SupportsChatGetResponse"]
        BaseChatClientCls["BaseChatClient"]
    end
    
    NLAgent --> AgentProto
    AgentProto --> AgentClass
    NLChatClient --> ChatClientProto
    ChatClientProto --> BaseChatClientCls
```

Sources:  
[python/packages/core/agent_framework/_agents.py:20-24]()  
[python/packages/core/agent_framework/_clients.py:92-140]()  

---

### Diagram 2: Tools and Function Calling - Natural Language to Code Entities

Title: "ToolsAndFunctionCallingMapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLTools["ToolSystem"]
        NLInvocation["FunctionInvocation"]
    end
    
    subgraph "CodeEntitySpace"
        FunctionToolClass["FunctionTool"]
        MCPToolClass["MCPTool"]
        FunctionInvocationCtx["FunctionInvocationContext"]
    end
    
    NLTools --> FunctionToolClass
    NLTools --> MCPToolClass
    NLInvocation --> FunctionInvocationCtx
    FunctionInvocationCtx --> FunctionToolClass
```

Sources:  
[python/packages/core/agent_framework/_tools.py:26-90]()  
[python/packages/core/agent_framework/_middleware.py:30-37]()

---

