<!-- source: DeepWiki mcp.deepwiki.com · repo AstrBotDevs/AstrBot · page 6 Agent System and Tool Execution · fetched 2026-11-19 -->

# Agent System and Tool Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/runners/base.py](astrbot/core/agent/runners/base.py)
- [astrbot/core/astr_agent_tool_exec.py](astrbot/core/astr_agent_tool_exec.py)
- [astrbot/core/astr_main_agent.py](astrbot/core/astr_main_agent.py)
- [astrbot/core/config/agent_runner.py](astrbot/core/config/agent_runner.py)
- [astrbot/core/cron/manager.py](astrbot/core/cron/manager.py)
- [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py](astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py)
- [tests/unit/test_astr_agent_tool_exec.py](tests/unit/test_astr_agent_tool_exec.py)
- [tests/unit/test_astr_main_agent.py](tests/unit/test_astr_main_agent.py)
- [tests/unit/test_cron_context_compression.py](tests/unit/test_cron_context_compression.py)
- [tests/unit/test_cron_manager.py](tests/unit/test_cron_manager.py)

</details>



The Agent System is AstrBot's core capability for agentic AI interactions, enabling iterative tool calling, function execution, and complex task completion through LLM-driven decision making. This parent page provides a high-level overview of the agent runner architecture, tool registration, MCP integration, agent iteration loops, and specialized execution subsystems. 

