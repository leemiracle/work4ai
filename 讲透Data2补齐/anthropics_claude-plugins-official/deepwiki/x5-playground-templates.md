<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page Playground Templates · fetched 2026-11-22 -->

# Playground Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/playground/.claude-plugin/plugin.json](plugins/playground/.claude-plugin/plugin.json)
- [plugins/playground/README.md](plugins/playground/README.md)
- [plugins/playground/skills/playground/SKILL.md](plugins/playground/skills/playground/SKILL.md)
- [plugins/playground/skills/playground/templates/code-map.md](plugins/playground/skills/playground/templates/code-map.md)
- [plugins/playground/skills/playground/templates/concept-map.md](plugins/playground/skills/playground/templates/concept-map.md)
- [plugins/playground/skills/playground/templates/data-explorer.md](plugins/playground/skills/playground/templates/data-explorer.md)
- [plugins/playground/skills/playground/templates/design-playground.md](plugins/playground/skills/playground/templates/design-playground.md)
- [plugins/playground/skills/playground/templates/diff-review.md](plugins/playground/skills/playground/templates/diff-review.md)
- [plugins/playground/skills/playground/templates/document-critique.md](plugins/playground/skills/playground/templates/document-critique.md)

</details>



This page documents the six templates in the `playground` skill: `design-playground`, `data-explorer`, `concept-map`, `document-critique`, `diff-review`, and `code-map`. Each template describes an interaction pattern for a self-contained HTML playground, where users explore a topic through controls or visualizations and produce a prompt to copy back into Claude. [plugins/playground/README.md:3-12]()[plugins/playground/skills/playground/SKILL.md:8-24]()

Sources: [plugins/playground/README.md:3-24](), [plugins/playground/skills/playground/SKILL.md:8-24]()

## Overview

The `playground` plugin provides a skill for creating interactive HTML explorers. The skill identifies a playground type, loads the closest matching template from `templates/`, and uses the template as a guide; if a request does not fit a template, the skill says to adapt the closest one. After writing the HTML file, the skill instructs Claude to open it in the browser. [plugins/playground/skills/playground/SKILL.md:14-25]()

The six templates describe different ways to collect user input and translate it into useful prompt context: controls and previews for design or data work, canvas-based exploration for concept maps, and feedback workflows for documents, diffs, and code maps. [plugins/playground/skills/playground/templates/design-playground.md:1-20]()[plugins/playground/skills/playground/templates/data-explorer.md:1-22]()[plugins/playground/skills/playground/templates/concept-map.md:1-21]()[plugins/playground/skills/playground/templates/document-critique.md:1-42]()[plugins/playground/skills/playground/templates/diff-review.md:1-22]()[plugins/playground/skills/playground/templates/code-map.md:1-23]()

**Title: Playground Template Architecture**

```mermaid
graph TB
    subgraph "PlaygroundTemplateSystem"
        TEMP_DIR["plugins/playground/skills/playground/templates/"]
        DESIGN["design-playground.md"]
        DATA["data-explorer.md"]
        CONCEPT["concept-map.md"]
        DOC["document-critique.md"]
        DIFF["diff-review.md"]
        CODE["code-map.md"]
    end

    subgraph "CoreImplementationPatterns"
        STATE["single state object"]
        UPDATE["updateAll()"]
        PREVIEW["renderPreview()"]
        PROMPT["updatePrompt() or updatePromptOutput()"]
        COPY["copy button and clipboard"]
    end

    TEMP_DIR --> DESIGN
    TEMP_DIR --> DATA
    TEMP_DIR --> CONCEPT
    TEMP_DIR --> DOC
    TEMP_DIR --> DIFF
    TEMP_DIR --> CODE

    DESIGN --> STATE
    DATA --> STATE
    CONCEPT --> STATE
    DOC --> STATE
    DIFF --> STATE
    CODE --> STATE
    STATE --> UPDATE
    UPDATE --> PREVIEW
    UPDATE --> PROMPT
    PROMPT --> COPY
```

