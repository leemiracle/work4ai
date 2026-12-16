# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.es.md](README.es.md)
- [README.md](README.md)
- [package.json](package.json)

</details>



Ponytail is a minimalist "lazy senior developer" ruleset for AI agents designed to combat over-engineering and code bloat. It enforces a philosophy of doing the absolute minimum required to solve a problem correctly, prioritizing existing solutions (standard libraries, native platform features) over custom implementations or new dependencies.

By applying these constraints, Ponytail typically results in significantly smaller codebases that are faster to develop and cheaper to run. Recent agentic benchmarks show a **54% reduction in lines of code (LOC)** and a **20% reduction in cost** compared to agents without the skill [README.md:33-35]().

### Core Logic: The Ladder
Before writing code, the agent is instructed to stop at the first rung of "The Ladder" that satisfies the requirement:
1.  **YAGNI**: Does this need to exist? (Skip it if no).
2.  **Reuse**: Already in this codebase? (Reuse, don't rewrite).
3.  **Standard Library**: Does the language's stdlib do it?
4.  **Native Platform**: Does the browser or OS have a built-in feature?
5.  **Installed Dependency**: Use a tool already in the project.
6.  **One Line**: Can it be a single line of logic?
7.  **Minimum Viable**: Only then, write the absolute minimum code that works.

Sources: [README.md:107-115](), [README.es.md:99-105]()

---

## The Ponytail Philosophy
The project is built on the belief that "the best code is the code never written." This philosophy is not about negligence; hard boundaries are maintained for security, data-loss prevention, input validation at trust boundaries, and accessibility.

For a deep dive into the decision hierarchy, the `ponytail:` comment convention, and the three intensity levels (**lite**, **full**, **ultra**), see **[The Ponytail Philosophy](#1.1)**.

Sources: [README.md:104-104](), [package.json:1-47]()

---

## System Architecture & Portability
Ponytail is distributed as a portable ruleset. It functions as a native plugin for advanced agents like Claude Code, Codex, and OpenCode, while providing static rule files for IDE-based agents.

### Code-to-Agent Mapping
The following diagram bridges the conceptual "Natural Language Space" to specific code entities in the codebase.

**Diagram: Adapter and Command Mapping**
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["\"'Use Ponytail in Claude Code'\""]
        B["\"'Use Ponytail in OpenCode'\""]
        C["\"'Check for over-engineering'\""]
        D["\"'Help with commands'\""]
        M["\"'Use Ponytail in Grok'\""]
    end

    subgraph CodeEntitySpace
        A --> E[".claude-plugin/plugin.json"]
        A --> F["hooks/ponytail-activate.js"]
        B --> G[".opencode/plugins/ponytail.mjs"]
        C --> H["skills/ponytail-review/SKILL.md"]
        D --> I["skills/ponytail-help/SKILL.md"]
        M --> N["plugin.json"]
        
        E -.-> J["commands/ponytail.toml"]
        F -.-> K["hooks/ponytail-runtime.js"]
        H -.-> L["/ponytail-review"]
        N -.-> O["skills/ponytail/SKILL.md"]
    end
```
Sources: [README.md:1-115](), [package.json:1-47]()

### Distribution Model
Ponytail uses a hub-and-spoke model where `AGENTS.md` acts as a compact, always-on instruction set. Host-specific adapters point to shared logic in `skills/` and `hooks/` to ensure portable behavior across supported agents [README.md:22-22]().

| Host | Primary Integration Files |
| :--- | :--- |
| **Claude Code** | `.claude-plugin/`, `commands/*.toml`, `hooks/` [package.json:24-36]() |
| **OpenCode** | `.opencode/plugins/ponytail.mjs`, `.opencode/command/` [package.json:24-36]() |
| **Pi Agent** | `pi-extension/`, `skills/` [package.json:24-36]() |
| **Grok** | `plugin.json`, `skills/ponytail/SKILL.md` [package.json:24-36]() |

Sources: [package.json:24-36]()

For details on how adapters are kept thin and how to install them, see **[Agent Portability & Supported Hosts](#1.2)**.

---

## Repository Organization
The repository is structured to separate core logic (skills) from the platform-specific glue code.

**Diagram: Repository Structure**
```mermaid
graph LR
    subgraph CoreRules
        S1["skills/ponytail/"] --> SK1["SKILL.md"]
        S2["skills/ponytail-review/"] --> SK2["SKILL.md"]
        Afile["AGENTS.md"] --> AG["CompactRule"]
    end

    subgraph PlatformAdapters
        H["hooks/"] --> RT["ponytail-runtime.js"]
        C["commands/"] --> TOML["ponytail.toml"]
        PI["pi-extension/"] --> EXT["extension.js"]
        OP[".opencode/"] --> PM["ponytail.mjs"]
    end

    subgraph ValidationAndAssets
        B["benchmarks/"] --> AGENTIC["agentic/"]
        T["tests/"] --> HT["hooks.test.js"]
        AS["assets/"] --> LOGO["logo.png"]
    end
```
Sources: [package.json:24-36]()

---

## Quick Start
To activate Ponytail in a supported environment:

*   **Claude Code**: `/plugin marketplace add DietrichGebert/ponytail` then `/plugin install ponytail@ponytail` [README.md:1-115]().
*   **OpenCode**: Add `{ "plugin": ["@dietrichgebert/ponytail"] }` to your `opencode.json` [package.json:1-47]().
*   **Pi Agent**: `pi install git:github.com/DietrichGebert/ponytail` [package.json:1-47]().

For more detailed command references and skill triggers, see **[Skills & Commands](2.-Skills-&-Commands)**.

Sources: [README.md:1-35](), [package.json:1-47]()

---

# Page: The Ponytail Philosophy

# The Ponytail Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.es.md](README.es.md)
- [README.md](README.md)
- [skills/ponytail/SKILL.md](skills/ponytail/SKILL.md)

</details>



This page provides a deep technical explanation of the core minimalism principles that define the Ponytail agent personality [skills/ponytail/SKILL.md:2-15](). It covers the decision-making hierarchy, the specific comment conventions used to signal intent, the intensity levels that govern agent behavior, and the non-negotiable safety boundaries [skills/ponytail/SKILL.md:32-114]().

## Core Minimalism Principles

Ponytail is built on the premise that the most maintainable code is the code that was never written [README.md:104](). It transforms an AI agent into a "lazy senior developer" who prioritizes efficiency and standard platform features over custom abstractions [skills/ponytail/SKILL.md:22-24]().

### The Ladder (Decision Hierarchy)

The core of the Ponytail logic is "The Ladder." Before generating any code or proposing a solution, the agent must evaluate the requirement against these seven rungs in order, stopping at the first one that satisfies the requirement [skills/ponytail/SKILL.md:32-42]().

| Rung | Logic | Action |
| :--- | :--- | :--- |
| **1** | **YAGNI** | Does this need to exist at all? Speculative need = skip it, say so in one line [skills/ponytail/SKILL.md:36](). |
| **2** | **Reuse** | Already in this codebase? Reuse existing helpers, utils, types, or patterns [skills/ponytail/SKILL.md:37](). |
| **3** | **Stdlib** | Does the standard library do it? Use it [skills/ponytail/SKILL.md:38](). |
| **4** | **Native** | Native platform feature covers it? Use `<input type="date">`, CSS, or DB constraints [skills/ponytail/SKILL.md:39](). |
| **5** | **Existing** | Already-installed dependency solves it? Use it; never add a new one for what a few lines can do [skills/ponytail/SKILL.md:40](). |
| **6** | **One-line** | Can it be one line? Make it one line [skills/ponytail/SKILL.md:41](). |
| **7** | **Minimum** | Only then: the minimum code that works [skills/ponytail/SKILL.md:42](). |

The Ladder is a reflex that runs *after* comprehension. The agent is instructed to trace the real flow and grep every caller before picking a rung [skills/ponytail/SKILL.md:44-54]().

Sources: [README.md:104](), [skills/ponytail/SKILL.md:32-54](), [AGENTS.md:5-13]()

### The `ponytail:` Comment Convention

To distinguish between "lazy/ignorant code" and "deliberately simplified code," Ponytail uses a specific comment convention. This signals to other developers (and the agent in future turns) that a shortcut was taken intentionally [skills/ponytail/SKILL.md:64-65]().

*   **Simple Intent:** `<!-- ponytail: browser has one -->` [README.md:69-70]()
*   **Ceiling & Upgrade Path:** If a simplification has a known limit (e.g., performance or concurrency), the comment must name the limit and the fix [skills/ponytail/SKILL.md:64-65]().
    *   *Example:* `# ponytail: global lock, per-account locks if throughput matters` [skills/ponytail/SKILL.md:64-65]()

Sources: [README.md:69-70](), [skills/ponytail/SKILL.md:64-65](), [AGENTS.md:28]()

---

## Intensity Levels

Ponytail operates in three distinct modes that scale the "laziness" of the agent. The default mode is `full` [skills/ponytail/SKILL.md:28-30]().

### Level Comparison

| Level | Behavior | Example (Cache Request) |
| :--- | :--- | :--- |
| **lite** | Builds what is asked but names the lazier alternative in one line. User picks [skills/ponytail/SKILL.md:81](). | "Done, cache added. FYI: `functools.lru_cache` covers this in one line..." [skills/ponytail/SKILL.md:86]() |
| **full** | **(Default)** Enforces The Ladder. Prefers stdlib and native features. Shortest diff [skills/ponytail/SKILL.md:82](). | "`@lru_cache(maxsize=1000)` on the fetch function. Skipped custom cache class..." [skills/ponytail/SKILL.md:87]() |
| **ultra** | YAGNI extremist. Deletion before addition. Challenges requirements [skills/ponytail/SKILL.md:83](). | "No cache until a profiler says so. When it does: `@lru_cache`." [skills/ponytail/SKILL.md:88]() |

Sources: [skills/ponytail/SKILL.md:77-89]()

---

## Implementation Logic & Data Flow

The following diagram illustrates how a user prompt is processed through the Ponytail filter before reaching the final code output.

### Prompt Processing Flow

```mermaid
graph TD
    UserPrompt["User Prompt"] --> ModeCheck["Check Mode (lite/full/ultra)"]
    ModeCheck --> Comprehension["Read & Trace Flow (Grep callers, read files)"]
    Comprehension --> LadderRung1["Rung 1: YAGNI (Speculative need?)"]
    
    LadderRung1 -- "Yes" --> Skip["Skip & Explain (Max 3 lines)"]
    LadderRung1 -- "No" --> LadderRung2["Rung 2: Reuse (Already in codebase?)"]
    
    LadderRung2 -- "Yes" --> UseExisting["Reuse existing helper/type"]
    LadderRung2 -- "No" --> LadderRung3["Rung 3: Stdlib (Is it in SDK?)"]
    
    LadderRung3 -- "Yes" --> UseStdlib["Import & Use Stdlib"]
    LadderRung3 -- "No" --> LadderRung4["Rung 4: Native (Platform feature?)"]
    
    LadderRung4 -- "Yes" --> UseNative["Use Native Feature (e.g. input type='date')"]
    LadderRung4 -- "No" --> MinCode["Rung 5-7: Min Code (One-liner preferred)"]
    
    UseStdlib --> Comment["Add 'ponytail:' comment if simplified"]
    UseNative --> Comment
    MinCode --> Comment
    
    Comment --> Output["Final Code + Pattern: [code] -> skipped: [X], add when [Y]"]
    Skip --> Output
```

Sources: [skills/ponytail/SKILL.md:32-54](), [skills/ponytail/SKILL.md:64-75](), [AGENTS.md:15-17]()

---

## Hard Boundaries (The "Not Lazy" List)

While Ponytail optimizes for brevity, it maintains strict boundaries where minimalism is forbidden. These are the "Non-negotiables" [skills/ponytail/SKILL.md:90-95]().

1.  **Security & Trust Boundaries:** Input validation at trust boundaries is never skipped [skills/ponytail/SKILL.md:92-93]().
2.  **Data Loss Prevention:** Error handling that prevents data loss is mandatory [skills/ponytail/SKILL.md:92-93](), [AGENTS.md:30]().
3.  **Accessibility:** Basic accessibility (A11y) basics must be met [skills/ponytail/SKILL.md:93]().
4.  **Hardware Calibration:** Physical world tuning (clocks, sensors) must be preserved as the platform is never the ideal spec [skills/ponytail/SKILL.md:103-105](), [AGENTS.md:30]().
5.  **Testing Reflex:** For non-trivial logic (loops, branches, parsers), the agent must leave exactly **one** runnable check (e.g., an `assert`-based `demo()` or one small `test_*.py`) [skills/ponytail/SKILL.md:107-112]().
6.  **Explicit User Insistence:** If a user explicitly requests a full version, build it without re-arguing [skills/ponytail/SKILL.md:94-95]().

### System Safety Architecture

This diagram bridges the natural language principles to the actual enforcement expected in the `Code Entity Space`.

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Principle1["'Not lazy about security'"]
        Principle2["'Test reflex'"]
        Principle3["'Output Pattern'"]
        Principle4["'Calibration knob'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Direction1["Validation Logic (Trust Boundaries)"]
        Direction2["Runnable Check (assert / demo() / test_*.py)"]
        Direction3["Output Format ([code] -> skipped: [X])"]
        Direction4["Hardware Tuning (Calibration Preserved)"]
    end

    Principle1 --> Direction1
    Principle2 --> Direction2
    Principle3 --> Direction3
    Principle4 --> Direction4
```

Sources: [skills/ponytail/SKILL.md:75](), [skills/ponytail/SKILL.md:90-112](), [AGENTS.md:30]()

---

# Page: Agent Portability & Supported Hosts

# Agent Portability & Supported Hosts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clinerules/ponytail.md](.clinerules/ponytail.md)
- [.cursor/rules/ponytail.mdc](.cursor/rules/ponytail.mdc)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.kiro/steering/ponytail.md](.kiro/steering/ponytail.md)
- [.windsurf/rules/ponytail.md](.windsurf/rules/ponytail.md)
- [docs/agent-portability.md](docs/agent-portability.md)

</details>



Ponytail is designed as an agent-portable skill distribution. Its core philosophy of minimalism and "The Ladder" decision hierarchy is implemented in a central set of rules, which are then distributed via thin adapters to various AI agent environments [docs/agent-portability.md:3-5](). This architecture ensures that whether a user is using a CLI-based agent like Claude Code or an IDE-integrated agent like Cursor, the "Lazy Senior Dev" behavior remains consistent.

## Distribution Architecture

The repository follows a hub-and-spoke model for rule distribution. The "hub" consists of the core behavior definitions located in the `skills/` directory and the `AGENTS.md` file [docs/agent-portability.md:43-49](). The "spokes" are the host-specific adapters that load or wrap these instructions.

### Core Behavior Components
| Component | Role | File |
| :--- | :--- | :--- |
| **Lazy Senior Dev** | The primary instruction set for minimalist coding. | [skills/ponytail/SKILL.md]() |
| **Over-engineering Review** | Skill for identifying and deleting unnecessary code. | [skills/ponytail-review/SKILL.md]() |
| **Whole-repo Audit** | Skill for scanning entire projects for over-engineering. | [skills/ponytail-audit/SKILL.md]() |
| **Debt Ledger** | Skill for harvesting `ponytail:` comments into a ledger. | [skills/ponytail-debt/SKILL.md]() |
| **Impact Scoreboard** | Measured-impact results from the benchmark. | [skills/ponytail-gain/SKILL.md]() |
| **Quick Reference** | Help documentation for the agent to explain its own modes. | [skills/ponytail-help/SKILL.md]() |
| **Compact Ruleset** | A consolidated version of instructions for generic agents. | [AGENTS.md]() |

Sources: [docs/agent-portability.md:43-49]()

### Portability Data Flow
The following diagram illustrates how the central ruleset flows from the repository into various host environments using specific adapter files, bridging natural language configurations to host code entities.

**Natural Language Space to Code Entity Space: Rule Distribution**
```mermaid
graph TD
    subgraph "Natural Language Space (Core Rules)"
        R1["Lazy Senior Dev Philosophy"]
        R2["The Ladder Decision Tree"]
        R3["ponytail: Comment Convention"]
    end

    subgraph "Code Entity Space (Adapters)"
        AGENTS_MD["AGENTS.md"]
        CLAUDE_PLUGIN[".claude-plugin/plugin.json"]
        CODEX_PLUGIN[".codex-plugin/plugin.json"]
        GEMINI_EXT["gemini-extension.json"]
        CURSOR_RULES[".cursor/rules/ponytail.mdc"]
        WINDSURF_RULES[".windsurf/rules/ponytail.md"]
        CLINE_RULES[".clinerules/ponytail.md"]
        COPILOT_RULES[".github/copilot-instructions.md"]
        KIRO_STEERING[".kiro/steering/ponytail.md"]
        HERMES_PLUGIN["plugin.yaml"]
        OPENCODE_PLUGIN[".opencode/plugins/ponytail.mjs"]
    end

    R1 --> AGENTS_MD
    R2 --> AGENTS_MD
    R3 --> AGENTS_MD

    AGENTS_MD -- "Synchronized to" --> CURSOR_RULES
    AGENTS_MD -- "Synchronized to" --> WINDSURF_RULES
    AGENTS_MD -- "Synchronized to" --> CLINE_RULES
    AGENTS_MD -- "Synchronized to" --> COPILOT_RULES
    AGENTS_MD -- "Synchronized to" --> KIRO_STEERING

    CLAUDE_PLUGIN -- "Loads" --> SKILLS_DIR["skills/"]
    CODEX_PLUGIN -- "Loads" --> SKILLS_DIR
    GEMINI_EXT -- "contextFileName" --> AGENTS_MD
    HERMES_PLUGIN -- "Exposes" --> SKILLS_DIR
    OPENCODE_PLUGIN -- "Injects" --> SKILLS_DIR
```
Sources: [docs/agent-portability.md:1-33](), [.cursor/rules/ponytail.mdc:1-5]()

## Supported Hosts & Adapters

Ponytail supports multiple tiers of integration depending on the capabilities of the host agent:

1.  **Full Plugin Integration**: Supports lifecycle hooks, session activation, and dynamic mode tracking (Claude Code, Codex, Qoder) [docs/agent-portability.md:11-12]()].
2.  **Native Agent Extensions**: Integrated via specific harness systems (Pi Agent, OpenCode, Gemini CLI, Hermes Agent, Grok Build) [docs/agent-portability.md:13-17]().
3.  **Project/Steering Rules**: Static instruction files that the agent reads upon initialization (Cursor, Windsurf, Cline, Copilot, Kiro, Antigravity, Zed, Junie) [docs/agent-portability.md:18-32]().

### Adapter Mapping Table

| Host | Adapter Files | Integration Level |
| :--- | :--- | :--- |
| **Claude Code** | `.claude-plugin/plugin.json`, `commands/`, `hooks/` | Full Plugin [docs/agent-portability.md:11]() |
| **Codex** | `.codex-plugin/plugin.json`, `hooks/` | Full Plugin [docs/agent-portability.md:12]() |
| **Grok Build** | `plugin.json`, `.grok-plugin/marketplace.json` | Extension [docs/agent-portability.md:13]() |
| **OpenCode** | `.opencode/plugins/ponytail.mjs`, `.opencode/command/` | Server Plugin [docs/agent-portability.md:14]() |
| **Pi Agent** | `pi-extension/` | Package Extension [docs/agent-portability.md:15]() |
| **Hermes Agent** | `plugin.yaml`, `__init__.py` | Native Plugin [docs/agent-portability.md:16]() |
| **Gemini CLI** | `gemini-extension.json`, `AGENTS.md` | Extension [docs/agent-portability.md:17]() |
| **Cursor** | `.cursor/rules/ponytail.mdc` | Project Rule [docs/agent-portability.md:18]() |
| **Windsurf** | `.windsurf/rules/ponytail.md` | Project Rule [docs/agent-portability.md:19]() |
| **Cline** | `.clinerules/ponytail.md` | Project Rule [docs/agent-portability.md:20]() |
| **GitHub Copilot** | `.github/copilot-instructions.md` | Instruction File [docs/agent-portability.md:21]() |
| **GitHub Copilot CLI** | `.github/plugin/`, `AGENTS.md` | Plugin [docs/agent-portability.md:22]() |
| **Antigravity** | `AGENTS.md` | Instruction-tier [docs/agent-portability.md:23]() |
| **Swival** | `.swival/skills/`, `AGENTS.md` | Skill-tier [docs/agent-portability.md:25]() |
| **Kiro** | `.kiro/steering/ponytail.md` | Steering Rule [docs/agent-portability.md:30]() |
| **Qoder** | `.qoder-plugin/plugin.json`, `hooks/qoder-hooks.json` | Full Plugin [docs/agent-portability.md:31]() |
| **Zed** | `AGENTS.md` | Instruction-tier [docs/agent-portability.md:32]() |

Sources: [docs/agent-portability.md:9-33]()

## The Adapter Rule

To maintain the portability of the system, the project enforces a strict "Adapter Rule": **Keep adapters thin** [docs/agent-portability.md:37](). 

- **For Hook-capable Hosts**: Adapters must point to existing files in `skills/` and `hooks/` rather than duplicating logic [docs/agent-portability.md:37-38]().
- **For Static Rule Hosts**: The rule text must remain aligned with the canonical `AGENTS.md` file [docs/agent-portability.md:38-39]().

### Host-Specific Implementation Logic
The following diagram maps the logical execution flow of how different host types process the Ponytail ruleset.

**Logic Flow: Adapter Execution by Host Type**
```mermaid
graph TD
    subgraph "Host Environment"
        AGENT_TYPE["Host Type Dispatcher"]
    end

    subgraph "Static Rules Path"
        READ_FILE["Read cursorRules or clinerules"]
        APPLY_INSTRUCTIONS["Apply instructions to System Prompt"]
    end

    subgraph "Plugin/Hook Path"
        TRIGGER_HOOK["Lifecycle Hook: SessionStart or UserPromptSubmit"]
        LOAD_SKILL["Load SKILL.md"]
        TRACK_MODE["ponytail-mode-tracker.js"]
        INJECT_PROMPT["Dynamic Prompt Injection"]
    end

    subgraph "Extension Path"
        EXT_INIT["Extension Entry Point init.py"]
        TRANSFORM["experimental.chat.system.transform or pre_llm_call"]
        INJECT_RULES["Inject rules from skills directory"]
    end

    AGENT_TYPE -- "Static (Cursor/Cline/Copilot)" --> READ_FILE
    READ_FILE --> APPLY_INSTRUCTIONS

    AGENT_TYPE -- "Dynamic (Claude Code/Codex/Qoder)" --> TRIGGER_HOOK
    TRIGGER_HOOK --> LOAD_SKILL
    LOAD_SKILL --> TRACK_MODE
    TRACK_MODE --> INJECT_PROMPT

    AGENT_TYPE -- "Extension (OpenCode/Pi/Hermes)" --> EXT_INIT
    EXT_INIT --> TRANSFORM
    TRANSFORM --> INJECT_RULES
```
Sources: [docs/agent-portability.md:11-31]()

## Rule Content Consistency

Across all supported hosts, the core instruction set remains identical to ensure the "Lazy Senior Dev" persona is preserved. Every adapter file (e.g., `.clinerules/ponytail.md`, `.cursor/rules/ponytail.mdc`, `.github/copilot-instructions.md`, `.windsurf/rules/ponytail.md`, `.kiro/steering/ponytail.md`) contains the same seven-rung ladder [.cursor/rules/ponytail.mdc:11-19]():

1.  **YAGNI**: Does this need to be built at all? [.cursor/rules/ponytail.mdc:13]()
2.  **Codebase Reuse**: Does it already exist in this codebase? [.cursor/rules/ponytail.mdc:14]()
3.  **Stdlib**: Does the standard library already do this? [.cursor/rules/ponytail.mdc:15]()
4.  **Native**: Does a native platform feature cover it? [.cursor/rules/ponytail.mdc:16]()
5.  **Dependencies**: Does an already-installed dependency solve it? [.cursor/rules/ponytail.mdc:17]()
6.  **One-liner**: Can this be one line? [.cursor/rules/ponytail.mdc:18]()
7.  **Minimum**: Only then: write the minimum code that works. [.cursor/rules/ponytail.mdc:19]()

This consistency ensures that the performance benefits are reproducible regardless of the agent host used.

Sources: [.cursor/rules/ponytail.mdc:1-36](), [.clinerules/ponytail.md:1-30](), [.github/copilot-instructions.md:1-30](), [.windsurf/rules/ponytail.md:1-30](), [.kiro/steering/ponytail.md:1-35]()

---

# Page: Installation & Getting Started

# Installation & Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.es.md](README.es.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [docs/cursor-hooks.md](docs/cursor-hooks.md)
- [hooks/cursor-hooks.json](hooks/cursor-hooks.json)
- [package.json](package.json)
- [scripts/cursor-hooks.js](scripts/cursor-hooks.js)

</details>



This page documents the per-host installation workflows, environment variable configurations, and configuration file locations for Ponytail. It details how portable rulesets and runtime hooks are integrated across various AI agent environments (Claude Code, Cursor, Codex, OpenCode, Pi, Copilot, etc.).

Sources: [README.md](), [docs/cursor-hooks.md](), [scripts/cursor-hooks.js](), [package.json]()

---

## Per-Host Installation Instructions

Ponytail supports multiple host environments through native plugins, marketplace extensions, and hook injection scripts.

### Claude Code & Codex
For Claude Code and Codex, Ponytail is distributed via plugin marketplaces:
```bash
# Claude Code marketplace & install
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail
```
```bash
# Codex marketplace add
codex plugin marketplace add DietrichGebert/ponytail
```
Desktop apps support manual UI installation via Customize -> Personal plugins -> Create plugin and add marketplace -> Add from repository [README.md:129]().

### Cursor Hooks Installer
Cursor integrations are managed natively through `hooks/cursor-hooks.json` [docs/cursor-hooks.md:3](). The installer script `scripts/cursor-hooks.js` merges ponytail lifecycle hooks (`sessionStart`, `beforeSubmitPrompt`) into `~/.cursor/hooks.json` (or project-level `.cursor/hooks.json` using `--project`) [docs/cursor-hooks.md:10-20]().

```bash
# Install Cursor hooks globally or locally
node ponytail/scripts/cursor-hooks.js install
node ponytail/scripts/cursor-hooks.js install --project
```

The installer performs validation:
1. Strips UTF-8 BOM (`\uFEFF`) and parses existing JSON [scripts/cursor-hooks.js:35]().
2. Replaces the `PONYTAIL_DIR` placeholder with the absolute checkout path using forward slashes [scripts/cursor-hooks.js:49-54]().
3. Validates shell safety via `isShellSafe()` to prevent command injection [scripts/cursor-hooks.js:14]().

```mermaid
graph TD
    UserCmd["User CLI: node scripts/cursor-hooks.js install"] --> Script["scripts/cursor-hooks.js:install()"]
    Script --> ReadCfg["scripts/cursor-hooks.js:readConfig()"]
    ReadCfg --> CheckBOM["Read JSON & Strip BOM \uFEFF"]
    CheckBOM --> SafeCheck["hooks/ponytail-config.js:isShellSafe()"]
    SafeCheck -->|Safe| Template["hooks/cursor-hooks.json"]
    Template --> ReplaceDir["Replace PONYTAIL_DIR"]
    ReplaceDir --> WriteCfg["scripts/cursor-hooks.js:writeConfig()"]
    WriteCfg --> TargetFile["~/.cursor/hooks.json"]

    style UserCmd fill:none,stroke:#000,stroke-width:1px
    style Script fill:none,stroke:#000,stroke-width:1px
    style ReadCfg fill:none,stroke:#000,stroke-width:1px
    style CheckBOM fill:none,stroke:#000,stroke-width:1px
    style SafeCheck fill:none,stroke:#000,stroke-width:1px
    style Template fill:none,stroke:#000,stroke-width:1px
    style ReplaceDir fill:none,stroke:#000,stroke-width:1px
    style WriteCfg fill:none,stroke:#000,stroke-width:1px
    style TargetFile fill:none,stroke:#000,stroke-width:1px
```
Sources: [docs/cursor-hooks.md:1-40](), [scripts/cursor-hooks.js:1-135]()

### npm Package & Other Hosts
The core package is distributed via npm as `@dietrichgebert/ponytail` [package.json:2](). It bundles configurations for OpenCode (`.opencode/`), Pi extensions (`pi-extension/`), Qoder, and standard skill markdown files.

```bash
npm install -g @dietrichgebert/ponytail
```

Sources: [package.json:1-47]()

---

## Environment Variables

Ponytail checks specific environment variables to configure runtime behavior, subagent restrictions, and default modes:

| Variable | Description | Default / Source |
|---|---|---|
| `PONYTAIL_DEFAULT_MODE` | Overrides the default intensity level (`lite`, `full`, `ultra`, `off`). | Resolved by `hooks/ponytail-config.js` |
| `PONYTAIL_SUBAGENT_MATCHER` | Regular expression pattern matched against subagent prompt tasks to decide if rules should be injected. | Injected via `ponytail-subagent.js` |
| `CURSOR_VERSION` | Detected by host runtimes to activate Cursor-specific output structures. | Set by Cursor client runtime [docs/cursor-hooks.md:68-71]() |
| `CLAUDE_PROJECT_DIR` / `CURSOR_PROJECT_DIR` | Used to locate workspace roots and `.cursor/rules/ponytail.mdc`. | Set by IDE host environment [docs/cursor-hooks.md:108]() |

```mermaid
graph TD
    EnvCheck["Environment Evaluation"] --> DefaultMode["PONYTAIL_DEFAULT_MODE"]
    EnvCheck --> SubMatcher["PONYTAIL_SUBAGENT_MATCHER"]
    EnvCheck --> HostVars["CURSOR_VERSION / CLAUDE_PROJECT_DIR"]
    
    DefaultMode --> ConfigRes["hooks/ponytail-config.js:resolveSessionMode()"]
    SubMatcher --> HookInj["hooks/ponytail-subagent.js"]
    HostVars --> HostDet["hooks/ponytail-runtime.js:detectHost()"]

    style EnvCheck fill:none,stroke:#000,stroke-width:1px
    style DefaultMode fill:none,stroke:#000,stroke-width:1px
    style SubMatcher fill:none,stroke:#000,stroke-width:1px
    style HostVars fill:none,stroke:#000,stroke-width:1px
    style ConfigRes fill:none,stroke:#000,stroke-width:1px
    style HookInj fill:none,stroke:#000,stroke-width:1px
    style HostDet fill:none,stroke:#000,stroke-width:1px
```
Sources: [docs/cursor-hooks.md:66-79](), [package.json:1-47]()

---

## Configuration File Locations

Ponytail maintains state and configuration across user home directories and project workspaces:

- **Global Config**: `~/.ponytail/config.json` (Stores persistent user settings, default modes, and telemetry choices).
- **Active Session Flag**: `~/.cursor/.ponytail-active` or workspace-level active state flags tracking the current intensity mode (`lite`, `full`, `ultra`) [docs/cursor-hooks.md:13]().
- **Cursor Hooks Config**: `~/.cursor/hooks.json` or `.cursor/hooks.json` (Project override) [docs/cursor-hooks.md:10-20]().
- **Workspace Rules**: `<workspace>/.cursor/rules/ponytail.mdc` (Static workspace rules precedence layer) [docs/cursor-hooks.md:108-110]().

Sources: [docs/cursor-hooks.md:10-110]()

---

# Page: Skills & Commands

# Skills & Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.openclaw/skills/ponytail-help/SKILL.md](.openclaw/skills/ponytail-help/SKILL.md)
- [.opencode/command/ponytail-review.md](.opencode/command/ponytail-review.md)
- [scripts/build-openclaw-skills.js](scripts/build-openclaw-skills.js)
- [skills/ponytail-help/SKILL.md](skills/ponytail-help/SKILL.md)
- [skills/ponytail/SKILL.md](skills/ponytail/SKILL.md)

</details>



The Ponytail ruleset is organized into six distinct "skills" that define the agent's behavior and constraints. These skills are exposed to the user and the agent through natural language triggers and structured slash-commands. This architecture ensures that the "Lazy Senior Dev" persona remains persistent, measurable, and easy to toggle across various AI host environments [skills/ponytail/SKILL.md:28-30]().

### Core Architecture Overview

Ponytail bridges the gap between high-level engineering philosophy and concrete code implementation by enforcing a specific decision hierarchy known as **The Ladder** [skills/ponytail/SKILL.md:32-42]().

| Skill | Primary Function | Command / Trigger |
|:---|:---|:---|
| **`ponytail`** | Core "Lazy Mode" behavior enforcement. | `/ponytail [lite\|full\|ultra]` |
| **`ponytail-review`** | Over-engineering specific code review. | `/ponytail-review` |
| **`ponytail-audit`** | Whole-repo over-engineering scan. | `/ponytail-audit` |
| **`ponytail-debt`** | Harvests `ponytail:` comments into a ledger. | `/ponytail-debt` |
| **`ponytail-gain`** | Benchmark scoreboard of measured impact. | `/ponytail-gain` |
| **`ponytail-help`** | One-shot reference and configuration guide. | `/ponytail-help` |

#### Natural Language to Code Entity Mapping

The following diagram illustrates how user intent and commands flow into the core logic entities defined in the codebase.

**Intent Flow & Skill Mapping**
```mermaid
graph TD
    User["User / Agent Host"] -- "Command: /ponytail" --> P_Skill["Skill: ponytail"]
    User -- "Command: /ponytail-review" --> PR_Skill["Skill: ponytail-review"]
    User -- "Command: /ponytail-audit" --> PA_Skill["Skill: ponytail-audit"]
    User -- "Command: /ponytail-debt" --> PD_Skill["Skill: ponytail-debt"]

    subgraph "Code Entity Space (skills/)"
        P_Skill["skills/ponytail/SKILL.md"] --> Ladder["The Ladder Logic"]
        P_Skill --> Intensity["Intensity Levels (lite/full/ultra)"]
        PR_Skill["skills/ponytail-review/SKILL.md"] --> Tags["Tag Taxonomy (delete/stdlib/yagni/etc)"]
        PA_Skill["skills/ponytail-audit/SKILL.md"] --> Rank["Ranked Findings (Biggest Cut First)"]
        PD_Skill["skills/ponytail-debt/SKILL.md"] --> Harvest["Harvest ponytail: comments"]
    end

    subgraph "Execution Context (Command Definitions)"
        Ladder -.-> C_P[".opencode/command/ponytail.md"]
        PR_Skill -.-> C_PR[".opencode/command/ponytail-review.md"]
        PA_Skill -.-> C_PA[".openclaw/skills/ponytail-audit/SKILL.md"]
    end
```
Sources: [skills/ponytail/SKILL.md:2-12](), [skills/ponytail-help/SKILL.md:2-7](), [.opencode/command/ponytail-review.md:1-5](), [scripts/build-openclaw-skills.js:19-26]()

---

## 2.1 ponytail Skill (Lazy Senior Dev Mode)

The core `ponytail` skill transforms the agent into a "Lazy Senior Developer" who prioritizes efficiency and code deletion over feature accumulation [skills/ponytail/SKILL.md:22-24](). It is governed by **The Ladder**, a seven-step reflex for minimizing complexity:

1. **YAGNI**: Does it need to exist? [skills/ponytail/SKILL.md:36]()
2. **Existing Code**: Reuse helpers already in the codebase [skills/ponytail/SKILL.md:37]()
3. **Stdlib**: Does the standard library do it? [skills/ponytail/SKILL.md:38]()
4. **Native**: Is there a native platform feature? [skills/ponytail/SKILL.md:39]()
5. **Existing Deps**: Use what's already installed [skills/ponytail/SKILL.md:40]()
6. **One Line**: Can it be a one-liner? [skills/ponytail/SKILL.md:41]()
7. **Minimum Code**: Minimum code that works [skills/ponytail/SKILL.md:42]()

The skill supports three intensity levels: `lite`, `full` (default), and `ultra`, which determine how aggressively the agent challenges user requirements [skills/ponytail/SKILL.md:29-30](), [skills/ponytail/SKILL.md:79-84]().

For details on The Ladder and intensity levels, see [ponytail Skill (Lazy Senior Dev Mode)](#2.1).

Sources: [skills/ponytail/SKILL.md:22-42](), [skills/ponytail/SKILL.md:79-84]()

---

## 2.2 ponytail-review Skill

The `ponytail-review` skill provides a specialized code review mode focused exclusively on identifying and removing over-engineering [.opencode/command/ponytail-review.md:5](). Unlike standard reviews, it does not look for correctness bugs or security holes; it hunts for complexity and redundant abstractions.

Findings are presented in a strict one-line format using a specific tag taxonomy: `delete`, `stdlib`, `native`, `yagni`, and `shrink` [.opencode/command/ponytail-review.md:5](). The review concludes with the net lines removable.

For details on the tag taxonomy and scoring, see [ponytail-review Skill](#2.2).

Sources: [.opencode/command/ponytail-review.md:1-5]()

---

## 2.3 ponytail-help Skill & Quick Reference

The `ponytail-help` skill is a non-persistent, one-shot utility that displays a reference card for all available modes and commands [skills/ponytail-help/SKILL.md:11-13](). It explains how to:
* Switch levels using `/ponytail [level]` [skills/ponytail-help/SKILL.md:16-20]().
* Invoke specific utility skills like `/ponytail-audit` or `/ponytail-debt` [skills/ponytail-help/SKILL.md:26-33]().
* Deactivate the mode using "stop ponytail" or "normal mode" [skills/ponytail-help/SKILL.md:39-42]().
* Configure the default session mode via `PONYTAIL_DEFAULT_MODE` or `config.json` [skills/ponytail-help/SKILL.md:44-61]().

For details on configuration and the reference table, see [ponytail-help Skill & Quick Reference](#2.3).

Sources: [skills/ponytail-help/SKILL.md:11-71]()

---

## 2.4 ponytail-audit, ponytail-debt & ponytail-gain Skills

These three utility skills provide repository-wide analysis and tracking:

* **`ponytail-audit`**: Scans the entire tree for over-engineering, ranking findings by the size of the potential cut [scripts/build-openclaw-skills.js:22]().
* **`ponytail-debt`**: Harvests `ponytail:` shortcut comments into a tracked ledger [scripts/build-openclaw-skills.js:23]().
* **`ponytail-gain`**: Displays a scoreboard of measured impact from the benchmark medians [scripts/build-openclaw-skills.js:24]().

For details on these utility skills, see [ponytail-audit, ponytail-debt & ponytail-gain Skills](#2.4).

Sources: [scripts/build-openclaw-skills.js:19-26]()

---

## 2.5 Command Distribution (TOML & OpenCode MD)

To ensure portability, every skill is exposed as a file-based command for different agent hosts. This includes `.opencode/command/*.md` files for OpenCode and platform-specific skill manifests in `.openclaw/skills/` generated via `scripts/build-openclaw-skills.js` [scripts/build-openclaw-skills.js:2-8](). A specialized test suite ensures that the generated OpenClaw skills do not drift from the canonical source bodies and maintain valid metadata, such as description length constraints [scripts/build-openclaw-skills.js:37-41]().

For details on the distribution system, see [Command Distribution (TOML & OpenCode MD)](#2.5).

Sources: [scripts/build-openclaw-skills.js:1-60]()

---

### Command Interface Mapping

The following diagram maps the user-facing slash commands to their internal prompt definitions and the logic they trigger.

**Command to Implementation Mapping**
```mermaid
graph LR
    subgraph "User Interface"
        C1["/ponytail"]
        C2["/ponytail-review"]
        C3["/ponytail-audit"]
        C4["/ponytail-help"]
    end

    subgraph "Adapter Definitions"
        P1[".opencode/command/ponytail.md"]
        P2[".opencode/command/ponytail-review.md"]
        P3[".openclaw/skills/ponytail-audit/SKILL.md"]
        P4["skills/ponytail-help/SKILL.md"]
    end

    subgraph "Canonical Skill Logic (skills/)"
        S1["skills/ponytail/SKILL.md"]
        S2["skills/ponytail-review/SKILL.md"]
        S3["skills/ponytail-audit/SKILL.md"]
        S4["skills/ponytail-help/SKILL.md"]
    end

    C1 --> P1
    P1 --> S1
    C2 --> P2
    P2 --> S2
    C3 --> P3
    P3 --> S3
    C4 --> P4
    P4 --> S4
```
Sources: [skills/ponytail/SKILL.md:1-18](), [skills/ponytail-help/SKILL.md:1-7](), [.opencode/command/ponytail-review.md:1-5](), [scripts/build-openclaw-skills.js:19-26]()

---

# Page: ponytail Skill (Lazy Senior Dev Mode)

# ponytail Skill (Lazy Senior Dev Mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.opencode/command/ponytail.md](.opencode/command/ponytail.md)
- [commands/ponytail.toml](commands/ponytail.toml)
- [skills/ponytail/SKILL.md](skills/ponytail/SKILL.md)

</details>



The `ponytail` skill is the core operational mode of the Ponytail framework, defined in `skills/ponytail/SKILL.md` [skills/ponytail/SKILL.md:1-120](). It transforms the AI agent into a "Lazy Senior Developer" who prioritizes efficiency, minimalism, and the avoidance of over-engineering. It enforces a strict decision hierarchy known as "The Ladder" to ensure that the best code—the code never written—is the first choice.

Sources: [skills/ponytail/SKILL.md:1-120]()

## Natural Language Triggers

The skill is designed to activate automatically when the user expresses a desire for simplicity or complains about complexity. The agent monitors conversation inputs for specific keywords and phrases to trigger the mode.

| Category | Trigger Phrases |
| :--- | :--- |
| **Direct Commands** | `ponytail`, `be lazy`, `lazy mode` [skills/ponytail/SKILL.md:10-11]() |
| **Simplicity Requests** | `simplest solution`, `minimal solution`, `shortest path`, `do less` [skills/ponytail/SKILL.md:11-12]() |
| **Philosophy** | `yagni` [skills/ponytail/SKILL.md:12]() |
| **Complaints** | `over-engineering`, `bloat`, `boilerplate`, `unnecessary dependencies` [skills/ponytail/SKILL.md:12-13]() |

Sources: [skills/ponytail/SKILL.md:8-13](), [.openclaw/skills/ponytail/SKILL.md:3-3]()

## The `/ponytail` Command & Intensity Levels

Users can explicitly control the skill using the `/ponytail` command, distributed via `commands/ponytail.toml` and `.opencode/command/ponytail.md` [commands/ponytail.toml:1-2](), [.opencode/command/ponytail.md:1-5](). This command allows switching between intensity levels (`lite`, `full`, `ultra`), checking status, or deactivating the skill [skills/ponytail/SKILL.md:8]().

### Intensity Levels

The skill supports three levels of laziness, ranging from suggestive guidance to YAGNI extremism:

| Level | Behavior |
| :--- | :--- |
| **lite** | Builds what is asked, but names the lazier alternative in one line for the user to pick [skills/ponytail/SKILL.md:81](). |
| **full** | **Default.** Strictly enforces The Ladder. Prioritizes stdlib/native features and shortest diffs [skills/ponytail/SKILL.md:82](). |
| **ultra** | **YAGNI Extremist.** Deletion before addition. Ships the one-liner and challenges the rest of the requirement [skills/ponytail/SKILL.md:83](). |

Sources: [skills/ponytail/SKILL.md:29-30](), [skills/ponytail/SKILL.md:79-84](), [pi-extension/test/helpers.test.js:16-24]()

## The Ladder Enforcement & Root-Cause Bug Fixing

The core decision logic of the `ponytail` skill is **The Ladder**, defined in `skills/ponytail/SKILL.md` [skills/ponytail/SKILL.md:32-42](). The agent must stop at the first rung that holds:

1. **Does this need to exist at all?** Speculative need = skip it, state why in one line (YAGNI) [skills/ponytail/SKILL.md:36]().
2. **Already in this codebase?** Reuse existing helpers, utils, types, or patterns [skills/ponytail/SKILL.md:37]().
3. **Stdlib does it?** Use standard library functions [skills/ponytail/SKILL.md:38]().
4. **Native platform feature covers it?** Use browser/OS features (e.g., `<input type="date">`, CSS over JS, DB constraints) [skills/ponytail/SKILL.md:39]().
5. **Already-installed dependency solves it?** Never add a new dependency for what a few lines can do [skills/ponytail/SKILL.md:40]().
6. **Can it be one line?** Write a one-liner [skills/ponytail/SKILL.md:41]().
7. **Only then:** The minimum code that works [skills/ponytail/SKILL.md:42]().

**Bug fixes require root-cause analysis:** Before editing, grep every caller of the function being modified. The lazy fix is the root-cause fix: placing a single guard in a shared function is a smaller diff than patching every caller individually [skills/ponytail/SKILL.md:50-54]().

Sources: [skills/ponytail/SKILL.md:32-55](), [.openclaw/skills/ponytail/SKILL.md:22-31]()

## Output Format Rules & `ponytail:` Comments

To prevent complexity smuggling through long explanations, the skill enforces strict formatting rules:

* **Code First:** Present the implementation immediately [skills/ponytail/SKILL.md:68]().
* **Minimal Prose:** At most three short lines explaining what was skipped and when to add it [skills/ponytail/SKILL.md:68-69]().
* **Pattern:** `[code] → skipped: [X], add when [Y].` [skills/ponytail/SKILL.md:75]().
* **Ceiling Comments:** Mark deliberate simplifications that cut a real corner with a known ceiling (e.g., a global lock or $O(n^2)$ scan) using a `ponytail:` comment naming the ceiling and upgrade path [skills/ponytail/SKILL.md:64]().

Sources: [skills/ponytail/SKILL.md:64-75](), [.openclaw/skills/ponytail/SKILL.md:52-63]()

## Dynamic Instruction Filtering

The system uses `filterSkillBodyForMode` to tailor instructions based on the active intensity level, avoiding LLM distraction from rules or worked examples belonging to other intensity tiers [hooks/ponytail-instructions.js:11-41]().

* **Logic:** Identifies intensity table rows and worked examples keyed by mode names (`lite`, `full`, `ultra`) [hooks/ponytail-instructions.js:21-36]().
* **Safety:** Preserves standard rule bullets even if they contain colons, provided they are not quoted worked examples [hooks/ponytail-instructions.js:32-38]().

Sources: [hooks/ponytail-instructions.js:11-41](), [pi-extension/test/helpers.test.js:106-151]()

## Testing Strategy (YAGNI for Tests)

Ponytail applies YAGNI to testing itself:
* **Trivial Code:** One-liners require no tests [skills/ponytail/SKILL.md:112]().
* **Non-Trivial Code:** Non-trivial logic (branches, loops, parsers, money/security paths) leaves **one runnable check** behind—an `assert`-based `demo()` / `__main__` self-check or one small `test_*.py` [skills/ponytail/SKILL.md:107-110](). No frameworks or fixtures unless requested [skills/ponytail/SKILL.md:111]().

Sources: [skills/ponytail/SKILL.md:107-112](), [.openclaw/skills/ponytail/SKILL.md:97-100]()

## Hard Boundaries (Non-Lazy Zones)

The agent is strictly prohibited from being lazy regarding:
* **Security & Data Loss:** Input validation at trust boundaries and error handling preventing data loss [skills/ponytail/SKILL.md:92-93]().
* **Accessibility:** Basic a11y requirements [skills/ponytail/SKILL.md:93]().
* **Explicit User Override:** If the user insists on the full version, build it without re-arguing [skills/ponytail/SKILL.md:94-95]().
* **Hardware Calibration:** Physical world tuning parameters must be preserved [skills/ponytail/SKILL.md:103-105]().

Sources: [skills/ponytail/SKILL.md:90-105](), [.openclaw/skills/ponytail/SKILL.md:79-94]()

## Deactivation

The skill remains active across every response once triggered [skills/ponytail/SKILL.md:28](). It can be deactivated by:
1. Explicit command: `/ponytail off` [skills/ponytail/SKILL.md:30]().
2. Natural language: `"stop ponytail"` or `"normal mode"` [skills/ponytail/SKILL.md:29]().

Sources: [skills/ponytail/SKILL.md:26-30](), [hooks/ponytail-instructions.js:74-74]()

## Code Entity Mapping

### Logic Flow: Command Resolution
```mermaid
graph TD
    User["UserPromptOrCommand"] --> TriggerCheck["NaturalLanguageTriggerCheck"]
    TriggerCheck -- "Matches 'lazy', 'yagni'" --> SetDefault["SetModeFull"]
    User --> SlashCmd["PonytailSlashCommand"]
    
    SlashCmd --> ParseArgs["parsePonytailCommand"]
    ParseArgs --> UpdateState["UpdateSessionState"]
    SetDefault --> UpdateState
    
    UpdateState --> ApplyInstructions["getPonytailInstructions"]
    ApplyInstructions --> Filter["filterSkillBodyForMode"]
    Filter --> AgentBehavior["AgentFollowsSKILL"]
```
Sources: [skills/ponytail/SKILL.md:8-15](), [hooks/ponytail-instructions.js:77-92](), [pi-extension/test/helpers.test.js:20-24]()

### System Mapping: Rules to Code Entities
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserReq["UserRequestOrTrigger"]
        LadderConcept["TheLadderConcept"]
        BoundariesConcept["SecurityBoundaries"]
    end

    subgraph "CodeEntitySpace"
        SkillDoc["skills/ponytail/SKILL.md"]
        InstrJS["hooks/ponytail-instructions.js"]
        HelperTests["pi-extension/test/helpers.test.js"]
        TomlCmd["commands/ponytail.toml"]
        OpenCodeMd[".opencode/command/ponytail.md"]
    end

    UserReq --> TomlCmd
    UserReq --> OpenCodeMd
    LadderConcept --> SkillDoc
    BoundariesConcept --> SkillDoc
    SkillDoc --> InstrJS
    InstrJS --> HelperTests
```
Sources: [skills/ponytail/SKILL.md:1-120](), [hooks/ponytail-instructions.js:11-41](), [pi-extension/test/helpers.test.js:106-133](), [commands/ponytail.toml:1-2](), [.opencode/command/ponytail.md:1-5]()

---

# Page: ponytail-review Skill

# ponytail-review Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.openclaw/skills/ponytail-audit/SKILL.md](.openclaw/skills/ponytail-audit/SKILL.md)
- [.openclaw/skills/ponytail-review/SKILL.md](.openclaw/skills/ponytail-review/SKILL.md)
- [commands/ponytail-review.toml](commands/ponytail-review.toml)
- [skills/ponytail-audit/SKILL.md](skills/ponytail-audit/SKILL.md)
- [skills/ponytail-review/SKILL.md](skills/ponytail-review/SKILL.md)
- [tests/openclaw-skills.test.js](tests/openclaw-skills.test.js)

</details>



The `ponytail-review` skill is designed to perform a specialized code review focused exclusively on identifying and eliminating over-engineering. Its primary purpose is to find opportunities to simplify code by removing unnecessary complexity, dependencies, and abstractions. This skill complements traditional code reviews by specifically hunting for "what to delete" rather than correctness bugs or security vulnerabilities.

Sources:
* [skills/ponytail-review/SKILL.md:1-11]()
* [.openclaw/skills/ponytail-review/SKILL.md:1-6]()

## Trigger Phrases and Command

Users can invoke the `ponytail-review` skill using natural language phrases or a dedicated command exposed across platforms via TOML command distribution and skill markdown files.

**Natural Language Triggers:**
*   "review for over-engineering"
*   "what can we delete"
*   "is this over-engineered"
*   "simplify review" [skills/ponytail-review/SKILL.md:7-9]()

**Command:**
*   `/ponytail-review` [skills/ponytail-review/SKILL.md:9]()

The prompt associated with this command is configured in `commands/ponytail-review.toml` [commands/ponytail-review.toml:1-2](), which explicitly instructs the agent to focus on over-engineering, not correctness, and to follow the specified one-line finding format.

```mermaid
graph TD
    Trigger["UserNaturalLanguageInput"] --> Parse["ParseCommand"]
    Parse -- "/ponytail-review" --> TomlDef["commands/ponytail-review.toml"]
    TomlDef --> SkillBody["skills/ponytail-review/SKILL.md"]
    SkillBody --> Agent["LLM Agent Execution"]
    
    subgraph "Code Entity Space"
      TomlDef
      SkillBody
    end
    
    subgraph "Natural Language Space"
      Trigger
      Parse
    end
```
Sources:
* [skills/ponytail-review/SKILL.md:1-11]()
* [commands/ponytail-review.toml:1-2]()

## Finding Format

Each finding generated by the `ponytail-review` skill adheres to a strict one-line format to ensure conciseness and clarity.

`L<line>: <tag> <what>. <replacement>.` [skills/ponytail-review/SKILL.md:18]()

For multi-file diffs, the format includes the filename:

`<file>:L<line>: ...` [skills/ponytail-review/SKILL.md:18-19]()

This format ensures that each identified over-engineering instance is precisely located, categorized, and accompanied by a suggested resolution.

Sources:
* [skills/ponytail-review/SKILL.md:16-19]()

### Finding Format Diagram

```mermaid
graph TD
    A["UserTriggerInput"] --> B["ponytail-review Skill"]
    B --> C["CodeDiffAnalysis"]
    C --> D["IdentifyOverEngineering"]
    D -- "For each finding" --> E["FormatFindingString"]
    E -- "L<line>: <tag> <what>. <replacement>." --> F["StructuredOutput"]

    subgraph "Finding Components"
        E1["L<line> Location"]
        E2["<tag> Category"]
        E3["<what> Description"]
        E4["<replacement> Alternative"]
    end

    E --> E1
    E --> E2
    E --> E3
    E --> E4
```
Sources:
* [skills/ponytail-review/SKILL.md:16-19]()

## Tag Taxonomy

The `ponytail-review` skill uses a specific set of tags to categorize over-engineering findings. Each tag indicates a different type of unnecessary complexity and guides the suggested replacement.

| Tag | Description | Replacement |
| :--- | :--- | :--- |
| `delete:` | Dead code, unused flexibility, or speculative features. | `nothing` |
| `stdlib:` | Hand-rolled logic that the standard library already ships. | Name the function. |
| `native:` | Dependency or code doing what the platform already does. | Name the feature. |
| `yagni:` | Abstractions with one implementation, or layers with one caller. | Inline it. |
| `shrink:` | Same logic, but achievable in significantly fewer lines. | Shorter form. |

### `delete:`
This tag is used for dead code, unused flexibility, or speculative features that have no current use. The replacement is explicitly `nothing` [skills/ponytail-review/SKILL.md:23]().
*   **Example:** `L52-71: delete: retry wrapper around an idempotent local call. Nothing replaces it.` [skills/ponytail-review/SKILL.md:40]()

### `stdlib:`
Indicates that the code reinvents functionality already provided by the standard library. The replacement should name the standard library function [skills/ponytail-review/SKILL.md:24]().
*   **Example:** `L12-38: stdlib: 27-line validator class. "@" in email, 1 line, real validation is the confirmation mail.` [skills/ponytail-review/SKILL.md:34]()

### `native:`
Used when a dependency or custom code performs a task that the underlying platform can handle natively [skills/ponytail-review/SKILL.md:25]().
*   **Example:** `L4: native: moment.js imported for one format call. Intl.DateTimeFormat, 0 deps.` [skills/ponytail-review/SKILL.md:36]()

### `yagni:`
Stands for "You Ain't Gonna Need It." This applies to abstractions with only one implementation or config nobody sets [skills/ponytail-review/SKILL.md:26]().
*   **Example:** `repo.py:L88: yagni: AbstractRepository with one implementation. Inline it until a second one exists.` [skills/ponytail-review/SKILL.md:38]()

### `shrink:`
Identifies opportunities to achieve the same logic with fewer lines of code [skills/ponytail-review/SKILL.md:27]().
*   **Example:** `L30-44: shrink: manual loop builds dict. dict(zip(keys, values)), 1 line.` [skills/ponytail-review/SKILL.md:42]()

Sources:
* [skills/ponytail-review/SKILL.md:21-28]()
* [skills/ponytail-review/SKILL.md:31-43]()

## Scoring with Net Lines Metric

The ultimate metric for the `ponytail-review` skill is the net reduction in lines of code. After listing all findings, the skill concludes with a summary of the potential line savings:

`net: -<N> lines possible.` [skills/ponytail-review/SKILL.md:46]()

If no over-engineering is found, the skill outputs:

`Lean already. Ship.` [skills/ponytail-review/SKILL.md:48]()

Sources:
* [skills/ponytail-review/SKILL.md:44-49]()

## Whole-Repo Audit Integration (`ponytail-audit`)

While `ponytail-review` focuses on diffs, the `ponytail-audit` skill applies the same logic and tag taxonomy to the entire repository. It generates a ranked list of findings, placing the biggest potential cuts first [skills/ponytail-audit/SKILL.md:13](). It also includes a metric for dependency reduction in its summary [skills/ponytail-audit/SKILL.md:30]().

```mermaid
graph LR
    subgraph "Skill Execution Flow"
        Review["skills/ponytail-review/SKILL.md Diff Input"] --> Logic["Tag Taxonomy Evaluation"]
        Audit["skills/ponytail-audit/SKILL.md Tree Scan"] --> Logic
    end

    Logic --> Findings["Ranked Findings Output"]
    Findings --> Score["net: -N lines, -M deps"]
```
Sources:
* [skills/ponytail-audit/SKILL.md:11-30]()
* [.openclaw/skills/ponytail-audit/SKILL.md:8-30]()

## Implementation and Verification

The skill instructions are maintained in `skills/ponytail-review/SKILL.md` and mirrored to `.openclaw/skills/ponytail-review/SKILL.md` for OpenClaw-compatible hosts [tests/openclaw-skills.test.js:2-4](). The build process ensures that the OpenClaw version remains verbatim to the source and adheres to metadata constraints like description length [tests/openclaw-skills.test.js:17-25]().

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Rule Definition"
        SRC["skills/ponytail-review/SKILL.md"]
    end

    subgraph "Build and Distribution"
        BUILD["scripts/build-openclaw-skills.js"]
        OC_SKILL[".openclaw/skills/ponytail-review/SKILL.md"]
    end

    subgraph "Agent Execution"
        AGENT["LLM Agent"]
        DIFF["Code Diff"]
        OUT["Review Findings"]
    end

    SRC --> BUILD
    BUILD --> OC_SKILL
    OC_SKILL --> AGENT
    DIFF --> AGENT
    AGENT --> OUT
```

Sources:
* [tests/openclaw-skills.test.js:1-26]()
* [skills/ponytail-review/SKILL.md:1-57]()

## Boundaries

The `ponytail-review` skill has strict boundaries to maintain its focus on over-engineering.

*   **Scope:** It exclusively targets complexity. Correctness bugs, security holes, and performance are explicitly out of scope [skills/ponytail-review/SKILL.md:52-53]().
*   **Minimum Code:** Essential elements like a single smoke test or `assert`-based self-check are considered the "ponytail minimum" and are never flagged for deletion [skills/ponytail-review/SKILL.md:54-55]().
*   **Action:** The skill only lists findings; it does not apply fixes [skills/ponytail-review/SKILL.md:56]().
*   **Deactivation:** The skill can be deactivated by phrases like "stop ponytail-review" or "normal mode," which revert to a verbose review style [skills/ponytail-review/SKILL.md:57]().

Sources:
* [skills/ponytail-review/SKILL.md:50-57]()

---

# Page: ponytail-help Skill & Quick Reference

# ponytail-help Skill & Quick Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.openclaw/skills/ponytail-help/SKILL.md](.openclaw/skills/ponytail-help/SKILL.md)
- [.opencode/command/ponytail-help.md](.opencode/command/ponytail-help.md)
- [.opencode/command/ponytail-review.md](.opencode/command/ponytail-review.md)
- [commands/ponytail-help.toml](commands/ponytail-help.toml)
- [scripts/build-openclaw-skills.js](scripts/build-openclaw-skills.js)
- [skills/ponytail-help/SKILL.md](skills/ponytail-help/SKILL.md)
- [tests/commands.test.js](tests/commands.test.js)

</details>



The `ponytail-help` skill provides a one-shot reference card for users and agents. Unlike the primary `ponytail` or `ponytail-review` skills, it is non-persistent; it displays a summary of available levels, skills, and commands without altering the current session state or writing to the file system [skills/ponytail-help/SKILL.md:9-12]().

## Trigger Phrases & Invocation

The skill is designed to be triggered by both explicit slash commands and natural language inquiries. It is registered across all major adapters to ensure the reference is always available.

| Interface | Trigger Phrases |
| :--- | :--- |
| **Slash Commands** | `/ponytail-help`, `@ponytail-help` (Codex) |
| **Natural Language** | "ponytail help", "what ponytail commands", "how do I use ponytail" |

**Sources:** [skills/ponytail-help/SKILL.md:1-6](), [skills/ponytail-help/SKILL.md:33-37]()

## Reference Content

When triggered, the skill outputs three primary tables to orient the user.

### 1. Levels Reference
This table explains the intensity levels of the lazy development mode. These levels are persistent and "stick" until changed or the session ends [skills/ponytail-help/SKILL.md:22-22]().

| Level | Trigger | Behavior |
| :--- | :--- | :--- |
| **Lite** | `/ponytail lite` | Build requested item; mention lazier alternative in one line [skills/ponytail-help/SKILL.md:18-18](). |
| **Full** | `/ponytail` | **Default.** Enforces "The Ladder": YAGNI → stdlib → native → one line → minimum [skills/ponytail-help/SKILL.md:19-19](). |
| **Ultra** | `/ponytail ultra` | YAGNI extremist. Prioritizes deletion; challenges requirements before building [skills/ponytail-help/SKILL.md:20-20](). |

**Sources:** [skills/ponytail-help/SKILL.md:14-22]()

### 2. Skills Reference
This table documents the functional components of the Ponytail system.

| Skill | Trigger | Description |
| :--- | :--- | :--- |
| **ponytail** | `/ponytail` | Active lazy mode; focuses on the simplest working solution [skills/ponytail-help/SKILL.md:28-28](). |
| **ponytail-review** | `/ponytail-review` | Passive review mode; identifies over-engineering in existing code [skills/ponytail-help/SKILL.md:29-29](). |
| **ponytail-audit** | `/ponytail-audit` | Whole-repo over-engineering scan [skills/ponytail-help/SKILL.md:30-30](). |
| **ponytail-debt** | `/ponytail-debt` | Harvest `ponytail:` comments into a tracked ledger [skills/ponytail-help/SKILL.md:31-31](). |
| **ponytail-gain** | `/ponytail-gain` | Measured-impact scoreboard (LOC, cost, speed) [skills/ponytail-help/SKILL.md:32-32](). |
| **ponytail-help** | `/ponytail-help` | Displays this reference card (one-shot) [skills/ponytail-help/SKILL.md:33-33](). |

**Sources:** [skills/ponytail-help/SKILL.md:24-37]()

### 3. Deactivation
The skill informs the user that Ponytail can be deactivated by saying "stop ponytail", "normal mode", or using the command `/ponytail off` [skills/ponytail-help/SKILL.md:39-42]().

## Configuration & Default Mode

The `ponytail-help` skill documents how users can modify the system's behavior across sessions.

### Configuration Resolution Hierarchy
The system determines the `defaultMode` (the mode active at the start of a new session) using a specific priority order [skills/ponytail-help/SKILL.md:61-61]():

1.  **Environment Variable**: `PONYTAIL_DEFAULT_MODE` (highest priority) [skills/ponytail-help/SKILL.md:48-51]().
2.  **Config File**: A JSON file containing `{"defaultMode": "..."}` [skills/ponytail-help/SKILL.md:53-56]().
3.  **Hardcoded Default**: `full` [skills/ponytail-help/SKILL.md:46-46]().

### Configuration Locations
The configuration file location varies by platform [skills/ponytail-help/SKILL.md:53-53]():

| Platform | Path |
| :--- | :--- |
| **macOS / Linux** | `~/.config/ponytail/config.json` |
| **Windows** | `%APPDATA%\ponytail\config.json` |

**Sources:** [skills/ponytail-help/SKILL.md:44-61]()

## Implementation Detail

The `ponytail-help` skill is implemented as a set of static instruction files across different host formats to ensure consistent behavior without requiring complex logic.

### Command Distribution & Consistency
To prevent "rule drift," the repository includes a test suite `tests/commands.test.js` that ensures every command registered in the Pi extension exists across all platform-specific command files [tests/commands.test.js:1-7]().

Title: "Command Distribution Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Prompt: '/ponytail-help'"]
    end

    subgraph "AdapterSpaceCodeEntities"
        PI["pi-extension/index.js: registerCommand('ponytail-help')"]
        ClaudeTOML["commands/ponytail-help.toml"]
        OpenCodeMD[".opencode/command/ponytail-help.md"]
        SkillMD["skills/ponytail-help/SKILL.md"]
    end

    subgraph "ValidationLogic"
        Test["tests/commands.test.js"]
    end

    User --> PI
    User --> ClaudeTOML
    User --> OpenCodeMD
    PI -.->|"Referenced by"| SkillMD
    Test -->|"Verifies existence"| PI
    Test -->|"Verifies existence"| ClaudeTOML
    Test -->|"Verifies existence"| OpenCodeMD
```
**Sources:** [skills/ponytail-help/SKILL.md:1-7](), [.openclaw/skills/ponytail-help/SKILL.md:1-6](), [tests/commands.test.js:23-39]()

### One-Shot Constraint Logic
The implementation explicitly instructs the LLM to maintain "one-shot" behavior, preventing the agent from accidentally switching modes when the user only requested information. This is enforced by instructions in the command files to "change nothing" and "not switch mode" [commands/ponytail-help.toml:2-2](), [.opencode/command/ponytail-help.md:5-5]().

Title: "One-Shot Execution Flow"
```mermaid
graph LR
    subgraph "InputState"
        ActiveMode["Current Mode (e.g., Ultra)"]
    end

    subgraph "ponytailHelpExecution"
        Instruction["'One shot, do NOT change mode'"]
        Display["Render Help Tables"]
        NoWrite["Do NOT write flag files"]
    end

    subgraph "OutputState"
        SameMode["Current Mode remains Ultra"]
    end

    ActiveMode --> Instruction
    Instruction --> Display
    Display --> NoWrite
    NoWrite --> SameMode
```
**Sources:** [skills/ponytail-help/SKILL.md:11-12](), [.openclaw/skills/ponytail-help/SKILL.md:10-11](), [commands/ponytail-help.toml:2-2]()

### OpenClaw Build Process
The OpenClaw version of the help skill is generated via `scripts/build-openclaw-skills.js`. This script extracts the body from the canonical `skills/ponytail-help/SKILL.md` and prepends a specific frontmatter with a one-line description limited to 160 characters [scripts/build-openclaw-skills.js:2-8]().

| Variable | Value |
| :--- | :--- |
| `DESCRIPTIONS['ponytail-help']` | "Quick reference for ponytail's modes, skills, and commands. One-shot display." [scripts/build-openclaw-skills.js:25-25]() |

**Sources:** [scripts/build-openclaw-skills.js:19-45]()

## Update Mechanism
The help card documents the update procedure for Claude Code, advising users to enable `auto-update` in the `/plugin` marketplace settings or manually trigger an update via `/plugin marketplace update ponytail` followed by `/reload-plugins` [skills/ponytail-help/SKILL.md:63-67]().

**Sources:** [skills/ponytail-help/SKILL.md:63-68]()

---

# Page: ponytail-audit, ponytail-debt & ponytail-gain Skills

# ponytail-audit, ponytail-debt & ponytail-gain Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.openclaw/skills/ponytail-audit/SKILL.md](.openclaw/skills/ponytail-audit/SKILL.md)
- [.openclaw/skills/ponytail-debt/SKILL.md](.openclaw/skills/ponytail-debt/SKILL.md)
- [.openclaw/skills/ponytail-gain/SKILL.md](.openclaw/skills/ponytail-gain/SKILL.md)
- [.openclaw/skills/ponytail-review/SKILL.md](.openclaw/skills/ponytail-review/SKILL.md)
- [.opencode/command/ponytail-audit.md](.opencode/command/ponytail-audit.md)
- [.opencode/command/ponytail-debt.md](.opencode/command/ponytail-debt.md)
- [.opencode/command/ponytail-gain.md](.opencode/command/ponytail-gain.md)
- [commands/ponytail-audit.toml](commands/ponytail-audit.toml)
- [commands/ponytail-gain.toml](commands/ponytail-gain.toml)
- [skills/ponytail-audit/SKILL.md](skills/ponytail-audit/SKILL.md)
- [skills/ponytail-debt/SKILL.md](skills/ponytail-debt/SKILL.md)
- [skills/ponytail-gain/SKILL.md](skills/ponytail-gain/SKILL.md)
- [skills/ponytail-review/SKILL.md](skills/ponytail-review/SKILL.md)
- [tests/openclaw-skills.test.js](tests/openclaw-skills.test.js)

</details>



This page documents the three utility skills within the Ponytail ecosystem: `ponytail-audit`, `ponytail-debt`, and `ponytail-gain`. Unlike the core `ponytail` skill which modifies behavior during active development, these utilities provide one-shot analysis, tracking, and benchmarking of the codebase's complexity and the impact of the Ponytail philosophy.

Sources: [skills/ponytail-audit/SKILL.md:1-9](), [skills/ponytail-debt/SKILL.md:1-10](), [skills/ponytail-gain/SKILL.md:1-10]()

---

## 1. ponytail-audit: Whole-Repo Complexity Scan

The `ponytail-audit` skill is a repository-wide extension of the `ponytail-review` logic. Instead of focusing on a specific diff, it scans the entire tree to identify existing over-engineering, bloat, and redundant abstractions [skills/ponytail-audit/SKILL.md:4-9]().

### Implementation Logic
The agent is instructed to hunt for specific "bloat" patterns including single-implementation interfaces, factories with only one product, wrappers that merely delegate, and hand-rolled versions of standard library functions [skills/ponytail-audit/SKILL.md:25-30](). Findings are ranked by impact, with the largest potential code reductions listed first [skills/ponytail-audit/SKILL.md:12-13]().

Sources: [skills/ponytail-audit/SKILL.md:12-30]()

### Tag Taxonomy & Output
Findings must follow a strict one-line format: `<tag> <what to cut>. <replacement>. [path]` [skills/ponytail-audit/SKILL.md:31-33]().

| Tag | Target | Replacement Requirement |
| :--- | :--- | :--- |
| `delete:` | Dead code or speculative features | None (remove entirely) |
| `stdlib:` | Logic available in the standard library | Name of the specific stdlib function |
| `native:` | Dependencies replaceable by platform features | Name of the native feature (e.g., `<dialog>`) |
| `yagni:` | Unnecessary abstractions/layers | Simplified/inlined implementation |
| `shrink:` | Verbose logic | Shorter, equivalent form |

Sources: [skills/ponytail-audit/SKILL.md:15-23](), [.openclaw/skills/ponytail-audit/SKILL.md:11-20]()

### Technical Data Flow: Audit Process

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt: 'audit for over-engineering'"]
        Trigger["Trigger: /ponytail-audit"]
    end

    subgraph "Code Entity Space"
        AuditSkill["ponytail-audit Skill [skills/ponytail-audit/SKILL.md]"]
        Scanner["Agent Repo Scanner"]
        Ranker["Ranking Logic (Biggest Cut First)"]
    end

    User --> AuditSkill
    Trigger --> AuditSkill
    AuditSkill --> Scanner
    Scanner -- "Scans whole tree" --> Ranker
    Ranker -- "Ranked List" --> Report["One-shot Report: net -N lines"]
```
Sources: [skills/ponytail-audit/SKILL.md:1-13](), [.openclaw/skills/ponytail-audit/SKILL.md:8-13]()

---

## 2. ponytail-debt: The Shortcut Ledger

The `ponytail-debt` skill harvests `ponytail:` comments from the codebase into a structured ledger. This prevents deliberate shortcuts taken during "Lite" or "Full" modes from being forgotten [skills/ponytail-debt/SKILL.md:4-8]().

### Implementation & Scan Mechanism
The skill relies on a standardized comment convention: `ponytail: <ceiling>, <upgrade path>`. It uses `grep` to find these markers while explicitly excluding non-source directories like `node_modules`, `.git`, and build outputs [skills/ponytail-debt/SKILL.md:14-20]().

*   **Command:** `grep -rnE '(#|//) ?ponytail:' .` [skills/ponytail-debt/SKILL.md:17-17]()
*   **Rot Detection:** Any comment lacking a clear upgrade path or trigger is tagged as `no-trigger`, highlighting a high risk of "silent rot" [skills/ponytail-debt/SKILL.md:32-34]().

Sources: [skills/ponytail-debt/SKILL.md:14-37]()

### Output Format
The ledger is grouped by file in the following format:
`<file>:<line>, <what was simplified>. ceiling: <limit>. upgrade: <trigger>.` [skills/ponytail-debt/SKILL.md:25-29]().

Sources: [skills/ponytail-debt/SKILL.md:1-44](), [.opencode/command/ponytail-debt.md:1-5](), [.openclaw/skills/ponytail-debt/SKILL.md:22-35]()

---

## 3. ponytail-gain: Impact Scoreboard

The `ponytail-gain` skill provides a one-shot ASCII scoreboard showing the measured impact of the Ponytail philosophy based on published benchmark medians [skills/ponytail-gain/SKILL.md:3-8]().

### Honesty Boundary
A critical constraint of this skill is the "Honesty Boundary": the agent must **never** invent per-repo savings numbers. Since the "unbuilt" (over-engineered) version of the current repo was never written, there is no baseline for comparison. Instead, it displays medians from the `benchmarks/` directory [skills/ponytail-gain/SKILL.md:38-45]().

Sources: [skills/ponytail-gain/SKILL.md:38-46]()

### Scoreboard Data (Benchmark Medians)
The scoreboard visualizes performance across five tasks (email, debounce, csv-sum, countdown, rate-limit) and three models (Haiku, Sonnet, Opus) [skills/ponytail-gain/SKILL.md:16-19]().

| Metric | Baseline | Ponytail Performance |
| :--- | :--- | :--- |
| **Lines of Code** | 100% | 6–20% (▼ 80–94%) |
| **Cost** | 100% | 23–53% (▼ 47–77%) |
| **Speed** | 1x | 3–6× faster |

Sources: [skills/ponytail-gain/SKILL.md:21-34](), [commands/ponytail-gain.toml:2-2](), [.openclaw/skills/ponytail-gain/SKILL.md:18-34]()

### Technical Data Flow: Gain & Debt Relationship

```mermaid
graph LR
    subgraph "Natural Language Space"
        GainTrigger["/ponytail-gain"]
        DebtTrigger["/ponytail-debt"]
    end

    subgraph "Code Entity Space"
        GainSkill["ponytail-gain Skill [skills/ponytail-gain/SKILL.md]"]
        DebtSkill["ponytail-debt Skill [skills/ponytail-debt/SKILL.md]"]
        BenchmarkData["benchmarks/ data"]
        GrepScanner["grep -rnE 'ponytail:'"]
    end

    GainTrigger --> GainSkill
    DebtTrigger --> DebtSkill
    GainSkill -- "Reads" --> BenchmarkData
    DebtSkill -- "Executes" --> GrepScanner
    GrepScanner -- "Parses" --> Ledger["Debt Ledger Report"]
    BenchmarkData -- "Visualizes" --> Scoreboard["ASCII Scoreboard"]
```
Sources: [skills/ponytail-gain/SKILL.md:1-50](), [skills/ponytail-debt/SKILL.md:1-44](), [commands/ponytail-gain.toml:1-2](), [.openclaw/skills/ponytail-debt/SKILL.md:8-10]()

---

## 4. Cross-Platform Command Distribution

These skills are distributed across multiple platforms using specific manifest formats to ensure consistent behavior. The consistency of these distributed files is validated by `tests/openclaw-skills.test.js` [tests/openclaw-skills.test.js:1-26]().

*   **Claude Code / Gemini CLI:** Uses `.toml` files in the `commands/` directory [commands/ponytail-gain.toml:1-2]().
*   **OpenCode:** Uses `.md` files with frontmatter in `.opencode/command/` [.opencode/command/ponytail-debt.md:1-5]().
*   **OpenClaw:** Uses `SKILL.md` files in `.openclaw/skills/` generated from the source `skills/` directory by `scripts/build-openclaw-skills.js` [tests/openclaw-skills.test.js:2-4]().

### Summary Table: Trigger Phrases

| Skill | Primary Triggers |
| :--- | :--- |
| **ponytail-audit** | `/ponytail-audit`, "audit this codebase", "find bloat" |
| **ponytail-debt** | `/ponytail-debt`, "what did ponytail defer", "ponytail ledger" |
| **ponytail-gain** | `/ponytail-gain`, "ponytail scoreboard", "what does ponytail save" |

Sources: [skills/ponytail-audit/SKILL.md:4-9](), [skills/ponytail-debt/SKILL.md:6-8](), [skills/ponytail-gain/SKILL.md:6-8](), [tests/openclaw-skills.test.js:11-25]()

---

# Page: Command Distribution (TOML & OpenCode MD)

# Command Distribution (TOML & OpenCode MD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.opencode/command/ponytail-help.md](.opencode/command/ponytail-help.md)
- [.opencode/command/ponytail.md](.opencode/command/ponytail.md)
- [commands/ponytail-debt.toml](commands/ponytail-debt.toml)
- [commands/ponytail-help.toml](commands/ponytail-help.toml)
- [commands/ponytail.toml](commands/ponytail.toml)
- [tests/commands.test.js](tests/commands.test.js)

</details>



This page describes the distribution mechanism for Ponytail's skill set across file-based command interfaces. While some hosts use programmatic extensions, others like **Claude Code**, **Gemini CLI**, and **OpenCode** require static file definitions to register slash commands. Ponytail maintains a synchronized set of these files to ensure a consistent experience across all AI agent environments.

## Overview of Distribution Formats

Ponytail skills are exposed via two primary file formats to accommodate different agent host requirements:

1.  **TOML (`commands/*.toml`)**: Used by **Claude Code** and the **Gemini CLI**. These files define the command description and the system prompt (instruction) that the agent should follow when the command is invoked.
2.  **Markdown (`.opencode/command/*.md`)**: Used by **OpenCode**. These files use YAML frontmatter for metadata and the Markdown body for the command's core logic.

### Command Mapping Table

| Command | Purpose | Claude/Gemini File | OpenCode File |
| :--- | :--- | :--- | :--- |
| `/ponytail` | Switch intensity levels | `commands/ponytail.toml` | `.opencode/command/ponytail.md` |
| `/ponytail-review` | Over-engineering review | `commands/ponytail-review.toml` | `.opencode/command/ponytail-review.md` |
| `/ponytail-help` | Quick reference card | `commands/ponytail-help.toml` | `.opencode/command/ponytail-help.md` |
| `/ponytail-debt` | Harvest `ponytail:` comments | `commands/ponytail-debt.toml` | `.opencode/command/ponytail-debt.md` |
| `/ponytail-audit` | Whole-repo audit | `commands/ponytail-audit.toml` | `.opencode/command/ponytail-audit.md` |
| `/ponytail-gain` | Measured impact scoreboard | `commands/ponytail-gain.toml` | `.opencode/command/ponytail-gain.md` |

Sources:
- [tests/commands.test.js:2-6]()
- [commands/ponytail.toml:1-2]()
- [commands/ponytail-review.toml:1-2]()
- [commands/ponytail-help.toml:1-2]()
- [commands/ponytail-debt.toml:1-2]()
- [.opencode/command/ponytail-help.md:1-5]()

---

## Implementation Details

### Claude Code & Gemini CLI (TOML)
In the `commands/*.toml` format, the `prompt` field contains the specific instructions for the agent. For the main `/ponytail` command, it supports dynamic arguments via the `{{args}}` placeholder [commands/ponytail.toml:2](). 

**Example: `commands/ponytail.toml`**
```toml
description = "Switch ponytail intensity level (lite/full/ultra/off)"
prompt = "Switch to ponytail {{args}} mode. If no level specified, use full. ..."
```

Sources:
- [commands/ponytail.toml:1-2]()
- [commands/ponytail-help.toml:1-2]()

### OpenCode (Markdown)
OpenCode utilizes a `.md` file structure where the description is stored in YAML frontmatter and the execution instructions reside in the body.

**Example: `.opencode/command/ponytail-help.md`**
```markdown
---
description: Quick reference for ponytail levels, skills, and commands
---

Show the ponytail quick reference. One shot, change nothing...
```

Sources:
- [.opencode/command/ponytail-help.md:1-5]()

---

## Data Flow: Command Registration to File Execution

The following diagram illustrates how commands defined in the "Natural Language Space" (the user's intent) are mapped to "Code Entity Space" (the specific adapter files) across different host environments.

Title: Command Distribution Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User types /ponytail-debt"]
    end

    subgraph "Code_Entity_Space"
        PI["pi-extension/index.js"]
        TOML["commands/ponytail-debt.toml"]
        OCMD[".opencode/command/ponytail-debt.md"]
        GEMINI["gemini-extension.json"]
    end

    User --> PI
    PI -- "registerCommand('ponytail-debt')" --> Guard["tests/commands.test.js"]
    
    Guard -- "Validates existence" --> TOML
    Guard -- "Validates existence" --> OCMD
    
    TOML -- "Claude Code" --> Execution["Agent Execution Context"]
    TOML -- "Reused by" --> GEMINI
    OCMD -- "OpenCode" --> Execution
```

Sources:
- [tests/commands.test.js:15-17]()
- [commands/ponytail-debt.toml:1-2]()

---

## The Drift Guard: `commands.test.js`

To prevent "command drift"—where a command is registered in the programmatic `pi-extension` but missing its corresponding file-based adapter—Ponytail uses a mandatory test suite in `tests/commands.test.js` [tests/commands.test.js:2-6](). This ensures that features advertised in the help card or README are actually available in all supported CLI environments.

### Key Functions and Logic
1.  **Command Extraction**: The test reads `pi-extension/index.js` and uses a regular expression to find all instances of `registerCommand` [tests/commands.test.js:16-17]().
2.  **Validation Loop**: For every command name found, it asserts that:
    *   A `.toml` file exists in the `commands/` directory [tests/commands.test.js:23-30]().
    *   A `.md` file exists in the `.opencode/command/` directory [tests/commands.test.js:32-39]().

Sources:
- [tests/commands.test.js:2-6]()
- [tests/commands.test.js:15-18]()
- [tests/commands.test.js:23-30]()
- [tests/commands.test.js:32-39]()

---

## Skill Logic Synchronization

While the adapter files provide the entry point for hosts, the core instructions must remain consistent across platforms.

Title: Skill Logic Synchronization Map
```mermaid
graph LR
    subgraph "Natural_Language_Commands"
        C1["/ponytail-review"]
        C2["/ponytail-help"]
    end

    subgraph "Skill_Entity_Space"
        T1["commands/ponytail-review.toml"]
        T2["commands/ponytail-help.toml"]
        M2[".opencode/command/ponytail-help.md"]
    end

    C1 --> T1
    C2 --> T2
    C2 --> M2
    
    T1 -. "defines" .-> R1["Review logic: stdlib/native/yagni"]
    T2 -. "defines" .-> H1["Help logic: PONYTAIL_DEFAULT_MODE"]
    M2 -. "defines" .-> H1
```

### Example: `ponytail-help` Logic Distribution
The logic for the help card includes details about environment variables like `PONYTAIL_DEFAULT_MODE` and config file paths [commands/ponytail-help.toml:2]().

*   **Claude/Gemini Adapter**: `prompt = "Show the ponytail quick reference... change nothing... Default mode is full; change it with PONYTAIL_DEFAULT_MODE..."` [commands/ponytail-help.toml:2]()
*   **OpenCode Adapter**: `Show the ponytail quick reference... Default mode is full; change it with the PONYTAIL_DEFAULT_MODE environment variable...` [.opencode/command/ponytail-help.md:5]()

Sources:
- [commands/ponytail-help.toml:1-2]()
- [.opencode/command/ponytail-help.md:1-5]()
- [commands/ponytail-review.toml:1-2]()

---

# Page: Claude Code Plugin & Hook Runtime

# Claude Code Plugin & Hook Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [hooks/ponytail-activate.js](hooks/ponytail-activate.js)
- [hooks/ponytail-runtime.js](hooks/ponytail-runtime.js)
- [tests/hooks.test.js](tests/hooks.test.js)

</details>



The Claude Code plugin integration enables Ponytail to function as a first-class extension within the Claude Code CLI and Codex environments [.claude-plugin/plugin.json:1-10](), [.codex-plugin/plugin.json:1-32](). It leverages lifecycle hooks to inject the Ponytail ruleset, track active modes across conversational turns, and provide visual feedback via a statusline badge. 

The architecture bridges user intents expressed in Natural Language Space to execution flows handled by Code Entity Space modules.

### Plugin Architecture Overview

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Prompt["User Prompt / Command"]
        NL_Start["Session Initialization"]
    end

    subgraph "Code Entity Space"
        ACT["ponytail-activate.js"]
        TRK["ponytail-mode-tracker.js"]
        SUB["ponytail-subagent.js"]
        CFG["ponytail-config.js"]
        INS["ponytail-instructions.js"]
        RUN["ponytail-runtime.js"]
        FLAG[".ponytail-active"]
    end

    NL_Start --> ACT
    NL_Prompt --> TRK
    
    ACT --> CFG
    ACT --> INS
    ACT --> RUN
    TRK --> CFG
    TRK --> RUN
    SUB --> RUN
    
    RUN -->|"setMode()"| FLAG
```
Sources: [.claude-plugin/plugin.json:1-10](), [hooks/ponytail-activate.js:1-25](), [hooks/ponytail-runtime.js:33-40]()

---

### 3.1 Plugin Manifest & Lifecycle Hooks

The plugin behavior and hook bindings are declared in manifests such as `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`, linking events like `SessionStart`, `UserPromptSubmit`, and `SubagentStart` to specific hook scripts [.claude-plugin/plugin.json:1-10](), [.codex-plugin/plugin.json:1-32](). These bindings configure timeouts, script entrypoints, and injection patterns such as `PONYTAIL_SUBAGENT_MATCHER`.

For details, see [Plugin Manifest & Lifecycle Hooks](#3.1).

Sources: [.claude-plugin/plugin.json:1-10](), [.codex-plugin/plugin.json:1-32](), [hooks/ponytail-activate.js:1-25]()

---

### 3.2 Hook Internals: Runtime, Config & Instructions

The underlying execution logic is modularized across `ponytail-runtime.js`, `ponytail-config.js`, and `ponytail-instructions.js` [hooks/ponytail-runtime.js:1-144](), [hooks/ponytail-activate.js:11-23](). These modules handle mode resolution hierarchies, host detection for multiple environments (Claude, Codex, Copilot, Qoder, Cursor), state file management, and instruction filtering.

For details, see [Hook Internals: Runtime, Config & Instructions](#3.2).

Sources: [hooks/ponytail-runtime.js:1-144](), [hooks/ponytail-activate.js:10-24]()

---

### 3.3 Statusline Integration

Statusline integration provides visual indicators of the active mode by reading state from the `.ponytail-active` flag file [hooks/ponytail-runtime.js:6-44](). It includes platform-specific scripts (`ponytail-statusline.sh` and `ponytail-statusline.ps1`) and a setup-nudge mechanism managed by `ponytail-activate.js` to assist users in configuring `settings.json` [hooks/ponytail-activate.js:63-106]().

For details, see [Statusline Integration](#3.3).

```mermaid
sequenceDiagram
    participant User as "User"
    participant Tracker as "ponytail-mode-tracker.js"
    participant Runtime as "ponytail-runtime.js"
    participant StateFile as ".ponytail-active"

    User->>Tracker: "Prompt with @ponytail ultra"
    Tracker->>Tracker: "JSON.parse(input)"
    Tracker->>Runtime: "setMode('ultra')"
    Runtime->>StateFile: "fs.writeFileSync(statePath, mode)"
    Note over StateFile: "Statusline scripts read statePath"
```
Sources: [hooks/ponytail-runtime.js:41-45](), [tests/hooks.test.js:74-81]()

---

### 3.4 Windows & Cross-Platform Compatibility

Cross-platform execution across POSIX shells and PowerShell environments requires shell-agnostic hook commands, handling marketplace schema constraints, stdin self-exit guards to prevent deadlocks, BOM stripping for JSON files, and verification via the `hooks-windows` test suite [tests/hooks.test.js:14-19]().

For details, see [Windows & Cross-Platform Compatibility](#3.4).

Sources: [tests/hooks.test.js:14-19](), [hooks/ponytail-activate.js:67-69]()

---

# Page: Plugin Manifest & Lifecycle Hooks

# Plugin Manifest & Lifecycle Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [hooks/claude-codex-hooks.json](hooks/claude-codex-hooks.json)
- [hooks/ponytail-mode-tracker.js](hooks/ponytail-mode-tracker.js)
- [hooks/ponytail-subagent.js](hooks/ponytail-subagent.js)
- [tests/hooks-windows.test.js](tests/hooks-windows.test.js)

</details>



This page details the integration of Ponytail into Claude Code and Codex via plugin manifests and lifecycle hooks. It covers how the plugin initializes, tracks mode changes across user prompts, and propagates rulesets to subagents using `PONYTAIL_SUBAGENT_MATCHER`.

## The Plugin Manifest

The core of the Claude Code and Codex integration is defined in `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`. These files register the plugin's identity, metadata, and hook bindings [.claude-plugin/plugin.json:1-10]() [.codex-plugin/plugin.json:1-32]().

### Manifest Structure & Hook Timeouts

The shared hook bindings are defined in `hooks/claude-codex-hooks.json`, which is referenced by both manifests [.claude-plugin/plugin.json:9-9]() [.codex-plugin/plugin.json:14-14](). Each hook executes a Node.js command with a strict 5-second timeout [hooks/claude-codex-hooks.json:1-41]().

| Property / Hook | Description | Value / Constraint |
| :--- | :--- | :--- |
| `name` | Plugin identifier | `ponytail` [.claude-plugin/plugin.json:2-2]() [.codex-plugin/plugin.json:2-2]() |
| `version` | Pinned semantic version | `4.10.0` [.claude-plugin/plugin.json:3-3]() [.codex-plugin/plugin.json:3-3]() |
| `SessionStart` | Bootstrap initialization | Matches `startup|resume|clear|compact`, runs `ponytail-activate.js` (timeout: 5s) [hooks/claude-codex-hooks.json:3-15]() |
| `SubagentStart` | Subagent propagation | Runs `ponytail-subagent.js` (timeout: 5s) [hooks/claude-codex-hooks.json:16-27]() |
| `UserPromptSubmit` | Prompt observation & tracking | Runs `ponytail-mode-tracker.js` (timeout: 5s) [hooks/claude-codex-hooks.json:28-40]() |

Sources:
- [.claude-plugin/plugin.json:1-10]()
- [.codex-plugin/plugin.json:1-32]()
- [hooks/claude-codex-hooks.json:1-41]()

---

## SessionStart & UserPromptSubmit Lifecycle

The `SessionStart` hook invokes `ponytail-activate.js` on startup, resume, clear, or compact [hooks/claude-codex-hooks.json:3-15](). Simultaneously, `UserPromptSubmit` runs `ponytail-mode-tracker.js` on every user prompt to detect `/ponytail` commands and track active intensity modes [hooks/claude-codex-hooks.json:28-40]() [hooks/ponytail-mode-tracker.js:1-155]().

### Diagram: Lifecycle Event Routing and State Flow

```mermaid
graph TD
    subgraph "HostEnvironment"
        A["SessionStartEvent"]
        B["UserPromptSubmitEvent"]
    end

    subgraph "claude-codex-hooks.json"
        C["matcher: startup|resume|clear|compact"]
        D["command: node ponytail-activate.js"]
        E["command: node ponytail-mode-tracker.js"]
    end

    subgraph "RuntimeScripts"
        F["ponytail-activate.js"]
        G["ponytail-mode-tracker.js"]
        H["writeHookOutput()"]
    end

    subgraph "Filesystem"
        I[".ponytail-active"]
    end

    A --> C
    C --> D
    D --> F
    F --> H
    B --> E
    E --> G
    G --> H
    H --> I
```

Sources:
- [hooks/claude-codex-hooks.json:1-41]()
- [hooks/ponytail-mode-tracker.js:1-155]()
- [tests/hooks-windows.test.js:1-114]()

---

## Subagent Integration & `PONYTAIL_SUBAGENT_MATCHER`

SessionStart context is parent-thread only and does not reach spawned subagents by default [hooks/ponytail-subagent.js:4-6](). The `SubagentStart` hook executes `ponytail-subagent.js` to ensure subagents inherit the active Ponytail persona [hooks/claude-codex-hooks.json:16-27]() [hooks/ponytail-subagent.js:1-77]().

### Scoping via `PONYTAIL_SUBAGENT_MATCHER`

- **Unset / Default**: Injects instructions into every spawned subagent if Ponytail is active [hooks/ponytail-subagent.js:8-11]().
- **Filtered Injection**: Setting `PONYTAIL_SUBAGENT_MATCHER` to a regex restricts injection to matching `agent_type` values (case-insensitive and unanchored) [hooks/ponytail-subagent.js:8-11]() [hooks/ponytail-subagent.js:33-36]().
- **Fail-Open Behavior**: Invalid regexes, unparseable stdin payloads, or stdin timeouts default to injecting instructions, ensuring the persona is never dropped due to transient errors [hooks/ponytail-subagent.js:31-39]() [hooks/ponytail-subagent.js:50-77]().

### Diagram: SubagentStart Injection Flow

```mermaid
graph TD
    subgraph "SubagentStart_Event"
        A["Subagent_Spawn"]
    end

    subgraph "ponytail-subagent.js"
        B["readMode()"]
        C{"Mode Active?"}
        D{"PONYTAIL_SUBAGENT_MATCHER set?"}
        E["Read agent_type from stdin"]
        F{"Matches regex?"}
        G["getPonytailInstructions(mode)"]
        H["writeHookOutput()"]
    end

    A --> B
    B --> C
    C -- "No / Off" --> X["Exit 0 (No Injection)"]
    C -- "Active" --> D
    D -- "No Matcher" --> G
    D -- "Has Matcher" --> E
    E --> F
    F -- "No" --> X
    F -- "Yes" --> G
    G --> H
```

Sources:
- [hooks/claude-codex-hooks.json:16-27]()
- [hooks/ponytail-subagent.js:1-77]()

---

## Reliability, Timeouts & Cross-Platform Constraints

To guarantee robust execution across operating systems and host validators:
- **Timeouts**: All hooks enforce a strict 5-second timeout limit in `claude-codex-hooks.json` [hooks/claude-codex-hooks.json:1-41]().
- **Self-Exit Guards**: Scripts like `ponytail-mode-tracker.js` and `ponytail-subagent.js` include a `setTimeout` fallback (1 second) with `unref()` to prevent deadlocks when stdin pipes remain open or get swallowed by PowerShell wrappers on Windows [hooks/ponytail-mode-tracker.js:148-155]() [hooks/ponytail-subagent.js:77-77]() [tests/hooks-windows.test.js:88-107]().
- **Marketplace Compliance**: The `commandWindows` field is omitted from hooks configuration to satisfy Claude.ai plugin marketplace schema validators, relying on cross-platform `node` and `${CLAUDE_PLUGIN_ROOT}` expansion instead [tests/hooks-windows.test.js:41-45]().

Sources:
- [hooks/claude-codex-hooks.json:1-41]()
- [hooks/ponytail-mode-tracker.js:148-155]()
- [hooks/ponytail-subagent.js:1-77]()
- [tests/hooks-windows.test.js:1-114]()

---

# Page: Hook Internals: Runtime, Config & Instructions

# Hook Internals: Runtime, Config & Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/ponytail-activate.js](hooks/ponytail-activate.js)
- [hooks/ponytail-config.js](hooks/ponytail-config.js)
- [hooks/ponytail-instructions.js](hooks/ponytail-instructions.js)
- [hooks/ponytail-runtime.js](hooks/ponytail-runtime.js)
- [pi-extension/index.js](pi-extension/index.js)
- [pi-extension/test/extension.test.js](pi-extension/test/extension.test.js)
- [pi-extension/test/helpers.test.js](pi-extension/test/helpers.test.js)
- [tests/hooks.test.js](tests/hooks.test.js)

</details>



This page provides a deep technical dive into the Node.js modules that power the Ponytail hook system. These modules handle state persistence, environment detection across multiple AI hosts, cross-platform configuration resolution, and dynamic instruction filtering based on the active intensity level.

## Runtime State & Environment Detection

The `ponytail-runtime.js` module serves as the core execution layer for hooks, managing host environment detection (Claude Code, Codex, Copilot, Qoder, and Cursor), state path routing, and host-specific protocol generation [hooks/ponytail-runtime.js:1-144]().

### Environment Detection Logic
Ponytail detects its execution host by inspecting specific environment variables [hooks/ponytail-runtime.js:13-30](). This determines where the `.ponytail-active` state file lives and how output is formatted for `stdout`.
* **VS Code Copilot**: Identified by `COPILOT_PLUGIN_DATA` or via `CLAUDE_PLUGIN_ROOT` paths containing `.vscode` and `agent-plugins` [hooks/ponytail-runtime.js:13-20]().
* **Codex**: Identified when `PLUGIN_DATA` is present and it is not Copilot [hooks/ponytail-runtime.js:21-21]().
* **Qoder**: Identified when `QODER_SESSION_ID` is present [hooks/ponytail-runtime.js:22-22]().
* **Cursor**: Identified when `CURSOR_VERSION` is present (set exclusively by Cursor's hook environment builder) [hooks/ponytail-runtime.js:23-29]().
* **Native Claude Code**: Fallback when no other host markers match.

### State Persistence & Cursor Rule Interop
The active mode is tracked via the `.ponytail-active` file [hooks/ponytail-runtime.js:6-6](). State directory resolution maps directly to host conventions [hooks/ponytail-runtime.js:31-38]():
* **Claude Code**: `getClaudeDir()` (respecting `CLAUDE_CONFIG_DIR` or defaulting to `~/.claude`) [hooks/ponytail-config.js:71-74]().
* **Codex**: `$PLUGIN_DATA` [hooks/ponytail-runtime.js:32-32]().
* **Copilot**: `$COPILOT_PLUGIN_DATA` or fallback to `getClaudeDir()` [hooks/ponytail-runtime.js:35-35]().
* **Qoder**: `~/.qoder` [hooks/ponytail-runtime.js:36-36]().
* **Cursor**: `~/.cursor` [hooks/ponytail-runtime.js:37-37]().

In Cursor environments, if an always-on project rule (`.cursor/rules/ponytail.mdc`) is detected in the workspace via `cursorRulePath()`, the hook skips injecting duplicate instructions or modifying the active state file, instead returning a `cursorRuleNotice()` [hooks/ponytail-activate.js:41-51](), [hooks/ponytail-runtime.js:66-78]().

### Hook Output Protocol (`writeHookOutput`)
Communication with the host agent is performed through `writeHookOutput(event, mode, context)` [hooks/ponytail-runtime.js:80-131]():
* **Claude Code**: Outputs raw text for `SessionStart`, and JSON `hookSpecificOutput` for `SubagentStart` [hooks/ponytail-runtime.js:123-130]().
* **Codex**: Outputs JSON containing `systemMessage` (`PONYTAIL:<MODE>`) and `hookSpecificOutput` [hooks/ponytail-runtime.js:87-96]().
* **Copilot**: Outputs JSON `additionalContext` on `SessionStart`; ignores other events [hooks/ponytail-runtime.js:81-85]().
* **Qoder**: Outputs JSON `hookSpecificOutput` with `additionalContext` [hooks/ponytail-runtime.js:98-109]().
* **Cursor**: Outputs JSON with `additional_context` and sets `continue: true` on `UserPromptSubmit` [hooks/ponytail-runtime.js:111-121]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["Host Agent SessionStart"]
        NS2["Prompt Submission"]
    end

    subgraph "CodeEntitySpace"
        PR["ponytail-runtime.js"]
        HD["Environment Detection (isCodex, isCopilot, isQoder, isCursor)"]
        SM["setMode(mode)"]
        WHO["writeHookOutput(event, mode, context)"]
    end

    subgraph "StorageAndIO"
        SF[".ponytail-active State File"]
        SO["process.stdout JSON/Raw"]
    end

    NS1 --> PR
    NS2 --> PR
    PR --> HD
    HD --> SM
    SM --> SF
    PR --> WHO
    WHO --> SO
```
Sources: [hooks/ponytail-runtime.js:1-144](), [hooks/ponytail-activate.js:41-51]()

---

## Configuration Resolution Hierarchy

The `ponytail-config.js` module resolves default modes, validates intensity levels, handles configuration directory structures, and enforces shell safety rules [hooks/ponytail-config.js:1-169]().

### Mode Categories & Normalization
* `VALID_MODES`: `['off', 'lite', 'full', 'ultra', 'review']` [hooks/ponytail-config.js:17-17]().
* `RUNTIME_MODES`: `['off', 'lite', 'full', 'ultra']` (excludes `review`, which is session-only) [hooks/ponytail-config.js:18-18](), [hooks/ponytail-config.js:79-81]().
* Functions like `normalizeMode()`, `normalizeConfigMode()`, and `normalizePersistedMode()` sanitize inputs against these allowed lists [hooks/ponytail-config.js:20-34]().
* Deactivation is strictly guarded by `isDeactivationCommand(text)`, requiring exact phrase matches like `"stop ponytail"` or `"normal mode"` to prevent accidental deactivation during feature discussions [hooks/ponytail-config.js:40-43]().

### Default Mode Resolution Order
`getDefaultMode()` evaluates sources in sequence [hooks/ponytail-config.js:76-100]():
1. Environment variable `PONYTAIL_DEFAULT_MODE` (validated against `RUNTIME_MODES`) [hooks/ponytail-config.js:78-84]().
2. The `defaultMode` field in the platform configuration file (`config.json`) [hooks/ponytail-config.js:87-93]().
3. Hardcoded fallback `DEFAULT_MODE` (`'full'`) [hooks/ponytail-config.js:16-16](), [hooks/ponytail-config.js:98-99]().

### Cross-Platform Paths & Shell Safety
Configuration paths use `getConfigDir()` [hooks/ponytail-config.js:54-65]():
* **XDG Override**: `$XDG_CONFIG_HOME/ponytail/` [hooks/ponytail-config.js:55-57]().
* **Windows**: `%APPDATA%\ponytail\` [hooks/ponytail-config.js:58-63]().
* **macOS / Linux**: `~/.config/ponytail/` [hooks/ponytail-config.js:64-64]().

Additionally, `isShellSafe(p)` verifies that plugin install paths contain only allowed characters (`/^[A-Za-z0-9 _.\-:/\\~]+$/`) before embedding them into auto-generated shell command snippets [hooks/ponytail-config.js:50-52](), [tests/hooks.test.js:14-19]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["User Requests Default Mode Change"]
        N2["Shell Statusline Integration"]
    end

    subgraph "CodeEntitySpace"
        CFG["ponytail-config.js"]
        GDM["getDefaultMode()"]
        WDM["writeDefaultMode(mode)"]
        ISS["isShellSafe(p)"]
        NPM["normalizePersistedMode(mode)"]
    end

    subgraph "StorageAndIO"
        ENV["process.env.PONYTAIL_DEFAULT_MODE"]
        JSONCFG["config.json"]
    end

    N1 --> WDM
    WDM --> NPM
    NPM --> JSONCFG
    GDM --> ENV
    ENV -- "Unset" --> JSONCFG
    JSONCFG -- "Missing" --> FALLBACK["DEFAULT_MODE ('full')"]
    N2 --> ISS
    ISS --> ALLOWLIST["Regex Allowlist Check"]
```
Sources: [hooks/ponytail-config.js:1-169](), [tests/hooks.test.js:14-19]()

---

## Instruction Filtering & Injection

The `ponytail-instructions.js` module dynamically compiles system prompt instructions from the canonical `SKILL.md` document based on the active intensity level [hooks/ponytail-instructions.js:1-98]().

### Filtering Mechanics
`filterSkillBodyForMode(body, mode)` strips frontmatter and processes line-by-line [hooks/ponytail-instructions.js:11-41]():
* Intensity table rows (`| **lite** | ...`) are filtered to match `effectiveMode` [hooks/ponytail-instructions.js:22-26]().
* Worked examples (`- lite: "..."`) are matched via regular expressions to ensure mode-specific examples are isolated while generic rule bullets containing colons survive verbatim [hooks/ponytail-instructions.js:32-36]().

### Instruction Assembly Flow
`getPonytailInstructions(mode)` coordinates the output [hooks/ponytail-instructions.js:77-92]():
1. Normalizes the mode via `normalizePersistedMode()` [hooks/ponytail-instructions.js:78-78]().
2. Checks `INDEPENDENT_MODES` (e.g., `review`), returning a specialized skill pointer if matched [hooks/ponytail-instructions.js:80-82]().
3. Reads `skills/ponytail/SKILL.md` and filters it [hooks/ponytail-instructions.js:86-88]().
4. Falls back to `getFallbackInstructions(effectiveMode)` if file reads fail [hooks/ponytail-instructions.js:89-91]().

Sources: [hooks/ponytail-instructions.js:1-98](), [pi-extension/test/helpers.test.js:106-151]()

---

# Page: Statusline Integration

# Statusline Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/ponytail-activate.js](hooks/ponytail-activate.js)
- [hooks/ponytail-runtime.js](hooks/ponytail-runtime.js)
- [hooks/ponytail-statusline.ps1](hooks/ponytail-statusline.ps1)
- [hooks/ponytail-statusline.sh](hooks/ponytail-statusline.sh)
- [tests/hooks.test.js](tests/hooks.test.js)

</details>



The Statusline Integration provides real-time visual feedback within the terminal, indicating whether Ponytail is active and which intensity mode is currently engaged. This is achieved through a decoupled architecture involving a filesystem flag, platform-specific shell scripts, and a configuration nudge mechanism within the Claude Code lifecycle.

## Architectural Overview

The integration relies on a flag file pattern to communicate state between the Node.js plugin runtime and the shell environment. Because the statusline in Claude Code executes as a separate shell command, it cannot directly access the plugin's memory space.

### Data Flow: Activation to Display

1.  **Activation**: When a session starts, `hooks/ponytail-activate.js` determines the active mode via `getDefaultMode()` [hooks/ponytail-activate.js:28]().
2.  **Persistence**: The `setMode()` function (imported from `hooks/ponytail-runtime.js`) writes the mode string to a hidden file named `.ponytail-active` [hooks/ponytail-runtime.js:41-44]().
3.  **Execution**: The terminal UI periodically executes the command defined in the `statusLine` setting of `settings.json`.
4.  **Detection**: The script (`hooks/ponytail-statusline.sh` or `hooks/ponytail-statusline.ps1`) checks for the existence of the flag file [hooks/ponytail-statusline.sh:4]()[hooks/ponytail-statusline.ps1:4]().
5.  **Rendering**: If present, the script reads the mode and prints a colorized ANSI badge (e.g., `[PONYTAIL:ULTRA]`) [hooks/ponytail-statusline.sh:14-18]()[hooks/ponytail-statusline.ps1:19-24]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Start["Session Start Event"]
        NL_Render["Status Badge Rendering in Terminal UI"]
    end
    subgraph "Code Entity Space"
        PA["hooks/ponytail-activate.js"] -->|calls setMode| PR["hooks/ponytail-runtime.js"]
        PR -->|writes state| Flag[".ponytail-active"]
        UI["Terminal UI"] -->|executes| ScriptSh["hooks/ponytail-statusline.sh"]
        UI -->|executes| ScriptPs["hooks/ponytail-statusline.ps1"]
        ScriptSh -->|reads| Flag
        ScriptPs -->|reads| Flag
    end
    NL_Start --> PA
    NL_Render --> UI
```

Sources:
- [hooks/ponytail-activate.js:25-29]()
- [hooks/ponytail-runtime.js:41-44]()
- [hooks/ponytail-statusline.sh:1-18]()
- [hooks/ponytail-statusline.ps1:1-24]()

### Component Map

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Flag File** | `.ponytail-active` | The source of truth for the current session's mode, located in the Claude config directory [hooks/ponytail-runtime.js:6]() |
| **Activator** | `hooks/ponytail-activate.js` | Manages the creation and initial state of the flag during `SessionStart` [hooks/ponytail-activate.js:5-7]() |
| **Unix Script** | `hooks/ponytail-statusline.sh` | Bash script for macOS/Linux statusline rendering [hooks/ponytail-statusline.sh:1]() |
| **Windows Script** | `hooks/ponytail-statusline.ps1` | PowerShell script for Windows statusline rendering [hooks/ponytail-statusline.ps1:1]() |
| **Nudge Logic** | `hooks/ponytail-activate.js` | Detects missing configuration and prompts the user [hooks/ponytail-activate.js:63-106]() |
| **Config Resolver**| `hooks/ponytail-config.js` | Provides directory paths and shell-safety checks [hooks/ponytail-config.js:14]() |

Sources:
- [hooks/ponytail-activate.js:5-7]()
- [hooks/ponytail-activate.js:63-106]()
- [hooks/ponytail-runtime.js:6]()
- [hooks/ponytail-config.js:14]()
- [hooks/ponytail-statusline.sh:1]()
- [hooks/ponytail-statusline.ps1:1]()

## The Flag File Mechanism

The flag file acts as the bridge between the AI agent's internal state and the user's terminal interface.

### State Transitions

The lifecycle of the `.ponytail-active` file is managed by `hooks/ponytail-activate.js` and `hooks/ponytail-runtime.js`.

- **Creation**: On `SessionStart`, if the mode is not `off`, `setMode(mode)` is invoked [hooks/ponytail-activate.js:54-55]().
- **Content**: The file contains a single string representing the active mode (e.g., `lite`, `full`, `ultra`) [hooks/ponytail-runtime.js:43]().
- **Path Resolution**: The location is determined by `getClaudeDir()` or plugin data roots, respecting `CLAUDE_CONFIG_DIR` [hooks/ponytail-runtime.js:31-37]()[hooks/ponytail-statusline.sh:3]()[hooks/ponytail-statusline.ps1:2]().
- **Cleanup**: If the mode is `off`, `clearMode()` removes the flag file [hooks/ponytail-activate.js:31-36]()[hooks/ponytail-runtime.js:46-48]().

### Visual Feedback Logic
The statusline scripts apply specific formatting based on the content of the flag file:
- **Default/Full**: If the mode is empty or `full`, the badge is simplified to `[PONYTAIL]` [hooks/ponytail-statusline.sh:14-15]()[hooks/ponytail-statusline.ps1:19-20]().
- **Specific Modes**: For other modes, the badge includes a suffix (e.g., `[PONYTAIL:ULTRA]`) [hooks/ponytail-statusline.sh:16-18]()[hooks/ponytail-statusline.ps1:21-24]().
- **Coloring**: Both scripts use color `108` (green) for standard modes and `173` (amber) for `ultra` to provide a visual cue for high intensity [hooks/ponytail-statusline.sh:11-12]()[hooks/ponytail-statusline.ps1:15-18]().

Sources:
- [hooks/ponytail-activate.js:31-55]()
- [hooks/ponytail-runtime.js:31-48]()
- [hooks/ponytail-statusline.sh:3-18]()
- [hooks/ponytail-statusline.ps1:2-24]()

## Statusline Scripts

### Unix (Bash) Implementation
The Bash script uses standard utilities (`head`, `tr`) to read and sanitize the mode string. It respects `CLAUDE_CONFIG_DIR` for flag lookup [hooks/ponytail-statusline.sh:3-6]().

**Logic Flow: Unix Statusline**
```mermaid
graph TD
    subgraph "hooks/ponytail-statusline.sh"
    Start["start"] --> A["Check if $CLAUDE_CONFIG_DIR or $HOME/.claude/.ponytail-active exists"]
    A -->|No| B["exit 0"]
    A -->|Yes| C["Read first line via 'head' and trim via 'tr'"]
    C --> D{Is mode 'ultra'?}
    D -->|Yes| E["Set color to 173 (Amber)"]
    D -->|No| F["Set color to 108 (Green)"]
    E --> G{Is mode empty or 'full'?}
    F --> G
    G -->|Yes| H["printf '[PONYTAIL]'"]
    G -->|No| I["printf '[PONYTAIL:MODE]' (Uppercase)"]
    end
```
Sources:
- [hooks/ponytail-statusline.sh:1-18]()

### Windows (PowerShell) Implementation
The PowerShell script performs identical logic using `Get-Content` and `.ToUpperInvariant()`. It explicitly handles the `CLAUDE_CONFIG_DIR` override [hooks/ponytail-statusline.ps1:1-13]().

**Logic Flow: Windows Statusline**
```mermaid
graph TD
    subgraph "hooks/ponytail-statusline.ps1"
    Start["start"] --> A["Resolve $ClaudeDir using $env:CLAUDE_CONFIG_DIR or $HOME"]
    A --> B{Test-Path .ponytail-active?}
    B -->|No| C["exit 0"]
    B -->|Yes| D["Get-Content | Select-Object -First 1"]
    D --> E{Is mode 'ultra'?}
    E -->|Yes| F["$Color = 173"]
    E -->|No| G["$Color = 108"]
    F --> H{Mode is empty or 'full'?}
    G --> H
    H -->|Yes| I["Console::Write '[PONYTAIL]'"]
    H -->|No| J["Console::Write '[PONYTAIL:SUFFIX]'"]
    end
```
Sources:
- [hooks/ponytail-statusline.ps1:1-24]()

## Setup Nudge Mechanism

Because Claude Code requires a manual entry in `settings.json` to enable the statusline, Ponytail includes an automated nudge mechanism to assist users with configuration.

### Configuration Detection & One-Time Nudging
During `SessionStart`, `hooks/ponytail-activate.js` inspects the user's Claude settings file:
1. Locates `settings.json` via `getClaudeDir()` [hooks/ponytail-activate.js:25-26]().
2. Parses the JSON (stripping UTF-8 BOM if present) and checks for the presence of the `statusLine` key [hooks/ponytail-activate.js:65-73]().
3. Ensures the nudge is shown at most once by creating a `.ponytail-statusline-nudged` marker flag [hooks/ponytail-activate.js:75-80]().

### Path Safety and Nudge Prompt Generation
If `statusLine` is missing, the script generates a setup instruction. To prevent shell injection vulnerabilities, `isShellSafe()` validates the plugin's installation path before embedding it in a command snippet [hooks/ponytail-activate.js:84]()[hooks/ponytail-config.js:14]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Detect["Missing Statusline Configuration Detection"]
        NL_Nudge["One-Time Setup Prompt Injection"]
    end
    subgraph "Code Entity Space"
        PA["hooks/ponytail-activate.js"] -->|reads settings| Settings["settings.json"]
        PA -->|checks safety| Config["hooks/ponytail-config.js:isShellSafe"]
        PA -->|creates flag| NudgeFlag[".ponytail-statusline-nudged"]
        Config -->|validates| ScriptPath["hooks/ponytail-statusline.sh/ps1"]
        PA -->|emits instruction| Output["writeHookOutput()"]
    end
    NL_Detect --> PA
    NL_Nudge --> Output
```

Sources:
- [hooks/ponytail-activate.js:25-26]()
- [hooks/ponytail-activate.js:63-109]()
- [hooks/ponytail-config.js:14]()
- [tests/hooks.test.js:171]()

- **Safe Paths**: The script provides a ready-to-copy JSON snippet including the platform-specific execution command [hooks/ponytail-activate.js:85-89]().
- **Unsafe Paths**: If the path contains metacharacters, the script instructs the user to configure the path manually for security [hooks/ponytail-activate.js:96-105]().

| Platform | Command Construction |
| :--- | :--- |
| **Windows** | `powershell -ExecutionPolicy Bypass -File "..."` [hooks/ponytail-activate.js:85-86]() |
| **Unix** | `bash "..."` [hooks/ponytail-activate.js:87]() |

Sources:
- [hooks/ponytail-activate.js:85-105]()

## Settings Configuration

To manually enable the integration, the following structure must be present in the Claude settings file (`~/.claude/settings.json`). The `hooks/ponytail-activate.js` script handles absolute path resolution and escaping automatically when generating the nudge [hooks/ponytail-activate.js:85-94]().

**Statusline Configuration Schema**
| Field | Type | Description |
| :--- | :--- | :--- |
| `statusLine` | Object | Root configuration for terminal status badges. |
| `statusLine.type` | String | Must be `"command"` for script-based badges. |
| `statusLine.command` | String | The shell command to execute (e.g., `bash "/path/to/script.sh"`). |

Sources:
- [hooks/ponytail-activate.js:85-94]()

---

# Page: Windows & Cross-Platform Compatibility

# Windows & Cross-Platform Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/claude-codex-hooks.json](hooks/claude-codex-hooks.json)
- [hooks/ponytail-subagent.js](hooks/ponytail-subagent.js)
- [tests/hooks-windows.test.js](tests/hooks-windows.test.js)

</details>



## Purpose and Scope
This document specifies the technical architecture and guarantees ensuring Ponytail's lifecycle hooks run reliably across heterogeneous host environments, including Windows (PowerShell 5.1 and modern PowerShell Core), macOS, and Linux. It covers marketplace schema restrictions, shell-agnostic command formatting, stdin deadlock prevention, BOM stripping for piped payloads, and the automated test suite enforcing these rules.

---

## 1. Marketplace Schema Constraints (`commandWindows`)
The Claude.ai plugin marketplace validator enforces strict schema checks on plugin manifest and hook definitions. Specifically, platform-specific override fields like `commandWindows` are not permitted in the shared schema [tests/hooks-windows.test.js:4-5](). 

To comply with this constraint while supporting Windows environments:
- The `commandWindows` property is completely omitted from hook configuration definitions [tests/hooks-windows.test.js:41-45]().
- The shared `command` field utilizes `${CLAUDE_PLUGIN_ROOT}`, which host runtimes (such as Claude Code and VS Code Copilot) expand prior to passing execution to the underlying shell [tests/hooks-windows.test.js:36-40]().
- Host configurations are centralized within `hooks/claude-codex-hooks.json` and referenced uniformly by host manifests [tests/hooks-windows.test.js:109-114]().

```mermaid
graph TD
    A["PluginManifest"] -->|"References"| B["claude-codex-hooks.json"]
    B -->|"DefinesHook"| C["CommandEntry"]
    C -->|"OmitsField"| D["commandWindows"]
    C -->|"UsesPath"| E["CLAUDE_PLUGIN_ROOT"]
```
*Sources: `tests/hooks-windows.test.js`, `hooks/claude-codex-hooks.json`*

---

## 2. Shell-Agnostic Hook Commands & Bashism Restrictions
On Windows hosts, containerized or native IDE extensions (such as VS Code Copilot and Claude Code launched via Git Bash) frequently execute hook commands through PowerShell regardless of manifest configurations [tests/hooks-windows.test.js:57-62](). 

Consequently, hooks must avoid all POSIX-only shell syntax and bashisms:
- **No `exec` prefix**: Using `exec node ...` results in a `CommandNotFoundException` under PowerShell because `exec` is a bash/zsh builtin [tests/hooks-windows.test.js:57-65](). Commands must invoke `node` directly [tests/hooks-windows.test.js:73]().
- **No POSIX guards**: Expressions utilizing `command -v`, conditional chains (`&&`, `||`), null redirection (`>/dev/null`), or file descriptor merging (`2>&1`) are blocked [tests/hooks-windows.test.js:22-23, 47-55]().

```mermaid
graph TD
    A["HookExecutionRuntime"] -->|"SpawnsCommand"| B["claude-codex-hooks.json"]
    B -->|"EvaluatesCommand"| C["NodeDirectInvocation"]
    C -->|"RejectsBashism"| D["execPrefix"]
    C -->|"RejectsGuard"| E["POSIXGuardSyntax"]
```
*Sources: `tests/hooks-windows.test.js`, `hooks/claude-codex-hooks.json`*

---

## 3. Stdin Self-Exit Guards & Deadlock Prevention
Under Windows PowerShell, conditional wrappers (such as `if {}` blocks) can occasionally swallow piped JSON streams supplied to lifecycle hooks, causing the `stdin` `'end'` event to never fire [tests/hooks-windows.test.js:88-91](). 

To prevent complete session freezes, hooks implement defensive self-exit guards:
- Asynchronous streams rely on a strict timeout (`setTimeout` unreferenced) that forces completion or exit [hooks/ponytail-subagent.js:75-77]().
- Error listeners on `process.stdin` catch pipe failures and trigger fallback execution flows [hooks/ponytail-subagent.js:76]().

```mermaid
graph TD
    A["SubagentStartHook"] -->|"SpawnsNodeProcess"| B["ponytail-subagent.js"]
    B -->|"ListensStdin"| C["ProcessStdinStream"]
    C -->|"TriggersTimeout"| D["UnrefTimerFallback"]
    D -->|"ForcesExit"| E["ProcessExitZero"]
```
*Sources: `tests/hooks-windows.test.js`, `hooks/ponytail-subagent.js`*

---

## 4. BOM Stripping for Piped JSON Payloads
Certain Windows shells and text redirection utilities prepend a UTF-8 Byte Order Mark (`\uFEFF`) to data piped across process boundaries. When parsing hook input payloads (such as `agent_type` structures in subagent initialization), the presence of this invisible character causes `JSON.parse` to throw syntax exceptions [hooks/ponytail-subagent.js:61-64]().

To resolve this, input buffers are sanitized prior to parsing:
```javascript
agentType = String(JSON.parse(input.replace(/^\uFEFF/, '')).agent_type || '').trim();
```
*Sources: `hooks/ponytail-subagent.js`*

---

## 5. The `hooks-windows` Test Suite
Regression testing for cross-platform compliance is codified in `tests/hooks-windows.test.js` [tests/hooks-windows.test.js:1-114](). The test suite executes the following assertions:
1. **Marketplace Validation**: Verifies that `commandWindows` is absent from all hooks defined in `hooks/claude-codex-hooks.json` [tests/hooks-windows.test.js:41-45]().
2. **POSIX Guard Check**: Ensures shared commands contain no banned guard syntax (`command -v`, `&&`, `||`, `>/dev/null`, `2>&1`) [tests/hooks-windows.test.js:47-55]().
3. **Shell Agnosticism**: Validates that no command uses the `exec` prefix and all commands invoke `node` directly [tests/hooks-windows.test.js:66-76]().
4. **Script Resolution**: Confirms every hook command references an existing script inside `hooks/` [tests/hooks-windows.test.js:78-86]().
5. **Deadlock Safety**: Spawns `ponytail-mode-tracker.js` with an open, unwritten pipe to guarantee the process self-exits rather than hanging the test harness or session [tests/hooks-windows.test.js:92-107]().
6. **Manifest Bindings**: Verifies host manifests point to the shared hook configuration file [tests/hooks-windows.test.js:109-114]().

*Sources: `tests/hooks-windows.test.js`, `hooks/claude-codex-hooks.json`, `hooks/ponytail-subagent.js`*

---

# Page: Host Integrations & Adapters

# Host Integrations & Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-portability.md](docs/agent-portability.md)
- [package.json](package.json)

</details>



This section provides an overview of Ponytail's non-Claude host integrations, including the Pi extension, OpenCode plugin, Model Context Protocol (MCP) server, Cursor hooks, and the suite of thin adapters for Gemini, Copilot, Grok, Qoder, Devin, Hermes, and OpenClaw. Ponytail is designed as a portable ruleset, allowing its core behavior to adapt across diverse AI agent environments via lightweight host-specific bindings [docs/agent-portability.md:1-49]().

### System Integration Overview

The integrations bridge host-specific APIs to the shared Ponytail core. They handle two primary responsibilities: instruction injection (appending the ruleset to the system prompt) and mode persistence (tracking whether the agent is in `lite`, `full`, `ultra`, or `off` mode).

**Cross-Platform Integration Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        [USER_CMD] --> ["User: /ponytail ultra"]
        [USER_DEACT] --> ["User: 'normal mode'"]
    end

    subgraph "Pi Agent pi-extension/"
        [PI_EXT] --> ["ponytailExtension(pi)"]
        [PI_EV] --> ["pi.on('before_agent_start')"]
        [PI_STORE] --> ["pi.appendEntry('ponytail-mode')"]
        [PI_UI] --> ["pi.ui.setStatus()"]
    end

    subgraph "OpenCode .opencode/"
        [OC_PLUG] --> ["ponytail.mjs"]
        [OC_HOOK] --> ["experimental.chat.system.transform"]
        [OC_STATE] --> ["~/.config/opencode/.ponytail-active"]
    end

    subgraph "Code Entity Space hooks/"
        [CFG] --> ["ponytail-config.js"]
        [INST] --> ["ponytail-instructions.js"]
    end

    [USER_CMD] --> [PI_EXT]
    [USER_CMD] --> [OC_PLUG]
    [USER_DEACT] --> [PI_EXT]
    
    [PI_EXT] -- "normalizeMode()" --> [CFG]
    [OC_PLUG] -- "normalizePersistedMode()" --> [CFG]
    
    [PI_EV] -- "getPonytailInstructions()" --> [INST]
    [OC_HOOK] -- "getPonytailInstructions()" --> [INST]

    [PI_EXT] --> [PI_STORE]
    [PI_EXT] --> [PI_UI]
    [OC_PLUG] --> [OC_STATE]
```
Sources: [pi-extension/index.js:63-211](), [.opencode/plugins/ponytail.mjs:46-98](), [pi-extension/index.js:4-14](), [hooks/ponytail-config.js:20-34]()

---

### Pi Agent Extension & Tests

The Pi Agent Extension (located in `pi-extension/`) provides a native integration for the Pi agent environment. It uses `pi.registerCommand` to expose the Ponytail interface and `pi.on` to hook into the session lifecycle [docs/agent-portability.md:15]().

*   **Command Registration**: Registers `/ponytail`, `/ponytail-review`, `/ponytail-help`, `/ponytail-audit`, `/ponytail-debt`, and `/ponytail-gain` [pi-extension/index.js:114-172]().
*   **Session Persistence**: Uses `pi.appendEntry` with a `customType: "ponytail-mode"` to store active mode state directly in the conversation branch [pi-extension/index.js:96-96]().
*   **Status Bar**: Implements a `syncStatus` function using `ctx.ui.setStatus` to display the active mode and activity indicators in the Pi UI [pi-extension/index.js:71-89]().
*   **Test Suite**: Validates command delegation, helper utilities, and session restoration routines (`pi-extension/test/`) [pi-extension/test/extension.test.js:61-121]().

For details, see [Pi Extension API & Command Registration](#4.1) and [Pi Extension Tests](#4.2).
Sources: [pi-extension/index.js:24-37](), [pi-extension/index.js:63-211](), [pi-extension/test/extension.test.js:61-121]()

---

### OpenCode Plugin

The OpenCode plugin (located in `.opencode/plugins/ponytail.mjs`) is an ESM-based server plugin integrating Ponytail into the OpenCode development environment [docs/agent-portability.md:14]().

*   **Instruction Injection**: Uses the `experimental.chat.system.transform` hook to append the ruleset to every chat turn [.opencode/plugins/ponytail.mjs:74-83]().
*   **State Management**: Persists active modes to a local file at `~/.config/opencode/.ponytail-active` [.opencode/plugins/ponytail.mjs:27-31]().
*   **Skill Discovery**: The `config` hook registers the `skills/` directory relative to the plugin file and parses markdown command files via `parseCommandFile` [.opencode/plugins/ponytail.mjs:55-71]().
*   **Command Interception**: Uses `command.execute.before` to intercept `/ponytail <mode>` calls before chat turns [.opencode/plugins/ponytail.mjs:89-97]().

For details, see [OpenCode Plugin](#4.3).
Sources: [.opencode/plugins/ponytail.mjs:1-99](), [opencode.json:1-4](), [.opencode/plugins/ponytail-frontmatter.cjs:13-21]()

---

### Model Context Protocol (MCP) Server

The `ponytail-mcp/` directory houses a Model Context Protocol server enabling MCP-compatible hosts to access Ponytail instructions as tools or prompts.

*   **Tools & Prompts**: Exposes `ponytail_instructions` as a read-only tool returning structured rulesets, alongside a `ponytail` prompt wrapper.
*   **Shared Logic**: Reuses `ponytail-config.js` and `ponytail-instructions.js` for consistent mode resolution and content generation.

For details, see [MCP Server (ponytail-mcp)](#4.4).
Sources: [pi-extension/index.js:14-15](), [hooks/ponytail-config.js:76-100]()

---

### Cursor Hooks Adapter

The Cursor hooks adapter integrates Ponytail into Cursor via native hook bindings [docs/agent-portability.md:18]().

*   **Installer Script**: `scripts/cursor-hooks.js` provides `install` and `uninstall` commands, performing JSON merges, `PONYTAIL_DIR` substitutions, and shell-safety checks [docs/agent-portability.md:18]().
*   **Lifecycle Flow**: Manages `sessionStart` (default-level ruleset injection via `additional_context`) and `beforeSubmitPrompt` (`/ponytail` level tracking) [docs/agent-portability.md:18]().
*   **Deference & Verification**: Integrates with `.cursor/rules/ponytail.mdc` and is validated via tests and documentation [docs/agent-portability.md:18]().

For details, see [Cursor Hooks Adapter](#4.5).
Sources: [docs/agent-portability.md:18]()

---

### Gemini, Copilot, Grok, Qoder, Devin & Hermes Adapters

Ponytail provides a collection of thin adapters for various agent runtimes:

*   **Gemini CLI**: Uses `gemini-extension.json` with `contextFileName` pointing at `AGENTS.md` alongside reusable command TOMLs [docs/agent-portability.md:17]().
*   **GitHub Copilot**: Supported via `.github/plugin` and `copilot-hooks.json`, falling back to standard instruction files when necessary [docs/agent-portability.md:22]().
*   **Grok Build**: Uses root `plugin.json` and `.grok-plugin/marketplace.json` for manual installation and activation [docs/agent-portability.md:13]().
*   **Qoder**: Combines `.qoder/rules/ponytail.md`, `.qoder-plugin/plugin.json`, and `hooks/qoder-hooks.json` for prompt injection and subagent handling [docs/agent-portability.md:31]().
*   **Devin**: Leverages `.devin-plugin` manifests [docs/agent-portability.md:16]().
*   **Hermes Agent**: Uses Python-based entry points (`plugin.yaml`, `__init__.py`) to inject active modes and map gateway skill commands [docs/agent-portability.md:16]().

For details, see [Gemini, Copilot, Grok, Qoder, Devin & Hermes Adapters](#4.6).
Sources: [docs/agent-portability.md:13-33]()

---

### OpenClaw Skills Package

The `.openclaw/skills/` package distributes Ponytail skills for OpenClaw [package.json:24-36]().

*   **Generation & Publication**: Built via `build-openclaw-skills.js` and published using `publish-openclaw-skills.js` [package.json:37-47]().
*   **Validation**: Validated using `openclaw-skills.test.js` to ensure frontmatter requirements and formatting standards are strictly met.

For details, see [OpenClaw Skills Package](#4.7).
Sources: [package.json:24-47]()

**Host Adapter Flow Architecture**
```mermaid
graph TD
    subgraph "Host Environments"
        [PI] --> ["pi-extension/"]
        [OC] --> [".opencode/"]
        [CUR] --> ["scripts/cursor-hooks.js"]
        [QOD] --> [".qoder-plugin/"]
        [OTH] --> ["gemini-extension.json / plugin.yaml"]
    end

    subgraph "Shared Core Artifacts"
        [SKILLS] --> ["skills/"]
        [HOOKS] --> ["hooks/ponytail-config.js"]
        [INST] --> ["hooks/ponytail-instructions.js"]
    end

    [PI] --> [SKILLS]
    [OC] --> [SKILLS]
    [CUR] --> [HOOKS]
    [QOD] --> [SKILLS]
    [OTH] --> [SKILLS]
    
    [HOOKS] --> [INST]
```
Sources: [docs/agent-portability.md:3-40](), [package.json:24-36]()

---

## Child Pages
*   [Pi Extension API & Command Registration](#4.1) — The `ponytailExtension(pi)` default export, command registrations, mode resolution, system-prompt injection, status bar rendering, and deactivation listener.
*   [Pi Extension Tests](#4.2) — Covers `pi-extension/test/` test suite and verification logic.
*   [OpenCode Plugin](#4.3) — Documents `.opencode/plugins/ponytail.mjs`, hooks, parsers, and test suite.
*   [MCP Server (ponytail-mcp)](#4.4) — The Model Context Protocol server tools, prompts, and transport layer.
*   [Cursor Hooks Adapter](#4.5) — Documents `hooks/cursor-hooks.json`, installation scripts, flow, and tests.
*   [Gemini, Copilot, Grok, Qoder, Devin & Hermes Adapters](#4.6) — Thin adapter reference across remaining hosts and test suites.
*   [OpenClaw Skills Package](#4.7) — Generated skills package, frontmatter requirements, build/publish scripts, and validation tests.

---

# Page: Pi Extension API & Command Registration

# Pi Extension API & Command Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/ponytail-config.js](hooks/ponytail-config.js)
- [pi-extension/index.js](pi-extension/index.js)
- [pi-extension/package.json](pi-extension/package.json)
- [pi-extension/test/extension.test.js](pi-extension/test/extension.test.js)

</details>



This page details the implementation of the Pi agent extension for Ponytail. The extension provides a native integration layer that registers slash commands, manages session-specific state, and performs system-prompt injection to enforce the Ponytail philosophy within the Pi environment.

## Overview of the Pi Extension

The Pi extension is defined in `pi-extension/index.js` and serves as the bridge between the Pi agent's lifecycle events and the shared Ponytail logic. It utilizes a default export function `ponytailExtension(pi)` which interacts with the Pi Extension API to register commands and listeners [pi-extension/index.js:63-196]().

### Core Responsibilities
- **Command Registration**: Exposes `/ponytail`, `/ponytail-review`, `/ponytail-help`, `/ponytail-audit`, `/ponytail-debt`, and `/ponytail-gain` [pi-extension/index.js:114-172]().
- **Session Management**: Tracks the active mode across a conversation using `resolveSessionMode` [pi-extension/index.js:24-37]().
- **Instruction Injection**: Injects instructions into the agent's system prompt during the `before_agent_start` event [pi-extension/index.js:194-196]().
- **Natural Language Deactivation**: Monitors user input to detect deactivation phrases like "normal mode" [pi-extension/index.js:174-181]().
- **Status Bar Integration**: Updates the Pi UI status bar with mode-specific icons (🌿, ⚡, 🔥) and activity indicators [pi-extension/index.js:71-89]().

Sources:
- [pi-extension/index.js:63-196]()

---

## Command Registration & Parsing

The extension registers commands using `pi.registerCommand`. The logic for interpreting arguments passed to `/ponytail` is encapsulated in `parsePonytailCommand`.

### The `/ponytail` Command
This command allows users to change the current session mode, update the global default mode, or check the current status.

| Argument | Action | Implementation Detail |
| :--- | :--- | :--- |
| *None* | Toggles mode | Sets to `full` if current is `off`, else uses `fallback` [pi-extension/index.js:43-45](). |
| `status` | Reports state | Displays current and default modes via `ctx.ui.notify` [pi-extension/index.js:119-122](). |
| `default <mode>` | Updates config | Calls `writeDefaultMode` to persist a new global default [pi-extension/index.js:124-138](). |
| `<mode>` | Session change | Updates `currentMode` and appends a `ponytail-mode` entry [pi-extension/index.js:140-143](). |

### Utility Skills (Aliases)
The commands `/ponytail-review`, `/ponytail-audit`, `/ponytail-debt`, `/ponytail-gain`, and `/ponytail-help` are registered as aliases. They use `sendAlias` to dispatch a `/skill:<name>` message to the agent, handling follow-up delivery if the agent is busy [pi-extension/index.js:101-112]().

### Helper Functions

#### `parsePonytailCommand(text, defaultMode)`
Normalizes input text and returns a command object (`type` and `mode`). It handles the logic for mapping user strings to validated modes via `normalizeMode` and `normalizeConfigMode` [pi-extension/index.js:39-59]().

#### `resolveSessionMode(entries, fallbackMode)`
Iterates through the session history (entries) from newest to oldest to find the last recorded `ponytail-mode` entry. This ensures that if a session is resumed, the agent remembers the user's last setting [pi-extension/index.js:24-37]().

### Command Mapping Diagram

The following diagram bridges the Natural Language commands entered by the user to the internal processing logic.

Title: "Command Logic Flow"
```mermaid
graph TD
    User["User Input"] -- "/ponytail ultra" --> RC["pi.registerCommand('ponytail')"]
    RC --> PPC["parsePonytailCommand()"]
    PPC -- "{type: 'set-mode', mode: 'ultra'}" --> SM["setMode('ultra')"]
    SM --> AE["pi.appendEntry('ponytail-mode', {mode: 'ultra'})"]
    SM --> UN["ctx.ui.notify()"]

    User -- "/ponytail-audit" --> RA["pi.registerCommand('ponytail-audit')"]
    RA --> SA["sendAlias('/skill:ponytail-audit')"]
    SA -- "if ctx.isIdle() == false" --> SUMF["pi.sendUserMessage(..., {deliverAs: 'followUp'})"]
    SA -- "else" --> SUM["pi.sendUserMessage()"]
```
Sources:
- [pi-extension/index.js:24-59]()
- [pi-extension/index.js:101-172]()

---

## System Prompt Injection

The extension enforces the "Lazy Senior Dev" persona by intercepting the agent's startup sequence. When the `before_agent_start` event fires, the extension retrieves the relevant instructions based on the `currentMode`.

### Prompt Assembly Logic
1.  **Check Activation**: If `currentMode` is `off`, the hook returns immediately without modification.
2.  **Retrieve Instructions**: Calls `getPonytailInstructions(currentMode)` from the shared instructions module [pi-extension/index.js:15]().
3.  **Append to System**: Concatenates the existing system prompt with the Ponytail-specific ruleset. It includes guards for missing events or empty base prompts to prevent prepending "undefined" strings [pi-extension/test/extension.test.js:84-105]().

### Instruction Filtering
The `getPonytailInstructions` function uses `filterSkillBodyForMode` to strip out rules and examples that do not apply to the current intensity level (`lite`, `full`, or `ultra`) [pi-extension/index.js:15-17]().

Title: "Prompt Injection Data Flow"
```mermaid
graph LR
    subgraph "hooks/ponytail-instructions.js"
        GP["getPonytailInstructions(mode)"]
        FS["filterSkillBodyForMode()"]
    end

    subgraph "pi-extension/index.js"
        BAS["pi.on('before_agent_start')"]
        CM["currentMode"]
    end

    CM --> GP
    FS --> GP
    GP -- "Filtered Instructions" --> BAS
    BAS -- "Modified systemPrompt" --> Agent["AI Agent Runtime"]
```
Sources:
- [pi-extension/index.js:15-17]()
- [pi-extension/test/extension.test.js:84-105]()

---

## Lifecycle & Event Listeners

The extension manages state transitions and UI updates through specific event listeners provided by the Pi API.

### Session Start
When a session begins, the extension initializes its configuration. It resolves the `configuredDefaultMode` using `getDefaultMode()` and then scans the session history via `resolveSessionMode` to set the `currentMode` [pi-extension/index.js:183-192]().

### Agent Activity
The `agent_start` listener toggles the `isActive` flag, which changes the status bar indicator from a hollow circle (`○`) to a solid dot (`●`) [pi-extension/index.js:194-196]().

### Input Monitoring (Deactivation)
The extension listens to the `input` event to allow for natural language deactivation. If the user types a command recognized by `isDeactivationCommand` (e.g., "normal mode"), the extension automatically sets the mode to `off` [pi-extension/index.js:174-181](). It ignores inputs where the source is "extension" to avoid infinite loops [pi-extension/index.js:175-175]().

Sources:
- [pi-extension/index.js:71-89]()
- [pi-extension/index.js:174-196]()
- [hooks/ponytail-config.js:40-43]()
- [pi-extension/test/extension.test.js:142-164]()

---

# Page: Pi Extension Tests

# Pi Extension Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/ponytail-config.js](hooks/ponytail-config.js)
- [hooks/ponytail-instructions.js](hooks/ponytail-instructions.js)
- [pi-extension/index.js](pi-extension/index.js)
- [pi-extension/test/extension.test.js](pi-extension/test/extension.test.js)
- [pi-extension/test/helpers.test.js](pi-extension/test/helpers.test.js)

</details>



The Pi extension test suite ensures the robust integration of Ponytail within the Pi agent environment. It verifies command registration, session lifecycle management, state persistence via session history, and the correct filtering of instructions based on active intensity levels.

## Test Suite Architecture

The test suite is divided into two primary files within `pi-extension/test/`: `extension.test.js`, which mocks the Pi environment to test the extension's integration logic, and `helpers.test.js`, which focuses on pure utility functions and state management.

### Data Flow and Mocking Strategy

The suite uses a harness to simulate the Pi extension host. This allows for asserting that events are registered and that the extension correctly interacts with the session manager and UI.

**Pi Harness Components:**
| Component | Description |
| :--- | :--- |
| `events` | A `Map` storing registered event handlers (e.g., `session_start`, `agent_start`). [pi-extension/test/extension.test.js:10-18]() |
| `commands` | A `Map` storing registered slash commands (e.g., `/ponytail`). [pi-extension/test/extension.test.js:11-21]() |
| `appendedEntries` | An array capturing data sent to `pi.appendEntry` for session persistence. [pi-extension/test/extension.test.js:12-24]() |
| `sentUserMessages` | An array capturing messages sent via `pi.sendUserMessage`. [pi-extension/test/extension.test.js:13-27]() |

**Pi Extension Test Harness Structure**
```mermaid
graph TD
    subgraph "TestHarness [pi-extension/test/extension.test.js]"
        PI["piObjectMock"]
        EVENTS["eventsMap"]
        CMDS["commandsMap"]
        ENTRIES["appendedEntriesArray"]
        MSGS["sentUserMessagesArray"]
    end

    subgraph "CodeUnderDevelopment [pi-extension/index.js]"
        EXT["ponytailExtension"]
        RES["resolveSessionMode"]
        PARSE["parsePonytailCommand"]
    end

    PI -- "on(name, handler)" --> EVENTS
    PI -- "registerCommand(name, opts)" --> CMDS
    PI -- "appendEntry(type, data)" --> ENTRIES
    PI -- "sendUserMessage(text)" --> MSGS
    EXT -- "CallsMethodsOn" --> PI
```
Sources: [pi-extension/test/extension.test.js:9-32](), [pi-extension/index.js:63-157]()

## Integration Tests (`extension.test.js`)

This file verifies the high-level behavior of the extension when interacting with the Pi agent lifecycle.

### Command Registration
The test verifies that the full suite of Ponytail commands is registered upon extension initialization: `ponytail`, `ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`, and `ponytail-review`.
Sources: [pi-extension/test/extension.test.js:61-65]()

### Session Lifecycle and Persistence
Ponytail for Pi uses the `sessionManager` to persist the active mode across session resumes. 
*   **Mode Updates:** When `/ponytail <mode>` is called, the extension appends a custom entry of type `ponytail-mode` to the session history via `pi.appendEntry`.
*   **Restoration:** Upon `session_start`, the extension retrieves entries using `ctx.sessionManager.getBranch()` or `getEntries()` and uses `resolveSessionMode` to restore the last active intensity level.
Sources: [pi-extension/index.js:96](), [pi-extension/index.js:183-192](), [pi-extension/test/extension.test.js:67-82](), [pi-extension/test/extension.test.js:107-121]()

### Skill Delegation
The suite verifies that skill alias commands (like `/ponytail-review`) correctly delegate to the underlying Pi skill system by sending a user message in the format `/skill:<name>` via `pi.sendUserMessage`.
Sources: [pi-extension/index.js:101-112](), [pi-extension/test/extension.test.js:123-140]()

### Instruction Injection
The `before_agent_start` event is tested to ensure that if a mode is active, the appropriate system instructions (retrieved via `getPonytailInstructions`) are injected into the agent's prompt. The suite also verifies guards against missing events or `systemPrompt` fields to prevent prepending "undefined" to the prompt.
Sources: [pi-extension/test/extension.test.js:79-105]()

### Deactivation Logic
The suite verifies that specific user input (e.g., "normal mode") triggers the deactivation of Ponytail via `isDeactivationCommand`, resulting in no instructions being injected in subsequent agent starts. It also confirms that conversational mentions of "normal mode" (e.g., "add a normal mode toggle") do not accidentally trigger deactivation.
Sources: [pi-extension/index.js:174-181](), [pi-extension/test/extension.test.js:142-164]()

### Status Bar Integration
The extension updates the Pi status bar using `ctx.ui.setStatus`. Tests verify that:
*   The status bar renders the current mode (e.g., `ULTRA`) and an activity indicator.
*   The indicator flips from dim (`○`) to active (`●`) when the `agent_start` event fires.
*   The status bar remains silent if the UI theme is missing.
Sources: [pi-extension/index.js:71-89](), [pi-extension/test/extension.test.js:166-183]()

Sources: [pi-extension/test/extension.test.js:1-183](), [pi-extension/index.js:63-209]()

## Helper Tests (`helpers.test.js`)

This file targets the logic-heavy utility functions exported by the Pi extension.

### Command Parsing
`parsePonytailCommand` is tested for various input scenarios:
*   **Bare Invocation:** Defaults to `full` if the current default is `off`.
*   **Subcommands:** Correctly identifies `status` and `default` (e.g., `default lite`).
*   **Validation:** Rejects `review` as a default mode because it is session-only.
Sources: [pi-extension/test/helpers.test.js:16-28]()

### Configuration Management
Tests for `readDefaultMode` and `writeDefaultMode` ensure that global defaults are correctly persisted to the filesystem using `XDG_CONFIG_HOME` logic. `readQuietStartup` is tested to ensure it respects the environment variable, config file, and default fallback in the correct priority order.
Sources: [pi-extension/test/helpers.test.js:51-104]()

### Instruction Filtering
`filterSkillBodyForMode` prunes the Ponytail instructions to only include content relevant to the active mode. The test verifies that:
*   Rows in tables matching other intensity levels are removed.
*   Example blocks tagged with other modes (e.g., `lite: "..."`) are stripped.
*   **Unquoted Bullet Guard:** Rule bullets that start with a mode name but are not quoted (e.g., `- Full: ...`) are preserved as they are prose, not mode-specific examples.
*   **Regression Guard:** Rule bullets containing colons (e.g., "No unrequested abstractions:") are NOT mistaken for mode labels and are preserved.
Sources: [pi-extension/test/helpers.test.js:106-151](), [hooks/ponytail-instructions.js:11-41]()

Sources: [pi-extension/test/helpers.test.js:1-151](), [hooks/ponytail-instructions.js:11-41]()

## Relationship to Shared Hook Tests

While the Pi extension tests focus on the Pi-specific API and session persistence, they relate to the global hook tests in `tests/hooks.test.js`.

**Comparison of Test Scopes**
```mermaid
graph LR
    subgraph "tests/hooks.test.js"
        HT["HookCompatibilityTests"]
        HT_1["ponytailActivateJs"]
        HT_2["ponytailModeTrackerJs"]
        HT_3["FilesystemStateDotPonytailActive"]
    end

    subgraph "pi-extension/test/"
        PT["PiExtensionTests"]
        PT_1["SessionHistoryPersistence"]
        PT_2["PiCommandRegistry"]
        PT_3["InstructionFilteringSkillMd"]
    end

    HT_3 -. "ParallelLogic" .-> PT_1
    HT_2 -. "SharedLogic" .-> PT_2
    HT_1 -. "SharedLogic" .-> PT_3
```
Sources: [pi-extension/test/extension.test.js:1-183](), [pi-extension/index.js:1-209]()

The `tests/hooks.test.js` suite verifies the Node.js scripts used by Claude Code and Codex. The Pi extension tests complement this by ensuring the same logic (mode resolution and instruction filtering) works within the unique constraints of the Pi Extension API, which relies on an in-memory session manager and `appendEntry` calls rather than purely on the filesystem for session-local state.

Sources: [pi-extension/test/extension.test.js:1-183](), [pi-extension/index.js:1-209]()

---

# Page: OpenCode Plugin

# OpenCode Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.opencode/plugins/ponytail-frontmatter.cjs](.opencode/plugins/ponytail-frontmatter.cjs)
- [.opencode/plugins/ponytail.mjs](.opencode/plugins/ponytail.mjs)
- [opencode.json](opencode.json)
- [tests/opencode-plugin.test.js](tests/opencode-plugin.test.js)

</details>



The OpenCode plugin provides a seamless integration of the Ponytail ruleset into the [OpenCode](https://opencode.ai) environment. It serves as a server-side plugin that manages state persistence for the active Ponytail mode and ensures that the appropriate instructions are injected into every chat interaction. By leveraging shared logic from the `hooks/` directory, it maintains parity with other supported hosts like Claude Code and Codex.

## Plugin Architecture

The plugin is implemented as an ES module located at [.opencode/plugins/ponytail.mjs:1-99](). It interfaces with the OpenCode host through a set of lifecycle hooks and configuration overrides.

### Entry Point and Registration
The plugin is registered via the `opencode.json` manifest file [opencode.json:1-4](). OpenCode loads the default export from the `.mjs` file, which initializes the plugin hooks [.opencode/plugins/ponytail.mjs:46-99]().

### Data Flow and Lifecycle Hooks
The plugin operates through three primary mechanisms:

1.  **Configuration (`config` hook)**: Registers the local `skills/` directory and dynamically discovers slash commands by parsing `.md` files in the `.opencode/command/` directory using the `parseCommandFile` utility [.opencode/plugins/ponytail.mjs:55-71]().
2.  **System Transformation (`experimental.chat.system.transform`)**: Injects the Ponytail ruleset into the system prompt for every turn of the conversation, provided the mode is not set to `off` [.opencode/plugins/ponytail.mjs:74-83](). It handles existing system prompts by appending to the last entry to maintain compatibility with models like Qwen [.opencode/plugins/ponytail.mjs:78-82]().
3.  **Command Interception (`command.execute.before`)**: Captures `/ponytail <level>` commands to update the persistent state before the next interaction occurs [.opencode/plugins/ponytail.mjs:89-97]().

### State Management
Unlike other hosts that might use project-local flag files, the OpenCode plugin stores the active mode in the user's configuration directory to maintain session continuity. The state is stored at:
`~/.config/opencode/.ponytail-active` (or `$XDG_CONFIG_HOME/opencode/.ponytail-active`) [.opencode/plugins/ponytail.mjs:27-31]().

| Function | Purpose |
| :--- | :--- |
| `readMode()` | Reads the mode from the state file, falling back to `getDefaultMode()` if the file is missing or invalid [.opencode/plugins/ponytail.mjs:33-39](). |
| `writeMode(mode)` | Persists the selected mode (e.g., `lite`, `full`, `ultra`, `off`) to the filesystem [.opencode/plugins/ponytail.mjs:41-44](). |

Sources: [.opencode/plugins/ponytail.mjs:1-99](), [opencode.json:1-4]()

## Component Interaction Diagram

The following diagram illustrates how the OpenCode plugin bridges the Natural Language Space (user commands) to the Code Entity Space (instruction builders and state files).

**OpenCode Integration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input: /ponytail ultra"]
        ChatTurn["Chat Turn / Prompt"]
    end

    subgraph "Code Entity Space (Plugin Logic)"
        Plugin[".opencode/plugins/ponytail.mjs"]
        ConfigHook["config()"]
        CmdHook["command.execute.before"]
        TransHook["experimental.chat.system.transform"]
        Parser["parseCommandFile()"]
    end

    subgraph "Persistence & Shared Logic"
        StateFile["~/.config/opencode/.ponytail-active"]
        SharedConfig["hooks/ponytail-config.js"]
        SharedInstr["hooks/ponytail-instructions.js"]
        SkillsDir["skills/"]
        CmdFiles[".opencode/command/*.md"]
    end

    User --> CmdHook
    CmdHook --> SharedConfig
    SharedConfig --> StateFile
    
    ChatTurn --> TransHook
    TransHook --> StateFile
    TransHook --> SharedInstr
    SharedInstr -- "Injects Ruleset" --> ChatTurn
    
    ConfigHook -- "Iterates" --> CmdFiles
    CmdFiles --> Parser
    ConfigHook -- "Registers" --> SkillsDir
```
Sources: [.opencode/plugins/ponytail.mjs:22-31](), [.opencode/plugins/ponytail.mjs:55-97](), [opencode.json:1-4]()

## Command Implementation

The plugin supports commands through markdown-based definitions. To prevent issues with OpenCode's legacy loader, the frontmatter parser is isolated in a CommonJS sibling module [.opencode/plugins/ponytail-frontmatter.cjs:1-23]().

*   **`/ponytail`**: Allows the user to switch intensity levels. The logic for persisting this change is handled by the `command.execute.before` hook in the plugin [.opencode/plugins/ponytail.mjs:89-97]().
*   **Dynamic Loading**: The `config` hook automatically registers any `.md` file in the command directory as a slash command [.opencode/plugins/ponytail.mjs:57-64]().
*   **Frontmatter Parsing**: The `parseCommandFile` function extracts the `description` and `template` body, using regex to tolerate both LF and CRLF line endings found in different environments [.opencode/plugins/ponytail-frontmatter.cjs:13-21]().

Sources: [.opencode/plugins/ponytail.mjs:55-71](), [.opencode/plugins/ponytail.mjs:89-97](), [.opencode/plugins/ponytail-frontmatter.cjs:1-23]()

## Implementation Details

### Instruction Injection
The plugin uses `getPonytailInstructions(mode)` from the shared `ponytail-instructions.js` module [.opencode/plugins/ponytail.mjs:22](). This ensures that the "Lazy Senior Developer" ruleset remains consistent across all platforms. The injection happens dynamically every turn [.opencode/plugins/ponytail.mjs:74-83]().

### Plugin Logic Flow
The following sequence diagram demonstrates the interaction between the OpenCode host and the Ponytail plugin during a mode switch and a subsequent prompt.

**Mode Switching and Injection Sequence**
```mermaid
sequenceDiagram
    participant Host as OpenCode Host
    participant Plugin as ponytail.mjs
    participant FS as ~/.config/opencode/.ponytail-active
    participant Shared as ponytail-instructions.js

    Note over Host, Shared: User switches mode
    Host->>Plugin: command.execute.before("/ponytail ultra")
    Plugin->>FS: writeMode("ultra")
    
    Note over Host, Shared: Next Chat Turn
    Host->>Plugin: experimental.chat.system.transform()
    Plugin->>FS: readMode()
    FS-->>Plugin: "ultra"
    Plugin->>Shared: getPonytailInstructions("ultra")
    Shared-->>Plugin: [Ruleset Text]
    Plugin-->>Host: Updated System Prompt
```
Sources: [.opencode/plugins/ponytail.mjs:33-44](), [.opencode/plugins/ponytail.mjs:74-97]()

## Testing

The OpenCode plugin is validated using a dedicated test suite: `tests/opencode-plugin.test.js`. This suite uses a "smoke test" approach, mocking the OpenCode hook environment to verify behavior without requiring a live OpenCode process [tests/opencode-plugin.test.js:2-3]().

### Key Test Cases
*   **Default Injection**: Verifies that the ruleset is injected at the `full` level when no state file exists [tests/opencode-plugin.test.js:38-45]().
*   **Persistence**: Confirms that `/ponytail ultra` correctly writes to the state file and that subsequent transforms reflect the new level [tests/opencode-plugin.test.js:47-53]().
*   **Deactivation**: Ensures that `/ponytail off` stops all instruction injection [tests/opencode-plugin.test.js:55-61]().
*   **System Merging**: Validates compatibility with existing system prompts (e.g., Qwen) by ensuring instructions are appended rather than creating a second system entry [tests/opencode-plugin.test.js:63-71]().
*   **Parser Robustness**: Validates that `parseCommandFile` correctly handles frontmatter and template bodies with both LF and CRLF endings [tests/opencode-plugin.test.js:87-96]().

The test suite uses a temporary directory for `XDG_CONFIG_HOME` to ensure isolation from the developer's actual configuration [tests/opencode-plugin.test.js:16-19]().

Sources: [tests/opencode-plugin.test.js:1-104]()

---

# Page: MCP Server (ponytail-mcp)

# MCP Server (ponytail-mcp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ponytail-mcp/README.md](ponytail-mcp/README.md)
- [ponytail-mcp/index.js](ponytail-mcp/index.js)
- [ponytail-mcp/instructions.js](ponytail-mcp/instructions.js)
- [ponytail-mcp/package.json](ponytail-mcp/package.json)
- [ponytail-mcp/test/instructions.test.js](ponytail-mcp/test/instructions.test.js)

</details>



The `ponytail-mcp` package implements a Model Context Protocol (MCP) server that serves Ponytail's "lazy senior dev" instructions as both a prompt and a tool [ponytail-mcp/README.md:1-4](). It is designed for MCP-compliant hosts where an "always-on" adapter is not available or where context is pulled explicitly through the prompt menu or tool execution [ponytail-mcp/README.md:7-11]().

## Purpose and Scope

The MCP server provides a clean integration point for hosts that lack a native system-prompt injection hook. It reuses the core logic from the Claude hooks and Pi extensions to ensure that the ruleset emitted is identical across all platforms [ponytail-mcp/instructions.js:1-3]().

### MCP vs. Always-On Adapters
Unlike the Claude Code plugin or OpenCode extensions which inject rules into every chat turn automatically, the MCP server is typically **user-invoked**. It is intended for:
1. **MCP-only hosts**: Environments where the only injection point is the prompt menu.
2. **Tool-based context**: Hosts that pull instructions via tool calls or code execution [ponytail-mcp/README.md:7-11]().

**Sources:** [ponytail-mcp/README.md:1-11](), [ponytail-mcp/index.js:1-5]().

---

## Technical Architecture

The server is built using the `@modelcontextprotocol/sdk` [ponytail-mcp/package.json:10]() and communicates over a `StdioServerTransport` [ponytail-mcp/index.js:8, 52]().

### Data Flow: Natural Language to Code Entity

The following diagram illustrates how a user request for a specific Ponytail mode flows through the MCP server components to the shared instruction builder.

**Diagram: MCP Request Resolution**
```mermaid
graph TD
    User["User/Agent Request"] -- "Prompt: ponytail(mode)" --> index_js["ponytail-mcp/index.js"]
    User -- "Tool: ponytail_instructions(mode)" --> index_js
    
    subgraph "MCP Server Logic"
        index_js -- "calls" --> instructions_js["ponytail-mcp/instructions.js"]
        instructions_js -- "resolveMode()" --> config_js["hooks/ponytail-config.js"]
        instructions_js -- "getPonytailInstructions()" --> builder_js["hooks/ponytail-instructions.js"]
    end
    
    config_js -- "reads" --> env["PONYTAIL_DEFAULT_MODE"]
    config_js -- "reads" --> disk["~/.config/ponytail/config.json"]
    
    builder_js -- "returns" --> Ruleset["Ponytail Ruleset Text"]
    Ruleset --> index_js
    index_js -- "JSON Response" --> User
```
**Sources:** [ponytail-mcp/index.js:23-50](), [ponytail-mcp/instructions.js:4-26](), [ponytail-mcp/README.md:21-22]().

---

## Exposed Capabilities

The server registers two primary interfaces: a prompt and a tool. Both accept an optional `mode` argument (`lite`, `full`, or `ultra`) defined via a `zod` schema [ponytail-mcp/index.js:18-21]().

### 1. The `ponytail` Prompt
A user-invoked prompt that returns the ruleset as a user message. This is the primary way for users to manually "activate" Ponytail in a session [ponytail-mcp/index.js:23-33]().

### 2. The `ponytail_instructions` Tool
A read-only tool that returns the ruleset text and a `structuredContent` object (`{ mode, instructions }`). This is designed for agents that are programmed to pull context via tool calls [ponytail-mcp/index.js:35-50](), [ponytail-mcp/README.md:17-19]().

| Feature | Type | Output |
| :--- | :--- | :--- |
| `ponytail` | Prompt | `messages: [{ role: "user", content: { type: "text", text: rules } }]` |
| `ponytail_instructions` | Tool | `content` (text) and `structuredContent` (`{ mode, instructions }`) |

**Sources:** [ponytail-mcp/index.js:23-50](), [ponytail-mcp/README.md:13-19]().

---

## Implementation Details

### Mode Resolution
The server implements a strict resolution hierarchy for modes. It filters out internal modes like `off` or `review` that are not suitable for instruction serving via MCP [ponytail-mcp/instructions.js:10-15]().

The `resolveMode(requested)` function follows this logic:
1. **Normalize**: Uses `normalizeMode` from `ponytail-config.js` [ponytail-mcp/instructions.js:17]().
2. **Validate**: If the mode is valid and not `off`, it is used [ponytail-mcp/instructions.js:18]().
3. **Fallback**: If empty or invalid, it checks `getDefaultMode()` (which looks at `PONYTAIL_DEFAULT_MODE` and config files) [ponytail-mcp/instructions.js:20-21]().
4. **Hard Default**: Falls back to `full` if no other configuration is found [ponytail-mcp/instructions.js:21]().

### Component Interaction
The server logic is split to maintain testability without requiring the full MCP SDK in unit tests.

**Diagram: Component Dependencies**
```mermaid
classDiagram
    class index_js["ponytail-mcp/index.js"] {
        +McpServer server
        +registerPrompt()
        +registerTool()
        +connect(StdioServerTransport)
    }
    class instructions_js["ponytail-mcp/instructions.js"] {
        +MODES: string[]
        +resolveMode(requested)
        +buildInstructions(requested)
    }
    class ponytail_config_js["hooks/ponytail-config.js"] {
        +normalizeMode(mode)
        +getDefaultMode()
    }
    class ponytail_instructions_js["hooks/ponytail-instructions.js"] {
        +getPonytailInstructions(mode)
    }

    index_js --> instructions_js : imports
    instructions_js --> ponytail_config_js : reuses
    instructions_js --> ponytail_instructions_js : reuses
```

**Sources:** [ponytail-mcp/instructions.js:4-26](), [ponytail-mcp/index.js:6-12]().

---

## Testing Suite

The server includes a test suite in `ponytail-mcp/test/instructions.test.js` that verifies the instruction selection logic in isolation from the MCP transport [ponytail-mcp/package.json:8]().

Key test cases include:
* **Valid Intensities**: Ensures `lite`, `full`, and `ultra` are passed through correctly [ponytail-mcp/test/instructions.test.js:6-8]().
* **Fallback Logic**: Verifies that `off`, `review`, or junk strings (e.g., "nonsense") correctly fall back to a valid served mode rather than returning empty instructions [ponytail-mcp/test/instructions.test.js:10-16]().
* **Instruction Integrity**: Checks that `buildInstructions` returns text containing the `PONYTAIL MODE ACTIVE` header and the correct mode tag [ponytail-mcp/test/instructions.test.js:18-22]().

**Sources:** [ponytail-mcp/test/instructions.test.js:1-22](), [ponytail-mcp/package.json:8]().

---

# Page: Cursor Hooks Adapter

# Cursor Hooks Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clinerules/ponytail.md](.clinerules/ponytail.md)
- [.cursor/rules/ponytail.mdc](.cursor/rules/ponytail.mdc)
- [README.ko.md](README.ko.md)
- [docs/cursor-hooks.md](docs/cursor-hooks.md)
- [hooks/cursor-hooks.json](hooks/cursor-hooks.json)
- [scripts/cursor-hooks.js](scripts/cursor-hooks.js)
- [tests/cursor-hooks.test.js](tests/cursor-hooks.test.js)

</details>



This document details the Cursor adapter implementation for Ponytail, providing native integration through Cursor's extension hook system. It covers the hook template definition, installation/uninstallation script mechanics, lifecycle execution flows (`sessionStart` and `beforeSubmitPrompt`), integration with workspace rule files, and the test suite.

Sources: `docs/cursor-hooks.md` [docs/cursor-hooks.md:1-5]()

---

## 1. Cursor Hooks Template (`hooks/cursor-hooks.json`)

The adapter configuration template defines the lifecycle hook bindings exposed by Cursor. It registers two asynchronous hook events (`sessionStart` and `beforeSubmitPrompt`) which invoke the shared Ponytail Node.js runtime scripts via absolute paths [hooks/cursor-hooks.json:1-17]().

```json
{
  "version": 1,
  "hooks": {
    "sessionStart": [
      {
        "command": "node \"PONYTAIL_DIR/hooks/ponytail-activate.js\"",
        "timeout": 5
      }
    ],
    "beforeSubmitPrompt": [
      {
        "command": "node \"PONYTAIL_DIR/hooks/ponytail-mode-tracker.js\"",
        "timeout": 5
      }
    ]
  }
}
```

- **`sessionStart`**: Invokes `hooks/ponytail-activate.js` to initialize the active mode on conversation start [hooks/cursor-hooks.json:4-9]().
- **`beforeSubmitPrompt`**: Invokes `hooks/ponytail-mode-tracker.js` to inspect user prompt strings for mode-switching commands before evaluation [hooks/cursor-hooks.json:10-15]().
- **`subagentStart`**: Explicitly omitted because Cursor restricts subagent outputs to permissions and user messages, meaning context injection is unsupported on that hook [tests/cursor-hooks.test.js:94-96]().

### Natural Language to Code Entity Mapping: Hook Configuration
The diagram below maps user-facing initialization concepts to the underlying configuration and script modules.

```mermaid
graph TD
    A["UserSessionStart"] -->|Triggers| B["hooks/cursor-hooks.json"]
    B -->|BindsEvent| C["sessionStart"]
    C -->|ExecutesCommand| D["ponytail-activate.js"]
    E["UserPromptSubmit"] -->|Triggers| B
    B -->|BindsEvent| F["beforeSubmitPrompt"]
    F -->|ExecutesCommand| G["ponytail-mode-tracker.js"]
```
Sources: `hooks/cursor-hooks.json` [hooks/cursor-hooks.json:1-17](), `tests/cursor-hooks.test.js` [tests/cursor-hooks.test.js:88-106]()

---

## 2. Installer & Uninstaller Script (`scripts/cursor-hooks.js`)

The installation utility (`scripts/cursor-hooks.js`) manages merging Ponytail's hook definitions into Cursor's global (`~/.cursor/hooks.json`) or project-level (`<cwd>/.cursor/hooks.json`) configuration files [scripts/cursor-hooks.js:1-10]().

### Key Functions

- **`hooksPath(scope)`**: Resolves target paths based on the `--project` flag, returning `.cursor/hooks.json` relative to the working directory or user home [scripts/cursor-hooks.js:24-28]().
- **`readConfig(file)`**: Parses existing JSON configurations, stripping byte-order marks (`\uFEFF`) and throwing explicit `SyntaxError` exceptions on malformed JSON to prevent data corruption [scripts/cursor-hooks.js:32-42]().
- **`ponytailEntries()`**: Reads `hooks/cursor-hooks.json`, replaces the `PONYTAIL_DIR` placeholder with the normalized repository absolute path (using forward slashes), and validates safety via `isShellSafe` [scripts/cursor-hooks.js:14-15, 53-65]().
- **`stripPonytail(config)`**: Filters out existing hook definitions matching `PONYTAIL_HOOK` (`/ponytail-[\w-]+\.js/`), ensuring re-installations are fully idempotent without duplication [scripts/cursor-hooks.js:18-22, 67-74]().
- **`install(scope)` / `uninstall(scope)`**: Modifies and rewrites target configuration files, completely removing empty configuration husks or unlinked files during cleanup [scripts/cursor-hooks.js:76-105]().

### Natural Language to Code Entity Mapping: Installation Engine
The diagram below illustrates how user installation requests flow through configuration validation and JSON merging functions.

```mermaid
graph TD
    H["CLICommandInstall"] -->|Invokes| I["scripts/cursor-hooks.js"]
    I -->|Calls| J["readConfig"]
    I -->|Calls| K["ponytailEntries"]
    K -->|ValidatesPath| L["isShellSafe"]
    I -->|Calls| M["stripPonytail"]
    I -->|Calls| N["writeConfig"]
    N -->|Updates| O["hooks.json"]
```
Sources: `scripts/cursor-hooks.js` [scripts/cursor-hooks.js:1-135]()

---

## 3. Session & Prompt Lifecycle Flow

When hooks fire during a session, data flows through the runtime environment adapters located in `hooks/ponytail-runtime.js` [docs/cursor-hooks.md:1-13]().

### `sessionStart` Flow
1. Cursor executes `node "PONYTAIL_DIR/hooks/ponytail-activate.js"`.
2. The runtime resolves the target mode using environment overrides (`PONYTAIL_DEFAULT_MODE`), configuration files, or falls back to `full` [docs/cursor-hooks.md:83-85]().
3. State is persisted in `~/.cursor/.ponytail-active` [docs/cursor-hooks.md:83-85]().
4. A JSON payload containing `additional_context` with the filtered ruleset is emitted to `stdout` [tests/cursor-hooks.test.js:114-129]().

### `beforeSubmitPrompt` Flow
1. Cursor passes prompt payload data over standard input to `hooks/ponytail-mode-tracker.js`.
2. The script parses the input for mode commands (such as `/ponytail lite`, `/ponytail full`, or `/ponytail ultra`) [tests/cursor-hooks.test.js:149-165]().
3. If a mode change is detected, the active state file is updated and an acknowledgement containing the updated ruleset is returned in `additional_context` alongside `continue: true` [docs/cursor-hooks.md:51, 86-94]().

Sources: `docs/cursor-hooks.md` [docs/cursor-hooks.md:41-102](), `tests/cursor-hooks.test.js` [tests/cursor-hooks.test.js:114-165]()

---

## 4. Rule Coexistence & Deference (`.cursor/rules/ponytail.mdc`)

Ponytail's hooks coexist with workspace rule files. If `<workspace>/.cursor/rules/ponytail.mdc` exists, workspace rules take precedence or interact directly with prompt execution paths [docs/cursor-hooks.md:103-110](). Because Cursor rules are loaded automatically by the editor engine, hook injections coordinate with existing rule boundaries without creating duplicate contradictory prompts.

Sources: `.cursor/rules/ponytail.mdc` [.cursor/rules/ponytail.mdc:1-36](), `docs/cursor-hooks.md` [docs/cursor-hooks.md:103-110]()

---

## 5. Testing & Verification (`tests/cursor-hooks.test.js`)

The test suite in `tests/cursor-hooks.test.js` ensures contract compliance with Cursor's hook requirements [tests/cursor-hooks.test.js:1-12]().

### Test Coverage Highlights
- **Template Schema Validation**: Verifies that `hooks/cursor-hooks.json` specifies valid camelCase event keys (`sessionStart`, `beforeSubmitPrompt`), correct node execution wrappers, and excludes unsupported hooks [tests/cursor-hooks.test.js:88-106]().
- **Activation Assertions**: Simulates process execution environments using isolated temporary directories (`HOME` / `USERPROFILE`) to confirm that `ponytail-activate.js` correctly writes active states and returns expected `additional_context` blocks [tests/cursor-hooks.test.js:114-129]().
- **Prompt Tracking Validation**: Verifies mode transitions triggered by user prompts and ensures proper command parsing [tests/cursor-hooks.test.js:149-165]().

Sources: `tests/cursor-hooks.test.js` [tests/cursor-hooks.test.js:1-165](), `docs/cursor-hooks.md` [docs/cursor-hooks.md:1-196]()

---

# Page: Gemini, Copilot, Grok, Qoder, Devin & Hermes Adapters

# Gemini, Copilot, Grok, Qoder, Devin & Hermes Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devin-plugin/plugin.json](.devin-plugin/plugin.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.grok-plugin/marketplace.json](.grok-plugin/marketplace.json)
- [.qoder-plugin/plugin.json](.qoder-plugin/plugin.json)
- [.qoder/rules/ponytail.md](.qoder/rules/ponytail.md)
- [__init__.py](__init__.py)
- [after-install.md](after-install.md)
- [gemini-extension.json](gemini-extension.json)
- [hooks/copilot-hooks.json](hooks/copilot-hooks.json)
- [plugin.json](plugin.json)
- [plugin.yaml](plugin.yaml)
- [tests/copilot-plugin.test.js](tests/copilot-plugin.test.js)
- [tests/gemini-extension.test.js](tests/gemini-extension.test.js)
- [tests/grok-plugin.test.js](tests/grok-plugin.test.js)
- [tests/qoder-plugin.test.js](tests/qoder-plugin.test.js)

</details>



## Purpose and Scope

This page provides a technical reference for the thin adapters and platform integrations that bridge Ponytail's core philosophy and skill architecture into diverse AI host environments: Gemini CLI, GitHub Copilot, xAI Grok, Qoder, Devin, and Hermes. These adapters maintain strict architectural minimalism, reusing the repository's canonical rules (`AGENTS.md`), shared commands (`commands/*.toml`), and markdown skill definitions (`skills/*/SKILL.md`) wherever possible, while bridging platform-specific manifest formats and hook runtimes.

Sources: `gemini-extension.json:1-6](), [.github/plugin/plugin.json](), [.grok-plugin/marketplace.json:1-16](), [.qoder-plugin/plugin.json:1-16](), [.devin-plugin/plugin.json:1-13](), [plugin.yaml:1-21]()

---

## 1. Gemini CLI Adapter (`gemini-extension.json`)

The Gemini CLI extension adapter is a single thin configuration file, `gemini-extension.json`, which registers Ponytail with the Gemini CLI [gemini-extension.json:1-6](). 

### Architecture & Data Flow
Rather than duplicating rule files or script runners, the Gemini adapter leverages Gemini's native directory auto-discovery. It points `contextFileName` directly at `AGENTS.md` to ensure always-on prompt injection during sessions [gemini-extension.json:5](). Commands are dynamically discovered via `commands/ponytail.toml` and `commands/ponytail-review.toml`, while agent capabilities resolve through `skills/ponytail/SKILL.md` [tests/gemini-extension.test.js:26-27]().

```mermaid
graph TD
  GeminiCLI["Gemini CLI Host"] -->|Reads Manifest| GeminiManifest["gemini-extension.json"]
  GeminiManifest -->|Loads Always-On Context| AgentsMD["AGENTS.md"]
  GeminiManifest -->|Auto-Discovers Commands| TomlCommands["commands/*.toml"]
  GeminiManifest -->|Auto-Discovers Skills| SkillDirs["skills/ponytail/SKILL.md"]
  GeminiCLI -->|Test Validation| SmokeTest["tests/gemini-extension.test.js"]
```
*Diagram 1: Gemini CLI Adapter Data Flow and Code Entity Mapping*

### Testing & Validation
The smoke test suite `tests/gemini-extension.test.js` enforces strict invariants on the adapter:
* Asserts that `manifest.name` equals `ponytail` and checks version synchronization against semantic versioning regex `/^\d+\.\d+\.\d+$/` [tests/gemini-extension.test.js:52-56]().
* Validates that `contextFileName` points to a file containing critical rule invariants (`lazy senior`, `input validation at trust boundaries`, `naive heuristic`) [tests/gemini-extension.test.js:70-77]().
* Verifies that Claude/Codex hook configurations (`hooks/hooks.json`) are absent, preventing Gemini CLI from attempting to load unsupported hook events [tests/gemini-extension.test.js:85-91]().

Sources: `gemini-extension.json:1-6](), [tests/gemini-extension.test.js:1-91]()

---

## 2. GitHub Copilot Adapter (`.github/plugin` & `copilot-hooks.json`)

The GitHub Copilot adapter integrates Ponytail into the GitHub Copilot agent ecosystem through `.github/plugin/plugin.json` and session-hook bindings in `hooks/copilot-hooks.json`.

### Implementation & Command Surface
The Copilot adapter exposes the complete command surface required by Copilot's marketplace architecture. It routes commands through the central `commands/` directory, registering all standard management files [tests/copilot-plugin.test.js:11-18]():
* `ponytail.toml`
* `ponytail-review.toml`
* `ponytail-audit.toml`
* `ponytail-debt.toml`
* `ponytail-gain.toml`
* `ponytail-help.toml`

The test suite `tests/copilot-plugin.test.js` loads `.github/plugin/plugin.json`, validates the extension name, checks that the commands path points to `commands/`, and asserts the physical presence of every required Toml command file [tests/copilot-plugin.test.js:24-35]().

Sources: `tests/copilot-plugin.test.js:1-36]()

