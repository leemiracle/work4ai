<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/LifeOS · page 4 Hook System — Event-Driven Automation · fetched 2026-11-19 -->

# Hook System — Event-Driven Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LifeOS/Tools/InstallHooks.ts](LifeOS/Tools/InstallHooks.ts)

</details>



The LifeOS Hook System serves as the event-driven backbone of the platform, enabling automated behaviors to trigger at specific points in the AI engine's execution lifecycle. As defined in the LifeOS Thesis, hooks transform a standard chatbot into an operating system by automating the loop: capturing current state, enforcing doctrine, and firing the next move without explicit user prompts [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:10-12]().

For detailed breakdowns of specific hooks and the security pipeline, see the child pages:
- [Hook Lifecycle & Key Hooks](#4.1)
- [Security Pipeline — Inspector Architecture](#4.2)

---

## Core Architecture

The hook system is an infrastructure built on the AI engine's native hook support (Claude Code). Hooks are executable scripts (primarily TypeScript via `bun`) located in `~/.claude/hooks/` [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:18-28]().

### Configuration & Registration
Hook registration is managed through a multi-tier configuration strategy:
*   **Source Files**: `settings.system.json` (core defaults) and `LIFEOS/USER/CONFIG/settings.user.json` (user overrides).
*   **Generation**: The settings merge tool combines these into the final `~/.claude/settings.json` [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:19-20]().
*   **Override Logic**: For event arrays (e.g., `UserPromptSubmit`), the user-defined array completely replaces the system array in the generated file [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:19-20]().
*   **Installation**: The `InstallHooks.ts` script merges `install/hooks/hooks.json` from a skill into the harness `settings.json`, ensuring idempotent registration by normalized command, backing up settings, and copying hook scripts to the `configRoot/hooks` directory [LifeOS/Tools/InstallHooks.ts:3-7](). It also handles rewriting hook roots and validating that wired hook scripts exist on disk [LifeOS/Tools/InstallHooks.ts:55-72](), [LifeOS/Tools/InstallHooks.ts:98-102]().

### Synchronous vs. Asynchronous Hooks
Hooks are categorized by their execution impact:

| Hook Type | Execution Mode | Impact | Use Case |
| :--- | :--- | :--- | :--- |
| **Blocking (Sync)** | Sequential | Pauses execution until the hook returns. Can modify data or abort the process. | Security validations (e.g., `Safety.hook.ts`), context loading [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:39-39](). |
| **Non-Blocking (Async)** | Parallel | Runs in the background using `"async": true` in `settings.json`. | Logging, settings regeneration, freshness caching [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:65-66](). |

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:18-41](), [LifeOS/Tools/InstallHooks.ts:3-7](), [LifeOS/Tools/InstallHooks.ts:55-72]()

---

## Hook Architecture: Natural Language to Code Entity

The following diagram bridges how user interaction and settings generation trigger specific code entities within the Hook System.

### Event Trigger Flow
"From Prompt to Hook Execution"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt[""Check my work progress""]
    end

    subgraph "CodeEntitySpace"
        subgraph "ConfigurationLayer"
            Settings[""settings.json""]
            InstallHooks[""InstallHooks.ts""]
        end

        subgraph "ExecutionLayer"
            StartHook[""SessionStart""]
            PromptHook[""UserPromptSubmit""]
            ToolHook[""PreToolUse""]
            Safety[""Safety.hook.ts""]
            Context[""LoadContext.hook.ts""]
        end
    end

    UserPrompt --> PromptHook
    InstallHooks -- "Merges hooks into" --> Settings
    Settings -- "Defines" --> StartHook
    Settings -- "Defines" --> ToolHook
    StartHook -- "Invokes" --> Context
    ToolHook -- "Invokes" --> Safety
```
Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:18-41](), [LifeOS/Tools/InstallHooks.ts:3-7]()

---

## Hook Inventory & Consolidation

The system manages numerous hook files on disk, with a core set registered directly in `settings.json` [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:22-22](). Many specialized hooks are consolidated into dispatcher modules to reduce execution overhead:

*   **`PreToolGuard`**: Dispatches to `SystemFileGuard`, `CommunicationSkillGuard`, and `EgressClassGuard` [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:22-22]().
*   **`StopGates`**: Consolidates `FormatGate`, `VerificationGate`, `ISACloseGate`, `ISAFoldGate`, `ISAGate`, and `WritingGate` [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:22-22]().
*   **`MemoryTurnStart`**: Manages `LoadMemory` and `MemoryDeltaSurface` [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:22-22]().
*   **`PostToolObserver`**: Handles `SystemChangeSurface` and observation tasks [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:22-22]().

The `InstallHooks.ts` script handles the retirement of hooks by pruning entries from `settings.json` based on `RETIREMENTS.json` [LifeOS/Tools/InstallHooks.ts:133-138](), and guards against unparseable existing settings files to prevent configuration data loss [LifeOS/Tools/InstallHooks.ts:115-129]().

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:22-23](), [LifeOS/Tools/InstallHooks.ts:115-138]()

---

## System Integration

This diagram illustrates how natural language intents and setup processes bridge to runtime hook handlers and daemons.

### System Integration Map
"Hook System Runtime Interactions"

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        SetupIntent[""Run setup and install hooks""]
    end

    subgraph "CodeEntitySpace"
        subgraph "PulseAndTools"
            Pulse[""Pulse (Port 31337)""]
            InstallHooks[""InstallHooks.ts""]
        end

        subgraph "HookEvents"
            S_Start[""SessionStart""]
            U_Prompt[""UserPromptSubmit""]
            P_Tool[""PreToolUse""]
        end

        subgraph "SystemEffects"
            Context[""LoadContext.hook.ts""]
            Security[""Safety.hook.ts""]
        end
    end

    SetupIntent --> InstallHooks
    InstallHooks -- "Registers & Copies" --> S_Start
    S_Start -- "Injects" --> Context
    U_Prompt -- "Triggers" --> Security
    Pulse -- "Hosts Routes" --> Security
```
Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:22-39](), [LifeOS/Tools/InstallHooks.ts:3-7]()

---

## Related Child Pages

- **[Hook Lifecycle & Key Hooks](#4.1)**: Detailed documentation of hooks across the session lifecycle (`SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `Stop`, `SessionEnd`) [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:45-85]().
- **[Security Pipeline — Inspector Architecture](#4.2)**: Comprehensive overview of the constitutional security layer, denylist, safety-classifier hooks, and the Bunker infrastructure scanner [LifeOS/install/LIFEOS/DOCUMENTATION/Hooks/HookSystem.md:34-34]().

---

