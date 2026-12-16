<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · extra page Shell Tool · fetched 2026-11-19 -->

# Shell Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/services/prompt-processors/shellProcessor.test.ts](packages/cli/src/services/prompt-processors/shellProcessor.test.ts)
- [packages/cli/src/services/prompt-processors/shellProcessor.ts](packages/cli/src/services/prompt-processors/shellProcessor.ts)
- [packages/cli/src/ui/components/PermissionsDialog.tsx](packages/cli/src/ui/components/PermissionsDialog.tsx)
- [packages/cli/src/ui/hooks/shellCommandProcessor.test.ts](packages/cli/src/ui/hooks/shellCommandProcessor.test.ts)
- [packages/cli/src/ui/hooks/shellCommandProcessor.ts](packages/cli/src/ui/hooks/shellCommandProcessor.ts)
- [packages/core/src/core/permission-helpers.test.ts](packages/core/src/core/permission-helpers.test.ts)
- [packages/core/src/core/permission-helpers.ts](packages/core/src/core/permission-helpers.ts)
- [packages/core/src/core/permissionFlow.test.ts](packages/core/src/core/permissionFlow.test.ts)
- [packages/core/src/core/permissionFlow.ts](packages/core/src/core/permissionFlow.ts)
- [packages/core/src/permissions/permission-manager.test.ts](packages/core/src/permissions/permission-manager.test.ts)
- [packages/core/src/permissions/permission-manager.ts](packages/core/src/permissions/permission-manager.ts)
- [packages/core/src/permissions/rule-parser.ts](packages/core/src/permissions/rule-parser.ts)
- [packages/core/src/permissions/shell-semantics.test.ts](packages/core/src/permissions/shell-semantics.test.ts)
- [packages/core/src/permissions/shell-semantics.ts](packages/core/src/permissions/shell-semantics.ts)
- [packages/core/src/permissions/types.ts](packages/core/src/permissions/types.ts)
- [packages/core/src/services/shellExecutionService.test.ts](packages/core/src/services/shellExecutionService.test.ts)
- [packages/core/src/services/shellExecutionService.ts](packages/core/src/services/shellExecutionService.ts)
- [packages/core/src/tools/__snapshots__/shell.test.ts.snap](packages/core/src/tools/__snapshots__/shell.test.ts.snap)
- [packages/core/src/tools/shell.test.ts](packages/core/src/tools/shell.test.ts)
- [packages/core/src/tools/shell.ts](packages/core/src/tools/shell.ts)
- [packages/core/src/utils/shell-utils.test.ts](packages/core/src/utils/shell-utils.test.ts)
- [packages/core/src/utils/shell-utils.ts](packages/core/src/utils/shell-utils.ts)
- [packages/core/src/utils/systemEncoding.test.ts](packages/core/src/utils/systemEncoding.test.ts)
- [packages/core/src/utils/systemEncoding.ts](packages/core/src/utils/systemEncoding.ts)

</details>



This page documents the `ShellTool`, `ShellToolInvocation`, and `ShellExecutionService` — the subsystem that enables the AI coding agent to execute arbitrary shell commands. It covers parameter validation, command allow/deny lists, per-command confirmation, the two execution backends (`node-pty` vs `child_process`), output streaming, encoding detection, foreground versus background execution, and the interactive shell mode.

For the higher-level tool system that routes LLM tool calls into this and other tools, see [Tool System Architecture](4.5). For the interactive shell mode toggle and UI presentation, see [Shell Mode](5.5). For the user-facing reference, see [Shell Integration](6.3).

---

## Class Structure

The shell tool spans core backend logic, execution management services, and CLI UI hooks:

