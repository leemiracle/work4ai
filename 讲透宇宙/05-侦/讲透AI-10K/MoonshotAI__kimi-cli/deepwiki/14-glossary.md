<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 14 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/en/release-notes/changelog.md](docs/en/release-notes/changelog.md)
- [docs/zh/release-notes/changelog.md](docs/zh/release-notes/changelog.md)
- [src/kimi_cli/__init__.py](src/kimi_cli/__init__.py)
- [src/kimi_cli/app.py](src/kimi_cli/app.py)
- [src/kimi_cli/soul/__init__.py](src/kimi_cli/soul/__init__.py)
- [src/kimi_cli/soul/agent.py](src/kimi_cli/soul/agent.py)
- [src/kimi_cli/soul/kimisoul.py](src/kimi_cli/soul/kimisoul.py)
- [src/kimi_cli/ui/__init__.py](src/kimi_cli/ui/__init__.py)
- [src/kimi_cli/ui/acp/__init__.py](src/kimi_cli/ui/acp/__init__.py)
- [src/kimi_cli/ui/print/__init__.py](src/kimi_cli/ui/print/__init__.py)
- [src/kimi_cli/ui/shell/__init__.py](src/kimi_cli/ui/shell/__init__.py)
- [src/kimi_cli/ui/shell/replay.py](src/kimi_cli/ui/shell/replay.py)
- [src/kimi_cli/wire/__init__.py](src/kimi_cli/wire/__init__.py)
- [tests/conftest.py](tests/conftest.py)

</details>



This page defines codebase-specific terms, jargon, and abbreviations used throughout the Kimi Code CLI project. It serves as a technical reference for onboarding engineers to map system concepts to their respective code implementations.

---

## Core Concepts

### Soul
The **Soul** (`KimiSoul`) is the central orchestrator of the agent's cognition and execution loop. It manages the transition between turns, handles tool execution results, and maintains the interaction state (like Plan Mode or steer queues). It acts as the bridge between the high-level `Agent` definition and the low-level `Runtime`.
*   **Implementation:** `KimiSoul` class [src/kimi_cli/soul/kimisoul.py:29-30]()
*   **Key Function:** `_agent_loop` (and `_step`) which drives the LLM interaction cycle, including retry logic for API errors. The `classify_api_error` function categorizes different types of API errors (rate limits, auth, context overflow) for retry handling [src/kimi_cli/soul/kimisoul.py:114-153]().

Sources: [src/kimi_cli/soul/kimisoul.py:29-153]()

### Wire
**Wire** refers to the `WireMessage` protocol used for asynchronous communication between the Agent (Soul) and various User Interfaces (Shell, Web, ACP). It uses a JSON-based event stream to transmit status updates, tool calls, and user inputs.
*   **Implementation:** `WireMessage` base class and its subclasses [src/kimi_cli/wire/types.py:64-65]()
*   **Events:** Includes `TurnBegin`, `StepBegin`, `StepRetry` (carrying attempt count and wait time), `ToolCall`, `StatusUpdate`, `SteerInput`, and `CompactionBegin` [src/kimi_cli/wire/types.py:86-101](), [CHANGELOG.md:63-63]().

Sources: [src/kimi_cli/wire/types.py:64-101](), [CHANGELOG.md:63-63]()

### Runtime
The **Runtime** is a composition of all dependencies required by an agent to function. It includes the configuration, LLM provider, session state, approval manager, and environment skills. Subagents often receive a specialized Runtime cloned from the parent.
*   **Implementation:** `Runtime` dataclass [src/kimi_cli/soul/agent.py:171-175]()
*   **Composition:** Includes `LaborMarket`, `NotificationManager`, `BackgroundTaskManager`, `OAuthManager`, and `DenwaRenji` [src/kimi_cli/soul/agent.py:171-175](). (See `KimiCLI.create` for initialization [src/kimi_cli/app.py:122-146]()).

Sources: [src/kimi_cli/soul/agent.py:171-175](), [src/kimi_cli/app.py:122-146]()

