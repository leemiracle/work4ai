<!-- source: DeepWiki mcp.deepwiki.com · repo oraios/serena · page 7 Tool System and Agent Interfaces · fetched 2026-11-22 -->

# Tool System and Agent Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.serena/memories/repl.md](.serena/memories/repl.md)
- [src/serena/code_editor.py](src/serena/code_editor.py)
- [src/serena/repl/facade.py](src/serena/repl/facade.py)
- [src/serena/repl/repl.py](src/serena/repl/repl.py)
- [src/serena/repl/representable.py](src/serena/repl/representable.py)
- [src/serena/session.py](src/serena/session.py)
- [src/serena/symbol.py](src/serena/symbol.py)
- [src/serena/tools/__init__.py](src/serena/tools/__init__.py)
- [src/serena/tools/cmd_tools.py](src/serena/tools/cmd_tools.py)
- [src/serena/tools/file_tools.py](src/serena/tools/file_tools.py)
- [src/serena/tools/jetbrains_tools.py](src/serena/tools/jetbrains_tools.py)
- [src/serena/tools/memory_tools.py](src/serena/tools/memory_tools.py)
- [src/serena/tools/repl_tools.py](src/serena/tools/repl_tools.py)
- [src/serena/tools/symbol_tools.py](src/serena/tools/symbol_tools.py)
- [src/serena/tools/tools_base.py](src/serena/tools/tools_base.py)
- [test/serena/test_serena_agent.py](test/serena/test_serena_agent.py)
- [test/serena/test_symbol.py](test/serena/test_symbol.py)

</details>



This page outlines how Serena exposes its capabilities to LLM clients, covering both the classic tool registry and individual tool interface, as well as the alternative REPL agent interface (`serena_repl`). 

