<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/oh-my-pi · page 6 Tool System · fetched 2026-11-19 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/src/auth-gateway/index.ts](packages/ai/src/auth-gateway/index.ts)
- [packages/ai/src/auth-gateway/session-state.ts](packages/ai/src/auth-gateway/session-state.ts)
- [packages/ai/src/providers/apple-foundation-models.ts](packages/ai/src/providers/apple-foundation-models.ts)
- [packages/ai/test/auth-gateway-provider-session-state.test.ts](packages/ai/test/auth-gateway-provider-session-state.test.ts)
- [packages/ai/test/auth-storage-credential-disabled-event.test.ts](packages/ai/test/auth-storage-credential-disabled-event.test.ts)
- [packages/ai/test/auth-storage-transient-refresh.test.ts](packages/ai/test/auth-storage-transient-refresh.test.ts)
- [packages/catalog/src/compat/delegation.ts](packages/catalog/src/compat/delegation.ts)
- [packages/coding-agent/src/cli/grep-cli.ts](packages/coding-agent/src/cli/grep-cli.ts)
- [packages/coding-agent/src/prompts/system/mcp-xdev-guidance.md](packages/coding-agent/src/prompts/system/mcp-xdev-guidance.md)
- [packages/coding-agent/src/prompts/tools/ask.md](packages/coding-agent/src/prompts/tools/ask.md)
- [packages/coding-agent/src/prompts/tools/ast-edit.md](packages/coding-agent/src/prompts/tools/ast-edit.md)
- [packages/coding-agent/src/prompts/tools/ast-grep.md](packages/coding-agent/src/prompts/tools/ast-grep.md)
- [packages/coding-agent/src/prompts/tools/bash.md](packages/coding-agent/src/prompts/tools/bash.md)
- [packages/coding-agent/src/prompts/tools/find.md](packages/coding-agent/src/prompts/tools/find.md)
- [packages/coding-agent/src/prompts/tools/grep.md](packages/coding-agent/src/prompts/tools/grep.md)
- [packages/coding-agent/src/prompts/tools/lsp.md](packages/coding-agent/src/prompts/tools/lsp.md)
- [packages/coding-agent/src/prompts/tools/read.md](packages/coding-agent/src/prompts/tools/read.md)
- [packages/coding-agent/src/prompts/tools/web-search.md](packages/coding-agent/src/prompts/tools/web-search.md)
- [packages/coding-agent/src/prompts/tools/write.md](packages/coding-agent/src/prompts/tools/write.md)
- [packages/coding-agent/src/session/session-tools.ts](packages/coding-agent/src/session/session-tools.ts)
- [packages/coding-agent/src/task/prompt-policy.ts](packages/coding-agent/src/task/prompt-policy.ts)
- [packages/coding-agent/src/tools/ast-edit.ts](packages/coding-agent/src/tools/ast-edit.ts)
- [packages/coding-agent/src/tools/ast-grep.ts](packages/coding-agent/src/tools/ast-grep.ts)
- [packages/coding-agent/src/tools/bash.ts](packages/coding-agent/src/tools/bash.ts)
- [packages/coding-agent/src/tools/context.ts](packages/coding-agent/src/tools/context.ts)
- [packages/coding-agent/src/tools/grep.ts](packages/coding-agent/src/tools/grep.ts)
- [packages/coding-agent/src/tools/path-utils.ts](packages/coding-agent/src/tools/path-utils.ts)
- [packages/coding-agent/src/tools/read.ts](packages/coding-agent/src/tools/read.ts)
- [packages/coding-agent/test/agent-session-acp-permission.test.ts](packages/coding-agent/test/agent-session-acp-permission.test.ts)
- [packages/coding-agent/test/agent-session-prompt-abort-race.test.ts](packages/coding-agent/test/agent-session-prompt-abort-race.test.ts)
- [packages/coding-agent/test/agent-session-tool-rebuild-skip.test.ts](packages/coding-agent/test/agent-session-tool-rebuild-skip.test.ts)
- [packages/coding-agent/test/fixtures/instructions-mcp.ts](packages/coding-agent/test/fixtures/instructions-mcp.ts)
- [packages/coding-agent/test/fixtures/mcp-refresh-retention-probe.ts](packages/coding-agent/test/fixtures/mcp-refresh-retention-probe.ts)
- [packages/coding-agent/test/mcp-refresh-retention.test.ts](packages/coding-agent/test/mcp-refresh-retention.test.ts)
- [packages/coding-agent/test/prefix-binding-tool-roster.test.ts](packages/coding-agent/test/prefix-binding-tool-roster.test.ts)
- [packages/coding-agent/test/sdk-credential-disabled-bridge.test.ts](packages/coding-agent/test/sdk-credential-disabled-bridge.test.ts)
- [packages/coding-agent/test/sdk-generate-image-tool-gating.test.ts](packages/coding-agent/test/sdk-generate-image-tool-gating.test.ts)
- [packages/coding-agent/test/sdk-mcp-instructions.test.ts](packages/coding-agent/test/sdk-mcp-instructions.test.ts)
- [packages/coding-agent/test/sdk-tool-activation.test.ts](packages/coding-agent/test/sdk-tool-activation.test.ts)
- [packages/coding-agent/test/system-prompt-model.test.ts](packages/coding-agent/test/system-prompt-model.test.ts)
- [packages/coding-agent/test/tools.test.ts](packages/coding-agent/test/tools.test.ts)
- [packages/coding-agent/test/tools/approval-mode.test.ts](packages/coding-agent/test/tools/approval-mode.test.ts)
- [packages/coding-agent/test/tools/ast-edit.test.ts](packages/coding-agent/test/tools/ast-edit.test.ts)
- [packages/coding-agent/test/tools/ast-grep.test.ts](packages/coding-agent/test/tools/ast-grep.test.ts)
- [packages/coding-agent/test/tools/glob-validate-paths.test.ts](packages/coding-agent/test/tools/glob-validate-paths.test.ts)
- [packages/coding-agent/test/tools/path-literal-colon-selector.test.ts](packages/coding-agent/test/tools/path-literal-colon-selector.test.ts)