For detailed technical implementations, see the child sections linked below. For information about LLM provider integration, see [LLM Provider System](#5). For plugin development and tool registration from plugins, see [Plugin System (Stars)](#7).

---

## Agent Architecture and Configuration

The agent system is initialized and configured via `MainAgentBuildConfig`, which defines parameters such as tool timeouts, sandbox runtime configurations, context compression strategies, and safety modes [astrbot/core/astr_main_agent.py:160-193](). The `InternalAgentSubStage` resolves these configurations from the system settings and constructs the execution environment [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136](). Agent runners handle the underlying iteration loops, bridging raw message events to structured LLM request-response cycles [astrbot/core/astr_agent_run_util.py]().

**Agent Execution and Pipeline Bridging**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserMessage["User Message Input"]
        PersonaPrompt["Personality & System Prompts"]
    end

    subgraph "Code Entity Space: Pipeline"
        AstrMessageEvent["AstrMessageEvent"]
        ProcessStage["ProcessStage"]
        InternalAgentSubStage["InternalAgentSubStage"]
    end

    subgraph "Code Entity Space: Agent Core"
        MainAgentBuildConfig["MainAgentBuildConfig"]
        AgentRunner["AgentRunner"]
        ToolLoopAgentRunner["ToolLoopAgentRunner"]
    end

    UserMessage --> AstrMessageEvent
    AstrMessageEvent --> ProcessStage
    ProcessStage --> InternalAgentSubStage
    InternalAgentSubStage --> MainAgentBuildConfig
    MainAgentBuildConfig --> AgentRunner
    AgentRunner --> ToolLoopAgentRunner
    PersonaPrompt -.->|"injects into"| MainAgentBuildConfig
```
**Sources**: [astrbot/core/astr_main_agent.py:160-193](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136](), [astrbot/core/astr_agent_run_util.py]()

For details, see [Agent Architecture and Configuration](#6.1).

---

## Function Tool System

Tools available to agents are encapsulated within `ToolSet` collections [astrbot/core/agent/tool.py]() and managed by `FunctionToolManager`. The system categorizes capabilities into local function tools (`FunctionTool`), Model Context Protocol integrations (`MCPTool`), and subagent delegation (`HandoffTool`) [astrbot/core/astr_agent_tool_exec.py:133-189](). Execution is dispatched through `FunctionToolExecutor`, which handles asynchronous invocation, argument parsing, and permission gating [astrbot/core/astr_agent_tool_exec.py:58-189](). Built-in tools for web search, knowledge base retrieval, and cron task scheduling are automatically registered into the runtime context [astrbot/core/astr_main_agent.py:53-91]().

**Tool Management and Execution Routing**
```mermaid
graph LR
    subgraph "Natural Language Space"
        LLMToolCall["LLM Tool Call Request"]
    end

    subgraph "Code Entity Space: Tool Definitions"
        ToolSet["ToolSet"]
        FunctionTool["FunctionTool"]
        MCPTool["MCPTool"]
        HandoffTool["HandoffTool"]
    end

    subgraph "Code Entity Space: Execution"
        FunctionToolManager["FunctionToolManager"]
        FunctionToolExecutor["FunctionToolExecutor"]
    end

    LLMToolCall --> FunctionToolExecutor
    FunctionToolManager -->|"registers"| ToolSet
    ToolSet -->|"contains"| FunctionTool
    ToolSet -->|"contains"| MCPTool
    ToolSet -->|"contains"| HandoffTool
    FunctionToolExecutor -->|"invokes"| FunctionTool
    FunctionToolExecutor -->|"invokes"| MCPTool
    FunctionToolExecutor -->|"invokes"| HandoffTool
```
**Sources**: [astrbot/core/astr_main_agent.py:53-91](), [astrbot/core/astr_agent_tool_exec.py:58-189]()

For details, see [Function Tool System](#6.2).

---

## MCP Server Integration

AstrBot supports the Model Context Protocol (MCP) to extend agent functionality via external servers. The `MCPClient` manages connection lifecycles, while `MCPTool` instances wrap remote tool declarations into a format compatible with `ToolSet` [astrbot/core/astr_main_agent.py:16-16](). The framework handles tool name sanitization to prevent schema validation errors across different LLM provider backends.

**Sources**: [astrbot/core/astr_main_agent.py:16-16]()

For details, see [MCP Server Integration](#6.3).

---

## Tool Call Format and Execution

The execution engine translates provider-specific tool schemas and handles multi-turn response processing. To prevent infinite agent loops, `ToolLoopAgentRunner` tracks execution step counts via `max_agent_step` thresholds and detects consecutive duplicate tool calls. Timeouts are enforced via `tool_call_timeout` settings defined in `MainAgentBuildConfig` [astrbot/core/astr_main_agent.py:165-169]().

**Sources**: [astrbot/core/astr_main_agent.py:165-169]()

For details, see [Tool Call Format and Execution](#6.4).

---

## Agent Sandbox and Computer Use

For advanced agentic tasks, AstrBot provides containerized or local sandbox environments supporting "Computer Use" capabilities. Managed shell execution sessions (`_LocalShellSession`) handle persistent state, stream incremental command output, and isolate processes by user origin [astrbot/core/computer/booters/local.py:100-120](). Platform-specific shell resolution ensures Windows environments default to PowerShell while POSIX systems utilize standard shells [astrbot/core/computer/booters/local.py:56-59]().

**Sources**: [astrbot/core/computer/booters/local.py:56-120](), [astrbot/core/tools/computer_tools/shell.py:61-132]()

For details, see [Agent Sandbox and Computer Use](#6.5).

---

## Context API for Tool Development

Plugins interact with the agent system via the `Context` API, allowing custom extensions to register dynamic tools, manipulate session memory, and bind event handlers directly into the underlying `FunctionToolManager` [astrbot/core/star/context.py]().

**Sources**: [astrbot/core/star/context.py]()

For details, see [Context API for Tool Development](#6.6).

---

## Agent Execution and Iteration

The core execution loop is handled by agent runners that continuously orchestrate LLM inference, parse tool calls, execute actions via `FunctionToolExecutor`, and feed results back into the conversation context until task completion or step limit exhaustion [astrbot/core/astr_agent_run_util.py]().

**Sources**: [astrbot/core/astr_agent_run_util.py]()

For details, see [Agent Execution and Iteration](#6.7).

---

## Third-Party Agent Runners

AstrBot supports delegating agent execution workflows to external hosted platforms, including Dify, Coze, Dashscope, and DeerFlow, through dedicated integration sub-stages [astrbot/core/config/agent_runner.py:6-8]() [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py]().

**Sources**: [astrbot/core/config/agent_runner.py:6-8]()

For details, see [Third-Party Agent Runners](#6.8).

---

## Skills System

The Skills System enables agents to acquire and execute reusable capability packages. `SkillManager` processes local skill definitions, builds dynamic prompt insertions, and supports lifecycle operations such as candidate evaluation and release promotion [astrbot/core/astr_main_agent.py:45-81]().

**Sources**: [astrbot/core/astr_main_agent.py:45-81]()

For details, see [Skills System](#6.9).

---

## Child Pages

- [Agent Architecture and Configuration](#6.1) — Explain `MainAgentBuildConfig`, agent runners, and the agent building pipeline.
- [Function Tool System](#6.2) — Document `FunctionTool`, `ToolSet`, `FunctionToolManager`, and tool registration.
- [MCP Server Integration](#6.3) — Cover `MCPClient`, MCP server configuration, connection transports, and `MCPTool` name sanitization.
- [Tool Call Format and Execution](#6.4) — Detail tool schemas for different providers, execution flow, and timeout handling.
- [Agent Sandbox and Computer Use](#6.5) — Explain sandbox environments, computer use tools, managed local shell sessions, and skill execution.
- [Context API for Tool Development](#6.6) — Document how plugins use `Context` to register and manage tools.
- [Agent Execution and Iteration](#6.7) — Cover the agent loop, multi-turn tool calling, `max_agent_step` limits, streaming stats, and cancellation.
- [Third-Party Agent Runners](#6.8) — Document Dify, Coze, Dashscope, and DeerFlow agent runner integrations.
- [Skills System](#6.9) — Cover local skills, Neo Skills platform, promotion workflow, synchronization, and built-in skills.

---