The skill names the six template files and specifies a shared state-management pattern in which controls write to a single state object and rendering and prompt generation read from it. The templates describe their own interaction and prompt patterns; `updateAll()` is the core skill example, while `updatePrompt()` and `updatePromptOutput()` are examples in individual templates. [plugins/playground/skills/playground/SKILL.md:16-24]()[plugins/playground/skills/playground/SKILL.md:36-48]()[plugins/playground/skills/playground/templates/document-critique.md:102-132]()[plugins/playground/skills/playground/templates/diff-review.md:98-126]()

Sources: [plugins/playground/skills/playground/SKILL.md:16-48](), [plugins/playground/skills/playground/templates/document-critique.md:102-132](), [plugins/playground/skills/playground/templates/diff-review.md:98-126]()

## Template Categories

| Template | Primary use case | Key interaction |
| :--- | :--- | :--- |
| `design-playground` | Components, layouts, spacing, color, typography, animation, and responsive behavior [plugins/playground/skills/playground/templates/design-playground.md:1-3]() | Sliders, toggles, dropdowns, color controls, and clickable layout choices [plugins/playground/skills/playground/templates/design-playground.md:23-32]() |
| `data-explorer` | SQL, APIs, pipelines, regex, and structured configuration [plugins/playground/skills/playground/templates/data-explorer.md:1-3]() | Selectable items, filter rows, dropdowns, limits, ordering, and toggles [plugins/playground/skills/playground/templates/data-explorer.md:24-33]() |
| `concept-map` | Learning, knowledge gaps, scope mapping, and task decomposition [plugins/playground/skills/playground/templates/concept-map.md:1-3]() | Draggable nodes, relationship selection, knowledge-level controls, and actions [plugins/playground/skills/playground/templates/concept-map.md:23-31]() |
| `document-critique` | Reviews of READMEs, `SKILL.md` files, specifications, proposals, and other text [plugins/playground/skills/playground/templates/document-critique.md:1-3]() | Approve, reject, or comment on suggestions [plugins/playground/skills/playground/templates/document-critique.md:22-42]() |
| `diff-review` | Git commits, pull requests, and other code diffs [plugins/playground/skills/playground/templates/diff-review.md:1-3]() | Click a diff line to add a comment that contributes to a review prompt [plugins/playground/skills/playground/templates/diff-review.md:24-31]() |
| `code-map` | Codebase architecture, component relationships, and data flow [plugins/playground/skills/playground/templates/code-map.md:1-3]() | SVG canvas, view and layer controls, connection filters, and click-to-comment [plugins/playground/skills/playground/templates/code-map.md:25-33]() |

Sources: [plugins/playground/skills/playground/SKILL.md:16-24](), [plugins/playground/skills/playground/templates/design-playground.md:1-3]()[plugins/playground/skills/playground/templates/design-playground.md:23-32](), [plugins/playground/skills/playground/templates/data-explorer.md:1-3]()[plugins/playground/skills/playground/templates/data-explorer.md:24-33](), [plugins/playground/skills/playground/templates/concept-map.md:1-3]()[plugins/playground/skills/playground/templates/concept-map.md:23-31](), [plugins/playground/skills/playground/templates/document-critique.md:1-3]()[plugins/playground/skills/playground/templates/document-critique.md:22-42](), [plugins/playground/skills/playground/templates/diff-review.md:1-3]()[plugins/playground/skills/playground/templates/diff-review.md:24-31](), [plugins/playground/skills/playground/templates/code-map.md:1-3]()[plugins/playground/skills/playground/templates/code-map.md:25-33]()

## Visual & Design Templates

### Design Playground

Use `design-playground` for visual design decisions involving components, layouts, spacing, color, typography, animation, and responsive behavior. Its layout puts controls beside a live preview and prompt output. [plugins/playground/skills/playground/templates/design-playground.md:1-20]()

