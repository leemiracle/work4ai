<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 7 Tool System · fetched 2026-11-19 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/kilo-docs/pages/code-with-ai/features/file-encoding.md](packages/kilo-docs/pages/code-with-ai/features/file-encoding.md)
- [packages/opencode/src/kilocode/encoding.ts](packages/opencode/src/kilocode/encoding.ts)
- [packages/opencode/src/kilocode/session/processor.ts](packages/opencode/src/kilocode/session/processor.ts)
- [packages/opencode/src/kilocode/session/response-metadata.ts](packages/opencode/src/kilocode/session/response-metadata.ts)
- [packages/opencode/src/kilocode/text-stream.ts](packages/opencode/src/kilocode/text-stream.ts)
- [packages/opencode/src/kilocode/tool/encoded-io.ts](packages/opencode/src/kilocode/tool/encoded-io.ts)
- [packages/opencode/src/kilocode/tool/task.ts](packages/opencode/src/kilocode/tool/task.ts)
- [packages/opencode/src/patch/index.ts](packages/opencode/src/patch/index.ts)
- [packages/opencode/src/session/compaction.ts](packages/opencode/src/session/compaction.ts)
- [packages/opencode/src/session/message-v2.ts](packages/opencode/src/session/message-v2.ts)
- [packages/opencode/src/session/processor.ts](packages/opencode/src/session/processor.ts)
- [packages/opencode/src/session/prompt.ts](packages/opencode/src/session/prompt.ts)
- [packages/opencode/src/tool/apply_patch.ts](packages/opencode/src/tool/apply_patch.ts)
- [packages/opencode/src/tool/edit.ts](packages/opencode/src/tool/edit.ts)
- [packages/opencode/src/tool/external-directory.ts](packages/opencode/src/tool/external-directory.ts)
- [packages/opencode/src/tool/glob.ts](packages/opencode/src/tool/glob.ts)
- [packages/opencode/src/tool/grep.ts](packages/opencode/src/tool/grep.ts)
- [packages/opencode/src/tool/read.ts](packages/opencode/src/tool/read.ts)
- [packages/opencode/src/tool/registry.ts](packages/opencode/src/tool/registry.ts)
- [packages/opencode/src/tool/skill.ts](packages/opencode/src/tool/skill.ts)
- [packages/opencode/src/tool/task.ts](packages/opencode/src/tool/task.ts)
- [packages/opencode/src/tool/tool.ts](packages/opencode/src/tool/tool.ts)
- [packages/opencode/src/tool/webfetch.ts](packages/opencode/src/tool/webfetch.ts)
- [packages/opencode/src/tool/write.ts](packages/opencode/src/tool/write.ts)
- [packages/opencode/src/util/media.ts](packages/opencode/src/util/media.ts)
- [packages/opencode/test/kilocode/encoding.test.ts](packages/opencode/test/kilocode/encoding.test.ts)
- [packages/opencode/test/kilocode/patch.test.ts](packages/opencode/test/kilocode/patch.test.ts)
- [packages/opencode/test/kilocode/read-directory.test.ts](packages/opencode/test/kilocode/read-directory.test.ts)
- [packages/opencode/test/kilocode/session-processor-incomplete-response-retry.test.ts](packages/opencode/test/kilocode/session-processor-incomplete-response-retry.test.ts)
- [packages/opencode/test/kilocode/session-processor-invalid-arguments.test.ts](packages/opencode/test/kilocode/session-processor-invalid-arguments.test.ts)
- [packages/opencode/test/kilocode/session-processor-review-telemetry.test.ts](packages/opencode/test/kilocode/session-processor-review-telemetry.test.ts)
- [packages/opencode/test/kilocode/session-prompt-permission-refresh.test.ts](packages/opencode/test/kilocode/session-prompt-permission-refresh.test.ts)
- [packages/opencode/test/kilocode/session-response-metadata.test.ts](packages/opencode/test/kilocode/session-response-metadata.test.ts)
- [packages/opencode/test/kilocode/task-edit-permissions.test.ts](packages/opencode/test/kilocode/task-edit-permissions.test.ts)
- [packages/opencode/test/kilocode/task-nesting.test.ts](packages/opencode/test/kilocode/task-nesting.test.ts)
- [packages/opencode/test/kilocode/tool-encoding.test.ts](packages/opencode/test/kilocode/tool-encoding.test.ts)
- [packages/opencode/test/kilocode/tool-task-model.test.ts](packages/opencode/test/kilocode/tool-task-model.test.ts)
- [packages/opencode/test/session/compaction.test.ts](packages/opencode/test/session/compaction.test.ts)
- [packages/opencode/test/session/message-v2.test.ts](packages/opencode/test/session/message-v2.test.ts)
- [packages/opencode/test/session/messages-pagination.test.ts](packages/opencode/test/session/messages-pagination.test.ts)
- [packages/opencode/test/session/processor-effect.test.ts](packages/opencode/test/session/processor-effect.test.ts)
- [packages/opencode/test/session/prompt.test.ts](packages/opencode/test/session/prompt.test.ts)
- [packages/opencode/test/session/snapshot-tool-race.test.ts](packages/opencode/test/session/snapshot-tool-race.test.ts)
- [packages/opencode/test/tool/apply_patch.test.ts](packages/opencode/test/tool/apply_patch.test.ts)
- [packages/opencode/test/tool/edit.test.ts](packages/opencode/test/tool/edit.test.ts)
- [packages/opencode/test/tool/external-directory.test.ts](packages/opencode/test/tool/external-directory.test.ts)
- [packages/opencode/test/tool/glob.test.ts](packages/opencode/test/tool/glob.test.ts)
- [packages/opencode/test/tool/grep.test.ts](packages/opencode/test/tool/grep.test.ts)
- [packages/opencode/test/tool/question.test.ts](packages/opencode/test/tool/question.test.ts)
- [packages/opencode/test/tool/read.test.ts](packages/opencode/test/tool/read.test.ts)
- [packages/opencode/test/tool/registry.test.ts](packages/opencode/test/tool/registry.test.ts)
- [packages/opencode/test/tool/skill.test.ts](packages/opencode/test/tool/skill.test.ts)
- [packages/opencode/test/tool/task.test.ts](packages/opencode/test/tool/task.test.ts)
- [packages/opencode/test/tool/tool-define.test.ts](packages/opencode/test/tool/tool-define.test.ts)
- [packages/opencode/test/tool/webfetch.test.ts](packages/opencode/test/tool/webfetch.test.ts)
- [packages/opencode/test/tool/write.test.ts](packages/opencode/test/tool/write.test.ts)
- [packages/plugin/src/example.ts](packages/plugin/src/example.ts)
- [packages/plugin/src/tool.ts](packages/plugin/src/tool.ts)
- [packages/plugin/tsconfig.json](packages/plugin/tsconfig.json)
- [packages/sdk/js/example/example.ts](packages/sdk/js/example/example.ts)
- [packages/sdk/js/tsconfig.json](packages/sdk/js/tsconfig.json)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and scope