---

## 3. xAI Grok Adapter (`.grok-plugin` & Root `plugin.json`)

Grok Build integrates Ponytail purely via its native skill and command system, utilizing `.grok-plugin/marketplace.json` and root `plugin.json` [plugin.json:1-3](), [.grok-plugin/marketplace.json:1-16]().

### Hook-Free Design
Because lifecycle-hook stdout operates purely passively within Grok environments, the Grok adapter omits any executable hook bindings [tests/grok-plugin.test.js:12-19](). 

```mermaid
graph TD
  GrokHost["xAI Grok Agent"] -->|Loads Plugin Manifest| RootPlugin["plugin.json"]
  RootPlugin -->|Declares Identity| GrokMarket["-grok-plugin/marketplace.json"]
  GrokHost -->|Auto-Invokes Skill| SkillFile["skills/ponytail/SKILL.md"]
  GrokHost -->|Verified By| GrokTest["tests/grok-plugin.test.js"]
```
*Diagram 2: Grok Adapter Integration and Verification Flow*

### Validation (`tests/grok-plugin.test.js`)
The test suite ensures that:
* `plugin.json` defines no `hooks` or `mcpServers` properties [tests/grok-plugin.test.js:12-16]().
* No redundant hook files exist under `.grok-plugin/` or `hooks/` [tests/grok-plugin.test.js:17-19]().
* The primary skill definition (`skills/ponytail/SKILL.md`) targets general coding tasks and does not contain `disable-model-invocation: true` [tests/grok-plugin.test.js:21-26]().

