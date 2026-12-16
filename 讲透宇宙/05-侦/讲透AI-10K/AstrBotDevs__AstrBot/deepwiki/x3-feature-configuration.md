<!-- source: DeepWiki mcp.deepwiki.com · repo AstrBotDevs/AstrBot · extra page Feature Configuration · fetched 2026-11-19 -->

# Feature Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [astrbot/cli/__init__.py](astrbot/cli/__init__.py)
- [astrbot/core/agent/runners/base.py](astrbot/core/agent/runners/base.py)
- [astrbot/core/astr_agent_tool_exec.py](astrbot/core/astr_agent_tool_exec.py)
- [astrbot/core/astr_main_agent.py](astrbot/core/astr_main_agent.py)
- [astrbot/core/config/agent_runner.py](astrbot/core/config/agent_runner.py)
- [astrbot/core/config/default.py](astrbot/core/config/default.py)
- [astrbot/core/cron/manager.py](astrbot/core/cron/manager.py)
- [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py](astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py)
- [changelogs/v4.24.5.md](changelogs/v4.24.5.md)
- [changelogs/v4.25.0.md](changelogs/v4.25.0.md)
- [changelogs/v4.25.1.md](changelogs/v4.25.1.md)
- [changelogs/v4.25.2.md](changelogs/v4.25.2.md)
- [changelogs/v4.25.3.md](changelogs/v4.25.3.md)
- [changelogs/v4.9.1.md](changelogs/v4.9.1.md)
- [changelogs/v4.9.2.md](changelogs/v4.9.2.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tests/unit/test_astr_agent_tool_exec.py](tests/unit/test_astr_agent_tool_exec.py)
- [tests/unit/test_astr_main_agent.py](tests/unit/test_astr_main_agent.py)
- [tests/unit/test_cron_context_compression.py](tests/unit/test_cron_context_compression.py)
- [tests/unit/test_cron_manager.py](tests/unit/test_cron_manager.py)

</details>



This page documents the feature-level configuration mechanisms within AstrBot (`DEFAULT_CONFIG` in `astrbot/core/config/default.py:65-192]`), which control platform filtering policies, execution runtimes, AI agent behaviors, tool execution sandboxes, safety modes, and advanced routing features. These settings are distinct from platform connection adapters and LLM provider credentials, focusing entirely on runtime policy enforcement and agent feature flags.

---

## 1. Feature Configuration Hierarchy and Data Flow

Feature configurations are defined as hierarchical dictionaries inside `DEFAULT_CONFIG` [astrbot/core/config/default.py:65-192](). At startup, these settings are read by pipeline stages—specifically `InternalAgentSubStage` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136]()—and mapped into immutable build configurations like `MainAgentBuildConfig` [astrbot/core/astr_main_agent.py:161-193]() to control agent instantiation.

Title: Feature Configuration Hierarchy to Code Entities
```mermaid
graph TB
    Config["DEFAULT_CONFIG (default.py:65)"] --> PlatformSettings["platform_settings (default.py:67)"]
    Config --> ProviderSettings["provider_settings (default.py:111)"]
    Config --> AgentRunner["agent_runner (default.py:179)"]
    Config --> SubagentOrch["subagent_orchestrator (default.py:188)"]

    PlatformSettings --> Whitelist["enable_id_white_list"]
    PlatformSettings --> RateLimit["rate_limit"]
    
    ProviderSettings --> ComputerUse["computer_use_runtime"]
    ProviderSettings --> Sandbox["sandbox"]
    ProviderSettings --> FileExtract["file_extract"]

    subgraph "Code_Entity_Space"
        InternalStage["InternalAgentSubStage (internal.py:54)"]
        BuildConfig["MainAgentBuildConfig (astr_main_agent.py:161)"]
        ToolExec["FunctionToolExecutor (astr_agent_tool_exec.py:58)"]
    end

    PlatformSettings --> InternalStage
    ProviderSettings --> InternalStage
    InternalStage --> BuildConfig
    BuildConfig --> ToolExec
```

**Sources**: [astrbot/core/config/default.py:65-192](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136](), [astrbot/core/astr_main_agent.py:161-193]()

---

## 2. Platform Behavior and Policy Features

Platform-level features manage incoming traffic restrictions, access control lists, rate limiting, and output formatting rules under the `platform_settings` dictionary [astrbot/core/config/default.py:67-108]().

- **Rate Limiting (`rate_limit`)**: Enforces rate control per user/session. Fields include `time` (window in seconds), `count` (maximum messages), and `strategy` (either `"stall"` to queue requests or `"discard"` to drop excess messages) [astrbot/core/config/default.py:69-73]().
- **Whitelist Filtering (`enable_id_white_list`)**: Restricts bot usage to authorized Unified Message Origins (UMOs) listed in `id_whitelist` [astrbot/core/config/default.py:76-78]().
- **Segmented Reply (`segmented_reply`)**: Breaks long LLM responses into smaller segments using regex or character boundaries (`split_mode`) with configurable delays (`interval`) [astrbot/core/config/default.py:84-101]().

**Sources**: [astrbot/core/config/default.py:67-108]()

---

