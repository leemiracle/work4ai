<!-- source: DeepWiki mcp.deepwiki.com · repo DietrichGebert/ponytail · page 1 Overview · fetched 2026-11-19 -->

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

