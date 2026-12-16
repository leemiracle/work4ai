<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · extra page Permissions and Decisions · fetched 2026-11-19 -->

# Permissions and Decisions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/README.md](hooks/README.md)
- [hooks/opencode/README.md](hooks/opencode/README.md)
- [hooks/opencode/rtk.test.mjs](hooks/opencode/rtk.test.mjs)
- [hooks/opencode/rtk.ts](hooks/opencode/rtk.ts)
- [src/hooks/decision.rs](src/hooks/decision.rs)
- [src/hooks/hook_cmd.rs](src/hooks/hook_cmd.rs)
- [src/hooks/hook_cmd/claude_pipeline.rs](src/hooks/hook_cmd/claude_pipeline.rs)
- [src/hooks/init/opencode.rs](src/hooks/init/opencode.rs)
- [src/hooks/permissions.rs](src/hooks/permissions.rs)
- [src/hooks/permissions_opencode.rs](src/hooks/permissions_opencode.rs)
- [src/hooks/rewrite_cmd.rs](src/hooks/rewrite_cmd.rs)
- [tests/rewrite_exit_code_test.rs](tests/rewrite_exit_code_test.rs)

</details>



This page details how RTK handles command permissions and decisions within its hook system. It covers the loading and precedence of permission rules (`Deny > Ask > Allow > Default`), the `PermissionVerdict` and `HookDecision` enums, the role of `src/hooks/decision.rs`, specific rules for OpenCode, and how unattestable constructs are handled.

## Permission Rule Loading and Precedence

RTK's hook system evaluates commands against a set of permission rules to determine whether a command can be rewritten and automatically allowed, rewritten with user confirmation, or denied. The core logic resides in `src/hooks/permissions.rs` [src/hooks/permissions.rs:1-156]().

### PermissionVerdict

The outcome of checking a command against permission rules is encapsulated by the `PermissionVerdict` enum [src/hooks/permissions.rs:19-32]():
- `Allow`: An explicit allow rule matched. The command is safe to auto-allow.
- `Deny`: A deny rule matched. The command is denied, and RTK defers to the agent's native deny handling.
- `Ask`: An ask rule matched. The command is rewritten, but the agent should prompt the user for confirmation.
- `Default`: No rule matched. This defaults to ask, matching Claude Code's least-privilege default.
- `Defer`: A deny rule matched inside a shell wrapper's script; RTK neither rewrites nor decides.

### Rule Precedence

The checking functions implement strict precedence logic:
1. **Deny**: Deny rules take the highest priority so that a denied command is never processed for rewriting [src/hooks/decision.rs:134-137]().
2. **Defer**: Defers handling when shell script analysis requires it.
3. **Ask**: If any segment matches an ask rule, the final verdict is `Ask`.
4. **Allow**: For a command to be `Allow`, every non-empty segment of a compound command must independently match an allow rule.
5. **Default**: If no rules match, it falls back to `Default`.

### Rule Loading

Permission rules are loaded from agent-specific configuration files via `load_rules_for` [src/hooks/permissions.rs:66-75](). For Claude Code, it reads `settings.json` and `settings.local.json` files from project and user directories.

#### Permission Rule Loading Flow
```mermaid
graph TD
    A["check_command_for(cmd, host)"] --> B{"Is host OpenCode?"};
    B -- "Yes" --> C["load_opencode_rules(agent)"];
    B -- "No" --> D["load_rules_for(host)"];
    D -- "Host::Claude" --> E["load_permission_rules()"];
    E --> F["Read settings.json files"];
    F --> G["Merge rules"];
    G --> H["check_command_with_rules(cmd, deny, ask, allow)"];
    C --> I["check_command_with_opencode_rules(cmd, rules)"];
    H & I --> J["PermissionVerdict"];
```
Sources:
- [src/hooks/permissions.rs:57-75]()

## HookDecision

The `HookDecision` enum [src/hooks/decision.rs:38-48]() represents the final action RTK decides a hook should take:
- `AllowRewrite(String)`: The command can be rewritten, and the host may auto-allow it.
- `AskRewrite(String)`: The command is rewritten, but the host should prompt the user for approval.
- `Defer`: RTK says nothing, and the host handles the original command untouched.
- `Deny`: A deny rule matched.

The `decide` function in `src/hooks/decision.rs` combines the `PermissionVerdict` with command rewrite status to produce a `HookDecision`.

### Decision Flow
```mermaid
graph TD
    A["Incoming Command"] --> B["check_command_for(cmd, host)"];
    B --> C["PermissionVerdict"];
    C -- "Deny" --> D["HookDecision::Deny"];
    C -- "Allow / Ask / Default" --> E["rewrite_command(cmd)"];
    E -- "Rewrite valid" --> F["HookDecision::AllowRewrite / AskRewrite"];
    E -- "No rewrite / Unattestable" --> G["HookDecision::Defer"];
    F & D & G --> H["Final HookDecision"];
```
Sources:
- [src/hooks/decision.rs:1-137]()
- [src/hooks/permissions.rs:19-32]()

### `rtk rewrite` Exit Codes

When `rtk rewrite` runs as a subprocess, it communicates the `HookDecision` via exit codes [src/hooks/rewrite_cmd.rs:66-125]():
- **Exit 0**: `AllowRewrite` — Rewrite allowed.
- **Exit 1**: `Defer` — Passthrough / no rewrite.
- **Exit 2**: `Deny` — Deny rule matched.
- **Exit 3**: `AskRewrite` — Ask rule or default prompt required.

The `ApprovalOwner` enum [src/hooks/decision.rs:83-91]() and its `apply` method [src/hooks/decision.rs:122-130]() allow delegates (like OpenClaw) to relax a `Default` verdict from `AskRewrite` to `AllowRewrite` if they manage their own execution approval gates.

Sources:
- [src/hooks/rewrite_cmd.rs:66-125]()
- [src/hooks/decision.rs:83-130]()

## OpenCode-Specific Rules

OpenCode features a distinct permission rule structure implemented in `src/hooks/permissions_opencode.rs` [src/hooks/permissions_opencode.rs:1-13]().

### OpenCode Rule Structure
Rules are defined as `Rule` structs [src/hooks/permissions_opencode.rs:26-31]() consisting of:
- `permission`: Target permission domain (e.g., `"bash"` or `"shell"`).
- `pattern`: Wildcard pattern string matching the command.
- `action`: `Action::Allow`, `Action::Ask`, or `Action::Deny` [src/hooks/permissions_opencode.rs:9-13]().

### OpenCode Evaluation
The function `check_command_with_opencode_rules` [src/hooks/permissions_opencode.rs:91-119]() splits input commands via `split_for_permissions` [src/hooks/permissions_opencode.rs:93]() and checks them against loaded rules using `wildcard_match` [src/hooks/permissions_opencode.rs:33-43]().

Sources:
- [src/hooks/permissions_opencode.rs:1-119]()

## Unattestable Constructs

Certain shell constructs are classified as "unattestable" because their runtime behavior cannot be statically decomposed or verified safely (e.g., complex command substitution or stream redirects). 

When `contains_unattestable_construct` identifies such elements, the permission subsystem forces a verdict of `Ask` [src/hooks/permissions_opencode.rs:102-104](), ensuring that unverified shell expansions do not silently bypass user authorization prompts or execute unauthorized actions.

Sources:
- [src/hooks/permissions.rs:77-108]()
- [src/hooks/permissions_opencode.rs:102-104]()
- [src/discover/lexer.rs:4-10]()

---

