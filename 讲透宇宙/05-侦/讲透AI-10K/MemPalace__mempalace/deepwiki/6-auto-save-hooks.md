<!-- source: DeepWiki mcp.deepwiki.com · repo MemPalace/mempalace · page 6 Auto-Save Hooks · fetched 2026-11-19 -->

# Auto-Save Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/README.md](hooks/README.md)
- [hooks/mempal_precompact_hook.sh](hooks/mempal_precompact_hook.sh)
- [hooks/mempal_save_hook.sh](hooks/mempal_save_hook.sh)
- [mempalace/hooks_cli.py](mempalace/hooks_cli.py)
- [tests/test_hooks_cli.py](tests/test_hooks_cli.py)

</details>



The MemPalace Auto-Save Hook system provides a mechanism for automated memory persistence during active AI sessions. By intercepting session events—such as reaching a message threshold or approaching context limits—the system triggers "checkpoints" where the AI is instructed to summarize and store key topics, decisions, and code snippets into the Palace [mempalace/hooks_cli.py:1-7]().

This system ensures that long-running conversations are incrementally "mined" into permanent storage before they are lost to context window rotation or session termination [mempalace/hooks_cli.py:1-7]().

Sources: [mempalace/hooks_cli.py:1-7](), [hooks/README.md:1-4]()

---

### Hook Architecture & Two-Layer Capture

The hook system operates by reading JSON event data from `stdin` and returning a decision JSON to `stdout`. This follows the hook protocol used by AI harnesses like Claude Code, Codex CLI, and Antigravity [mempalace/hooks_cli.py:4-7](), [hooks/README.md:78-87]().

A key feature of the modern hook system is **Two-Layer Capture**: hooks not only block the AI to request a manual save, but also execute a background `mempalace mine` command to capture raw tool output (bash results, search findings, build errors) directly from the JSONL transcript [hooks/README.md:24-33]().

Diagram: Session Event Interception Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Message / Turn"] --> Assistant["AI Response"]
        Assistant --> StopEvent["Session Stop Event"]
    end

    subgraph "Code Entity Space"
        StopEvent --> RunHook["hooks_cli.py: hook_stop()"]
        RunHook --> Count["hooks_cli.py: _count_human_messages()"]
        Count --> Threshold{"SAVE_INTERVAL (15) Met?"}
        Threshold -- "Yes" --> Ingest["hooks_cli.py: _maybe_auto_ingest()"]
        Threshold -- "No" --> Pass["Pass-through {}"]
        Ingest --> Block["Return STOP_BLOCK_REASON"]
    end

    Block --> AI["AI Receives Checkpoint Instruction"]
    AI --> Tools["Execute MCP Save Tools"]
```
Sources: [mempalace/hooks_cli.py:43-43](), [mempalace/hooks_cli.py:113-165](), [hooks/README.md:26-33]()

---

### Core Hook Types

MemPalace implements primary hooks to manage memory lifecycle during a session:
- **Stop Hook**: Fires periodically (every 15 human messages by default) to perform incremental persistence of session state [mempalace/hooks_cli.py:43-45](), [hooks/README.md:26-29]().
- **PreCompact Hook**: Fires right before context window compaction to force an emergency save of all current context before history is truncated [hooks/README.md:26-31]().
- **SessionEnd Hook**: Fires on clean session exit, backgrounding a final transcript mine so short sessions are not lost without delaying teardown [hooks/README.md:26-31]().

Sources: [mempalace/hooks_cli.py:43-45](), [hooks/README.md:26-31]()

---

### State Management and Loop Prevention

To prevent infinite loops (where the save action itself triggers another save) and manage concurrent writes, the hook system maintains robust state tracking in `STATE_DIR` (`~/.mempalace/hook_state/`) [mempalace/hooks_cli.py:44]().

Diagram: Hook State and Loop Prevention Architecture
```mermaid
graph LR
    subgraph "State Management"
        StateDir["hooks_cli.py: STATE_DIR"] --> PidGuard["hooks_cli.py: _claim_mine_slot()"]
        StateDir --> LastSave["{session_id}_last_save"]
    end

    subgraph "Loop Prevention"
        HarnessInput["Harness JSON Input"] --> ActiveFlag{"stop_hook_active == true?"}
        ActiveFlag -- "Yes" --> ReturnPass["Return Pass-through {}"]
        ActiveFlag -- "No" --> CheckInterval["Evaluate Message Count"]
    end
```
Sources: [mempalace/hooks_cli.py:44-47](), [tests/test_hooks_cli.py:17-40]()

---

### Implementations

The auto-save hook system is implemented across shell scripts and Python modules:

- **Shell Hook Scripts**: For details on the bash hook scripts in `hooks/`, `.claude-plugin/hooks/`, `.codex-plugin/hooks/`, Antigravity and Cursor variants, transcript message counting, and `mempal_hook_run.sh` dispatch, see [Shell Hook Scripts](#6.1).
- **Python Hook CLI (`hooks_cli.py`)**: For details on the Python handlers (`session-start`, `stop`, `precompact`, `session-end`), `hook_state/` management, detached process spawning (`_detached_popen_kwargs`), PID mine slots, and write routing, see [Python Hook CLI (hooks_cli.py)](#6.2).

Sources: [mempalace/hooks_cli.py:1-67](), [hooks/README.md:1-166]()

---

