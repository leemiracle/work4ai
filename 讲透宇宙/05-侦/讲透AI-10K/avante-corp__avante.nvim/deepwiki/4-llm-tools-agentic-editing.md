<!-- source: DeepWiki mcp.deepwiki.com · repo avante-corp/avante.nvim · page 4 LLM Tools (Agentic Editing) · fetched 2026-11-19 -->

# LLM Tools (Agentic Editing)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/llm_tools/attempt_completion.lua](lua/avante/llm_tools/attempt_completion.lua)
- [lua/avante/llm_tools/bash.lua](lua/avante/llm_tools/bash.lua)
- [lua/avante/llm_tools/dispatch_agent.lua](lua/avante/llm_tools/dispatch_agent.lua)
- [lua/avante/llm_tools/init.lua](lua/avante/llm_tools/init.lua)
- [lua/avante/llm_tools/view.lua](lua/avante/llm_tools/view.lua)

</details>



The purpose of this section is to provide a high-level overview of the tool execution framework used by `avante.nvim` to facilitate autonomous file edits, shell execution, code search, and web retrieval in agentic mode. When enabled, the LLM can invoke structured tools defined in Lua to interact directly with the workspace, run tests, navigate files, and modify code.

For detailed technical implementations, see the child pages:
- [Tool Framework and Dispatch](#4.1)
- [File Editing Tools](#4.2)
- [Search, Navigation and Web Tools](#4.3)

---

## 4.1. Tool Framework and Dispatch Architecture

The tool execution system is anchored by a base definition framework and a dynamic dispatcher that routes incoming tool calls from the LLM model to specific Lua functions. Tools are registered centrally in `lua/avante/llm_tools/init.lua`, where built-in primitives and user-defined custom tools are aggregated. Security guardrails, permission checks, and execution logging are enforced prior to invoking any tool handler.

Specialized tools like `dispatch_agent` (`lua/avante/llm_tools/dispatch_agent.lua`) allow the primary model to delegate sub-tasks to a constrained child agent equipped with read-only search capabilities. Similarly, shell execution is governed by `bash` (`lua/avante/llm_tools/bash.lua`), which maintains persistent shell sessions while filtering out restricted or dangerous commands (such as `curl`, `wget`, or interactive scripts).

```mermaid
graph TD
    sub5[""Natural Language Prompt / LLM Request""] -->|"Calls Tool"| sub6[""Tool Dispatcher (lua/avante/llm_tools/init.lua)""]
    sub6 -->|"Routes to"| sub7[""Shell Execution (lua/avante/llm_tools/bash.lua)""]
    sub6 -->|"Routes to"| sub8[""Sub-Agent Dispatch (lua/avante/llm_tools/dispatch_agent.lua)""]
    sub6 -->|"Routes to"| sub9[""Completion Handler (lua/avante/llm_tools/attempt_completion.lua)""]

    sub7 -.->|"Executes via vim.system"| CodeSpace1[""Code Entity: M.func in bash.lua""]
    sub8 -.->|"Spawns read-only loop"| CodeSpace2[""Code Entity: M.on_render in dispatch_agent.lua""]
    sub9 -.->|"Finalizes task status"| CodeSpace3[""Code Entity: M.func in attempt_completion.lua""]
```

For comprehensive details on base tool structures, permission management, and state tracking, see [Tool Framework and Dispatch](#4.1).

**Sources:**
- `lua/avante/llm_tools/init.lua:1-115`
- `lua/avante/llm_tools/dispatch_agent.lua:9-82`
- `lua/avante/llm_tools/bash.lua:9-32`
- `lua/avante/llm_tools/attempt_completion.lua:8-22`

---

## 4.2. File Editing and Modification Tools

File modifications in agentic mode are handled via precise string-replacement and block-editing tools. Rather than rewriting entire files blindly, the engine utilizes granular operations such as `str_replace`, `create`, `insert`, and `undo_edit`. These tools validate file existence, verify path permissions, and perform incremental diff computations to prevent accidental code corruption.

When edits are dispatched through `M.str_replace_editor` (`lua/avante/llm_tools/init.lua`), changes are vetted against project-level ignore rules and buffered for user confirmation or automatic conflict resolution. 

```mermaid
graph TD
    NL_Edit[""LLM Edit Request (Replace/Insert/Create)""] --> Dispatcher[""Editor Dispatcher (lua/avante/llm_tools/init.lua:110-146)""]
    Dispatcher -->|"Command: str_replace"| StrReplace[""String Replace Engine (lua/avante/llm_tools/str_replace.lua)""]
    Dispatcher -->|"Command: create"| Create[""File Creation Utility (lua/avante/llm_tools/create.lua)""]
    Dispatcher -->|"Command: undo_edit"| Undo[""History Reversion (lua/avante/llm_tools/undo_edit.lua)""]
    
    StrReplace -.-> CodeFile[""Code Entity: M.func()""]
    Create -.-> CodeFileCreate[""Code Entity: M.func()""]
```

For deep dives into string replacement algorithms, file creation workflows, and undo buffers, see [File Editing Tools](#4.2).

**Sources:**
- `lua/avante/llm_tools/init.lua:110-146`

---

## 4.3. Search, Navigation and Web Retrieval Tools

To explore the codebase and gather external context, `avante.nvim` exposes high-performance navigation and search primitives. Tools like `view` (`lua/avante/llm_tools/view.lua`) read file contents within specified line ranges with built-in truncation limits, while pattern matching is delegated to specialized workspace finders.

Additionally, web search and content conversion tools (`web_search_tavily`, `html2md`) bridge local repository contexts with external documentation or online resources when needed.

```mermaid
graph TD
    NL_Search[""Code Navigation & Retrieval Request""] --> ViewTool[""File Reader (lua/avante/llm_tools/view.lua)""]
    NL_Search --> SearchTools[""Search & Glob Utilities (grep.lua, glob.lua, ls.lua)""]
    NL_Search --> WebTools[""Web Search & Extraction (web_search.lua)""]

    ViewTool -.-> CodeView[""Code Entity: M.func in view.lua""]
    SearchTools -.-> CodeSearch[""Code Entity: M.func in grep.lua""]
```

For details regarding regex searching, file globbing, directory listing, and HTML-to-Markdown conversion, see [Search, Navigation and Web Tools](#4.3).

**Sources:**
- `lua/avante/llm_tools/view.lua:9-32`
- `lua/avante/llm_tools/dispatch_agent.lua:74-82`

---