| Class / Hook / Service | File | Role |
|---|---|---|
| `ShellTool` | [packages/core/src/tools/shell.ts:34-38]() | Tool declaration, parameter schema, and validation rules. |
| `ShellToolInvocation` | [packages/core/src/tools/shell.ts:35-35]() | Per-invocation logic: AST-based permission checks, confirmation details, and execution orchestration. |
| `ShellExecutionService` | [packages/core/src/services/shellExecutionService.ts:70-73]() | Low-level process spawning, PTY management, output streaming, and process cleanup. |
| `useShellCommandProcessor` | [packages/cli/src/ui/hooks/shellCommandProcessor.ts:77-89]() | React hook for interactive shell mode, managing PTY state and terminal UI updates. |

**Component Relationship and Data Flow:**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["UserPromptOrToolCall"]
    end

    subgraph "Code Entity Space"
        ShellTool["ShellTool"]
        ShellInvocation["ShellToolInvocation"]
        ShellExecSvc["ShellExecutionService"]
        ShellUtils["shell-utils.ts"]
        AstParser["shellAstParser.ts"]
    end

    UserPrompt -->|build| ShellTool
    ShellTool -->|creates| ShellInvocation
    ShellInvocation -->|isShellCommandReadOnlyAST| AstParser
    ShellInvocation -->|getShellConfiguration| ShellUtils
    ShellInvocation -->|execute| ShellExecSvc
    ShellExecSvc -->|spawn| NodePTY["node-pty"]
    ShellExecSvc -->|spawn| ChildProcess["node:child_process"]
```
Sources: [packages/core/src/tools/shell.ts:34-38](), [packages/core/src/services/shellExecutionService.ts:70-73](), [packages/cli/src/ui/hooks/shellCommandProcessor.ts:77-89]()

---

## Tool Declaration (`ShellTool`)

`ShellTool` registers itself under the canonical name `run_shell_command` [packages/core/src/tools/shell.ts:16](). It defines the JSON schema provided to the LLM for shell execution requests.

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `command` | `string` | Yes | The shell command string to execute. [packages/core/src/tools/shell.ts:53-53]() |
| `is_background` | `boolean` | Yes | Flag indicating whether to run the process in the background. [packages/core/src/tools/shell.ts:54-54]() |
| `timeout` | `number` | No | Timeout in milliseconds for foreground execution. [packages/core/src/tools/shell.ts:55-55]() |
| `description` | `string` | No | Optional human-readable description. [packages/core/src/tools/shell.ts:56-56]() |
| `directory` | `string` | No | Absolute path for the command execution working directory. [packages/core/src/tools/shell.ts:57-57]() |

Sources: [packages/core/src/tools/shell.ts:52-58]()

---

## Parameter Validation

Before executing any shell command, `ShellTool` validates inputs for security and workspace boundaries:

1.  **Empty Check**: Rejects empty or whitespace-only command strings.
2.  **Safety Check**: Invokes `isCommandAllowed` to block forbidden patterns or dangerous command substitutions like `$()` and backticks [packages/core/src/utils/shell-utils.ts:141-144]().
3.  **Directory Validation**: 
    *   Verifies that the target directory is an absolute path.
    *   Enforces workspace boundary checks.
    *   Explicitly forbids execution within sensitive user skill directories (`~/.qwen/skills`).
4.  **Timeout Constraints**: Validates timeout values are positive integers within allowed bounds.

Sources: [packages/core/src/tools/shell.ts:574-632](), [packages/core/src/utils/shell-utils.ts:141-144]()

---

## Confirmation and Permissions

`ShellToolInvocation` determines whether a specific command requires explicit user approval based on AST analysis and rule lists.

### AST-Based Read-Only Detection
The system uses AST parsers (`isShellCommandReadOnlyAST`) to inspect command structures [packages/core/src/permissions/permission-manager.ts:22-24](). If a command is classified as strictly read-only (e.g., `ls`, `pwd`, `git status`), permissions default to `'allow'`, bypassing confirmation prompts.

### Allow/Deny Lists and Per-Command Confirmation
Commands are checked against user-configured allow and deny rules [packages/core/src/utils/shell-utils.ts:130-192](). Compound commands are split into individual segments, evaluating each clause. If any segment falls outside the allowlist or requires user confirmation, a prompt is generated detailing the operation, root command, and suggested permission rules [packages/core/src/tools/shell.ts:126-178]().

Sources: [packages/core/src/tools/shell.ts:97-194](), [packages/core/src/permissions/permission-manager.ts:22-24](), [packages/core/src/utils/shell-utils.ts:130-192]()

---

## Execution Backends (`ShellExecutionService`)

`ShellExecutionService` handles low-level process creation across operating systems, supporting both pseudoterminals (`node-pty`) and standard child processes (`node:child_process`).

### Backend Selection and Fallback

```mermaid
graph TD
    subgraph "Natural Language Space"
        CommandInput["CommandInputString"]
    end

    subgraph "Code Entity Space"
        Execute["ShellExecutionService.execute"]
        CheckPty["getPty"]
        PtyExec["executeWithPty"]
        CpExec["childProcessFallback"]
    end

    CommandInput --> Execute
    Execute --> CheckPty
    CheckPty -- "Available" --> PtyExec
    CheckPty -- "Unavailable/Disabled" --> CpExec
