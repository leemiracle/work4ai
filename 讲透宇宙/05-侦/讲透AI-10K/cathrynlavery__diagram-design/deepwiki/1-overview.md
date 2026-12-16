<!-- source: DeepWiki mcp.deepwiki.com · repo cathrynlavery/diagram-design · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.factory-plugin/plugin.json](.factory-plugin/plugin.json)
- [.gitignore](.gitignore)
- [PRIVACY.md](PRIVACY.md)
- [README.md](README.md)
- [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)
- [assets/composer-icon.png](assets/composer-icon.png)
- [assets/logo.png](assets/logo.png)
- [assets/logo.svg](assets/logo.svg)
- [skills/diagram-design/SKILL.md](skills/diagram-design/SKILL.md)

</details>



`diagram-design` is an opinionated agent skill and design system for creating editorial-quality technical and product diagrams. It moves away from generic, rounded-box visuals in favor of a "confident restraint" aesthetic that can be automatically skinned to match a specific brand's palette and typography [.claude-plugin/plugin.json:2-3]().

The system generates diagrams as standalone HTML files containing inline SVG and CSS, requiring no external dependencies, JavaScript, or build steps [README.md:38]().

### System Architecture

The repository is structured to support **progressive disclosure**. The core logic and routing reside in `SKILL.md`, which serves as a lean index for the LLM. Type-specific rules and conventions are lazy-loaded from the `references/` directory only when a specific diagram type is selected [SKILL.md:13-14]().

**Claude Skill Routing**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt: 'Make an architecture diagram...'"]
    end

    subgraph "CodeEntitySpace"
        SkillRouter["SKILL.md"]
        StyleGate["StyleGuideGate"]
        TypeRef["references/type-architecture.md"]
        StyleGuide["references/style-guide.md"]
        Template["assets/template.html"]
        Output["diagram.html"]

        UserPrompt --> SkillRouter
        SkillRouter -- "SKILL.md:17-34" --> StyleGate
        StyleGate --> StyleGuide
        SkillRouter -- "SKILL.md:85" --> TypeRef
        TypeRef --> Template
        Template --> Output
    end
```
Sources: [SKILL.md:1-34](), [README.md:20-21]()

---

### Supported Diagram Types

The system supports **42 distinct diagram types**, categorized by their structural purpose. Users are encouraged to pick the dominant axis of information rather than hybridizing grammars [SKILL.md:65-81]().

| Category | Diagram Types |
| :--- | :--- |
| **System & Process** | Architecture, Architecture Delta, IT Current-State, High-Level, Process, Data Flow, Flowchart, Sequence, Swimlane, Deployment, Dependency Graph |
| **Data & State** | ER / Data Model, State Machine, Medallion, DP Integration, DP Security Matrix, UML Class, Database Schema |
| **Hierarchy & Containment** | Nested, Tree, Org Chart, Layer Stack, Pyramid / Funnel, Story Map |
| **Analytical & Comparative** | Quadrant, Venn, Timeline, Treemap, Marimekko, Heatmap, Loop / Flywheel, Fishbone, Wardley Map, Kanban, User Journey |
| **Chart Types & Quantitative** | Bar, Dumbbell, Waterfall, Line (Slopegraph, Ridgeline, Streamgraph, Bump), Scatter (Bubble, Beeswarm), Radar / Spider, Polar, Sankey, Gantt |

For details on specific types and their conventions, see **[Visual Types](#3)**.

Sources: [.codex-plugin/plugin.json:3-30](), [SKILL.md:3-4](), [SKILL.md:81-100]()

---

### Agent Integration

`diagram-design` functions as a skill for Claude Code, Codex, Factory Droid, Pi, and other Agent Skills-compatible hosts. It can be installed via the plugin marketplace or by manual clone/symlink [.claude-plugin/plugin.json:1-25](), [.codex-plugin/plugin.json:1-47](), [.factory-plugin/plugin.json:1-25](), [.agents/plugins/marketplace.json:1-20]().

**Integration Workflow**

```mermaid
graph LR
    subgraph "AgentEnvironment"
        CLI["/plugin install diagram-design"]
        Manifest[".claude-plugin/plugin.json"]
    end

    subgraph "SkillExecution"
        Onboarding["references/onboarding.md"]
        Generator["SKILL.md"]
        Assets["assets/templates"]
        Exporter["scripts/export.md"]
    end

    CLI --> Manifest
    Manifest --> Onboarding
    Onboarding --> Generator
    Generator --> Assets
    Assets --> Exporter
```
Sources: [.claude-plugin/plugin.json:1-25](), [.codex-plugin/plugin.json:1-47](), [.factory-plugin/plugin.json:1-25](), [README.md:20-21]()

For installation instructions and first-run setup, see **[Getting Started & Installation](#1.1)**.

---

### Design Philosophy & Semantic Patterns

The core tenet of the repository is **"The highest-quality move is usually deletion"** [SKILL.md:37](). It enforces a "Style Guide Gate" to ensure diagrams remain clean, with a target density of 4/10 [SKILL.md:46]().

*   **Semantic Patterns:** Semantic patterns describe system behavior separately from visual layout, allowing a queue, policy trace, or trust boundary to use the nearest existing type without expanding the type count [SKILL.md:65-79](), [README.md:20-21]().
*   **Onboarding Flow:** The system can fetch a website URL, extract brand tokens, and apply them to `references/style-guide.md` [SKILL.md:25-31]().
*   **Accessible Motion:** Optional motion modes (reveal, step, loop) are supported while maintaining static HTML as the default [README.md:16]().
*   **Import/Export:** The skill can redraw `.drawio`, Mermaid, or Excalidraw sources and export to PNG/SVG [README.md:21]().

For more on editorial principles and the 42-type taxonomy, see **[Design Philosophy](#1.2)**.

Sources: [SKILL.md:35-50](), [README.md:13-28](), [.codex-plugin/plugin.json:29]()

---

### Repository Organization

The `diagram-design` repository is structured to provide a clear separation of concerns and facilitate maintenance and extension.

```mermaid
graph TD
    Repo[("diagram-design Repository")] --> SkillMD["SKILL.md: Main Entry Point"]
    Repo --> References["references/: Style Guide, Type Specs, Patterns"]
    Repo --> Assets["assets/: Templates, Examples, Icons"]
    Repo --> Commands["commands/: Slash Commands"]
    Repo --> Scripts["scripts/: Automation & Verification"]
    Repo --> Docs["docs/: ADRs, Screenshots, Media"]
    Repo --> Plugins["./.claude-plugin, ./.codex-plugin, ./.factory-plugin, ./.agents/plugins: Host Manifests"]

    SkillMD -- "Routes requests" --> References
    References -- "Uses" --> Assets
    Commands -- "Invokes" --> Scripts
    Scripts -- "Generates/Verifies" --> Assets
    Docs -- "Documents" --> Repo
    Plugins -- "Defines skill for" --> Repo
```
Sources: [SKILL.md:1-13](), [.codex-plugin/plugin.json:25](), [README.md:38](), [.claude-plugin/plugin.json:1-25](), [.codex-plugin/plugin.json:1-47](), [.factory-plugin/plugin.json:1-25](), [.agents/plugins/marketplace.json:1-20]()

---

