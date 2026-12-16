<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · page 6 Agent Hook Scripts · fetched 2026-11-19 -->

# Agent Hook Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/hook_capture.rs](crates/ai-memory-cli/src/commands/hook_capture.rs)
- [crates/ai-memory-cli/src/commands/hook_spool.rs](crates/ai-memory-cli/src/commands/hook_spool.rs)
- [crates/ai-memory-cli/src/commands/openclaw_plugin.rs](crates/ai-memory-cli/src/commands/openclaw_plugin.rs)
- [crates/ai-memory-cli/src/marker.rs](crates/ai-memory-cli/src/marker.rs)
- [hooks/_lib.sh](hooks/_lib.sh)
- [hooks/claude-code/post-tool-use.sh](hooks/claude-code/post-tool-use.sh)
- [hooks/claude-code/pre-compact.sh](hooks/claude-code/pre-compact.sh)
- [hooks/claude-code/pre-tool-use.sh](hooks/claude-code/pre-tool-use.sh)
- [hooks/claude-code/session-end.sh](hooks/claude-code/session-end.sh)
- [hooks/claude-code/session-start.sh](hooks/claude-code/session-start.sh)
- [hooks/claude-code/stop.sh](hooks/claude-code/stop.sh)
- [hooks/claude-code/user-prompt-submit.sh](hooks/claude-code/user-prompt-submit.sh)
- [hooks/lib/ai-memory-hook.ps1](hooks/lib/ai-memory-hook.ps1)
- [tests/hooks/test_lib.sh](tests/hooks/test_lib.sh)

</details>



Agent Hook Scripts provide the primary ingestion mechanism for `ai-memory`. They consist of lightweight, fire-and-forget shell and PowerShell scripts executed by AI agents across supported harnesses at specific lifecycle events. These scripts capture agent states as JSON payloads and forward them to the `ai-memory` server to maintain a persistent project history.

