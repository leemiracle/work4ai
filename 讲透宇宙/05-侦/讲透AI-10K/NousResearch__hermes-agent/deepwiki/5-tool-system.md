<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 5 Tool System · fetched 2026-11-19 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/compression_marker.py](agent/compression_marker.py)
- [agent/inline_tool_executors.py](agent/inline_tool_executors.py)
- [agent/tool_dispatch_helpers.py](agent/tool_dispatch_helpers.py)
- [agent/tool_executor.py](agent/tool_executor.py)
- [apps/desktop/src/app/chat/right-rail/preview-vault.test.ts](apps/desktop/src/app/chat/right-rail/preview-vault.test.ts)
- [apps/desktop/src/app/chat/right-rail/preview-vault.ts](apps/desktop/src/app/chat/right-rail/preview-vault.ts)
- [batch_runner.py](batch_runner.py)
- [contributors/emails/311904754+yoyodine-industries@users.noreply.github.com](contributors/emails/311904754+yoyodine-industries@users.noreply.github.com)
- [contributors/emails/lanyusea@gmail.com](contributors/emails/lanyusea@gmail.com)
- [contributors/emails/miniadmin@skshim-mini.local](contributors/emails/miniadmin@skshim-mini.local)
- [gateway/platforms/webhook_filters.py](gateway/platforms/webhook_filters.py)
- [model_tools.py](model_tools.py)
- [tests/agent/lsp/test_reporter.py](tests/agent/lsp/test_reporter.py)
- [tests/agent/test_cjk_token_estimation.py](tests/agent/test_cjk_token_estimation.py)
- [tests/agent/test_compression_anti_thrash_persistence.py](tests/agent/test_compression_anti_thrash_persistence.py)
- [tests/agent/test_compression_marker.py](tests/agent/test_compression_marker.py)
- [tests/agent/test_compression_small_ctx_threshold_floor.py](tests/agent/test_compression_small_ctx_threshold_floor.py)
- [tests/agent/test_compressor_tool_call_budget.py](tests/agent/test_compressor_tool_call_budget.py)
- [tests/agent/test_context_compressor_structural_backoff.py](tests/agent/test_context_compressor_structural_backoff.py)
- [tests/agent/test_context_compressor_summary_continuity.py](tests/agent/test_context_compressor_summary_continuity.py)
- [tests/agent/test_idle_compaction.py](tests/agent/test_idle_compaction.py)
- [tests/agent/test_idle_compaction_lock_and_guards.py](tests/agent/test_idle_compaction_lock_and_guards.py)
- [tests/agent/test_pre_compress_memory_context.py](tests/agent/test_pre_compress_memory_context.py)
- [tests/agent/test_pre_compress_memory_context_handoff.py](tests/agent/test_pre_compress_memory_context_handoff.py)
- [tests/agent/test_skill_inline_shell_output.py](tests/agent/test_skill_inline_shell_output.py)
- [tests/agent/test_tool_call_guardrail_runtime.py](tests/agent/test_tool_call_guardrail_runtime.py)
- [tests/agent/test_tool_dispatch_helpers.py](tests/agent/test_tool_dispatch_helpers.py)
- [tests/agent/test_turn_iteration_prep.py](tests/agent/test_turn_iteration_prep.py)
- [tests/gateway/test_slack_unfurl_nested_blocks_budget.py](tests/gateway/test_slack_unfurl_nested_blocks_budget.py)
- [tests/test_batch_runner_checkpoint.py](tests/test_batch_runner_checkpoint.py)
- [tests/test_batch_runner_discard_resume.py](tests/test_batch_runner_discard_resume.py)
- [tests/test_trajectory_compressor.py](tests/test_trajectory_compressor.py)
- [tests/test_trajectory_compressor_async.py](tests/test_trajectory_compressor_async.py)
- [tests/tools/test_browser_vault_preview.py](tests/tools/test_browser_vault_preview.py)
- [tests/tui_gateway/test_spawn_tree_records.py](tests/tui_gateway/test_spawn_tree_records.py)
- [tools/__init__.py](tools/__init__.py)
- [tools/browser_vault_preview.py](tools/browser_vault_preview.py)
- [toolsets.py](toolsets.py)
- [trajectory_compressor.py](trajectory_compressor.py)
- [website/docs/reference/tools-reference.md](website/docs/reference/tools-reference.md)
- [website/docs/reference/toolsets-reference.md](website/docs/reference/toolsets-reference.md)