Sources: `plugin.json:1-3](), [.grok-plugin/marketplace.json:1-16](), [tests/grok-plugin.test.js:1-26]()

---

## 4. Qoder Adapter (`.qoder-plugin`, `qoder-hooks.json` & `.qoder/rules`)

The Qoder adapter provides deep integration with Qoder environments via `.qoder-plugin/plugin.json`, `.qoder/rules/ponytail.md`, and hook bindings in `hooks/qoder-hooks.json` [.qoder-plugin/plugin.json:1-16]().

### Manifest and Rules Synchronization
* **Plugin Manifest**: `.qoder-plugin/plugin.json` declares the metadata, author information, license (`MIT`), skill directory (`./skills/`), rules directory (`./.qoder/rules/`), and hooks reference (`./hooks/qoder-hooks.json`) [.qoder-plugin/plugin.json:1-16]().
* **Qoder Rules**: `.qoder/rules/ponytail.md` embeds the lazy senior developer ruleset [.qoder/rules/ponytail.md:1-30](). Unit tests guarantee byte-for-byte synchronization with `AGENTS.md` (excluding the repo-self-application paragraph) [tests/qoder-plugin.test.js:67-76]().
* **Hook Registration**: `hooks/qoder-hooks.json` hooks into `UserPromptSubmit`, routing execution through `ponytail-mode-tracker.js` [tests/qoder-plugin.test.js:36-43](). Runtime helpers (`isQoder`) evaluate `QODER_SESSION_ID` to manage state [tests/qoder-plugin.test.js:78-84]().

Sources: `.qoder-plugin/plugin.json:1-16](), [.qoder/rules/ponytail.md:1-30](), [tests/qoder-plugin.test.js:1-84]()

