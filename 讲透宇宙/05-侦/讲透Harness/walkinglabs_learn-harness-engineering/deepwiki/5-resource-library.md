<!-- source: DeepWiki mcp.deepwiki.com · repo walkinglabs/learn-harness-engineering · page 5 Resource Library · fetched 2026-11-13 -->

# Resource Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/en/projects/index.md](docs/en/projects/index.md)
- [docs/zh/projects/index.md](docs/zh/projects/index.md)

</details>



The **Resource Library** serves as a centralized repository of copy-ready templates, reference guides, and advanced standard operating procedures (SOPs) designed to bridge the gap between raw LLM capabilities and reliable engineering output. These resources are located in the `docs/en/resources` and `docs/zh/resources` directories and are categorized into minimal starting points, comprehensive reference flows, and high-maturity enterprise packs.

The library is designed to support the **Harness Pattern**, where the environment governs the agent's execution through five key subsystems: Instructions, State, Verification, Scope, and Session Lifecycle [README.md:60-77]().

## Resource Hierarchy and Mapping

The library transitions from simple markdown-based guidance to complex, multi-layered architectural standards. The following diagram illustrates how these resources map to the internal system entities used by coding agents like `claude-code`.

### From Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space (Resources)"
        A["Minimal Templates"] -- "Defines" --> B["AGENTS.md / CLAUDE.md"]
        C["Reference Guides"] -- "Standardizes" --> D["Startup Playbook"]
        E["OpenAI Advanced Pack"] -- "Enforces" --> F["Layered Domain SOPs"]
    end

    subgraph "Code Entity Space (Implementation)"
        B --> G["docs/resources/en/minimal/"]
        D --> H["docs/resources/en/reference/"]
        F --> I["docs/resources/en/openai-advanced/"]
        
        G -- "Loaded by" --> J["Agent System Prompt"]
        H -- "Configures" --> K["init.sh / Shell Environment"]
        I -- "Validates" --> L["evaluator-rubric.md / CI Pipeline"]
    end
```
Sources: [README.md:88-109](), [CLAUDE.md:32-38](), [CLAUDE.md:56-59]()

## Minimal Harness Templates

The **Minimal Harness** is the entry point for any project seeking to improve agent reliability without heavy infrastructure. It focuses on the "Progressive Disclosure" pattern, where a small entry point file links to more detailed documentation only when the agent needs it [CLAUDE.md:57-57]().

Key components include:
*   **`AGENTS.md` & `CLAUDE.md`**: The primary entry points for the agent to understand project rules and available commands [CLAUDE.md:1-28]().
*   **`feature_list.json`**: A structured schema for defining task scope and "Definition of Done" [README.md:101-106]().
*   **`init.sh`**: A lifecycle script to ensure the agent starts in a known-good state [README.md:103-103]().
*   **`session-handoff.md`**: A template for maintaining continuity across multiple LLM context windows [README.md:105-105]().

For details, see [Minimal Harness Templates](#5.1).

Sources: [README.md:91-107](), [CLAUDE.md:51-59]()

## Reference Guides and OpenAI Advanced Pack

For complex repositories, the library provides advanced architectural patterns and verification strategies. These resources are modeled after the high-investment harnesses used by research labs to achieve qualitative shifts in agent performance [README.md:53-57]().

### The Verification and State Pipeline

```mermaid
graph LR
    subgraph "Lifecycle Management"
        INIT["init.sh"] --> STATE["claude-progress.md"]
    end

    subgraph "Verification Loop"
        STATE --> TEST["npm run test"]
        TEST --> LINT["npm run check"]
        LINT --> EVAL["evaluator-rubric.md"]
    end

    subgraph "Persistence"
        EVAL --> HANDOFF["session-handoff.md"]
        HANDOFF --> GIT["git commit"]
    end

    style INIT stroke-dasharray: 5 5
    style EVAL stroke-width:2px
```
Sources: [README.md:60-77](), [CLAUDE.md:21-28](), [CLAUDE.md:56-59]()

### Advanced Pack Highlights
*   **Initializer Playbook**: A step-by-step guide for agents to "boot up" in a new repository, including method mapping and prompt calibration.
*   **Layered Domain Architecture SOPs**: Standards for maintaining clean separation between Main, Preload, and Renderer processes in Electron-based applications [CLAUDE.md:40-49]().
*   **Quality Scoring**: The `evaluator-rubric.md` provides a structured way for a secondary "Evaluator" agent to grade the "Generator" agent's work, preventing premature declarations of victory [README.md:121-121]().

For details, see [Reference Guides and OpenAI Advanced Pack](#5.2).

Sources: [README.md:119-124](), [CLAUDE.md:32-38](), [docs/en/projects/index.md:13-13]()

## Library Structure Overview

The resources are organized to support both English and Chinese practitioners, ensuring that the harness files remain "agent-readable" regardless of the primary language of the developers [CLAUDE.md:60-63]().

| Category | Key Files | Purpose |
| :--- | :--- | :--- |
| **Templates** | `AGENTS.md`, `feature_list.json`, `init.sh` | Core harness scaffolding for new projects. |
| **State** | `claude-progress.md`, `session-handoff.md` | Persistence of task status across context resets. |
| **Verification** | `evaluator-rubric.md`, `clean-state-checklist.md` | Ensuring "Definition of Done" is met via proof. |
| **Advanced** | `layered-architecture.md`, `method-map.md` | SOPs for complex system-of-record applications. |

Sources: [README.md:88-109](), [CLAUDE.md:30-38](), [CLAUDE.md:51-59]()

---

