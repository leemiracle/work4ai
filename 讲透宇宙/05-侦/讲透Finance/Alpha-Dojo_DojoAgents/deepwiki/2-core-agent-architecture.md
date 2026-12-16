<!-- source: DeepWiki mcp.deepwiki.com · repo Alpha-Dojo/DojoAgents · page 2 Core Agent Architecture · fetched 2026-11-12 -->

# Core Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docs/imgs/structure.png](docs/imgs/structure.png)
- [dojoagents/agent/dashboard_tool_protocol.py](dojoagents/agent/dashboard_tool_protocol.py)
- [dojoagents/agent/loop.py](dojoagents/agent/loop.py)
- [dojoagents/agent/providers.py](dojoagents/agent/providers.py)
- [dojoagents/agent/runtime.py](dojoagents/agent/runtime.py)
- [dojoagents/config/loader.py](dojoagents/config/loader.py)
- [dojoagents/config/models.py](dojoagents/config/models.py)
- [dojoagents/dashboard/server.py](dojoagents/dashboard/server.py)
- [dojoagents/dashboard/web/src/assets/images/logo-dark.svg](dojoagents/dashboard/web/src/assets/images/logo-dark.svg)
- [dojoagents/gateway/runner.py](dojoagents/gateway/runner.py)
- [dojoagents/tools/af_unix_asyncio_compat.py](dojoagents/tools/af_unix_asyncio_compat.py)
- [tests/test_runtime_multi_agent_plan.py](tests/test_runtime_multi_agent_plan.py)
- [tests/test_service_contracts.py](tests/test_service_contracts.py)

</details>



The DojoAgents core architecture is designed as a high-performance, multi-turn reasoning stack that bridges high-level investment intent with institutional-grade financial tools. At its center is the **Agent Loop**, a cognitive engine that manages conversation state, tool orchestration, and context optimization.

## System Overview

The runtime wires together several independent subsystems into a unified execution context. This allows the agent to maintain "portfolio awareness" while executing complex, multi-step financial analyses.

### High-Level Component Interaction
The following diagram illustrates how a request flows from a user interface through the `Runtime` and `AgentLoop` to interact with external tools and LLM providers.

**DojoAgents Runtime Stack**
```mermaid
graph TD
    User["User (Dashboard/CLI/Gateway)"] -->|"ChatRequest"| Manager["AgentRunManager / GatewayRunner"]
    Manager -->|"run()"| Loop["AgentLoop"]
    
    subgraph "Core Runtime Entities"
        Loop -->|"Context Assembly"| Memory["MemoryManager"]
        Loop -->|"Tool Selection"| Registry["ToolRegistry"]
        Loop -->|"Inference"| Provider["LLMProvider (OpenAI/Gemini)"]
    end

    Registry -->|"Execute"| Executor["ToolExecutor"]
    Executor -->|"Sandboxed Code"| Python["Python Sandbox / DojoSDK"]
    
    Loop -.->|"State Persistence"| Sessions["DojoAgentSessionManager"]
    
    Provider -->|"StreamEvent"| Sink["AgentEventSink"]
    Sink -->|"SSE/JSON"| User
```
**Sources:** [dojoagents/agent/runtime.py:34-45](), [dojoagents/agent/loop.py:147-172](), [dojoagents/dashboard/server.py:146-157]()

---

## The Runtime and Agent Loop

The `Runtime` class is the primary entry point for initializing the agent's environment. It is typically constructed via `Runtime.from_config_store()`, which assembles the `ToolRegistry`, `SkillManager`, and `DojoExtensionRegistry` based on the user's `agents.yaml` configuration [dojoagents/agent/runtime.py:51-110]().

The `AgentLoop` drives the iterative reasoning process:
1.  **Context Assembly**: Merges system prompts, session history, temporal context (current time/market status), and active "Skills" [dojoagents/agent/loop.py:11-25]().
2.  **Inference**: Sends the assembled context to the `LLMProvider`.
3.  **Tool Execution**: If the LLM requests a tool, `DojoBridgedTool` interfaces with the `ToolExecutor` to run code or fetch data [dojoagents/agent/loop.py:72-105]().
4.  **Observation**: Tool results are fed back into the conversation for the next iteration.

