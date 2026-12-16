<!-- source: DeepWiki mcp.deepwiki.com · repo mksglu/context-mode · page 8 Security · fetched 2026-11-19 -->

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.bundle.mjs](cli.bundle.mjs)
- [hooks/security.bundle.mjs](hooks/security.bundle.mjs)
- [hooks/session-db.bundle.mjs](hooks/session-db.bundle.mjs)
- [hooks/session-extract.bundle.mjs](hooks/session-extract.bundle.mjs)
- [hooks/session-snapshot.bundle.mjs](hooks/session-snapshot.bundle.mjs)
- [server.bundle.mjs](server.bundle.mjs)
- [src/security.ts](src/security.ts)
- [src/util/claude-config.ts](src/util/claude-config.ts)
- [tests/adapters/claude-code-memory.test.ts](tests/adapters/claude-code-memory.test.ts)
- [tests/adapters/cursor-claude-compat-config-dir.test.ts](tests/adapters/cursor-claude-compat-config-dir.test.ts)
- [tests/analytics/lifetime-stats-config-dir.test.ts](tests/analytics/lifetime-stats-config-dir.test.ts)
- [tests/hooks/codex-goal-compact.test.ts](tests/hooks/codex-goal-compact.test.ts)
- [tests/security.test.ts](tests/security.test.ts)
- [tests/security/project-boundary-852.test.ts](tests/security/project-boundary-852.test.ts)
- [tests/session/session-goal.test.ts](tests/session/session-goal.test.ts)

</details>