This is a parent page. For detailed per-agent lifecycle events and script variations, see [Hook Script Reference by Agent](#6.1). For details on workspace/project identification and capture policies, see [Marker File (.ai-memory.toml) & Capture Policy](#6.2).

## High-Level Workflow & Architecture

The hook system operates with zero heavy dependencies (utilizing POSIX `sed`, `awk`, and `cat`), ensuring minimal latency overhead during agent interactions.

1.  **Trigger**: An agent reaches a lifecycle milestone (e.g., `session-start`, `pre-tool-use`, `stop`).
2.  **Execution**: The agent executes a corresponding shell script (`.sh`) or PowerShell script (`.ps1`) staged in the user's data directory.
3.  **Discovery**: The script sources `_lib.sh` (or `ai-memory-hook.ps1`) to walk up the directory tree and discover any `.ai-memory.toml` marker file [hooks/_lib.sh:23-58](), [hooks/lib/ai-memory-hook.ps1:74-114]().
4.  **Transmission**: The payload is POSTed to the `/hook` endpoint or spooled locally [crates/ai-memory-cli/src/commands/hook_spool.rs:1-15]().
5.  **Handoff & Briefing**: On session initialization, scripts such as `session-start.sh` may synchronously fetch pending cross-agent handoffs [hooks/claude-code/session-start.sh:32-44]().

### Hook Execution Logic

The following diagram illustrates how hook scripts bridge agent runtimes to server endpoints using shared helper functions.

**Diagram: Hook Execution Logic**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        User["UserWorkspaceCWD"]
        Marker[".ai-memory.toml"]
    end

    subgraph "CodeEntitySpace"
        Agent["AIAgentRuntime"]
        HookScript["hooks/claude-code/post-tool-use.sh"]
        Lib["hooks/_lib.sh"]
        
        Agent -- "Executes" --> HookScript
        HookScript -- "Sources" --> Lib
        Lib -- "ai_memory_find_marker()" --> Marker
        Lib -- "ai_memory_extract_cwd()" --> User
    end

    subgraph "ServerSpace"
        Server["ai-memory-server"]
        HookRoute["/hook Endpoint"]
        
        HookScript -- "ai_memory_post_hook()" --> HookRoute
    end
```
Sources: [hooks/claude-code/post-tool-use.sh:1-27](), [hooks/_lib.sh:23-58](), [hooks/_lib.sh:194-203]()

## The Shared Helper Libraries (`_lib.sh` & `ai-memory-hook.ps1`)

To maintain code reuse and consistent parsing across agent scripts, common logic is abstracted into two helper libraries: POSIX shell `_lib.sh` for Unix-like environments, and `ai-memory-hook.ps1` for PowerShell/Windows environments.

Key capabilities provided by these libraries include:
*   **Marker Discovery**: Locating `.ai-memory.toml` while respecting `$HOME` and checkout boundaries [hooks/_lib.sh:23-58](), [hooks/lib/ai-memory-hook.ps1:74-114]().
*   **Lightweight Parsing**: Extracting TOML keys and flags using regex and string matching without external parsers like `toml-cli` or `jq` [hooks/_lib.sh:70-90](), [hooks/lib/ai-memory-hook.ps1:151-165]().
*   **Payload Normalization**: Extracting `cwd`, workspace roots, or container-specific project references from diverse agent payloads [hooks/_lib.sh:151-163](), [hooks/lib/ai-memory-hook.ps1:1-28]().
*   **Server Routing Detection**: Detecting if a marker file specifies a `server = ...` profile selection [hooks/_lib.sh:128-154](), [hooks/lib/ai-memory-hook.ps1:122-149]().

For detailed per-agent breakdowns and platform-specific POSIX versus PowerShell variants, see [Hook Script Reference by Agent](#6.1).

Sources: [hooks/_lib.sh:1-161](), [hooks/lib/ai-memory-hook.ps1:1-169]()

## Marker File Discovery & Capture Policy

Workspace and project identity are resolved via `.ai-memory.toml` marker files placed anywhere in the parent directory chain. The shared helper walks upward from the current working directory (`cwd`), stopping at `$HOME` or the nearest `.git` repository root to prevent cross-user or cross-project leakage [hooks/_lib.sh:23-45](). The native `ai-memory hook` command uses `find_marker` [crates/ai-memory-cli/src/commands/hook_capture.rs:26-34]() and `marker_capture_policy` [crates/ai-memory-cli/src/commands/hook_capture.rs:35-55]() to resolve the capture policy.

The marker file allows defining custom workspaces, project naming overrides, project strategies, ignore paths, and briefing configurations [crates/ai-memory-cli/src/commands/hook_capture.rs:84-110]().

### Marker File Resolution Walkup

The following diagram illustrates how the marker resolution walkup bridges workspace paths to local configuration files.

**Diagram: Marker File Resolution Walkup**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Root["/home/user/"]
        Client[".ai-memory.toml"]
        Project["project-repo/"]
        Subdir["src/"]
    end

    subgraph "CodeEntitySpace"
        Start["ai_memory_find_marker()"]
        Check1["Check src/.ai-memory.toml"]
        Check2["Check project-repo/.ai-memory.toml"]
        Check3["Check user/.ai-memory.toml"]
        
        Start --> Check1
        Check1 --> Check2
        Check2 --> Check3
        Check3 --> Client
    end
```
Sources: [hooks/_lib.sh:23-58](), [crates/ai-memory-cli/src/marker.rs:1-30]()

For full details on marker schemas, scope resolution rules, allowlist/denylist modes, and ignore paths, see [Marker File (.ai-memory.toml) & Capture Policy](#6.2).

Sources: [crates/ai-memory-cli/src/marker.rs:1-191](), [hooks/_lib.sh:1-136](), [crates/ai-memory-cli/src/commands/hook_capture.rs:26-55]()

## Staging and Installation

Hook scripts are staged into the user's local data directory (`~/.ai-memory/hooks/` or platform equivalents) via the `ai-memory install-hooks` command. This decouples hook execution from the source repository lifecycle. Some agents use generated TypeScript plugins rather than shell hook scripts [crates/ai-memory-cli/src/commands/openclaw_plugin.rs:23-65]().

The `ai-memory hook` command provides a native path for emitting lifecycle events, spooling them locally to disk before draining them to the server [crates/ai-memory-cli/src/commands/hook_spool.rs:1-15](). This local spooling mechanism ensures that agent operations are never blocked by network latency or server unavailability [crates/ai-memory-cli/src/commands/hook_spool.rs:1-11]().

Sources: [crates/ai-memory-cli/src/commands/openclaw_plugin.rs:23-65](), [crates/ai-memory-cli/src/commands/hook_spool.rs:1-22]()

---

