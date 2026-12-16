<!-- source: DeepWiki mcp.deepwiki.com · repo DietrichGebert/ponytail · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.es.md](README.es.md)
- [README.md](README.md)
- [docs/agent-portability.md](docs/agent-portability.md)
- [hooks/ponytail-activate.js](hooks/ponytail-activate.js)
- [hooks/ponytail-runtime.js](hooks/ponytail-runtime.js)
- [tests/hooks.test.js](tests/hooks.test.js)

</details>



This page provides definitions for Ponytail-specific terminology, implementation concepts, and the decision-making framework used by the agent. It serves as a reference for engineers onboarding to the codebase to understand how natural language instructions map to system behavior.

## Core Concepts

### The Ladder
The core decision-making hierarchy that the agent must follow before writing any code. It is designed to force the agent toward the most minimal solution by exhausting simpler alternatives first [README.md:106-115]().

| Rung | Logic | Code Entity / Instruction |
| :--- | :--- | :--- |
| **1. YAGNI** | Does this need to exist? | `skip it` [README.md:111]() |
| **2. Reuse** | Already in this codebase? | `reuse it, don't rewrite` [README.md:112]() |
| **3. Stdlib** | Standard library does it? | `Use it` [README.md:113]() |
| **4. Native** | Native platform feature? | `CSS over JS`, `<input type="date">` [README.md:68-71]() |
| **5. Deps** | Already-installed dependency? | `use it` [README.md:115]() |

Sources: [README.md]()

### Intensity Levels
Ponytail supports three distinct operational modes that determine how aggressively it applies The Ladder [README.md:106-115]().

*   **Lite**: Build what is asked but suggest the lazier alternative in a one-line comment [hooks/ponytail-config.js]().
*   **Full**: The default mode. The Ladder is strictly enforced with the shortest possible diff and explanation [hooks/ponytail-activate.js:28-29]().
*   **Ultra**: Extremist YAGNI. The agent is encouraged to delete code before adding it and challenge requirements [tests/hooks.test.js:58]().

Sources: [hooks/ponytail-activate.js](), [hooks/ponytail-config.js](), [tests/hooks.test.js]()

### Ponytail Comment (`ponytail:`)
A mandatory source code comment used to mark deliberate simplifications. This signals to human reviewers that a shortcut was taken by design rather than ignorance [README.md:69]().

Sources: [README.md]()

---

## Technical Architecture & Code Entities

### Natural Language to Code Mapping
The following diagram bridges user-facing commands and natural language triggers to the underlying Node.js modules and runtime helpers.

**Diagram: Interface to Implementation Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User_Input"]
        Triggers[""@ponytail lite|full|ultra""]
    end

    subgraph "CodeEntitySpace"
        Config["hooks/ponytail-config.js"]
        Instr["hooks/ponytail-instructions.js"]
    end

    subgraph "HostAdapters"
        ClaudeHook["hooks/ponytail-activate.js"]
        Runtime["hooks/ponytail-runtime.js"]
    end

    User --> Triggers
    Triggers --> ClaudeHook
    ClaudeHook --> Config
    ClaudeHook --> Runtime
    ClaudeHook --> Instr
    Runtime --> Config
```
Sources: [hooks/ponytail-activate.js](), [hooks/ponytail-config.js](), [hooks/ponytail-runtime.js](), [hooks/ponytail-instructions.js]()

### State & Lifecycle Entities

*   **`.ponytail-active`**: A flag file (`STATE_FILE`) written to the config directory that persists the current mode across turns [hooks/ponytail-runtime.js:6-7]().
*   **`ponytail-activate.js`**: The `SessionStart` hook where Ponytail initializes the state file and returns the system message for the session [hooks/ponytail-activate.js:5-8]().
*   **`ponytail-runtime.js`**: Provides core state management functions like `readMode()`, `setMode()`, and `writeHookOutput()` to abstract differences between Claude Code, Codex, Copilot, and Cursor [hooks/ponytail-runtime.js:41-131]().
*   **`ponytail-config.js`**: Shared configuration resolver that handles environment variables and defaults [tests/hooks.test.js:14-19]().

Sources: [hooks/ponytail-activate.js](), [hooks/ponytail-runtime.js](), [hooks/ponytail-config.js](), [tests/hooks.test.js]()

**Diagram: Data Flow for Mode Resolution**
```mermaid
sequenceDiagram
    participant Host as "ClaudeCode / Codex"
    participant Hook as "ponytail-activate.js"
    participant Runtime as "ponytail-runtime.js"
    participant FS as "File System (.ponytail-active)"

    Host->>Hook: "Trigger SessionStart"
    Hook->>Runtime: "getDefaultMode()"
    Runtime->>FS: "Write state file"
    FS-->>Runtime: "Mode persisted"
    Runtime-->>Hook: "Return active mode"
    Hook->>Host: "writeHookOutput()"
```
Sources: [hooks/ponytail-activate.js](), [hooks/ponytail-runtime.js]()

---

## Metric & Benchmark Terms

### LOC / Tokens / Cost
The primary metrics for Ponytail's success. It refers to the lines of code generated, input/output tokens used, and the resulting API cost compared to a baseline. Ponytail aims for ~54% less code on average [README.md:33-34]().

Sources: [README.md]()

### Rule Invariants
Hardcoded substrings used in validation scripts to ensure that rule files carry the correct load-bearing instructions across agent adapters [docs/agent-portability.md:35-40]().

Sources: [docs/agent-portability.md](), [hooks/ponytail-activate.js]()