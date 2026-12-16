<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page Canvas Plugins · fetched 2026-11-19 -->

# Canvas Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-canvas/.cursor-plugin/plugin.json](docs-canvas/.cursor-plugin/plugin.json)
- [docs-canvas/assets/avatar.png](docs-canvas/assets/avatar.png)
- [pr-review-canvas/.cursor-plugin/plugin.json](pr-review-canvas/.cursor-plugin/plugin.json)
- [pr-review-canvas/assets/avatar.png](pr-review-canvas/assets/avatar.png)
- [pr-review-canvas/skills/pr-review-canvas/SKILL.md](pr-review-canvas/skills/pr-review-canvas/SKILL.md)

</details>



Canvas plugins leverage the Cursor Canvas interface to provide high-density, interactive, and non-linear representations of codebase data. Unlike standard chat responses, these plugins use the `@cursor/sdk` and underlying canvas primitives to render structured layouts including cards, diagrams, tables, and interactive diffs.

The two primary plugins in this category are `pr-review-canvas`, which optimizes pull request reviews by reorganizing diffs by logical importance, and `docs-canvas`, which transforms flat documentation into navigable, multi-section interactive surfaces.

Sources: `[pr-review-canvas/.cursor-plugin/plugin.json:1-30]`, `[docs-canvas/.cursor-plugin/plugin.json:1-29]`

---

## PR Review Canvas (`pr-review-canvas`)

The `pr-review-canvas` plugin is designed to solve file-tree fatigue during code reviews by reorganizing pull request diffs into a hierarchy based on reviewer value rather than alphabetical file paths `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:13-33]`.

### Trigger Phrases and Requirements
*   **Trigger Phrases:** "PR review canvas", "review this PR on a canvas", "walk me through this diff on a canvas", "change-set overview", or when asking for a PR diff walkthrough `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:6-8]()`.
*   **Requirements:** Requires Cursor with Canvas enabled, reading base generation policies from `~/.cursor/skills-cursor/canvas/SKILL.md`, and access to the diff source via `gh pr diff <pr>` `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:15-21]()`. If no PR link is provided, the skill prompts the user instead of guessing local branches `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:23-23]()`.

Sources: `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:1-24]()`

### Core Logic and Implementation
The plugin follows a specific data flow: gathering the diff using the `gh` CLI, categorizing hunks, and applying cognitive aids like pseudocode, example traces, and risk callouts `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:19-52]()`.

#### 1. Change Grouping (The Reviewer Value Model)
Instead of presenting files in standard tree order, the skill groups changes into three tiers ordered by reviewer comprehension value `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:25-33]`:
*   **Core logic:** New behavior, algorithm changes, state transitions, and API surface changes. Shown with full diffs and surrounding context `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:29-29]()`.
*   **Wiring & integration:** Route registration, dependency injection, and config plumbing. Condensed to show enough to confirm correctness `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:30-30]()`.
*   **Boilerplate & mechanical:** Import reordering, renames, generated code, formatting, and type re-exports. Summarized as a file list and stats without inline diffs `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:31-31]()`.

#### 2. Cognitive Enhancements and Risk Callouts
To assist the reviewer, the plugin layers metadata and targeted callouts onto the diffs:
*   **Pseudocode Summaries:** Strips away syntax and error handling to expose dense algorithms or control flows in a few lines `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:35-39]()`.
*   **Example Traces:** Walks a small, concrete input through old and new code paths side-by-side to highlight where behavior diverges `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:41-45]()`.
*   **Inline Risk Callouts:** Visually separates surprising, risky, or easy-to-miss hunks, pairing them with short tags (e.g., `"Subtle"`, `"Breaking"`, `"Race condition"`, `"Perf"`) and a one-sentence explanation `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:47-51]()`.

Sources: `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:25-52]()`

### Data Flow: PR to Canvas