## 3. AI Agent Runners and Context Management

The execution environment of the AI agent is governed by `agent_runner` and specific model parameters inside `provider_settings` [astrbot/core/config/default.py:111-182]().

- **Agent Runner Types (`agent_runner.runner_type`)**: Specifies the active runtime backend, such as `local`, `dify`, `coze`, `dashscope`, or `deerflow` [astrbot/core/config/default.py:180]().
- **Context Limit Strategies**: Handled via `MainAgentBuildConfig.context_limit_reached_strategy` (e.g., `truncate_by_turns`), working alongside LLM compression instructions and keep-ratios [astrbot/core/astr_main_agent.py:189-193]().
- **Quoted Message Parsing (`quoted_message_parser`)**: Defines limits on recursion depth and node fetching when parsing quoted message chains [astrbot/core/config/default.py:138-143]().

**Sources**: [astrbot/core/config/default.py:111-182](), [astrbot/core/astr_main_agent.py:161-193]()

---

## 4. Tool Execution, Sandbox, and Computer Use

Tool execution parameters govern how safely and under what runtime environment local or shell-based tools are executed.

- **Computer Use Runtime (`computer_use_runtime`)**: Can be set to `"none"`, `"local"`, or `"sandbox"`, which dictates whether tools like `ExecuteShellTool` or `PythonTool` are loaded into the `ToolSet` [astrbot/core/config/default.py:154]() [tests/unit/test_astr_agent_tool_exec.py:51-84]().
- **Sandbox Configuration (`sandbox`)**: Controls integration with secure containers via drivers like `shipyard_neo`, specifying endpoints, access tokens, TTL, and Computer Use Agent (CUA) parameters [astrbot/core/config/default.py:156-172]().
- **Execution Enforcement**: Managed by `FunctionToolExecutor` [astrbot/core/astr_agent_tool_exec.py:58-189](), which handles permission guarding, tool timeouts, and background task dispatching [astrbot/core/astr_agent_tool_exec.py:144-189]().

**Sources**: [astrbot/core/config/default.py:154-172](), [astrbot/core/astr_agent_tool_exec.py:58-189](), [tests/unit/test_astr_agent_tool_exec.py:51-84]()

---

## 5. Subagent Orchestration

Subagent routing is controlled through the `subagent_orchestrator` block [astrbot/core/config/default.py:188-193]() and integrated into `MainAgentBuildConfig` [astrbot/core/astr_main_agent.py:133]() via `InternalAgentSubStage` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:133]().

- **`main_enable`**: Master switch activating subagent delegation mode [astrbot/core/config/default.py:189]().
- **`router_system_prompt`**: Sets the persona prompt directing the main model to act as a task router using `HandoffTool` instances [astrbot/core/config/default.py:191-193]().
- **`remove_main_duplicate_tools`**: Strips tools from the main LLM toolset if they already exist on assigned subagents [astrbot/core/config/default.py:190]().

**Sources**: [astrbot/core/config/default.py:188-193](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136]()

---

## 6. Media and Proactive Capabilities

- **Web Search**: Integrates web search providers (`websearch_provider` such as Tavily, Bocha, Brave, Firecrawl, Exa, or Baidu) with API keys defined in `provider_settings` [astrbot/core/config/default.py:117-126]().
- **File Extraction (`file_extract`)**: Enables document parsing through services like Moonshot AI [astrbot/core/config/default.py:146-150]().
- **Proactive Capability (`proactive_capability.add_cron_tools`)**: Injects `FutureTaskTool` into the agent's toolset to allow scheduled task creation via the `CronJobManager` [astrbot/core/config/default.py:151-153]() [astrbot/core/cron/manager.py:100-105]().

**Sources**: [astrbot/core/config/default.py:116-177](), [astrbot/core/cron/manager.py:100-105]()

---

## 7. Configuration Mapping to Code Entities

Title: Configuration Key to Code Entity Mapping
```mermaid
graph TD
    ConfigKey1["provider_settings.computer_use_runtime"] --> CodeClass1["ExecuteShellTool / LocalPythonTool (astr_agent_tool_exec.py:38)"]
    ConfigKey2["provider_settings.proactive_capability.add_cron_tools"] --> CodeClass2["FutureTaskTool (cron_tools.py)"]
    ConfigKey3["provider_settings.sandbox"] --> CodeClass3["SandboxEnvironment (default.py:156)"]
    ConfigKey4["subagent_orchestrator"] --> CodeClass4["HandoffTool (handoff.py)"]
    ConfigKey5["provider_settings.file_extract"] --> CodeClass5["extract_file_moonshotai (file_extract.py)"]

    subgraph "Execution_Stage"
        InternalStage["InternalAgentSubStage (internal.py:54)"]
        ToolExecutor["FunctionToolExecutor (astr_agent_tool_exec.py:58)"]
    end

    CodeClass1 --> ToolExecutor
    CodeClass2 --> ToolExecutor
    CodeClass4 --> ToolExecutor
    InternalStage --> ToolExecutor
```

**Sources**: [astrbot/core/config/default.py:65-192](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136](), [astrbot/core/astr_agent_tool_exec.py:34-50]()

---

