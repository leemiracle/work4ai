<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · extra page Per-Host Hook Protocols · fetched 2026-11-19 -->

# Per-Host Hook Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hooks/decision.rs](src/hooks/decision.rs)
- [src/hooks/hook_cmd.rs](src/hooks/hook_cmd.rs)
- [src/hooks/hook_cmd/claude_pipeline.rs](src/hooks/hook_cmd/claude_pipeline.rs)
- [src/hooks/init/antigravity.rs](src/hooks/init/antigravity.rs)
- [src/hooks/init/instructions_agents.rs](src/hooks/init/instructions_agents.rs)
- [src/hooks/permissions.rs](src/hooks/permissions.rs)
- [src/hooks/rewrite_cmd.rs](src/hooks/rewrite_cmd.rs)
- [tests/antigravity_hook_test.rs](tests/antigravity_hook_test.rs)
- [tests/trae_hook_test.rs](tests/trae_hook_test.rs)

</details>



This page details the JSON payload and response contracts for the various AI agent hosts that integrate with RTK's hook system. The hook system allows RTK to intercept and rewrite shell commands issued by AI agents, optimizing their output for token efficiency. Each host may have a slightly different protocol for communicating with the RTK hook.

The core logic for processing incoming hook calls and rewriting commands resides in `src/hooks/hook_cmd.rs` [src/hooks/hook_cmd.rs:1-156](). This module is responsible for parsing the host's JSON input, detecting the specific host format, applying permission checks, and returning a rewritten command or a decision to the host.

Sources:
- [src/hooks/hook_cmd.rs:1-156]()

## Common Hook Principles

Regardless of the specific host, RTK's hook system adheres to several common principles:

*   **JSON-based Communication**: All hooks communicate via JSON payloads over standard input (`stdin`) and standard output (`stdout`).
*   **Fail-Open Design**: If RTK encounters an error (e.g., malformed JSON, internal processing error), it aims to fail silently or defer to the host's default behavior, ensuring the agent's workflow is not interrupted.
*   **Exit Code Contract**: The `rtk rewrite` command, which is often called by the host-specific hook scripts, uses a specific exit code contract to signal the outcome to the caller [src/hooks/rewrite_cmd.rs:66-87]():
    *   `0`: Rewrite allowed – the rewritten command is printed to `stdout`.
    *   `1`: No RTK equivalent – the original command should be passed through unchanged.
    *   `2`: Deny rule matched – the host should defer to its native deny handling.
    *   `3`: Ask rule or no rule matched – the rewritten command is printed to `stdout`, and the host should prompt the user for approval.
*   **Permission System**: Commands are checked against a set of deny, ask, and allow rules defined in `src/hooks/permissions.rs` [src/hooks/permissions.rs:1-164](). This system determines the `PermissionVerdict` (`Allow`, `Deny`, `Ask`, `Default`) which influences the final `HookDecision`.

Sources:
- [src/hooks/permissions.rs:1-164]()
- [src/hooks/rewrite_cmd.rs:66-87]()

## Host-Specific Protocols

### run_claude (Claude Code)

Claude Code uses a shell-based `PreToolUse` hook. The hook expects a JSON payload on `stdin` and returns an `updatedInput` JSON object on `stdout` for transparent command rewriting.

**Input Payload (Example):**

```json
{
  "tool_name": "Bash",
  "tool_input": {
    "command": "git status"
  },
  "hook_event_name": "PreToolUse",
  "session_id": "..."
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "updatedInput": {
    "tool_name": "Bash",
    "tool_input": {
      "command": "rtk git status"
    }
  }
}
```

**Output Response (Example - Deny):**

```json
{
  "updatedInput": {
    "tool_name": "Bash",
    "tool_input": {
      "command": "git status"
    }
  },
  "system_message": "RTK denied this command due to a security rule."
}
```

**Key Characteristics:**

*   **`tool_name`**: Typically `"Bash"` or `"runTerminalCommand"` [src/hooks/hook_cmd.rs:107-108]().
*   **`tool_input.command`**: The original shell command string.
*   **`updatedInput`**: The field in the response JSON that contains the rewritten command.
*   **`system_message`**: An optional field for providing user-facing messages, especially for `Deny` decisions.

Sources:
- [src/hooks/hook_cmd.rs:107-108]()

### run_copilot (GitHub Copilot CLI, VS Code Copilot Chat, JetBrains Copilot)

The `run_copilot` function [src/hooks/hook_cmd.rs:69-98]() handles multiple Copilot variants by detecting the input JSON format.

#### VS Code Copilot Chat / Claude Code Format

This format uses snake_case keys and is detected by `tool_name` and `tool_input.command` [src/hooks/hook_cmd.rs:100-120]().

**Input Payload (Example):**

```json
{
  "tool_name": "runTerminalCommand",
  "tool_input": {
    "command": "ls -l"
  }
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "updatedInput": {
    "tool_name": "runTerminalCommand",
    "tool_input": {
      "command": "rtk ls -l"
    }
  }
}
```