</details>



The tool system equips the `oh-my-pi` coding agent (`omp`) with modular capabilities to handle diverse software development tasks. It manages tools that interact with the filesystem, execute shell commands and code snippets, conduct code search and structural edits, delegate parallel work to subagents, access web services, and coordinate session-level workflows [packages/coding-agent/src/tools/read.ts:1-17](), [packages/coding-agent/src/tools/bash.ts:1-170]().

This system unifies tools from multiple origins: built-in implementations, user or extension custom tools, and external tools proxied via Model Context Protocol (MCP) servers. The tool system oversees dynamic discovery, schema validation, execution context provisioning, approval gating, and integrates tightly with the session runtime to provide controlled, extensible functionality [packages/coding-agent/src/session/session-tools.ts:64-92]().

For detailed information, see these specialized subpages:  
- [File Operations Tools](#6.1) — read, write, edit tools: path resolution and selectors, internal URL routing, hashline display, archives/SQLite/image handling, conflict detection.
- [Code Execution Tools](#6.2) — bash tool (approval, interception, PTY, background jobs), eval tool with JS/Python backends and kernels, code mode, debug tool (DAP).
- [Search and Discovery Tools](#6.3) — grep, glob, find, ast_grep and ast_edit tools, multi-path search, preview/resolve staging, native Rust implementations.
- [Task Delegation Tool](#6.4) — task tool for parallel agent delegation: batch schema, spawn policy, executor, structured subagent output, yield tool, isolation modes, concurrency.
- [Remote and Web Tools](#6.5) — web_search and fetch tools and search provider integrations, scrapers, browser tool, browser-relay extension, computer-use tool.
- [Session and Coordination Tools](#6.6) — todo, ask, hub/IRC bus, goal, checkpoint/rewind, github (gh), xdev tools, image generation.

---

## Architecture and Tool Registry Overview

At the heart of the system, tools are defined as `AgentTool` instances within the SDK layer. When an `AgentSession` is created, it builds a `SessionToolsHost` context exposing essential capabilities such as current working directory, workspace tree snapshots, UI hooks for streaming outputs, and permissions metadata [packages/coding-agent/src/session/session-tools.ts:64-92](). This context is passed to each tool's execution handler, enabling contextualized operation within the session environment [packages/coding-agent/src/sdk.ts:7-11]().

Tools can come from the following sources:
- **Built-In Tools** implemented directly in the core codebase [packages/coding-agent/src/tools/read.ts:1-17](), [packages/coding-agent/src/tools/bash.ts:1-170]().
- **Custom Tools** created at runtime or registered by extensions via `CustomToolAdapter` [packages/coding-agent/src/session/session-tools.ts:12-14](), [packages/coding-agent/src/extensibility/custom-tools/wrapper.ts]().
- **Extension Tools** contributed by extensions and wrapped via `ExtensionToolWrapper` [packages/coding-agent/src/session/session-tools.ts:14-17](), [packages/coding-agent/src/extensibility/extensions/wrapper.ts]().
- **MCP Tools** provided by remote MCP servers integrated through `MCPManager` [packages/coding-agent/src/session/session-tools.ts:21-21](), [packages/coding-agent/src/mcp/manager.ts]().

The system maintains a centralized tool registry consolidating all active tools, enabling unified lookups, session-wide execution management, and consistent approval policy enforcement [packages/coding-agent/src/session/session-tools.ts:64-138]().

### Natural Language to Code Entity Mapping: Tool Sources and Registry

Title: Tool Sources to Registry Mapping
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        Builtin[""Built-in Tools (read, bash)""]
        Custom[""Custom Extension Tools""]
        Ext[""Extension Runner Tools""]
        MCP[""MCP Server Tools""]
    end

    subgraph CodeEntitySpace
        ToolRegistry["Tool Registry Map\n(packages/coding-agent/src/session/session-tools.ts)"]
        CustomToolAdapter["CustomToolAdapter\n(packages/coding-agent/src/extensibility/custom-tools/wrapper.ts)"]
        ExtensionToolWrapper["ExtensionToolWrapper\n(packages/coding-agent/src/extensibility/extensions/wrapper.ts)"]
        MCPManager["MCPManager\n(packages/coding-agent/src/mcp/manager.ts)"]
        AgentSession["AgentSession\n(packages/coding-agent/src/session/agent-session.ts)"]
    end

    Builtin --> ToolRegistry
    Custom --> CustomToolAdapter
    Ext --> ExtensionToolWrapper
    MCP --> MCPManager
    
    CustomToolAdapter --> ToolRegistry
    ExtensionToolWrapper --> ToolRegistry
    MCPManager --> ToolRegistry
    ToolRegistry --> AgentSession
```

Sources:  
`[packages/coding-agent/src/sdk.ts:7-11]()`,  
`[packages/coding-agent/src/session/agent-session.ts:26-34]()`,  
`[packages/coding-agent/src/session/session-tools.ts:12-22]()`  

---

## Tool Discovery, Creation, and Approval Workflow

Tool definitions include a parameter schema for input validation and an asynchronous execution function. Many tools also define UI hooks used in the terminal UI for presenting interactive or streaming results [packages/coding-agent/src/tools/read.ts:1-17](), [packages/coding-agent/src/tools/bash.ts:1-17]().

When the agent starts or extensions enable new tools, the tool registry reconciles its contents according to current settings and loaded extensions [packages/coding-agent/src/session/session-tools.ts:52-129](). Tools may be flagged `defaultInactive` in extensions, controlling their initial activation status for user safety [packages/coding-agent/test/sdk-tool-activation.test.ts:38-160]().

The tool system enforces an approval tier scheme managed via `resolveToolTier` to ensure security and user consent [packages/coding-agent/src/tools/approval.ts](). These tiers include:  
- `read` tools that have minimal effect and mostly provide data access [packages/coding-agent/src/tools/read.ts:1-17]().  
- `write` tools requiring elevated trust for data mutation (such as `AstEditTool`) [packages/coding-agent/src/tools/ast-edit.ts:156-170]().  
- `exec` tools for executing arbitrary code or shell commands requiring the highest scrutiny (such as `BashTool`) [packages/coding-agent/src/tools/bash.ts:1-17]().  
- `internal` tools used only by the system itself [packages/coding-agent/src/session/session-tools.ts:22-24]().

The `bash` tool exemplifies strict approval gating, employing shell command control character detection and interception patterns (`checkBashInterception`) to prevent hazardous commands [packages/coding-agent/src/tools/bash.ts:81-170](), [packages/coding-agent/src/tools/bash-interceptor.ts:1-61]().

### Natural Language to Code Entity Mapping: Execution and Approval Pipeline

Title: Tool Execution and Approval Pipeline
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        ModelRequest[""Model Tool Call Request""]
        UserConsent["User Approval or Rejection Decision"]
    end

    subgraph CodeEntitySpace
        CheckInterception["checkBashInterception\n(packages/coding-agent/src/tools/bash-interceptor.ts)"]
        AstEditTool["AstEditTool.approval\n(packages/coding-agent/src/tools/ast-edit.ts)"]
        BashToolExecute["BashTool.execute\n(packages/coding-agent/src/tools/bash.ts)"]
        OutputMeta["outputMeta / Truncation\n(packages/coding-agent/src/tools/output-meta.ts)"]
        ToolResult["toolResult\n(packages/coding-agent/src/tools/tool-result.ts)"]
        ToolError["ToolError / ToolAbortError\n(packages/coding-agent/src/tools/tool-errors.ts)"]
    end

    ModelRequest --> CheckInterception
    ModelRequest --> AstEditTool
    CheckInterception -->|Approved| BashToolExecute
    CheckInterception -->|Denied| ToolError
    BashToolExecute --> OutputMeta
    OutputMeta --> ToolResult
```

Sources:  
`[packages/coding-agent/src/tools/bash-interceptor.ts:1-61]()`,  
`[packages/coding-agent/src/tools/bash.ts:1-170]()`,  
`[packages/coding-agent/src/tools/ast-edit.ts:156-170]()`,  
`[packages/coding-agent/src/tools/output-meta.ts:1-100]()`,  
`[packages/coding-agent/src/tools/tool-result.ts]()`,  
`[packages/coding-agent/src/tools/tool-errors.ts]()`  

---

## Tool Categories and Child Pages

### 6.1 File Operations Tools  
Contains the core `read`, `write`, and `edit` tools responsible for file and directory operations [packages/coding-agent/src/tools/read.ts:1-170](), [packages/coding-agent/src/tools/path-utils.ts:1-133](). They provide rich support for resolving local filesystem paths including archives, SQLite databases, images, and internal URL schemes [packages/coding-agent/src/tools/read.ts:107-174](). Fine-grained selectors allow reading file ranges by line numbers, raw content, or conflict blocks [packages/coding-agent/src/prompts/tools/read.md:1-15](). Conflict detection features assist collaborative workflows by identifying unresolved merge conflicts [packages/coding-agent/src/tools/read.ts:77-84]().  
For full details, see [File Operations Tools](#6.1).

Sources:  
`[packages/coding-agent/src/tools/read.ts:1-170]()`,  
`[packages/coding-agent/src/tools/path-utils.ts:1-133]()`,  
`[packages/coding-agent/src/prompts/tools/read.md:1-15]()`  

### 6.2 Code Execution Tools  
Includes the `bash` tool featuring complex approval logic, shell command wrapping for ACP-compliant terminal execution, PTY support, background job control, and output streaming [packages/coding-agent/src/tools/bash.ts:1-170](). The `eval` tool supports evaluating code via embedded runtimes, while debugging utilities provide integration points for session execution [packages/coding-agent/src/tools/bash.ts:44-57]().  
For implementation details, see [Code Execution Tools](#6.2).

Sources:  
`[packages/coding-agent/src/tools/bash.ts:1-170]()`  

### 6.3 Search and Discovery Tools  
Encompasses native Rust-backed tools offering powerful file and code search capabilities. The `grep` tool handles regex searches over multiple files with pagination and filtering [packages/coding-agent/src/tools/grep.ts:1-148](). The `glob` tool provides pattern matching support. Structural analysis tools `ast_grep` and `ast_edit` enable syntax-aware code searching and applying AST-level refactorings [packages/coding-agent/src/tools/ast-edit.ts:1-40](). They support multi-path traversal, selector-based filtering, and incremental preview staging for performance.  
See [Search and Discovery Tools](#6.3) for full details.

Sources:  
`[packages/coding-agent/src/tools/grep.ts:1-148]()`,  
`[packages/coding-agent/src/tools/ast-edit.ts:1-40]()`  

### 6.4 Task Delegation Tool  
The `task` tool coordinates delegation of work to parallel subagents, enabling concurrent, isolated task execution for scaling complex workflows. It implements a batch schema, spawn policies with read-only guarantees, and rich output streaming including yield semantics. Isolation modes include filesystem-level strategies such as worktree clones and overlay filesystems [packages/coding-agent/src/tools/bash.ts:78-79](). Concurrency controls and progress reporting are supported for efficient management.  
For details, see [Task Delegation Tool](#6.4).

Sources:  
`[packages/coding-agent/src/tools/bash.ts:78-79]()`  

### 6.5 Remote and Web Tools  
This category integrates web search and scraping tools, including provider-specific implementations supporting search APIs, fetch operations, and browser relay interactions [packages/coding-agent/src/tools/read.ts:85-85](). These tools facilitate wide external knowledge access and browsing capabilities.  
For details, see [Remote and Web Tools](#6.5).

Sources:  
`[packages/coding-agent/src/tools/read.ts:85-85]()`  

### 6.6 Session and Coordination Tools  
Manages session-level utilities and coordination primitives like task lists, interactive ask commands, event buses, goal tracking, and checkpoint/rewind mechanisms [packages/coding-agent/src/session/session-tools.ts:1-138](). Integrations with GitHub (`gh` tool) and cross-development tooling (`xdev`) provide meta-workflow capabilities [packages/coding-agent/src/tools/xdev.ts:46-52](). These tools focus on orchestrating session metadata and distributed workflows rather than direct code manipulation.  
For details, see [Session and Coordination Tools](#6.6).

Sources:  
`[packages/coding-agent/src/session/session-tools.ts:1-138]()`,  
`[packages/coding-agent/src/tools/xdev.ts:46-52]()`

---

Sources:  
- `[packages/coding-agent/src/sdk.ts:7-11]()`  
- `[packages/coding-agent/src/session/agent-session.ts:26-34]()`  
- `[packages/coding-agent/src/tools/index.ts:152-160]()`  
- `[packages/coding-agent/src/session/session-tools.ts:12-138]()`  
- `[packages/coding-agent/src/tools/bash.ts:1-170]()`  
- `[packages/coding-agent/src/tools/bash-interceptor.ts:1-61]()`  
- `[packages/coding-agent/src/tools/output-meta.ts:1-100]()`  
- `[packages/coding-agent/src/tools/tool-result.ts]()`  
- `[packages/coding-agent/src/tools/tool-errors.ts]()`  
- `[packages/coding-agent/src/tools/read.ts:1-174]()`  
- `[packages/coding-agent/src/tools/path-utils.ts:1-133]()`  
- `[packages/coding-agent/src/prompts/tools/read.md:1-15]()`  
- `[packages/coding-agent/src/tools/grep.ts:1-148]()`  
- `[packages/coding-agent/src/tools/ast-edit.ts:1-170]()`  
- `[packages/coding-agent/src/tools/xdev.ts:46-52]()`  
- `[packages/coding-agent/test/sdk-tool-activation.test.ts:38-160]()`

---