The tool system connects agent requests to operations such as file access, search, shell execution, web retrieval, and task delegation. This parent page summarizes how tools are registered and how the main tool groups fit together; implementation details belong on the linked child pages. `SessionPrompt` depends on `ToolRegistry` when preparing session tools, and `SessionProcessor` manages tool-call state during a model response. [packages/opencode/src/session/prompt.ts:40-49](), [packages/opencode/src/session/processor.ts:44-65]()

Sources: [packages/opencode/src/session/prompt.ts:40-49](), [packages/opencode/src/session/processor.ts:44-65]()

## Tool framework overview

`Tool.define` is the common definition mechanism used by built-in tools such as `ReadTool`, `EditTool`, `WebFetchTool`, and `TaskTool`. The registry exposes operations to list tool IDs, retrieve all definitions, and select tools using model, agent, permission, and network-restriction context. [packages/opencode/src/tool/read.ts:75-85](), [packages/opencode/src/tool/edit.ts:85-97](), [packages/opencode/src/tool/webfetch.ts:25-35](), [packages/opencode/src/tool/task.ts:97-114](), [packages/opencode/src/tool/registry.ts:108-124]()

Tool execution participates in the session lifecycle: `SessionProcessor` tracks tool calls and provides operations to update their state and complete them. For the contracts, schema handling, registry gating, and permission/question systems, see [Tool Framework and Permissions](#7.1). [packages/opencode/src/session/processor.ts:44-65]()

Sources: [packages/opencode/src/tool/read.ts:75-85](), [packages/opencode/src/tool/edit.ts:85-97](), [packages/opencode/src/tool/webfetch.ts:25-35](), [packages/opencode/src/tool/task.ts:97-114](), [packages/opencode/src/tool/registry.ts:108-124](), [packages/opencode/src/session/processor.ts:44-65]()

### Tool selection and execution

The registry is an Effect service. Its `tools` operation accepts provider and model identifiers, agent information, optional permission rules, and a network-restriction flag. The registry layer obtains tool services—including file, shell, search, task, web, and Kilo-specific tools—before making them available to sessions. [packages/opencode/src/tool/registry.ts:108-124](), [packages/opencode/src/tool/registry.ts:126-156]()

**Diagram: From agent tool selection to session tool-call handling**

```mermaid
flowchart LR
    SessionPrompt["SessionPrompt"] --> ToolRegistry["ToolRegistry.Service"]
    ToolRegistry --> ToolDefinitions["Tool definitions"]
    ToolDefinitions --> LLM["LLM tool calls"]
    LLM --> SessionProcessor["SessionProcessor"]
    SessionProcessor --> ToolCallState["updateToolCall / completeToolCall"]
```

Sources: [packages/opencode/src/session/prompt.ts:40-49](), [packages/opencode/src/tool/registry.ts:108-156](), [packages/opencode/src/session/processor.ts:44-65]()

Sources: [packages/opencode/src/session/prompt.ts:40-49](), [packages/opencode/src/tool/registry.ts:108-156](), [packages/opencode/src/session/processor.ts:44-65]()

### Built-in tool families

The registry imports and initializes tools spanning file operations, shell, search, web, tasks, and agent support. Kilo-specific additions include repository and context tools, notebook integration, agent-manager integration, and code mode. The table is a high-level index; child pages cover individual behavior and safety controls. [packages/opencode/src/tool/registry.ts:12-49](), [packages/opencode/src/tool/registry.ts:137-156]()

| Tool family | Examples visible in the registry | Child page |
|---|---|---|
| File operations | `ReadTool`, `WriteTool`, `EditTool`, `ApplyPatchTool` | [File Operation Tools](#7.2) |
| Shell | `ShellTool` | [Shell Tool](#7.3) |
| Search and navigation | `GlobTool`, `GrepTool`, `LspTool`, `TodoWriteTool` | [Search and Navigation Tools](#7.4) |
| Web and delegation | `WebFetchTool`, `TaskTool` | [Web Fetch and Task Tools](#7.5) |
| MCP | `MCP` service integration | [MCP Tool Integration](#7.6) |
| Notebooks | `Notebook` service integration | [Notebook Tools](#7.7) |
| Code mode | `KiloCodeMode` | [Codemode Tool Runtime](#7.8) |

Sources: [packages/opencode/src/tool/registry.ts:12-49](), [packages/opencode/src/tool/registry.ts:137-156]()

## File operation tools

`ReadTool` reads files or directories and accepts a path, optional line offset, and optional line limit. Its implementation also uses filesystem, instruction, and LSP services. `EditTool` applies targeted replacements and requests `edit` permission before writing; the implementation also accounts for file encoding and line endings. For read, write, edit, patch, encoding, and media details, see [File Operation Tools](#7.2). [packages/opencode/src/tool/read.ts:39-47](), [packages/opencode/src/tool/read.ts:75-85](), [packages/opencode/src/tool/edit.ts:49-60](), [packages/opencode/src/tool/edit.ts:74-97](), [packages/opencode/src/tool/edit.ts:117-146]()

Sources: [packages/opencode/src/tool/read.ts:39-47](), [packages/opencode/src/tool/read.ts:75-85](), [packages/opencode/src/tool/edit.ts:49-60](), [packages/opencode/src/tool/edit.ts:74-97](), [packages/opencode/src/tool/edit.ts:117-146]()

## Shell tool

`ShellTool` is included in the registry as a built-in tool. The session prompt also imports shell-related services, but the implementation details for command execution, permissions, timeouts, output handling, and background processes are covered in [Shell Tool](#7.3). [packages/opencode/src/tool/registry.ts:12-17](), [packages/opencode/src/tool/registry.ts:152-156](), [packages/opencode/src/session/prompt.ts:61-68]()

Sources: [packages/opencode/src/tool/registry.ts:12-17](), [packages/opencode/src/tool/registry.ts:152-156](), [packages/opencode/src/session/prompt.ts:61-68]()

## Search and navigation tools

The registry includes `GlobTool`, `GrepTool`, `LspTool`, and `TodoWriteTool`; it also imports the shared `Ripgrep` service. These tools let agents navigate project files and access language-server or todo functionality. See [Search and Navigation Tools](#7.4) for implementation details. [packages/opencode/src/tool/registry.ts:3](), [packages/opencode/src/tool/registry.ts:12-20](), [packages/opencode/src/tool/registry.ts:46-49](), [packages/opencode/src/tool/registry.ts:137-156]()

Sources: [packages/opencode/src/tool/registry.ts:3](), [packages/opencode/src/tool/registry.ts:12-20](), [packages/opencode/src/tool/registry.ts:46-49](), [packages/opencode/src/tool/registry.ts:137-156]()

## Web fetch and task tools

`WebFetchTool` validates that URLs use HTTP or HTTPS, requests `webfetch` permission, and supports text, Markdown, or HTML output. `TaskTool` delegates work to subagents; its input includes a background option, and its implementation checks the configured subagent depth. See [Web Fetch and Task Tools](#7.5) for fetching, delegation, and related Kilo tools. [packages/opencode/src/tool/webfetch.ts:14-23](), [packages/opencode/src/tool/webfetch.ts:25-53](), [packages/opencode/src/tool/task.ts:54-74](), [packages/opencode/src/tool/task.ts:111-139]()

Sources: [packages/opencode/src/tool/webfetch.ts:14-23](), [packages/opencode/src/tool/webfetch.ts:25-53](), [packages/opencode/src/tool/task.ts:54-74](), [packages/opencode/src/tool/task.ts:111-139]()

## MCP tool integration

`ToolRegistry` depends on `MCP.Service` while constructing the registry layer, and the session prompt also imports the MCP service. This connects MCP-provided capabilities to the tool system; see [MCP Tool Integration](#7.6) for server configuration, lifecycle, authentication, and exposure details. [packages/opencode/src/tool/registry.ts:30-35](), [packages/opencode/src/tool/registry.ts:126-136](), [packages/opencode/src/session/prompt.ts:47-49]()

Sources: [packages/opencode/src/tool/registry.ts:30-35](), [packages/opencode/src/tool/registry.ts:126-136](), [packages/opencode/src/session/prompt.ts:47-49]()

## Notebook tools

The registry includes the `Notebook` service as a Kilo-specific dependency. See [Notebook Tools](#7.7) for the notebook tool surface and the VS Code notebook bridge. [packages/opencode/src/tool/registry.ts:34-37]()

Sources: [packages/opencode/src/tool/registry.ts:34-37]()

## Codemode tool runtime

The registry imports `KiloCodeMode` alongside Kilo-specific tool services. The codemode runtime is documented separately, including its sandboxed interpreter and tool-runtime integration; see [Codemode Tool Runtime](#7.8). [packages/opencode/src/tool/registry.ts:33-36]()

Sources: [packages/opencode/src/tool/registry.ts:33-36]()

## Natural language and code entity map

This diagram connects common tool-system concepts to code identifiers readers can search for in the repository. [packages/opencode/src/tool/registry.ts:108-124](), [packages/opencode/src/tool/registry.ts:137-156](), [packages/opencode/src/session/prompt.ts:40-49]()

```mermaid
flowchart LR
    UserRequest["Natural-language request"] --> SessionPrompt["SessionPrompt"]
    SessionPrompt --> ToolRegistry["ToolRegistry.Service"]
    ToolRegistry --> ReadTool["ReadTool"]
    ToolRegistry --> EditTool["EditTool"]
    ToolRegistry --> ShellTool["ShellTool"]
    ToolRegistry --> GrepTool["GrepTool"]
    ToolRegistry --> GlobTool["GlobTool"]
    ToolRegistry --> WebFetchTool["WebFetchTool"]
    ToolRegistry --> TaskTool["TaskTool"]
    ToolRegistry --> KiloCodeMode["KiloCodeMode"]
```

Sources: [packages/opencode/src/tool/registry.ts:108-124](), [packages/opencode/src/tool/registry.ts:137-156](), [packages/opencode/src/session/prompt.ts:40-49]()

## Tool calls through a session

The model-facing tool definitions are selected through `ToolRegistry`; the session processor then tracks tool calls and their completion as part of assistant-message processing. This is the bridge between an agent’s request and the corresponding tool implementation. [packages/opencode/src/session/prompt.ts:40-49](), [packages/opencode/src/session/processor.ts:44-65]()

**Diagram: Tool call lifecycle identifiers**

```mermaid
flowchart LR
    ToolRegistry["ToolRegistry.tools"] --> ToolDefinition["Tool definition"]
    ToolDefinition --> ToolContext["Tool.Context"]
    ToolContext --> ToolExecution["Tool execution"]
    ToolExecution --> SessionProcessor["SessionProcessor"]
    SessionProcessor --> ToolPart["SessionV1.ToolPart"]
```

Sources: [packages/opencode/src/tool/registry.ts:108-124](), [packages/opencode/src/session/prompt.ts:40-49](), [packages/opencode/src/session/processor.ts:44-65]()

Sources: [packages/opencode/src/tool/registry.ts:108-124](), [packages/opencode/src/session/prompt.ts:40-49](), [packages/opencode/src/session/processor.ts:44-65]()

## Child pages

- [Tool Framework and Permissions](#7.1) — Tool definitions, registry behavior, schemas, permissions, and questions.
- [File Operation Tools](#7.2) — Reading, writing, editing, patching, encoding, and media handling.
- [Shell Tool](#7.3) — Shell execution and background process handling.
- [Search and Navigation Tools](#7.4) — Search, file navigation, LSP, and todo tools.
- [Web Fetch and Task Tools](#7.5) — Web retrieval and subagent delegation.
- [MCP Tool Integration](#7.6) — MCP server lifecycle and tool exposure.
- [Notebook Tools](#7.7) — Notebook tools and the VS Code notebook bridge.
- [Codemode Tool Runtime](#7.8) — Sandboxed code-mode execution and tool-runtime integration.

Sources: [packages/opencode/src/tool/registry.ts:12-49](), [packages/opencode/src/tool/registry.ts:108-156]()

---