- **Controls:** Choose controls that fit the design decision: sliders for sizes and spacing, toggles for on/off features, dropdowns for options, hue/saturation/lightness sliders for colors, clickable cards for layout structures, and a viewport-width slider for responsive behavior. [plugins/playground/skills/playground/templates/design-playground.md:23-32]()
- **Preview rendering:** The example `renderPreview()` reads values from `state` and assigns CSS properties such as `borderRadius`, `padding`, and `boxShadow` to the element with ID `preview`. The template recommends showing the preview against light and dark backgrounds when relevant, with a context toggle. [plugins/playground/skills/playground/templates/design-playground.md:34-49]()
- **Prompt strategy:** Generate a developer-facing direction rather than a raw list of settings. The template recommends Tailwind classes for Tailwind projects and CSS properties for raw CSS projects. [plugins/playground/skills/playground/templates/design-playground.md:51-57]()

**Title: Design Controls to CSS and Prompt**

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        REQUEST["visual design request"]
        DIRECTION["developer-facing design direction"]
    end

    subgraph "CodeEntitySpace"
        STATE["state"]
        RENDER["renderPreview()"]
        PREVIEW["document.getElementById('preview')"]
        CSS["borderRadius padding boxShadow"]
    end

    REQUEST --> STATE
    STATE --> RENDER
    RENDER --> PREVIEW
    PREVIEW --> CSS
    STATE --> DIRECTION
```

The template connects configurable design values to `renderPreview()`, which applies them to the preview element, and recommends expressing the resulting choices as a developer-facing prompt. [plugins/playground/skills/playground/templates/design-playground.md:34-57]()

Sources: [plugins/playground/skills/playground/templates/design-playground.md:1-20](), [plugins/playground/skills/playground/templates/design-playground.md:23-32](), [plugins/playground/skills/playground/templates/design-playground.md:34-57]()

### Data Explorer

Use `data-explorer` for structured configuration tasks such as SQL query building, API design, data pipelines, regex building, and cron schedules. Its layout groups controls on one side and shows formatted output and prompt output on the other. [plugins/playground/skills/playground/templates/data-explorer.md:1-22]()

- **Interaction:** Use cards or chips to select items such as tables, columns, or HTTP methods; add filter rows with dropdowns and inputs; and use dropdowns, sliders, or toggles for joins, aggregations, limits, ordering, and optional features. [plugins/playground/skills/playground/templates/data-explorer.md:24-33]()
- **Preview rendering:** The SQL example in `renderPreview()` inserts syntax-highlighted `<span>` elements by replacing keyword, table-name, and string tokens with `.kw`, `.tbl`, and `.str` classes. For pipeline-style playgrounds, the template recommends a flow diagram made from positioned elements and arrow connectors. [plugins/playground/skills/playground/templates/data-explorer.md:35-50]()
- **Prompt strategy:** Describe what to build rather than returning only the raw query. Include schema context, such as table names and column types, so the generated prompt is self-contained. [plugins/playground/skills/playground/templates/data-explorer.md:52-58]()

**Title: Data Explorer Inputs to Formatted Output and Prompt**

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        INTENT["query or data exploration request"]
        SPEC["build specification with schema context"]
    end

    subgraph "CodeEntitySpace"
        CONTROLS["tables columns filters ordering limits"]
        RENDER["renderPreview()"]
        PREVIEW["document.getElementById('preview')"]
        TOKENS[".kw .tbl .str"]
    end

    INTENT --> CONTROLS
    CONTROLS --> RENDER
    RENDER --> PREVIEW
    RENDER --> TOKENS
    CONTROLS --> SPEC
```

The example renderer turns query text into syntax-highlighted output, while the prompt guidance asks for an actionable specification with schema context rather than a raw value dump. [plugins/playground/skills/playground/templates/data-explorer.md:35-58]()

