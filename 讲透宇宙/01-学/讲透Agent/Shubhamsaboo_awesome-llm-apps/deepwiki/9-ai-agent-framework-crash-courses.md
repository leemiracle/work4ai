<!-- source: DeepWiki mcp.deepwiki.com · repo Shubhamsaboo/awesome-llm-apps · page 9 AI Agent Framework Crash Courses · fetched 2026-11-13 -->

# AI Agent Framework Crash Courses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/README.md](ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_1_in_memory_conversation_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_1_in_memory_conversation_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md](ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/6_3_tool_execution_callbacks/README.md](ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/6_3_tool_execution_callbacks/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md](ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/README.md)
- [ai_agent_framework_crash_course/google_adk_crash_course/README.md](ai_agent_framework_crash_course/google_adk_crash_course/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/realtime/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/realtime/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/1_personal_assistant_agent/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/1_personal_assistant_agent/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/2_1_support_ticket_agent/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/2_1_support_ticket_agent/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_1_execution_methods/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_1_execution_methods/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_2_conversation_management/README.md](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_2_conversation_management/README.md)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/requirements.txt)
- [ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration/requirements.txt](ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration/requirements.txt)

</details>



This section provides a structured learning path for two major AI agent orchestration frameworks: the **Google Agent Development Kit (ADK)** and the **OpenAI Agents SDK**. These courses are designed to transition developers from basic single-agent setups to complex, multi-agent production systems.

## Overview

The crash courses are organized into progressive modules that cover the lifecycle of agent development, including:
*   **Foundations**: Starter agents and basic LLM interactions.
*   **Structure**: Type-safe outputs using Pydantic and structured data validation.
*   **Capabilities**: Tool use, external API integration, and Model Context Protocol (MCP).
*   **State Management**: Persistent sessions, memory banks, and conversation history.
*   **Orchestration**: Multi-agent patterns such as sequential pipelines, loops, and parallel execution.

### Framework Comparison

| Feature | Google ADK | OpenAI Agents SDK |
| :--- | :--- | :--- |
| **Primary Model** | Gemini (e.g., `gemini-3-flash-preview`) | OpenAI GPT-4o / o1 |
| **Orchestration** | Graph-based and Sequential | Handoffs and Delegations |
| **Persistence** | `DatabaseSessionService` (SQLite/Cloud) | Built-in Session Management |
| **Extension** | Plugins and Callbacks | Tracing and Observability |

---

## Google ADK Crash Course

The Google ADK course focuses on a modular, model-agnostic approach to building agents optimized for the Gemini ecosystem. It emphasizes flexible orchestration where workflows can be defined as deterministic pipelines or dynamic LLM-driven routes [ai_agent_framework_crash_course/google_adk_crash_course/README.md:8-18]().

### ADK Core Architecture
The framework relies on a structured lifecycle for managing interactions, state, and memory.

**ADK Session Runtime Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'I want to go to Paris'"]
    end

    subgraph "Code Entity Space"
        SessionInit["Session Creation"]
        SessionSvc["InMemorySessionService"]
        StateObj["State & Memory"]
        EventLog["Event Type: user_input"]
        
        SessionInit --> SessionSvc
        SessionSvc --> StateObj
        UserPrompt -.-> EventLog
        EventLog --> StateObj
    end
```
Sources: [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md:95-125]()

For a detailed breakdown of all 9 modules, including tool use and multi-agent patterns, see the **[Google ADK Crash Course](#9.1)**.

---

## OpenAI Agents SDK Crash Course

The OpenAI Agents SDK course covers the development of agents using OpenAI's native orchestration library. It highlights advanced features like **Handoffs** (transferring control between specialized agents) and **Voice** (real-time audio interaction) [ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/realtime/requirements.txt:1-3]().

### Orchestration and Observability
The SDK provides native support for tracing agent execution and managing context across complex handoff scenarios.

**Agent Handoff and Tracing Pattern**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Request["'Talk to billing'"]
    end

    subgraph "Code Entity Space"
        AgentA["Agent(name='Support')"]
        Handoff["handoff_to_billing()"]
        AgentB["Agent(name='Billing')"]
        Tracing["openai-agents[tracing]"]

        Request -.-> AgentA
        AgentA --> Handoff
        Handoff --> AgentB
        AgentA -.-> Tracing
        AgentB -.-> Tracing
    end
```
Sources: [ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/requirements.txt:1-5](), [ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/requirements.txt:1-4]()

For details on session management, guardrails, and voice implementation, see the **[OpenAI Agents SDK Crash Course](#9.2)**.

---

## Learning Path Summary

| Level | Google ADK Modules | OpenAI SDK Modules |
| :--- | :--- | :--- |
| **Basics** | Starter Agent, Model Agnostic | Starter Agent, Execution Methods |
| **Intermediate** | Structured Output, Tool Use | Structured Output, Context Management |
| **Advanced** | Memory, Callbacks, Plugins | Handoffs, Multi-Agent Orchestration |
| **Production** | Multi-Agent Patterns (Loop/Parallel) | Tracing, Voice, Guardrails |

Sources: [ai_agent_framework_crash_course/google_adk_crash_course/README.md:24-70](), [ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/README.md:130-141]()

---

