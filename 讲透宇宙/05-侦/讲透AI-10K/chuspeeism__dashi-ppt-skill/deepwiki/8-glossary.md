<!-- source: DeepWiki mcp.deepwiki.com · repo chuspeeism/dashi-ppt-skill · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [LICENSE](LICENSE)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [npm-dist/README.md](npm-dist/README.md)
- [npm-dist/install.mjs](npm-dist/install.mjs)
- [npm-dist/publish-npm-skill.mjs](npm-dist/publish-npm-skill.mjs)
- [skills/dashi-ppt/SKILL.md](skills/dashi-ppt/SKILL.md)
- [skills/dashi-ppt/project/assets/template-swiss.html](skills/dashi-ppt/project/assets/template-swiss.html)
- [skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js](skills/dashi-ppt/project/assets/vendor/editable-pptx-browser.js)
- [skills/dashi-ppt/project/layout-manifest.json](skills/dashi-ppt/project/layout-manifest.json)
- [skills/dashi-ppt/project/package-lock.json](skills/dashi-ppt/project/package-lock.json)
- [skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs](skills/dashi-ppt/project/scripts/validate-swiss-deck.mjs)
- [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs](skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs)
- [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs](skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs)
- [skills/dashi-ppt/project/src/components/themes/generated-metadata.js](skills/dashi-ppt/project/src/components/themes/generated-metadata.js)
- [skills/dashi-ppt/project/src/prop-contract-core.mjs](skills/dashi-ppt/project/src/prop-contract-core.mjs)

</details>



This page defines the technical terms, abbreviations, and domain concepts used within the `dashi-ppt-skill` codebase. It serves as a bridge between natural language requirements and the underlying code implementation.

## Core Concepts

### Goal Specification (`goal.json`)
The primary input to the rendering pipeline. It is a JSON object that defines the deck's metadata (theme, title, language) and an array of slide objects.
*   **Implementation**: Validated by `validate-goal-spec.mjs`.
*   **Data Flow**: The AI Agent constructs this file; the system then uses it to drive the composition and rendering stages.
*   **Key Fields**: `themePack`, `slides`, `language`, `randomSeed`.

### Theme Pack
A curated collection of visual styles and layouts. The system currently supports 12 themes (`theme01` to `theme12`).
*   **Implementation**: Defined in `GENERATED_THEME_PACKS` within [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:1-122]().
*   **Metadata**: Includes `displayName`, `scenario`, `audience`, and `pageCount`.

### Layout
A specific React component template within a theme. Each theme contains approximately 70-110 unique layouts.
*   **Code Entity**: Identified by a `layout` ID (e.g., `THEME01-001`) and a `key` (e.g., `theme01_page001`).
*   **Registry**: Managed in `GENERATED_THEME_PAGES` [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:124-248]().

### Prop Contract
A schema-like definition that governs which properties (`props`) an agent can modify for a specific layout. It prevents agents from breaking the visual structure by restricting them to "safe" fields.
*   **Core Logic**: [skills/dashi-ppt/project/src/prop-contract-core.mjs]().
*   **Content vs. Decorative**: Contracts distinguish between content fields (editable text/media) and decorative fields (internal theme logic).

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Swiss Deck** | The internal name for the unified, cross-theme deck structure. | `validate-swiss-deck.mjs` |
| **Fill Plan** | A generated guide telling the Agent exactly which fields to fill and their character budgets. | `inspect-fillplan.mjs` |
| **Kicker** | A short, punchy label above a main title (common in editorial layouts). | `defaultProps.kicker` |
| **Media Slot** | A reserved position in a layout for an image or video. | `media-slots.mjs` |
| **Atomic Staging** | The process of installing the skill into a temporary directory before renaming it to the final destination to prevent corruption. | [npm-dist/install.mjs:89-93]() |

---

## Architecture: Natural Language to Code Entity Space

The following diagrams illustrate how high-level concepts map to specific files and functions within the codebase.

### 1. From User Intent to Deck Structure
This diagram shows how a user's request for a "10-page report" is transformed into a structured `goal.json` using the `scaffold` and `query` utilities.

```mermaid
graph TD
    User["User Intent (Natural Language)"] --> Agent["AI Agent (Claude/Doubao)"]
    
    subgraph "Selection & Structure Space"
        Agent -- "1. Query Layouts" --> Query["layout-query.mjs"]
        Query -- "Reads" --> Manifest["layout-manifest.json"]
        Agent -- "2. Create Skeleton" --> Scaffold["goal-scaffold.mjs"]
        Scaffold -- "Generates" --> FillPlan["goal.fill-plan.json"]
    end

    subgraph "Code Entity Space"
        FillPlan -- "Informs" --> GoalJSON["goal.json"]
        GoalJSON -- "Validated by" --> SpecVal["validate-goal-spec.mjs"]
    end
```
**Sources**: [skills/dashi-ppt/SKILL.md:75-78](), [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:57-81]()

### 2. The Prop Validation & Rendering Pipeline
This diagram tracks how raw text from the Agent is validated against "Contracts" before being rendered into the final HTML.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Agent Provided Props (Text/Numbers)"]
    end

    subgraph "Contract Enforcement Space"
        Input --> SafeProps["write-safe-props.mjs"]
        SafeProps --> ContractCore["prop-contract-core.mjs"]
        ContractCore -- "Budget Check" --> CopyContract["copy-contract.mjs"]
    end

    subgraph "Code Entity Space"
        ContractCore --> Render["renderDeck.jsx"]
        Render --> ThemeMeta["generated-metadata.js"]
        ThemeMeta --> HTML["template-swiss.html"]
    end
```
**Sources**: [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-29](), [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:133-212]()

---

## Implementation Details

### Copy Budgets
The system calculates `charLength` and visual-width folding to ensure text does not overflow its container.
*   **Function**: `getCopyBudgetsForLayout(layout)` [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:22-29]().
*   **Logic**: It recursively expands `copyKeyRoots` to find all fillable leaf nodes (strings/numbers) [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:55-60]().

### Media Staging (`media:stage`)
User-provided assets must be localized and optimized before they can be referenced in a `goal.json`.
*   **Process**:
    1.  **Detection**: Identifies file types (images/videos).
    2.  **Transformation**: Converts AVIF to compatible formats; extracts posters from videos.
    3.  **Manifesting**: Writes `.stage-media-manifest.json` for the Agent to reference relative paths.
*   **Source**: [skills/dashi-ppt/SKILL.md:105-107]().

### Exporting (PPTX/PDF)
The export process relies on a proprietary browser-side engine that maps HTML DOM nodes to PPTX shapes.
*   **Entry Point**: `npm run export:pptx`.
*   **Runtime Dependency**: `editable-pptx-browser.js`.
*   **Auth Flow**: Requires a local HTTPS preview server to bypass browser security restrictions for file generation.
*   **Source**: [README.md:164-169](), [skills/dashi-ppt/SKILL.md:97-98]().

---
**Sources**: 
- [README.md:1-169]()
- [skills/dashi-ppt/SKILL.md:1-115]()
- [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:1-290]()
- [skills/dashi-ppt/project/scripts/workflow/copy-contract.mjs:1-162]()
- [skills/dashi-ppt/project/scripts/workflow/inspect-fillplan.mjs:1-170]()
- [npm-dist/install.mjs:1-158]()