For details, see [Runtime and Agent Loop](#2.1).

---

## LLM Providers

DojoAgents abstracts model interactions through the `LLMProvider` protocol [dojoagents/agent/providers.py:54-66](). This allows the system to support diverse backends while maintaining a consistent internal interface.

| Provider Class | Target Backend | Key Feature |
| :--- | :--- | :--- |
| `OpenAICompatibleProvider` | OpenAI, DeepSeek, Groq, Ollama | Standardized tool-calling support [dojoagents/agent/providers.py:139-180](). |
| `GeminiNativeProvider` | Google Gemini | Native multimodal and large-context handling [dojoagents/dashboard/server.py:104-109](). |
| `DojoStrandsModelBridge` | Strands Internal | Bridges the internal Strands event model to Dojo tools [dojoagents/agent/loop.py:147-152](). |

The system supports on-the-fly model switching via `_sync_runtime_agent_from_config`, allowing the dashboard to update the agent's brain without restarting the service [dojoagents/dashboard/server.py:91-143]().

For details, see [LLM Providers](#2.2).

---

## Session Management

All agent interactions are scoped to a session managed by `DojoAgentSessionManager` [dojoagents/agent/runtime.py:38](). 

*   **Persistence**: Conversations are stored in the `strands_sessions` directory (default: `~/.dojo/agents/strands_sessions`) [dojoagents/config/models.py:191]().
*   **Token Management**: Each session tracks its own `SessionTokenLedger` to enforce limits and trigger context compression when the model's window is nearly full [dojoagents/agent/loop.py:36]().
*   **Attachments**: Sessions support inputs like images (for portfolio screenshot diagnosis) and output artifacts (CSV/Excel files) generated by tools [dojoagents/agent/loop.py:46-49]().

For details, see [Session Management](#2.3).

---

## Guardrails and Safety

Safety is integrated directly into the `AgentLoop`. Before any tool is executed or any response is finalized, the system passes the data through a multi-layer guardrail system [dojoagents/agent/loop.py:29-31]().

*   **Tool Call Guardrails**: Prevents the agent from calling dangerous or hallucinated tool parameters.
*   **Code Guardrails**: Specifically inspects `execute_code` payloads to block scripts that attempt to hardcode sensitive market data or bypass sandbox policies [dojoagents/config/models.py:152]().
*   **Sandbox Policy**: Restricts file system access, network connectivity, and command execution for the underlying Python process [dojoagents/agent/runtime.py:103-109]().

For details, see [Guardrails and Safety](#2.4).

---

## Event Flow: Request to Response

The flow of information is strictly event-driven, utilizing `AgentEventSink` to stream intermediate reasoning steps and tool outputs to the user.

**Code Entity Flow Diagram**
```mermaid
sequenceDiagram
    participant API as dashboard/server.py
    participant Loop as agent/loop.py
    participant Bridge as DojoStrandsModelBridge
    participant Tool as agent/loop.py:DojoBridgedTool
    participant Sink as agent/events.py:AgentEventSink

    API->>Loop: AgentLoop.run(ChatRequest)
    Loop->>Bridge: stream(messages, tool_specs)
    Bridge-->>Loop: StreamEvent (Chunk/ToolCall)
    Loop->>Tool: stream(tool_use)
    Tool->>Sink: tool_result(res)
    Sink-->>API: SSE Event (Tool Output)
    Tool-->>Loop: ToolResultEvent
    Loop->>Bridge: resume with Observation
    Bridge-->>API: Final Answer Chunk
```
**Sources:** [dojoagents/agent/loop.py:106-145](), [dojoagents/dashboard/server.py:146-177](), [dojoagents/agent/events.py:9-10]()

**Child Pages:**
* [Runtime and Agent Loop](#2.1)
* [LLM Providers](#2.2)
* [Session Management](#2.3)
* [Guardrails and Safety](#2.4)

---