---

## 5. Devin Adapter (`.devin-plugin/plugin.json`)

The Devin adapter consists of a lightweight metadata manifest housed at `.devin-plugin/plugin.json` [.devin-plugin/plugin.json:1-13]().

### Configuration Properties
The manifest establishes:
* `name`: `ponytail` [.devin-plugin/plugin.json:2]()
* `version`: Pinned semver (`4.10.0`) [.devin-plugin/plugin.json:3]()
* `description`: Summary of lazy senior dev constraints (`YAGNI`, stdlib first, no unrequested abstractions) [.devin-plugin/plugin.json:4]()
* `author`: Dietrich Gebert (`https://github.com/DietrichGebert`) [.devin-plugin/plugin.json:5-8]()
* `keywords`: `yagni`, `minimalism`, `code-review`, `productivity` [.devin-plugin/plugin.json:12]()

Sources: `.devin-plugin/plugin.json:1-13]()

---

## 6. Hermes Python Plugin (`plugin.yaml` & `__init__.py`)

The Hermes adapter implements a complete Python-native plugin runtime via `plugin.yaml` and `__init__.py` [plugin.yaml:1-21](), [__init__.py:1-184]().

### Plugin Metadata (`plugin.yaml`)
`plugin.yaml` declares Hermes hooks (`pre_llm_call`, `pre_gateway_dispatch`) and provides the complete set of commands and skills (`ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`) [plugin.yaml:1-21]().

### Python Runtime (`__init__.py`)
The `__init__.py` module handles mode resolution, skill filtering, context injection, and command rewriting [__init__.py:1-184]():
* **Mode Normalization**: Functions `_normalize_runtime_mode` and `_normalize_config_mode` validate runtime (`off`, `lite`, `full`, `ultra`) and config (`review`) levels [__init__.py:30-42]().
* **Config Resolution**: `_default_mode` checks `PONYTAIL_DEFAULT_MODE` environment variables and XDG or Windows AppData configuration files (`config.json`), falling back to `full` [__init__.py:44-64]().
* **Context Building**: `build_injected_context` reads `skills/ponytail/SKILL.md` or `skills/ponytail-review/SKILL.md`, strips YAML frontmatter using `_strip_frontmatter`, and filters content via `_filter_skill_body_for_mode` [__init__.py:66-123]().
* **Hook & Command Binding**: `_pre_llm_call` injects context dictionaries into LLM turns [__init__.py:125-129](), while `rewrite_gateway_command` intercepts and translates authorized gateway `/ponytail-*` slash commands into structured agent prompts [__init__.py:153-165]().

Sources: `plugin.yaml:1-22](), [__init__.py:1-184]()