### Toolset
A collection of tools that the agent can invoke. The `KimiToolset` handles tool registration, lookup, and execution gating. It implements cross-step deduplication to prevent the model from repeating identical failed tool calls.
*   **Implementation:** `KimiToolset` class [tests/conftest.py:214-215]()
*   **Deduplication:** Uses previous call history to detect repeats and inject system reminders [src/kimi_cli/soul/kimisoul.py:78-78]().

Sources: [tests/conftest.py:214-215](), [src/kimi_cli/soul/kimisoul.py:78-78]()

---

## Interaction & Modes

### Plan Mode
A specialized state where the agent is restricted to read-only tools to research a task and write intended steps to a `.plan` file. Plan-mode workflow prompts are restricted to the root agent.
*   **Implementation:** `PlanModeInjectionProvider` [src/kimi_cli/soul/kimisoul.py:77-77]()
*   **Logic:** Persisted in session state; subagents share this state for persistence but typically exclude the workflow tools [CHANGELOG.md:64-64]().

Sources: [src/kimi_cli/soul/kimisoul.py:77-77](), [CHANGELOG.md:64-64]()

### YOLO Mode
Short for "You Only Live Once." A mode (`--yolo` or `/yolo`) that bypasses permission approvals for tool executions while the user is still at the terminal.
*   **Reference:** The `--yolo` CLI flag and `/yolo` slash command [CHANGELOG.md:74-74]()
*   **Behavior:** Bypasses approvals but does not imply the user is absent; `AskUserQuestion` remains functional [CHANGELOG.md:73-73]()

Sources: [CHANGELOG.md:73-74]()

### AFK Mode
"Away From Keyboard" mode. When active, `AskUserQuestion` is auto-dismissed and approvals are handled automatically. It is the default behavior for `--print` mode.
*   **Implementation:** `AfkModeInjectionProvider` [src/kimi_cli/soul/kimisoul.py:76-76]()
*   **Behavior:** Status bar shows `afk` independently of `yolo` [CHANGELOG.md:74-74]()

Sources: [src/kimi_cli/soul/kimisoul.py:76-76](), [CHANGELOG.md:74-74]()

### Steer
A **Steer** is a follow-up user message injected into the agent's context *while a turn is still running*, allowing real-time guidance.
*   **Implementation:** `SteerInput` wire event and `_steer_queue` in `KimiSoul` [src/kimi_cli/wire/types.py:93-93](), [src/kimi_cli/soul/kimisoul.py:93-93]().

Sources: [src/kimi_cli/wire/types.py:93-93](), [src/kimi_cli/soul/kimisoul.py:93-93]()

### ACP (Agent Client Protocol)
A standardized protocol for IDE integrations (e.g., Zed, JetBrains). It supports replaying session history on load.
*   **Reference:** `kimi acp` command and history replay [CHANGELOG.md:34-34]().
*   **Implementation:** `ACPServerSingleSession` class [src/kimi_cli/ui/acp/__init__.py:18-89]()

Sources: [CHANGELOG.md:34-34](), [src/kimi_cli/ui/acp/__init__.py:18-89]()

### Ralph Mode
A mode where the agent performs extra iterations after the first turn in response to a user message, configured via `max_ralph_iterations`.
*   **Configuration:** `max_ralph_iterations` parameter in `KimiCLI.create` [src/kimi_cli/app.py:143-143]().

Sources: [src/kimi_cli/app.py:143-143]()

### BTW / Background Watcher
The `_BackgroundCompletionWatcher` monitors background task completions and can auto-trigger the agent when notifications are pending.
*   **Reference:** `_BackgroundCompletionWatcher` class [src/kimi_cli/ui/shell/__init__.py:84-172]()

Sources: [src/kimi_cli/ui/shell/__init__.py:84-172]()

### Think tool
Used for internal reasoning. Models with `thinking` capability can emit reasoning blocks. The system supports "Preserved Thinking" where reasoning content is passed back to the API in subsequent turns.
*   **Implementation:** `Think` tool [tests/conftest.py:46-46]()
*   **Capability:** `ModelCapability` includes `thinking` [src/kimi_cli/soul/kimisoul.py:38-38]().

Sources: [tests/conftest.py:46-46](), [src/kimi_cli/soul/kimisoul.py:38-38]()

