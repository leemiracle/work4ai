<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/design.md · page 4 Linter Architecture · fetched 2026-11-19 -->

# Linter Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/linter/index.ts](packages/cli/src/linter/index.ts)
- [packages/cli/src/linter/lint.ts](packages/cli/src/linter/lint.ts)

</details>



The `design.md` linter architecture is built as a sequential transformation pipeline that converts raw Markdown/YAML text into a structured design system model, validates it against design constraints, and exports it to various consumer formats. This process is orchestrated by the `lint()` API, which serves as the primary entry point for both the CLI and programmatic usage.

## The Pipeline Overview

The pipeline operates in four distinct stages, moving from "Natural Language Space" (Markdown) to "Code Entity Space" (Resolved Tokens).

### Data Flow Diagram

The following diagram illustrates how a `DESIGN.md` file is processed through the system handlers.

```mermaid
graph TD
  subgraph "Natural Language Space"
    Input["DESIGN.md File"]
  end

  subgraph "Processing Pipeline"
    P["ParserHandler"]
    M["ModelHandler"]
    R["runLinter()"]
  end

  subgraph "Code Entity Space"
    DS["DesignSystemState"]
    Findings["LintReport.findings"]
    TW["TailwindEmitterHandler"]
    DTCG["DtcgEmitterHandler"]
    CV["CssVarsEmitterHandler"]
  end

  Input --> P
  P -- "ParsedDesignSystem" --> M
  M -- "DesignSystemState" --> R
  M -- "DesignSystemState" --> TW
  M -- "DesignSystemState" --> DTCG
  M -- "DesignSystemState" --> CV
  R -- "Finding[]" --> Findings
```

**Sources:**
- [packages/cli/src/linter/lint.ts:56-111]() (Implementation of the `lint` pipeline)
- [packages/cli/src/linter/index.ts:16-51]() (Public API exports)

---

## Core Components

### 1. Parser
The `ParserHandler` is responsible for the initial ingestion of the document. It uses the `unified` and `remark` ecosystem to strip Markdown syntax and isolate the design tokens. It can extract YAML from both frontmatter and fenced code blocks.

*   **Output:** `ParsedDesignSystem` (Raw, unresolved YAML data and section metadata).
*   **Key Logic:** Partitioning the document into sections based on H2 headings.
*   **For details, see [Parser](#4.1).**

**Sources:**
- [packages/cli/src/linter/lint.ts:57-61]()
- [packages/cli/src/linter/lint.ts:117-150]()

### 2. Model (Token Resolution)
The `ModelHandler` takes the raw parsed data and transforms it into a `DesignSystemState`. This is where the "magic" of `design.md` happens: it resolves token references (e.g., `{colors.primary}`), calculates WCAG contrast ratios, and validates units for dimensions.

*   **Output:** `DesignSystemState` (Fully typed and resolved maps of colors, typography, and components).
*   **Key Logic:** Chained reference resolution and cycle detection.
*   **For details, see [Model (Token Resolution)](#4.2).**

**Sources:**
- [packages/cli/src/linter/lint.ts:58-91]()
- [packages/cli/src/linter/index.ts:21-28]()

### 3. Rule Runner
The `runLinter` function executes a suite of `LintRule` objects against the `DesignSystemState`. Rules are decoupled from the model resolution, allowing them to focus on design logic (e.g., "Is a primary color defined?" or "Are there enough typography levels?").

*   **Output:** An array of `Finding` objects (errors, warnings, or info).
*   **Key Logic:** Executing `DEFAULT_RULES` or custom rules provided in `LintOptions`.
*   **For details, see [Lint Rules](#4.3).**

**Sources:**
- [packages/cli/src/linter/lint.ts:92-95]()
- [packages/cli/src/linter/index.ts:34-46]()

### 4. Emitters
Emitters are the final stage of the pipeline. They translate the internal `DesignSystemState` into formats that developers can use in their build tools.

*   **Tailwind:** `TailwindEmitterHandler` generates a `theme.extend` object. `TailwindV4EmitterHandler` produces CSS variables for Tailwind v4.
*   **DTCG:** `DtcgEmitterHandler` generates a W3C-compliant `tokens.json`.
*   **CSS Variables:** `CssVarsEmitterHandler` generates a standard `:root` CSS block.
*   **For details, see [Emitters (Tailwind, DTCG & CSS Vars)](#4.4).**

**Sources:**
- [packages/cli/src/linter/lint.ts:93-106]()
- [packages/cli/src/linter/index.ts:53-58]()

---

## Integration and API

The `lint()` function ties all handlers together into a single call. It is designed to be resilient; if parsing fails in a recoverable way (e.g., missing YAML), it still attempts to extract Markdown sections to provide as much feedback as possible.

### Pipeline Entity Mapping

This diagram maps the programmatic classes and functions to the data structures they produce.

```mermaid
graph LR
  subgraph "Functions & Handlers"
    L["lint()"]
    PH["ParserHandler.execute()"]
    MH["ModelHandler.execute()"]
    RL["runLinter()"]
  end

  subgraph "Data Entities"
    PDS["ParsedDesignSystem"]
    DSS["DesignSystemState"]
    LR["LintReport"]
  end

  L --> PH
  PH --> PDS
  PDS --> MH
  MH --> DSS
  DSS --> RL
  RL --> LR
  DSS --> LR
```

| Component | Class/Function | Primary Responsibility |
| :--- | :--- | :--- |
| **Orchestrator** | `lint()` | Manages the flow between handlers and aggregates results into a `LintReport`. |
| **Parser** | `ParserHandler` | Extracts YAML and Markdown sections from raw string input. |
| **Model** | `ModelHandler` | Resolves token references and computes derived design values. |
| **Linter** | `runLinter()` | Evaluates the resolved model against a set of `LintRule` descriptors. |
| **Fixer** | `fixSectionOrder()` | A utility to programmatically correct document structure issues. |

**Sources:**
- [packages/cli/src/linter/lint.ts:25-53]()
- [packages/cli/src/linter/lint.ts:56-111]()
- [packages/cli/src/linter/index.ts:59-60]() (Fixer exports)

---