#### GitHub Copilot CLI Native Format (Legacy)

This format uses camelCase keys (`toolName`, `toolArgs`) and is primarily for legacy installations or specific IDE integrations like JetBrains [src/hooks/hook_cmd.rs:124-150]().

**Input Payload (Example):**

```json
{
  "toolName": "bash",
  "toolArgs": "{\"command\":\"npm test\",\"description\":\"Run tests\"}"
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "modifiedArgs": "{\"command\":\"rtk npm test\",\"description\":\"Run tests\"}"
}
```

#### JetBrains Copilot IDE Format

Similar to the native Copilot CLI format, but `toolName` is `"run_in_terminal"` [src/hooks/hook_cmd.rs:131-149](). Only top-level deny decisions are honored, so rewrites are returned as deny-with-suggestion responses [src/hooks/hook_cmd.rs:61-62]().

**Key Characteristics:**

*   **Format Detection**: `detect_format` [src/hooks/hook_cmd.rs:100-154]() distinguishes between `VsCode`, `CopilotCli`, and `CopilotIde` based on JSON structure.
*   **`updatedInput` / `modifiedArgs`**: The field used for returning the rewritten command depends on the detected format.

Sources:
- [src/hooks/hook_cmd.rs:61-62]()
- [src/hooks/hook_cmd.rs:69-98]()
- [src/hooks/hook_cmd.rs:100-120]()
- [src/hooks/hook_cmd.rs:124-150]()
- [src/hooks/hook_cmd.rs:131-149]()

### run_cursor (Cursor)

Cursor's hook protocol is similar to Claude Code's `VsCode` format, using `tool_name` and `tool_input.command`.

**Input Payload (Example):**

```json
{
  "tool_name": "Bash",
  "tool_input": {
    "command": "docker ps"
  }
}
```

**Output Response (Example - AskRewrite):**

```json
{
  "updatedInput": {
    "tool_name": "Bash",
    "tool_input": {
      "command": "rtk docker ps"
    }
  },
  "system_message": "RTK suggests rewriting this command. Please approve."
}
```

**Key Characteristics:**

*   **`tool_name`**: Typically `"Bash"`.
*   **`tool_input.command`**: The original shell command.
*   **`updatedInput`**: Contains the rewritten command.
*   **BOM Handling**: `strip_leading_bom` [src/hooks/hook_cmd.rs:72-74]() is used to handle Byte Order Marks that some Windows hosts (like Cursor) might prepend to `stdin`.

Sources:
- [src/hooks/hook_cmd.rs:72-74]()

### run_gemini (Gemini)

Gemini's hook protocol is handled similarly across JSON streams. It expects a JSON payload with a `command` field.

**Input Payload (Example):**

```json
{
  "command": "ls -a"
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "command": "rtk ls -a"
}
```

**Key Characteristics:**

*   **`command`**: The primary field for both input and output.
*   **Permissions**: Gemini uses its own permission rules checked via `check_command_for` [src/hooks/permissions.rs:57-59]().

Sources:
- [src/hooks/permissions.rs:57-59]()

### run_codex (Codex)

Codex's hook protocol expects a JSON payload with a `command` field.

**Input Payload (Example):**

```json
{
  "command": "find . -name '*.rs'"
}
```

**Output Response (Example - AskRewrite):**

```json
{
  "command": "rtk find . -name '*.rs'",
  "system_message": "RTK suggests rewriting this command."
}
```

**Key Characteristics:**

*   **`command`**: The primary field for both input and output.
*   **Permissions**: Codex enforces its native execution rules after validation.

Sources:
- [src/hooks/permissions.rs:45-47]()

### run_trae (Trae)

Trae's hook protocol expects a JSON payload with a `command` field under `tool_input`.

**Input Payload (Example):**

```json
{
  "tool_name": "RunCommand",
  "tool_input": {
    "command": "cargo build"
  }
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "command": "rtk cargo build"
}
```

**Key Characteristics:**

*   **`command`**: The primary field for command extraction.
*   **Permissions**: Trae resolves through `PermissionVerdict::Default` [src/hooks/permissions.rs:48-48]().

Sources:
- [src/hooks/permissions.rs:48-48]()

### run_droid (Droid)

Droid's hook protocol expects a JSON payload with a `command` field.

**Input Payload (Example):**

```json
{
  "command": "pytest"
}
```

**Output Response (Example - AskRewrite):**

```json
{
  "command": "rtk pytest",
  "system_message": "RTK suggests rewriting this command."
}
```

**Key Characteristics:**

*   **`command`**: The primary field for both input and output.
*   **Permissions**: Droid uses its own permission rules mapped in `permissions.rs` [src/hooks/permissions.rs:51-51]().

Sources:
- [src/hooks/permissions.rs:51-51]()