### Agent tool
The unified tool for task delegation and managing subagents, replacing legacy tools. Supports running subagents in the background.
*   **Reference:** `Agent` class [tests/conftest.py:32-32]()

Sources: [tests/conftest.py:32-32]()

### Flow Skill
A skill defining a sequence of actions, often represented by diagrams. Identified by the `flow:` prefix.
*   **Implementation:** `Flow`, `FlowNode`, and `FlowEdge` classes [src/kimi_cli/skill/flow/__init__.py:1-1]()
*   **Prefix:** `FLOW_COMMAND_PREFIX` [src/kimi_cli/soul/kimisoul.py:110-110]().

Sources: [src/kimi_cli/skill/flow/__init__.py:1-1](), [src/kimi_cli/soul/kimisoul.py:110-110]()

---

## Technical Infrastructure

### Kosong
The underlying LLM abstraction framework providing the `ChatProvider` protocol. It handles provider-specific logic and normalization of tool schemas.
*   **Reference:** `kosong` package [src/kimi_cli/soul/kimisoul.py:11-13]()
*   **Integration:** Used by `KimiSoul` for LLM generations [src/kimi_cli/soul/kimisoul.py:11-13]().

Sources: [src/kimi_cli/soul/kimisoul.py:11-13]()

### KaosPath
A platform-aware path utility from `pykaos` that handles POSIX paths on Windows (Git Bash compatibility).
*   **Reference:** `KaosPath` usage in `app.py` [src/kimi_cli/app.py:14-14]()
*   **Git Bash:** Shell tool on Windows uses `bash.exe` for POSIX semantics [CHANGELOG.md:59-59]().

Sources: [src/kimi_cli/app.py:14-14](), [CHANGELOG.md:59-59]()

### Compaction
The process of pruning history to fit within context limits. Triggered automatically based on context usage ratios.
*   **Implementation:** `SimpleCompaction` and `CompactionResult` [src/kimi_cli/soul/compaction.py:1-120]()
*   **Logic:** `should_auto_compact` determines if pruning is needed based on `reserved_context_size` and `compaction_trigger_ratio` [src/kimi_cli/soul/compaction.py:60-76]().

Sources: [src/kimi_cli/soul/compaction.py:1-120]()

### D-Mail / DenwaRenji
**D-Mail** refers to the `SendDMail` tool for agent-to-user messaging. **DenwaRenji** is the runtime component managing these messages and context checkpoints.
*   **D-Mail Tool:** `SendDMail_NAME` [src/kimi_cli/soul/kimisoul.py:81-81]()
*   **DenwaRenji:** Referenced in `Runtime` [src/kimi_cli/soul/agent.py:171-175]()

Sources: [src/kimi_cli/soul/kimisoul.py:81-81](), [src/kimi_cli/soul/agent.py:171-175]()

### KLIP
**Kimi CLI Improvement Proposal**. Design documents capturing architectural decisions, such as KLIP-12 (Wire initialize).

Sources: [CHANGELOG.md:1-1314]()

### Hook
A mechanism to execute shell commands at lifecycle events (e.g., `PreToolUse`, `PostToolUse`).
*   **Implementation:** `HookEngine` [src/kimi_cli/soul/kimisoul.py:34-34]()

Sources: [src/kimi_cli/soul/kimisoul.py:34-34]()

### Plugin
Extensibility mechanism for custom tools via `plugin.json` manifests. Supports installation from local paths, ZIP URLs, or Git.
*   **Installation:** `kimi plugin install` logic [CHANGELOG.md:68-68]().

Sources: [CHANGELOG.md:68-68]()

---

## Architecture Diagrams

### From Natural Language to Code Entities: The Soul Loop
This diagram illustrates the flow of a user request through the core system components.

```mermaid
graph TD
    User["UserInput"] --> Shell["CustomPromptSession"]
    Shell --> Wire["WireMessage"]
    Wire --> Soul["KimiSoul._agent_loop"]
    Soul --> Context["Context.history"]
    Context --> LLM["ChatProvider.generate"]
    LLM --> ToolCall["ToolCall"]
    ToolCall --> Toolset["KimiToolset"]
    Toolset --> Exec["ReadFile"]
```
Sources: [src/kimi_cli/soul/kimisoul.py:29-80](), [src/kimi_cli/wire/types.py:64-101](), [src/kimi_cli/ui/shell/prompt.py:38-38]()