Title: "pr-review-canvas Data Transformation"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserPrompt["User: 'Review PR #123'"]
    end

    subgraph CodeEntitySpace
        GH_CLI["gh pr diff <pr>"]
        SKILL["pr-review-canvas/skills/pr-review-canvas/SKILL.md"]
        SDK["Canvas SDK (~/.cursor/skills-cursor/canvas/sdk/index.d.ts)"]
        
        UserPrompt --> SKILL
        SKILL --> GH_CLI
        GH_CLI --> Categorizer["Hunk Categorizer Logic"]
        
        Categorizer -- "Core Logic" --> CoreView["Full Diff + Pseudocode"]
        Categorizer -- "Wiring" --> WiringView["Condensed Diff"]
        Categorizer -- "Boilerplate" --> SummaryView["Stats List"]
        
        CoreView --> SDK
        WiringView --> SDK
        SummaryView --> SDK
    end
```
Sources: `[pr-review-canvas/skills/pr-review-canvas/SKILL.md:15-51]`, `[pr-review-canvas/.cursor-plugin/plugin.json:1-30]()`

---

## Docs Canvas (`docs-canvas`)

The `docs-canvas` plugin transforms flat documentation (architecture notes, API references, runbooks) into a non-linear, navigable canvas surface `[docs-canvas/.cursor-plugin/plugin.json:1-29]()`.

### Trigger Phrases and Source Material
*   **Trigger Phrases:** "docs canvas", "documentation overview", "architecture walkthrough", "API reference page", or requests to render documentation as an interactive canvas `[docs-canvas/.cursor-plugin/plugin.json:14-20]()`.
*   **Source Material:** Markdown directories, URLs, inline outlines, or specific codebase architecture questions.

Sources: `[docs-canvas/.cursor-plugin/plugin.json:1-29]()`

### Canvas Layout Structure
The `docs-canvas` design pattern enforces a structured, multi-section layout to ensure consistency across technical documentation:
*   **Overview Card:** Summarizes purpose, scope, and target audience.
*   **Table of Contents:** A pinned/sticky navigation element for jumping between sections.
*   **Mixed Prose / Code / Diagram Sections:** Core body areas combining explanatory text, live code blocks, and Mermaid diagrams.
*   **References Section:** Links to related documents, RFCs, and source file citations.

Sources: `[docs-canvas/.cursor-plugin/plugin.json:1-29]()`

### Component Mapping

Title: "docs-canvas Component Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        DocSource["Markdown / Architecture Notes"]
    end

    subgraph CodeEntitySpace
        PLUGIN_JSON["docs-canvas/.cursor-plugin/plugin.json"]
        CANVAS_SDK["Canvas SDK Components"]
        
        DocSource --> PLUGIN_JSON
        PLUGIN_JSON --> TOC["Table of Contents Primitive"]
        PLUGIN_JSON --> DIAGRAM["Mermaid / DAG Layout"]
        PLUGIN_JSON --> CALLOUT["Callout Primitive (Warning/Note)"]
        PLUGIN_JSON --> TABLE["API Table Primitive"]
        
        TOC --> CANVAS_SDK
        DIAGRAM --> CANVAS_SDK
        CALLOUT --> CANVAS_SDK
        TABLE --> CANVAS_SDK
    end
```
Sources: `[docs-canvas/.cursor-plugin/plugin.json:1-29]()`

---

## Shared Canvas Infrastructure

Both canvas plugins share common configuration contracts and SDK dependencies.

### Plugin Manifests
Each plugin is defined by a `plugin.json` manifest specifying its name, version, category (`developer-tools`), and skills directory path `[pr-review-canvas/.cursor-plugin/plugin.json:1-30]`, `[docs-canvas/.cursor-plugin/plugin.json:1-29]`. They utilize custom branding assets stored in `assets/avatar.png` `[pr-review-canvas/assets/avatar.png:1-3]`, `[docs-canvas/assets/avatar.png:1-3]`.

Sources: `[pr-review-canvas/.cursor-plugin/plugin.json:1-30]`, `[docs-canvas/.cursor-plugin/plugin.json:1-29]`

---