### run_vibe (Mistral Vibe)

Vibe's hook protocol expects a JSON payload with `tool_name`, `tool_input.command`, `hook_event_name`, and `session_id`.

**Input Payload (Example):**

```json
{
  "tool_name": "bash",
  "tool_input": {
    "command": "npm install"
  },
  "hook_event_name": "pre_tool",
  "session_id": "..."
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "hook_specific_output": {
    "tool_input": {
      "command": "rtk npm install"
    }
  },
  "system_message": "RTK optimized this command."
}
```

**Key Characteristics:**

*   **`tool_name`**: Typically `"bash"`.
*   **`tool_input.command`**: The original shell command.
*   **`hook_specific_output.tool_input.command`**: The field for returning the rewritten command.

Sources:
- [src/hooks/permissions.rs:52-52]()

### run_antigravity (Antigravity)

Antigravity's hook protocol expects a JSON payload matching command execution configurations like `run_command` [src/hooks/init/antigravity.rs:14-31]().

**Input Payload (Example):**

```json
{
  "toolCall": {
    "name": "run_command",
    "args": {
      "CommandLine": "kubectl get pods"
    }
  }
}
```

**Output Response (Example - AskRewrite):**

```json
{
  "decision": "allow",
  "overwrite": {
    "CommandLine": "rtk kubectl get pods"
  }
}
```

**Key Characteristics:**

*   **`CommandLine`**: The primary field for command extraction [tests/antigravity_hook_test.rs:9-23]().
*   **Permissions**: Antigravity evaluates permissions through `check_command_for` [src/hooks/permissions.rs:53-53]().

Sources:
- [src/hooks/init/antigravity.r:14-31]()
- [src/hooks/permissions.rs:53-53]()
- [tests/antigravity_hook_test.rs:9-23]()

### run_opencode (OpenCode)

OpenCode's hook protocol is handled via specialized rule evaluation.

**Input Payload (Example):**

```json
{
  "command": "git diff"
}
```

**Output Response (Example - AllowRewrite):**

```json
{
  "command": "rtk git diff"
}
```

**Key Characteristics:**

*   **`command`**: The primary field for both input and output.
*   **Permissions**: OpenCode uses specific rules loaded via `permissions_opencode::load_opencode_rules` [src/hooks/permissions.rs:62-65]().

Sources:
- [src/hooks/permissions.rs:62-65]()

## Hook System Architecture

The following diagram illustrates the general flow of a command through the RTK hook system, bridging natural language interaction models to concrete Rust code structures.

Title: "RTK Hook System Data Flow"
```mermaid
graph TD
    "AI_Agent" -->|SendsCommandJSON| "run_copilot"
    "AI_Agent" -->|SendsCommandJSON| "run_claude"
    "run_copilot" --> "detect_format"
    "run_claude" --> "check_command_for"
    "detect_format" --> "check_command_for"
    "check_command_for" --> "check_command_with_rules_and_prefixes"
    "check_command_with_rules_and_prefixes" --> "decide"
    "decide" --> "HookDecision"
    "HookDecision" -->|AllowRewrite| "OutputRewrittenJSON"
    "HookDecision" -->|Deny| "OutputDenyResponse"
```
Sources:
- [src/hooks/hook_cmd.rs:67-98]()
- [src/hooks/permissions.rs:57-75]()
- [src/hooks/decision.rs:33-48]()

## Code Entity to System Name Mapping

This diagram maps conceptual agent host concepts to their specific implementations in the codebase.

Title: "Host to RTK Hook Function Mapping"
```mermaid
graph TD
    subgraph "Host Integrations"
        "ClaudeCode"["Claude Code"]
        "Copilot"["Copilot"]
        "Cursor"["Cursor"]
        "Antigravity"["Antigravity"]
        "OpenCode"["OpenCode"]
    end

    subgraph "Code Entities"
        "hook_cmd_rs"["src/hooks/hook_cmd.rs"]
        "permissions_rs"["src/hooks/permissions.rs"]
        "rewrite_cmd_rs"["src/hooks/rewrite_cmd.rs"]
        "permissions_opencode"["src/hooks/permissions_opencode.rs"]
    end

    "ClaudeCode" -->|"calls"| "hook_cmd_rs"
    "Copilot" -->|"calls"| "run_copilot"
    "Cursor" -->|"calls"| "hook_cmd_rs"
    "Antigravity" -->|"calls"| "run_antigravity"
    "OpenCode" -->|"calls"| "permissions_opencode"

    "hook_cmd_rs" -->|"checks"| "permissions_rs"
    "permissions_opencode" -->|"loads rules"| "permissions_rs"
    "permissions_rs" -->|"applies rules"| "rewrite_cmd_rs"
```
Sources:
- [src/hooks/hook_cmd.rs:1-156]()
- [src/hooks/permissions.rs:1-75]()
- [src/hooks/rewrite_cmd.rs:91-125]()

---