Sources: [plugins/playground/skills/playground/templates/data-explorer.md:1-22](), [plugins/playground/skills/playground/templates/data-explorer.md:24-33](), [plugins/playground/skills/playground/templates/data-explorer.md:35-58]()

## Review & Feedback Templates

### Diff Review

Use `diff-review` to create a viewer for git diffs with interactive line-by-line comments. The template describes a commit header, diff content, and a fixed prompt output panel with a copy control. [plugins/playground/skills/playground/templates/diff-review.md:1-22]()

**Title: Diff Review Comment Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant Line as "diff-line with data-line-id"
    participant Comments as "comments"
    participant Render as "renderDiff()"
    participant Prompt as "updatePromptOutput()"

    User->>Line: "Select line"
    Line-->>User: "Show comment textarea"
    User->>Line: "Save or cancel comment"
    Line->>Comments: "Set or delete comments[lineId]"
    Comments->>Render: "Re-render line indicators"
    Comments->>Prompt: "Regenerate prompt output"
    Prompt-->>User: "Display comments with file and line context"
```

- **Diff data:** The template represents each diff as a `diffData` array of files, hunks, and lines, with line types such as `context`, `deletion`, and `addition`. It also describes hunk-header styling. [plugins/playground/skills/playground/templates/diff-review.md:33-61]()
- **Comment state and rendering:** The example `selectLine(lineId, lineEl)` switches the selected line and activates its comment box. `saveComment(lineId)` trims the textarea value, sets or deletes `comments[lineId]`, then calls `renderDiff()` and `updatePromptOutput()`. [plugins/playground/skills/playground/templates/diff-review.md:64-96]()
- **Prompt output:** `updatePromptOutput()` looks up each comment’s line element to retrieve its file, line number, and content, then formats those details with the comment text. [plugins/playground/skills/playground/templates/diff-review.md:98-126]()
- **Line metadata:** The example line element stores `data-line-id`, `data-file`, `data-line-num`, and `data-content` attributes for comment tracking and prompt generation. [plugins/playground/skills/playground/templates/diff-review.md:128-138]()
- **Pre-population:** For a specific commit, the template suggests obtaining commit metadata and patch content with `git show`, parsing the output into `diffData`, and showing the metadata in the header. [plugins/playground/skills/playground/templates/diff-review.md:140-146]()

Sources: [plugins/playground/skills/playground/templates/diff-review.md:1-22](), [plugins/playground/skills/playground/templates/diff-review.md:33-61](), [plugins/playground/skills/playground/templates/diff-review.md:64-96](), [plugins/playground/skills/playground/templates/diff-review.md:98-138](), [plugins/playground/skills/playground/templates/diff-review.md:140-146]()

### Document Critique

Use `document-critique` for structured reviews of documents such as `SKILL.md` files, READMEs, specifications, and proposals. The interface pairs document content and line numbers with a filterable suggestion panel, then presents prompt output for approved suggestions and comments. [plugins/playground/skills/playground/templates/document-critique.md:1-42]()

- **State management:** Each suggestion has an ID, line reference, target text, suggestion, category, status (`pending`, `approved`, or `rejected`), and optional `userComment`. The enclosing state also tracks the active filter and active suggestion ID. [plugins/playground/skills/playground/templates/document-critique.md:44-65]()
- **Line matching:** The example matches suggestions to document lines by parsing a line number from `lineRef` and accepting a match within two lines of the target. [plugins/playground/skills/playground/templates/document-critique.md:67-80]()
- **Document rendering:** The template describes handling fenced code blocks, Markdown headings, inline code, and bold formatting when rendering document text. [plugins/playground/skills/playground/templates/document-critique.md:82-100]()
- **Prompt generation:** The example `updatePrompt()` selects approved suggestions and suggestions with comments, and shows an empty-state path when neither exists. The template’s layout description says the output can group approved improvements, additional feedback, and rejected items for context. [plugins/playground/skills/playground/templates/document-critique.md:39-42]()[plugins/playground/skills/playground/templates/document-critique.md:102-132]()
- **Pre-population:** For a specific document, the template recommends reading its contents and embedding the content alongside actionable suggestions with line references and category tags. [plugins/playground/skills/playground/templates/document-critique.md:154-163]()

Sources: [plugins/playground/skills/playground/templates/document-critique.md:1-42](), [plugins/playground/skills/playground/templates/document-critique.md:44-80](), [plugins/playground/skills/playground/templates/document-critique.md:82-100](), [plugins/playground/skills/playground/templates/document-critique.md:102-132](), [plugins/playground/skills/playground/templates/document-critique.md:154-163]()

## Mapping & Visualization Templates

### Code Map

Use `code-map` to visualize architecture, component relationships, and data flow with an SVG canvas containing nodes and connections. The template includes controls for view presets, visible layers, connection types, comments, and zoom. [plugins/playground/skills/playground/templates/code-map.md:1-23]()

**Title: Code Map Entity and Feedback Flow**

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        FEEDBACK["component feedback"]
        CONTEXT["project architecture and visible layers"]
        PROMPT["prompt with system context and comments"]
    end

    subgraph "CodeEntitySpace"
        NODES["nodes"]
        CONNECTIONS["connections"]
        RENDER["renderDiagram()"]
        SVG["svg nodes and paths"]
        COMMENTS["state.comments"]
    end

    NODES --> RENDER
    CONNECTIONS --> RENDER
    RENDER --> SVG
    SVG --> FEEDBACK
    FEEDBACK --> COMMENTS
    CONTEXT --> PROMPT
    COMMENTS --> PROMPT
```

