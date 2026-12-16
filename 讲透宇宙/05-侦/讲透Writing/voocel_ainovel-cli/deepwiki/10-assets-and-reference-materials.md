<!-- source: DeepWiki mcp.deepwiki.com · repo voocel/ainovel-cli · page 10 Assets and Reference Materials · fetched 2026-11-12 -->

# Assets and Reference Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/README.md
- assets/load.go
- assets/references/chapter-guide.md
- assets/references/chapter-template.md
- assets/references/quality-checklist.md
- assets/testdata/writer-golden.md
- docs/user-rules-runtime.md
- internal/entry/startup/quick.go
- internal/entry/tui/commands.go
- internal/entry/tui/panels_test.go
- internal/entry/tui/startup_test.go
- internal/store/summaries.go

</details>



The `assets/` bundle provides the static "knowledge base" and "instruction set" that fuels the creative process of `ainovel-cli`. Unlike the code in `internal/`, which defines the mechanical flow and tool execution, the assets define the aesthetic standards, genre-specific logic, and the core identity of the AI agents.

## Asset Bundle Architecture

The system uses Go's `embed` package to compile static files directly into the binary, ensuring portability [assets/load.go:15-26](). The `assets.Bundle` struct serves as the central registry for these resources [assets/load.go:48-53]().

### The Five Asset Directories

| Directory | Content Type | Primary Consumer | Loading Mechanism |
|:---|:---|:---|:---|
| `prompts/` | System prompts for agents (Writer, Editor, Architect) and task-specific runners (Import, Simulation). | `agents.BuildCoordinator` | `load.go:loadPrompts()` |
| `references/` | Genre-agnostic writing knowledge (templates, guides, checklists). | `tools.ContextTool` | `load.go:loadReferences()` |
| `rules/` | (Deprecated/Internal) Mechanical defaults like fatigue words and forbidden phrases. | `rules.SystemDefaults()` | `internal/rules/snapshot.go` |
| `styles/` | Genre-specific stylistic instructions (e.g., `wuxia.md`). | `Writer` Agent | `load.go:loadStyles()` |
| `references/genres/` | Specialized knowledge for specific genres (e.g., `style-references.md`, `arc-templates.md`). | `Writer` / `Editor` | `load.go:loadReferences()` |

**Sources:** [assets/README.md:5-11](), [assets/load.go:25-45](), [assets/load.go:138-174]()

---

## Loading and Consumption Flow

Assets are loaded via `assets.Load(style, opts)` [assets/load.go:79-86](). The system implements a three-tier override strategy for stylistic assets: **Built-in < Global (~/.ainovel/style) < Project-specific (outputDir/style)** [assets/load.go:109-121]().

### Data Flow Diagram: From Assets to LLM Context

This diagram illustrates how static assets are transformed into dynamic prompt segments.

"Asset-to-Context Mapping"
```mermaid
graph TD
    subgraph "Embedded Filesystem (embed.FS)"
        P["prompts/*.md"]
        R["references/*.md"]
        S["styles/*.md"]
        G["references/genres/"]
    end

    subgraph "Code Entity Space"
        LB["assets.Load(style, LoadOptions)"]
        BW["assets.BuildWriterPrompt"]
        TC["internal/tools/novel_context.go"]
    end

    subgraph "Natural Language Space (LLM Prompt)"
        SP["System Prompt ({{VOICE}} injected)"]
        RP["reference_pack (XML Envelope)"]
    end

    P --> LB
    S --> LB
    LB -- "Prompts.Writer" --> BW
    LB -- "Bundle.Voice (Merged)" --> BW
    BW -- "Replace {{VOICE}}" --> SP

    LB -- "Bundle.References" --> TC
    R --> LB
    G --> LB
    TC -- "Assemble reference_pack" --> RP
```
**Sources:** [assets/load.go:79-101](), [assets/load.go:156-174](), [assets/README.md:7-9]()

---

## The Five-Question Decision Guide