</details>



## Purpose and Scope

Hermes exposes tools through a registry and named toolsets: the registry connects tool names to tool definitions and handlers, while toolsets determine which tools are available for a platform, session, or task. This page introduces discovery and execution at a high level; implementation details are covered in the child pages [model_tools.py:1-6]().

Sources: [model_tools.py:1-6]()

---

## Architecture Overview

`model_tools.py` serves as the orchestration layer over the registry [model_tools.py:1-6](). Importing it discovers built-in tools and exposes `get_tool_definitions()` for toolset-filtered schemas and `handle_function_call()` for dispatch [model_tools.py:1-6](). Built-in tool discovery runs through `discover_builtin_tools()`, while MCP discovery is handled at application startup rather than as a module-import side effect [model_tools.py:149-162]().

`toolsets.py` defines named groups, including functional toolsets such as `file`, `terminal`, and `web`, as well as platform bundles built from shared core tools [toolsets.py:6-39](). Availability can also depend on the execution surface or a tool’s own availability check [toolsets.py:6-10]().

For details on registration, discovery, and toolset composition, see [Tool Registry and Toolsets](#5.1).

**Diagram: Tool Architecture and Orchestration — Natural Language Space to Code Entity Space**

```mermaid
flowchart TD
    Registry["tools.registry"]
    ModelTools["model_tools.py"]
    Discovery["model_tools.py:discover_builtin_tools()"]
    Toolsets["toolsets.py:TOOLSETS"]
    Executor["agent/tool_executor.py"]

    Discovery -->|"Registers built-in tools"| Registry
    ModelTools -->|"Fetches definitions & dispatches"| Registry
    Toolsets -->|"Filters available schemas"| ModelTools
    Registry -->|"Executes via"| Executor
```

Sources: [model_tools.py:1-6](), [model_tools.py:149-162](), [toolsets.py:6-39]()

---

## Tool Registration and Discovery

Built-in tool discovery is initiated by `model_tools.py` calling `discover_builtin_tools()` [model_tools.py:149-162](). Tool modules register with the registry when imported; external MCP discovery is not performed by that module-level call and instead occurs at application startup [model_tools.py:149-162]().

Tool definitions are filtered through toolsets before they are provided to the model. This separates the catalog of registered tools from the tools enabled for a particular run [model_tools.py:1-6](). See [Tool Registry and Toolsets](#5.1) for registration, schema handling, deferral, and platform-specific details.

**Diagram: Built-in Tool Discovery — Natural Language Names and Code Entities**

```mermaid
sequenceDiagram
    participant Startup as "Application startup"
    participant ModelTools as "model_tools.py"
    participant Discovery as "discover_builtin_tools()"
    participant ToolModules as "tools/*.py"
    participant Registry as "tools.registry"

    Startup->>ModelTools: "Load tool orchestration"
    ModelTools->>Discovery: "Discover built-in tools"
    Discovery->>ToolModules: "Import tool modules"
    ToolModules->>Registry: "Register tool definitions"
```

Sources: [model_tools.py:149-162]()

---

## Tool Dispatch and Execution

The model-facing interface in `model_tools.py` provides tool definitions and handles function-call dispatch [model_tools.py:1-6](). Execution is coordinated with the agent’s tool-call executor (`agent/tool_executor.py`), which describes a shared observe, commit, and project pipeline for producing tool-result messages [agent/tool_executor.py:1-7]().

The executor supports sequential and concurrent dispatch [agent/tool_executor.py:1-7](). Which calls can run together depends on tool characteristics and coordination requirements; dispatch helpers define parallel-safe tools, interactive barriers, and path-scoped file-operation rules [agent/tool_dispatch_helpers.py:29-50](). For execution flows and safeguards, see [Terminal and File Operations](#5.2), [Process Management](#5.3), and [Security and Command Approval](#5.4).

**Diagram: From User Request to Tool Result — Natural Language Space to Code Entity Space**

```mermaid
flowchart LR
    UserRequest["User request"]
    ModelCall["Model tool call"]
    Definitions["model_tools.py:get_tool_definitions()"]
    Dispatch["model_tools.py:handle_function_call()"]
    Registry["tools.registry"]
    Executor["agent/tool_executor.py"]
    Result["Tool result message"]

    UserRequest --> ModelCall
    Definitions --> ModelCall
    ModelCall --> Dispatch
    Dispatch --> Registry
    Registry --> Executor
    Executor --> Result
```

Sources: [model_tools.py:1-6](), [agent/tool_executor.py:1-7](), [agent/tool_dispatch_helpers.py:29-50]()

---

## Toolsets and Sub-Topics

Toolsets group tools by capability and deployment context [toolsets.py:6-10](). For example, `file` groups `read_file`, `write_file`, `patch`, and `search_files`; `terminal` groups `terminal` and `process_manage`; and `_HERMES_CORE_TOOLS` provides a shared basis for platform bundles [toolsets.py:11-36](). Some desktop affordances are configured separately, and certain tools are further gated by their availability checks [toolsets.py:6-10]().

The child pages cover the main tool families and their relationships:

- [Tool Registry and Toolsets](#5.1) — Registration, discovery, schema sanitization, tool search and deferral, composition, and platform-specific toolsets.
- [Terminal and File Operations](#5.2) — Terminal and file tools, safety checks, and file-operation flows.
- [Process Management](#5.3) — Background processes, execution kernels, and lifecycle management.
- [Security and Command Approval](#5.4) — Command-risk checks, approval, and related guards.
- [Web, Browser, and Vision Tools](#5.5) — Web research, browser automation, and multimodal analysis.
- [Code Execution and MCP Tools](#5.6) — Code execution and external MCP tools.
- [Subagent Delegation](#5.7) — Delegated tasks and subagent execution.
- [Other Tools](#5.8) — Memory, planning, generation, skills, and other capabilities.

[Tool Registry and Toolsets](#5.1) defines the named tool groups; `website/docs/reference/tools-reference.md` describes built-in tools by toolset and notes that availability varies by platform, credentials, and enabled toolsets [toolsets.py:70-74]()[website/docs/reference/tools-reference.md:7-15]().

**Diagram: Toolset Names Mapped to Code Entities — Natural Language Space to Code Entity Space**

```mermaid
flowchart LR
    Goal["Need to edit files"]
    FileToolset["toolsets.py:_ts('File manipulation tools', ['read_file', 'write_file', 'patch', 'search_files'])"]
    FileNames["read_file / write_file / patch / search_files"]

    Goal --> FileToolset
    FileToolset --> FileNames

    TerminalGoal["Need to run commands"]
    TerminalToolset["toolsets.py:_ts('Terminal/command execution and process management tools', ['terminal', 'process_manage'])"]
    TerminalNames["terminal / process_manage"]

    TerminalGoal --> TerminalToolset
    TerminalToolset --> TerminalNames

    WebGoal["Need web research"]
    WebToolset["toolsets.py:_ts('Web research and content extraction tools', ['web_search', 'web_extract'])"]
    WebNames["web_search / web_extract"]

    WebGoal --> WebToolset
    WebToolset --> WebNames
```

Sources: [toolsets.py:6-39](), [toolsets.py:70-74](), [website/docs/reference/tools-reference.md:7-15]()

---

## Related Child Pages

For implementation details, see the child pages: [Tool Registry and Toolsets](#5.1), [Terminal and File Operations](#5.2), [Process Management](#5.3), [Security and Command Approval](#5.4), [Web, Browser, and Vision Tools](#5.5), [Code Execution and MCP Tools](#5.6), [Subagent Delegation](#5.7), and [Other Tools](#5.8). These topics correspond to tool registration and availability, execution backends, safeguards, external integrations, delegation, and additional tool capabilities [toolsets.py:70-74]()[website/docs/reference/tools-reference.md:7-15]().

Sources: [toolsets.py:70-74](), [website/docs/reference/tools-reference.md:7-15]()

---