The template describes `nodes` and `connections` as inputs to `renderDiagram()`, which draws connections and nodes; user comments retain the target node’s label and file subtitle so the prompt can link feedback to system components. [plugins/playground/skills/playground/templates/code-map.md:35-64]()[plugins/playground/skills/playground/templates/code-map.md:86-126]()

- **Canvas rendering:** The template recommends an SVG element with dynamically generated nodes and paths. Nodes have titles and file-path subtitles; connections use curved paths with arrow markers; nodes can be grouped into Y-position bands by layer. [plugins/playground/skills/playground/templates/code-map.md:35-43]()
- **Rendering and filters:** The example `renderDiagram()` filters nodes using `state.layers[n.layer]`, then draws connections before visible nodes. The controls also include system-view presets and connection-type filters. [plugins/playground/skills/playground/templates/code-map.md:25-33]()[plugins/playground/skills/playground/templates/code-map.md:45-64]()
- **Connection types:** The template names `data-flow`, `tool-call`, `event`, `skill-invoke`, and `dependency` as example relationship types, with differing line styles and uses. [plugins/playground/skills/playground/templates/code-map.md:66-84]()
- **Comments:** Clicking a node opens a modal for feedback; saving a comment records the node ID, label, file subtitle, and user text in `state.comments`. The template describes a comment list with deletion controls and a prompt built from system context plus comments. [plugins/playground/skills/playground/templates/code-map.md:86-126]()
- **Pre-population:** For a specific codebase, the template suggests filling the map with real file paths, relationships based on imports or calls, logical layers, and view presets. [plugins/playground/skills/playground/templates/code-map.md:128-137]()

Sources: [plugins/playground/skills/playground/templates/code-map.md:1-23](), [plugins/playground/skills/playground/templates/code-map.md:25-64](), [plugins/playground/skills/playground/templates/code-map.md:66-84](), [plugins/playground/skills/playground/templates/code-map.md:86-137]()

### Concept Map