```
Sources: [packages/core/src/services/shellExecutionService.ts:70-73]()

### Encoding Detection
The service analyzes output buffers using `getCachedEncodingForBuffer` to correctly handle system encodings (such as UTF-8, UTF-16, or legacy code pages via `chcp` on Windows) before returning text results [packages/core/src/utils/systemEncoding.ts:61-87]().

Sources: [packages/core/src/services/shellExecutionService.ts:17-18](), [packages/core/src/utils/systemEncoding.ts:61-87]()

---

## Foreground vs. Background Execution

| Feature | Foreground (`is_background: false`) | Background (`is_background: true`) |
|---|---|---|
| **Timeout Handling** | Subject to configured timeout thresholds [packages/core/src/tools/shell.ts:55-55](). | No execution timeout applied. |
| **Lifecycle** | Awaits process completion and collects exit codes. | Returns process ID (`pid`) immediately. |
| **Tracking** | Synchronous execution stream within the turn. | Registered and monitored via `BackgroundShellRegistry` [packages/core/src/services/backgroundShellRegistry.ts:76-77](). |

### Status File Guidance
Background processes write output and status updates to sidecar status files. The tool instructs the LLM to inspect these files to determine process liveness rather than relying on stdout buffering [packages/core/src/tools/shell.ts:135-141]().

Sources: [packages/core/src/tools/shell.ts:135-141](), [packages/core/src/services/backgroundShellRegistry.ts:76-77]()

---

## Interactive Shell Mode

The `useShellCommandProcessor` hook powers direct user shell entry from the terminal UI [packages/cli/src/ui/hooks/shellCommandProcessor.ts:77-89]().

1.  **State Management**: Tracks active session PTY identifiers (`activeShellPtyId`) [packages/cli/src/ui/hooks/shellCommandProcessor.ts:90-90]().
2.  **Output Streaming**: Streams stdout/stderr events into the UI history buffer, throttled at `OUTPUT_UPDATE_INTERVAL_MS` intervals [packages/cli/src/ui/hooks/shellCommandProcessor.ts:36-36]().
3.  **LLM Integration**: Appends executed interactive shell commands and results into the LLM conversation history via `addShellCommandToLlmHistory` [packages/cli/src/ui/hooks/shellCommandProcessor.ts:44-48]().

Sources: [packages/cli/src/ui/hooks/shellCommandProcessor.ts:36-89]()

---

## Process Cleanup

`ShellExecutionService` ensures terminated or cancelled commands clean up child processes properly:
*   **POSIX**: Kills process groups by issuing `SIGKILL` to negative PIDs (`-pid`).
*   **Windows**: Invokes `taskkill /f /t /pid` to recursively terminate process trees.

Sources: [packages/core/src/services/shellExecutionService.ts:41-41]()

---