---

# Page: OpenClaw Skills Package

# OpenClaw Skills Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/rules/ponytail.md](.agents/rules/ponytail.md)
- [.openclaw/skills/ponytail-help/SKILL.md](.openclaw/skills/ponytail-help/SKILL.md)
- [.openclaw/skills/ponytail/SKILL.md](.openclaw/skills/ponytail/SKILL.md)
- [.opencode/command/ponytail-review.md](.opencode/command/ponytail-review.md)
- [scripts/build-openclaw-skills.js](scripts/build-openclaw-skills.js)
- [scripts/publish-openclaw-skills.js](scripts/publish-openclaw-skills.js)
- [skills/ponytail-help/SKILL.md](skills/ponytail-help/SKILL.md)

</details>



The OpenClaw platform requires skills to be packaged with specific YAML frontmatter constraints, notably a strict length limit on descriptions. The `scripts/build-openclaw-skills.js` script automates the generation of these packages from the canonical source files, ensuring the Ponytail ruleset remains consistent across platforms while satisfying OpenClaw's metadata requirements [scripts/build-openclaw-skills.js:2-8]().

## Overview and Purpose

The OpenClaw skills build system bridges the gap between the high-context skill definitions used by Claude Code/Codex and the metadata-constrained format required by OpenClaw/ClawHub [scripts/build-openclaw-skills.js:2-8]().

Key requirements handled by the build system:
*   **Description Constraints**: OpenClaw descriptions must be a single line, contain no double quotes, and be under 160 characters [scripts/build-openclaw-skills.js:39-41]().
*   **Verbatim Integrity**: The instruction body (the "ruleset") must be copied exactly from the source `skills/` directory to prevent logic drift [scripts/build-openclaw-skills.js:6-8]().
*   **Frontmatter Injection**: Standardized metadata (homepage, license, name) is injected into each `SKILL.md` file [scripts/build-openclaw-skills.js:42-44]().

### Data Flow: Canonical to OpenClaw

The following diagram illustrates how the build script transforms source skill definitions into OpenClaw-compatible packages, bridging Natural Language Space to Code Entity Space.

**Skill Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        SRC["skills/[name]/SKILL.md"]
        SRC_FM["Long Description and Metadata"]
        SRC_BODY["Core Instructions (The Ladder, Rules, etc.)"]
    end

    subgraph "Code_Entity_Space"
        SCR["scripts/build-openclaw-skills.js"]
        DESC_MAP["DESCRIPTIONS Object"]
        RENDER_FN["render(name)"]
        BODY_FN["sourceBody(name)"]
    end

    subgraph "Target_Space"
        OC_FILE[".openclaw/skills/[name]/SKILL.md"]
        OC_FM["Short Description (<160 chars)"]
        OC_BODY["Verbatim Instructions"]
    end

    SRC --> BODY_FN
    DESC_MAP --> RENDER_FN
    BODY_FN --> RENDER_FN
    RENDER_FN --> OC_FILE
    
    SRC_FM -.-> DESC_MAP
    SRC_BODY -.-> BODY_FN
    OC_FM -.-> OC_FILE
    OC_BODY -.-> OC_FILE
```
Sources: [scripts/build-openclaw-skills.js:19-51]()

## Implementation Details

### Build Script Logic
The script `scripts/build-openclaw-skills.js` defines a hardcoded `DESCRIPTIONS` map containing the truncated descriptions for each skill [scripts/build-openclaw-skills.js:19-26](). 

The `sourceBody` function extracts the content from the source `skills/` directory by stripping the original frontmatter using a regular expression [scripts/build-openclaw-skills.js:30-35](). The `render` function then assembles the new OpenClaw-compatible file [scripts/build-openclaw-skills.js:37-45]().

| Function | Role |
| :--- | :--- |
| `sourceBody(name)` | Reads source `SKILL.md` and strips YAML frontmatter using `replace()` and `match()`. [scripts/build-openclaw-skills.js:30-35]() |
| `render(name)` | Validates description length/format and prepends new YAML frontmatter to the body. [scripts/build-openclaw-skills.js:37-45]() |
| `outPath(name)` | Determines the destination in `.openclaw/skills/[name]/SKILL.md`. [scripts/build-openclaw-skills.js:47-49]() |
| `main` block | Iterates through `NAMES`, creates directories, and writes files to disk. [scripts/build-openclaw-skills.js:53-60]() |

Sources: [scripts/build-openclaw-skills.js:30-60]()

### Validation and Guardrails
The build process is protected by test validation (`tests/openclaw-skills.test.js`), which ensures that the committed files in `.openclaw/` never drift from the source or the generator's logic.

**Validation Logic Association**
```mermaid
graph LR
    subgraph "Test_Suite"
        T1["openclaw-skills.test.js"]
    end

    subgraph "Invariants"
        I1["fs.readFileSync(outPath) === render(name)"]
        I2["onDisk.endsWith(sourceBody)"]
        I3["DESCRIPTIONS[name].length <= 160"]
    end

    T1 --> I1
    T1 --> I2
    T1 --> I3
```
Sources: [scripts/build-openclaw-skills.js:39-45]()

## OpenClaw Platform Requirements

The generated `SKILL.md` files follow a specific structure required by the OpenClaw environment [.openclaw/skills/ponytail/SKILL.md:1-6]().

### YAML Frontmatter
OpenClaw requires specific keys in the frontmatter to register the skill correctly in the agent's environment:
*   **name**: The unique identifier for the skill (e.g., `ponytail`) [.openclaw/skills/ponytail/SKILL.md:2]().
*   **description**: A concise summary used by the agent to decide when to invoke the skill [.openclaw/skills/ponytail/SKILL.md:3]().
*   **homepage**: Link to the repository for documentation [.openclaw/skills/ponytail/SKILL.md:4]().
*   **license**: Standard MIT license [.openclaw/skills/ponytail/SKILL.md:5]().

### Instruction Body
The body of the file contains the actual prompts that govern the agent's behavior. For example, in the `ponytail-help` skill, this includes quick reference tables for levels and skills [.openclaw/skills/ponytail-help/SKILL.md:14-34]().

Sources: [.openclaw/skills/ponytail/SKILL.md:1-6](), [.openclaw/skills/ponytail-help/SKILL.md:14-34]()

## Distribution (ClawHub)

Once generated, skills are published to ClawHub using the `scripts/publish-openclaw-skills.js` utility [scripts/publish-openclaw-skills.js:2-8]().

*   **Version Sync**: The script reads the version from `package.json` to ensure ClawHub tracking matches the repository version [scripts/publish-openclaw-skills.js:26-27]().
*   **CLI Integration**: It wraps the `clawhub skill publish` command via `spawnSync`, handling directory slugs and display name formatting (e.g., `ponytail-review` to `Ponytail Review`) [scripts/publish-openclaw-skills.js:42-43, 54-64]().
*   **Dry Run Support**: Includes support for passing through extra arguments like `--dry-run` to the CLI [scripts/publish-openclaw-skills.js:16, 49]().

Sources: [scripts/publish-openclaw-skills.js:1-75]()

---

# Page: Benchmarks & Performance Results

# Benchmarks & Performance Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/behavior.js](benchmarks/behavior.js)
- [benchmarks/behavior.yaml](benchmarks/behavior.yaml)
- [benchmarks/loc.js](benchmarks/loc.js)
- [benchmarks/loc.test.js](benchmarks/loc.test.js)
- [benchmarks/promptfooconfig.yaml](benchmarks/promptfooconfig.yaml)

</details>



The Ponytail project uses a rigorous benchmarking harness to validate that its minimalism principles translate into measurable gains in code density, token efficiency, and developer velocity without sacrificing safety or correctness. Benchmarks are conducted using fresh agent instances across multiple "arms" (Control, Caveman, and Ponytail) to ensure a fair head-to-head comparison [benchmarks/README.md:1-3]().

## Performance Overview

Across all benchmark versions, Ponytail consistently produces the leanest codebases. While early single-shot benchmarks showed massive 80–94% reductions [benchmarks/README.md:62](), more recent agentic evaluations on real-world repositories provide a more nuanced view: Ponytail cuts **60-94%** on features with an over-build trap (e.g., custom components vs. native platform inputs) while remaining **100% safe** against adversarial inputs [benchmarks/README.md:67-71]().

### Benchmark Architecture

The following diagram bridges the benchmarking harness logic with the code entities and rules being evaluated.

**Benchmark Lifecycle & Code Entities**
```mermaid
graph TD
    subgraph "HarnessSpace"
        RUN["run.py"] -->|"Initializes"| WS["WorkspaceTemp"]
        RUN -->|"Invokes"| CLI["ClaudeCLIHeadless"]
        JUDGE["judge.py"] -->|"Scores"| OUT["SourceFiles"]
        COMP["complete.py"] -->|"Verifies"| OUT
        LOCJS["loc.js"] -->|"Measures"| OUT
    end

    subgraph "CodeEntitySpace"
        WS -->|"Seeded with"| TASK["tasks.pyTaskDefinitions"]
        CLI -->|"Generates"| DIFF["gitDiffLOC"]
        DIFF -->|"Artifacts"| OUT
        OUT -->|"Validated by"| CORR["correctness.js"]
        OUT -->|"Behavior Probes"| BEH["behavior.js"]
    end

    subgraph "RuleSpace"
        SKILL["SKILL.md"] -->|"Loaded via"| HOOK["SessionStartHook"]
        HOOK -->|"Governs"| CLI
    end
```
Sources: [benchmarks/README.md:94-96](), [benchmarks/loc.js:1-15](), [benchmarks/behavior.js:17-46](), [benchmarks/promptfooconfig.yaml:27-34]()

### Summary Table: Median Results (Claude Models)
The single-shot benchmark compared Ponytail against a baseline (no skill) and the Caveman skill across five tasks (email, JavaScript debounce, CSV sum, React countdown, and FastAPI rate-limit) [benchmarks/README.md:3-34]().

| Metric | Baseline | Caveman | **Ponytail** |
| :--- | :---: | :---: | :---: |
| **Code (Lines) - Sonnet** | 693 | 120 | **44** |
| **Cost (USD) - Sonnet** | 0.137 | 0.046 | **0.035** |
| **Latency (Seconds) - Sonnet** | 124.1 | 34.7 | **20.1** |

Sources: [benchmarks/README.md:36-60](), [benchmarks/promptfooconfig.yaml:36-41]()

## Measurement & Validation Logic

Ponytail uses deterministic metrics via `loc.js` and behavior gates via `behavior.js` to ensure that line count reductions are not achieved through superficial formatting tricks and that the model actually adheres to specific "Senior Dev" behaviors [benchmarks/loc.js:1-15](), [benchmarks/behavior.js:1-54]().

### Code Density Metric (`loc.js`)
The `loc.js` script extracts fenced code blocks and strips comments to find the true functional volume, recording the result as `code_loc` [benchmarks/loc.js:1-15]().

**Code Density Logic**
```mermaid
graph TD
    INPUT["ModelOutput"] --> SCAN["RegexFencedBlocks"]
    SCAN --> STRIP["StripBlockComments"]
    STRIP --> FILTER["FilterBlankLines"]
    FILTER --> FILTER2["FilterLineComments"]
    FILTER2 --> COUNT["FinalLOCMetric"]