Use `concept-map` for learning, exploration, knowledge-gap identification, scope mapping, and task decomposition. Its canvas is the primary interaction surface: users drag nodes and draw relationships, with a sidebar for supplementary controls and prompt output. [plugins/playground/skills/playground/templates/concept-map.md:1-21]()

**Title: Concept Map Knowledge State to Learning Prompt**

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        REQUEST["learning request"]
        PROMPT["targeted learning prompt"]
        REFERENCES["concrete code references"]
    end

    subgraph "CodeEntitySpace"
        NODES["nodes"]
        EDGES["edges"]
        KNOWLEDGE["Know Fuzzy Unknown"]
        DRAW["draw()"]
    end

    NODES --> KNOWLEDGE
    NODES --> DRAW
    EDGES --> DRAW
    KNOWLEDGE --> PROMPT
    EDGES --> PROMPT
    REQUEST --> PROMPT
    PROMPT --> REFERENCES
```

The template’s prompt pattern combines the concepts the user understands, those marked fuzzy or unknown, and relationships the user drew; for codebase learning, it asks for concrete code references. [plugins/playground/skills/playground/templates/concept-map.md:51-57]()

- **Controls:** Users can cycle node knowledge levels through “Know,” “Fuzzy,” and “Unknown,” select a relationship type, drag nodes, toggle node visibility, and invoke actions such as auto-layout or clearing edges. [plugins/playground/skills/playground/templates/concept-map.md:23-31]()
- **Canvas interaction:** The template describes manual drawing on `<canvas>`, including hit testing for node dragging, edge creation between nodes, and hover tooltips. Its example `draw()` clears the canvas, draws `edges`, then draws `nodes`. [plugins/playground/skills/playground/templates/concept-map.md:33-49]()
- **Prompt strategy:** The prompt should be shaped by user knowledge markings and drawn relationships. It should only include edges the user drew and should focus explanations on concepts marked fuzzy or unknown. [plugins/playground/skills/playground/templates/concept-map.md:51-57]()
- **Pre-population:** For a codebase or domain, the template recommends nodes with real file paths and descriptions, relationships based on architecture, defaulting knowledge to “Fuzzy,” and presets to focus or zoom out. [plugins/playground/skills/playground/templates/concept-map.md:59-65]()

Sources: [plugins/playground/skills/playground/templates/concept-map.md:1-21](), [plugins/playground/skills/playground/templates/concept-map.md:23-49](), [plugins/playground/skills/playground/templates/concept-map.md:51-65]()

## Implementation Requirements

The skill defines shared requirements for playgrounds generated from these templates. They are implementation guidance for the generated HTML, not a claim that the template files themselves are runnable implementations. [plugins/playground/skills/playground/SKILL.md:27-35]()

| Requirement | Guidance |
| :--- | :--- |
| Single-file delivery | Inline CSS and JavaScript in one HTML file; do not use external dependencies. [plugins/playground/skills/playground/SKILL.md:27-30]() |
| Live updates | Update the preview immediately when controls change; do not require an Apply button. [plugins/playground/skills/playground/SKILL.md:30-48]() |
| Prompt output | Generate natural-language instructions, include only non-default choices, and provide enough context to act without the playground. [plugins/playground/skills/playground/SKILL.md:30-35]()[plugins/playground/skills/playground/SKILL.md:50-67]() |
| Copy and presets | Provide a clipboard copy button with brief feedback, sensible defaults, and three to five named presets. [plugins/playground/skills/playground/SKILL.md:32-34]() |
| Visual style | Use a dark theme, system font for the UI, monospace for code or values, and minimal chrome. [plugins/playground/skills/playground/SKILL.md:33-35]() |
| State flow | Keep one state object; controls write to it and rendering and prompt generation read from it. The skill illustrates this with `updateAll()`. [plugins/playground/skills/playground/SKILL.md:36-48]() |

Sources: [plugins/playground/skills/playground/SKILL.md:27-48](), [plugins/playground/skills/playground/SKILL.md:50-76]()

---