When adding new content, developers use this guide to determine placement:

1.  **Must this process be guaranteed?** → Code constraints (e.g., `internal/flow/router.go`, Tool Guards) [assets/README.md:15]().
2.  **Is this a decision/routing criterion?** → `internal/flow/router.go` for mechanical flow; `prompts/arbiter-*.md` for semantic judgment [assets/README.md:16]().
3.  **Is this an aesthetic or execution standard for a role?** → `prompts/<role>.md` [assets/README.md:17]().
4.  **Is this a mechanically enumerable rule?** → `internal/rules/snapshot.go` (SystemDefaults) or user rules in `.ainovel/rules/*.md` [assets/README.md:18]().
5.  **Is this writing knowledge or reference material?** → `references/` (requires updating `tools.References` and `load.go`) [assets/README.md:19]().

**Sources:** [assets/README.md:13-20]()

---

## Genre-Specific Reference Materials

When a `style` is configured (e.g., `fantasy`), the system loads specialized materials from `references/genres/<style>/` [assets/load.go:156-163]().

### Style References and Arc Templates
These are injected into the `reference_pack` to guide the model's creative output:
*   **Style References**: Genre-specific "Dos and Don'ts" (e.g., tone, pacing expectations) [assets/load.go:158-160]().
*   **Arc Templates**: Structural blueprints for narrative arcs (e.g., cultivation stages for Xuanhuan) [assets/load.go:161-163]().

**Sources:** [assets/load.go:156-172](), [assets/README.md:9]()

---

## Anti-AI-Tone Reference

The `anti-ai-tone.md` reference is a critical asset used by both the `Writer` and `Editor`. It defines semantic patterns that distinguish human-like writing from common LLM outputs.

### AI-Tone Detection Framework
The `Writer` is instructed to avoid these patterns, while the `Editor` uses them as review criteria:
*   **Structure**: Avoiding repetitive triple parallelism or "Life Lesson" chapter endings [assets/testdata/writer-golden.md:52-53]().
*   **Diction**: Filtering out "fatigue words" and vague connectors like "To some extent" or "Furthermore" [assets/references/quality-checklist.md:178-181]().
*   **Dialogue**: Ensuring distinct character voices rather than homogenized, polite AI speech [assets/references/quality-checklist.md:88-91]().

**Sources:** [assets/load.go:154](), [assets/testdata/writer-golden.md:52-54](), [assets/references/quality-checklist.md:178-191]()

---

## Implementation Details: Prompt Assembly

The `Writer` prompt is unique because it dynamically merges the protocol template with the `Voice` layer.

### Prompt Construction Process
1.  **Protocol Loading**: The base `writer.md` contains the `{{VOICE}}` placeholder [assets/load.go:31]().
2.  **Voice Merging**: The system merges built-in writing standards with global and project-level `voice.md` overrides [assets/load.go:109-121]().
3.  **Simulation Guidance**: If a style simulation is active, `WithSimulationGuidance` appends the extracted style profile to the end of the prompt [assets/load.go:198-200]().
4.  **Final Assembly**: `BuildWriterPrompt` performs the string replacement and appends the genre-specific `style` instructions [assets/load.go:95-101]().

"Natural Language to Code Association"
```mermaid
graph LR
    subgraph "Files (Natural Language Space)"
        W["prompts/writer.md"]
        V["voice.md"]
        S["styles/wuxia.md"]
    end

    subgraph "Entities (Code Space)"
        BP["assets.BuildWriterPrompt"]
        WS["agents.BuildCoordinator"]
        NC["internal/tools/novel_context.go"]
    end

    W -- "writerPrompt" --> BP
    V -- "voice" --> BP
    S -- "style" --> BP
    BP -- "assembled system prompt" --> WS
    WS -- "Injects references via" --> NC
```
**Sources:** [assets/load.go:95-101](), [assets/load.go:198-200](), [assets/testdata/writer-golden.md:52-58]()

---