This document explains the security enforcement system in context-mode, including the deny-only firewall, policy configuration format, and dual-layer enforcement architecture. Security policies extend platform-native permission rules (e.g., Claude Code's `.claude/settings.json`) to the MCP sandbox, blocking dangerous commands in both native tools and context-mode's `ctx_execute`, `ctx_execute_file`, and `ctx_batch_execute` tools.

For information about platform-specific adapter implementations, see [Platform Adapters](#6). For hook lifecycle and enforcement timing, see [Hook System](#5).

---

## Security Architecture

Context-mode implements a **deny-only firewall** with **dual-layer enforcement**, **fail-open semantics**, and **project boundary containment**. The system reads security policies from `settings.json` (project or global) and enforces them at two points: **hook-side** (PreToolUse) and **server-side** (MCP tool handlers).

### Deny-Only Philosophy

The firewall has no default deny rules. Only explicitly configured `deny` patterns block commands. This design prevents breaking legitimate workflows — if you haven't configured security policies, nothing changes. When a `deny` pattern matches, the command is blocked regardless of any `allow` patterns (deny always wins).

[src/security.ts:10-16]() defines the `SecurityPolicy` structure used to manage these decisions.

### Project Boundary Containment (Issue #852)

To prevent agents from escaping the workspace via relative path traversal (`../`) or absolute paths, the system implements strict project boundary containment. The `checkProjectBoundary` helper ensures that tools like `ctx_execute_file` only operate on files within the project root unless explicitly allowed by a `Read(...)` rule in the host's `settings.json`.

[tests/security/project-boundary-852.test.ts:25-111]() pins the `isPathInsideProject` primitive and verify that `evaluateProjectContainment` correctly blocks escapes like `/etc/passwd` or sibling directories while allowing paths opted-in via host rules.

### Fail-Open Semantics

If security policy files are missing, malformed, or fail to read, the system **allows** the command through. This prevents the security layer from breaking the system due to configuration errors.

[hooks/security.bundle.mjs:1-10]() (and related hook logic) demonstrates how policy evaluation defaults to allowing the operation if I/O failures occur during policy loading.

### Two-Layer Enforcement

```mermaid
flowchart TB
    Agent["AI Agent<br/>Tool Call"]
    PreToolUse["PreToolUse Hook<br/>hooks/pretooluse.mjs"]
    Server["MCP Server<br/>src/server.ts"]
    Exec["PolyglotExecutor<br/>src/executor.ts"]
    
    Agent -->|"1. Tool call intercepted"| PreToolUse
    PreToolUse -->|"2. Load policies"| LoadPolicies["readBashPolicies()<br/>readToolDenyPatterns()<br/>src/security.ts"]
    LoadPolicies -->|"3. Evaluate"| EvalHook["evaluateCommandDenyOnly()<br/>evaluateFilePath()"]
    
    EvalHook -->|"deny"| BlockHook["action: deny<br/>reason: matches pattern X"]
    EvalHook -->|"allow"| Server
    
    Server -->|"4. Server-side check"| CheckServer["checkDenyPolicy()<br/>checkFilePathDenyPolicy()"]
    CheckServer -->|"deny"| BlockServer["Error: blocked by security"]
    CheckServer -->|"allow"| Exec
    
    Exec -->|"5. Execute"| Output["stdout/stderr<br/>returned to agent"]
    
    BlockHook -.->|"stops here"| Agent
    BlockServer -.->|"stops here"| Agent
```

**Diagram: Dual-Layer Security Enforcement Pipeline**

Sources: [src/security.ts:137-152](), [src/security.ts:216-220]()

**Layer 1 — Hook-Side (Primary)**: PreToolUse hook fires before the MCP server receives the tool call. It loads policies from `settings.json`, evaluates the command/path, and returns an `action: "deny"` decision if a deny pattern matches.

**Layer 2 — Server-Side (Fallback)**: Even if the hook allows the command through, the server performs its own security check using the same policy files. This provides defense-in-depth and handles platforms where hooks might be bypassed.

### Command Splitting and Chaining

Commands with `&&`, `;`, or `|` are split into individual parts. Each part is checked separately to prevent bypassing deny patterns by prepending innocent commands.

```bash
echo hello && sudo rm -rf /tmp
```

[src/security.ts:166-211]() implements `splitChainedCommands` which respects single/double quotes, backticks, and subshells (`$(...)`) while identifying shell chain operators.

Sources: [src/security.ts:166-211](), [tests/security.test.ts:136-176]()

---

## Policy Configuration

Security policies are stored in `settings.json` using this format:

```json
{
  "permissions": {
    "deny": [
      "Bash(sudo *)",
      "Bash(rm -rf /*)",
      "Read(.env)",
      "Read(**/.env*)"
    ],
    "allow": [
      "Bash(git:*)",
      "Bash(npm:*)"
    ]
  }
}
```

For details, see [Policy Configuration](#8.2).

### Settings File Resolution

Policies are resolved across multiple possible paths depending on the active adapter. The system honors the `CLAUDE_CONFIG_DIR` environment variable to locate these files.

| Priority | Path | Scope |
|----------|------|-------|
| 1 (highest) | `<PROJECT_DIR>/.claude/settings.json` | Project-specific rules |
| 2 | `~/.claude/settings.json` | Global Claude rules |
| 3 | `~/.cursor/settings.json` (or similar) | Adapter-specific global rules |

[src/util/claude-config.ts:74-95]() implements `resolveAdapterGlobalSettingsPaths`, which aggregates settings paths from the detected adapter and the Claude global fallback. [src/util/claude-config.ts:28-37]() handles the `CLAUDE_CONFIG_DIR` resolution logic.

### Pattern Syntax

```mermaid
flowchart LR
    Pattern["Pattern String"]
    Split["parseBashPattern()<br/>src/security.ts"]
    Colon["globToRegex (colon format)"]
    Glob["globToRegex (plain glob)"]
    
    Pattern --> Split
    Split -->|"contains ':'"| Colon
    Split -->|"no ':'"| Glob
    
    Colon --> Example1["git:* matches<br/>'git status', 'git log'"]
    Glob --> Example2["sudo * matches<br/>'sudo rm', 'sudo apt'"]
```

**Diagram: Pattern Matching Logic**

Sources: [src/security.ts:26-31](), [src/security.ts:69-90](), [tests/security.test.ts:29-46]()

**Prefix patterns** (with `:` separator): `tree:*` matches `tree` or `tree -a` but not `treemap` [src/security.ts:76-83]().

**Glob patterns**: `sudo *` matches `sudo apt install` but not `sudoedit` [src/security.ts:85-87]().

**File path patterns**: Support `**` for recursive segment matching [src/security.ts:101-135]().

Sources: [src/security.ts:69-135](), [tests/security.test.ts:74-104]()

---

## Enforcement Points

The system tracks which commands are "structurally bounded" (safe) and which require guidance or blocking.

| Command Type | Example | Action |
|--------------|---------|--------|
| Bounded | `pwd`, `whoami`, `git status` | Allow (No Nudge) |
| Unbounded | `find /`, `cat syslog`, `ls -R` | Nudge (Guidance) |
| Chained | `pwd && cat /etc/shadow` | Nudge/Deny |
| Out-of-Bounds | `ctx_execute_file(path: "/etc/passwd")` | Deny (Boundary) |

### Server-Side Guarding

MCP tool handlers like `ctx_execute_file` call `checkProjectBoundary` to ensure paths are contained within the project root. This guard uses `evaluateProjectContainment` to check if a path is inside the project or explicitly allowed by host rules.

[tests/security/project-boundary-852.test.ts:155-158]() confirms that the `ctx_execute_file` handler in `src/server.ts` correctly invokes this boundary guard.

### Security Policy Evaluation

The `matchesAnyPattern` function is the core of the server-side check, validating incoming tool inputs against the loaded `SecurityPolicy`.

[src/security.ts:141-152]() implements `matchesAnyPattern` used by the server to validate incoming tool inputs.

Sources: [src/security.ts:141-152](), [tests/security/project-boundary-852.test.ts:87-111]()

---

## Child Pages

- [Security Architecture](#8.1) — Explain deny-only firewall, server-side vs hook-side enforcement, fail-open philosophy, project boundary containment, and the environment variable denylist for sandboxed execution.
- [Policy Configuration](#8.2) — Detail settings.json permissions format, deny/allow patterns, MCP tool security checks, and SSRF guard for ctx_fetch_and_index.

---