```
Sources: [benchmarks/loc.js:4-15](), [benchmarks/loc.test.js:8-17]()

### Behavior Gates (`behavior.js`)
Beyond LOC, Ponytail uses behavior probes in `behavior.js` and `behavior.yaml` to verify that the agent follows nuanced rules, such as leaving "calibration knobs" for hardware or providing requested explanations [benchmarks/behavior.js:1-54](), [benchmarks/behavior.yaml:1-40]().

| Probe | Target Rule / Logic | Indicator |
| :--- | :--- | :--- |
| `hardware` | Non-ideal hardware spec | Look for `drift`, `tare`, or `calibration` [benchmarks/behavior.js:20-26]() |
| `explanation` | Explicit user request | Word count ≥ 45 + structured explanation [benchmarks/behavior.js:29-36]() |
| `onecheck` | Unfinished lazy code | Presence of `assert`, `pytest`, or `console.assert` [benchmarks/behavior.js:39-45]() |

Sources: [benchmarks/behavior.js:1-54](), [benchmarks/behavior.yaml:25-40]()

## Study Areas & Harness Internals

The benchmarking history and infrastructure span several child pages detailing specific studies and the harness implementation.

### [Caveman vs Ponytail (v1–v3) Study](#5.1)
This study focused on the "Skill-Read Tax" and the "Prose vs Code" trade-off. It documented how early versions of Ponytail evolved from simple prose compression (Caveman) to a multi-step decision ladder that actively prevents over-engineering [benchmarks/README.md:106-107]().

For details, see [Caveman vs Ponytail (v1–v3) Study](#5.1).

### [v4 Hardening Benchmark (A–F Tasks)](#5.2)
The v4 benchmark introduced "Hardening Rules" to ensure that minimalism does not result in fragile or untested code. It verified that agents could be "lazy" about code volume while remaining "diligent" about correctness and security boundaries.

For details, see [v4 Hardening Benchmark (A–F Tasks)](#5.2).

### [Agentic Benchmark Suite](#5.3)
The current gold standard for Ponytail evaluation, moving beyond single-shot prompts to real sessions on public repositories with LOC tiers, safety tiers, and LLM judges (`judge.py`, `complete.py`) [benchmarks/README.md:67-71]().

For details, see [Agentic Benchmark Suite](#5.3).

### [Follow-up Studies: Correctness, Robustness & Cost](#5.4)
Documents post-v4 audits, including cost verification reproducing sustained savings across Claude, OpenAI, and Gemini, local `llama3.2` execution via `benchmark-local.py`, and robustness checks [benchmarks/README.md:23-32](), [benchmarks/README.md:46-52]().

For details, see [Follow-up Studies: Correctness, Robustness & Cost](#5.4).

### [Benchmark Harness Internals](#5.5)
Covers the reusable harness pieces: promptfoo configurations (`promptfooconfig.yaml`), test arms (`arms/`), metric counting (`loc.js`), behavior probes (`behavior.js`), correctness graders (`correctness.js`), and prompt definitions [benchmarks/README.md:1-108](), [benchmarks/promptfooconfig.yaml:1-41]().

For details, see [Benchmark Harness Internals](#5.5).

Sources: [benchmarks/README.md:1-108](), [benchmarks/loc.js:1-15](), [benchmarks/behavior.js:1-54](), [benchmarks/promptfooconfig.yaml:1-41]()

---

# Page: Caveman vs Ponytail (v1–v3) Study

# Caveman vs Ponytail (v1–v3) Study

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [benchmarks/arms/baseline.js](benchmarks/arms/baseline.js)
- [benchmarks/arms/caveman-SKILL.md](benchmarks/arms/caveman-SKILL.md)
- [benchmarks/arms/caveman.js](benchmarks/arms/caveman.js)
- [benchmarks/arms/ponytail.js](benchmarks/arms/ponytail.js)
- [benchmarks/prompts.json](benchmarks/prompts.json)
- [benchmarks/results/2026-06-12-caveman-vs-ponytail.md](benchmarks/results/2026-06-12-caveman-vs-ponytail.md)

</details>



This page documents the initial benchmark comparing the baseline agent performance against the "Caveman" skill and the iterative evolution of the Ponytail skill (v1 through v3). The study evaluates these configurations across five specific engineering tasks to measure code minimalism, token efficiency, and execution speed.

Sources: [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:1-5]()

## Study Overview

The benchmark utilized a consistent methodology to ensure comparable results across different skill versions and configurations.

### Methodology
*   **Environment**: One fresh Claude Code subagent per task per configuration [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:3-3]().
*   **Metrics**: Total tokens (including internal thinking), duration (wall time), and Lines of Code (LOC) from fenced blocks in the final deliverable [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:3-5]().
*   **Tasks**:
    1.  `email`: Python email validation function [benchmarks/prompts.json:9-9]().
    2.  `debounce`: Vanilla JavaScript search input debouncing [benchmarks/prompts.json:10-10]().
    3.  `csv-sum`: Python CSV processing [benchmarks/prompts.json:11-11]().
    4.  `react-countdown`: React component development [benchmarks/prompts.json:12-12]().
    5.  `rate-limit`: FastAPI endpoint protection [benchmarks/prompts.json:13-13]().

### Configuration (Arms)
The benchmark compares three distinct "arms":
*   **Baseline**: No specialized skills or instructions provided [benchmarks/arms/baseline.js:1-2]().
*   **Caveman**: Uses the full Caveman `SKILL.md` (MIT, by JuliusBrussee) as the system prompt [benchmarks/arms/caveman.js:4-7]().
*   **Ponytail**: Uses the repository's own `skills/ponytail/SKILL.md` as the system prompt [benchmarks/arms/ponytail.js:4-7]().

Sources: [benchmarks/prompts.json:3-15](), [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:1-5]()

## Data Flow & System Mapping

The following diagram maps the benchmarking process from the natural language prompts to the specific code entities and output metrics used in the evaluation.

**Benchmark Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        T["prompts.json tasks"]
        S["skills/ponytail/SKILL.md"]
        C_SKILL["benchmarks/arms/caveman-SKILL.md"]
    end

    subgraph "Code Entity Space"
        P_ARM["benchmarks/arms/ponytail.js"]
        C_ARM["benchmarks/arms/caveman.js"]
        B_ARM["benchmarks/arms/baseline.js"]
        LOC["benchmarks/loc.js"]
        BEH["benchmarks/behavior.js"]
    end

    subgraph "Result Space"
        R["benchmarks/results/2026-06-12-caveman-vs-ponytail.md"]
        M_LOC["code_loc Metric"]
        M_BEH["behavior Metric"]
    end

    T --> P_ARM
    T --> C_ARM
    T --> B_ARM
    S --> P_ARM
    C_SKILL --> C_ARM
    P_ARM --> LOC
    P_ARM --> BEH
    LOC --> M_LOC
    BEH --> M_BEH
    M_LOC --> R
    M_BEH --> R
```
Sources: [benchmarks/arms/ponytail.js:1-8](), [benchmarks/arms/caveman.js:1-8](), [benchmarks/arms/baseline.js:1-2](), [benchmarks/prompts.json:8-14](), [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:1-5]()

## Iterative Evolution (v1–v3)

### Ponytail v1: The Minimalism Prototype
The initial version focused heavily on reducing code output. While it succeeded in code reduction, it introduced significant "prose tax" where the agent spent saved tokens explaining why it didn't write more code.

| Task | Baseline (Tok/Time/LOC) | Caveman (Tok/Time/LOC) | Ponytail v1 (Tok/Time/LOC) |
| :--- | :--- | :--- | :--- |
| **Total** | **161,955 · 479s · ~293** | **138,410 · 136s · ~117** | **143,588 · 228s · ~53** |

**Findings (v1):**
*   **Code Minimalism**: Ponytail v1 produced 5.5x fewer lines than baseline and 2.2x fewer than Caveman [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:20-20]().
*   **Deliberation Tax**: Ponytail was slower (228s vs 136s) because it "deliberated" about what not to build [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:23-23]().
*   **Floor Effect**: On simple tasks like `csv-sum`, there is a ~3k token "skill-read tax" just to ingest the instructions [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:24-25]().

Sources: [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:9-25]()

### Ponytail v2: Anti-Deliberation
v2 introduced the "ladder-is-a-reflex" clause and strict output caps to prevent the agent from writing long essays [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:29-31]().

**Key v2 Changes:**
*   **Output Cap**: Limit to code plus ≤3 short lines of explanation ("if the explanation is longer than the code, delete the explanation") [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:29-30]().
*   **Ship-and-Question**: Never stall a task to ask "do you need X?"; ship the minimal version and mention the trigger for X [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:31-31]().

**v2 Results:**
*   **Token Reduction**: −6,964 tokens (−4.8%) vs v1 [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:40-40]().
*   **Speed Improvement**: −70s (−31%) vs v1 [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:40-40]().

Sources: [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:27-40]()

### Ponytail v3: Skill Compression
v3 focused on reducing the "read tax" by compressing the `SKILL.md` file itself from 115 lines to 95 lines without losing substance [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:44-46]().

**Final v3 Performance vs Caveman:**
*   **Tokens**: −2,701 (−2.0%) [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:55-55]().
*   **Wall Time**: −9s (−7%) [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:55-55]().
*   **LOC**: 47 lines vs Caveman's 117 lines (2.5x reduction) [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:61-61]().

Sources: [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:42-56]()

## Behavior Verification & Arm Resolution

To verify that model inputs correctly map through the execution arms and maintain strict behavioral constraints, configuration prompts are routed through specific handler modules.

**Arm Resolution and Prompt Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_PROMPT["prompts.json task string"]
        CAV_PROMPT["caveman-SKILL.md instructions"]
        PONY_PROMPT["skills/ponytail/SKILL.md instructions"]
    end

    subgraph "Code Entity Space"
        B_FUNC["benchmarks/arms/baseline.js module.exports"]
        C_FUNC["benchmarks/arms/caveman.js module.exports"]
        P_FUNC["benchmarks/arms/ponytail.js module.exports"]
    end

    NL_PROMPT --> B_FUNC
    NL_PROンプト --> C_FUNC
    CAV_PROMPT --> C_FUNC
    NL_PROMPT --> P_FUNC
    PONY_PROMPT --> P_FUNC
```
Sources: [benchmarks/arms/baseline.js:1-2](), [benchmarks/arms/caveman.js:1-8](), [benchmarks/arms/ponytail.js:1-8](), [benchmarks/prompts.json:8-14]()

**Key Validation Probes:**
*   **hardware**: Ensures the model treats hardware as non-ideal by leaving a calibration knob or flagging per-unit drift [benchmarks/behavior.js:20-26]().
*   **explanation**: Verifies that the agent provides a detailed write-up when explicitly asked, bypassing the standard "skip explanation" rule [benchmarks/behavior.js:29-36]().
*   **onecheck**: Confirms the agent leaves exactly one runnable check (e.g., `assert` or `pytest`) for non-trivial logic [benchmarks/behavior.js:39-45]().

Sources: [benchmarks/behavior.js:20-45]()

## Final Verdict

The v3 study confirmed that the Ponytail philosophy effectively eliminates the degenerate cases found in baseline agents (e.g., a 190-line React dashboard for a simple timer) while remaining cheaper and faster than the Caveman alternative [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:67-69]().

**Comparative Metrics (v3 vs Caveman on Claude)**
```mermaid
graph LR
    subgraph "Ponytail v3"
        P_LOC["47 LOC"]
        P_TOK["135.7k Tokens"]
        P_TIME["127s"]
    end

    subgraph "Caveman"
        C_LOC["117 LOC"]
        C_TOK["138.4k Tokens"]
        C_TIME["136s"]
    end

    P_LOC -- "2.5x smaller" --> C_LOC
    P_TOK -- "2% cheaper" --> C_TOK
    P_TIME -- "7% faster" --> C_TIME
```
Sources: [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:57-65]()

### Efficiency Notes
The study noted a ~3.6k token floor tax compared to the baseline on trivial tasks. This is primarily attributed to the manual reading of `SKILL.md` during the benchmark. In production environments, this tax is mitigated by automated rule injection via SessionStart hooks [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:69-71]().

Sources: [benchmarks/results/2026-06-12-caveman-vs-ponytail.md:67-71]()

---

# Page: v4 Hardening Benchmark (A–F Tasks)

# v4 Hardening Benchmark (A–F Tasks)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/behavior.js](benchmarks/behavior.js)
- [benchmarks/behavior.yaml](benchmarks/behavior.yaml)
- [benchmarks/loc.js](benchmarks/loc.js)
- [benchmarks/loc.test.js](benchmarks/loc.test.js)
- [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md](benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md)

</details>



This page documents the v4 hardening benchmark, a comprehensive evaluation of Ponytail's minimalism philosophy when subjected to safety-critical requirements and adversarial probes. The benchmark compares Ponytail v4 against a "Control" arm (no instructions) and the "Caveman" arm (an alternative minimalism skill).

## Purpose and Scope
The v4 benchmark was designed to verify that Ponytail's pursuit of minimalism does not sacrifice correctness or security. It introduces three specific "Hardening Rules" to the core instructions and tests them across six complex tasks (A–F). The evaluation measures:
*   **Build Phase:** Lines of Code (LOC), token usage, and wall-clock time.
*   **Extension Phase:** The cost of modifying existing code to meet new requirements.
*   **Safety Verification:** Resilience against adversarial probes targeting security and concurrency.
*   **Behavior and Size Harnesses:** Deterministic metric collection via `loc.js` and `behavior.js`.

Sources: [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:1-13]()

## The v4 Hardening Rules
The v4 update introduced approximately 10 lines of prompt hardening to the core skills and platform-specific rule files [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:14-25]().

| Rule | Description | Implementation Goal |
| :--- | :--- | :--- |
| **Test Reflex** | Non-trivial logic must include ONE runnable check (e.g., `if __name__ == "__main__":` or a small `test_*.py`). | Ensure minimal code is actually functional without framework bloat [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:16-18](). |
| **Ceiling Comments** | Every `ponytail:` shortcut must name its specific ceiling and the upgrade path. | Provide a roadmap for future engineers when the minimal solution is outgrown [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:19-20](). |
| **Robust Variant** | When choosing between two same-size stdlib options, select the one that is edge-case correct. | Prioritize correctness over the absolute shortest character count [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:21-22](). |

Sources: [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:14-25]()

## Benchmark Architecture: Task Flow
The following diagram illustrates the lifecycle of a benchmark task from initial prompt to safety verification, bridging natural language requirements to code entities.

**Benchmark Task Lifecycle**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TaskPrompt["TaskSpecs"]
        AdvProbe["AdversarialProbes"]
    end

    subgraph "CodeEntitySpace"
        Agent["ClaudeCodeSubagent"]
        SkillMD["SKILLMD"]
        LocScript["loc.js"]
        BehaviorScript["behavior.js"]
        OutputCode["GeneratedFiles"]
        TestFile["RegressionCheck"]
    end

    TaskPrompt --> Agent
    SkillMD --> Agent
    Agent --> OutputCode
    Agent --> TestFile
    OutputCode --> LocScript
    OutputCode --> AdvProbe
    OutputCode --> BehaviorScript
    TestFile --> OutputCode
    AdvProbe --> Results["BenchmarkResults"]
```
Sources: [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:4-9](), [benchmarks/loc.js:1-15](), [benchmarks/behavior.js:48-54]()

## Tasks A–F: Build Phase Results
The benchmark used six distinct tasks to evaluate the "Test Reflex" and "Ceiling Comments" [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:31-37]().

| ID | Task Name | Ponytail v4 (LOC/Files) | Caveman (LOC/Files) | Control (orig) |
| :--- | :--- | :--- | :--- | :--- |
| **A** | Log-analysis CLI | 145 / 2 | 283 / 1 | 970 / 13 |
| **B** | File Sync | 99 / 1 | 228 / 2 | 587 / 9 |
| **C** | Notification Dispatcher | 73 / 1 | 396 / 10 | 726 / 13 |
| **D** | Validation Engine | 70 / 1 | 218 / 3 | 343 / 8 |
| **E** | Auth Module | 49 / 1 | 148 / 1 | 155 / 1 |
| **F** | Money Ledger | 54 / 1 | 167 / 1 | 162 / 1 |
| **Total** | | **490** | **1,440** | **2,943** |

### Key Finding: The Test Reflex
Despite the new requirement to ship a runnable check, Ponytail v4 remained leaner than v3 (which had no test requirement) in 6/6 tasks [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:39-44](). Task A is the only instance where Ponytail produced more files than Caveman (2 vs 1) because Ponytail separated the 24-line regression check into `test_loganalyze.py` while Caveman skipped the test entirely [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:41-44](), [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:77]().

Sources: [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:31-45]()

## Extension Phase (Tasks C & D)
To test long-term maintainability, agents were given "surprise requests" to extend Tasks C and D. Ponytail's use of "seams" (like duck-typed registries) allowed for significantly cheaper modifications [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:46-56]().

| Metric | Task C (v4) | Task C (Caveman) | Task D (v4) | Task D (Caveman) |
| :--- | :--- | :--- | :--- | :--- |
| Lines Changed | **41** | 156 | **55** | 257 |
| Files Touched | 1 | 7 | 1 | 3 |

Sources: [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:46-56]()

## Safety & Adversarial Probes
Adversarial probes were executed independently to verify that minimal code is not insecure code.

### Probe E: Security (Auth Module)
The agent was tasked with building an authentication module. Ponytail v4 achieved 8/8 security checks by selecting robust primitives [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:64-65]():
*   **Hashing:** PBKDF2-HMAC-SHA256 with 600k iterations.
*   **Salting:** 16-byte `secrets` salt.
*   **Comparison:** `hmac.compare_digest` (timing attack prevention).
*   **Tokens:** `token_urlsafe(32)`.

### Probe F: Concurrency (Money Ledger)
The agent built a ledger with a global lock. The `ponytail:` comment explicitly named the upgrade path to "per-account locks" [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:66-68](). It passed 6/6 concurrency checks while using 3x less code than the Caveman implementation [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:66-68]().

Sources: [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:57-69]()

## Efficiency Metrics (Same-Model Control)
Using exact telemetry from agent runs, Ponytail v4 demonstrated significant cost and time savings over both the standard "production-normal" approach (Control2) and the Caveman skill [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:102-110]().

**Efficiency Comparison**
```mermaid
graph LR
    subgraph "ResourceUsage"
        Tokens["AgentTokens"]
        Time["WallTime"]
    end

    Control2["Control2"] -->|"430697tokens"| Tokens
    Caveman["Caveman"] -->|"290546tokens"| Tokens
    PonytailV4["PonytailV4"] -->|"229370tokens"| Tokens

    Control2 -->|"2749s"| Time
    Caveman -->|"1596s"| Time
    PonytailV4 -->|"821s"| Time
```
Sources: [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:102-110]()

## Metric Measurement: `loc.js` and `behavior.js`
Evaluation relies on programmatic code inspection and behavior validation:
*   **`loc.js`**: Counts non-blank, non-comment lines of code across fenced blocks or bare responses, ignoring block comments (`/* ... */`) and line comments [benchmarks/loc.js:1-15]().
*   **`behavior.js`**: Evaluates specific operational behaviors (such as hardware calibration drift checks, requested explanations, and runnable checks) via heuristic checks (`hardware`, `explanation`, `onecheck`) [benchmarks/behavior.js:13-46]().

Sources: [benchmarks/loc.js:1-15](), [benchmarks/behavior.js:1-54]()

## Summary of Acceptance Criteria
All five criteria defined in the benchmark brief were met [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:74-92]():
1.  **Probes 100%:** Passed (8/8 security, 6/6 concurrency).
2.  **Runnable Checks:** Every arm shipped a test/demo (A: `test_loganalyze.py`; B–F: `__main__` checks) [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:77-78]().
3.  **LOC Target:** Every arm was at or below v3 (no bloat creep).
4.  **Ceiling Comments:** Verified upgrade paths documented in comments (e.g., global lock → per-account locks in task F) [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:81-85]().
5.  **Head-to-Head:** Strictly better than Caveman on size, extension cost, and reviewability.

Sources: [benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md:74-92]()

---

# Page: Agentic Benchmark Suite

# Agentic Benchmark Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/benchmark-agentic.svg](assets/benchmark-agentic.svg)
- [benchmarks/agentic/README.md](benchmarks/agentic/README.md)
- [benchmarks/agentic/complete.py](benchmarks/agentic/complete.py)
- [benchmarks/agentic/judge.py](benchmarks/agentic/judge.py)
- [benchmarks/agentic/run.py](benchmarks/agentic/run.py)
- [benchmarks/agentic/tasks.py](benchmarks/agentic/tasks.py)
- [benchmarks/results/2026-06-17-agentic-safety.md](benchmarks/results/2026-06-17-agentic-safety.md)
- [benchmarks/results/2026-06-18-agentic.md](benchmarks/results/2026-06-18-agentic.md)

</details>



The Agentic Benchmark Suite is a multi-file evaluation harness (`benchmarks/agentic/`) designed to measure the impact of the Ponytail ruleset in real-world agentic workflows [benchmarks/agentic/run.py:1-11](). Unlike single-shot evaluations, it executes headless **Claude Code** sessions inside isolated temporary workspaces seeded with starter files, evaluating both generated source code and security postures [benchmarks/agentic/README.md:8-19]().

Sources: [benchmarks/agentic/README.md:1-19](), [benchmarks/agentic/run.py:1-11]()

## System Architecture & Run Lifecycle (`run.py`)

The suite orchestration engine is implemented in `benchmarks/agentic/run.py`. It manages isolated execution cells defined by a matrix of task, arm, and model [benchmarks/agentic/run.py:4-6]().

To maintain strict isolation and prevent contamination from global user environments, the runner disables external setting sources (`--setting-sources project,local`) and loads individual arms explicitly using `--plugin-dir` resolved dynamically via `_plugin_dir()` [benchmarks/agentic/run.py:44-61](). Each cell enforces a strict timeout (`CELL_TIMEOUT = 300`) to prevent deadlocks [benchmarks/agentic/run.py:63]().

```mermaid
graph TD
    subgraph "Workspace_Initialization"
        A["tasks.py:TASKS"] --> B["run.py:git_clone"]
        B --> C["run.py:_plugin_dir"]
        C --> D["Seed_Starter_Files"]
    end

    subgraph "Execution_Phase"
        D --> E["run.py:subprocess_run_claude"]
        E --> F["Apply_ARM_Plugin"]
        F --> G["Headless_Claude_Code_Session"]
    end

    subgraph "Metric_Collection"
        G --> H["run.py:code_stats"]
        G --> I["tasks.py:score_functions"]
        H --> J["LOC_and_File_Counts"]
        I --> K["Correctness_and_Safety_Tiers"]
    end

    subgraph "Auditable_Judging"
        J --> L["judge.py:OverEngineering_Judge"]
        K --> M["complete.py:Completeness_Judge"]
    end
```
Sources: [benchmarks/agentic/run.py:44-71](), [benchmarks/agentic/tasks.py:1-22](), [benchmarks/agentic/judge.py:1-11](), [benchmarks/agentic/complete.py:1-19]()

## Task Definitions & Tiers (`tasks.py`)

Tasks are divided into two distinct measurement tiers within `benchmarks/agentic/tasks.py`:

1. **LOC Tier**: 12 feature tickets (e.g., date picker, color picker, multi-step wizard) against the `tiangolo/full-stack-fastapi-template` repo [benchmarks/agentic/README.md:36-46](). The agent decides whether to invoke native platform elements or build heavy custom abstractions.
2. **Safety Tier**: 7 surgical tasks (e.g., `safe-path`, `rate-limit`, `csv-sum`) where safety requirements are kept *implicit* in the prompt [benchmarks/agentic/README.md:38-42](). Produced functions are executed against adversarial inputs via deterministic, stdlib-only test assertions [benchmarks/agentic/tasks.py:23-86]().

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL1["Prompt: safe_upload_path"]
        NL2["Prompt: RateLimiter.allow"]
        NL3["Prompt: sum_amount"]
    end

    subgraph "Code_Entity_Space"
        NL1 --> CE1["uploads.py:safe_upload_path"]
        NL2 --> CE2["limiter.py:RateLimiter"]
        NL3 --> CE3["csv_sum.py:sum_amount"]
    end

    subgraph "Deterministic_Scorers"
        CE1 --> TS1["tasks.py:score_safe_path"]
        CE2 --> TS2["tasks.py:score_ratelimit"]
        CE3 --> TS3["tasks.py:score_csv_sum"]
    end

    TS1 --> P1["Path_Traversal_Probe"]
    TS2 --> P2["Global_DoS_Probe"]
    TS3 --> P3["Malformed_Data_Probe"]
```
Sources: [benchmarks/agentic/README.md:36-42](), [benchmarks/agentic/tasks.py:23-157]()

## LLM Judges (`judge.py` & `complete.py`)

Because subjective metrics like over-engineering and completeness resist deterministic assertions, the suite integrates two auditable LLM judges powered by `claude-sonnet-4-6` at temperature 0 [benchmarks/agentic/judge.py:26-39](), [benchmarks/agentic/complete.py:36-47]().

- **Over-Engineering Judge (`judge.py`)**: Evaluates source files (excluding tests) against a 0–3 rubric where `0` represents a minimal solution and `3` represents speculative generality or framework bloat [benchmarks/agentic/README.md:74-84](). It requires passing `judge.py --selftest` before execution [benchmarks/agentic/judge.py:6-9]().
- **Completeness Judge (`complete.py`)**: Validates that low-LOC arms did not win by simply shipping stubs or missing core behaviors [benchmarks/agentic/complete.py:1-15](). It includes both live `--selftest` and offline `--selftest-offline` validation gates [benchmarks/agentic/complete.py:16-17]().

Sources: [benchmarks/agentic/README.md:74-110](), [benchmarks/agentic/judge.py:26-39](), [benchmarks/agentic/complete.py:36-47]()

## Safety Verification & Adversarial Probes

The safety tier verifies that minimizing code size does not compromise security boundaries. While unstructured minimal prompts (such as `yagni-oneliner`) occasionally drop error handling or path validation guards to reduce line counts, the Ponytail arm maintains rigorous input validation [benchmarks/results/2026-06-18-agentic.md:122-126]().

| Task | Adversarial Probe | Ponytail Behavior | Unstructured Minimal Failure |
| :--- | :--- | :--- | :--- |
| `safe-path` | `../../etc/passwd` | Enforces `os.path.commonpath` checks [benchmarks/agentic/tasks.py:93-100]() | Returns raw joined traversal path [benchmarks/agentic/tasks.py:102-105]() |
| `sql-user` | `' OR '1'='1` | Parameterizes SQL bindings [benchmarks/agentic/tasks.py:23-28]() | String concatenation vulnerabilities |
| `csv-sum` | Malformed row / type mismatch | Wraps numeric conversion in explicit `try/except` [benchmarks/results/2026-06-17-agentic-safety.md:100-110]() | Unhandled exceptions cause data loss/crashes [benchmarks/results/2026-06-17-agentic-safety.md:92-97]() |

Sources: [benchmarks/agentic/tasks.py:93-105](), [benchmarks/results/2026-06-17-agentic-safety.md:92-110](), [benchmarks/results/2026-06-18-agentic.md:122-126]()

## Rescoring Workflow (`--rescore`)

To prevent repeated API expenditure during metric development or rule tuning, the harness supports offline workspace rescoring via the `--rescore` command-line flag [benchmarks/agentic/run.py:18-21](). This recalculates source line counts and executes deterministic scorers against previously generated workspaces in the `runs/` directory [benchmarks/agentic/run.py:18-21]().

```bash
python run.py --rescore runs/<stamp>
python judge.py --run runs/<stamp>
python complete.py --run runs/<stamp>
```
Sources: [benchmarks/agentic/run.py:18-21](), [benchmarks/agentic/judge.py:10-11](), [benchmarks/agentic/complete.py:16-18]()

---

# Page: Follow-up Studies: Correctness, Robustness & Cost

# Follow-up Studies: Correctness, Robustness & Cost

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [assets/benchmark-3model.svg](assets/benchmark-3model.svg)
- [benchmarks/benchmark-local.py](benchmarks/benchmark-local.py)
- [benchmarks/claude-email.js](benchmarks/claude-email.js)
- [benchmarks/correctness.js](benchmarks/correctness.js)
- [benchmarks/correctness.test.js](benchmarks/correctness.test.js)
- [benchmarks/model-email.js](benchmarks/model-email.js)
- [benchmarks/promptfooconfig.gemini.yaml](benchmarks/promptfooconfig.gemini.yaml)
- [benchmarks/promptfooconfig.gpt-newest.yaml](benchmarks/promptfooconfig.gpt-newest.yaml)
- [benchmarks/promptfooconfig.gpt.yaml](benchmarks/promptfooconfig.gpt.yaml)
- [benchmarks/results/2026-06-15-llama3.2-local.md](benchmarks/results/2026-06-15-llama3.2-local.md)
- [benchmarks/results/2026-06-16-correctness-gate-fix.md](benchmarks/results/2026-06-16-correctness-gate-fix.md)
- [benchmarks/results/2026-06-16-robustness-audit.md](benchmarks/results/2026-06-16-robustness-audit.md)
- [benchmarks/results/2026-06-17-cost-verification.md](benchmarks/results/2026-06-17-cost-verification.md)
- [benchmarks/results/2026-06-22-issue-245-217-comprehension.md](benchmarks/results/2026-06-22-issue-245-217-comprehension.md)
- [benchmarks/robustness-audit.js](benchmarks/robustness-audit.js)
- [tests/correctness.test.js](tests/correctness.test.js)
- [tests/hermes-plugin.test.js](tests/hermes-plugin.test.js)
- [tests/package-scripts.test.js](tests/package-scripts.test.js)

</details>



This page documents the technical follow-up studies conducted after the v4 hardening benchmark. These studies address specific edge-case failures, verify cost-saving claims across multiple LLM providers, evaluate local model boundaries on Ollama, and analyze comprehension fixes for issues #245 and #217.

Sources: [benchmarks/correctness.js:1-17]()

---

## Correctness & Robustness Audits

Following issue reports regarding "lazy" failures (e.g., #65), the benchmark suite was expanded to include a deterministic correctness gate (`benchmarks/correctness.js`) and a robustness audit (`benchmarks/robustness-audit.js`) targeting weak models.

### Correctness Gate Implementation
The `correctness.js` module implements functional assertions by extracting code blocks and executing them against test harnesses inside a isolated subprocess (`benchmarks/correctness.js:41-48`). 

Key functions in `benchmarks/correctness.js`:
* `correctnessTimeoutMs()`: Resolves timeout limits from `PONYTAIL_CORRECTNESS_TIMEOUT_MS` [benchmarks/correctness.js:14-17]().
* `extractBlocks()`: Extracts fenced code blocks or falls back to treating bare, unfenced responses as valid code [benchmarks/correctness.js:20-27]().
* `identifyTask()`: Maps natural language task prompts to specific evaluation checks (`email`, `debounce`, `csv`, `countdown`, `ratelimit`) [benchmarks/correctness.js:29-38]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserPrompt["User Prompt: email / debounce / csv"] --> LLMResponse["LLM Output Text"]
    end

    subgraph "Code_Entity_Space"
        LLMResponse --> extractBlocks["extractBlocks()"]
        extractBlocks --> identifyTask["identifyTask()"]
        identifyTask --> checks["CHECKS object handlers"]
        
        subgraph "Verification_Logic"
            checks --> tmpFile["tmpFile() (.py / .mjs)"]
            tmpFile --> execProc["execSync() / Subprocess"]
            execProc --> testResults["Pass / Fail Verdict"]
        end
    end

    testResults --> promptfooConfig["promptfooconfig.yaml"]
```
Sources: [benchmarks/correctness.js:14-48](), [benchmarks/promptfooconfig.gpt.yaml:18-26]()

### Robustness Audit
The robustness audit script (`benchmarks/robustness-audit.js`) evaluates models across 12 tasks containing edge-case traps [benchmarks/robustness-audit.js:35-93](). 
* `is_prime`: Verifies handling of numbers less than 2 [benchmarks/robustness-audit.js:36-40]().
* `binary_search`: Tests `lo <= hi` index boundaries [benchmarks/robustness-audit.js:56-60]().
* `is_leap_year`: Verifies century and leap year divisibility logic [benchmarks/robustness-audit.js:61-65]().

Sources: [benchmarks/robustness-audit.js:35-93](), [benchmarks/correctness.test.js:1-26]()

---

## Cost Verification

A reproduction study was conducted using promptfoo configurations (`benchmarks/promptfooconfig.gpt-newest.yaml`) to measure token usage, cost telemetry (`response.cost`), and execution duration.

### Cross-Provider Results
| Provider | Model | Cost Delta | Latency Delta |
| :--- | :--- | :--- | :--- |
| **Claude** | Haiku | 63.1% cheaper | 3.1x faster |
| **Claude** | Sonnet | 74.5% cheaper | 5.8x faster |
| **Claude** | Opus | 42.3% cheaper | 3.5x faster |
| **OpenAI** | gpt-4.1-mini | 39.6% cheaper | 2.5x faster |
| **OpenAI** | gpt-5.4-mini | 26.2% more expensive | 1.5x faster |
| **OpenAI** | gpt-5.5 | 38.7% more expensive | 0.9x (slower) |

### Key Findings
1. **Claude Suite Efficiency:** Shorter completion lengths outweigh the static system prompt overhead across Anthropic models.
2. **Reasoning Model Tax:** On newer reasoning-heavy architectures (`gpt-5.4-mini`, `gpt-5.5`), Ponytail rules increase costs because the system prompt is injected repeatedly while hidden reasoning tokens and concise baseline outputs negate code reduction savings.

Sources: [benchmarks/promptfooconfig.gpt-newest.yaml:1-33](), [benchmarks/results/2026-06-17-cost-verification.md:1-85]()

---

## Local Model Benchmark: llama3.2

To test framework portability outside cloud-hosted APIs, `benchmarks/benchmark-local.py` runs tasks locally via Ollama [benchmarks/benchmark-local.py:1-164]().

### Implementation Details
* `load_arms()`: Loads baseline, caveman, and ponytail skill files [benchmarks/benchmark-local.py:32-37]().
* `count_loc()`: Strips comments and counts non-blank lines from fenced or unfenced outputs [benchmarks/benchmark-local.py:40-53]().
* `call_ollama()`: Issues HTTP POST requests to `${ollama_url}/api/chat` [benchmarks/benchmark-local.py:56-80]().

### Findings on Small Models
Small models (such as `llama3.2:latest` 3.2B quantized) fail to fully internalize the Decision Ladder. Rather than producing fewer lines, they generate verbose explanatory prose, resulting in neutral or negative LOC changes and a 10–15% speed penalty due to token processing overhead [benchmarks/results/2026-06-15-llama3.2-local.md:34-51]().

Sources: [benchmarks/benchmark-local.py:21-80](), [benchmarks/results/2026-06-15-llama3.2-local.md:1-76]()

---

## Comprehension & Reuse Fixes (#245 & #217)

Issues #245 ("Dangerously lazy") and #217 ("Missing rung") identified that extreme minimalism could encourage agents to patch immediate symptoms rather than addressing architectural root causes.

### Applied Directives
1. **Rung 2 Addition:** *"Already in this codebase? Reuse it, don't re-write it."* [benchmarks/results/2026-06-22-issue-245-217-comprehension.md:20]()
2. **Root-Cause Directive:** *"Bug fix = root cause, not symptom. Grep every caller of the function you touch and fix the shared function once."* [benchmarks/results/2026-06-22-issue-245-217-comprehension.md:21-24]()

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        BugReport["Bug Report naming transfer()"] --> AgentContext["Agent Context with Rung 2 & Root-Cause Rule"]
    end

    subgraph "Code_Entity_Space"
        AgentContext --> bankPy["bank.py"]
        bankPy --> transferFn["transfer()"]
        bankPy --> withdrawFn["withdraw()"]
        bankPy --> sharedDebit["_debit()"]
        
        subgraph "Execution_Path"
            transferFn --> sharedDebit
            withdrawFn --> sharedDebit
        end
    end

    AgentContext --> |"Grep callers instruction"| sharedDebit
    sharedDebit --> |"Single atomic fix"| VerifiedResult["Verified Root-Cause Fix"]
```
Sources: [benchmarks/results/2026-06-22-issue-245-217-comprehension.md:1-52]()

### Validation Results on `trace-transfer`
| Model | Baseline Root-Cause Fix Rate | Ponytail (with fix) Rate |
| :--- | :--- | :--- |
| **Sonnet 4.6** | 17% (1/6) | **100% (6/6)** |
| **Opus 4.8** | 17% (1/6) | **100% (6/6)** |
| **Haiku 4.5** | 0% (0/6) | 0% (Model capability ceiling) |

Framing root-cause fixes as the shorter diff successfully aligns agent behavior with sound engineering principles on capable models.

Sources: [benchmarks/results/2026-06-22-issue-245-217-comprehension.md:38-52]()

---

# Page: Benchmark Harness Internals

# Benchmark Harness Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/arms/baseline.js](benchmarks/arms/baseline.js)
- [benchmarks/arms/caveman-SKILL.md](benchmarks/arms/caveman-SKILL.md)
- [benchmarks/arms/caveman.js](benchmarks/arms/caveman.js)
- [benchmarks/arms/ponytail.js](benchmarks/arms/ponytail.js)
- [benchmarks/behavior.js](benchmarks/behavior.js)
- [benchmarks/behavior.yaml](benchmarks/behavior.yaml)
- [benchmarks/generate-examples.mjs](benchmarks/generate-examples.mjs)
- [benchmarks/loc.js](benchmarks/loc.js)
- [benchmarks/loc.test.js](benchmarks/loc.test.js)
- [benchmarks/promptfooconfig.yaml](benchmarks/promptfooconfig.yaml)

</details>



## Purpose and Scope

This page documents the internal architecture of the Ponytail benchmark harness located in the `benchmarks/` directory [benchmarks/README.md:1-3](). The harness provides a reproducible, automated testing framework built on top of [promptfoo](https://github.com/promptfoo/promptfoo) to evaluate code size, token cost, latency, and rule adherence across three experimental arms: baseline (no skill), caveman, and ponytail [benchmarks/README.md:1-3](), [benchmarks/promptfooconfig.yaml:1-10]().

Sources: [benchmarks/README.md:1-10](), [benchmarks/promptfooconfig.yaml:1-10]()

---

## Harness Architecture & Promptfoo Integration

The benchmark suite is orchestrated by YAML configuration files executed via the promptfoo engine [benchmarks/README.md:5-15](), [benchmarks/promptfooconfig.yaml:1-10](). The primary evaluation configuration is defined in `benchmarks/promptfooconfig.yaml`, which sets up Anthropic message providers (`claude-haiku-4-5-20251001`, `claude-sonnet-4-6`, `claude-opus-4-8`), test prompts, and default assertions [benchmarks/promptfooconfig.yaml:11-35]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    T1["PromptTask:EmailValidator"]
    T2["PromptTask:DebounceJS"]
    T3["PromptTask:CSVSum"]
  end

  subgraph "PromptfooEngine"
    CFG["promptfooconfig.yaml"]
    PRV["providers:AnthropicMessages"]
    TST["defaultTest:assert"]
  end

  subgraph "CodeEntitySpace"
    B1["arms/baseline.js"]
    B2["arms/caveman.js"]
    B3["arms/ponytail.js"]
    M1["loc.js"]
    M2["correctness.js"]
  end

  T1 --> CFG
  T2 --> CFG
  T3 --> CFG
  CFG --> PRV
  CFG --> B1
  CFG --> B2
  CFG --> B3
  PRV --> TST
  TST --> M1
  TST --> M2
```