### Component Relationship: Runtime & Dependencies
This diagram maps system concepts to their respective code definitions within the `Runtime`.

```mermaid
graph BT
    subgraph Runtime
        Config["Config"]
        LLM_Entity["LLM"]
        Session_Entity["Session"]
        LaborMarket_Entity["LaborMarket"]
        Notifications_Entity["NotificationManager"]
        OAuth_Entity["OAuthManager"]
        DenwaRenji_Entity["DenwaRenji"]
        Skills_Entity["Skills"]
    end

    subgraph External
        TOML["config.toml"] -.-> Config
        State["state.json"] -.-> Session_Entity
        History["context.jsonl"] -.-> Session_Entity
    end

    KimiSoul_Entity["KimiSoul"] --> Runtime
```
Sources: [src/kimi_cli/soul/agent.py:171-175](), [src/kimi_cli/app.py:122-146](), [src/kimi_cli/soul/kimisoul.py:29-60]()

---

## Glossary Table

| Term | Code Symbol / Pointer | Description |
| :--- | :--- | :--- |
| **LaborMarket** | `LaborMarket` | Manages subagent instances and task delegation [tests/conftest.py:140-142](). |
| **kosong** | `import kosong` | The LLM provider abstraction library [src/kimi_cli/soul/kimisoul.py:11-13](). |
| **Steer** | `SteerInput` | An asynchronous user interruption during an active turn [src/kimi_cli/wire/types.py:93-93](). |
| **Compaction** | `SimpleCompaction` | Algorithm to prune context history when nearing limits [src/kimi_cli/soul/compaction.py:1-120](). |
| **Plan Mode** | `PlanModeInjectionProvider` | A restricted state for research and planning [src/kimi_cli/soul/kimisoul.py:77-77](). |
| **Wire** | `WireMessage` | The internal event-bus protocol for UI/Agent communication [src/kimi_cli/wire/types.py:64-64](). |
| **Skills** | `Skill` | Custom capabilities loaded from project or user directories [src/kimi_cli/soul/agent.py:24-30](). |
| **Hook** | `HookEngine` | Executes custom logic on lifecycle events like tool use [src/kimi_cli/soul/kimisoul.py:34-34](). |
| **Plugin** | `kimi plugin` | Extensibility mechanism for adding custom tools [CHANGELOG.md:68-68](). |
| **DenwaRenji** | `DenwaRenji` | Manages D-Mail messages and context checkpointing [tests/conftest.py:113-115](). |
| **KaosPath** | `KaosPath` | Platform-aware path utility for cross-platform operations [src/kimi_cli/app.py:14-14](). |
| **YOLO** | `--yolo` | A mode that bypasses permission approvals [CHANGELOG.md:74-74](). |
| **AFK Mode** | `--afk` | "Away From Keyboard" mode for unattended execution [CHANGELOG.md:74-74](). |
| **Think tool** | `Think` | Internal reasoning mechanism for LLMs [tests/conftest.py:46-46](). |
| **Agent tool** | `Agent` tool | Unified tool for task delegation and subagents [tests/conftest.py:32-32](). |
| **Flow Skill** | `flow:` prefix | A skill type defining sequences of actions or choices [src/kimi_cli/skill/flow/__init__.py:1-1](). |
| **Ralph Mode** | `max_ralph_iterations` | Configurable extra iterations after the first turn [src/kimi_cli/app.py:143-143](). |

Sources: [src/kimi_cli/soul/kimisoul.py:11-153](), [src/kimi_cli/wire/types.py:64-101](), [CHANGELOG.md:68-74](), [src/kimi_cli/soul/agent.py:24-175](), [src/kimi_cli/app.py:14-14](), [src/kimi_cli/soul/compaction.py:1-120](), [tests/conftest.py:32-142](), [src/kimi_cli/skill/flow/__init__.py:1-1]()