For details on specific sub-topics, see the child pages:
- [Tool Architecture and Registry](#7.1) — Tool base class, `apply`/`apply_ex`, `ToolMarker` hierarchy, `ToolRegistry`, `AvailableTools`, `ToolSet`, parameter typing, and active/exposed tool computation.
- [Tool Execution Pipeline](#7.2) — Execution flow from MCP into `Tool.apply_ex`: timeouts, task executor dispatch, language-server restart/retry, `DiagnosticsContext`, error handling, and usage statistics recording.
- [Tool Reference](#7.3) — Reference for all built-in tools by category: symbolic read/edit tools, file tools, memory tools, workflow tools, config tools, JetBrains tools, query-project tools, and shell tools.
- [REPL Agent Interface](#7.4) — The REPL agent interface: `serena_repl` tool, the `Repl` execution environment, facade objects, `ApiInclusionDefinition`, `Representable` rendering, session state, and REPL vs individual tools selection.

---

## Overview of Agent Interfaces

Serena supports two primary agent interfaces for LLMs to interact with the codebase:
1. **Classic Tools Interface** – Exposes individual tools (e.g., `FindSymbolTool`, `ReplaceContentTool`, `ReadFileTool`) directly as MCP tools [src/serena/tools/tools_base.py:131-327]().
2. **REPL Agent Interface** – Exposes a single python execution tool (`serena_repl`) where the LLM executes Python code against an object `s` composed of domain facades (`lsp`, `edit`, `fs`, `mem`, `shell`, `jb`, `cfg`) [src/serena/tools/repl_tools.py:12-65]().

The choice of agent interface is governed by the `agent_interface` setting in global and project configuration [src/serena/config/serena_config.py]().

**Agent Interfaces and Tool Exposure Flow**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        LLM["LLM Client"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TR["ToolRegistry\n(singleton)"] --> TS["ToolSet / AvailableTools"]
        TS -->|AgentInterface.TOOLS| MCP["SerenaFastMCPTool\n(Individual Tools)"]
        TS -->|AgentInterface.REPL| SRT["SerenaReplTool\n(Python Execution)"]
        MCP --> TB["Tool.apply_ex()"]
        SRT --> SR["SerenaRepl.execute()"]
    end

    LLM --> MCP
    LLM --> SRT
```

Sources: [src/serena/tools/tools_base.py:131-327](), [src/serena/tools/repl_tools.py:12-65](), [src/serena/agent.py:80-195]()

---

## Tool Architecture and Registry

Serena discovers and manages tools via a centralized registry and class hierarchy. All tool classes extend `Tool` (which inherits from `Component`), implementing an `apply()` method whose signature and docstring define the LLM-facing schema [src/serena/tools/tools_base.py:131-235]().

Tool behaviors and visibility are controlled using the `ToolMarker` taxonomy (`ToolMarkerCanEdit`, `ToolMarkerOptional`, `ToolMarkerSymbolicRead`, etc.) [src/serena/tools/tools_base.py:71-121]().

For detailed information on tool classes, base components, `ToolRegistry`, and computed tool sets (`ToolSet`, `AvailableTools`), see [Tool Architecture and Registry](#7.1).

**Tool Registry Discovery Architecture**

```mermaid
flowchart LR
    subgraph CodeSpace ["Code Entity Space"]
        subclass["iter_subclasses(Tool)"] --> filter["Module Filter\n(serena.tools.*)"]
        filter --> reg["ToolRegistry\n._tool_dict"]
        reg --> regTool["RegisteredTool\n(tool_class, is_optional, tool_name)"]
    end
```

Sources: [src/serena/tools/tools_base.py:371-453](), [src/serena/agent.py:75-183]()

---

## Tool Execution Pipeline

Tool invocations flow from MCP clients through the execution wrapper `Tool.apply_ex()` [src/serena/tools/tools_base.py:238-322](). This pipeline handles:
- **Activity verification**: Checks if the tool is active in the current `ToolSet` [src/serena/tools/tools_base.py:258-261]().
- **Project validation**: Ensures an active project exists unless the tool carries `ToolMarkerDoesNotRequireActiveProject` [src/serena/tools/tools_base.py:267-272]().
- **Task dispatch**: Dispatches the execution to `SerenaAgent._task_executor` with timeout controls [src/serena/tools/tools_base.py:316-318]().
- **Diagnostics and telemetry**: Captures file diagnostics context and records usage statistics [src/serena/analytics.py]().

For detailed mechanics on task queuing, timeouts, error propagation, and language-server retries, see [Tool Execution Pipeline](#7.2).

Sources: [src/serena/tools/tools_base.py:238-322](), [src/serena/analytics.py]()

---

## Tool Reference

Built-in tools are organized into specific functional categories across the codebase:
- **Symbolic Read & Edit Tools**: `FindSymbolTool`, `GetSymbolsOverviewTool`, `ReplaceSymbolBodyTool`, `SafeDeleteSymbol` [src/serena/tools/symbol_tools.py:25-156]()
- **File Tools**: `ReadFileTool`, `CreateTextFileTool`, `ListDirTool`, `FindFileTool`, `ReplaceContentTool` [src/serena/tools/file_tools.py:26-163]()
- **Memory Tools**: `WriteMemoryTool`, `ReadMemoryTool`, `ListMemoriesTool`, `DeleteMemoryTool`, `EditMemoryTool` [src/serena/tools/memory_tools.py:6-122]()
- **Workflow & Config Tools**: `ActivateProjectTool`, `InitialInstructionsTool`, `OnboardingTool` [src/serena/tools/config_tools.py:6-67](), [src/serena/tools/workflow_tools.py:10-56]()
- **Shell & JetBrains Tools**: `ExecuteShellCommandTool` [src/serena/tools/cmd_tools.py:11-53](), `JetBrainsFindSymbolTool`, `JetBrainsMoveTool` [src/serena/tools/jetbrains_tools.py:28-144]()

For the complete parameter definitions and usage patterns for every tool, see [Tool Reference](#7.3).

Sources: [src/serena/tools/file_tools.py](), [src/serena/tools/symbol_tools.py](), [src/serena/tools/memory_tools.py](), [src/serena/tools/cmd_tools.py](), [src/serena/tools/config_tools.py](), [src/serena/tools/workflow_tools.py](), [src/serena/tools/jetbrains_tools.py]()

---

## REPL Agent Interface

The REPL agent interface (`SerenaReplTool`) provides an advanced alternative to individual tools [src/serena/tools/repl_tools.py:12-65](). Instead of invoking dozens of discrete tools, the LLM executes Python code cells in a persistent `SerenaSession` namespace via `SerenaRepl` [src/serena/repl/repl.py](). 

Capabilities are grouped into domain facades exposed through the entrypoint object `s`:
- `s.lsp` (`LspApi`): Symbol search, references, definitions, overview.
- `s.edit` (`EditApi`): Code modifications, body replacements, file edits.
- `s.fs` (`FsApi`): File system scanning, reading, finding files.
- `s.mem` (`MemoryApi`): Persistent project memory operations.
- `s.shell` (`ShellApi`): Shell command execution.
- `s.jb` (`JetBrainsApi`): JetBrains backend integration.
- `s.cfg` (`ConfigApi`): Configuration and project control.

**REPL Architecture and Code Execution Bridge**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        llmInput["LLM Client Code String"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        srt["SerenaReplTool.apply(session, code)"] --> sr["SerenaRepl.execute()"]
        sr --> ns["SerenaSession.repl_namespace"]
        ns --> entry["SerenaReplEntrypoint (s)"]
        entry --> facades["Facade Objects\n(lsp, edit, fs, mem, shell, jb, cfg)"]
        facades --> apis["FacadeApi Implementations\n(*_api.py)"]
    end

    llmInput --> srt
```

For detailed information on REPL architecture, API modules, text search/replacement utilities, rendering via `Representable`, and session persistence, see [REPL Agent Interface](#7.4).

Sources: [src/serena/tools/repl_tools.py:12-65](), [.serena/memories/repl.md:1-117](), [src/serena/repl/repl.py]()

---