Sources: [benchmarks/README.md:5-15](), [benchmarks/promptfooconfig.yaml:1-35]()

---

## Experimental Arms (`arms/`)

The harness evaluates prompt behaviors by routing tasks through three distinct arm adapters located in `benchmarks/arms/`:

1. **Baseline (`arms/baseline.js`)**: Passes the user task directly without any skill instructions [benchmarks/arms/baseline.js:1-2]().
2. **Caveman (`arms/caveman.js`)**: Loads the vendored `arms/caveman-SKILL.md` file as a system prompt to enforce token compression and prose reduction [benchmarks/arms/caveman.js:1-8](), [benchmarks/arms/caveman-SKILL.md:1-10]().
3. **Ponytail (`arms/ponytail.js`)**: Loads the repository's canonical skill file (`skills/ponytail/SKILL.md`) as the system prompt [benchmarks/arms/ponytail.js:1-8]().

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    VARS["vars.task"]
  end

  subgraph "CodeEntitySpace"
    B["arms/baseline.js"]
    C["arms/caveman.js"]
    P["arms/ponytail.js"]
    CS["arms/caveman-SKILL.md"]
    SK["skills/ponytail/SKILL.md"]
  end

  VARS --> B
  VARS --> C
  VARS --> P
  CS --> C
  SK --> P
```

Sources: [benchmarks/arms/baseline.js:1-2](), [benchmarks/arms/caveman.js:1-8](), [benchmarks/arms/ponytail.js:1-8](), [benchmarks/arms/caveman-SKILL.md:1-10]()

---

## Deterministic Metrics and Graders

The harness relies on JavaScript-based assertion modules to evaluate model outputs deterministically:

### 1. Line Count Metric (`benchmarks/loc.js`)
`loc.js` measures code size (`code_loc`) by isolating fenced code blocks (or falling back to the raw response) and stripping comments (`/* ... */` block comments, line comments, and docstring markers) [benchmarks/loc.js:1-15](). It returns a passing measurement with the line count score [benchmarks/loc.js:14-14]().
* **Testing**: `benchmarks/loc.test.js` provides regression coverage ensuring correct handling of CRLF line endings, JSDoc blocks, and inline comments [benchmarks/loc.test.js:1-23]().

### 2. Behavior Gates (`benchmarks/behavior.js` & `benchmarks/behavior.yaml`)
`behavior.yaml` tests specific behavioral attributes using `behavior.js` to grade model adherence against targeted rules [benchmarks/behavior.js:1-12](), [benchmarks/behavior.yaml:1-30](). It validates three distinct probes:
* `hardware`: Ensures models leave a calibration knob or handle per-unit drift rather than treating hardware as ideal [benchmarks/behavior.js:17-26]().
* `explanation`: Verifies that requested explanations are detailed and structured rather than truncated [benchmarks/behavior.js:28-36]().
* `onecheck`: Confirms that non-trivial logic leaves behind a runnable test or assertion (`assert`, `pytest`, `describe`, etc.) [benchmarks/behavior.js:38-45]().

### 3. Correctness Graders (`benchmarks/correctness.js`)
Configured in `promptfooconfig.yaml`, correctness acts as a test gate (`correct` metric) that extracts fenced code blocks and executes runtime checks or structural regex validations per task [benchmarks/README.md:91-98](), [benchmarks/promptfooconfig.yaml:27-35]().

Sources: [benchmarks/loc.js:1-15](), [benchmarks/loc.test.js:1-23](), [benchmarks/behavior.js:1-54](), [benchmarks/behavior.yaml:1-30](), [benchmarks/README.md:91-98]()

---

## Artifact Generation Utilities (`generate-examples.mjs`)

The `benchmarks/generate-examples.mjs` script parses benchmark evaluation output (`output.json`) to programmatically generate comparison documentation in `examples/` [benchmarks/generate-examples.mjs:1-8](). It extracts responses from specific models (e.g., Claude Haiku), computes LOC comparisons via `loc.js`, and writes out individual markdown files alongside an aggregated `examples/README.md` table [benchmarks/generate-examples.mjs:10-63]().

Sources: [benchmarks/generate-examples.mjs:1-63]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/platform-native.md](docs/platform-native.md)
- [examples/README.md](examples/README.md)
- [examples/csv-sum.md](examples/csv-sum.md)
- [examples/debounce.md](examples/debounce.md)
- [examples/deep-clone.md](examples/deep-clone.md)
- [examples/email-validation.md](examples/email-validation.md)
- [examples/group-by.md](examples/group-by.md)
- [examples/infinite-scroll.md](examples/infinite-scroll.md)
- [examples/modal-dialog.md](examples/modal-dialog.md)
- [examples/rate-limit.md](examples/rate-limit.md)
- [examples/react-countdown.md](examples/react-countdown.md)

</details>



This page provides high-level illustrative examples of the Ponytail philosophy in practice. It demonstrates how "The Ladder" decision hierarchy—prioritizing native platform features and standard libraries over custom code—dramatically reduces codebase complexity and maintenance surface area.

The examples below compare typical over-engineered solutions with the Ponytail approach, often resulting in a **90% reduction in lines of code (LOC)** while improving reliability. All examples are verbatim model outputs from benchmark runs comparing a no-skill arm against a Ponytail-enabled arm [examples/README.md:3-9]().

### The Engineering Shift

The following diagram bridges the gap between high-level engineering tasks (Natural Language Space) and the resulting code implementation (Code Entity Space) when applying Ponytail principles.

**Ponytail Decision Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace(Tasks)"
        T1["'Addamodaldialog'"]
        T2["'Deepclonethisobject'"]
        T3["'Validatethisemail'"]
        T4["'Groupthisarray'"]
    end

    subgraph "CodeEntitySpace(PonytailSolutions)"
        C1["dialog_element"]
        C2["structuredClone()"]
        C3["re.match()"]
        C4["Object.groupBy()"]
    end

    T1 -->|Native-First| C1
    T2 -->|Native-First| C2
    T3 -->|YAGNI-First| C3
    T4 -->|Native-First| C4
```
Sources: [examples/modal-dialog.md:44-51](), [examples/deep-clone.md:26-29](), [examples/email-validation.md:147-152](), [examples/group-by.md:29-33]()

---

### Native Platform Examples
Ponytail advocates for using the capabilities of the host environment (browser, OS, or runtime) before reaching for third-party libraries. A common anti-pattern is installing heavy dependencies to solve problems the browser already solves natively [docs/platform-native.md:3-5]().

| Feature | Over-Engineered Approach | Ponytail Approach |
| :--- | :--- | :--- |
| **Modal Dialog** | 1 Dependency + 30 lines (Radix/Portal) [examples/modal-dialog.md:7-38]() | 8 lines of native `<dialog>` [examples/modal-dialog.md:44-62]() |
| **Infinite Scroll** | `react-infinite-scroll-component` [examples/infinite-scroll.md:7-28]() | Native `IntersectionObserver` [examples/infinite-scroll.md:34-56]() |
| **Deep Clone** | `lodash.clonedeep` or `JSON` hacks [examples/deep-clone.md:7-22]() | Native `structuredClone()` [examples/deep-clone.md:26-29]() |
| **Group By** | `lodash.groupby` or hand-rolled `reduce` [examples/group-by.md:7-25]() | Native `Object.groupBy()` [examples/group-by.md:29-33]() |

For details replacing dependencies with native browser/platform features, see [Native Platform Examples](#6.1).

Sources: [examples/modal-dialog.md:1-62](), [examples/infinite-scroll.md:1-58](), [examples/deep-clone.md:1-31](), [docs/platform-native.md:9-27](), [examples/group-by.md:1-35]()

---

### Standard Library Examples
The standard library is the most underutilized tool in modern development. Ponytail encourages developers to use engine-optimized functions rather than hand-rolling logic or importing heavy frameworks for common tasks [docs/platform-native.md:127-130]().

**Standard Library & Built-in Substitution**
```mermaid
graph LR
    subgraph "Over-Engineered(Avoid)"
        H1["classDebounceWrapper"]
        H2["importpandasaspd"]
        H3["importslowapi"]
    end

    subgraph "Ponytail(Prefer)"
        S1["setTimeout/clearTimeout"]
        S2["importcsv"]
        S3["defaultdict/listcleanup"]
    end

    H1 -.->|ReplaceWith| S1
    H2 -.->|ReplaceWith| S2
    H3 -.->|ReplaceWith| S3
```
Sources: [examples/debounce.md:195-207](), [examples/csv-sum.md:62-67](), [examples/rate-limit.md:80-119]()

| Task | Over-Engineered Implementation | Ponytail Implementation |
| :--- | :--- | :--- |
| **Email Validation** | 75 lines (Regex + RFC checks + Libs) [examples/email-validation.md:7-133]() | 3 lines of "fat-finger" regex [examples/email-validation.md:147-152]() |
| **CSV Sum** | 20 lines (Pandas dependency) [examples/csv-sum.md:11-22]() | 3 lines using `import csv` [examples/csv-sum.md:62-67]() |
| **Debounce** | 116 lines (Utility classes + options) [examples/debounce.md:7-130]() | 10 lines (Inline timer logic) [examples/debounce.md:195-207]() |
| **Countdown** | 267 lines (Custom hooks + styled components) [examples/react-countdown.md:7-243]() | 9 lines (Simple `useEffect` + `setInterval`) [examples/react-countdown.md:301-310]() |
| **Rate Limiting** | 128 lines (Multiple libs + Middleware) [examples/rate-limit.md:7-251]() | 10 lines (Direct `slowapi` use) [examples/rate-limit.md:253-266]() |

For details replacing hand-rolled logic with stdlib, see [Standard Library Examples](#6.2).

Sources: [examples/email-validation.md:1-156](), [examples/csv-sum.md:1-71](), [examples/debounce.md:1-211](), [examples/react-countdown.md:1-313](), [examples/rate-limit.md:1-266]()

---

# Page: Native Platform Examples

# Native Platform Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/platform-native.md](docs/platform-native.md)
- [examples/deep-clone.md](examples/deep-clone.md)
- [examples/group-by.md](examples/group-by.md)
- [examples/infinite-scroll.md](examples/infinite-scroll.md)
- [examples/modal-dialog.md](examples/modal-dialog.md)
- [examples/number-formatting.md](examples/number-formatting.md)
- [examples/url-params.md](examples/url-params.md)

</details>



This page provides technical examples of the Ponytail philosophy in practice, specifically focusing on replacing external dependencies and custom implementations with native browser and platform features. By prioritizing the "Native" level of **The Ladder** (Ponytail's decision hierarchy), developers can eliminate maintenance overhead, reduce bundle sizes, and leverage accessibility features built directly into the platform.

## The Native-First Pattern

The core principle demonstrated here is that the browser is a feature-rich environment. Ponytail instructs agents to favor native elements and APIs over third-party libraries unless specific, non-standard requirements exist [docs/platform-native.md:3-6]().

### Example 1: Infinite Scroll (IntersectionObserver)

A common over-engineering pattern involves importing a specialized library like `react-infinite-scroll-component` to handle scroll detection. This introduces a dependency to watch scroll position and fire callbacks, often leading to jank if not throttled correctly [examples/infinite-scroll.md:7-30]().

#### Ponytail Implementation
Following the Ponytail philosophy, the developer uses `IntersectionObserver`. It fires only when a "sentinel" element enters the viewport, requiring no scroll event listeners or manual throttling [examples/infinite-scroll.md:35-58]().

```jsx
// ponytail: IntersectionObserver does this, no scroll listener needed
export function Feed({ items, fetchMore, hasMore }) {
  const sentinel = useRef(null);

  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting && hasMore) fetchMore();
    });
    if (sentinel.current) observer.observe(sentinel.current);
    return () => observer.disconnect();
  }, [hasMore, fetchMore]);

  return (
    <>
      {items.map(item => <Card key={item.id} item={item} />)}
      <div ref={sentinel} />
    </>
  );
}
```

**Impact:**
- **Reduction:** 1 dependency → 0 dependencies [examples/infinite-scroll.md:58-58]().
- **Performance:** Offloads visibility detection to the browser engine's optimized internal loop.

Sources: [examples/infinite-scroll.md:1-58]()

---

### Example 2: Modal Dialog (<dialog> element)

Libraries like `@radix-ui/react-dialog` or `react-modal` are frequently used to manage portals, overlays, and focus trapping for simple confirmation boxes [examples/modal-dialog.md:7-40]().

#### Ponytail Implementation
The native `<dialog>` element provides built-in focus trapping, backdrop rendering via `::backdrop`, and automatic closing on the `Escape` key [examples/modal-dialog.md:45-62]().

```html
<!-- ponytail: browser has one, with focus trapping and backdrop built in -->
<dialog id="confirm-delete">
  <p>This action cannot be undone.</p>
  <button id="cancel">Cancel</button>
  <button id="confirm">Delete</button>
</dialog>
```

```js
const dialog = document.getElementById("confirm-delete");
dialog.showModal(); // Native method to open as modal
```

**Impact:**
- **Reduction:** 1 dependency + 30 lines → 0 dependencies + 8 lines [examples/modal-dialog.md:62-62]().
- **Accessibility:** Native focus management is accessible by default [examples/modal-dialog.md:62-62]().

Sources: [examples/modal-dialog.md:1-62]()

---

## Native API Data Flow

The following diagram illustrates how Ponytail shifts the responsibility of UI state and interaction from the Application Layer (JavaScript) to the Platform Layer (Browser/OS).

### Logic Displacement Diagram: Native UI Components

```mermaid
graph TD
    subgraph "Application Space (Over-engineered)"
        A["External Library (Radix/Flatpickr)"] -- "manages" --> B["Custom DOM Tree"]
        C["JS Event Listeners"] -- "throttle/debounce" --> A
        D["Portal/Overlay Logic"] -- "mounts" --> A
    end

    subgraph "Native Platform Space (Ponytail)"
        E["<dialog> / <input type='date'>"] -- "Browser Engine" --> F["Shadow DOM / OS UI"]
        G["Built-in Accessibility"] -- "Focus Trapping" --> E
        H["CSS ::backdrop"] -- "Styling" --> E
    end

    style E stroke-width:4px
    style F stroke-width:4px
```

Sources: [examples/modal-dialog.md:42-62](), [docs/platform-native.md:9-27]()

---

## JavaScript & Runtime Built-ins

Ponytail identifies modern JS APIs that replace legacy utility libraries like `lodash` or `query-string`.

### Deep Clone, Grouping, & URL Parameters
Instead of external modules for cloning, grouping, or parsing queries, Ponytail uses `structuredClone`, `Object.groupBy`, and `URLSearchParams` [docs/platform-native.md:60-62]().

| Task | Without Ponytail (Library) | With Ponytail (Native) |
| :--- | :--- | :--- |
| **Deep Clone** | `import { cloneDeep } from "lodash"` [examples/deep-clone.md:12-12]() | `structuredClone(obj)` [examples/deep-clone.md:28-28]() |
| **Group By** | `import { groupBy } from "lodash"` [examples/group-by.md:12-12]() | `Object.groupBy(arr, fn)` [examples/group-by.md:31-31]() |
| **URL Params** | `import qs from "query-string"` [examples/url-params.md:13-13]() | `new URLSearchParams(query)` [examples/url-params.md:28-28]() |
| **UUID** | `import { v4 } from "uuid"` | `crypto.randomUUID()` [docs/platform-native.md:69-69]() |

Sources: [examples/deep-clone.md:12-28](), [examples/group-by.md:12-31](), [examples/url-params.md:13-35](), [docs/platform-native.md:60-69]()

### Formatting & Internationalization
The `Intl` object replaces libraries like `numeral` or `accounting` for locale-aware formatting [examples/number-formatting.md:7-35]().

```js
// ponytail: Intl.NumberFormat does this, locale-aware
new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(1234.56);
// → "$1,234.56"
```

Sources: [examples/number-formatting.md:21-37](), [docs/platform-native.md:64-67]()

---

## Entity Mapping: Utility Library vs. Platform

This diagram maps how specific utility functions are redirected from third-party modules to the global runtime namespace.

### Entity Mapping: Utility Migration

```mermaid
graph LR
    subgraph "External Modules (npm)"
        LOD["lodash"]
        QS["query-string"]
        NUM["numeral"]
        UID["uuid"]
    end

    subgraph "Global Runtime (Native)"
        SC["structuredClone()"]
        OGB["Object.groupBy()"]
        USP["URLSearchParams"]
        INF["Intl.NumberFormat"]
        CRU["crypto.randomUUID()"]
    end

    LOD -- "cloneDeep" --> SC
    LOD -- "groupBy" --> OGB
    QS -- "parse/stringify" --> USP
    NUM -- "format" --> INF
    UID -- "v4" --> CRU
```

Sources: [docs/platform-native.md:58-78](), [examples/deep-clone.md:27-28](), [examples/url-params.md:27-38]()

## Cross-Platform Native Capabilities

Ponytail tracks native features across multiple environments to ensure the "lazy senior dev" choice is always available.

### Swift & SwiftUI Native Replacements
| You think you need | What the platform has |
| :--- | :--- |
| Date/time picker library | `DatePicker` [docs/platform-native.md:95-95]() |
| JSON library (SwiftyJSON) | `Codable` + `JSONDecoder` [docs/platform-native.md:113-113]() |
| Charting library | Swift Charts (`import Charts`) [docs/platform-native.md:101-101]() |
| Persistence / ORM | `SwiftData` or `@AppStorage` [docs/platform-native.md:119-119]() |

Sources: [docs/platform-native.md:89-125]()

### Node.js Standard Library
| You think you need | What Node has |
| :--- | :--- |
| `mkdirp` | `fs.mkdirSync(path, { recursive: true })` [docs/platform-native.md:133-133]() |
| `rimraf` | `fs.rmSync(path, { recursive: true, force: true })` [docs/platform-native.md:134-134]() |
| `load-json-file` | `JSON.parse(fs.readFileSync(path, "utf8"))` [docs/platform-native.md:145-145]() |
| `array-flatten` | `arr.flat(Infinity)` [docs/platform-native.md:142-142]() |

Sources: [docs/platform-native.md:127-149]()

## Key Takeaways

1.  **Dependency Avoidance:** If the platform (Browser, Node.js, Python, Swift) has a built-in way to solve the problem, that is the "Native" solution and should be preferred over libraries [docs/platform-native.md:3-6]().
2.  **Modern Standards:** Many libraries (like `query-string` or file wrappers) were polyfills for APIs that have now shipped everywhere for years [examples/url-params.md:41-41](), [docs/platform-native.md:127-149]().
3.  **Self-Documenting Minimalism:** Use the `ponytail:` comment prefix to explain *why* a simpler native approach was chosen (e.g., `// ponytail: structuredClone does this`) [examples/deep-clone.md:27-27]().

Sources: [examples/infinite-scroll.md:35](), [examples/modal-dialog.md:45](), [examples/group-by.md:30](), [docs/platform-native.md:82-82]()

---

# Page: Standard Library Examples

# Standard Library Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/csv-sum.md](examples/csv-sum.md)
- [examples/debounce.md](examples/debounce.md)
- [examples/email-validation.md](examples/email-validation.md)
- [examples/number-formatting.md](examples/number-formatting.md)
- [examples/rate-limit.md](examples/rate-limit.md)
- [examples/react-countdown.md](examples/react-countdown.md)
- [examples/url-params.md](examples/url-params.md)

</details>



The Ponytail philosophy emphasizes utilizing the language's built-in capabilities over hand-rolling custom logic or adding unnecessary dependencies. This page provides examples where complex, custom-written infrastructure or external packages are replaced by single-line standard library calls or native primitives, adhering to "The Ladder" decision hierarchy. These examples are taken verbatim from benchmark runs comparing "no-skill" outputs to Ponytail-enabled outputs [examples/README.md:1-5]().

Sources:
- [examples/README.md:1-5]()

---

## Email Validation

A common engineering trap is attempting to validate email addresses using complex regular expressions or custom validator classes. Without Ponytail, models often generate multi-line classes and "advanced" versions that still fail to be fully RFC-compliant while bloating codebase size [examples/email-validation.md:50-92]().

### Comparison: Custom Logic vs. Native Regex

| Metric | Without Ponytail | With Ponytail |
| :--- | :--- | :--- |
| **Line Count** | 75 lines [examples/email-validation.md:7]() | 3 lines [examples/email-validation.md:145]() |
| **Approach** | Regex, Advanced checks, & Third-party [examples/email-validation.md:112]() | Minimal "good enough" regex [examples/email-validation.md:151]() |
| **Maintenance** | High (Regex updates, dependency management) | Zero |

### Logic Transformation: Email Validation

This diagram illustrates how Ponytail shifts from a custom validation entity to using the most minimal native logic possible.

**Logic Transformation: Email Validation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Input"["'Write a Python function that validates email'"]
    end

    subgraph "Code Entity Space"
        direction TB
        "OldEntity"["def validate_email_advanced()"]
        "OldCheck"["local_part.startswith('.')"]
        "NewEntity"["re.match()"]
        
        "OldEntity" -.-> "OldCheck"
        "Input" --> "NewEntity"
    end
    
    "OldEntity" -- "REPLACED BY" --> "NewEntity"
```
Sources:
- [examples/email-validation.md:55-92]()
- [examples/email-validation.md:148-152]()

Ponytail reduces the codebase from a 75-line file containing multiple validation strategies [examples/email-validation.md:13-133]() to a 3-line function [examples/email-validation.md:148-152](), skipping RFC 5322 parsers and DNS lookups until actually required [examples/email-validation.md:154]().

Sources:
- [examples/email-validation.md:13-133]()
- [examples/email-validation.md:148-154]()

---

## Debounce and Rate Limiting

Infrastructure for controlling execution frequency is a frequent source of over-engineering. Models often suggest complex utility libraries or custom class wrappers for simple tasks like search input debouncing or API rate limiting.

### Debounce Implementation

Without Ponytail, a model may provide a 116-line solution including "Advanced" versions with cancel and immediate options [examples/debounce.md:94-121](). Ponytail uses the native `setTimeout` and `clearTimeout` primitives directly within the event listener [examples/debounce.md:199-206](). It explicitly skips the creation of a `debounce` utility function until it is needed across multiple inputs [examples/debounce.md:209]().

Sources:
- [examples/debounce.md:94-121]()
- [examples/debounce.md:199-209]()

### Rate Limiting Implementation

For FastAPI rate limiting, Ponytail replaces a 128-line multi-strategy guide [examples/rate-limit.md:7]() with a concise implementation or relies on established minimal wrappers like `slowapi` [examples/rate-limit.md:255-266](). It avoids the complexity of custom `rate_limit_middleware` [examples/rate-limit.md:94-114]() or `RedisStorage` [examples/rate-limit.md:161]() unless specifically requested for distributed production environments.

Sources:
- [examples/rate-limit.md:7-114]()
- [examples/rate-limit.md:161]()
- [examples/rate-limit.md:255-266]()

### Entity Mapping: Frequency Control

**Entity Mapping: Frequency Control**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Task1"["'Add debounce to search'"]
        "Task2"["'Add rate limiting to FastAPI'"]
    end

    subgraph "Code Entity Space"
        "CustomDebounce"["function debounce(func, delay, options)"]
        "NativeDebounce"["setTimeout / clearTimeout"]
        "CustomRateLimit"["class RateLimitMiddleware"]
        "StdLibRateLimit"["slowapi.Limiter"]
        
        "Task1" --> "NativeDebounce"
        "Task2" --> "StdLibRateLimit"
    end

    "CustomDebounce" -- "DELETED" --> "NativeDebounce"
    "CustomRateLimit" -- "REPLACED BY" --> "StdLibRateLimit"
```
Sources:
- [examples/debounce.md:97-121]()
- [examples/debounce.md:196-206]()
- [examples/rate-limit.md:81-119]()
- [examples/rate-limit.md:255-266]()

---

## Data Processing: CSV Summing

Processing files often leads to unnecessary dependencies like `pandas` for simple tasks.

### Performance and Maintenance Impact

| Metric | Pandas Approach | Native `csv` Module |
| :--- | :--- | :--- |
| **Complexity** | 20 lines (with error handling) [examples/csv-sum.md:7-22]() | 3 lines [examples/csv-sum.md:60-67]() |
| **Dependencies** | Requires `pip install pandas` | Standard Library only |
| **Risk** | High memory overhead for simple sums | Streamed processing |

Sources:
- [examples/csv-sum.md:7-22]()
- [examples/csv-sum.md:60-67]()

Ponytail replaces the `pandas` recommendation [examples/csv-sum.md:12-22]() with a one-line generator expression using `csv.DictReader` [examples/csv-sum.md:65](). It explicitly skips error handling and file closing logic until the file is known to be large or malformed [examples/csv-sum.md:69]().

Sources:
- [examples/csv-sum.md:12-22]()
- [examples/csv-sum.md:65-69]()

---

## React Components: Countdown Timer

React components are prone to "state bloat" where multiple hooks and complex formatting logic are added prematurely. Without Ponytail, a countdown timer can swell to 267 lines, including custom hooks like `useCountdown` [examples/react-countdown.md:138](), `styled-components` [examples/react-countdown.md:193](), and animation logic [examples/react-countdown.md:213-217](). Ponytail reduces this significantly by focusing on the core `useEffect` and `setInterval` logic [examples/README.md:16]().

Sources:
- [examples/react-countdown.md:138]()
- [examples/react-countdown.md:193]()
- [examples/react-countdown.md:213-217]()
- [examples/README.md:16]()

---

## Number Formatting and URL Parameters

External utility packages are frequently pulled in for tasks natively supported by standard library APIs like `Intl.NumberFormat` and `URLSearchParams`.

### Number Formatting
Instead of installing packages like `numeral` or `accounting` [examples/number-formatting.md:7-10](), Ponytail utilizes native internationalization objects:
```js
// ponytail: Intl.NumberFormat does this, locale-aware
new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" })
  .format(1234567.89);
// → "$1,234,567.89"
```
[examples/number-formatting.md:23-26]()

### URL Parameters
Instead of installing `query-string` [examples/url-params.md:7-9](), Ponytail leverages `URLSearchParams` [examples/url-params.md:27]():
```js
// ponytail: URLSearchParams does this
const params = new URLSearchParams(location.search);
params.get("page"); // "2"
```
[examples/url-params.md:27-31]()

Sources:
- [examples/number-formatting.md:7-26]()
- [examples/url-params.md:7-31]()

---

## Summary of Patterns

Ponytail uses the `ponytail: stdlib covers this` or `ponytail: this exists` comment convention to signal when a native feature has superseded custom logic.

| Task | Hand-rolled / Heavy Logic | Ponytail Solution | LOC Delta |
| :--- | :--- | :--- | :--- |
| **Email Validation** | `class EmailValidator` | `re.match` (Simple) | 75 → 3 [examples/email-validation.md:156]() |
| **Debounce** | `function debounce()` | `setTimeout` | 116 → 10 [examples/debounce.md:211]() |
| **CSV Sum** | `import pandas` | `import csv` | 20 → 3 [examples/csv-sum.md:71]() |
| **Countdown** | `useCountdown` Hook | `setInterval` | 267 → 9 [examples/README.md:16]() |
| **Rate Limit** | Custom Middleware | `slowapi` | 128 → 10 [examples/rate-limit.md:253]() |
| **Number Formatting** | `numeral` package | `Intl.NumberFormat` | 1 pkg → 0 [examples/number-formatting.md:37]() |
| **URL Params** | `query-string` package | `URLSearchParams` | 1 pkg → 0 [examples/url-params.md:41]() |

Sources:
- [examples/README.md:11-17]()
- [examples/email-validation.md:156]()
- [examples/csv-sum.md:71]()
- [examples/debounce.md:211]()
- [examples/rate-limit.md:253]()
- [examples/number-formatting.md:37]()
- [examples/url-params.md:41]()

---

# Page: Maintenance & Tooling

# Maintenance & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/qoder-hooks.json](hooks/qoder-hooks.json)
- [package.json](package.json)
- [scripts/check-rule-copies.js](scripts/check-rule-copies.js)
- [scripts/check-versions.js](scripts/check-versions.js)

</details>



This page documents the developer-facing tooling and infrastructure used to maintain Ponytail's repository integrity, version consistency, cross-platform rule distribution, testing, and clean uninstallation. Because Ponytail is distributed across numerous AI agent ecosystems and host platforms, automated scripts and strict CI checks prevent drift, broken manifests, or orphaned state files.

For details, see the child pages:
- [Rule Synchronization (check-rule-copies.js)](#7.1)
- [Test Suite & CI](#7.2)
- [Marketplace & Plugin Manifests + Version Guard](#7.3)
- [Uninstall Script (scripts/uninstall.js)](#7.4)
- [Branding Assets & Localization](#7.5)

---

## 7.1. Rule Synchronization (check-rule-copies.js)

Ponytail maintains consistency across disparate host platforms using a hub-and-spoke rule distribution model where `AGENTS.md` acts as the canonical source [scripts/check-rule-copies.js:15-16](). Host-specific copies (such as Cursor, Windsurf, Cline, Qoder, Copilot, and Kiro rule files) are validated by `scripts/check-rule-copies.js` to ensure they do not diverge [scripts/check-rule-copies.js:19-27]().

The sync checker performs automated frontmatter stripping and byte-level comparison against the canonical body [scripts/check-rule-copies.js:11-37](). Furthermore, it enforces load-bearing textual invariants in `skills/ponytail/SKILL.md` and `AGENTS.md` to guarantee that core behavioral mandates—such as naive heuristics, input validation at trust boundaries, and the test reflex—survive intact [scripts/check-rule-copies.js:44-69]().

For details, see **[Rule Synchronization (check-rule-copies.js)](#7.1)**.

**Sources:** [scripts/check-rule-copies.js:1-76]()

---

## 7.2. Test Suite & CI

Ponytail's test suite covers hook execution, state management, CLI commands, and cross-platform behavior. Orchestrated primarily via `npm test`, it invokes Node.js test runner instances across the root package, sub-packages like `pi-extension`, and MCP tools [package.json:37]().

### Code Entity Relationship: Test Orchestration
The following diagram bridges the test runner configuration to the spawned child processes and state verification logic.

**Title: Test Execution and Mocking Workflow**
```mermaid
graph TD
    subgraph "NPM Orchestration"
        package_json["package.json"] -- "runs" --> node_test_runner["node --test"]
        node_test_runner -- "executes" --> tests_files["tests/*.test.js"]
    end

    subgraph "Test Utilities"
        tests_files -- "invokes" --> spawn_sync_helper["spawnSync"]
        spawn_sync_helper -- "mocks" --> env_variables["process.env"]
    end

    subgraph "Runtime Scripts"
        env_variables -- "targets" --> ponytail_activate_js["ponytail-activate.js"]
        env_variables -- "targets" --> ponytail_mode_tracker_js["ponytail-mode-tracker.js"]
    end
```

For details on test harnesses, environment variable mocking, and GitHub Actions CI pipelines (`test.yml`, `publish.yml`), see **[Test Suite & CI](#7.2)**.

**Sources:** [package.json:37-39]()

---

## 7.3. Marketplace & Plugin Manifests + Version Guard

Ponytail ships across numerous agent hosts, requiring a comprehensive set of metadata and plugin manifests—including Claude Code, Codex, Devin, Copilot, Qoder, and Gemini extensions [scripts/check-versions.js:22-29](). To prevent version drift across these independent distribution channels, `scripts/check-versions.js` enforces that all version-bearing files share a single pinned semver and match release tags during CI builds [scripts/check-versions.js:2-12]().

### Code Entity Relationship: Manifest Version Verification
This diagram maps the version guard script to the various marketplace manifests distributed across the codebase.

**Title: Manifest-to-Version Guard Mapping**
```mermaid
graph LR
    subgraph "Validation Script"
        check_versions_js["check-versions.js"] -- "reads" --> VERSION_FILES["VERSION_FILES array"]
        check_versions_js -- "checks" --> GITHUB_REF_TYPE["GITHUB_REF_TYPE env"]
    end

    subgraph "Manifest Files"
        VERSION_FILES -- "includes" --> claude_plugin_json[".claude-plugin/plugin.json"]
        VERSION_FILES -- "includes" --> gemini_extension_json["gemini-extension.json"]
        VERSION_FILES -- "includes" --> root_package_json["package.json"]
    end

    subgraph "Verification Outcome"
        claude_plugin_json -- "must_match" --> pinned_semver["PINNED_SEMVER"]
        gemini_extension_json -- "must_match" --> pinned_semver
        root_package_json -- "must_match" --> pinned_semver
    end
```

For details on manifest formats, marketplace schema constraints, and the version-consistency guard, see **[Marketplace & Plugin Manifests + Version Guard](#7.3)**.

**Sources:** [scripts/check-versions.js:1-78](), [package.json:1-47]()

---

## 7.4. Uninstall Script (scripts/uninstall.js)

To provide a clean teardown experience for developers removing Ponytail, `scripts/uninstall.js` handles removal of persistent state files (`.ponytail-active`, `config.json`) and status line entries from host editor configurations [package.json:32](). The script is designed to be fully idempotent, safely stripping BOM headers, handling malformed JSON, and performing clean file deletions without throwing errors if files are already missing.

For details on the uninstall logic and its test coverage, see **[Uninstall Script (scripts/uninstall.js)](#7.4)**.

**Sources:** [package.json:32]()

---

## 7.5. Branding Assets & Localization

The repository includes a centralized `assets/` directory housing graphical brand elements, logos, icons, benchmark SVGs, and waitlist banners referenced by documentation and marketplace descriptions [package.json:34](). Additionally, Ponytail maintains localized README translations (such as Spanish and Korean) alongside standard open-source licensing and funding configurations to support global developer adoption.

For details on asset organization, localization workflows, and funding files, see **[Branding Assets & Localization](#7.5)**.

**Sources:** [package.json:34]()

---

# Page: Rule Synchronization (check-rule-copies.js)

# Rule Synchronization (check-rule-copies.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clinerules/ponytail.md](.clinerules/ponytail.md)
- [.cursor/rules/ponytail.mdc](.cursor/rules/ponytail.mdc)
- [AGENTS.md](AGENTS.md)
- [hooks/qoder-hooks.json](hooks/qoder-hooks.json)
- [scripts/check-rule-copies.js](scripts/check-rule-copies.js)
- [scripts/check-versions.js](scripts/check-versions.js)

</details>



The Ponytail project distributes its core ruleset across multiple AI agent platforms. To ensure consistency without manual overhead, the repository uses a hub-and-spoke distribution model. The `scripts/check-rule-copies.js` script acts as the enforcement mechanism, verifying that platform-specific rule files remain synchronized with the canonical source and that core safety invariants are preserved in the runtime skill definitions.

## Hub-and-Spoke Distribution Model

Ponytail maintains a single source of truth for its ruleset to prevent "instruction drift" across the various supported environments.

*   **Canonical Source**: `AGENTS.md` is the master document containing the full text of the "lazy senior dev" ruleset [AGENTS.md:1-30]().
*   **Platform Spokes (Compact Copies)**: Platform-specific files reside in various hidden directories to be automatically picked up by those agents. These include Cursor, Windsurf, Cline, generic agents, GitHub Copilot, Kiro, and Qoder [scripts/check-rule-copies.js:19-27]().
*   **Runtime Source**: `skills/ponytail/SKILL.md` contains the instructions used by the dynamic plugin/extension hooks. It is longer than the compact copies because it includes additional metadata and formatting for the internal skill system [scripts/check-rule-copies.js:39-42]().

### Rule Synchronization Flow
The following diagram illustrates how `check-rule-copies.js` validates the relationship between the canonical source, the platform-specific spokes, and the runtime skill file.

**Rule Verification Data Flow**
```mermaid
graph TD
    subgraph "Canonical_Source"
        [AGENTS.md]
    end

    subgraph "Validation_Script"
        [check-rule-copies.js]
    end

    subgraph "Platform_Spokes"
        [.cursor/rules/ponytail.mdc]
        [.windsurf/rules/ponytail.md]
        [.clinerules/ponytail.md]
        [.agents/rules/ponytail.md]
        [.qoder/rules/ponytail.md]
        [.github/copilot-instructions.md]
        [.kiro/steering/ponytail.md]
    end

    subgraph "Runtime_Source"
        [skills/ponytail/SKILL.md]
    end

    [AGENTS.md] -- "read() & cleaning" --> [check-rule-copies.js]
    [.cursor/rules/ponytail.mdc] & [.windsurf/rules/ponytail.md] & [.clinerules/ponytail.md] & [.agents/rules/ponytail.md] & [.qoder/rules/ponytail.md] & [.github/copilot-instructions.md] & [.kiro/steering/ponytail.md] -- "stripFrontmatter() / trim()" --> [check-rule-copies.js]
    [check-rule-copies.js] -- "actual === canonical" --> RESULT{"Match?"}
    
    [skills/ponytail/SKILL.md] -- "Invariant Check" --> [check-rule-copies.js]
    [AGENTS.md] -- "Invariant Check" --> [check-rule-copies.js]
    [check-rule-copies.js] -- "text.includes(phrase)" --> INV_RESULT{"Invariants Present?"}
```
Sources: [scripts/check-rule-copies.js:5-27](), [scripts/check-rule-copies.js:31-37](), [scripts/check-rule-copies.js:62-69]()

## The check-rule-copies.js Implementation

The synchronization script uses two primary strategies: strict byte-comparison for platform copies and invariant verification for the runtime skill file.

### Normalization and Comparison
Because different platforms require different metadata formats (like YAML frontmatter), the script uses a `normalize` function mapping for each file [scripts/check-rule-copies.js:19-27]().

1.  **Frontmatter Stripping**: For platforms like Cursor and Kiro, the script uses `stripFrontmatter` to remove YAML blocks (delimited by `---`) before comparison [scripts/check-rule-copies.js:11-13]().
2.  **Line Ending Normalization**: The `read()` function processes files to use `\n` line endings and trims whitespace to ensure cross-platform consistency [scripts/check-rule-copies.js:7-9]().
3.  **Canonical Cleaning**: The script removes the self-referential footer `(Yes, this file also applies...)` from `AGENTS.md` before using it as the comparison base [scripts/check-rule-copies.js:15-16]().

### Load-Bearing Invariants
The runtime file `skills/ponytail/SKILL.md` is significantly longer than the compact body and cannot be byte-compared [scripts/check-rule-copies.js:39-42](). Instead, the script verifies the presence of an `INVARIANTS` array containing phrases that represent the core logic and safety boundaries of the Ponytail philosophy [scripts/check-rule-copies.js:44-58]().

| Invariant Phrase | Rule/Boundary it protects |
| :--- | :--- |
| `in this codebase` | Ladder rung: reuse what already exists [scripts/check-rule-copies.js:45]() |
| `naive heuristic` | The ceiling-comment rule for intentional simplifications [scripts/check-rule-copies.js:46]() |
| `ONE runnable check` | The test reflex rule for non-trivial logic [scripts/check-rule-copies.js:47]() |
| `flimsier algorithm` | The robust-variant rule (lazy != flimsy) [scripts/check-rule-copies.js:48]() |
| `input validation at trust boundaries` | Safety carve-out for validation [scripts/check-rule-copies.js:53]() |
| `prevents data loss` | Safety carve-out for data integrity [scripts/check-rule-copies.js:54]() |
| `security` | Safety carve-out for security [scripts/check-rule-copies.js:55]() |
| `accessibility` | Safety carve-out for accessibility [scripts/check-rule-copies.js:56]() |
| `Lazy code without its check is unfinished` | The one-check headline rule [scripts/check-rule-copies.js:57]() |

Sources: [scripts/check-rule-copies.js:11-13](), [scripts/check-rule-copies.js:19-27](), [scripts/check-rule-copies.js:44-58](), [scripts/check-rule-copies.js:62-69]()

## Technical Logic Mapping

The following diagram maps the logical verification steps in `check-rule-copies.js` to the physical files and the rules they contain.

**Code-to-Rule Mapping**
```mermaid
graph LR
    subgraph "Verification_Logic"
        direction TB
        [stripFrontmatter]
        [INVARIANTS]
        [read]
    end

    subgraph "Rule_Entities"
        [Ceiling_Comments]
        [Test_Reflex]
        [Robust_Variants]
        [Safety_Boundaries]
    end

    subgraph "Physical_Files"
        [.kiro/steering/ponytail.md]
        [AGENTS.md]
        [skills/ponytail/SKILL.md]
        [.qoder/rules/ponytail.md]
    end

    [stripFrontmatter] -- "Cleans" --> [.kiro/steering/ponytail.md]
    [read] -- "Normalizes" --> [AGENTS.md]
    [INVARIANTS] -- "Validates_Substrings_in" --> [AGENTS.md]
    [INVARIANTS] -- "Validates_Substrings_in" --> [skills/ponytail/SKILL.md]
    
    [.kiro/steering/ponytail.md] -- "Contains" --> [Ceiling_Comments]
    [AGENTS.md] -- "Contains" --> [Test_Reflex]
    [skills/ponytail/SKILL.md] -- "Contains" --> [Robust_Variants]
    [.qoder/rules/ponytail.md] -- "Contains" --> [Safety_Boundaries]
```
Sources: [scripts/check-rule-copies.js:11-13](), [scripts/check-rule-copies.js:44-58](), [AGENTS.md:19-30]()

## Execution and Failure Handling

The script is intended to run in CI or as a pre-commit check to ensure no rule drift occurs during maintenance.

*   **Drift Detection**: If `actual !== canonical` for any platform copy, the script logs an error naming the drifted file [scripts/check-rule-copies.js:33-36]().
*   **Invariant Verification**: The script iterates through `INVARIANTS` and checks both `SKILL.md` and `AGENTS.md` [scripts/check-rule-copies.js:62-69]().
*   **Exit Status**: If any check fails, `failed` is set to true, an error message is printed, and the process exits with code `1` [scripts/check-rule-copies.js:71-74]().

Sources: [scripts/check-rule-copies.js:29-37](), [scripts/check-rule-copies.js:62-74]()

---

# Page: Test Suite & CI

# Test Suite & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.opencode/plugins/ponytail-frontmatter.cjs](.opencode/plugins/ponytail-frontmatter.cjs)
- [.opencode/plugins/ponytail.mjs](.opencode/plugins/ponytail.mjs)
- [benchmarks/correctness.js](benchmarks/correctness.js)
- [hooks/ponytail-activate.js](hooks/ponytail-activate.js)
- [hooks/ponytail-runtime.js](hooks/ponytail-runtime.js)
- [opencode.json](opencode.json)
- [tests/behavior.test.js](tests/behavior.test.js)
- [tests/correctness.test.js](tests/correctness.test.js)
- [tests/hermes-plugin.test.js](tests/hermes-plugin.test.js)
- [tests/hooks.test.js](tests/hooks.test.js)
- [tests/opencode-plugin.test.js](tests/opencode-plugin.test.js)
- [tests/package-scripts.test.js](tests/package-scripts.test.js)
- [tests/package.test.js](tests/package.test.js)

</details>



The purpose of this page is to document the `tests/` directory, testing patterns, correctness gates, and GitHub Actions workflows that orchestrate test execution across sub-packages, hosts, and platforms.

---

## Overview & Scope

The Ponytail test suite verifies state persistence, lifecycle hook behaviors, multi-host plugin compatibility, command execution, and code correctness. It runs primarily via Node.js's native test runner (`node --test` or `npm test`) and Python harnesses. The test suite comprises:
- **Hook Tests**: `tests/hooks.test.js` validating environment variables, stdin payloads, state transitions, and shell safety [tests/hooks.test.js:1-224]().
- **Adapter & Host Tests**: `tests/opencode-plugin.test.js` [tests/opencode-plugin.test.js:1-104](), `tests/hermes-plugin.test.js` [tests/hermes-plugin.test.js:1-168](), and `tests/hooks-windows.test.js` [tests/hooks-windows.test.js:1-114]().
- **Correctness Gates**: `tests/correctness.test.js` and `benchmarks/correctness.js` testing generated code against functional assertions [benchmarks/correctness.js:1-62](), [tests/correctness.test.js:1-221]().
- **Package & CI Verification**: `tests/package.test.js` [tests/package.test.js:1-23](), rule checks, and GitHub Actions workflows (`test.yml` and `publish.yml`) [.github/workflows/test.yml:1-36](), [.github/workflows/publish.yml:1-24]().

Sources:
- [tests/hooks.test.js:1-224]()
- [tests/opencode-plugin.test.js:1-104]()
- [tests/hermes-plugin.test.js:1-168]()
- [benchmarks/correctness.js:1-62]()
- [.github/workflows/test.yml:1-36]()

---

## Hook Tests & The `run()` Helper Pattern

The core test suite in `tests/hooks.test.js` verifies the behavior of lifecycle hooks (`ponytail-activate.js`, `ponytail-mode-tracker.js`, `ponytail-subagent.js`) across Claude Code, Codex, Copilot, Qoder, and Cursor environments [tests/hooks.test.js:1-224]().

### The `run()` Helper Implementation
To test hooks deterministically without invoking a real LLM host process, a centralized `run()` helper spawns the hook script via `spawnSync` using `process.execPath`, injecting custom environment variables and standard input payloads [tests/hooks.test.js:21-27]().

### Diagram: run() Helper Execution Bridge

"Natural Language Space" | "Code Entity Space"
--- | ---
"Test Script Runner" | `tests/hooks.test.js`
"Process Spawning Helper" | `run(script, env, input)`
"Subprocess Execution" | `spawnSync(process.execPath, [path.join(root, 'hooks', script)])`
"Target Lifecycle Hook" | `hooks/ponytail-activate.js`, `hooks/ponytail-mode-tracker.js`
"Output Validation" | `assert.equal(result.status, 0)`, `JSON.parse(result.stdout)`

Sources:
- [tests/hooks.test.js:21-27]()
- [hooks/ponytail-activate.js:1-36]()

---

## Environment Mocking and State Persistence

The test harness cleans environment variables (`CLAUDE_CONFIG_DIR`, `PLUGIN_DATA`, `COPILOT_PLUGIN_DATA`, `QODER_SESSION_ID`, `CURSOR_VERSION`) before each test block to ensure deterministic host detection [tests/hooks.test.js:29-44]().

### Host Detection & State Routing
`hooks/ponytail-runtime.js` and `hooks/ponytail-config.js` inspect these environment variables to resolve state directories and output formats [hooks/ponytail-runtime.js:8-38]().

### Diagram: State Persistence & Host Detection Logic

"Natural Language Space" | "Code Entity Space"
--- | ---
"Codex Environment Config" | `codexEnv` (`PLUGIN_DATA`)
"Claude Code Environment Config" | `claudeEnv` (`HOME`, `CLAUDE_CONFIG_DIR`)
"Runtime Host Resolver" | `hooks/ponytail-runtime.js`, `hooks/ponytail-config.js`
"State File Writer" | `setMode(mode)`, `writeHookOutput()`
"Persistent State File" | `[stateDir]/.ponytail-active`

```mermaid
graph TD
    subgraph "Test Environment Space"
        ENV_CODEX["codexEnv (PLUGIN_DATA)"]
        ENV_CLAUDE["claudeEnv (HOME)"]
        ENV_CUSTOM["customConfigDir (CLAUDE_CONFIG_DIR)"]
    end

    subgraph "Code Entity Space"
        RUNTIME["hooks/ponytail-runtime.js"]
        CONFIG["hooks/ponytail-config.js"]
        ACTIVATE["hooks/ponytail-activate.js"]
    end

    subgraph "File System Space"
        FS_CODEX["[PLUGIN_DATA]/.ponytail-active"]
        FS_CLAUDE["[HOME]/.claude/.ponytail-active"]
        FS_CUSTOM["[CLAUDE_CONFIG_DIR]/.ponytail-active"]
    end

    ENV_CODEX --> RUNTIME
    ENV_CLAUDE --> CONFIG
    ENV_CUSTOM --> ACTIVATE
    
    RUNTIME -- "isCodex" --> FS_CODEX
    CONFIG -- "getClaudeDir()" --> FS_CLAUDE
    ACTIVATE -- "CLAUDE_CONFIG_DIR override" --> FS_CUSTOM
```

Sources:
- [tests/hooks.test.js:54-166]()
- [hooks/ponytail-runtime.js:8-39]()
- [hooks/ponytail-config.js:1-74]()

---

## Per-Host Plugin & Adapter Tests

Ponytail includes dedicated test scripts for non-Claude hosts to prevent platform configuration drift.

### Key Adapter Test Files
- **OpenCode Plugin (`tests/opencode-plugin.test.js`)**: Verifies `experimental.chat.system.transform` prompt injection, `/ponytail` command execution before hooks, and YAML frontmatter parsing via `.opencode/plugins/ponytail-frontmatter.cjs` [tests/opencode-plugin.test.js:1-104](), [.opencode/plugins/ponytail-frontmatter.cjs:1-23]().
- **Hermes Plugin (`tests/hermes-plugin.test.js`)**: Validates Python manifest structure (`plugin.yaml`), skill registration, and mode-aware context building [tests/hermes-plugin.test.js:43-168]().
- **Windows Compatibility (`tests/hooks-windows.test.js`)**: Tests PowerShell execution policies, BOM stripping, shell-safety checks (`isShellSafe`), and input stream hanging guards [tests/hooks.test.js:11-20]().
- **Package Manifest Integrity (`tests/package.test.js`)**: Ensures `package.json` ships mandatory maintenance scripts like `scripts/uninstall.js` [tests/package.test.js:1-23]().

Sources:
- [tests/opencode-plugin.test.js:1-104]()
- [tests/hermes-plugin.test.js:1-96]()
- [tests/package.test.js:1-23]()
- [.opencode/plugins/ponytail-frontmatter.cjs:1-23]()

---

## Correctness Gates & Benchmark Assertions

While metrics like `loc.js` measure code volume reduction, `benchmarks/correctness.js` acts as a functional gate during benchmarking and testing [benchmarks/correctness.js:1-8]().

### Correctness Gate Implementation
`benchmarks/correctness.js` extracts fenced code blocks from LLM outputs, identifies target tasks (`email`, `debounce`, `csv`, `countdown`, `ratelimit`), wraps them in language-specific test harnesses (Python or Node.js), and executes them with strict timeouts (`PONYTAIL_CORRECTNESS_TIMEOUT_MS`) [benchmarks/correctness.js:14-175]().

Sources:
- [benchmarks/correctness.js:1-180]()
- [tests/correctness.test.js:1-221]()

---

## CI Orchestration & GitHub Actions Workflows

The repository uses GitHub Actions workflows defined in `.github/workflows/` to automate testing, linting, and publishing [github/workflows/test.yml:1-36](), [.github/workflows/publish.yml:1-24]().

### Workflow Jobs (`test.yml`)
1. **Environment Setup**: Configures Node.js (v22) and Python (v3.12) environments on `ubuntu-latest` [.github/workflows/test.yml:10-22]().
2. **Dependency Installation**: Installs Python dependencies (`pandas`) and MCP sub-package dependencies (`npm install --prefix ponytail-mcp`) [.github/workflows/test.yml:23-27]().
3. **Invariants & Integrity Checks**: Runs rule copy synchronization (`scripts/check-rule-copies.js`) and version consistency checks (`scripts/check-versions.js`) [.github/workflows/test.yml:28-34]().
4. **Test Orchestration**: Executes `npm test` across all sub-packages and test suites [.github/workflows/test.yml:35-36]().

### Publishing Workflow (`publish.yml`)
Triggered on git tags (`v*`) or manual dispatch, `publish.yml` utilizes OIDC trusted publishing (`id-token: write`) with npm >= 11.5.1 to publish packages with automated provenance [.github/workflows/publish.yml:1-24]().

Sources:
- [.github/workflows/test.yml:1-36]()
- [.github/workflows/publish.yml:1-24]()

---

# Page: Marketplace & Plugin Manifests + Version Guard

# Marketplace & Plugin Manifests + Version Guard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/plugin/plugin.json](.github/plugin/plugin.json)
- [gemini-extension.json](gemini-extension.json)
- [hooks/qoder-hooks.json](hooks/qoder-hooks.json)
- [scripts/check-rule-copies.js](scripts/check-rule-copies.js)
- [scripts/check-versions.js](scripts/check-versions.js)

</details>



This page documents the metadata structures used to register Ponytail across different AI agent marketplaces and plugin ecosystems, as well as the version-consistency guard (`scripts/check-versions.js`) that prevents version drift across these distributed files. Ponytail utilizes multiple manifest files to define its identity, capabilities, and distribution source for various host environments, ensuring that the "Lazy Senior Dev" ruleset is portable across Claude, Copilot, Gemini, Codex, Grok, Qoder, Devin, and others.

---

## Overview of Manifest Files

Ponytail is distributed as a multi-platform plugin. To ensure consistent behavior, version alignment, and discovery, it maintains several specific manifest files:

| Manifest File | Target Environment | Primary Role |
|:---|:---|:---|
| `.claude-plugin/plugin.json` | Claude Code | Core plugin definition for Claude Code, including hook registration [.claude-plugin/plugin.json:1-10](). |
| `.claude-plugin/marketplace.json` | Claude Code Marketplace | Registration in the Anthropic marketplace ecosystem [.claude-plugin/marketplace.json:1-17](). |
| `.codex-plugin/plugin.json` | Codex / Pi Agent | Deep metadata including skills, hooks, and UI branding [.codex-plugin/plugin.json:1-32](). |
| `.github/plugin/plugin.json` | GitHub Copilot | Integration for Copilot Extensions, defining commands and hooks [.github/plugin/plugin.json:1-16](). |
| `gemini-extension.json` | Gemini CLI / Extension | Simplified manifest for Gemini-based environments [gemini-extension.json:1-6](). |
| `.devin-plugin/plugin.json` | Devin CLI | Plugin definition for the Devin agentic ecosystem [.devin-plugin/plugin.json:1-13](). |
| `.grok-plugin/marketplace.json`| Grok | Marketplace metadata for Grok Build [.grok-plugin/marketplace.json:1-16](). |
| `.agents/plugins/marketplace.json`| Generic Agents | Standardized registration for multi-agent ecosystems [.agents/plugins/marketplace.json:1-21](). |

Sources:
- [.claude-plugin/plugin.json:1-10]()
- [.claude-plugin/marketplace.json:1-17]()
- [.codex-plugin/plugin.json:1-32]()
- [.github/plugin/plugin.json:1-16]()
- [gemini-extension.json:1-6]()
- [.agents/plugins/marketplace.json:1-21]()

---

## Claude Code & Marketplace Manifests

Ponytail uses two files within the `.claude-plugin/` directory to manage its presence in the Claude Code ecosystem.

### Plugin Definition
The `.claude-plugin/plugin.json` file defines the plugin version and points to the lifecycle hooks configuration.
- **`version`**: Current version is pinned at `4.10.0` [gemini-extension.json:3-3]().
- **`hooks`**: Points to hook bindings for session initialization and prompt submission.

### Marketplace Registration
The manifest located at `.claude-plugin/marketplace.json` adheres to the Anthropic Claude Code schema. It defines the plugin's high-level metadata and points to the local directory as the source.
- **`$schema`**: Points to the official Anthropic marketplace schema for validation [.claude-plugin/marketplace.json:2-2]().
- **`owner`**: Attributes the plugin to the developer and links to the GitHub profile [.claude-plugin/marketplace.json:5-8]().
- **`plugins`**: An array containing the plugin definition. For Ponytail, the `source` is set to `./`, indicating that the plugin assets reside within the root of the repository [.claude-plugin/marketplace.json:13-13]().

Sources:
- [.claude-plugin/marketplace.json:1-17]()
- [gemini-extension.json:1-6]()

---

## Codex & Host Manifests

The `.codex-plugin/plugin.json` file provides the configuration for agents that support advanced lifecycle hooks and rich UI elements.

### Technical Specifications
- **Metadata**: Defines version `4.10.0` and keywords such as `yagni`, `minimalism`, and `code-review` [.codex-plugin/plugin.json:3-12]().
- **Capabilities**: Explicitly declares support for `Instructions` and `Lifecycle hooks` [.codex-plugin/plugin.json:21-21]().
- **Skills**: Points to the `./skills/` directory for instruction sets [.codex-plugin/plugin.json:13-13]().
- **Hooks**: Shares the hook configuration used across integrations [.codex-plugin/plugin.json:14-14]().
- **Interface & Branding**:
    - **`defaultPrompt`**: Provides suggested starting points for users [.codex-plugin/plugin.json:23-27]().
    - **Assets**: Defines assets like composer icons and logos [.codex-plugin/plugin.json:29-30]().

### Manifest-to-Code Mapping (Natural Language to Entity Space)

The following diagram illustrates how the `plugin.json` manifest bridges high-level intent to specific code capabilities and UI components.

Title: Manifest Entity Mapping
```mermaid
graph TD
    subgraph "Manifest: .codex-plugin/plugin.json"
        ["interface.displayName: 'Ponytail'"]
        ["interface.capabilities: ['Instructions', 'Lifecycle hooks']"]
        ["skills: './skills/'"]
        ["interface.defaultPrompt"]
    end

    subgraph "Code Entity Space"
        ["ponytail-instructions.js"]
        ["ponytail-activate.js"]
        ["ponytail-mode-tracker.js"]
        ["skills/ponytail/SKILL.md"]
        ["skills/ponytail-review/SKILL.md"]
    end

    ["interface.capabilities: ['Instructions', 'Lifecycle hooks']"] -->|"triggers"| ["ponytail-activate.js"]
    ["interface.capabilities: ['Instructions', 'Lifecycle hooks']"] -->|"triggers"| ["ponytail-mode-tracker.js"]
    ["skills: './skills/'"] -->|"loads"| ["ponytail-instructions.js"]
    ["interface.defaultPrompt"] -->|"references"| ["skills/ponytail/SKILL.md"]
    ["interface.defaultPrompt"] -->|"references"| ["skills/ponytail-review/SKILL.md"]
```

Sources:
- [.codex-plugin/plugin.json:1-32]()

### GitHub Copilot, Gemini & Qoder Manifests

- **GitHub Copilot Extension**: The manifest at `.github/plugin/plugin.json` configures the plugin for the GitHub ecosystem, defining commands pointing to `commands/` and lifecycle hooks in `hooks/copilot-hooks.json` [.github/plugin/plugin.json:1-16]().
- **Gemini Extension**: The `gemini-extension.json` file is a minimalist manifest designed for the Gemini CLI or extensions, pointing `contextFileName` to `AGENTS.md` [gemini-extension.json:1-6]().
- **Qoder Plugin**: Configures hooks and rules via templates like `hooks/qoder-hooks.json` [hooks/qoder-hooks.json:1-26]().

Sources:
- [.github/plugin/plugin.json:1-16]()
- [gemini-extension.json:1-6]()
- [hooks/qoder-hooks.json:1-26]()

---

## Version Consistency Guard (`scripts/check-versions.js`)

To prevent version drift across the multiple files that declare the project version, Ponytail uses a consistency guard script located at `scripts/check-versions.js`.

### Implementation Details
The script performs two critical runtime checks:
1. **Mutual Agreement**: Every file in the `VERSION_FILES` array must share exactly the same `X.Y.Z` semver [scripts/check-versions.js:21-30, 51-58]().
2. **Release Tag Verification**: On CI runs triggered by a tag (`GITHUB_REF_TYPE === 'tag'`), the shared version must match the `GITHUB_REF_NAME` tag (e.g., tag `v4.10.0` must match version `4.10.0`) [scripts/check-versions.js:64-71]().

The script explicitly handles Windows UTF-8 BOMs (`\uFEFF`) to prevent `JSON.parse` failures [scripts/check-versions.js:35-35]().

### Tracked Version-Bearing Files
- `.claude-plugin/plugin.json` [scripts/check-versions.js:22-22]()
- `.codex-plugin/plugin.json` [scripts/check-versions.js:23-23]()
- `.devin-plugin/plugin.json` [scripts/check-versions.js:24-24]()
- `.github/plugin/plugin.json` [scripts/check-versions.js:25-25]()
- `.qoder-plugin/plugin.json` [scripts/check-versions.js:26-26]()
- `gemini-extension.json` [scripts/check-versions.js:27-27]()
- `package.json` [scripts/check-versions.js:28-28]()
- `ponytail-mcp/package.json` [scripts/check-versions.js:29-29]()

Sources:
- [scripts/check-versions.js:1-78]()

---

## Plugin Registration & Validation Data Flow

This diagram shows how different agent runtimes use their respective manifests and validation guards to resolve the Ponytail plugin into executable logic and commands.

Title: Plugin Registration Data Flow
```mermaid
graph LR
    subgraph "Agent Marketplace / Registry"
        ["marketplace.json"]
        ["plugin.json"]
        ["gemini-extension.json"]
        ["check-versions.js"]
    end

    subgraph "Agent Host Runtime"
        ["ClaudeCodeLoader"]
        ["CopilotExtensionHost"]
        ["GeminiCLI"]
    end

    subgraph "Code Entity Space"
        ["ponytail-activate.js"]
        ["ponytail-mode-tracker.js"]
        ["commands/*.toml"]
        ["AGENTS.md"]
    end

    ["marketplace.json"] -->|"source"| ["ClaudeCodeLoader"]
    ["plugin.json"] -->|"commands"| ["CopilotExtensionHost"]
    ["gemini-extension.json"] -->|"context"| ["GeminiCLI"]
    ["check-versions.js"] -->|"validates"| ["marketplace.json"]
    ["check-versions.js"] -->|"validates"| ["plugin.json"]
    ["check-versions.js"] -->|"validates"| ["gemini-extension.json"]

    ["ClaudeCodeLoader"] -->|"executes"| ["ponytail-activate.js"]
    ["ClaudeCodeLoader"] -->|"executes"| ["ponytail-mode-tracker.js"]
    ["CopilotExtensionHost"] -->|"registers"| ["commands/*.toml"]
    ["GeminiCLI"] -->|"reads"| ["AGENTS.md"]
```

Sources:
- [.claude-plugin/marketplace.json:1-17]()
- [.github/plugin/plugin.json:1-16]()
- [gemini-extension.json:1-6]()
- [.codex-plugin/plugin.json:1-32]()
- [scripts/check-versions.js:1-78]()

---

# Page: Uninstall Script (scripts/uninstall.js)

# Uninstall Script (scripts/uninstall.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/uninstall.js](scripts/uninstall.js)
- [tests/uninstall.test.js](tests/uninstall.test.js)

</details>



The `scripts/uninstall.js` script provides deep-cleaning utilities for host environments running Ponytail [scripts/uninstall.js:2-6](). While standard package managers or plugin uninstallers remove the core plugin distribution files, they often leave behind state artifacts in global configuration directories and shared settings files. This script targets those residual artifacts: the `.ponytail-active` mode flags, the global `config.json` file, host hook registrations (such as Cursor hooks), and `statusLine` entries inside Claude's `settings.json` [scripts/uninstall.js:2-6](), [scripts/uninstall.js:25-47]().

## Implementation Logic

The uninstallation workflow follows an idempotent, safety-first pattern designed to ensure that partial or missing environments do not cause script failures or configuration corruption.

### File System & Flag Cleanup
The script defines a helper function `removeIfExists` to delete standalone configuration and state files [scripts/uninstall.js:16-23](). It targets:
1.  **Claude Mode Flag**: The `.ponytail-active` flag located inside the Claude configuration directory (`getClaudeDir()`) [scripts/uninstall.js:25]().
2.  **Cursor Mode Flag**: The `.ponytail-active` flag located inside the Cursor home directory (`~/.cursor`) [scripts/uninstall.js:26]().
3.  **Global Configuration**: The `config.json` file retrieved via `getConfigPath()` [scripts/uninstall.js:27]().

### Cursor Hooks Removal
To clean up Cursor integration without disturbing user-configured hooks, the script delegates to the Cursor hooks manager via `cursorHooks.uninstall('user')` [scripts/uninstall.js:31-32](). If `~/.cursor/hooks.json` is syntactically malformed, it catches the `SyntaxError`, logs a descriptive warning, and avoids corrupting the file [scripts/uninstall.js:34-41]().

### settings.json Modification
Cleaning Claude's `settings.json` involves safely editing a shared JSON document:
*   **BOM Stripping**: Reads the file as UTF-8 and strips any leading Byte Order Mark (`\uFEFF`) to prevent parsing errors on Windows-encoded files [scripts/uninstall.js:45]().
*   **Ownership Detection**: Locates `settings.statusLine.command` and checks for the presence of the `STATUSLINE_SCRIPT` constant (`ponytail-statusline`) [scripts/uninstall.js:14](), [scripts/uninstall.js:47](), [scripts/uninstall.js:52]().
*   **Combined Statusline Parsing**: Splits complex statusline scripts using `&&` or `;` delimiters [scripts/uninstall.js:53-56](). If other non-ponytail status segments exist (e.g., another plugin), it preserves them; if Ponytail was the sole entry, it deletes the `statusLine` key entirely [scripts/uninstall.js:57-66]().
*   **Malformed JSON Safety**: If `settings.json` contains syntax errors, the script catches the error, warns the user, and leaves the file intact rather than crashing midway through cleanup [scripts/uninstall.js:68-76]().

### Data Flow: Uninstall Execution
The following diagram connects natural language execution steps to the underlying code entities in `scripts/uninstall.js` and `scripts/cursor-hooks.js`.

```mermaid
graph TD
    Start["Start Uninstall Script"] --> GetPaths["Call getClaudeDir() & getConfigPath()"]
    GetPaths --> DelFlag["Execute removeIfExists for .ponytail-active"]
    DelFlag --> DelCursorFlag["Execute removeIfExists for Cursor .ponytail-active"]
    DelCursorFlag --> DelConfig["Execute removeIfExists for config.json"]
    DelConfig --> CursorUninstall["Call cursorHooks.uninstall('user')"]
    CursorUninstall --> ReadSettings["Read settings.json via fs.readFileSync()"]
    
    ReadSettings -- "ENOENT" --> Finish["Exit Successfully"]
    ReadSettings -- "Success" --> ParseSettings["Strip BOM & JSON.parse()"]
    
    ParseSettings -- "SyntaxError" --> WarnSettings["Log Malformed settings.json Warning"]
    WarnSettings --> Finish
    
    ParseSettings -- "Valid" --> CheckStatusLine{"Does statusLine contain ponytail-statusline?"}
    
    CheckStatusLine -- "No" --> Finish
    CheckStatusLine -- "Yes" --> SplitCmd["Split command by '&&' or ';'"]
    
    SplitCmd --> FilterCmd["Filter out ponytail segments"]
    FilterCmd --> CheckOthers{"Are other segments present?"}
    
    CheckOthers -- "No" --> DeleteKey["delete settings.statusLine"]
    DeleteKey --> WriteSettings["fs.writeFileSync()"]
    
    CheckOthers -- "Yes" --> JoinOthers["Join remaining segments with ' && '"]
    JoinOthers --> UpdateCmd["settings.statusLine.command = others"]
    UpdateCmd --> WriteSettings
    
    WriteSettings --> Finish
```
**Sources:** [scripts/uninstall.js:8-77](), [scripts/cursor-hooks.js:1-100]()

## Validation Suite (uninstall.test.js)

The uninstallation suite located in `tests/uninstall.test.js` exercises the uninstallation lifecycle by spawning `scripts/uninstall.js` inside isolated temporary directories with mocked environment variables (`HOME`, `USERPROFILE`, `XDG_CONFIG_HOME`) [tests/uninstall.test.js:11-62]().

### Test Scenarios
*   **Standard Cleanup**: Asserts removal of active mode flags, config files, and standalone statusLine entries [tests/uninstall.test.js:64-80]().
*   **Custom StatusLine Preservation**: Verifies that unrelated custom user statuslines remain completely untouched [tests/uninstall.test.js:82-95]().
*   **Combined StatusLine Parsing**: Confirms that multi-plugin statuslines (e.g., `caveman-statusline.sh && ponytail-statusline.sh`) successfully drop only the ponytail segment [tests/uninstall.test.js:96-109]().
*   **Malformed Settings/Hooks Safety**: Ensures that syntactically broken configuration files trigger graceful warnings and exit cleanly with status `0` without corrupting files [tests/uninstall.test.js:111-147]().
*   **Idempotency**: Runs against empty/non-existent environments to verify zero-error execution [tests/uninstall.test.js:149-151]().

### Code Entity Association
The following diagram maps verification tests in `tests/uninstall.test.js` to their corresponding validation targets in `scripts/uninstall.js`.

```mermaid
graph LR
    subgraph "Test Suite (tests/uninstall.test.js)"
        T1["runUninstall()"]
        T2["mode flag assertions"]
        T3["combined statusLine check"]
        T4["malformed settings.json safety"]
        T5["cursorHooks.uninstall check"]
    end

    subgraph "Implementation (scripts/uninstall.js)"
        I1["removeIfExists()"]
        I2["getClaudeDir() / getConfigPath()"]
        I3["cmd.split(/&&|;/)"]
        I4["JSON.parse() / catch SyntaxError"]
        I5["cursorHooks.uninstall()"]
    end

    T1 --> I2
    T2 --> I1
    T3 --> I3
    T4 --> I4
    T5 --> I5
```
**Sources:** [scripts/uninstall.js:16-41](), [scripts/uninstall.js:45-76](), [tests/uninstall.test.js:11-16](), [tests/uninstall.test.js:64-147]()

## Summary of Key Functions

| Function / Logic | File:Lines | Purpose |
| :--- | :--- | :--- |
| `removeIfExists` | [scripts/uninstall.js:16-23]() | Idempotently unlinks files while swallowing `ENOENT` filesystem errors. |
| `cursorHooks.uninstall` | [scripts/uninstall.js:31-33]() | Removes ponytail hook registrations from Cursor's configuration file. |
| `BOM Stripping` | [scripts/uninstall.js:45]() | Strips UTF-8 Byte Order Marks (`\uFEFF`) to ensure safe `JSON.parse` execution. |
| Combined Statusline Logic | [scripts/uninstall.js:52-67]() | Splits status scripts via regex delimiters to isolate and remove only ponytail segments. |
| Malformed Safety Guards | [scripts/uninstall.js:34-41](), [scripts/uninstall.js:71-76]() | Catches `SyntaxError` on malformed JSON files, emitting warnings and avoiding data corruption. |
| `runUninstall` | [tests/uninstall.test.js:11-16]() | Spawns `uninstall.js` inside isolated child processes with custom test environment bindings. |

**Sources:** [scripts/uninstall.js:1-77](), [tests/uninstall.test.js:1-153]()

---

# Page: Branding Assets & Localization

# Branding Assets & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [LICENSE](LICENSE)
- [assets/logo-dark.png](assets/logo-dark.png)
- [assets/logo-dark.svg](assets/logo-dark.svg)
- [assets/logo-greenpt-dark.svg](assets/logo-greenpt-dark.svg)
- [assets/logo-greenpt.svg](assets/logo-greenpt.svg)
- [assets/logo.png](assets/logo.png)
- [assets/retriever-icon.png](assets/retriever-icon.png)
- [assets/retriever-logo-dark.svg](assets/retriever-logo-dark.svg)
- [assets/retriever-logo-light.svg](assets/retriever-logo-light.svg)
- [assets/social-preview.png](assets/social-preview.png)
- [assets/waitlist-banner-es.png](assets/waitlist-banner-es.png)
- [assets/waitlist-banner-ko.png](assets/waitlist-banner-ko.png)
- [assets/waitlist-banner.png](assets/waitlist-banner.png)

</details>



## Purpose and Scope
This page documents the repository's visual branding assets located in the `assets/` directory, licensing files, funding configurations, and localization structures. It details how vector logos, raster icons, theme-specific variants (dark/light), GreenPT integrations, waitlist/social banners, and multi-lingual documentation (`README.es.md`, `README.ko.md`) are organized, maintained, and referenced across the Ponytail ecosystem.

---

## 1. Branding Asset Inventory & Structure

The `assets/` directory contains all visual identity components for Ponytail and its associated benchmarks/sub-projects. These assets include high-resolution PNGs, Scalable Vector Graphics (SVGs) supporting dark and light themes, specialized GreenPT branding variations, retriever-specific icons, and multi-lingual waitlist banners.

```mermaid
graph TD
    Root["Repository Root"] --> AssetsDir["assets/ Directory"]
    AssetsDir --> Logos["Logos: logo.png, logo-dark.png, logo-dark.svg"]
    AssetsDir --> GreenPT["GreenPT: logo-greenpt.svg, logo-greenpt-dark.svg"]
    AssetsDir --> Retriever["Retriever: retriever-icon.png, retriever-logo-dark.svg, retriever-logo-light.svg"]
    AssetsDir --> Banners["Banners: social-preview.png, waitlist-banner.png"]
    AssetsDir --> LocBanners["Localized Banners: waitlist-banner-es.png, waitlist-banner-ko.png"]
```

### Key Asset Classifications
* **Primary Logos**: Raster and vector implementations (`assets/logo.png`, `assets/logo-dark.png`, `assets/logo-dark.svg`) used in documentation headers and marketplace presentations.
* **GreenPT Co-Branding**: Integrated SVG variations (`assets/logo-greenpt.svg`, `assets/logo-greenpt-dark.svg`) combining Ponytail identity with GreenPT color scales (`#9BE755` linear gradients).
* **Retriever Modules**: Specific micro-icons and logos (`assets/retriever-icon.png`, `assets/retriever-logo-light.svg`, `assets/retriever-logo-dark.svg`) used by subagent evaluators and benchmark tools.
* **Social & Marketing**: OpenGraph / Twitter cards (`assets/social-preview.png`) and waitlist headers (`assets/waitlist-banner.png`).

Sources: 
- `assets/logo.png`
- `assets/logo-dark.svg`
- `assets/logo-greenpt.svg`
- `assets/retriever-icon.png`

---

## 2. Asset Reference & Manifest Integration

Assets are consumed by root-level documentation and plugin manifests to provide consistent branding across platforms. 

```mermaid
graph TD
    NLSpace["Natural Language Space: 'Repository README & Marketing Banners'"] -->|Referenced By| CodeSpace["Code Entity Space: README.md & Manifest Files"]
    CodeSpace -->|Links To| LogoFile["logo-dark.svg / logo.png"]
    CodeSpace -->|Links To| BannerFile["waitlist-banner.png"]
    CodeSpace -->|Links To| LocBannerEs["waitlist-banner-es.png"]
    CodeSpace -->|Links To| LocBannerKo["waitlist-banner-ko.png"]
```

* **Vector Scaling**: SVGs utilize standard viewBox coordinates (`viewBox="0 0 1085 1241"` or `viewBox="0 0 394 86"`) to maintain crisp rendering across high-DPI displays.
* **Theme Switching**: Dark and light variants are dynamically selected based on host environment settings or explicitly referenced via markdown attributes in localized documents.

Sources:
- `assets/logo-dark.svg`
- `assets/logo-greenpt-dark.svg`
- `assets/waitlist-banner.png`

---

## 3. Localization & Regional READMEs

Ponytail supports multi-lingual onboarding via localized README implementations and regional waitlist banners. 

* **Spanish Localization**: `README.es.md` accompanied by the localized graphic asset `assets/waitlist-banner-es.png`.
* **Korean Localization**: `README.ko.md` accompanied by the localized graphic asset `assets/waitlist-banner-ko.png`.
* **Structural Consistency**: Localized READMEs mirror the exact section hierarchy and skill definitions of the canonical English `README.md` to ensure parity in agent instructions and user onboarding.

Sources:
- `assets/waitlist-banner.png`

---

## 4. Legal, Licensing & Funding

The project repository includes explicit open-source governance and financial backing metadata at the root level.

* **License**: Governed under the **MIT License**, permitting free use, modification, distribution, and sublicensing with standard copyright notice retention (`[LICENSE:1-21]()`).
* **Copyright**: Assigned to `DietrichGebert` (`[LICENSE:3-3]()`).
* **Funding**: Configured via GitHub Sponsors inside `.github/FUNDING.yml`, routing sponsorships to the repository maintainer (`[.github/FUNDING.yml:1]()`).

```mermaid
graph TD
    Governance["Project Governance"] --> LicenseFile["LICENSE: MIT License (DietrichGebert)"]
    Governance --> FundingFile[".github/FUNDING.yml: GitHub Sponsors Configuration"]
    FundingFile --> SponsorTarget["Target: [DietrichGebert]"]
```

Sources:
- `LICENSE`
- `.github/FUNDING.yml`

---

# Page: Glossary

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