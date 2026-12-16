# Page: Archify Overview

# Archify Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_ZH.md](README_ZH.md)
- [ROADMAP.md](ROADMAP.md)
- [archify.zip](archify.zip)
- [archify/SKILL.md](archify/SKILL.md)

</details>



Archify is a technical diagramming tool and agent skill designed to transform natural language descriptions or codebase analysis into professional, themeable, and high-resolution interactive technical maps [README.md:1-7, archify/SKILL.md:1-3](). It is optimized for use with LLM agents such as Cursor, Claude Code, Codex CLI, and OpenCode, providing a structured pipeline from plain-English intent or repository evidence to a self-contained, interactive HTML artifact [README.md:35-61, archify/SKILL.md:3]().

Archify prioritizes **information architecture** and **semantic layout** over generic auto-layout algorithms [archify/SKILL.md:19-30](). It supports ten specialized diagram types, each governed by a JSON Intermediate Representation (IR) schema and a dedicated renderer [archify/SKILL.md:3, CHANGELOG.md:7-10]().

## Core Value Proposition

Archify bridges the gap between a conceptual system description and a production-ready visual asset.

*   **Human-Centric Layout:** Rejects traditional auto-layout engines in favor of LLM-driven coordinate placement and semantic grid alignment to preserve architectural meaning. The core design philosophy is "layout IS the product." For details, see [Design Philosophy and Roadmap](#1.2).
*   **Theme Intelligence:** Built-in dark/light mode toggle with four visual presets: **Classic**, **Signal Flow**, **Blueprint**, and **Editorial** [archify/SKILL.md:3-8, CHANGELOG.md:37]().
*   **Production Export:** Native client-side rasterization (PNG, JPEG, WebP), dual-theme SVGs, and WebM motion export via `canvas.captureStream()` [archify/SKILL.md:3, CHANGELOG.md:28]().
*   **Architecture Delta:** Compares two validated JSON IR snapshots to visualize exact changes (Before / Delta / After) with a deterministic Review Navigator [ROADMAP.md:14]().
*   **Engineering Profiles:** Opt-in validation for deployment ownership, region boundaries, and private database scopes [ROADMAP.md:16]().

## System Flow: Natural Language to Code Entities

The following diagram illustrates how a user's natural language request or repository input flows through the system, interacting with specific code entities to produce the final output.

**End-to-End Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Prompting]"
        User["UserDescription"]
        LLM["LLM Agent (Cursor/Claude/Codex/OpenCode)"]
    end

    subgraph "CodeEntitySpace [Archify Core]"
        Skill["archify/SKILL.md"]
        IR["JSON IR (Candidate Schema)"]
        CLI["bin/archify.mjs"]
        Schema["schemas/common.schema.json"]
        Renderer["renderers/*/render-*.mjs"]
        Template["assets/template.html"]
    end

    subgraph "OutputSpace [Artifacts]"
        HTML["Interactive HTML"]
        Export["PNG / SVG / WebM / Card"]
    end

    User -->|Prompts| LLM
    LLM -.->|Reads| Skill
    LLM -->|Generates| IR
    IR -->|Validated by| Schema
    CLI -->|Invokes| Renderer
    Renderer -->|Hydrates| Template
    Template --> HTML
    HTML -->|Browser Runtime| Export
```
Sources: [README.md:59-76](), [archify/SKILL.md:1-15]()

## Diagram Types and Renderers

Archify provides ten distinct renderers covering infrastructure, software engineering, and process visualization [archify/SKILL.md:3, CHANGELOG.md:7-10]().

| Type | Code Identifier | Use Case |
| :--- | :--- | :--- |
| **Architecture** | `architecture` | Components, services, cloud/security boundaries, infrastructure [archify/SKILL.md:3]() |
| **Workflow** | `workflow` | Processes, approval gates, tool calls, runbooks, CI/CD [archify/SKILL.md:3]() |
| **Sequence** | `sequence` | API call chains, request lifecycles, async traces, returns [archify/SKILL.md:3]() |
| **Data Flow** | `dataflow` | Pipelines, ETL/ELT, lineage, governance, consumers [archify/SKILL.md:3]() |
| **Lifecycle** | `lifecycle` | State/status transitions, retries, waiting and terminal states [archify/SKILL.md:3]() |
| **ERD** | `erd` | Entity-relationship diagrams, database schemas, tables, FKs [archify/SKILL.md:3]() |
| **Class** | `class` | Class and interface contracts, inheritance, methods [archify/SKILL.md:3]() |
| **Tree** | `tree` | Hierarchies, module trees, organizational branches [archify/SKILL.md:3]() |
| **Timeline** | `timeline` | Events on a time axis, release histories [archify/SKILL.md:3]() |
| **Waterfall** | `waterfall` | Request latency spans, agent-run timings [archify/SKILL.md:3]() |

### Entity Mapping: IR to Visuals

This diagram shows how specific fields in the `JSON IR` map to internal rendering logic and viewer components.

**IR to Renderer Mapping**
```mermaid
graph LR
    subgraph "JSON_IR_Structure [Source]"
        Meta["meta (locale, views, column_fit)"]
        Comp["components / nodes (pos, brand)"]
        Conn["connections / edges (via, channel)"]
        Evidence["sources (revision, path)"]
    end

    subgraph "Renderer_Logic [renderers/shared/]"
        Geom["geometry.mjs (orthogonal routing)"]
        Validator["ajv-validation"]
        Theme["CSS Variable Injection"]
    end

    subgraph "Visual_Artifact [Viewer]"
        SVG["SVG Element"]
        Passport["Semantic Passport"]
        Lens["Relationship Lens"]
    end

    Meta --> Theme
    Comp --> Geom
    Conn --> Geom
    Evidence --> Passport
    JSON_IR_Structure --> Validator
    Theme --> Visual_Artifact
    Geom --> SVG
    SVG --> Passport
    SVG --> Lens
```
Sources: [CHANGELOG.md:23-39](), [archify/SKILL.md:14-21]()

## Wiki Organization

The documentation wiki is organized into major child sections covering the full system architecture, tooling, and runtime behavior:

- [Getting Started](#1.1) — Installing dependencies, running the CLI, generating a first diagram, and using the agent skill with LLMs (Claude, Codex, opencode).
- [Design Philosophy and Roadmap](#1.2) — Core design decisions: LLM-driven coordinate placement over auto-layout, 'layout IS the product', the v3 Mermaid experiment outcome, and the roadmap.
- [Contributing and Review Governance](#1.3) — Contribution rules, impact classification, PR template, CodeRabbit config, archify-review skill, CODEOWNERS and security policy.
- [Research Journal and Internal Agent Skills](#1.4) — The journal/ research notes and `.agents/skills` workspace tooling used by maintainers.
- [Core Architecture](#2) — Validate-Layout-Render pipeline, JSON IR format, CLI entry points, shared geometry, and diagnostic contracts.
- [Typed Renderers](#3) — Detailed breakdown of all ten diagram type renderers and their layout contracts.
- [Export and Client-Side Runtime](#4) — Browser-side viewer features, export pipeline, theme system, trace animation, and guided story views.
- [Validation and Quality Assurance](#5) — Post-render artifact checkers, golden-file test infrastructure, and CI/CD distribution.
- [Agent Skill Interface](#6) — SKILL.md prompt contract, diagram selection guide, structured repair receipts, and agent integration harness (DSH).
- [Examples, Docs Site and Gallery](#7) — Bundled JSON IR examples, documentation site, Proof Lab gallery, and Astro website.
- [Benchmarks](#8) — Ordinary-Model Floor benchmark, repair rounds, and real-repo generation metrics.
- [Experiments](#9) — v3 Mermaid validation experiment and visual evolution research notes.
- [Glossary](#10) — Definitions of codebase-specific terms and domain concepts.

Sources: [README.md:1-79](), [archify/SKILL.md:1-46](), [CHANGELOG.md:1-54](), [ROADMAP.md:1-21]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_ZH.md](README_ZH.md)
- [ROADMAP.md](ROADMAP.md)
- [archify.zip](archify.zip)
- [archify/SKILL.md](archify/SKILL.md)
- [archify/package-lock.json](archify/package-lock.json)
- [archify/package.json](archify/package.json)
- [docs/assets/site-navigation.css](docs/assets/site-navigation.css)
- [docs/guide.html](docs/guide.html)
- [docs/index.html](docs/index.html)
- [docs/start.html](docs/start.html)
- [scripts/gallery-template.html](scripts/gallery-template.html)
- [scripts/guide-template.html](scripts/guide-template.html)
- [scripts/start-template.html](scripts/start-template.html)

</details>



Archify is a technical diagramming tool designed to bridge the gap between natural language descriptions and professional, self-contained SVG graphics. It functions primarily as an **agent skill** for LLMs (like Claude, Codex, and OpenCode), allowing them to generate architecture, workflow, sequence, data flow, and lifecycle diagrams using a precise JSON Intermediate Representation (IR) [README.md:11-20]().

## System Overview

The core flow of Archify involves taking a structured JSON input, validating it against a schema, calculating geometric coordinates, and rendering a standalone HTML file containing the SVG and a client-side runtime for exporting and theming.

### Natural Language to Code Entity Mapping

The following diagram illustrates how user intent (Natural Language Space) maps to the specific code entities and renderers within the Archify codebase (Code Entity Space). Archify supports ten diagram types [CHANGELOG.md:10-11]().

**Intent to Renderer Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Draw a cloud architecture'"]
        B["'Show the approval process'"]
        C["'Trace the API call chain'"]
        D["'Map the PII data pipeline'"]
        E["'Show the state machine'"]
        F["'Design a database schema'"]
        G["'Illustrate class inheritance'"]
        H["'Visualize a module hierarchy'"]
        I["'Plot incident history'"]
        J["'Analyze request timings'"]
    end

    subgraph "Code Entity Space"
        direction LR
        R1["render-architecture.mjs"]
        R2["render-workflow.mjs"]
        R3["render-sequence.mjs"]
        R4["render-dataflow.mjs"]
        R5["render-lifecycle.mjs"]
        R6["render-erd.mjs"]
        R7["render-class.mjs"]
        R8["render-tree.mjs"]
        R9["render-timeline.mjs"]
        R10["render-waterfall.mjs"]
    end

    A --> R1
    B --> R2
    C --> R3
    D --> R4
    E --> R5
    F --> R6
    G --> R7
    H --> R8
    I --> R9
    J --> R10

    style R1 stroke-width:2px
    style R2 stroke-width:2px
    style R3 stroke-width:2px
    style R4 stroke-width:2px
    style R5 stroke-width:2px
    style R6 stroke-width:2px
    style R7 stroke-width:2px
    style R8 stroke-width:2px
    style R9 stroke-width:2px
    style R10 stroke-width:2px
```
Sources: [archify/SKILL.md:28-28](), [CHANGELOG.md:10-11]()

## Installation and Setup

Archify is a Node.js-based system [README.md:11-13](). It requires Node.js version 18 or higher [archify/package.json:11-13]().

1.  **Install via npx**: The fastest way to add Archify to your agent environment (like Cursor, Claude Code, or Codex) is using the `skills` utility [README.md:61-62]().
    ```bash
    npx skills add tt-a1i/archify -g
    ```
2.  **Agent-Specific Install**: Archify works with Cursor, Claude Code, Codex CLI, and OpenCode [README.md:61-61](). For specific agent integrations, refer to the `start.html` page [README.md:78-78]().
    For example, to install for Cursor:
    ```bash
    npx -y skills add tt-a1i/archify --skill archify --agent cursor --global --copy --yes
    ```
3.  **Try without Installing**: You can run the skill once using the `use` command:
    ```bash
    npx skills use tt-a1i/archify@archify --agent codex
    ```

Sources: [README.md:61-78](), [archify/package.json:11-13]()

## Running the CLI

The primary entry point is the `bin/archify.mjs` script [archify/package.json:8-10](). It provides commands for rendering, validating, and inspecting diagrams.

| Command | Description |
| :--- | :--- |
| `finalize <type> <candidate.json> <output.html>` | Runs `validate`, `deliver`, strict `check`, and real-browser `browser-check` gates [archify/SKILL.md:38-40](). |
| `render <type> <in> [out]` | Generates an HTML diagram from a JSON IR file. |
| `validate <type> <in>` | Checks JSON against schema and runs layout-specific linting [archify/SKILL.md:38-40](). |
| `deliver <type> <in> <out>` | Final acceptance command that freezes the spec and renders a checked artifact [archify/SKILL.md:38-40](). |
| `guide "<scenario>"` | Recommends a diagram type and recipe for a technical question [docs/guide.html:7-8](). |
| `brands "<name>"` | Queries for built-in brand marks [archify/SKILL.md:29-29](). |

Sources: [archify/SKILL.md:29-40](), [archify/package.json:8-10](), [docs/guide.html:7-8]()

## Generating Your First Diagram

To generate a diagram, you must provide a JSON file following the schema for one of the ten supported types: `architecture`, `workflow`, `sequence`, `dataflow`, `lifecycle`, `erd`, `class`, `tree`, `timeline`, or `waterfall` [archify/SKILL.md:28-28]().

### Example: Architecture Diagram
Architecture diagrams support both "free-coordinate" placement and a structured `grid` mode for aligning components [archify/SKILL.md:30-30]().

**Data Flow: JSON to HTML**
```mermaid
graph LR
    subgraph "Input Space"
        J["web-app.architecture.json"]
    end

    subgraph "Processing Space"
        direction TB
        CLI["bin/archify.mjs"]
        VAL["Schema Validation (AJV)"]
        REND["render-architecture.mjs"]
    end

    subgraph "Output Space"
        HTML["web-app.html"]
    end

    J --> CLI
    CLI --> VAL
    VAL --> REND
    REND --> HTML
```
Sources: [archify/SKILL.md:28-40](), [archify/package.json:29-29]()

### Running the Render Command
```bash
node bin/archify.mjs render architecture examples/web-app.architecture.json my-diagram.html
```

## Using the Agent Skill with LLMs

Archify is optimized for LLMs. When acting as an agent, the LLM follows the instructions in `SKILL.md` to translate user prompts into JSON IR [archify/SKILL.md:3-3]().

### Workflow for Agents
1.  **Selection**: The agent chooses one of the ten diagram types (`architecture`, `workflow`, `sequence`, `dataflow`, `lifecycle`, `erd`, `class`, `tree`, `timeline`, or `waterfall`) based on the user's question [archify/SKILL.md:28-28]().
2.  **Drafting**: The agent writes the complete candidate JSON directly, without planning coordinates in prose [archify/SKILL.md:30-30]().
3.  **Finalization**: Once the complete first candidate is written, the agent runs `finalize` directly. This command includes validation, delivery, strict checks, and browser checks [archify/SKILL.md:38-40]().
    ```bash
    node bin/archify.mjs finalize <type> <candidate.json> <output.html> --quality showcase --json
    ```
    For repository-backed candidates, `--repo-root` should be included [archify/SKILL.md:40-40]().
4.  **Repair**: If `finalize` exits with a non-zero code, the agent reads the compact stdout or `evidence.summaryReceipt` and repairs the failed gate, preserving requested meaning and source evidence [archify/SKILL.md:41-41]().

### Actionable Hints
A non-zero exit from `finalize` indicates failure. The agent should read the compact stdout or `evidence.summaryReceipt` to diagnose the issue and repair the failed gate [archify/SKILL.md:41-41](). The repair process involves editing the connected neighborhood and rerunning the complete `finalize` command [archify/SKILL.md:41-41]().

Sources: [archify/SKILL.md:15-41]()

---

# Page: Design Philosophy and Roadmap

# Design Philosophy and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_ZH.md](README_ZH.md)
- [ROADMAP.md](ROADMAP.md)
- [archify.zip](archify.zip)
- [archify/SKILL.md](archify/SKILL.md)

</details>



This page outlines the foundational design principles of Archify, the technical rationale behind its architectural shifts, and the long-term roadmap for the project. It details why Archify prioritizes human and LLM-driven coordinate placement over traditional algorithmic auto-layout, documents the "v3 Mermaid Experiment" that solidified this direction, and reviews current capabilities in version 3.1.0.

## Core Design Philosophy: "Layout IS the Product"

The central tenet of Archify is that architectural diagrams are not merely graphs of nodes and edges; they are spatial narratives. In a professional system design, the positioning of a component—such as placing a load balancer at the top or an object store below a CDN—conveys hierarchy, flow, and intent that automated layout engines typically obscure [ROADMAP.md:8]().

### Rejection of Auto-Layout (Dagre/ELK)
Archify explicitly rejects the use of generic auto-layout libraries like `dagre` or `elk-js` for several key reasons:
1.  **Loss of Semantic Meaning**: Algorithmic layout treats all nodes equally. It cannot comprehend that an authentication provider should sit outside a virtual private cloud boundary to imply external dependency, or that security groups require precise padding to look professional [ROADMAP.md:16-17]().
2.  **The Aesthetic Moat**: The characteristic Archify visual style—characterized by semantic grouping, deliberate spacing, and asymmetric placement—is a product of human or LLM spatial judgment. Internal evaluations concluded that swapping CSS skinning without changing underlying layout does not bridge the aesthetic gap [CHANGELOG.md:10-12]().
3.  **Coordinate Stability**: LLMs perform better when they can make targeted edits to a stable coordinate system. Auto-layout often causes layout instability where adding or removing a single node reshuffles the entire diagram, making iterative refinement impossible [ROADMAP.md:20-21]().

### The LLM-in-the-Loop Model
Archify treats the LLM (Claude, Codex, or Cursor) as the spatial layout engine. The system provides a typed **JSON Intermediate Representation (IR)** that the LLM populates with explicit coordinates and structural boundaries. The Archify renderers then handle mechanical SVG generation, such as calculating boundary boxes from `wraps` lists, managing z-order, and routing orthogonal edges.

Sources: [ROADMAP.md:8-21](), [CHANGELOG.md:10-12]().

## The v3 Mermaid Experiment

Archify conducted a formal experiment to determine if a "Prettier Mermaid" approach (CSS skinning over auto-layout) was a viable path for version 3.0.

### Methodology
The experiment compared three variants across real-world Mermaid flowchart diagrams, such as Kubernetes observability pipelines and microservice toolkits:
*   **Variant A**: Stock Mermaid via `mmdc` using default themes and `dagre` layout without customization.
*   **Variant B**: Mermaid via `mmdc` combined with Archify-style theme CSS using the same `dagre` layout engine.
*   **Variant C**: Hand-placed Archify HTML generated via LLM-assigned semantic classes, explicit coordinates, and Archify styling.

### Outcome
The experiment concluded that Variant B was not meaningfully superior to stock Mermaid, confirming that CSS skinning alone cannot achieve professional architectural presentation.

**Consequences:**
*   The planned Mermaid-to-IR parser was permanently canceled.
*   Mermaid is now supported solely as a **Prompt Engineering Trick**: The LLM reads Mermaid syntax and generates a hand-laid-out Archify JSON IR from scratch without relying on `dagre` or an internal auto-layout parser.
*   The project focus shifted toward **Actionable Validator Hints** and Structured Repair Receipts to help LLMs correct layout issues in one pass [ROADMAP.md:20]().

Sources: [ROADMAP.md:20](), [archify/SKILL.md:3]().

## Technical Implementation: The IR Pipeline

The system operates on a rigorous Validate-Layout-Render pipeline where the JSON IR serves as the single source of truth.

### Data Flow: From Intent to SVG

This diagram illustrates how natural language or prompt input transitions from natural language space into the code entity space and rendered artifacts.

Title: Intent to Artifact Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["UserPromptInput"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        LLMAgent["LLMAgentEngine"]
        JSONIR["JsonIRSchemav3"]
        
        subgraph "ArchifyCLIModules"
            ValidateCmd["validateArchifyInput"]
            RenderCmd["renderTypedArtifact"]
            DeliverCmd["deliverAtomicArtifact"]
        end
    end

    subgraph "ArtifactSpace"
        HTMLOutput["StandaloneHTMLOutput"]
        SVGEmbedded["EmbeddedSVGRender"]
    end

    UserIntent --> LLMAgent
    LLMAgent -- "generates coordinates" --> JSONIR
    JSONIR -- "validates against schema" --> ValidateCmd
    ValidateCmd -- "if valid" --> RenderCmd
    RenderCmd -- "generates HTML" --> DeliverCmd
    DeliverCmd -- "atomic delivery" --> HTMLOutput
    HTMLOutput --> SVGEmbedded
```
Sources: [archify/SKILL.md:12-35](), [ROADMAP.md:20-21]().

### Layout Calculation Logic
While coordinates are provided by the LLM, the renderers perform geometric calculations such as boundary sizing and connection port selection. For example, architecture and workflow renderers compute bounding boxes from component collections and apply padding rules.

Title: Architecture Boundary Calculation Logic
```mermaid
graph LR
    subgraph "JsonIrInputs"
        C1Json["ComponentANode"]
        C2Json["ComponentBNode"]
        RegJson["RegionBoundaryNode"]
    end

    subgraph "GeometryEngineModules"
        GetComponentRects["getComponentRects"]
        UnionBoundingBox["computeUnionBoundingBox"]
        ApplyPadding["applyBoundaryPadding"]
    end

    subgraph "SvgOutputSpace"
        RectSvg["SvgBoundaryRect"]
    end

    C1Json & C2Json --> GetComponentRects
    RegJson --> GetComponentRects
    GetComponentRects --> UnionBoundingBox
    UnionBoundingBox --> ApplyPadding
    ApplyPadding --> Rect_svg["SvgBoundaryRect"]
```
Sources: [ROADMAP.md:22]().

## Roadmap and Future Directions

The Archify roadmap focuses on "Engineering Truth"—ensuring diagrams are not just visually polished, but accurate to the repository and deployment state.

### Current Stable Capabilities (v3.1.0)
*   **Ten Diagram Types**: Full support for Architecture, Workflow, Sequence, Dataflow, Lifecycle, ERD, Class, Tree, Timeline, and Waterfall diagrams [CHANGELOG.md:10]().
*   **Architecture Delta**: Deterministic Before/Delta/After comparison of two JSON IR snapshots using authored stable IDs [ROADMAP.md:14]().
*   **Deployment Ownership Profile**: Fail-closed validation for production readiness, requiring named owners, regions, and private scopes [ROADMAP.md:16]().
*   **Visual Style Picker**: An interactive four-option style picker (Classic, Signal Flow, Blueprint, Editorial) shared across all renderers [ROADMAP.md:10-12]().
*   **Structured Repair Receipt**: Machine-readable layout diagnostics exposed via `diagnostics[]` in validation and delivery receipts [ROADMAP.md:20]().

### Roadmap Summary Table
| Feature | Description | Status |
| :--- | :--- | :--- |
| **Ten Diagram Types** | Expanded schema support across ERD, Class, Tree, Timeline, and Waterfall [CHANGELOG.md:10](). | Shipped |
| **Architecture Delta** | Exact-ID Review Navigator and sidecar receipt comparison [ROADMAP.md:14](). | Shipped |
| **Engineering Profiles** | Deployment ownership and region boundary validation [ROADMAP.md:16](). | Shipped |
| **Visual Style Picker** | Interactive UI for switching between Classic, Signal Flow, Blueprint, and Editorial presets [ROADMAP.md:10](). | Shipped |
| **Structured Repair Receipt** | Machine-readable layout diagnostics (`diagnostics[]`) for automated LLM repair [ROADMAP.md:20](). | Shipped |

Sources: [ROADMAP.md:1-21](), [CHANGELOG.md:7-15](), [archify/SKILL.md:3]().

---

# Page: Contributing and Review Governance

# Contributing and Review Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/archify-review/SKILL.md](.agents/skills/archify-review/SKILL.md)
- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/improvement.yml](.github/ISSUE_TEMPLATE/improvement.yml)
- [.github/ISSUE_TEMPLATE/showcase.yml](.github/ISSUE_TEMPLATE/showcase.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [REVIEWING.md](REVIEWING.md)
- [SECURITY.md](SECURITY.md)
- [docs/research/coderabbit-review-cost.md](docs/research/coderabbit-review-cost.md)
- [package-lock.json](package-lock.json)
- [test/skill-installation.test.mjs](test/skill-installation.test.mjs)

</details>



## Purpose and Scope

This page defines the governance, contribution rules, review procedures, AI assistance policies, automated review configurations, repository ownership (`CODEOWNERS`), and security policies for Archify. Archify operates with an agent-first philosophy where humans and coding agents describe systems, producing typed JSON intermediate representations (IR), validators, deterministic renderers, and verifiable delivery receipts [CONTRIBUTING.md:1-3](). Maintainers and contributors must follow these structured protocols to maintain stability, security, and low maintenance overhead.

Sources:
* [CONTRIBUTING.md:1-3]()
* [REVIEWING.md:1-3]()

---

## Contribution Rules and Intake Paths

Contributions must remain focused on a single user-visible behavior or a tightly bound delivery slice [CONTRIBUTING.md:3](). Contributors must select the appropriate contribution path based on the nature of their change:

* **Defects**: Use the bug report template `[.github/ISSUE_TEMPLATE/bug-report.yml]()` for renderers, validators, packages, or viewer defects [CONTRIBUTING.md:7]().
* **Community Packages**: Standalone packages follow the contribution guide in `community/README.md` and submit metadata files to `dev` [CONTRIBUTING.md:8]().
* **Showcase Proofs**: Reproducible real-world diagrams use the showcase template `[.github/ISSUE_TEMPLATE/showcase.yml]()` [CONTRIBUTING.md:9]().
* **Behavioral or Schema Changes**: Changes to generation, layout routing, validation, interaction, performance, dependencies, or tests require a related issue and maintainer agreement on scope and value before implementation [CONTRIBUTING.md:10]().
* **Mechanical Corrections**: Purely mechanical documentation corrections (typos, broken links) may bypass an issue and go directly to a PR [CONTRIBUTING.md:11]().
* **Security Issues**: Security vulnerabilities must be reported privately according to `[SECURITY.md]()` [CONTRIBUTING.md:12]().

Contributors must never include secrets, credentials, access tokens, private repository contents, or personal data in fixtures, logs, screenshots, artifacts, or package tests [CONTRIBUTING.md:16]().

```mermaid
graph TD
    A["IssueOrChange"] --> B{"ContributionType"}
    B -- "BugOrDefect" --> C["bug-report.yml"]
    B -- "RealWorldDiagram" --> D["showcase.yml"]
    B -- "BehavioralChange" --> E["improvement.yml"]
    B -- "MechanicalDocFix" --> F["DirectPR"]
    B -- "SecurityVulnerability" --> G["SECURITY.md"]
    
    C --> H["CONTRIBUTING.md"]
    D --> H
    E --> H
    F --> H
    G --> H

    classDef default stroke:#333,fill:none;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for contribution intake paths.*

Sources:
* [CONTRIBUTING.md:1-17]()
* [.github/ISSUE_TEMPLATE/bug-report.yml:1-32]()
* [.github/ISSUE_TEMPLATE/showcase.yml:1-30]()
* [.github/ISSUE_TEMPLATE/improvement.yml:1-10]()
* [SECURITY.md:1-15]()

---

## AI Assistance and Contributor Responsibility

Archify welcomes AI-assisted contributions, but enforces strict accountability rules [CONTRIBUTING.md:43-45](). 

* **Disclosure**: Every PR must disclose AI usage by naming the tool, model (if known), and specific assisted areas (investigation, design, code, tests, review, or writing) [CONTRIBUTING.md:47]().
* **Human Accountability**: A human contributor must review the submission, understand its impact, and answer review questions [CONTRIBUTING.md:49](). The accountable contributor must be named by GitHub handle [CONTRIBUTING.md:49](). Agents may prepare changes and run checks under direction, but cannot claim human review or check confirmation boxes autonomously [CONTRIBUTING.md:49]().
* **Problem Origin**: Contributors must describe the problem's origin honestly (observed usage, code inspection, synthetic probe, or proposed improvement) [CONTRIBUTING.md:51]().
* **Evidence Validation**: Validation results must be linked explicitly. Disclosed gaps or untested areas must be preserved [CONTRIBUTING.md:53]().

Sources:
* [CONTRIBUTING.md:43-57]()

---

## Pull Request Template

All pull requests must use the structured template defined in `[.github/PULL_REQUEST_TEMPLATE.md]()` [CONTRIBUTING.md:41](). The template enforces pre-review readiness checks across several standard sections:

1. **Problem and value**: Links related issues/discussions, describes the actual problem on the current base, and justifies the ongoing maintenance cost [.github/PULL_REQUEST_TEMPLATE.md:3-8]().
2. **AI assistance and accountability**: Discloses AI tools, models, assisted areas, accountable handle `@handle`, problem origin, and a mandatory personal confirmation checkbox [.github/PULL_REQUEST_TEMPLATE.md:9-19]().
3. **Stability impact**: Evaluates the impact class, changed behavior, shared callers, preserved existing behavior, and failure behaviors [.github/PULL_REQUEST_TEMPLATE.md:21-27]().
4. **Tests run**: Establishes comparison base and candidate head, commands run, and material coverage gaps [.github/PULL_REQUEST_TEMPLATE.md:28-35]().
5. **Visual evidence**: Details evidence provided, comparison conditions (input, viewport, theme, preset), and separates automated browser checks from perceptual review [.github/PULL_REQUEST_TEMPLATE.md:36-46]().
6. **Generated artifacts**: Lists regenerated files and linked build evidence [.github/PULL_REQUEST_TEMPLATE.md:47-50]().
7. **Release follow-up**: Links central release checklist steps if applicable [.github/PULL_REQUEST_TEMPLATE.md:52-54]().

Sources:
* [.github/PULL_REQUEST_TEMPLATE.md:1-54]()
* [CONTRIBUTING.md:41]()

---

## CodeRabbit Automated Review Configuration and Cost Controls

Automated code reviews are governed by `[.coderabbit.yaml]()`, configured with the `chill` review profile and optimized for concise, constructive defect detection [.coderabbit.yaml:4-9]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        CR[".coderabbit.yaml"]
        SKILL[".agents/skills/archify-review/SKILL.md"]
        PR_TMPL[".github/PULL_REQUEST_TEMPLATE.md"]
        TEST_VAL[".agents/skills/test-value/SKILL.md"]
    end

    subgraph "NaturalLanguageSpace"
        PR["PullRequestOpened"] --> AutoRev["Auto-Incremental Review"]
        AutoRev --> PathRules["Path-Specific Instructions"]
        PathRules --> |"archify/**"| TraceCallers["Trace Shared Callers & Schema-v1"]
        PathRules --> |"**"| EvalValue["Evaluate Value, Cost, Impact using archify-review"]
        PathRules --> |"tests/**"| EvalTest["Assess Test Value & Coverage using test-value"]
    end

    CR --> PathRules
    SKILL --> EvalValue
    PR_TMPL --> PR
    TEST_VAL --> EvalTest

    classDef default stroke:#333,fill:none;
```
*Diagram 2: CodeRabbit evaluation pipeline mapping configuration files to review instruction execution.*

### Configuration Parameters and Path Filters

* **Path Filters**: Excludes 30 generated HTML copies across 15 golden outputs under `archify/examples/` and `examples/` from review input to reduce token consumption and sparse-checkout payload size `[.coderabbit.yaml:45-75]()`.
* **Path Instructions**:
  * Root `**`: Directs the reviewer to use `[.agents/skills/archify-review/SKILL.md]()` for value, cost, and impact evaluations, and `[.agents/skills/test-value/SKILL.md]()` for testing decisions `[.coderabbit.yaml:76-87]()`.
  * `archify/**`: Mandates tracing callers of changed shared code across diagram types, preserving schema-v1 compatibility, explicit geometry, and atomic delivery `[.coderabbit.yaml:103-111]()`.
  * `.github/workflows/**`: Enforces rigorous check dispatch tracking, shard cost evaluation, and native platform protection verification `[.coderabbit.yaml:112-124]()`.

Sources:
* [.coderabbit.yaml:1-136]()
* [docs/research/coderabbit-review-cost.md:1-34]()

---

## `archify-review` Agent Skill

The internal agent skill `[.agents/skills/archify-review/SKILL.md]()` guides maintainers and automated agents through evaluating issues, pull requests, and codebase changes across three core dimensions [.agents/skills/archify-review/SKILL.md:1-3]().

* **Value**: Identifies the real user problem, beneficiaries, frequency of occurrence, downstream consequences, and whether the work is worth doing now [.agents/skills/archify-review/SKILL.md:10]().
* **Cost**: Weighs implementation and verification effort against future maintenance, understanding, and modification costs, favoring existing capabilities and proportional fixes [.agents/skills/archify-review/SKILL.md:11-12]().
* **Impact**: Traces affected behavior, modules, user consequences, and architectural coupling or constraints [.agents/skills/archify-review/SKILL.md:13-14]().

Judgments must be grounded in verified repository evidence rather than assumptions [.agents/skills/archify-review/SKILL.md:16-17]().

Sources:
* [.agents/skills/archify-review/SKILL.md:1-22]()
* [REVIEWING.md:1-57]()

---

## CODEOWNERS and Security Policy

* **CODEOWNERS**: Repository governance, GitHub Actions workflows (`/.github/workflows/**`), actions (`/.github/actions/**`), and the security policy (`/SECURITY.md`) are restricted to owner review under `[.github/CODEOWNERS]()` `[.github/CODEOWNERS:1-5]()`.
* **Security Policy**: Maintained in `[SECURITY.md]()`, outlining private vulnerability reporting procedures, supported release versions, minimal redacted reproduction requirements, and coordinated disclosure guidelines `[SECURITY.md:1-54]()`.

Sources:
* [.github/CODEOWNERS:1-5]()
* [SECURITY.md:1-54]()

---

# Page: Research Journal and Internal Agent Skills

# Research Journal and Internal Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/README.md](.agents/README.md)
- [.agents/skills/archify-tuning/SKILL.md](.agents/skills/archify-tuning/SKILL.md)
- [.agents/skills/archify-tuning/references/trace-export.md](.agents/skills/archify-tuning/references/trace-export.md)
- [.agents/skills/archify-tuning/references/trace-signals.md](.agents/skills/archify-tuning/references/trace-signals.md)
- [.agents/skills/archify-tuning/scripts/collect.mjs](.agents/skills/archify-tuning/scripts/collect.mjs)
- [.agents/skills/archify-tuning/scripts/lib.mjs](.agents/skills/archify-tuning/scripts/lib.mjs)
- [.agents/skills/archify-tuning/scripts/replay.mjs](.agents/skills/archify-tuning/scripts/replay.mjs)
- [.agents/skills/archify-tuning/scripts/round.mjs](.agents/skills/archify-tuning/scripts/round.mjs)
- [.agents/skills/archify-tuning/scripts/shots.mjs](.agents/skills/archify-tuning/scripts/shots.mjs)
- [.agents/skills/simplify-codebase/LICENSE](.agents/skills/simplify-codebase/LICENSE)
- [.agents/skills/simplify-codebase/SKILL.md](.agents/skills/simplify-codebase/SKILL.md)
- [.agents/skills/simplify-codebase/agents/openai.yaml](.agents/skills/simplify-codebase/agents/openai.yaml)
- [.agents/skills/simplify-codebase/references/boundaries-and-lifecycle.md](.agents/skills/simplify-codebase/references/boundaries-and-lifecycle.md)
- [.agents/skills/simplify-codebase/references/decision-records.md](.agents/skills/simplify-codebase/references/decision-records.md)
- [.agents/skills/simplify-codebase/references/execution-and-recovery.md](.agents/skills/simplify-codebase/references/execution-and-recovery.md)
- [.agents/skills/simplify-codebase/references/integrating-findings.md](.agents/skills/simplify-codebase/references/integrating-findings.md)
- [.agents/skills/simplify-codebase/references/investigation.md](.agents/skills/simplify-codebase/references/investigation.md)
- [.agents/skills/test-value/LICENSE](.agents/skills/test-value/LICENSE)
- [.agents/skills/test-value/SKILL.md](.agents/skills/test-value/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [archify/renderers/workflow/workflow-migration-geometry.mjs](archify/renderers/workflow/workflow-migration-geometry.mjs)
- [test/archify-tuning.test.mjs](test/archify-tuning.test.mjs)

</details>



This page details the maintainer workspace tooling located in `.agents/skills/` and the research journal framework used to audit, tune, and evolve Archify [AGENTS.md:1-21](). It covers the execution mechanics of internal tuning scripts (`replay.mjs`, `collect.mjs`, `shots.mjs`), test value principles, codebase simplification protocols, and visual-evolution round handling.

---

## 1. Maintainer Workspace Architecture and Skills

The `.agents/skills/` directory houses specialized tooling and methodologies used by maintainers to evaluate layout accuracy, capture agent session histories, optimize test suites, and remove accidental complexity without mutating user-facing installations [AGENTS.md:1-21](), [.agents/README.md:1-27]().

The workspace comprises three primary skills:
- `archify-tuning`: Evaluates diagram accuracy, visual quality, and authoring speed using automated replay and screenshot collection [,.agents/skills/archify-tuning/SKILL.md:1-56]().
- `simplify-codebase`: Performs evidence-backed deletion or consolidation of dead code, redundant APIs, and accidental complexity [.agents/skills/simplify-codebase/SKILL.md:1-83]().
- `test-value`: Audits slow, brittle, or redundant tests to protect valuable outcomes at proportionate cost [.agents/skills/test-value/SKILL.md:1-77]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TuningGoalAndPrompt"] --> B["AgentAuthoringRun"]
        C["SimplificationRequest"] --> D["EvidenceAudit"]
    end
    subgraph "CodeEntitySpace"
        B --> E["replay.mjs"]
        B --> F["collect.mjs"]
        F --> G["shots.mjs"]
        D --> H["simplify-codebase/SKILL.md"]
        I["test-value/SKILL.md"] --> J["test/archify-tuning.test.mjs"]
    end
    E --> K["renderedSvgFingerprint()"]
    F --> L["contentLost()"]
    G --> M["ChromeVisualBrowser"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [.agents/skills/archify-tuning/SKILL.md:1-56](), [.agents/skills/archify-tuning/scripts/replay.mjs:10-88](), [.agents/skills/archify-tuning/scripts/collect.mjs:20-84](), [.agents/skills/archify-tuning/scripts/shots.mjs:36-72]()

---

## 2. Replay, Collect, and Shot Execution Pipelines

The `archify-tuning` skill relies on three core execution scripts that coordinate benchmark verification, session log harvesting, and CDP-based visual inspection [,.agents/skills/archify-tuning/SKILL.md:35-44]().

### Replay Engine (`replay.mjs`)
The replay script renders every benchmark first draft across two Archify code trees (base and head), comparing pass rates and computing SVG fingerprints [.agents/skills/archify-tuning/scripts/replay.mjs:1-118]().

```mermaid
sequenceDiagram
    participant CLI as "replay.mjs"
    participant Base as "baseTree"
    participant Head as "headTree"
    participant Fingerprint as "renderedSvgFingerprint()"

    CLI->>Base: Spawn "bin/archify.mjs render"
    CLI->>Head: Spawn "bin/archify.mjs render"
    Base-->CLI: Output HTML artifact
    Head-->CLI: Output HTML artifact
    CLI->>Fingerprint: Compute SVG structural hash
    Fingerprint-->>CLI: Return comparison metrics
```
Sources: [.agents/skills/archify-tuning/scripts/replay.mjs:10-88](), [.agents/skills/archify-tuning/scripts/lib.mjs:1-100]()

The `replay.mjs` script identifies tree revisions via `git` commands, executes parallel rendering passes, and exits with status `1` if any previously passing benchmark regresses on the head branch [.agents/skills/archify-tuning/scripts/replay.mjs:45-118]().

### Collection Engine (`collect.mjs`)
The `collect.mjs` script reads agent session history (either from Devin CLI SQLite databases or normalized JSON trace exports) to measure tool call frequency, diagnostic codes, and content loss between first drafts and final candidates [.agents/skills/archify-tuning/scripts/collect.mjs:1-219](). It strips repository-specific evidence before writing drafts into the benchmark corpus [.agents/skills/archify-tuning/scripts/collect.mjs:1-14]().

### Screenshot and Browser Inspection (`shots.mjs`)
The `shots.mjs` script integrates with `archify/bin/visual-check.mjs` to capture headless Chrome screenshots of base and head render pairs at a 1440px desktop viewport [.agents/skills/archify-tuning/scripts/shots.mjs:1-95]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        A["shots.mjs"] --> B["findChrome()"]
        B --> C["ChromeVisualBrowser"]
        C --> D["CDPSessionCapture"]
        D --> E["shots/index.html"]
    end
    subgraph "NaturalLanguageSpace"
        F["VisualReviewPair"] --> E
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [.agents/skills/archify-tuning/scripts/shots.mjs:1-95]()

---

## 3. Test Rig and Content Loss Verification

Maintainers verify parser and rendering correctness using `test/archify-tuning.test.mjs` [test/archify-tuning.test.mjs:1-302](). This test suite validates helper functions that detect dropped diagram elements, membership modifications, and authored control preservations [test/archify-tuning.test.mjs:17-60]().

| Helper Function | Target File | Verification Responsibility |
| --- | --- | --- |
| `contentLost()` | `.agents/skills/archify-tuning/scripts/lib.mjs` | Identifies elements, relations, and containers dropped between first draft and final candidate [test/archify-tuning.test.mjs:17-32](). |
| `authoredControls()` | `.agents/skills/archify-tuning/scripts/lib.mjs` | Separates fully automatic layouts from manually pinned coordinates and routing hints [test/archify-tuning.test.mjs:34-40](). |
| `benchmarkDocument()` | `.agents/skills/archify-tuning/scripts/lib.mjs` | Strips private repository source evidence while preserving layout geometry for benchmark storage [test/archify-tuning.test.mjs:41-52](). |
| `finalizeStatus()` | `.agents/skills/archify-tuning/scripts/lib.mjs` | Parses finalize gate results from process execution logs [test/archify-tuning.test.mjs:53-60](). |

Sources: [test/archify-tuning.test.mjs:17-60]()

---

## 4. Research Journal Framework and Evolution Rounds

The tuning journal (`$ARCHIFY_TUNING_HOME/journal.md`) records experimental rounds, visual-evolution slices, and delight/stability trade-offs [,.agents/skills/archify-tuning/SKILL.md:37-41](). 

Each journal entry follows a structured investigation cycle:
1. **Bound the Question:** Define a user-visible defect, hypothesis, and time budget [,.agents/skills/archify-tuning/SKILL.md:47]().
2. **Choose the Experiment:** Use fixed JSON IR inputs for renderer changes or independent author runs for prompt/instruction adjustments [,.agents/skills/archify-tuning/SKILL.md:48]().
3. **Attribute Cause:** Distinguish source misunderstanding, automatic node placement, orthogonal routing defects, and diagnostic rule failures [,.agents/skills/archify-tuning/SKILL.md:49]().
4. **Verify Claim:** Run affected public regression tests and compare outputs across viewports [,.agents/skills/archify-tuning/SKILL.md:51]().

Sources: [.agents/skills/archify-tuning/SKILL.md:37-56]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/bin/archify.mjs](archify/bin/archify.mjs)
- [archify/bin/finalize.mjs](archify/bin/finalize.mjs)
- [archify/bin/visual-check.mjs](archify/bin/visual-check.mjs)
- [archify/references/authoring-contract.md](archify/references/authoring-contract.md)
- [archify/references/authoring-defaults.md](archify/references/authoring-defaults.md)
- [archify/references/delivery-contract.md](archify/references/delivery-contract.md)
- [archify/references/repository-authoring.md](archify/references/repository-authoring.md)
- [archify/renderers/architecture/routing.mjs](archify/renderers/architecture/routing.mjs)
- [archify/renderers/shared/generated-validators.mjs](archify/renderers/shared/generated-validators.mjs)
- [archify/schemas/README.md](archify/schemas/README.md)
- [archify/schemas/architecture.schema.json](archify/schemas/architecture.schema.json)
- [archify/schemas/common.schema.json](archify/schemas/common.schema.json)
- [archify/schemas/dataflow.schema.json](archify/schemas/dataflow.schema.json)
- [archify/schemas/lifecycle.schema.json](archify/schemas/lifecycle.schema.json)
- [archify/schemas/sequence.schema.json](archify/schemas/sequence.schema.json)
- [archify/schemas/workflow.schema.json](archify/schemas/workflow.schema.json)
- [test/cli.test.mjs](test/cli.test.mjs)
- [test/sequence-width-review.test.mjs](test/sequence-width-review.test.mjs)

</details>



The Archify system core implements a deterministic **Validate-Layout-Render** pipeline. Rather than depending on heuristic graph-drawing engines like Dagre or Graphviz, Archify relies on precise coordinate placement, layout geometry modules, and typed JSON intermediate representations (IR). This page provides a high-level overview of the internal structure, pipelines, schemas, geometry engines, and delivery mechanisms, linking to detailed child pages for each subsystem.

### The Validate-Layout-Render Pipeline

Every diagram execution—whether invoked through the command-line interface or via LLM agent tooling—passes through four core stages:

1. **Load & Validate**: The input file is parsed and validated against schema definitions using Ajv validators [archify/bin/archify.mjs:151-158](). Invalid structures immediately produce a `Structured Repair Receipt` with actionable diagnostics.
2. **Geometry Calculation**: Typed renderers compute absolute coordinates, layout grids, or row-stage positions [archify/renderers/dataflow/render-dataflow.mjs:23](), [archify/renderers/architecture/render-architecture.mjs:62-62]().
3. **Logical Validation**: Renderers evaluate composition and layout constraints, such as overlapping boundaries or route collisions [archify/test/layout-rules.test.mjs:6-7](). Specialized checks are run via compilers like workflow compilation [archify/renderers/workflow/render-workflow.mjs:14-17]().
4. **Template Injection**: The resulting SVG DOM, metadata, and configuration blocks are injected into the HTML asset container via output writers [archify/renderers/workflow/render-workflow.mjs:33-34]().

**System Data Flow Pipeline**
```mermaid
graph TD
    "JSONInput"["JSON IR File"] --> "CLI"["bin/archify.mjs"]
    "CLI" --> "Validate"["Load & Validate Schema"]
    "Validate" --> "Geometry"["Geometry Calculation renderers/*"]
    "Geometry" --> "Logical"["Logical Validation & Checks"]
    "Logical" --> "Render"["Template Injection writeDiagram"]
    "Render" --> "HTML"["Standalone HTML Artifact"]
    "Validate" --> "Receipt"["Structured Diagnostic Receipt"]
    "Logical" --> "Receipt"
```
Sources: [archify/bin/archify.mjs:151-158](), [archify/renderers/workflow/render-workflow.mjs:14-34](), [archify/renderers/dataflow/render-dataflow.mjs:23](), [archify/renderers/architecture/render-architecture.mjs:62-62](), [archify/test/layout-rules.test.mjs:6-7]()

---

### Architecture to Code Entity Mapping

To bridge natural language subsystem concepts with concrete implementation entities across the codebase, the following diagram maps architectural boundaries directly to their defining module paths and functions.

**System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI Dispatcher"]
        WFCompiler["Workflow Compiler"]
        GridPlacer["Grid Placement Engine"]
        Router["Orthogonal Router"]
        AtomicDeliverer["Atomic Delivery Guard"]
    end

    subgraph "Code Entity Space"
        ArchifyBin["bin/archify.mjs"]
        WorkflowRender["renderers/workflow/render-workflow.mjs"]
        ArchRender["renderers/architecture/render-architecture.mjs"]
        RouterMod["renderers/architecture/routing.mjs"]
        AtomicMod["renderers/shared/atomic-output.mjs"]
    end

    CLI --> ArchifyBin
    WFCompiler --> WorkflowRender
    GridPlacer --> ArchRender
    Router --> RouterMod
    AtomicDeliverer --> AtomicMod
```
Sources: [archify/bin/archify.mjs:1-34](), [archify/renderers/workflow/render-workflow.mjs:5-17](), [archify/renderers/architecture/render-architecture.mjs:62-62](), [archify/renderers/architecture/routing.mjs:24-75](), [archify/renderers/shared/atomic-output.mjs:1-22]()

---

### 2.1. CLI and Entry Points

The primary entry point is `bin/archify.mjs`, which coordinates sub-commands such as `render`, `validate`, `inspect`, `check`, `deliver`, `finalize`, `preview`, `compare`, `doctor`, `demo`, `guide`, `brands`, `migrate`, and `visual-check` [archify/bin/archify.mjs:13-34](). It handles argument parsing, process dispatch, preview server initialization, and output writing through shared helpers.

For details, see [CLI and Entry Points](#2.1).
Sources: [archify/bin/archify.mjs:13-34]()

---

### 2.2. JSON Intermediate Representation (IR) and Schemas

Archify uses a strictly versioned JSON IR format. Ten distinct diagram-type schemas and a shared common definitions schema (`schemas/common.schema.json`) govern input validation [archify/schemas/README.md:1-21](). This layer handles schema version policies, Ajv-generated validation bindings, migrations, and degraded fallback modes.

For details, see [JSON Intermediate Representation (IR) and Schemas](#2.2).
Sources: [archify/schemas/README.md:1-21](), [archify/schemas/common.schema.json:1-181]()

---

### 2.3. Shared Geometry and Layout Engine

Located under `renderers/shared/`, modules like `geometry.mjs`, `route-quality.mjs`, `text-fit.mjs`, `legend.mjs`, and `utils.mjs` provide pure geometric helpers [archify/renderers/architecture/routing.mjs:5-24](). They handle automatic port spreading, orthogonal routing, collision detection, and layout-report serialization.

For details, see [Shared Geometry and Layout Engine](#2.3).
Sources: [archify/renderers/architecture/routing.mjs:5-24]()

---

### 2.4. HTML Template and Theme Engine

Generated SVGs are embedded into `assets/template.html`. This engine includes a CSS-variable theming system supporting presets (`classic`, `signal-flow`, `blueprint`, `editorial`), a FOUC guard, embedded font assets, SVG slot injection, and client-side runtime handlers.

For details, see [HTML Template and Theme Engine](#2.4).
Sources: [archify/schemas/common.schema.json:21-26](), [archify/schemas/README.md:48-51]()

---

### 2.5. Architecture Delta

Implemented in `architecture-delta.mjs`, the delta subsystem compares two JSON IR snapshots to compute a change report categorized into Before, Delta, and After states. It supports the CLI `compare` command and generates detailed inspection receipts [archify/bin/archify.mjs:18-18]().

For details, see [Architecture Delta](#2.5).
Sources: [archify/bin/archify.mjs:18-18]()

---

### 2.6. Engineering Profiles and Repository Evidence

Opt-in validation overlays allow diagrams to reference actual source repositories. This includes deployment-ownership profiles and the Repository Evidence system, which binds commit-pinned source beacons, SRC links, and git blob verifications.

For details, see [Engineering Profiles and Repository Evidence](#2.6).
Sources: [archify/schemas/common.schema.json:134-147]()

---

### 2.7. Diagnostics and Delivery Contract

Archify enforces structured diagnostics with error codes, evidence paths, and supported fixes. The delivery contract manages atomic writes, pending journals, concurrency locks (`.archify-delivery-lock.json`), output recovery, update checks, and visual-check evidence capture [archify/bin/archify.mjs:13-25](), [archify/bin/visual-check.mjs:34-54]().

For details, see [Diagnostics and Delivery Contract](#2.7).
Sources: [archify/bin/archify.mjs:13-25](), [archify/bin/visual-check.mjs:34-54]()

---

### 2.8. Localization and Internationalization

Localization is handled via locale packs under `archify/locales/*.json` and `renderers/shared/i18n.mjs`. Through `meta.locale` and `meta.translations`, the viewer supports multi-language rendering while maintaining language continuity across documentation and artifacts [archify/references/authoring-contract.md:62-104]().

For details, see [Localization and Internationalization](#2.8).
Sources: [archify/references/authoring-contract.md:62-104]()

---

# Page: CLI and Entry Points

# CLI and Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/bin/archify.mjs](archify/bin/archify.mjs)
- [archify/bin/finalize.mjs](archify/bin/finalize.mjs)
- [archify/bin/open-artifact.mjs](archify/bin/open-artifact.mjs)
- [archify/bin/preview.mjs](archify/bin/preview.mjs)
- [archify/bin/visual-check.mjs](archify/bin/visual-check.mjs)
- [archify/references/authoring-defaults.md](archify/references/authoring-defaults.md)
- [archify/references/delivery-contract.md](archify/references/delivery-contract.md)
- [archify/references/repository-authoring.md](archify/references/repository-authoring.md)
- [archify/renderers/architecture/routing.mjs](archify/renderers/architecture/routing.mjs)
- [archify/renderers/shared/cli.mjs](archify/renderers/shared/cli.mjs)
- [archify/renderers/shared/owned-temp-directory.mjs](archify/renderers/shared/owned-temp-directory.mjs)
- [archify/renderers/shared/repository-evidence.mjs](archify/renderers/shared/repository-evidence.mjs)
- [docs/reviews/dev-stability-repair-20260922.md](docs/reviews/dev-stability-repair-20260922.md)
- [scripts/run-windows-path-tests.mjs](scripts/run-windows-path-tests.mjs)
- [test/cli.test.mjs](test/cli.test.mjs)
- [test/repository-evidence-partial-clone.test.mjs](test/repository-evidence-partial-clone.test.mjs)
- [test/sequence-width-review.test.mjs](test/sequence-width-review.test.mjs)
- [test/temp-cleanup.test.mjs](test/temp-cleanup.test.mjs)
- [test/visual-check.test.mjs](test/visual-check.test.mjs)

</details>



The Archify CLI serves as the primary interface for generating diagrams, validating JSON input, and inspecting internal layout calculations. It acts as a dispatcher that routes commands to specific typed renderers and shared utility scripts.

## CLI Entry Point (`bin/archify.mjs`)

The main entry point is `bin/archify.mjs`, a Node.js executable that manages argument parsing and process spawning [archify/bin/archify.mjs:1-12](). It supports a wide range of diagram types including `architecture`, `workflow`, `sequence`, `dataflow`, `lifecycle`, `erd`, `tree`, `class`, `timeline`, and `waterfall` [archify/bin/archify.mjs:12-12]().

### Sub-commands

| Command | Description | Implementation |
| :--- | :--- | :--- |
| `render` | Generates a standalone HTML diagram from a JSON IR file. | `runNode` / typed renderers [archify/bin/archify.mjs:207-220]() |
| `compare` | Generates a three-view delta artifact between two Architecture JSON snapshots. | `architecture-delta.mjs` [archify/bin/archify.mjs:222-258]() |
| `deliver` | Runs a production-grade pipeline: validate, render, and post-render `check` with concurrency locks. | `commandDeliver` [archify/bin/archify.mjs:308-348]() |
| `finalize` | Executes validation, delivery, check, and browser verification passes. | `bin/finalize.mjs` [archify/bin/finalize.mjs:22-22]() |
| `preview` | Starts a loopback HTTP server for live-reloading diagram previews. | `preview.mjs` [archify/bin/preview.mjs:1-12]() |
| `validate` | Performs JSON schema validation and layout rule checks. | `runNode` with renderer [archify/bin/archify.mjs:275-296]() |
| `migrate` | Migrates a workflow diagram from an older schema version to a newer one. | `workflow-migration` [archify/bin/archify.mjs:298-306]() |
| `inspect` | Alias for `validate --layout-json`. Outputs computed coordinates. | [archify/bin/archify.mjs:23-23]() |
| `check` | Runs the post-render artifact checker on a generated HTML file. | `check-render-output.mjs` [archify/bin/archify.mjs:195-205]() |
| `visual-check` | Captures screenshots of a rendered HTML file across different viewports and themes. | `visual-check.mjs` [archify/bin/visual-check.mjs:34-45]() |
| `guide` | Interactive or JSON-based scenario recommender. | `recipes/guide.mjs` [archify/bin/archify.mjs:386-398]() |
| `brands` | Lists bundled brands or captures remote brand assets. | `brand-marks.mjs` [archify/bin/archify.mjs:27-28]() |
| `examples` | Renders all bundled example diagrams to the `examples/` directory. | `commandExamples` [archify/bin/archify.mjs:458-470]() |
| `doctor` | Validates the integrity of the local Archify installation. | `commandDoctor` [archify/bin/archify.mjs:405-438]() |
| `demo` | Scaffolds a demonstration directory with all example types. | `commandDemo` [archify/bin/archify.mjs:440-456]() |

### Command Dispatch Flow

Title: "CLI_Dispatch_Flow"
```mermaid
graph TD
    CLI_START["bin/archify.mjs"] --> ParseArgs["Parse Arguments & Options"]
    ParseArgs --> CommandSwitch{"Command Match?"}
    CommandSwitch -- "render" --> RunNodeRender["runNode(render-<type>.mjs)"]
    CommandSwitch -- "deliver" --> RunDeliver["commandDeliver()"]
    CommandSwitch -- "preview" --> RunPreview["spawn(preview.mjs)"]
    CommandSwitch -- "compare" --> RunCompare["runNode(architecture-delta.mjs)"]
    CommandSwitch -- "finalize" --> RunFinalize["runNode(finalize.mjs)"]
    CommandSwitch -- "visual-check" --> RunVisualCheck["runNode(visual-check.mjs)"]
    
    RunNodeRender --> LoadDiag["loadDiagram()"]
    RunDeliver --> LoadDiag
    LoadDiag --> ValSchema["validateSchema()"]
    ValSchema --> TypedLayout["Typed Layout Logic"]
    TypedLayout --> WriteDiag["writeDiagram()"]
```
Sources: [archify/bin/archify.mjs:1-56](), [archify/bin/archify.mjs:207-220](), [archify/bin/archify.mjs:308-348]()

---

## Shared CLI Helper (`renderers/shared/cli.mjs`)

Every typed renderer imports a standard lifecycle from `renderers/shared/cli.mjs`. This helper abstracts filesystem operations, template injection, and common validation logic.

### `loadDiagram` and `loadDiagramWithBrandMarks`
The `loadDiagram` function initializes the rendering process by [archify/renderers/shared/cli.mjs:47-102]():
1. Establishing a diagnostic boundary via `installRendererDiagnosticBoundary` [archify/renderers/shared/cli.mjs:50-50]().
2. Resolving and reading the input JSON file [archify/renderers/shared/cli.mjs:52-65]().
3. Parsing JSON input and invoking `validateSchema` [archify/renderers/shared/cli.mjs:66-81]().
4. Applying locale translations and engineering profile checks [archify/renderers/shared/cli.mjs:82-84]().
5. Verifying repository evidence against `ARCHIFY_REPO_ROOT` [archify/renderers/shared/cli.mjs:85-85]().
6. Reading `assets/template.html` and resolving the output path with `resolveOutputPath` [archify/renderers/shared/cli.mjs:86-96]().

`loadDiagramWithBrandMarks` extends this behavior by asynchronously preparing diagram brand marks [archify/renderers/shared/cli.mjs:107-111]().

Sources: [archify/renderers/shared/cli.mjs:47-111]()

---

## Live Preview System (`bin/preview.mjs`)

The `preview` command launches a local HTTP server that watches the input JSON file for changes.

*   **Change Detection**: It uses polling and SHA-256 hashing to track modifications on the source file [archify/bin/preview.mjs:31-42]().
*   **Structured Feedback**: On change, it triggers a background render. If rendering fails, `stderr` diagnostics are piped into a browser overlay [archify/bin/preview.mjs:112-131]().
*   **EventSource**: The browser connects via Server-Sent Events (`/events`) for live state transitions (`checking`, `verified`, `needs-fix`) [archify/bin/preview.mjs:112-135]().
*   **Artifact Opening**: Platform-specific openers (`open`, `xdg-open`, `powershell.exe`) are handled via `open-artifact.mjs` and `openLoopbackUrl` [archify/bin/preview.mjs:8]().

Sources: [archify/bin/preview.mjs:1-135](), [archify/bin/open-artifact.mjs:1-86]()

---

## Data Flow: From IR to Rendered Artifact

Title: "Data_Flow_Architecture"
```mermaid
graph LR
    JSON_IR["Web_App_JSON [web-app.architecture.json]"] --> CLI_Entry["CLI Dispatcher [bin/archify.mjs]"]
    CLI_Entry --> Load_Helper["loadDiagram() [renderers/shared/cli.mjs]"]
    Load_Helper --> Validator["validateSchema() [renderers/shared/validator.mjs]"]
    Validator --> Repo_Verify["verifyRepositoryEvidence() [renderers/shared/repository-evidence.mjs]"]
    Repo_Verify --> Router["createRouter() [renderers/architecture/routing.mjs]"]
    Router --> Output_Resolver["resolveOutputPath() [renderers/shared/output-path.mjs]"]
    Output_Resolver --> Writer["writeDiagram() [renderers/shared/cli.mjs]"]
    Writer --> Final_HTML["Standalone HTML Artifact"]
```
Sources: [archify/bin/archify.mjs:140-171](), [archify/renderers/shared/cli.mjs:47-102](), [archify/renderers/shared/repository-evidence.mjs:154-393]()

---

## Structured Diagnostics and Repair Receipts

When a renderer or validation check fails, Archify emits a fail-closed JSON diagnostic object containing `diagnostics[]` rather than raw stack traces. Each entry includes a stable error `code`, a `subject` JSON path, measured `evidence`, and `supportedFixes` to guide automated repair [archify/bin/archify.mjs:111-120]().

Sources: [archify/bin/archify.mjs:111-120]()

---

## Atomic Delivery and Output Path Helpers

The `deliver` command guarantees atomic delivery through exclusive file locks (`.archify-delivery-lock.json`), persistent sidecar provenance records (`.delivery.json`), and pending recovery journals (`.delivery-pending.json`) [archify/bin/archify.mjs:13-19](). 

Path utilities in `renderers/shared/output-path.mjs` ensure collision-free paths, prevent input overwrites, and detect symbolic link cycles using `canonicalFuturePath` and `pathsAlias` [archify/renderers/shared/output-path.mjs:51-218]().

Sources: [archify/bin/archify.mjs:13-19](), [archify/renderers/shared/output-path.mjs:51-218]()

---

# Page: JSON Intermediate Representation (IR) and Schemas

# JSON Intermediate Representation (IR) and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/references/authoring-contract.md](archify/references/authoring-contract.md)
- [archify/renderers/shared/generated-validators.mjs](archify/renderers/shared/generated-validators.mjs)
- [archify/renderers/shared/validator.mjs](archify/renderers/shared/validator.mjs)
- [archify/schemas/README.md](archify/schemas/README.md)
- [archify/schemas/architecture.schema.json](archify/schemas/architecture.schema.json)
- [archify/schemas/common.schema.json](archify/schemas/common.schema.json)
- [archify/schemas/dataflow.schema.json](archify/schemas/dataflow.schema.json)
- [archify/schemas/lifecycle.schema.json](archify/schemas/lifecycle.schema.json)
- [archify/schemas/sequence.schema.json](archify/schemas/sequence.schema.json)
- [archify/schemas/workflow.schema.json](archify/schemas/workflow.schema.json)
- [docs/authoring-cookbook.md](docs/authoring-cookbook.md)
- [docs/authoring-cookbook.zh-CN.md](docs/authoring-cookbook.zh-CN.md)

</details>



Archify utilizes a **JSON Intermediate Representation (IR)** as the source of truth for all diagrams. This format decouples the logical structure of a diagram (participants, nodes, flows) from the final SVG rendering. Every diagram type is governed by a strict JSON Schema, ensuring that LLM agents and human users produce valid, renderable inputs.

## Purpose and Scope

This page documents the internal architecture of Archify's JSON IR subsystem, including the schema versioning policy, the complete set of ten diagram-type schemas, common metadata definitions, pre-compiled Ajv validators, migration rules, and the graceful degraded execution mode.

---

## Schema Architecture and Versioning

The system implements a multi-layered validation strategy. A shared core defines common primitives, while specialized schemas define the unique layout budgets for each of the ten diagram types.

### Schema Versioning Policy
Archify uses a mandatory `schema_version` field defined as a constant or enumeration in each schema [archify/schemas/architecture.schema.json:9](), [archify/schemas/workflow.schema.json:16-21](). The `schema_version` pins the IR contract: a file that validates today keeps validating on every release [archify/schemas/README.md:1-26]().

*   **Version 1**: The standard fixed-layout compatibility contract for Architecture, Sequence, Dataflow, ERD, Class, Tree, Timeline, and Waterfall [archify/schemas/README.md:8-21]().
*   **Version 2**: Supported by the **Workflow** renderer, opting into the readable workflow compiler and structured lanes/phases [archify/schemas/README.md:10]().
*   **Version 3**: Supported by the **Lifecycle** renderer, utilizing automatic main-path layout [archify/schemas/lifecycle.schema.json:16-19]().

### The Ten Diagram-Type Schemas
Every typed renderer consumes a JSON IR file validated against one of the schemas stored in `archify/schemas/` [archify/schemas/README.md:1-21]():

| Schema File | Governs Diagram Type | Structural Arrays / Key Elements |
| :--- | :--- | :--- |
| `architecture.schema.json` | `architecture` | `components`, `boundaries`, `connections` [archify/schemas/README.md:14]() |
| `workflow.schema.json` | `workflow` | `lanes`, `phases`, `groups`, `mainPath`, `nodes`, `edges` [archify/schemas/README.md:10]() |
| `sequence.schema.json` | `sequence` | `participants`, `segments`, `messages`, `activations` [archify/schemas/README.md:11]() |
| `dataflow.schema.json` | `dataflow` | `stages`, `nodes`, `flows` [archify/schemas/README.md:12]() |
| `lifecycle.schema.json` | `lifecycle` | `mainPath`, `states`, `transitions` [archify/schemas/README.md:13]() |
| `erd.schema.json` | `erd` | `entities`, `relationships` [archify/schemas/README.md:15]() |
| `class.schema.json` | `class` | `types`, `relationships` [archify/schemas/README.md:17]() |
| `tree.schema.json` | `tree` | `nodes` (each with one `parent`) [archify/schemas/README.md:16]() |
| `timeline.schema.json` | `timeline` | `events` (`lanes` optional) [archify/schemas/README.md:18]() |
| `waterfall.schema.json` | `waterfall` | `spans` (each with optional `parent`) [archify/schemas/README.md:19]() |

Every diagram schema requires `schema_version`, `diagram_type`, `meta` (with `title` and a durable portable `output`), and its primary structural arrays, setting `additionalProperties: false` at every level to reject unknown fields [archify/schemas/README.md:22-25]().

**Sources:** [archify/schemas/README.md:1-26](), [archify/schemas/architecture.schema.json:1-10](), [archify/schemas/workflow.schema.json:1-21](), [archify/schemas/sequence.schema.json:1-17](), [archify/schemas/lifecycle.schema.json:1-19]().

---

## Validation Pipeline and Generated Ajv Validators

Validation occurs via compiled Ajv validators that operate directly on parsed JSON inputs, providing LLM-friendly diagnostic feedback when validation fails.

### Standalone Validation Logic
At development time, schemas are compiled into standalone validation functions via `scripts/generate-validators.mjs`. The resulting `archify/renderers/shared/generated-validators.mjs` allows runtime validation to execute without live `ajv` compilation overhead or runtime package dependencies [archify/renderers/shared/generated-validators.mjs:1-2]().

The core validation wrapper resides in `archify/renderers/shared/validator.mjs`, which exposes `validateSchema(diagramType, data)` [archify/renderers/shared/validator.mjs:38](). When validation fails, `annotatedPath()` and `formatErrors()` map the JSON instance path back to nearest element identifiers (such as node `id` or `label`), generating actionable error objects containing expected properties and `supportedFixes` [archify/renderers/shared/validator.mjs:6-76]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["UserOrAgentJSONInput"]
    end

    subgraph "Code Entity Space"
    B["cli.mjs: loadDiagram()"]
    C["validator.mjs: validateSchema()"]
    D["generated-validators.mjs: compiledValidator()"]
    E["diagnostics.mjs: throwDiagnosticError()"]
    F["Renderer: render() layout execution"]
    end

    A --> B
    B --> C
    C --> D
    D -- "Schema Invalid" --> E
    E --> H["Emit Structured Diagnostic & Exit Non-Zero"]
    D -- "Schema Valid" --> F
```

**Sources:** [archify/renderers/shared/validator.mjs:1-83](), [archify/renderers/shared/generated-validators.mjs:1-2]()

---

## Common Definitions and Metadata Contracts (`common.schema.json`)

To maintain consistency across all ten diagram types, shared definitions are consolidated in `archify/schemas/common.schema.json` [archify/schemas/README.md:20]().

### Core Shared Definitions
*   **`$defs/id`**: Element identifiers matching `^[a-zA-Z][a-zA-Z0-9_-]*$` [archify/schemas/common.schema.json:6-9]().
*   **`$defs/locale`**: Well-formed language tags matching `^[a-z]{2,3}(-[A-Za-z0-9]{2,8})*$` [archify/schemas/common.schema.json:10-14]().
*   **`$defs/translations`**: Optional per-key string overrides mapping canonical message keys to localized text [archify/schemas/common.schema.json:15-20]().
*   **`$defs/animation`**: Enumeration supporting `"trace"` or `"none"` [archify/schemas/common.schema.json:21-23]().
*   **`$defs/visualPreset`**: Styling presets supporting `"classic"`, `"signal-flow"`, `"blueprint"`, or `"editorial"` [archify/schemas/common.schema.json:24-26]().
*   **`$defs/componentType`**: Standard semantic kinds: `frontend`, `backend`, `database`, `cloud`, `security`, `messagebus`, `external` [archify/schemas/common.schema.json:71-73]().
*   **`$defs/repository`**: Provenance metadata requiring `url` and 40-character git commit `revision` [archify/schemas/common.schema.json:134-146]().
*   **`$defs/sourceReferences`**: Array of source-code location links binding nodes to repository files and line numbers [archify/schemas/common.schema.json:148-163]().

```mermaid
graph LR
    subgraph "Common Definitions Space"
    C["common.schema.json"]
    C --> D1["id"]
    C --> D2["locale"]
    C --> D3["componentType"]
    C --> D4["repository"]
    end

    subgraph "Diagram Schemas Space"
    S1["architecture.schema.json"]
    S2["workflow.schema.json"]
    S3["sequence.schema.json"]
    S4["dataflow.schema.json"]
    end

    D1 -. "$ref" .- S1
    D3 -. "$ref" .- S1
    D2 -. "$ref" .- S2
    D4 -. "$ref" .- S4
```

**Sources:** [archify/schemas/common.schema.json:1-181](), [archify/schemas/README.md:17-40]()

---

## Migrations and Degraded Mode

Archify enforces robust migration paths and graceful failure modes to prevent runtime crashes during malformed or legacy inputs.

### Workflow and Schema Migrations
For workflows, authors may use schema version 1 (fixed geometry legacy contract) or schema version 2 (readable compiler layout) [archify/references/authoring-contract.md:28-34](). When migrating workflow documents, coordinate arrays and semantic edge labels must be preserved according to the workflow migration and layout-receipt contracts [archify/references/authoring-contract.md:30-32]().

### Graceful Degraded Mode and Safety Contract
When parsing inputs in CLI or programmatic invocation, any malformed-but-JSON-legal document is intercepted during validation. Rather than raising unhandled exceptions or writing `NaN` into SVG coordinate attributes, the system catches validation failures, outputs structured diagnostic error codes (e.g., `schema/required`, `schema/additionalProperties`), and exits cleanly with a non-zero status code.

**Sources:** [archify/references/authoring-contract.md:28-34](), [archify/renderers/shared/validator.mjs:70-82]()

---

# Page: Shared Geometry and Layout Engine

# Shared Geometry and Layout Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/references/architecture-layout-repair.md](archify/references/architecture-layout-repair.md)
- [archify/renderers/architecture/labels.mjs](archify/renderers/architecture/labels.mjs)
- [archify/renderers/architecture/render-architecture.mjs](archify/renderers/architecture/render-architecture.mjs)
- [archify/renderers/dataflow/render-dataflow.mjs](archify/renderers/dataflow/render-dataflow.mjs)
- [archify/renderers/lifecycle/README.md](archify/renderers/lifecycle/README.md)
- [archify/renderers/lifecycle/render-lifecycle.mjs](archify/renderers/lifecycle/render-lifecycle.mjs)
- [archify/renderers/shared/geometry.mjs](archify/renderers/shared/geometry.mjs)
- [archify/renderers/shared/layout-report.mjs](archify/renderers/shared/layout-report.mjs)
- [archify/renderers/shared/route-quality.mjs](archify/renderers/shared/route-quality.mjs)
- [archify/renderers/shared/text-fit.mjs](archify/renderers/shared/text-fit.mjs)
- [archify/renderers/shared/utils.mjs](archify/renderers/shared/utils.mjs)
- [archify/renderers/workflow/render-workflow.mjs](archify/renderers/workflow/render-workflow.mjs)
- [archify/scripts/check-render-output.mjs](archify/scripts/check-render-output.mjs)
- [test/lifecycle-layout.test.mjs](test/lifecycle-layout.test.mjs)

</details>



The Archify rendering pipeline relies on a central library of pure geometry helpers, port spreading algorithms, orthogonal routing checks, text-fitting utilities, and layout-report serializers located in `renderers/shared/`. Because Archify rejects traditional third-party auto-layout engines (such as Dagre or ELK) in favor of explicit coordinate placement driven by schemas and deterministic logic, these utilities form the mathematical foundation for measuring overlaps, routing paths, and generating actionable validation hints.

Sources: [renderers/shared/geometry.mjs:1-15](), [renderers/shared/text-fit.mjs:1-15]()

---

## Core Geometry Utilities (`geometry.mjs`)

The geometry engine treats all visual entities (components, nodes, states, and labels) as bounding boxes or point arrays. Renderers calculate their own layout tables and pass measured rectangles—objects containing `{x, y, width, height, cx, cy}`—into these pure geometry functions [renderers/shared/geometry.mjs:1-5]().

### Collision Detection and Spacing

Archify enforces strict spacing rules to ensure diagram legibility. The primary tool for intersection detection is `rectsOverlap`, which supports an optional `gap` parameter to define a clearance buffer around objects [renderers/shared/geometry.mjs:28-43]().

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `rectsOverlap` | Checks if two boxes collide or are within a clearance gap. | Applies `NUMERIC_CLEARANCE_PX` (`0.0001`) to handle floating-point precision edge cases [renderers/shared/geometry.mjs:26-43](). Non-finite coordinates return `false` to avoid cascading false positives [renderers/shared/geometry.mjs:28-36](). |
| `segmentIntersectsRect` | Detects if a connection line segment crosses a component box. | Checks both endpoints against the bounding box and tests intersections against all four edges [renderers/shared/geometry.mjs:45-60](). |
| `segmentRectClearance` | Measures the shortest distance between a path segment and a box. | Computes distance from segment endpoints to the rectangle and distances from rectangle corners to the segment [renderers/shared/geometry.mjs:62-79](). |
| `isFinitePoint` | Validates that computed coordinates are real numbers. | Acts as a backstop against `NaN`, `undefined`, or `Infinity` entering the SVG output [renderers/shared/geometry.mjs:14-18](). |

Sources: [renderers/shared/geometry.mjs:1-79]()

### Natural Language to Code Mapping: Geometry and Anchors

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Component Bounding Box'"]
        B["'Collision Clearance Buffer'"]
        C["'Line-Rect Intersection'"]
        D["'Finite Number Check'"]
    end

    subgraph "Code Entity Space (geometry.mjs)"
        A1["{x, y, width, height, cx, cy}"]
        B1["rectsOverlap(a, b, gap)"]
        C1["segmentIntersectsRect(segment, rect)"]
        D1["isFinitePoint(...coords)"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
```
Sources: [renderers/shared/geometry.mjs:1-43](), [renderers/shared/geometry.mjs:45-60]()

---

## Orthogonal Routing and Path Construction

Archify supports sharp polyline paths and rounded orthogonal paths for all connection types (edges, flows, and transitions).

### Path Generation Functions
*   **`polylinePath`**: Converts an array of `[x, y]` coordinate points into a standard SVG `M` (Move) and `L` (Line) command string [renderers/shared/geometry.mjs:300-302]().
*   **`roundedPath`**: Injects quadratic Bézier curves (`Q`) at corner points. It automatically clamps the radius to half the length of the shortest adjacent segment to prevent geometry distortion [renderers/shared/geometry.mjs:304-329]().

Sources: [renderers/shared/geometry.mjs:300-329]()

---

## Route Quality and Detour Analysis (`route-quality.mjs`)

The `route-quality.mjs` module inspects generated routes for unnecessary detours, meandering paths, and corridor violations. It evaluates path segments against baseline layout rhythms to ensure that orthogonal routes remain clean and readable.

### Key Quality Checks
*   **`cleanRouteDetourProblems`**: Scans multi-segment orthogonal routes to detect redundant jogs or looping waypoints.
*   **Corridor Analysis**: Works alongside geometry functions to verify that routes traverse designated vertical and horizontal corridors without skimming component borders.

Sources: [renderers/shared/route-quality.mjs:1-40](), [archify/renderers/architecture/render-architecture.mjs:16-16]()

---

## Text Fitting and Measurement (`text-fit.mjs`)

Since Archify runs in headless environments (such as Node.js) without DOM layout engines, it estimates string dimensions using `textUnits` (assigning 1 unit to standard ASCII characters and 2 units to CJK characters or emojis) [renderers/shared/utils.mjs:175-183](). 

The `text-fit.mjs` module provides single-line node text fitting to prevent text overflow [renderers/shared/text-fit.mjs:1-18]().

### Fitting Utilities
*   **`fittedNodeFontSize`**: Shrinks text toward a defined legible minimum at render time when a string exceeds the container width [renderers/shared/text-fit.mjs:32-37]().
*   **`minimumNodeTextWidth`**: Reports the exact width the text requires at its minimum font size, allowing validation gates to catch unresolvable overruns [renderers/shared/text-fit.mjs:39-44]().
*   **`nodeLabelLayout`**: Calculates vertical baselines and horizontal shifts when labels encounter corner sigils, brand marks, or source evidence badges [renderers/shared/text-fit.mjs:51-105]().

Sources: [renderers/shared/text-fit.mjs:1-105]()

### Natural Language to Code Mapping: Text Fitting

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'String Width Estimation'"]
        B["'Shrink-to-Fit Font Size'"]
        C["'Minimum Readable Width'"]
        D["'Icon and Badge Clearance'"]
    end

    subgraph "Code Entity Space (text-fit.mjs)"
        A1["textUnits(text)"]
        B1["fittedNodeFontSize(text, width, preferred, minimum)"]
        C1["minimumNodeTextWidth(text, minimum)"]
        D1["nodeLabelLayout({...})"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
```
Sources: [renderers/shared/text-fit.mjs:32-44](), [renderers/shared/text-fit.mjs:51-105]()

---

## Legend Resolution (`legend.mjs`)

The `legend.mjs` module manages dynamic legend compilation for renderers. It filters legend catalogs based on the semantic types actually present in the rendered diagram instance, calculating appropriate footprints and avoiding spatial collisions with nodes and routes.

### Key Functions
*   **`resolveLegend`**: Compares authored legend entries and available component types against the standard catalog to produce a minimal, accurate legend [archify/renderers/architecture/render-architecture.mjs:154-158]().
*   **`legendFootprint`**: Computes the bounding dimensions reserved for the legend block within the diagram canvas [archify/renderers/architecture/render-architecture.mjs:8-8]().

Sources: [archify/renderers/architecture/render-architecture.mjs:8-8](), [archify/renderers/architecture/render-architecture.mjs:154-158]()

---

## Serialization and Utilities (`utils.mjs`, `layout-report.mjs`)

The `utils.mjs` module aggregates string escaping helpers, i18n hooks, template application bindings, and SVG definition generators [renderers/shared/utils.mjs:1-150]().

### Definition Rendering and Sigils
*   **`renderDefinitions`**: Emits standard SVG `<defs>` including arrow markers (`#arrowhead`, `#arrowhead-emphasis`, `#arrowhead-security`, `#arrowhead-dashed`) and the grid pattern [renderers/shared/utils.mjs:14-33]().
*   **`renderSemanticSigil`**: Generates inline SVG corner icons mapped from semantic tones (e.g., `frontend`, `database`, `security`, `cloud`) [renderers/shared/utils.mjs:35-112]().

### Layout-Report Serializer (`layout-report.mjs`)
The `layout-report.mjs` utility exports the final computed geometry state of a diagram for inspection and verification via the CLI `--layout-json` flag [archify/renderers/architecture/render-architecture.mjs:52-52]().

```mermaid
sequenceDiagram
    participant R as "Renderer (e.g. render-architecture.mjs)"
    participant LR as "layout-report.mjs"
    participant CLI as "CLI / Validator"

    R->>LR: "componentBox(component)"
    LR-->>R: "Normalized Rect {id, x, y, width, height}"
    R->>LR: "connectionPath(conn, routed, labelAt)"
    LR-->>R: "Serialized Route Data"
    R->>CLI: "JSON Layout Snapshot"
```
Sources: [renderers/shared/utils.mjs:14-112](), [archify/renderers/architecture/render-architecture.mjs:52-52](), [archify/renderers/architecture/render-architecture.mjs:6-6]()

---

# Page: HTML Template and Theme Engine

# HTML Template and Theme Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/assets/template.html](archify/assets/template.html)
- [archify/examples/dataflow-product-analytics.html](archify/examples/dataflow-product-analytics.html)
- [archify/examples/web-app-rendered.html](archify/examples/web-app-rendered.html)
- [archify/references/brand-marks.md](archify/references/brand-marks.md)
- [archify/renderers/shared/brand-marks.mjs](archify/renderers/shared/brand-marks.mjs)
- [docs/gallery/artifacts/production-deployment.architecture.html](docs/gallery/artifacts/production-deployment.architecture.html)
- [docs/gallery/artifacts/web-app.architecture.html](docs/gallery/artifacts/web-app.architecture.html)
- [examples/dataflow-product-analytics.html](examples/dataflow-product-analytics.html)
- [examples/web-app-rendered.html](examples/web-app-rendered.html)
- [examples/web-app.html](examples/web-app.html)
- [test/brand-icon-contexts.test.mjs](test/brand-icon-contexts.test.mjs)

</details>



The Archify HTML Template and Theme Engine provides the structural and visual foundation for all generated diagrams. It is designed to produce standalone, interactive HTML files that require no external dependencies for core rendering, featuring a sophisticated CSS-variable-based theming system, embedded vector fonts, FOUC protection, and a robust client-side runtime for exports and interactions.

## The HTML Template (`template.html`)

Every diagram generated by Archify is built on top of `archify/assets/template.html` [archify/assets/template.html:1-8](). This file acts as a skeleton containing the CSS theme definitions, structural meta tags, the UI chrome, and a container slot for the rendered SVG diagram.

### Template Filling Process
Renderers and CLI builders inject diagram data into the template using structured string replacement:
1.  **Project Metadata**: The `[PROJECT NAME]` placeholder is replaced with the `meta.title` from the JSON IR, and the generator meta tag reflects the current version [archify/assets/template.html:6-8]().
2.  **Visual Presets**: The `[VISUAL PRESET]` placeholder in the `<html>` tag's `data-preset` attribute determines the initial aesthetic preset (e.g., `classic`, `blueprint`) [archify/assets/template.html:2]().
3.  **SVG Slot Injection**: The generated `<svg>` markup string is injected into the primary diagram container slot.
4.  **Legend and Cards**: Descriptive text, legends, and node lists are populated into grid slots.

### FOUC Guard Script
To prevent a "Flash of Unstyled Content" (specifically a dark flash for users preferring light mode), the template embeds an inline, blocking script in the `<head>` before any styles render [archify/assets/template.html:9-34]().

**Theme Resolution Priority:**
1.  **URL Parameter**: Explicit `?theme=light` or `?theme=dark` query string [archify/assets/template.html:16-17]().
2.  **Embed / Presentation Flags**: Detects `?embed=1` or `?present=1` to set `data-embed` or `data-present` attributes on the root element [archify/assets/template.html:18-23]().
3.  **LocalStorage**: Checks the `archify-theme` stored key [archify/assets/template.html:26]().
4.  **System Preference**: Falls back to `window.matchMedia('(prefers-color-scheme: light)')` [archify/assets/template.html:28-30]().
5.  **DOM Application**: Sets `document.documentElement.setAttribute('data-theme', theme)` [archify/assets/template.html:31]().

Sources:
- `archify/assets/template.html:1-34`()

---

## Embedded Fonts

Unlike web applications that rely on external font services, Archify embeds "JetBrains Mono" variable WOFF2 subsets directly into the HTML asset [archify/assets/template.html:35-48]().

### Implementation Details
*   **Self-Contained Subsets**: Unicode subsets for `latin`, `latin-ext`, `cyrillic`, `cyrillic-ext`, `greek`, and `vietnamese` are embedded directly inside `<style id="archify-fonts">` [archify/assets/template.html:35-48]().
*   **No Local Override**: The `@font-face` definitions omit the `local()` source descriptor, ensuring that an installed local copy of the font cannot override or distort the bundled rendering across exported PNG, JPEG, WebP, and SVG files [archify/assets/template.html:35-39]().
*   **Fallback Stack**: Uncovered characters (including CJK) gracefully fall back to the system monospace stack [archify/assets/template.html:40]().

Sources:
- `archify/assets/template.html:35-48`()

---

## CSS Variable Theme System

Archify uses a semantic color palette defined via CSS variables. This architecture enables instantaneous switching between Light and Dark modes by toggling the `data-theme` attribute on the root `<html>` element.

### Core Semantic Classes
Component types map to specific color variables, ensuring visual consistency across different diagram types.

| Class | Purpose | Stroke Variable | Fill Variable |
| :--- | :--- | :--- | :--- |
| `.c-frontend` | Client-side apps, UIs | `--frontend-stroke` | `--frontend-fill` |
| `.c-backend` | Servers, APIs, Logic | `--backend-stroke` | `--backend-fill` |
| `.c-database` | Persistence, Caches | `--database-stroke` | `--database-fill` |
| `.c-cloud` | Managed services, S3 | `--cloud-stroke` | `--cloud-fill` |
| `.c-security` | Auth, Firewalls, WAF | `--security-stroke` | `--security-fill` |
| `.c-messagebus` | Kafka, SQS, Pub/Sub | `--messagebus-stroke` | `--messagebus-fill` |
| `.c-external` | Third-party APIs | `--external-stroke` | `--external-fill` |

### Visual Presets
In addition to standard themes, Archify supports presets such as `signal-flow`, `blueprint`, and `editorial` via the `data-preset` attribute, which override core structural and edge variables for specialized presentation contexts [archify/assets/template.html:2]().

Theme Variable Resolution Flow:
```mermaid
graph TD
    subgraph "GlobalState"
        doc_root["document.documentElement"]
    end

    subgraph "CSSVariableDefinitions"
        DarkTheme[":root / [data-theme='dark']"]
        LightTheme["[data-theme='light']"]
        SignalFlowPreset["[data-preset='signal-flow']"]
    end

    subgraph "SVGElementSpace"
        FrontendRect["rect.c-frontend"]
        EmphasisPath["path.a-emphasis"]
        MutedText["text.t-muted"]
    end

    doc_root -- "attr: data-theme" --> DarkTheme
    doc_root -- "attr: data-theme" --> LightTheme
    doc_root -- "attr: data-preset" --> SignalFlowPreset
    
    DarkTheme -- "defines --frontend-stroke" --> FrontendRect
    LightTheme -- "defines --frontend-stroke" --> FrontendRect
    SignalFlowPreset -- "defines --frontend-stroke" --> FrontendRect
    
    DarkTheme -- "defines --arrow-emphasis" --> EmphasisPath
    DarkTheme -- "defines --text-muted" --> MutedText
```
Sources:
- `archify/assets/template.html:1-34`()
- `examples/web-app.html:1-35`()

---

## Client-Side Archify Runtime

Every generated HTML artifact embeds a global runtime object that manages user interactions, theme persistence, and export serialization.

### Key Runtime Responsibilities
1.  **Theme Toggling**: Updates the `data-theme` attribute on `document.documentElement` and persists the selection to `localStorage`.
2.  **Export Pipeline**: Orchestrates client-side canvas rasterization and SVG serialization.
3.  **Keyboard Shortcuts**: Listens for hotkeys (`T` for theme toggle, `E` for export menu, `S` for SVG save, `P` for PNG save).
4.  **Trace Animation**: Manages stroke-dasharray animations when `meta.animation='trace'` is specified.

Client-Side Runtime Entity Map:
```mermaid
graph LR
    subgraph "UserInterface"
        UI_Theme["ThemeToggleButton"]
        UI_Export["ExportMenuButton"]
        Kbd["KeyboardListener"]
    end

    subgraph "ArchifyRuntime"
        Init["FOUCGuardScript"]
        GlobalArchify["window.Archify"]
        ThemePersistence["ThemePersistenceLogic"]
        ExportPipeline["ExportPipeline"]
    end

    subgraph "DOMArtifacts"
        HTMLDoc["html[data-theme]"]
        SVGDiagram["svg#diagram"]
        LocalStorage["localStorage['archify-theme']"]
    end

    UI_Theme --> GlobalArchify
    Kbd --> GlobalArchify
    GlobalArchify --> ThemePersistence
    ThemePersistence --> HTMLDoc
    ThemePersistence --> LocalStorage
    UI_Export --> ExportPipeline
    ExportPipeline --> SVGDiagram
    Init --> HTMLDoc
```

Sources:
- `archify/assets/template.html:9-34`()

---

## SVG Slot Injection and Masking Patterns

The rendered SVG is inserted directly into the DOM as a live fragment participating in the page's CSS variable environment.

### The Two-Rect Pattern
To prevent connector lines and arrows from overlapping text or component bodies illegibly, Archify employs a masking strategy:
1.  **Mask Rectangle**: A background rectangle filled with `--mask` color clears the underlying routing space.
2.  **Component Rectangle**: The themed component shape (e.g., `.c-backend`) is drawn directly over the mask with a semi-transparent or solid thematic fill.

Sources:
- `archify/assets/template.html:1-144`()

---

# Page: Architecture Delta

# Architecture Delta

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/delta/architecture-delta.mjs](archify/delta/architecture-delta.mjs)
- [docs/assets/archify-live-proof.gif](docs/assets/archify-live-proof.gif)
- [docs/assets/archify-live-proof.json](docs/assets/archify-live-proof.json)
- [examples/checkout-platform-delta.html](examples/checkout-platform-delta.html)
- [examples/checkout-platform-delta.receipt.json](examples/checkout-platform-delta.receipt.json)
- [test/architecture-compare-recovery.test.mjs](test/architecture-compare-recovery.test.mjs)

</details>



The Architecture Delta engine, implemented in `archify/delta/architecture-delta.mjs` [archify/delta/architecture-delta.mjs:1-1313](), provides a specialized comparison facility for Architecture diagrams. Unlike generic JSON diff tools, it performs semantic analysis of two JSON IR snapshots to classify changes into meaningful categories: **Semantic**, **Topology**, **Geometry**, **Scope**, and **Provenance** [archify/delta/architecture-delta.mjs:158-185]().

The engine powers the CLI `compare` command and generates a structured machine receipt alongside a "three-view" HTML artifact (Before / Delta / After) equipped with an **Exact-ID Review Navigator** [examples/checkout-platform-delta.receipt.json:1-231]().

Sources: [archify/delta/architecture-delta.mjs:1-1313](), [examples/checkout-platform-delta.receipt.json:1-231]()

## Comparison Logic and Data Flow

The comparison process follows a strict pipeline managed by `architecture-delta.mjs` [archify/delta/architecture-delta.mjs:1-1313](): validation, canonicalization, identity-based pairing, and classification.

### 1. Canonicalization
Before comparison, both snapshots pass through `canonicalArchitecture()` [archify/delta/architecture-delta.mjs:85-99]() to ensure that non-semantic variations (such as object key ordering, formatting, or array order in `components`) do not trigger false positives. The function normalizes repository locations (`normalizeRepository()`) [archify/delta/architecture-delta.mjs:36-46](), sorts component sources (`sortedObjects()`) [archify/delta/architecture-delta.mjs:74-79](), and sorts boundary `wraps` arrays (`sorted()`) [archify/delta/architecture-delta.mjs:81-83]().

### 2. Identity Pairing
Entities are paired across snapshots using deterministic stable IDs:
*   **Components**: Paired via `stableIndex()` using the authored `id` field [archify/delta/architecture-delta.mjs:118-143]().
*   **Connections**: Paired by the authored `id` field. The comparator fails closed with `delta/stable-id-required` if connection IDs are missing to prevent ambiguous matching [archify/delta/architecture-delta.mjs:118-133]().
*   **Boundaries**: Paired by `boundaryIndex()` using a derived key consisting of `kind` + `label` (e.g., `region:Production region`) [archify/delta/architecture-delta.mjs:145-163]().

### 3. Change Classification
Changes are categorized based on which fields were modified, mapped via groupings like `COMPONENT_FIELDS` [archify/delta/architecture-delta.mjs:183-185]():

| Classification | Diagram Entity | Triggering Fields | Resulting Status |
| :--- | :--- | :--- | :--- |
| **Semantic** | Component | `type`, `label`, `sublabel`, `tag`, `brand`, `icon` | `changed` |
| **Topology** | Connection | `from`, `to` | `changed` |
| **Geometry** | Component | `pos`, `size`, `row`, `col` | `moved` |
| **Scope** | Boundary | `wraps` | `changed` |
| **Evidence** | Component | `sources` | `evidence-changed` |

Sources: [archify/delta/architecture-delta.mjs:36-185]()

### Diagram: Architecture Comparison Pipeline
```mermaid
graph TD
    subgraph "InputSpace"
        BASE["BaseSnapshotJson"]
        HEAD["HeadSnapshotJson"]
    end

    subgraph "CodeEntitySpace"
        V1["requireComparableShape()"] --> C1["canonicalArchitecture()"]
        C1 --> I1["stableIndex() / boundaryIndex()"]
        I1 --> DIFF["fieldChanges()"]
        DIFF --> CLASS["ArchitectureDeltaError / Receipt"]
    end

    BASE --> V1
    HEAD --> V1

    CLASS --> RECEIPT["MachineReceiptJson"]
    CLASS --> HTML["DeltaProofHtml"]

    subgraph "OutputSpace"
        RECEIPT
        HTML
    end
```
Sources: [archify/delta/architecture-delta.mjs:36-185]()

## CLI Command: `compare` and Atomic Recovery

The `compare` command executes architectural diffing and produces synchronized HTML proof artifacts alongside machine receipts (`.receipt.json`) [examples/checkout-platform-delta.receipt.json:1-4](). 

### Execution and Atomicity
When writing output pairs, Archify guards against partial failures by staging writes in temporary directories (`.archify-compare-*`) and utilizing transactional backups (`.previous-output`) [test/architecture-compare-recovery.test.mjs:69-76](). If an error occurs during receipt commit or HTML replacement, the recovery mechanism restores previous targets and reports explicit diagnostics [test/architecture-compare-recovery.test.mjs:19-25]().

Sources: [examples/checkout-platform-delta.receipt.json:1-4](), [test/architecture-compare-recovery.test.mjs:1-80]()

## The Delta Proof Artifact and Review Navigator

The generated HTML proof artifact (e.g., `checkout-platform-delta.html`) embeds state management for three distinct views [examples/checkout-platform-delta.html:1-3]():
1.  **Before**: Baseline architecture snapshot.
2.  **Delta**: Merged visualization highlighting added, removed, moved, and changed components/connections.
3.  **After**: Final candidate architecture snapshot.

### Exact-ID Review Navigator
The Delta view features a review toolbar driven by the embedded machine receipt (`examples/checkout-platform-delta.receipt.json`). It uses stable identifiers like `data-node-id` and `data-edge-id` to traverse changes sequentially [examples/checkout-platform-delta.receipt.json:45-89]().

### Diagram: Review Navigator Flow
```mermaid
sequenceDiagram
    participant User as "User"
    participant Nav as "ReviewNavigator"
    participant DOM as "ArtifactDom"
    participant Receipt as "MachineReceipt"

    User->>Nav: "ClickNextChange"
    Nav->>Receipt: "LookupChangeRow"
    Receipt-->>Nav: "ReturnEntityId"
    Nav->>DOM: "querySelector([data-node-id])"
    DOM-->>Nav: "SvgElement"
    Nav->>DOM: "ApplyFocusStyles"
    Nav->>User: "HighlightAndShowDetails"
```
Sources: [examples/checkout-platform-delta.receipt.json:45-89](), [examples/checkout-platform-delta.html:1-100]()

## Error Handling and Constraints

The delta engine fails closed under invalid conditions to prevent misleading architectural analysis:
*   **Schema Mismatch**: Throws `delta/schema-version-mismatch` if inputs do not use `schema_version: 1` [archify/delta/architecture-delta.mjs:110-112]().
*   **Type Mismatch**: Throws `delta/type-mismatch` if inputs are not `diagram_type: architecture` [archify/delta/architecture-delta.mjs:113-116]().
*   **Missing Stable IDs**: Throws `delta/stable-id-required` if components or connections lack required identifiers [archify/delta/architecture-delta.mjs:118-133]().
*   **Ambiguous Boundaries**: Throws `delta/boundary-key-ambiguous` if boundary kind + label keys are duplicated within a single snapshot [archify/delta/architecture-delta.mjs:147-163]().

Sources: [archify/delta/architecture-delta.mjs:110-163]()

---

# Page: Engineering Profiles and Repository Evidence

# Engineering Profiles and Repository Evidence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/renderers/shared/cli.mjs](archify/renderers/shared/cli.mjs)
- [archify/renderers/shared/repository-evidence.mjs](archify/renderers/shared/repository-evidence.mjs)
- [archify/renderers/shared/repository-location.mjs](archify/renderers/shared/repository-location.mjs)
- [test/repository-evidence-partial-clone.test.mjs](test/repository-evidence-partial-clone.test.mjs)
- [test/repository-evidence-types-browser.test.mjs](test/repository-evidence-types-browser.test.mjs)
- [test/repository-evidence.test.mjs](test/repository-evidence.test.mjs)
- [test/tree-branches-browser.test.mjs](test/tree-branches-browser.test.mjs)
- [test/viewer-camera-browser.test.mjs](test/viewer-camera-browser.test.mjs)
- [viewer/viewer-camera.js](viewer/viewer-camera.js)
- [viewer/viewer-chrome-layout.js](viewer/viewer-chrome-layout.js)

</details>



Archify provides two specialized, opt-in validation systems for Architecture diagrams that go beyond basic schema compliance. The **Deployment-Ownership Engineering Profile** enforces organizational and architectural rules for production-ready diagrams, while the **Repository Evidence** system creates a verifiable link between diagram components and the underlying source code via commit-pinned beacons.

## 1. Deployment-Ownership Engineering Profile

The `deployment-ownership` profile is an opt-in validation overlay for `architecture` diagrams. It is designed for high-stakes environments where diagrams serve as authoritative documentation for security and infrastructure reviews.

### 1.1 Implementation and Lifecycle
The profile is activated by setting `meta.engineering_profile` to `"deployment-ownership"` in the JSON IR. The validation logic is integrated into the shared CLI pipeline via `validateEngineeringProfile` [archify/renderers/shared/cli.mjs:8](), which is called during the `loadDiagram` phase for all typed renderers [archify/renderers/shared/cli.mjs:84]().

| Rule Category | Requirement | Implementation Detail |
| :--- | :--- | :--- |
| **Ownership** | Every non-external component must have an owner tag. | Verified via `components[].tag` presence |
| **Locality** | Workloads must be contained within defined region boundaries. | `boundaries` where `kind: "region"` |
| **Isolation** | Databases must be scoped within private boundaries. | Verified using `components[].type: "database"` |
| **Network Truth** | Connections crossing region boundaries require explicit labels. | Enforced for `connections[]` between disparate `wraps` sets |

### 1.2 Profile Validation Sequence
The following diagram illustrates how the profile validation intercepts the standard rendering pipeline during a `deliver` or `render` command.

**Engineering Profile Validation Flow**
```mermaid
sequenceDiagram
    participant CLI as "bin/archify.mjs"
    participant SV as "validateSchema"
    participant EPV as "validateEngineeringProfile"
    participant R as "render-architecture.mjs"
    
    CLI->>SV: validateSchema(diagramType, diagram) [archify/renderers/shared/cli.mjs:81]()
    SV-->>CLI: Schema OK
    Note over CLI: Detect meta.engineering_profile: "deployment-ownership"
    CLI->>EPV: validateEngineeringProfile(diagramType, diagram) [archify/renderers/shared/cli.mjs:84]()
    alt Validation Passed
        EPV-->>CLI: Return (void)
        CLI->>R: Render to HTML
    else Validation Failed
        EPV-->>CLI: throwDiagnosticProblems()
        CLI->>CLI: Exit 1 with Repair Receipt
    end
```
Sources: [archify/renderers/shared/cli.mjs:81-84]()

---

## 2. Repository Evidence System

The Repository Evidence system allows authors to pin diagram components to specific source code locations. This system ensures that the "Source of Truth" in the diagram is backed by a verifiable Git commit.

### 2.1 Configuration and Schema
Evidence is defined in two parts within the JSON IR:
1.  **Global Metadata**: `meta.repository` defines the `url` (canonical GitHub HTTPS) and a 40-character `revision` (Git SHA-1).
2.  **Component Beacons**: Components include a `sources` array specifying a `path`, `line` range, and an optional `label`. The specific collection name for nodes varies by diagram type, as defined in `EVIDENCE_NODE_COLLECTIONS` [archify/renderers/shared/repository-evidence.mjs:129-140]().

### 2.2 Verification Logic (`verifyRepositoryEvidence`)
Verification is performed by `verifyRepositoryEvidence` [archify/renderers/shared/repository-evidence.mjs:154-393](). It requires the `--repo-root` CLI flag to point to a local clone of the repository [archify/renderers/shared/cli.mjs:85]().

*   **Origin Match**: The local Git remote `origin` must match the `meta.repository.url` [archify/renderers/shared/repository-evidence.mjs:170-176]().
*   **Commit Presence**: The `revision` SHA must exist in the local repository [archify/renderers/shared/repository-evidence.mjs:180-184]().
*   **Blob Verification**: Files in `sources[].path` must exist at the specified revision [archify/renderers/shared/repository-evidence.mjs:200-204]().
*   **Line Integrity**: Line numbers are verified against the actual blob content to prevent stale references [archify/renderers/shared/repository-evidence.mjs:218-228]().
*   **Partial Clones**: The system is designed to work with partial Git clones, ensuring that verification remains local and does not trigger remote fetches unless explicitly configured by the user [test/repository-evidence-partial-clone.test.mjs:13-96]().

### 2.3 Evidence Data Mapping
This diagram shows how Natural Language source references in the IR are transformed into verified Code Entities.

**Source-to-Evidence Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (JSON IR)"
        A["meta.repository.url"]
        B["node.sources[].path"]
        C["node.sources[].line"]
        D["node.sources[].end_line"]
        E["meta.repository.revision"]
    end

    subgraph "Code Entity Space (Git/FS)"
        F["gitValue(repoRoot, ['remote', 'get-url', 'origin'])"]
        G["gitValue(repoRoot, ['rev-parse', '--verify', revision])"]
        H["prefetchBlobs(repoRoot, objectNeedsContent)"]
        I["readBatchObjects(repoRoot, objects, includeContent)"]
        J["sourceLineCount(content)"]
        K["--repo-root <repoRoot>"]
    end

    A -- "Matches" --> F
    E -- "Verifies" --> G
    B,C,D,E -- "Prefetches/Reads" --> H
    H -- "Uses" --> I
    I -- "Content for" --> J
    K -- "Context for" --> F,G,H,I
```
Sources: [archify/renderers/shared/repository-evidence.mjs:170-176](), [archify/renderers/shared/repository-evidence.mjs:180-184](), [archify/renderers/shared/repository-evidence.mjs:38-52](), [archify/renderers/shared/repository-evidence.mjs:54-87](), [archify/renderers/shared/repository-evidence.mjs:119-123]()

---

## 3. Artifact Integration

When Repository Evidence is verified, the resulting HTML artifact is enriched with a non-mutable verification payload.

### 3.1 Verification Payload
The verified data is injected into a `<script id="archify-source-evidence-data" type="application/json">` block. This payload includes:
*   `verified: true` status.
*   `shortRevision` (first 7 characters of the SHA).
*   `href` links formatted as repository source URLs (e.g., `.../blob/<sha>/<path>#L<line>-L<end_line>`) [archify/renderers/shared/repository-location.mjs:57-66](). The specific URL format adapts to the detected Git provider (GitHub, GitLab, Gitee) [archify/renderers/shared/repository-location.mjs:5-5]().

### 3.2 UI Beacons
The client-side runtime uses `Archify.sourceEvidence.node()` to retrieve source information for nodes [test/repository-evidence-types-browser.test.mjs:84]().
*   **No Node Badges**: Unlike previous implementations, verified sources do not add visual badges to nodes in the diagram itself [test/repository-evidence-types-browser.test.mjs:78]().
*   **Semantic Passport Integration**: The Semantic Passport (`#focus-evidence`) displays direct links to the code [test/repository-evidence-types-browser.test.mjs:102]().
*   **Node Finder Integration**: Verified source paths are searchable via the Node Finder (`#node-finder-input`) [test/repository-evidence-types-browser.test.mjs:104-105]().
*   **Accessibility**: The `aria-label` attributes of nodes are updated to reflect the presence of source evidence, ensuring accessibility [test/repository-evidence-types-browser.test.mjs:82-83]().

### 3.3 Export Cleanliness
To ensure that exported SVGs remain portable and do not leak internal repository paths, the export pipeline strips all `source-evidence` attributes and data-tags before generating the standalone vector file. This is verified in browser tests that check for the absence of `data-source-evidence-beacon` elements [test/tree-branches-browser.test.mjs:79]().

Sources: [archify/renderers/shared/repository-location.mjs:5-66](), [test/repository-evidence-types-browser.test.mjs:78-105](), [test/tree-branches-browser.test.mjs:79]()

---

# Page: Diagnostics and Delivery Contract

# Diagnostics and Delivery Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/bin/delivery-update.mjs](archify/bin/delivery-update.mjs)
- [archify/bin/recover-output.mjs](archify/bin/recover-output.mjs)
- [archify/references/update-awareness.md](archify/references/update-awareness.md)
- [archify/renderers/shared/atomic-output.mjs](archify/renderers/shared/atomic-output.mjs)
- [archify/renderers/shared/diagnostics.mjs](archify/renderers/shared/diagnostics.mjs)
- [archify/renderers/shared/path-semantics.mjs](archify/renderers/shared/path-semantics.mjs)
- [archify/scripts/check-update.mjs](archify/scripts/check-update.mjs)
- [archify/scripts/delivery-update-child.mjs](archify/scripts/delivery-update-child.mjs)
- [test/authoring-safety-contract.test.mjs](test/authoring-safety-contract.test.mjs)
- [test/delivery-contract.test.mjs](test/delivery-contract.test.mjs)
- [test/delivery-update.test.mjs](test/delivery-update.test.mjs)
- [test/finalize.test.mjs](test/finalize.test.mjs)
- [test/fixtures/lifecycle-crowded-wide.json](test/fixtures/lifecycle-crowded-wide.json)
- [test/workflow-shared-trunks.test.mjs](test/workflow-shared-trunks.test.mjs)

</details>



This page details Archify's structured diagnostics system, the delivery contract for verified artifacts, the last-good preview server, and the visual-check evidence capture mechanism. The diagnostics system provides detailed error reporting with codes, evidence, and supported fixes, crucial for both automated and human-driven repair processes. The delivery contract outlines the rigorous steps for ensuring artifact integrity and correctness, including atomic delivery and post-delivery visual verification.

## Structured Diagnostics System

Archify employs a structured diagnostics system to provide actionable feedback on issues encountered during rendering and validation. This system is designed to be machine-readable, facilitating automated repair and integration with agent skills.

A diagnostic object [archify/renderers/shared/diagnostics.mjs:15-29]() contains the following key fields:
*   `code`: A machine-readable string identifying the type of issue (e.g., `layout/constraint`, `input/json-parse`).
*   `severity`: Indicates whether the diagnostic is an `error` or `warning`.
*   `message`: A human-readable description of the problem.
*   `subject`: An object providing context about the entity causing the problem (e.g., `transition` ID, `input` file path).
*   `evidence`: An object containing additional details or measurements related to the diagnostic (e.g., `clearance`, `reason`, `systemCode`).
*   `supportedFixes`: An array of suggested actions to resolve the issue.

Diagnostics are recorded using the `recordDiagnostic()` function [archify/renderers/shared/diagnostics.mjs:32-38](). To prevent redundant messages, `recordedKeys` [archify/renderers/shared/diagnostics.mjs:6]() ensures each unique message is recorded only once. Diagnostics can be temporarily suppressed using `withDiagnosticRecordingSuppressed()` [archify/renderers/shared/diagnostics.mjs:40-46]().

When a critical error occurs, `throwDiagnosticError()` [archify/renderers/shared/diagnostics.mjs:71-75]() or `throwDiagnosticProblems()` [archify/renderers/shared/diagnostics.mjs:77-104]() can be used to halt execution and attach the collected diagnostics to the thrown error.

### Renderer Diagnostic Boundary

The `installRendererDiagnosticBoundary()` function [archify/renderers/shared/diagnostics.mjs:159-172]() establishes a robust error handling mechanism for renderer processes. When `ARCHIFY_DIAGNOSTIC_FORMAT` is set to `json`, this boundary intercepts uncaught exceptions and serializes the collected diagnostics into a JSON payload, which is then written to `stderr`.

This mechanism ensures that even in the event of a renderer crash, structured diagnostic information is reliably delivered to the parent process. It handles cases where the diagnostic payload exceeds the OS pipe buffer size by performing partial writes and waiting for the reader if the pipe becomes full [archify/renderers/shared/diagnostics.mjs:149-157](). This prevents truncation of diagnostic messages, which could lead to `JSON.parse` failures in the consuming CLI.

**Diagram: Renderer Diagnostic Flow**
```mermaid
graph TD
    A["Renderer Process"] -->|Uncaught Exception| B{"installRendererDiagnosticBoundary()"};
    B --> C{"DIAGNOSTIC_MODE == 'json'?"};
    C -- "No" --> D["Default Error Handling"];
    C -- "Yes" --> E["Collect recorded diagnostics"];
    E --> F["rendererFailure(error)"];
    F --> G{"Serialize JSON Payload"};
    G --> H["Write to process.stderr.fd"];
    H -- "Pipe Full" --> I["waitForReader()"];
    I --> H;
    H -- "Drained" --> J["process.exit(1)"];
    J --> K["Parent CLI Process"];
    K --> L["Parse JSON from stderr"];
    L --> M["Process Diagnostics"];
```
Sources:
* [archify/renderers/shared/diagnostics.mjs:15-29]()
* [archify/renderers/shared/diagnostics.mjs:6]()
* [archify/renderers/shared/diagnostics.mjs:32-38]()
* [archify/renderers/shared/diagnostics.mjs:40-46]()
* [archify/renderers/shared/diagnostics.mjs:71-75]()
* [archify/renderers/shared/diagnostics.mjs:77-104]()
* [archify/renderers/shared/diagnostics.mjs:159-172]()
* [archify/renderers/shared/diagnostics.mjs:149-157]()

## Delivery Contract

The delivery contract defines the strict requirements for producing and verifying Archify artifacts. It emphasizes atomic, verified delivery and clear separation of concerns for different types of claims (deterministic, automated browser evidence, perceptual review).

### Atomic Verified Delivery

The `deliver` command [archify/references/delivery-contract.md:13-20]() is central to the delivery contract. It ensures that an artifact is only replaced after a candidate has been thoroughly validated.

The process involves:
1.  Reading the specification once.
2.  Writing the exact bytes to a private candidate snapshot.
3.  Rendering that snapshot.
4.  Running the complete artifact checker.
5.  Only replacing the target artifact if all checks pass.

A JSON receipt is generated, including SHA-256 hashes and byte counts for both the `specification` and `artifact`. Any failure during rendering, checking, receipt generation, or commit results in a non-zero exit code, removal of private state, preservation of the previous trusted artifact, and no invocation of an opener.

The `atomic-output.mjs` module [archify/renderers/shared/atomic-output.mjs:1-1982]() provides the core functionality for atomic file operations, ensuring data integrity and recovery. Key functions include `captureRegularFileHandle()` [archify/renderers/shared/atomic-output.mjs:34-91]() for inspecting file identity and link counts, `removeEmptyDirectoryWithRetry()` [archify/renderers/shared/atomic-output.mjs:102-124]() for robust cleanup, and `descriptorDigest()` [archify/renderers/shared/atomic-output.mjs:152-188]() for content hashing.

**Diagram: Atomic Delivery Process**
```mermaid
graph TD
    A["Candidate JSON Specification"] --> B{"node bin/archify.mjs deliver"};
    B --> C["Read Specification"];
    C --> D["Write Private Snapshot (atomic-output.mjs)"];
    D --> E["Render Snapshot"];
    E --> F["Run Artifact Checker"];
    F -- "All Checks Pass" --> G["Replace Target Artifact (atomic-output.mjs)"];
    F -- "Checks Fail" --> H["Preserve Previous Artifact"];
    G --> I["Generate JSON Receipt"];
    H --> J["Exit Non-Zero"];
    I --> K["Delivery Complete"];
    J --> K;
```
Sources:
* [archify/references/delivery-contract.md:13-20]()
* [archify/renderers/shared/atomic-output.mjs:1-1982]()
* [archify/renderers/shared/atomic-output.mjs:34-91]()
* [archify/renderers/shared/atomic-output.mjs:102-124]()
* [archify/renderers/shared/atomic-output.mjs:152-188]()

### Delivery Locks and Pending Journal

Archify employs a sophisticated locking mechanism to ensure the integrity of delivery operations, especially when multiple processes might attempt to write to the same output directory.

*   **Directory-wide Lock**: A directory-wide `.archify-delivery-lock.json` [archify/test/delivery-contract.test.mjs:21-30]() is used to serialize deliveries to the same physical output directory. This means even deliveries to different artifact names within the same directory will run serially.
*   **Legacy Fences**: The system also handles legacy `<output-stem>.delivery-lock.json` fences, which act as a fail-closed recovery barrier. These temporary fences are created during a delivery operation and removed upon successful release.
*   **Pending Journal**: A pre-namespace raw pending journal provides an independent fail-closed barrier. An encoded pending journal also exists, ensuring that even if a process crashes, there's a record of the pending operation.

The `path-semantics.mjs` module [archify/renderers/shared/path-semantics.mjs:1-1017]() provides utilities for handling file paths, including `isSameFile()` [archify/scripts/check-update.mjs:171-177]() for comparing file identities, which is crucial for lock management.

### Atomic Output Recovery

In cases of unexpected termination during an atomic output operation, Archify provides a recovery mechanism. The `recoverRetiredPublication()` function [archify/renderers/shared/atomic-output.mjs:190-1982]() is designed to restore the state of a publication.

The `bin/recover-output.mjs` script [archify/bin/recover-output.mjs:1-41]() allows manual recovery of retired publications. It takes a private recovery directory as an argument and attempts to restore the files. The script can output the recovery result in JSON format for programmatic consumption.

**Diagram: Atomic Output Recovery Flow**
```mermaid
graph TD
    A["Failed Atomic Output Operation"] --> B["Leaves Recovery Directory"];
    B --> C{"bin/recover-output.mjs <recovery-directory>"};
    C --> D{"recoverRetiredPublication()"};
    D -- "Status: 'recovered'" --> E["Original Target Restored"];
    D -- "Status: 'absent'" --> F["No Publication to Recover"];
    D -- "Status: 'preserved'" --> G["Target Preserved (Manual Inspection Needed)"];
    D -- "Status: 'failed'" --> H["Recovery Failed"];
    E --> I["Exit Code 0"];
    F --> I;
    G --> J["Exit Code 2"];
    H --> K["Exit Code 1"];
```
Sources:
* [archify/test/delivery-contract.test.mjs:21-30]()
* [archify/renderers/shared/path-semantics.mjs:1-1017]()
* [archify/scripts/check-update.mjs:171-177]()
* [archify/renderers/shared/atomic-output.mjs:190-1982]()
* [archify/bin/recover-output.mjs:1-41]()

### Delivery Claims

The delivery interface exposes three distinct claims [archify/references/delivery-contract.md:27-33]():
1.  `deliver` proves deterministic artifact checks and byte identity.
2.  `visual-check` collects automated browser evidence from the exact artifact.
3.  Perceptual visual review records a human or image-capable reviewer's judgment.

It is crucial to understand that passing one claim does not imply the others. For example, a deterministic receipt does not include visual review or automated browser evidence.

### Recovering a Failed Comparison

The `compare` command commits an HTML artifact and its JSON receipt as a pair. If this commit fails, it attempts to restore the previous files. In cases where a previous file cannot be restored, `compare` exits non-zero with `delta/commit-rollback-failed` [archify/references/delivery-contract.md:40-41]() and retains a recovery directory. This directory, identified by `diagnostics[].evidence.recoveryDirectory`, contains `{ backup, target }` paths for files whose restoration failed, allowing for manual recovery.

Sources:
* [archify/references/delivery-contract.md:27-33]()
* [archify/references/delivery-contract.md:40-41]()

## Update-Awareness Checks

Archify includes a mechanism to check for available updates and notify users, ensuring they are aware of new features, bug fixes, or security patches. This system is designed to be non-intrusive and provides options for users to manage notifications.

The `check-update.mjs` script [archify/scripts/check-update.mjs:1-1714]() is responsible for performing update checks. It interacts with a remote manifest URL to determine if a newer version is available.

Key aspects of the update-awareness system:
*   **Asynchronous Check**: The update check runs in a separate child process (`delivery-update-child.mjs` [archify/scripts/delivery-update-child.mjs:1-26]()) to avoid blocking the main renderer process.
*   **Deadline-Driven**: The child process has a strict deadline [archify/scripts/delivery-update-child.mjs:7-11]() to prevent it from consuming excessive resources or delaying the main application.
*   **Caching**: Update check results are cached to reduce network requests and improve responsiveness.
*   **Failure Backoff**: If an update check fails (e.g., due to network issues), subsequent checks are delayed to prevent repeated failures [archify/scripts/check-update.mjs:31-32]().
*   **User Preferences**: Users can snooze or ignore update reminders using `check-update.mjs --snooze` or `--ignore` [archify/references/update-awareness.md:10-11]().
*   **No Automatic Installation**: The system only provides notifications; it never automatically downloads, installs, or executes updates [archify/references/update-awareness.md:12]().
*   **Structured Output**: The `startDeliveryUpdateCheck()` function [archify/bin/delivery-update.mjs:48-91]() normalizes the update check result into a structured object, including `status`, `installedVersion`, `availableVersion`, `releaseNotes`, and `noticeText`.

**Diagram: Update Check Flow**
```mermaid
graph TD
    A["Main CLI Process"] --> B{"startDeliveryUpdateCheck()"};
    B --> C["Spawn delivery-update-child.mjs"];
    C --> D["delivery-update-child.mjs"];
    D --> E{"checkForUpdate()"};
    E --> F{"Read Local Release Info"};
    F --> G{"Check Cache"};
    G -- "Cache Valid" --> H["Return Cached Result"];
    G -- "Cache Invalid/Expired" --> I{"Fetch Remote Manifest"};
    I -- "Success" --> J{"Validate Manifest"};
    J --> K["Update Cache"];
    K --> L["Return Update Available/Current"];
    I -- "Failure (e.g., Timeout)" --> M["Record Failure & Backoff"];
    M --> N["Return Silent/Unavailable"];
    H --> O["Child Process Exits"];
    L --> O;
    N --> O;
    O --> P["Main CLI Process Receives Result"];
    P --> Q["Display Notice (if required)"];
```
Sources:
* [archify/scripts/check-update.mjs:1-1714]()
* [archify/scripts/delivery-update-child.mjs:1-26]()
* [archify/scripts/delivery-update-child.mjs:7-11]()
* [archify/scripts/check-update.mjs:31-32]()
* [archify/references/update-awareness.md:10-11]()
* [archify/references/update-awareness.md:12]()
* [archify/bin/delivery-update.mjs:48-91]()
* [test/delivery-update.test.mjs:73-85]()
* [test/delivery-update.test.mjs:87-115]()
* [test/delivery-update.test.mjs:117-149]()

## Last-Good Preview Server

The `preview` command [archify/references/delivery-contract.md:90-95]() provides a live preview server for active desktop authoring loops. It watches a specified input JSON file, binds each stable digest to a private snapshot, and only advances the displayed artifact after the existing verified delivery pipeline passes.

Key characteristics of the preview server:
*   **Input Watching**: Monitors changes to the input JSON file.
*   **Stable Digest**: Only processes stable digests, preventing updates from half-written or invalid inputs.
*   **Last-Good Guarantee**: If the input becomes invalid, half-written, deleted, or superseded, the previous verified revision remains on screen and on disk [archify/bin/preview.mjs:92-93]().
*   **No Rebuild/Reload for Identical Bytes**: Identical input bytes do not trigger a rebuild or reload.
*   **Zero-Dependency Runtime**: The preview runtime ships within the Skill ZIP and functions without `node_modules` [archify/references/delivery-contract.md:99]().
*   **No Default Start**: Not started by default; intended for interactive use.
*   **No CI/Agent Use**: Not suitable for CI, unattended agents, remote sharing, or mobile use.
*   **No Artifact Contamination**: Server state, port, source path, diagnostics, error text, and reload tokens must never enter the generated artifact or any export [archify/references/delivery-contract.md:101-102]().

The preview server's HTML page [archify/bin/preview.mjs:47-135]() includes a status indicator and a diagnostic panel. It uses an `iframe` to display the verified artifact. If a candidate fails validation, the diagnostic panel shows the failure details, and the `iframe` continues to display the last good artifact.

**Diagram: Preview Server Data Flow**
```mermaid
graph TD
    A["Input JSON File"] --> B{"fs.watch()"};
    B --> C["sourceDigest(inputPath)"];
    C -- "New Digest" --> D{"startPreview()"};
    D --> E["CLI archify.mjs deliver"];
    E -- "Success" --> F["Update Private Snapshot"];
    F --> G["Serve /artifact.html"];
    G --> H["Browser iframe"];
    D -- "Failure" --> I["Display Diagnostic"];
    I --> H;
    H --> J["EventSource /events"];
    J --> K["render(state) in Browser"];
```
Sources:
* [archify/references/delivery-contract.md:90-95]()
* [archify/bin/preview.mjs:92-93]()
* [archify/references/delivery-contract.md:99]()
* [archify/references/delivery-contract.md:101-102]()
* [archify/bin/preview.mjs:47-135]()

## Visual-Check Evidence Capture

The `visual-check` command [archify/references/delivery-contract.md:59-60]() is used to collect automated browser evidence from a delivered HTML artifact without rerendering or modifying it. This command is run *after* `deliver` has successfully completed.

The `visual-check` process:
1.  **Zero-Dependency**: Uses Chrome/Chromium through the DevTools pipe.
2.  **Viewport Measurements**: Measures light-theme containment at specific viewports: 1440×900, 1600×1000, 1920×1080, and 2048×1320 [archify/bin/visual-check.mjs:12-17]().
3.  **Screenshot Capture**: Captures light/dark screenshots at 1440×900 and 2048×1320 [archify/bin/visual-check.mjs:20-22]().
4.  **Sidecar Files**: Writes four PNG sidecars, one relative-path HTML contact sheet, and one JSON receipt alongside the artifact [archify/references/delivery-contract.md:65-67]().
5.  **Receipt Details**: The JSON receipt binds the source artifact SHA-256 and byte count, identifies `evidenceKind: "automated-browser"`, records READ plus Still runtime state, and always reports `visualReview: "pending"` [archify/references/delivery-contract.md:67-69](). Automated browser evidence cannot claim perceptual review.

The outcome of `visual-check` is recorded in the handoff as `browser_evidence` [archify/references/delivery-contract.md:71-77](), which can be `passed`, `failed`, or `skipped`.

**Diagram: Visual Check Process**
```mermaid
graph TD
    A["Delivered HTML Artifact"] --> B{"node bin/archify.mjs visual-check"};
    B --> C["Find Chrome/Chromium Executable"];
    C --> D["Launch Chrome with DevTools Pipe"];
    D --> E["Navigate to Artifact URL"];
    E --> F["Measure Containment at Viewports"];
    F --> G["Capture Screenshots (Light/Dark, specific viewports)"];
    G --> H["Write PNG Sidecars"];
    H --> I["Write HTML Contact Sheet"];
    I --> J["Write JSON Receipt"];
    J --> K["Exit Code (0:pass, 1:fail, 2:skipped)"];
```
Sources:
* [archify/references/delivery-contract.md:59-60]()
* [archify/bin/visual-check.mjs:12-17]()
* [archify/bin/visual-check.mjs:20-22]()
* [archify/references/delivery-contract.md:65-67]()
* [archify/references/delivery-contract.md:67-69]()
* [archify/references/delivery-contract.md:71-77]()
* [test/authoring-safety-contract.test.mjs:40-52]()

### Perceptual Delivery Gate

Automated validation and browser evidence cannot fully prove visual polish. After deterministic delivery, a perceptual visual review is required. This involves inspecting the actual HTML in a capable browser or reviewing the evidence screenshots with an image reader. Key areas for review include both themes, the default READ view, line crossings/corridors, label masks, node/card fit, focus/search/passport closure, and export cleanliness [archify/references/delivery-contract.md:104-106]().

The `finalize` command [archify/bin/finalize.mjs:10-16]() orchestrates the entire delivery process, including `deliver`, `check`, and `browser-check` stages. It generates a comprehensive receipt and a compact summary. The `visualReview` field in the summary is `not-requested` by default, indicating that perceptual review is not automatically performed [archify/test/finalize.test.mjs:171-173](). This aligns with the principle that `finalize` does not create images or require a perceptual reviewer [archify/test/delivery-contract.test.mjs:45-51]().

Sources:
* [archify/references/delivery-contract.md:104-106]()
* [archify/bin/finalize.mjs:10-16]()
* [archify/test/finalize.test.mjs:171-173]()
* [archify/test/delivery-contract.test.mjs:45-51]()

---

# Page: Localization and Internationalization

# Localization and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_JA.md](README_JA.md)
- [README_KO.md](README_KO.md)
- [archify/examples/locales/de.json](archify/examples/locales/de.json)
- [archify/examples/locales/fr.json](archify/examples/locales/fr.json)
- [archify/examples/locales/it.json](archify/examples/locales/it.json)
- [archify/examples/locales/ja.json](archify/examples/locales/ja.json)
- [archify/examples/locales/pt.json](archify/examples/locales/pt.json)
- [archify/examples/locales/ru.json](archify/examples/locales/ru.json)
- [archify/locales/en.json](archify/locales/en.json)
- [archify/locales/es.json](archify/locales/es.json)
- [archify/locales/ko.json](archify/locales/ko.json)
- [archify/locales/zh-CN.json](archify/locales/zh-CN.json)
- [archify/locales/zh-TW.json](archify/locales/zh-TW.json)
- [archify/renderers/shared/i18n.mjs](archify/renderers/shared/i18n.mjs)
- [docs/assets/archify-class.png](docs/assets/archify-class.png)
- [docs/assets/archify-erd.png](docs/assets/archify-erd.png)
- [docs/assets/archify-timeline.png](docs/assets/archify-timeline.png)
- [docs/assets/archify-tree.png](docs/assets/archify-tree.png)
- [docs/assets/archify-waterfall.png](docs/assets/archify-waterfall.png)

</details>



This page details Archify's approach to localization (L10n) and internationalization (I18n). It covers the structure of locale data files (`archify/locales/*.json`), the core internationalization utility (`renderers/shared/i18n.mjs`), and how diagrams specify their language preferences via `meta.locale` and `meta.translations`. We will also look at how multi-language READMEs and site language continuity are maintained.

## Locale Data Structure (`archify/locales/*.json`)

Archify stores all its translatable strings in JSON files located in the `archify/locales/` directory. Each file represents a language or locale, identified by its filename (e.g., `en.json` for English, `ko.json` for Korean).

The `en.json` file serves as the canonical source for all translatable keys and their default English messages [archify/locales/en.json:1-488](). All other locale files provide translations for these keys.

Example of `en.json` entries:
```json
{
  "page.title": "{title} Diagram",
  "diagram.description.architecture": "An architecture diagram generated by Archify.",
  "node.focus": "Focus {label}",
  "legend.title": "Legend",
  "viewer.theme.toggle": "Toggle color theme"
}
```
[archify/locales/en.json:2-75]()

Each message can contain placeholders (e.g., `{title}`, `{label}`) which are replaced at runtime with dynamic content.

A `manifest.json` file within the `locales` directory lists all available locale catalogs and their corresponding files [archify/renderers/shared/i18n.mjs:31](). This manifest is crucial for the system to discover and load translation files.

```json
{
  "catalogs": [
    { "locale": "en", "file": "en.json" },
    { "locale": "ko", "file": "ko.json" },
    { "locale": "zh-CN", "file": "zh-CN.json" },
    { "locale": "zh-TW", "file": "zh-TW.json" }
  ]
}
```
(Example structure, actual content may vary)

Sources:
- [archify/locales/en.json:1-488]()
- [archify/locales/ko.json:1-488]()
- [archify/locales/zh-CN.json:1-488]()
- [archify/locales/zh-TW.json:1-488]()
- [archify/renderers/shared/i18n.mjs:31]()

## Internationalization Utility (`renderers/shared/i18n.mjs`)

The `renderers/shared/i18n.mjs` module is the central component for handling all internationalization logic [archify/renderers/shared/i18n.mjs:1-328](). It provides functions to load, validate, and resolve translation messages based on the requested locale and any provided overrides.

### Key Functions and Data Flow

1.  **`DEFAULT_LOCALE`**: Defined as `'en'`, this is the fallback language if no specific locale is provided or if a translation is missing [archify/renderers/shared/i18n.mjs:4]().
2.  **`escapeHtml(value)`**: A utility function to HTML-escape strings, preventing XSS vulnerabilities when displaying translated text [archify/renderers/shared/i18n.mjs:8-10]().
3.  **`readLocaleData(file)`**: Reads and parses a JSON locale file from the `LOCALES_DIR` [archify/renderers/shared/i18n.mjs:23-27]().
4.  **`loadManifest()`**: Loads and validates the `manifest.json` file, ensuring all listed locales and files are correctly formatted and unique [archify/renderers/shared/i18n.mjs:30-52](). It also verifies that the `DEFAULT_LOCALE` is present.
5.  **`SUPPORTED_LOCALES`**: An exported constant listing all locales supported by the bundled catalogs [archify/renderers/shared/i18n.mjs:56]().
6.  **Canonical Keys and Placeholders**: The module loads `en.json` (`EN` constant) to establish the canonical set of message keys and extracts all placeholders from these messages (`CANONICAL_PLACEHOLDERS`) [archify/renderers/shared/i18n.mjs:58-74](). This is used for validation.
7.  **`classifyTranslations(translations)`**: This function takes a set of translation overrides and classifies them into `usable` (valid keys with matching placeholders), `unknownKeys`, and `placeholderMismatches` [archify/renderers/shared/i18n.mjs:85-109]().
8.  **`validateTranslations(translations)`**: Public API to validate a given set of translations against the canonical English messages. It reports coverage, missing keys, unknown keys, and placeholder mismatches [archify/renderers/shared/i18n.mjs:111-123]().
9.  **`bundledLocaleFor(locale)`**: Checks if a given locale string corresponds to a bundled catalog [archify/renderers/shared/i18n.mjs:126-129]().
10. **`bundledCatalog(locale)`**: Lazily loads and caches bundled locale catalogs. It ensures that each bundled catalog is validated against the canonical English messages [archify/renderers/shared/i18n.mjs:140-149]().
11. **`resolveCatalog(locale, translations)`**: The core function that resolves the final set of messages for a given `locale` and optional `translations` (overrides). It prioritizes:
    *   Caller-supplied `meta.translations` values.
    *   Selected bundled catalog values.
    *   English source (`en.json`) as the ultimate fallback.
    It also returns a report detailing which overrides were rejected and which messages fell back to English [archify/renderers/shared/i18n.mjs:157-164]().
12. **`createTranslator(catalog)`**: Creates a translator function (`t`) bound to a specific resolved catalog. This `t` function takes a message key and an optional `params` object to substitute placeholders [archify/renderers/shared/i18n.mjs:200-209]().

### Internationalization Data Flow

```mermaid
graph TD
    A["Input: meta.locale, meta.translations"] --> B["i18n.mjs::resolveCatalog(locale, translations)"]
    B --> C{"Is locale bundled?"}
    C -- Yes --> D["Load Bundled Catalog (e.g., ko.json)"]
    C -- No --> E["Fallback to Default Locale (en.json)"]
    D --> F["Classify Bundled Translations"]
    E --> F
    F --> G["Layer meta.translations (Overrides)"]
    G --> H["Classify Override Translations"]
    H --> I["Merge: Overrides > Bundled > English"]
    I --> J["Output: Resolved Catalog & Report"]
    J --> K["i18n.mjs::createTranslator(catalog)"]
    K --> L["Translator Function (t(key, params))"]
    L --> M["Renderers/UI Components"]
    M --> N["Final Localized Output"]

    subgraph "archify/locales/"
        LC["manifest.json"]
        LE["en.json"]
        LK["ko.json"]
        LZC["zh-CN.json"]
        LZT["zh-TW.json"]
    end

    B --> LC
    D --> LE
    D --> LK
    D --> LZC
    D --> LZT
```
**Diagram: Internationalization Data Flow**

Sources:
- [archify/renderers/shared/i18n.mjs:1-328]()

## `meta.locale` and `meta.translations`

Archify diagrams, defined in JSON IR, can specify their localization preferences through the `meta` object:

*   **`meta.locale`**: A string representing the desired locale for the diagram (e.g., `"en"`, `"ko"`, `"zh-CN"`). This value is used by `i18n.mjs` to select the appropriate bundled translation catalog [archify/renderers/shared/i18n.mjs:157]().
*   **`meta.translations`**: An optional object that allows diagram authors to provide custom translations or override existing ones for specific keys. These overrides take precedence over bundled translations [archify/renderers/shared/i18n.mjs:157]().

Example JSON IR snippet:
```json
{
  "meta": {
    "locale": "fr",
    "translations": {
      "page.title": "Mon Diagramme {title}",
      "legend.title": "Légende Personnalisée"
    }
  },
  "nodes": [
    // ...
  ]
}
```

This allows for highly flexible localization, from using a fully translated bundled language to providing ad-hoc overrides for specific diagrams or even custom languages not officially bundled.

Sources:
- [archify/renderers/shared/i18n.mjs:157]()

## Example Locale Packs

Archify includes several example locale packs to demonstrate the localization capabilities. These are typically found in `archify/locales/` and might include:

*   `en.json`: English (default, canonical)
*   `ko.json`: Korean
*   `zh-CN.json`: Simplified Chinese
*   `zh-TW.json`: Traditional Chinese
*   `es.json`: Spanish

These files contain translations for all the keys defined in `en.json`. For instance, `ko.json` would have entries like:
```json
{
  "page.title": "{title} 다이어그램",
  "diagram.description.architecture": "Archify로 생성한 아키텍처 다이어그램입니다.",
  "legend.title": "범례",
  "viewer.theme.toggle": "색상 테마 전환"
}
```
[archify/locales/ko.json:2-74]()

These examples serve as templates for adding new languages and ensure that all UI elements and descriptive texts within the generated diagrams can be localized.

Sources:
- [archify/locales/en.json:1-488]()
- [archify/locales/ko.json:1-488]()
- [archify/locales/zh-CN.json:1-488]()
- [archify/locales/zh-TW.json:1-488]()

## Multi-Language READMEs and Site Language Continuity

Archify maintains multi-language versions of its main `README.md` file to cater to a global audience. These files are named using a language suffix, such as `README_JA.md` for Japanese, `README_KO.md` for Korean, and `README_ZH.md` for Simplified Chinese.

These READMEs typically include:
*   Localized project descriptions and taglines.
*   Translated instructions for installation and usage.
*   Links to other language versions of the README, ensuring users can easily switch to their preferred language [README_JA.md:22-24]().

Example from `README_JA.md`:
```html
<p align="center">
  <a href="https://archify.si/gallery.html"><strong>ライブデモ</strong></a> &nbsp;·&nbsp;
  <a href="#start"><strong>使ってみる</strong></a> &nbsp;·&nbsp;
  <a href="https://archify.si/guide.html"><strong>シナリオガイド</strong></a> &nbsp;·&nbsp;
  <a href="#コミュニティ"><strong>コミュニティ</strong></a> &nbsp;·&nbsp;
  <a href="./README.md"><strong>English</strong></a> &nbsp;·&nbsp;
  <a href="./README_ZH.md"><strong>简体中文</strong></a> &nbsp;·&nbsp;
  <a href="./README_KO.md"><strong>한국어</strong></a>
</p>
```
[README_JA.md:18-25]()

This approach ensures language continuity across the project's primary documentation and helps users navigate the project in their native tongue. The main website and documentation also leverage similar localization strategies to provide a consistent user experience.

Sources:
- [README_JA.md:1-471]()
- [README_KO.md:1-212]()

---

# Page: Typed Renderers

# Typed Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/renderers/architecture/labels.mjs](archify/renderers/architecture/labels.mjs)
- [archify/renderers/architecture/render-architecture.mjs](archify/renderers/architecture/render-architecture.mjs)
- [archify/renderers/dataflow/render-dataflow.mjs](archify/renderers/dataflow/render-dataflow.mjs)
- [archify/renderers/lifecycle/README.md](archify/renderers/lifecycle/README.md)
- [archify/renderers/lifecycle/render-lifecycle.mjs](archify/renderers/lifecycle/render-lifecycle.mjs)
- [archify/renderers/shared/geometry.mjs](archify/renderers/shared/geometry.mjs)
- [archify/renderers/shared/route-quality.mjs](archify/renderers/shared/route-quality.mjs)
- [archify/renderers/workflow/render-workflow.mjs](archify/renderers/workflow/render-workflow.mjs)
- [archify/scripts/check-render-output.mjs](archify/scripts/check-render-output.mjs)
- [test/lifecycle-layout.test.mjs](test/lifecycle-layout.test.mjs)

</details>



Archify provides ten specialized diagram renderers, each optimized for a specific technical domain. While the visual output and layout logic differ between types, they all share a unified **Validate-Layout-Render** lifecycle and common geometry infrastructure.

## Shared Lifecycle

Every typed renderer follows a consistent pipeline to transform a JSON Intermediate Representation (IR) into a standalone HTML/SVG artifact. This process is orchestrated by the CLI entry point and shared utility modules.

### 1. Validation
The pipeline begins by validating the input JSON. Validation occurs in two layers:
*   **Structural Validation**: Performed against schemas (e.g., `common.schema.json`) to ensure the JSON matches the schema definition.
*   **Logical/Layout Validation**: The renderer checks for domain-specific errors (e.g., node overlaps, label collisions) using hand-written rules in the `validate[Type]()` functions [archify/renderers/lifecycle/render-lifecycle.mjs:63-64](). Violations are reported via `throwDiagnosticProblems` [archify/renderers/shared/diagnostics.mjs:7-7](). The `layout-rules.test.mjs` file contains tests specifically for these hand-written layout rules [test/lifecycle-layout.test.mjs:1-4]().

### 2. Layout
Archify uses a "Constrained LLM-Placement" model. The renderer performs the mechanical math to convert high-level coordinates into SVG points:
*   **Coordinate Resolution**: Mapping `col`, `row`, or `lane` to pixel centers using internal `layout` constants [archify/renderers/architecture/render-architecture.mjs:63-79](), [archify/renderers/lifecycle/render-lifecycle.mjs:25-41]().
*   **Boundary Sizing**: Calculating bounding boxes for regions or stages based on the members they wrap [archify/renderers/architecture/render-architecture.mjs:110-139]().
*   **Text Fitting**: Estimating label widths (CJK-aware) to ensure they fit within node boundaries using `textUnits` [archify/renderers/shared/utils.mjs:3-3]() and `minimumNodeTextWidth` [archify/renderers/shared/text-fit.mjs:7-7]().

### 3. Rendering
The final stage injects computed SVG elements into the `assets/template.html` shell. This stage applies the "Two-Rect Pattern" for components and ensures correct Z-order (e.g., connections are often rendered before boxes to ensure proper layering) [archify/renderers/architecture/render-architecture.mjs:5-5](), [archify/renderers/shared/cli.mjs:4-4]().

Sources: [archify/renderers/lifecycle/render-lifecycle.mjs:63-64](), [archify/renderers/shared/diagnostics.mjs:7-7](), [test/lifecycle-layout.test.mjs:1-4](), [archify/renderers/architecture/render-architecture.mjs:63-79](), [archify/renderers/lifecycle/render-lifecycle.mjs:25-41](), [archify/renderers/architecture/render-architecture.mjs:110-139](), [archify/renderers/shared/utils.mjs:3-3](), [archify/renderers/shared/text-fit.mjs:7-7](), [archify/renderers/architecture/render-architecture.mjs:5-5](), [archify/renderers/shared/cli.mjs:4-4]()

---

## The Ten Renderer Types

### Architecture Renderer
Used for system components, cloud infrastructure, and security boundaries. It supports free-coordinate `pos` mode and a structured `grid` mode [archify/renderers/architecture/render-architecture.mjs:61-61](). It features the "30/50 rule" for automatic boundary padding [archify/renderers/architecture/render-architecture.mjs:68-71](). For details, see [Architecture Renderer](#3.1).
*   **Key File**: `renderers/architecture/render-architecture.mjs`

### Workflow Renderer
Optimized for process flows and approval chains. The v2 compiler treats every `col` as a logical rank in `0..5` and supports "exception lanes" for failure paths. For details, see [Workflow Renderer](#3.2).
*   **Key File**: `renderers/workflow/render-workflow.mjs`

### Sequence Renderer
Designed for API call chains. It manages participant lifelines and message Y-spacing. It uses segment bands to group interactions. For details, see [Sequence Renderer](#3.3).
*   **Key File**: `renderers/sequence/render-sequence.mjs`

### Data Flow Renderer
Focuses on data pipelines and PII isolation. It organizes components into 2–5 vertical stages with fixed column centers [archify/renderers/dataflow/render-dataflow.mjs:16-17](). For details, see [Data Flow Renderer](#3.4).
*   **Key File**: `renderers/dataflow/render-dataflow.mjs`

### Lifecycle Renderer
Specialized for state machines. It utilizes a band layout with a main path, arcs for loops and skips, and rows for other states based on their distance from the main path [archify/renderers/lifecycle/render-lifecycle.mjs:13-16](). For details, see [Lifecycle Renderer](#3.5).
*   **Key File**: `renderers/lifecycle/render-lifecycle.mjs`

### ERD and Class Renderers
These renderers are for Entity-Relationship Diagrams and Class Diagrams, respectively. They share a common legend contract. For details, see [ERD and Class Renderers](#3.6).
*   **Key Files**: `renderers/erd/render-erd.mjs`, `renderers/class/render-class.mjs`

### Tree, Timeline and Waterfall Renderers
These are newer renderers for hierarchical structures, events on a time axis, and request latency spans. For details, see [Tree, Timeline and Waterfall Renderers](#3.7).
*   **Key Files**: `renderers/tree/render-tree.mjs`, `renderers/timeline/render-timeline.mjs`, `renderers/waterfall/render-waterfall.mjs`

Sources: [archify/renderers/architecture/render-architecture.mjs:61-61](), [archify/renderers/architecture/render-architecture.mjs:68-71](), [archify/renderers/dataflow/render-dataflow.mjs:16-17](), [archify/renderers/lifecycle/render-lifecycle.mjs:13-16]()

---

## System Mapping: IR to Code

The following diagram illustrates how JSON IR fields are processed by specific code entities and geometry helpers.

**JSON IR to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language / JSON Space"
        IR["JSON IR File"]
        L_COORD["pos / grid / mainPath / stages"]
        L_WRAP["wraps: ['id1', 'id2']"]
        L_TYPE["type: 'database'"]
        L_LABEL["label: 'My Label'"]
        L_SUBLABEL["sublabel: 'Details'"]
        L_TAG["tag: 'v1.0'"]
    end

    subgraph "Code Entity Space"
        RENDER["render-*.mjs"]
        GEOM["shared/geometry.mjs"]
        TEXT_FIT["shared/text-fit.mjs"]
        UTIL["shared/utils.mjs"]
        BRAND_MARKS["shared/brand-marks.mjs"]
        
        IR -->|parsed by| RENDER
        L_COORD -->|resolved by| RENDER
        L_WRAP -->|measured by| GEOM
        L_TYPE -->|mapped to class by| UTIL
        RENDER -->|validates fit with| TEXT_FIT
        L_LABEL -->|used by| TEXT_FIT
        L_SUBLABEL -->|used by| TEXT_FIT
        L_TAG -->|used by| TEXT_FIT
        L_LABEL -->|checked by| BRAND_MARKS
        L_SUBLABEL -->|checked by| BRAND_MARKS
        L_TAG -->|checked by| BRAND_MARKS
    end
```
Sources: [archify/renderers/shared/geometry.mjs:10-12](), [archify/renderers/shared/text-fit.mjs:7-7](), [archify/renderers/shared/utils.mjs:3-3](), [archify/renderers/architecture/render-architecture.mjs:44-49](), [archify/renderers/lifecycle/render-lifecycle.mjs:25-26](), [archify/renderers/shared/brand-marks.mjs:8-8]()

---

## Renderer Dispatch Logic

The CLI dispatches to the correct renderer based on the `diagram_type` found in the JSON IR. Each renderer uses `loadDiagramWithBrandMarks` to initialize its specific environment.

**CLI Dispatch Logic**
```mermaid
graph LR
    subgraph "CLI Entry (bin/archify.mjs)"
        START["CLI Start"]
        LOAD["loadDiagramWithBrandMarks()"]
        DISPATCH{"Renderer Dispatch"}
    end

    subgraph "Typed Renderers"
        R_ARCH["render-architecture.mjs"]
        R_WORK["render-workflow.mjs"]
        R_SEQ["render-sequence.mjs"]
        R_DATA["render-dataflow.mjs"]
        R_LIFE["render-lifecycle.mjs"]
        R_ERD["render-erd.mjs"]
        R_CLASS["render-class.mjs"]
        R_TREE["render-tree.mjs"]
        R_TIME["render-timeline.mjs"]
        R_WATER["render-waterfall.mjs"]
    end

    START --> LOAD
    LOAD --> DISPATCH
    DISPATCH -->|"diagramType: 'architecture'"| R_ARCH
    DISPATCH -->|"diagramType: 'workflow'"| R_WORK
    DISPATCH -->|"diagramType: 'sequence'"| R_SEQ
    DISPATCH -->|"diagramType: 'dataflow'"| R_DATA
    DISPATCH -->|"diagramType: 'lifecycle'"| R_LIFE
    DISPATCH -->|"diagramType: 'erd'"| R_ERD
    DISPATCH -->|"diagramType: 'class'"| R_CLASS
    DISPATCH -->|"diagramType: 'tree'"| R_TREE
    DISPATCH -->|"diagramType: 'timeline'"| R_TIME
    DISPATCH -->|"diagramType: 'waterfall'"| R_WATER
```
Sources: [archify/renderers/workflow/render-workflow.mjs:8-12](), [archify/renderers/lifecycle/render-lifecycle.mjs:19-23](), [archify/renderers/architecture/render-architecture.mjs:54-59](), [archify/renderers/dataflow/render-dataflow.mjs:8-12]()

---

# Page: Architecture Renderer

# Architecture Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/references/architecture-layout-repair.md](archify/references/architecture-layout-repair.md)
- [archify/renderers/architecture/labels.mjs](archify/renderers/architecture/labels.mjs)
- [archify/renderers/architecture/render-architecture.mjs](archify/renderers/architecture/render-architecture.mjs)
- [archify/renderers/dataflow/render-dataflow.mjs](archify/renderers/dataflow/render-dataflow.mjs)
- [archify/renderers/lifecycle/README.md](archify/renderers/lifecycle/README.md)
- [archify/renderers/lifecycle/render-lifecycle.mjs](archify/renderers/lifecycle/render-lifecycle.mjs)
- [archify/renderers/shared/geometry.mjs](archify/renderers/shared/geometry.mjs)
- [archify/renderers/shared/layout-report.mjs](archify/renderers/shared/layout-report.mjs)
- [archify/renderers/shared/route-quality.mjs](archify/renderers/shared/route-quality.mjs)
- [archify/renderers/workflow/render-workflow.mjs](archify/renderers/workflow/render-workflow.mjs)
- [archify/scripts/check-render-output.mjs](archify/scripts/check-render-output.mjs)
- [test/lifecycle-layout.test.mjs](test/lifecycle-layout.test.mjs)

</details>



The Architecture Renderer, implemented in `render-architecture.mjs` [archify/renderers/architecture/render-architecture.mjs:1-60](), is the primary engine for visualizing system components, their relationships, and logical groupings. Unlike traditional auto-layout engines, it prioritizes a "human-in-the-loop" approach where an LLM or user provides coordinates—either via a flexible **Grid** system or **Free-Coordinate** placement—while the renderer handles the mechanical drawing, boundary auto-sizing, and connection routing.

### 1. Layout Modes

The renderer supports two distinct modes for positioning components, controlled by the `layout.mode` property in the JSON IR [archify/renderers/architecture/grid.mjs:13-17]().

#### 1.1. Grid Layout Mode
Grid mode simplifies placement by using a logical coordinate system of rows and columns. It is triggered when `layout.mode` is set to `"grid"` [archify/renderers/architecture/grid.mjs:15]().

*   **Logic**: The `gridLayout` function merges user-defined settings with `DEFAULT_GRID` constants (Origin: [40, 80], Cols: 4, Cell: 130x64, Gap: 30x40) [archify/renderers/architecture/grid.mjs:3-17]().
*   **Coordinate Math**: The `resolveComponentPos` function calculates the pixel `[x, y]` by applying the formula: `origin + (index * (cellSize + gap))` [archify/renderers/architecture/grid.mjs:27-30]().
*   **Overrides**: If a component defines an explicit `pos: [x, y]`, it overrides the `row`/`col` calculation, allowing for fine-tuned "pixel-pushing" within a structured grid [archify/renderers/architecture/grid.mjs:20-22]().

#### 1.2. Free-Coordinate Mode
When `layout` is omitted or `mode` is not `"grid"` [archify/renderers/architecture/grid.mjs:13-17](), the renderer defaults to free placement. Every component must provide an explicit `pos` array `[x, y]`. Failure to provide these coordinates results in a validation error [archify/renderers/architecture/grid.mjs:44-47]().

| Feature | Grid Mode | Free Mode |
| :--- | :--- | :--- |
| **Primary Keys** | `row`, `col` | `pos` |
| **Best For** | Standardized tiers (Frontend/Backend/DB) | Complex, non-linear topologies |
| **Alignment** | Automatic via `cellW`/`cellH` | Manual |

Sources: [archify/renderers/architecture/grid.mjs:1-62](), [archify/renderers/architecture/render-architecture.mjs:60-65]()

---

### 2. Component and Boundary Geometry

The renderer transforms logical definitions into physical SVG coordinates through a measurement phase.

#### 2.1. The 30/50 Rule for Boundaries
Boundaries (Regions and Security Groups) are not manually sized. Instead, they are calculated dynamically based on the components they wrap via the `boundaryRect` function [archify/renderers/architecture/render-architecture.mjs:110-139]().

The renderer applies the **30/50 Rule** [archify/renderers/architecture/render-architecture.mjs:68-71]() to ensure visual balance:
*   **Padding**: A default padding of `30px` is applied to the top, left, and right sides of the bounding box of all wrapped members [archify/renderers/architecture/render-architecture.mjs:70, 123-124]().
*   **Bottom Extra**: An additional `20px` is added to the bottom (`30px + 20px = 50px` total) to provide room for the boundary label [archify/renderers/architecture/render-architecture.mjs:71, 137]().

#### 2.2. Z-Order and Rendering Sequence
To ensure visual clarity, the renderer follows a specific stacking order. Elements are rendered in a sequence that manages overlapping visuals:
1.  **Boundaries**: Rendered as `compositionFrames` to serve as background containers [archify/renderers/architecture/render-architecture.mjs:110-139]().
2.  **Connections**: Rendered before components so that arrowheads and paths are partially occluded by the destination boxes if they terminate at the center [archify/renderers/architecture/render-architecture.mjs:101-107]().
3.  **Components**: Rendered on top of connections [archify/renderers/architecture/render-architecture.mjs:97-98]().
4.  **Legend**: Positioned at the bottom of the `viewBox` using `architectureLegendEntries` [archify/renderers/architecture/render-architecture.mjs:154-158, 163-175]().

"Architecture Rendering Data Flow"
```mermaid
graph TD
    subgraph "Input Space"
        IR["JSON IR (architecture.schema.json)"]
    end

    subgraph "render-architecture.mjs"
        LD["loadDiagramWithBrandMarks()"]
        GL["gridLayout()"]
        MC["measureComponent()"]
        BR["boundaryRect()"]
        AVB["autoViewBoxFor()"]
    end

    IR --> LD
    LD --> GL
    GL --> MC
    MC --> BR
    BR --> AVB
    AVB --> SVG["SVG String Generation"]
    
    subgraph "Code Entities"
        MC_Code["measureComponent() calculates cx/cy"]
        BR_Code["boundaryRect() applies 30/50 rule"]
    end
    
    MC -.-> MC_Code
    BR -.-> BR_Code
```
Sources: [archify/renderers/architecture/render-architecture.mjs:62-139](), [archify/renderers/architecture/render-architecture.mjs:154-175]()

---

### 3. Connection Ports and Routing

Connections between components are routed using anchor points (ports) on the bounding boxes. The `routing.mjs` module [archify/renderers/architecture/routing.mjs:1-10]() is responsible for calculating the optimal path for connections, avoiding obstacles and ensuring orthogonality.

*   **Port Selection**: The `createRouter` function [archify/renderers/architecture/routing.mjs:14]() is initialized with components, boundaries, and connection labels as obstacles. It then determines the `fromSide` and `toSide` for each connection, which dictates where the arrow attaches to the components [archify/renderers/architecture/render-architecture.mjs:28-32]().
*   **Path Calculation**: The router uses a pathfinding algorithm to generate a series of orthogonal segments. The `polylinePath` helper from `geometry.mjs` [archify/renderers/shared/geometry.mjs:34]() is used to render these segments as a `<path>` element in SVG.
*   **Routing Logic**: The router considers `routeHonorsEndpointSides` and `normalizeRoutePoints` [archify/renderers/shared/geometry.mjs:33, 6]() to ensure that the generated paths respect the `fromSide` and `toSide` constraints defined in the IR [archify/renderers/architecture/render-architecture.mjs:33-34](). It also handles `authoredStraightRouteAttrs` for explicitly defined straight routes [archify/renderers/shared/geometry.mjs:36]().
*   **Labels**: Connection labels are placed automatically using `placeAutomaticLabels` [archify/renderers/architecture/render-architecture.mjs:15](), ensuring they do not overlap with routes or other elements. The `connectionLabelBox` function [archify/renderers/architecture/render-architecture.mjs:165-172]() calculates the bounding box for these labels.
*   **Z-Order**: Routes are rendered with a `data-composition-z` attribute [archify/renderers/architecture/render-architecture.mjs:300]() to control their stacking order, ensuring that connections appear beneath components but above any crossover underlays.

"Architecture Renderer Routing Flow"
```mermaid
graph TD
    A[JSON IR] --> B{render-architecture.mjs}
    B --> C[Components & Boundaries]
    B --> D[Connections]

    C --> E[createRouter(components, boundaries, labels)]
    D --> E

    E --> F{Router.route(connection)}
    F --> G[Orthogonal Path Points]
    G --> H[polylinePath()]
    H --> I[SVG Path Element]

    subgraph "Key Functions"
        E_func["createRouter()"]
        F_func["Router.route()"]
        H_func["polylinePath()"]
        AL_func["placeAutomaticLabels()"]
    end

    E -.-> E_func
    F -.-> F_func
    H -.-> H_func
    G --> AL_func
    AL_func --> J[Connection Labels]
    J --> I
```
Sources: [archify/renderers/architecture/render-architecture.mjs:14-43](), [archify/renderers/architecture/routing.mjs:1-14](), [archify/renderers/shared/geometry.mjs:34-36](), [archify/renderers/architecture/labels.mjs:2]()

---

### 4. Inspection and Debugging

The renderer includes specialized modes for debugging the calculated layout.

#### 4.1. Layout JSON Inspect Mode
By passing the `--layout-json` flag to the CLI, the renderer outputs a JSON object containing the final calculated coordinates of every element instead of generating HTML [archify/renderers/architecture/render-architecture.mjs:53-54]().

This output uses helper functions from `layout-report.mjs` to serialize the internal state:
*   `componentBox(c)`: Exports calculated `x`, `y`, `width`, and `height` [archify/renderers/shared/layout-report.mjs:3-16]().
*   `boundaryBox(b)`: Exports the auto-sized boundary dimensions [archify/renderers/shared/layout-report.mjs:33-42]().
*   `connectionPath(conn)`: Exports the exact points used for the SVG path [archify/renderers/shared/layout-report.mjs:44-56]().

"CLI to Code Entity Mapping"
```mermaid
graph LR
    CLI["archify render --layout-json"] -- "process.argv" --> REND["render-architecture.mjs"]
    REND -- "layoutJsonMode === true" --> REP["shared/layout-report.mjs"]
    REP -- "componentBox()" --> OUT["Stdout (Calculated JSON)"]
    REP -- "connectionPath()" --> OUT

    style CLI stroke-dasharray: 5 5
    style OUT stroke-dasharray: 5 5
```
Sources: [archify/renderers/architecture/render-architecture.mjs:53-60](), [archify/renderers/shared/layout-report.mjs:1-57]()

---

### 5. Validation Rules

The renderer performs mechanical validation to prevent common layout issues and technical errors:
1.  **Component Overlap**: Rejects diagrams where components overlap, providing a `suggestComponentSeparation` hint [archify/renderers/shared/geometry.mjs:31, 32]().
2.  **Label Overflow**: Estimates label width using `textUnits` [archify/renderers/shared/utils.mjs:3]() and flags labels that are wider than their parent component [archify/renderers/architecture/render-architecture.mjs:150-153]().
3.  **Sublabel/Tag Fit**: Checks if sublabels or tags are legible at their minimum font size within the available component width using `availableNodeTextWidth` and `minimumNodeTextWidth` [archify/renderers/architecture/render-architecture.mjs:45-50, 9]() from `text-fit.mjs`.
4.  **Grid Collisions**: In grid mode, it ensures no two components share the same `row` and `col` via `validateGridPlacement` [archify/renderers/architecture/grid.mjs:33-62]().
5.  **Readable Boundaries**: When `quality_profile` is active, `expandBoundaryForReadableTitle` ensures boundaries are wide enough to accommodate their titles at legible font sizes [archify/renderers/architecture/render-architecture.mjs:194-196]().
6.  **Route Quality Checks**: The renderer integrates various route quality checks from `route-quality.mjs` [archify/renderers/shared/route-quality.mjs:1-8](), including:
    *   `cleanRouteDetourProblems`: Identifies unnecessary detours [archify/renderers/architecture/render-architecture.mjs:16]().
    *   `cleanEndpointSideProblems`: Ensures routes connect to the intended sides of components [archify/renderers/shared/geometry.mjs:22]().
    *   `cleanFlowProblems`: Checks for issues in the overall flow of connections [archify/renderers/shared/geometry.mjs:23]().
    *   `cleanCrossingProblems`: Detects and reports route crossings [archify/renderers/shared/geometry.mjs:24]().
    *   `cleanAmbiguousCorridorProblems`: Flags routes that run too close together [archify/renderers/shared/geometry.mjs:25]().
    *   `collectArrowheadCollisions`: Checks if arrowheads collide with other elements [archify/renderers/shared/geometry.mjs:26]().
    *   `cleanBorderRunProblems`: Identifies routes running along component borders [archify/renderers/shared/geometry.mjs:27]().
    *   `cleanRouteRhythmProblems`: Assesses the visual rhythm and consistency of routes [archify/renderers/shared/geometry.mjs:28]().
    *   `cleanLabelRouteClearanceProblems`: Ensures labels have sufficient clearance from routes [archify/renderers/shared/geometry.mjs:29]().
    *   `cleanLabelCanvasContainmentProblems`: Verifies labels are within the canvas boundaries [archify/renderers/shared/geometry.mjs:30]().

Sources: [archify/renderers/architecture/render-architecture.mjs:1-50](), [archify/renderers/architecture/grid.mjs:33-62](), [archify/renderers/shared/geometry.mjs:22-32](), [archify/renderers/shared/route-quality.mjs:1-8]()

---

# Page: Workflow Renderer

# Workflow Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/renderers/workflow/README.md](archify/renderers/workflow/README.md)
- [archify/renderers/workflow/workflow-compiler.mjs](archify/renderers/workflow/workflow-compiler.mjs)
- [test/fixtures/workflow-dense-automatic.json](test/fixtures/workflow-dense-automatic.json)
- [test/fixtures/workflow-first-draft/agent-tool-call.workflow.json](test/fixtures/workflow-first-draft/agent-tool-call.workflow.json)
- [test/fixtures/workflow-first-draft/customer-refund.workflow.json](test/fixtures/workflow-first-draft/customer-refund.workflow.json)
- [test/fixtures/workflow-first-draft/incident-response.workflow.json](test/fixtures/workflow-first-draft/incident-response.workflow.json)
- [test/layout-rules.test.mjs](test/layout-rules.test.mjs)
- [test/workflow-compiler-hard-contract.test.mjs](test/workflow-compiler-hard-contract.test.mjs)
- [test/workflow-compiler.test.mjs](test/workflow-compiler.test.mjs)
- [test/workflow-migration.test.mjs](test/workflow-migration.test.mjs)
- [test/workflow-placed-label-evidence.test.mjs](test/workflow-placed-label-evidence.test.mjs)
- [test/workflow-route-order.test.mjs](test/workflow-route-order.test.mjs)
- [test/workflow-routing-clarity.test.mjs](test/workflow-routing-clarity.test.mjs)

</details>



The Workflow Renderer is specialized in rendering lane-based diagrams capturing sequential processes, decision flows, and ownership divisions. It emphasizes grid-aligned layouts with fixed columns and lanes, supporting precise technical visuals tailored for documentation and automated LLM-driven generation.

At its core, the renderer delegates critical compilation tasks to `workflow-compiler.mjs`, while `render-workflow.mjs` acts primarily as the orchestration layer for reading inputs, invoking compilation, and writing output [archify/renderers/workflow/render-workflow.mjs:1-35]().

---

## Layout Budgets and Coordinate Contracts

Architecting workflows requires strict control over node placement and spacing to maintain visual clarity and semantic correctness.

### Fixed-v1 (Legacy Fixed Layout)

| Constant | Value | Description |
| -------- | ------ | ----------- |
| `laneX` | 40 px | Horizontal start of all lanes |
| `laneY` | 52 px | Vertical start of the first lane |
| `laneW` | 640 px | Width of each lane |
| `laneH` | 104 px | Height of each lane |
| `laneGap` | 20 px | Vertical gap between lanes |
| `laneTitleH` | 30 px | Reserved height at top of lane for title strip |
| `colXs` | [88, 220, 300, 430, 500, 625] px | Six predefined column center x-coordinates |
| `nodeW` | 92 px | Default node width |
| `nodeH` | 52 px (68 px if node has tag) | Default node height |

The fixed contract ensures all nodes snap to these fixed columns and lanes, limiting layout variability but preserving backward compatibility and legacy sources [archify/renderers/workflow/workflow-compiler.mjs:120-135]().

### Readable-v2 (Adaptive Layout with Measured Geometry)

- Columns continue to use logical indices `0..5`, but pixel positions are dynamically measured.
- Node widths may automatically grow (up to 200px) to fit longer labels or sublabels.
- Vertical stacking is supported using `yOffset`, creating multiple vertical nodes in the same lane/column.
- Lane heights automatically adjust based on contained node geometry and spacing.
- Layout constraints enforce minimum vertical and horizontal clearances (≥8 px horizontal gaps and ≥8px vertical overlaps).
- Edge routing enforces orthogonal segments with fixed minimum segment lengths and endpoint spacing.

This contract improves readability by adapting to content size and avoids tight clip-induced failures in the legacy fixed model [archify/renderers/workflow/workflow-compiler.mjs:166-185](), [archify/renderers/workflow/README.md:140-158]().

---

## Core Implementation and Data Flow

The compilation and rendering process follows these key phases:

### 1. Input Parsing and Validation

- Input JSON (workflow IR) is parsed with expected properties such as `lanes`, `phases`, `groups`, `mainPath`, `nodes`, `edges`.
- Validation confirms conformity to schema version 1 (fixed-v1) or 2 (readable-v2).
- If `ARCHIFY_QUALITY_PROFILE` flag enabled in environment, stricter linting checks are applied — notably on layout constraints and mainPath correctness.

### 2. Layout Compilation (`compileWorkflow()`)

Implemented in `workflow-compiler.mjs`, this is the heart of the renderer.

- Establishes the contract version (fixed-v1 or readable-v2).
- Computes node positions:
  - Horizontal x by column index mapped to either fixed `colXs` or dynamically measured x values.
  - Vertical y by lane index, and if applicable, stacked vertical offsets.
- Calculates node sizes, expanding widths automatically if labels or sublabels require.
- Builds route points for edges with orthogonal routing.
- Resolves lanes, phases, and groups geometry.
- Validates layout according to contract rules, ensuring no overlaps, route clearances, and proper label fits.
- Performs `mainPath` linting, verifying forward progress, node existence, and edge continuity along the primary happy workflow path.

### 3. SVG Rendering and Output

- Generates SVG groups for lanes, nodes, edges, phases, and groups.
- Applies consistent styling, port placement, and label embedding.
- Produces final SVG embedded in the Archify HTML template for delivery.
- Returns a detailed `receipt` object with node/edge positions and diagnostics.

---

### Workflow Renderer Data Flow Diagram

Bridging conceptual workflow elements to code structures and rendering outputs:

```mermaid
graph TD
  subgraph "Natural Language Workflow"
    Nodes["Nodes: lane, col, label"]
    Edges["Edges: from, to, label"]
    Phases["Phases: fromCol, toCol"]
    Groups["Groups: fromCol, toCol"]
    MainPath["mainPath: happy path node IDs"]
  end

  subgraph "Workflow Compiler & Renderer"
    Compile[compileWorkflow()]
    Layout["Layout Computation: nodeX, nodeY, widths"]
    Lint["Lint: mainPath, node collisions, edge routes"]
    Route["Orthogonal Routing: routePointsValue(), polylinePath()"]
    SvgGen["SVG Generation: lanes, nodes, edges, phases, groups"]
  end

  subgraph "Output Rendered HTML"
    Html["Standard Archify HTML template containing SVG"]
  end

  Nodes --> Compile
  Edges --> Compile
  Phases --> Compile
  Groups --> Compile
  MainPath --> Compile
  Compile --> Layout
  Compile --> Lint
  Compile --> Route
  Compile --> SvgGen
  SvgGen --> Html
```

Sources:  
[archify/renderers/workflow/render-workflow.mjs:1-35](),  
[archify/renderers/workflow/workflow-compiler.mjs:1-200](),  
[archify/renderers/shared/geometry.mjs:50-80]()  

---

## Specialized Features

### Lane-based and Column Logical Placement

- Each node declares a `lane` by ID and a `col` (0 to 5).
- Horizontal X positioning uses either fixed legacy `colXs` or measured values.
- Vertical Y is derived from lane order with optional per-node `yOffset` to stack vertically within the lane.
- Readable-v2 nodes without explicit `width` auto-expand their widths according to textual content to improve readability.
  
This ensures a strict but flexible grid aligning components horizontally and vertically.

---

### Phases and Group Geometry

- **Phases** are rendered as headers at the top, spanning multiple columns, to visually group sequential steps.
- **Groups** frame collections of nodes inside a single lane, framing logical subunits or branching step sets.
- Both use insets and padding constants to visually separate them from nodes and lanes, ensuring distinct visual zones.

---

### Exception Lanes

- Marked by `lane.variant: "exception"`.
- Used to represent retries, denials, fallbacks, or error handling paths.
- Exception lanes visually differ with custom styling and layout guards, ensuring their distinct semantics are visually encoded.

---

### MainPath Linting

- The optional `mainPath` property represents the "happy path" or primary procedural flow.
- The compiler verifies:
  - All node IDs in `mainPath` exist in nodes.
  - Each consecutive pair in `mainPath` is connected by a corresponding edge.
  - The path moves mostly forward in the left-to-right column order.
- Violations produce diagnostics blocking rendering, ensuring critical flows are semantically intact.

---

### Orthogonal Routing and Route Quality

- Automatic edge routing uses orthogonal segments with strict minimum path segment lengths (`≥28px` for direct segments).
- Routing produces polylines with potential internal stubs (`8px`) and interior bends (`16px`).
- The compiler implements a priority cost function (`READABLE_CANDIDATE_COST_PRIORITY`) that balances proper crossings, lane sharing, bend counts, label clearance, canvas growth, and port displacement to select optimal routes.
- Lanes and node bounds serve as obstacles in computing shortest orthogonal grid routes, avoiding overlaps and ambiguous corridors.
- The layout includes guards against route crossings and invisible overlaps via a series of cleaning and validation functions (`cleanCrossingProblems`, `segmentRectClearance`, etc.).

---

### Migration Geometry and Schema Versioning

- Legacy workflows use `schema_version: 1` with fixed coordinates and layout constraints.
- New workflows use `schema_version: 2` with adaptive layout, measured positioning, and increased flexibility.
- The renderer provides migration tooling to convert v1 sources to v2, preserving manual placements and mapping explicit pinned coordinates into rank-based logical columns.
- Migration preserves absolute geometry where possible and raises diagnostics when inconsistent explicit placements exist (e.g., unmappable explicit label pins).
- The modules `workflow-migration-geometry.mjs` and `workflow-placement-repair.mjs` support migration geometry transformations and repair suggestions.

---

## Coordinate Calculation Example

This diagram details the coordinate flow from input JSON node properties to final SVG rectangle placement.

```mermaid
flowchart LR
  classDef json fill:#fff,stroke-width:0;
  classDef code fill:#fff,stroke-width:0;

  subgraph JSON[Input JSON Node]
    ID["id: 'planner'"]
    LANE["lane: 'agent_lane'"]
    COL["col: 2 (logical column)"]
  end

  subgraph Compiler["Workflow Compiler Logic"]
    CX["Map col 2 → x = colXs[2] or measured x"]
    LY["Lane vertical offset: laneY + laneH * laneIndex + optional yOffset"]
    CW["Compute node width: fixed or auto-fit label width"]
    CH["Compute node height: fixed or increased if tag present"]
  end

  subgraph SVG["SVG Output"]
    RECT["<rect x={CX - CW/2} y={LY} width={CW} height={CH}>"]
  end

  ID --> Compiler
  LANE --> Compiler
  COL --> Compiler
  Compiler --> CX
  Compiler --> LY
  CX --> RECT
  LY --> RECT
  CW --> RECT
  CH --> RECT
```

Sources:  
[archify/renderers/workflow/workflow-compiler.mjs:170-201](),  
[test/workflow-compiler.test.mjs:15-90]()  

---

## Layout Validation and Guard Rails

Several validation rules are enforced during compilation and as a post-processing step:

- **Node Overlap Prevention:** Nodes must not overlap in the same lane and column set.
- **Text Fit Checks:** Node labels, sublabels, and tags must fit within computed widths at minimum legible font sizes.
- **Edge Port Spacing:** Concurrent edges arriving on the same node side must maintain a minimum port clearance (≥16 px typically).
- **Route Crossing and Corridor Ambiguities:** Routes are examined for crossings and collisions with other elements. Branches sharing corridors must be appropriately spaced.
- **Canvas Growth Limits:** Layout expansion beyond fixed budget dimensions is flagged.
- **Explicit Pin Conflict:** Edges with pinned explicit coordinates that conflict are rejected to ensure layout consistency.

Failures result in structured diagnostics with potential fix suggestions, supporting iterative correction and LLM agent repair.

---

## Layout Inspection Mode

The renderer supports a `--layout-json` flag via the CLI validate or inspect commands.  
When specified, the renderer:

- Parses and compiles the workflow IR.
- Emits the computed layout `receipt` JSON (containing node and edge geometry, labels, lanes, and groups).
- Skips producing the final HTML or SVG.

This mode aids in debugging, testing, and verifying layout correctness programmatically.

---

## Summary Table: Fixed-v1 vs Readable-v2 Workflow Contracts

| Feature              | Fixed-v1                         | Readable-v2                           |
|----------------------|---------------------------------|-------------------------------------|
| Schema Version       | 1                               | 2                                   |
| X placement          | Fixed, predefined column centers | Logical col mapped to measured X    |
| Horizontal Lane Width| Fixed 640 px                    | Auto-measured, fits node widths     |
| Node spacing        | Fixed gaps (≥8px)                | ≥8px horizontal, with auto node width expansion |
| Node width          | Default 92 px fixed              | Auto-grow widths, up to 200 px      |
| Vertical lane height | Fixed 104 px                    | Variable per lane, based on stacking and content |
| Y placement         | Fixed first lane y: 52 px        | Dynamic y based on lane and yOffset |
| Edge routing         | Orthogonal, fixed rhythm         | Orthogonal, automatic corridor search and route optimization |
| Exception lanes     | Supported with variant styling   | Supported with dynamic layout and variant styling |
| MainPath Linting     | Basic existence and order checks | Strict forward path validation      |
| Migration support    | Source for v2 migration tools    | Target for legacy migration         |
| ViewBox auto-height  | Calculated from lane count       | Intrinsic content bounds plus padding |

---

# Sources

- archify/renderers/workflow/workflow-compiler.mjs:1-200, 166-185, 120-135, 170-201  
- archify/renderers/workflow/render-workflow.mjs:1-35  
- archify/renderers/workflow/README.md:1-159  
- archify/renderers/shared/geometry.mjs:40-80  
- test/workflow-compiler.test.mjs:10-90  
- test/workflow-route-order.test.mjs:73-140  
- test/workflow-routing-clarity.test.mjs:1-65  
- test/workflow-migration.test.mjs:10-205

---

# Page: Sequence Renderer

# Sequence Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/renderers/sequence/README.md](archify/renderers/sequence/README.md)
- [archify/renderers/sequence/render-sequence.mjs](archify/renderers/sequence/render-sequence.mjs)
- [test/fixtures/sequence-first-draft/scan-to-pay.sequence.json](test/fixtures/sequence-first-draft/scan-to-pay.sequence.json)
- [test/sequence-column-fit.test.mjs](test/sequence-column-fit.test.mjs)
- [test/sequence-note-export-browser.test.mjs](test/sequence-note-export-browser.test.mjs)
- [test/sequence-note-wrap.test.mjs](test/sequence-note-wrap.test.mjs)
- [test/sequence-segment-labels.test.mjs](test/sequence-segment-labels.test.mjs)

</details>



The Sequence Renderer is implemented in `render-sequence.mjs` and serves to transform the intermediate representation (IR) JSON files with `"diagram_type": "sequence"` into fully interactive, semantically rich HTML sequence diagrams. It follows a timeline paradigm with participants arranged horizontally across the top, and messages flowing vertically downwards to represent time progression. The renderer supports detailed visual semantics including lifelines, messages with directional arrows, activation bars, segmented bands, and overlay notes which wrap intelligently inside participant lifeline columns. The horizontal layout can be fixed for stable legacy coordinates or dynamically spread for better label fit [archify/renderers/sequence/render-sequence.mjs:1-115]().

---

## Overview and Purpose

The purpose of the Sequence Renderer is to produce timeline-style sequence diagrams that clearly show interactions between heterogeneous participants over time. It manages spatial constraints like participant column widths, inter-message vertical spacing, lifeline lengths, and dynamic note wrapping to optimize readable layouts. The renderer offers configuration for two major horizontal column layouts: 
- **Fixed**: historical stable layout with 86px wide participant boxes and 108px column gaps.
- **Spread**: dynamically computed column sizes from the `viewBox` width to ensure label readability and better horizontal distribution.

Additional visual elements include:
- **Activation Bars**: vertical bars that highlight active durations of participants.
- **Segment Bands**: background shading bands to visually group messages into logical phases.
- **Notes**: wrapped textual annotations attached to messages, constrained to span only the gap between the relevant participants.

The renderer also integrates a semantic **legend** derived from message variants to explain arrow styles.

---

## Layout Budget and Constants

The diagram layout strictly follows numeric layout budgets and pixel boundaries to maintain readability and visual stability:

| Constant            | Value                    | Description                                                                                      |
|---------------------|--------------------------|--------------------------------------------------------------------------------------------------|
| `topY`              | 72                       | Vertical start position of participant boxes at the top [archify/renderers/sequence/render-sequence.mjs:40-44]() |
| `participantW`      | 86 (fixed) or 86–190 (spread) px | Width of participant box. Fixed mode uses a constant 86px; spread mode calculates width dynamically [archify/renderers/sequence/render-sequence.mjs:54-61]() |
| `participantH`      | 60                       | Height of participant box [archify/renderers/sequence/render-sequence.mjs:40-44]()               |
| `lifelineTop`       | 142                      | The vertical coordinate where lifelines begin, below participant boxes [archify/renderers/sequence/render-sequence.mjs:144-146]() |
| `lifelineBottom`    | `viewBox[1] - 65`        | The vertical coordinate where lifelines end just above the legend [archify/renderers/sequence/render-sequence.mjs:147-149]() |
| `legendY`           | `viewBox[1] - 54`        | Y position of the legend baseline, explicitly positioning the legend near the bottom [archify/renderers/sequence/render-sequence.mjs:48-49]() |
| `leftX`             | 62 (fixed) or dynamic    | Horizontal start for the first participant’s box [archify/renderers/sequence/render-sequence.mjs:56-60]() |
| `colGap`            | 108 (fixed) or dynamic   | Horizontal spacing between participant centers [archify/renderers/sequence/render-sequence.mjs:56-60]() |

The timeline vertical message range is constrained between approximately `160` (shortly below the lifeline tops) and the legend top minus padding (`height - 83`) [archify/renderers/sequence/render-sequence.mjs:140-142]().

The participant count influences column widths and gaps, especially in spread mode, which scales columns between a minimum of 86px and up to 190px to optimize label fit within the canvas width [archify/renderers/sequence/render-sequence.mjs:54-61](). The layout fails closed if the constraints cannot be satisfied.

---

## Column Fit Modes

The Sequence Renderer supports two horizontal column layout modes, controlled by `meta.column_fit`:

- **Fixed** (`"fixed"`): This preserves legacy coordinates for participant boxes sized 86px wide with 108px column gaps. The layout remains tightly packed on the left with unused right margin if the viewBox is wide [archify/renderers/sequence/render-sequence.mjs:54-61]().
- **Spread** (`"spread"`, default): Columns dynamically scale participant box widths and gaps proportionally across the full canvas width with minimum gutter constraints. This prevents excessive empty space and accommodates longer participant labels [archify/renderers/sequence/render-sequence.mjs:54-74](), [test/sequence-column-fit.test.mjs:40-114]().

If no explicit `meta.column_fit` is provided but a large `viewBox` is supplied, default spread mode is applied. The width can automatically grow between about 560px to 920px depending on participant count and label lengths [archify/renderers/sequence/render-sequence.mjs:75-104]().

---

## Participant and Lifeline Positioning

Participants are horizontally laid out at a fixed vertical offset (`topY = 72`), sized according to the column fit mode. Each participant has a computed horizontal center (`cx`) and box `x` coordinate.

Lifelines are drawn as vertical dashed paths beneath each participant from `lifelineTop = 142` down to `lifelineBottom = viewBox[1] - 65`. These lifelines visually connect the participant boxes to the timeline messages below [archify/renderers/sequence/render-sequence.mjs:145-150](), [archify/renderers/sequence/render-sequence.mjs:47-50]().

---

## Message Rendering

Messages are arrows linking a `from` participant to a `to` participant at a vertical `y` coordinate.

### Geometry

The function calculating message geometry determines:
- The horizontal start point, as the source participant's center plus an inset (7px) from the lifeline edge.
- The horizontal end point at the target participant center minus the inset.
- The vertical position as the message's `y` coordinate.

This ensures the arrows span appropriately between lifelines, respecting minimum horizontal distances to maintain clarity [archify/renderers/sequence/render-sequence.mjs:67-76]().

### Styling and Arrowheads

Messages have variants controlling arrow styling:
- `emphasis`: visually emphasized arrows.
- `return`: dashed lines with special arrowheads indicating responses.
- `security`, `dashed`, and `default` variants style arrows with semantic coloring and markers (arrowheads) related to security or asynchronous semantics.

The renderer builds a legend from the variants present in the diagram [archify/renderers/sequence/render-sequence.mjs:25-41]().

---

## Activation Bars

Activation bars reflect when a participant is actively processing or owning an interaction. Their vertical extents (`from`, `to`) correspond to message `y` coordinates. Activations are styled semantically by participant types (e.g., frontend, backend) for visual distinction through CSS classes [archify/renderers/sequence/render-sequence.mjs:7](), [archify/renderers/sequence/render-sequence.mjs:420-460]().

---

## Segment Bands and Labels

Segments mark vertical bands that group messages into phases or broader contexts. Their `from` and `to` coordinates specify vertical extents within whitespace below the participant boxes and lifelines, but above the legend [archify/renderers/sequence/render-sequence.mjs:136-160]().

Segment labels are positioned inside or near their band, avoiding overlap with participant headers or messages. The renderer ensures:
- Labels stay above participant boxes.
- Labels do not overlap with adjacent bands or messages, adjusting spacing where necessary.
- If label overlaps happen on the canvas boundaries, diagnostics offer support fixes [test/sequence-segment-labels.test.mjs:40-140]().

---

## Note Wrapping

Message notes are textual annotations displayed under message arrows inside the gap between the `from` and `to` participant lifelines.

The note wrapping algorithm:
- Ensures wrap width equals the horizontal lane gap spanned by the message.
- Breaks text at punctuation marks (`/ . - ? & = # _`) preferentially, or else breaks at any character boundary when necessary to avoid overflow.
- Wraps with line spacing of 11px per line.
- Preserves every character, avoiding truncation or elision.
- Causes vertical spacing adjustments in the timeline if notes overlap subsequent messages or activations.
- Guarantees notes never overlap activation bars or segment labels.
- Supports multi-lingual and multi-byte wrapping gracefully, including CJK text [archify/renderers/sequence/render-sequence.mjs:900-1000](), [test/sequence-note-wrap.test.mjs:10-150](), [test/sequence-note-export-browser.test.mjs:10-110]().

---

## Column Fit and Width Review

The Sequence Renderer automatically computes participant column widths and gaps in spread mode to optimally fit labels and avoid empty space on the right. It derives widths from the viewBox width while respecting minimum and maximum constraints.

Testing via automated test suites demonstrates:
- Fixed mode stable coordinates regardless of viewBox widths, but unable to accept wider labels (which results in validation failure).
- Spread mode columns adjust widths to accommodate even very long participant names without truncation or clipping.
- Sublabels (secondary participant labels) also have minimum readable widths enforced.
- A detailed authoring contract and schema guide authors to use spread mode where possible, preserving fixed mode only when historical coordinates are required [test/sequence-column-fit.test.mjs:6-140]().

---

## Diagram Legend

The visual legend delineates the types of arrows used in the diagram. It sits below all timeline content (messages, notes, activation bars, and segment bands), separated by a small vertical gap (`LEGEND_CONTENT_GAP = 12px`) and positioned with a fixed baseline (`legendY`) near the bottom of the viewBox.

The legend entries are dynamically filtered to include only variants present in the diagram, using `resolveLegend` to merge labeled entries. Each entry includes a marker and stroke style matching its arrow pattern [archify/renderers/sequence/render-sequence.mjs:25-50]().

---

## Validation and Error Reporting

The renderer implements comprehensive semantic validation beyond JSON schema:

- Ensures the viewBox height can contain the timeline content and legend with comfortable padding.
- Checks participant label and sublabel fit within their boxes, honoring the font metrics and minimum readable widths.
- Verifies messages feature a minimal horizontal arrow span (≥60px) to maintain clarity.
- Validates message Y coordinates fall strictly within the readable timeline vertical range.
- Checks for overlapping or abutting segment boundaries and message labels, reporting precise diagnostics with suggested fixes.
- Ensures notes do not overlap either subsequent messages or the canvas boundary, with support for automated spacing adjustments.
- Detects and rejects unsupported self-messages (where `from === to`).
- Reports when fixed layout is incompatible with lengthy labels or the column fill mode, recommending spread mode as a remedy.

When validation errors occur, `throwDiagnosticProblems()` is called with clear, actionable problem reports to guide authors [archify/renderers/sequence/render-sequence.mjs:130-195](), [archify/renderers/sequence/render-sequence.mjs:400-470]().

---

## Data Flow and Key Functions

```mermaid
flowchart TD
    A["Load JSON IR with loadDiagramWithBrandMarks()"]
    B["Validate sequence layout: validateSequence()"]
    C["Calculate participant columns: spreadColumnGeometry() / fixed"]
    D["Compute message geometry: messageGeometry()"]
    E["Wrap message notes: noteWrapAlgorithm()"]
    F["Render components: participants, lifelines, messages, activations, segments"]
    G["Render visual legend: resolveLegend(), renderLegend()"]
    H["Output HTML with writeDiagram()"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

---

## Sequence Layout Mapping Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        P["Participant"]
        M["Message Arrow"]
        S["Segment Band"]
        A["Activation Bar"]
        CF["Column Fit Mode"]
        N["Message Note"]
    end

    subgraph "Code Entity Space (render-sequence.mjs)"
        PX["participantX(index)"]
        LC["layout.colGap"]
        MY["message.y"]
        SF["segment.from / segment.to"]
        AF["activation.from / activation.to"]
        NM["note wrapping logic"]
        CFM["sequence.meta.column_fit"]
    end

    P --- PX
    P --- LC
    M --- MY
    S --- SF
    A --- AF
    N --- NM
    CF --- CFM
```

---

# Summary

The Sequence Renderer in `render-sequence.mjs` is a fully featured renderer that consumes the typed sequence JSON IR to produce scalable, visually consistent sequence diagrams. It carefully balances legacy coordinate stability with modern adaptive layout techniques, wraps and positions notes precisely, manages activation and segment visual bands, and renders a dynamic legend. Strong validation guarantees the integrity and readability of outputs. The renderer’s design is highly test-covered and integrates well with the rest of Archify’s Validate-Layout-Render infrastructure.

---

## Sources

- archify/renderers/sequence/render-sequence.mjs:1-115,25-50,54-104,130-195,400-470  
- test/sequence-column-fit.test.mjs:6-140  
- test/sequence-note-wrap.test.mjs:10-150  
- test/sequence-segment-labels.test.mjs:40-140  
- test/sequence-note-export-browser.test.mjs:10-110

---

# Page: Data Flow Renderer

# Data Flow Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/renderers/dataflow/README.md](archify/renderers/dataflow/README.md)
- [docs/gallery/artifacts/event-stream.dataflow.html](docs/gallery/artifacts/event-stream.dataflow.html)
- [docs/gallery/artifacts/product-analytics.dataflow.html](docs/gallery/artifacts/product-analytics.dataflow.html)
- [test/architecture-first-draft.test.mjs](test/architecture-first-draft.test.mjs)
- [test/dataflow-automatic-layout.test.mjs](test/dataflow-automatic-layout.test.mjs)
- [test/dataflow-first-draft-crossing.test.mjs](test/dataflow-first-draft-crossing.test.mjs)
- [test/erd-label-capacity.test.mjs](test/erd-label-capacity.test.mjs)
- [test/fixtures/dataflow-first-draft/README.md](test/fixtures/dataflow-first-draft/README.md)
- [test/fixtures/dataflow-first-draft/ml-features.dataflow.json](test/fixtures/dataflow-first-draft/ml-features.dataflow.json)
- [test/fixtures/workflow-first-draft/automatic-fanout.workflow.json](test/fixtures/workflow-first-draft/automatic-fanout.workflow.json)
- [test/vertical-extent-repair.test.mjs](test/vertical-extent-repair.test.mjs)

</details>



The Data Flow Renderer (`render-dataflow.mjs`) is responsible for generating diagrams that visualize the lifecycle of data as it moves through various processing stages. It employs a stage-based layout with fixed column centers and row-based vertical placement to ensure high readability for complex data pipelines [archify/renderers/dataflow/README.md:1-3]().

## System Overview and Data Flow

The renderer follows a standard Validate-Layout-Render lifecycle. It consumes a JSON IR specifically structured for data flows, calculates coordinates based on a predefined "layout budget," and injects the resulting SVG into the Archify HTML template [archify/renderers/dataflow/README.md:1-3]().

### Process Flow
1.  **Load & Validate**: The `loadDiagramWithBrandMarks` function retrieves the JSON input. The renderer then performs schema validation and custom layout validation via `validateDataflow()` [test/dataflow-automatic-layout.test.mjs:21-25]().
2.  **Coordinate Calculation**: Nodes are mapped to specific `(x, y)` coordinates using `stage` (column) and `row` (vertical) indices [archify/renderers/dataflow/README.md:62-63]().
3.  **Routing**: Data flows are routed between nodes using one of several routing presets (e.g., `straight`, `vertical-channel`) or explicit `via` points [archify/renderers/dataflow/README.md:69-70](). The renderer also includes logic for crossing avoidance and label placement optimization [archify/renderers/dataflow/README.md:90-117]().
4.  **SVG Generation**: Components, flows, and stage frames are converted into SVG elements and written to the output file [archify/renderers/dataflow/README.md:6-8]().

### Data Flow Code Entity Map
The following diagram bridges the natural language concepts of a data flow to the specific code entities in `render-dataflow.mjs`.

**Data Flow Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        S["Data Stage"]
        N["Data Asset / Node"]
        F["Data Flow / Edge"]
        P["PII / Classification"]
        CR["Crossing Avoidance"]
        LP["Label Placement"]
    end

    subgraph "Code Entity Space (render-dataflow.mjs)"
        S_CODE["diagram.stages"]
        N_CODE["diagram.nodes"]
        F_CODE["diagram.flows"]
        V_CODE["validateDataflow()"]
        L_CODE["layout.rowYs"]
        R_CODE["flow.route"]
        G_CODE["shared/geometry.mjs"]
    end

    S --> S_CODE
    N --> N_CODE
    F --> F_CODE
    N --> L_CODE
    F --> V_CODE
    P --> F_CODE
    CR --> G_CODE
    LP --> G_CODE
    F --> R_CODE
```
Sources: [archify/renderers/dataflow/README.md:29-32](), [archify/renderers/dataflow/README.md:62-63](), [archify/renderers/dataflow/README.md:69-70](), [archify/renderers/dataflow/README.md:90-117](), [test/dataflow-automatic-layout.test.mjs:3](), [test/dataflow-first-draft-crossing.test.mjs:9]()

## Layout Budget and Constraints

The renderer uses a fixed-grid approach to maintain visual consistency. The layout is structured around 2–5 stages (columns) and 5 fixed rows [archify/renderers/dataflow/README.md:62-63]().

| Constant | Value / Implementation |
| :--- | :--- |
| **Stages** | 2–5 stages; centers at `x = 100 + stage×215` |
| **Rows** | `y = 128, 242, 356, 470, 584` (plus `yOffset`) |
| **Default Node** | `112×58` |
| **ViewBox** | Omitted width fits all stage frames and nodes, with 24px right padding and a 480px minimum; height defaults to 720 and fits content in fully automatic showcase; schema minimum `[360, 360]` |
| **Node Spacing** | `≥10px` between any two nodes (checked across stages and rows) |
| **Flow Length** | `≥34px` between endpoints |
| **Legend Row** | `y = height − 36` |

Sources: [archify/renderers/dataflow/README.md:57-67]()

## Flow Routing Presets

The renderer determines the geometry of data flows based on the `route` property in the JSON IR.

*   **`straight`**: A direct path between nodes.
*   **`vertical-channel`**: Routes the flow through a specific `channelX` coordinate.
*   **`bottom-channel` / `top-channel`**: Routes the flow through a horizontal `channelY` below or above the nodes.
*   **`via`**: Uses an array of explicit `[x, y]` points provided in the JSON.
*   **`auto`**: Default behavior; calculates a midpoint elbow between nodes.

Sources: [archify/renderers/dataflow/README.md:69-70]()

## Implementation Details

### Node Placement Logic
Nodes are placed based on their `stage` and `row` properties. The renderer automatically adjusts node widths and heights in "showcase" quality profiles to ensure text readability and accommodate crowded incoming arrows, expanding vertically up to 104px high if needed [archify/renderers/dataflow/README.md:77-89]().

### Validation Logic
The `validate` command, when run against a dataflow diagram, performs rigorous checks to prevent unreadable diagrams. This includes:
*   **Overlap Detection**: Ensures nodes and labels do not collide [test/dataflow-automatic-layout.test.mjs:122-126]().
*   **Bound Checks**: Ensures nodes do not exceed the `viewBox` or overlap stage headers [test/vertical-extent-repair.test.mjs:73-89]().
*   **Text Fitting**: Estimates label width and checks sublabel/tag legibility [test/dataflow-automatic-layout.test.mjs:112-116]().
*   **Crossing Avoidance**: Automatically reroutes flows to avoid proper crossings, especially in "showcase" quality profiles [archify/renderers/dataflow/README.md:90-101](). If a route is explicitly pinned (e.g., `route: 'straight'`), the crossing diagnostic will be reported if a collision occurs [test/dataflow-first-draft-crossing.test.mjs:113-121]().
*   **Label Placement**: Optimizes label placement to avoid collisions with nodes and other routes, including wrapping text to two rows if necessary [archify/renderers/dataflow/README.md:108-117]().

### PII and Security Visualization
The renderer supports `classification` for flows to indicate sensitivity or governance context (e.g., `PII touch`, `non-PII`). The `security` variant is used for flows related to PII, policy, consent, access-control, or restricted joins, providing a visual cue for sensitive data [archify/renderers/dataflow/README.md:136-138]().

**Data Flow Component Interaction**
```mermaid
sequenceDiagram
    participant CLI as archify/bin/archify.mjs
    participant R as render-dataflow.mjs
    participant G as shared/geometry.mjs
    participant T as shared/text-fit.mjs

    CLI->>R: "validate dataflow input.json"
    R->>R: Load JSON IR
    R->>R: validateDataflow()
    Note over R: Calculate node positions (stage/row)
    R->>G: Check for rectsOverlap()
    R->>G: Check for properSegmentIntersection() (crossing avoidance)
    R->>T: Check label capacity and text wrapping
    R->>R: Route flows (auto, straight, channel, via)
    R->>R: Optimize label placement
    CLI->>R: "render dataflow input.json output.html"
    R->>R: Generate SVG
    R->>CLI: Output HTML with embedded SVG
```
Sources: [archify/renderers/dataflow/README.md:6-8](), [archify/renderers/dataflow/README.md:90-117](), [archify/renderers/dataflow/README.md:136-138](), [test/dataflow-automatic-layout.test.mjs:21-25](), [test/dataflow-first-draft-crossing.test.mjs:38-49]()

## Dataflow Schema Reference

The schema defines the structure for `nodes`, `stages`, and `flows`.

| Property | Type | Description |
| :--- | :--- | :--- |
| `stages` | `array` | 2–5 objects with a `label`. Defines column headers. |
| `nodes` | `array` | Requires `id`, `type`, `label`, `stage`, and `row`. |
| `flows` | `array` | Requires `from`, `to`, and `label`. Supports `variant` and `route`. |
| `classification`| `string` | Optional sensitivity label (e.g., "PII touch"). |

Sources: [archify/renderers/dataflow/README.md:29-32](), [archify/renderers/dataflow/README.md:136-137]()

---

# Page: Lifecycle Renderer

# Lifecycle Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/examples/agent-run.lifecycle.json](archify/examples/agent-run.lifecycle.json)
- [archify/renderers/architecture/labels.mjs](archify/renderers/architecture/labels.mjs)
- [archify/renderers/architecture/render-architecture.mjs](archify/renderers/architecture/render-architecture.mjs)
- [archify/renderers/dataflow/render-dataflow.mjs](archify/renderers/dataflow/render-dataflow.mjs)
- [archify/renderers/lifecycle/README.md](archify/renderers/lifecycle/README.md)
- [archify/renderers/lifecycle/render-lifecycle.mjs](archify/renderers/lifecycle/render-lifecycle.mjs)
- [archify/renderers/shared/geometry.mjs](archify/renderers/shared/geometry.mjs)
- [archify/renderers/shared/route-quality.mjs](archify/renderers/shared/route-quality.mjs)
- [archify/renderers/workflow/render-workflow.mjs](archify/renderers/workflow/render-workflow.mjs)
- [archify/scripts/check-render-output.mjs](archify/scripts/check-render-output.mjs)
- [test/lifecycle-layout.test.mjs](test/lifecycle-layout.test.mjs)

</details>



The Lifecycle Renderer ([archify/renderers/lifecycle/render-lifecycle.mjs:19-24]()) processes `diagram_type: "lifecycle"` JSON IR into interactive HTML. It is designed to visualize state machines, agentic loops, and process lifecycles using a rigid three-band layout that enforces a "happy path" rail while allowing for complex recovery and terminal logic.

### 1. Three-Band Layout Architecture

The renderer uses a fixed vertical budget to organize states into semantic bands. This structure ensures that the primary lifecycle (the "Phase" band) remains distinct from interruptions and terminal outcomes.

| Band | Lane ID | Role | Vertical Position (`y`) | Column Centers (`x`) |
| :--- | :--- | :--- | :--- | :--- |
| **Phase** | `main` | Primary lifecycle rail. | `126` | 94, 248, 402, 556, 710 |
| **Event** | any other id | Interruptions, recovery, loops. | `278` | 402, 556, 710 |
| **Outcome** | `terminal` | Final exits (success/failure). | `450` | 402, 556, 710 |

Sources: [archify/renderers/lifecycle/render-lifecycle.mjs:50-63](), [archify/renderers/lifecycle/README.md:57-62]()

#### Lane Semantics
Lane IDs in the Lifecycle renderer are semantic and reserved, dictating the rendering logic via the `bandFor(lane)` function:
- **`main`**: Required. Maps to the top `phase` band. A lifecycle diagram must contain exactly one `main` lane. [archify/renderers/lifecycle/render-lifecycle.mjs:109-110]()
- **`terminal`**: Maps to the bottom `outcome` band. [archify/renderers/lifecycle/render-lifecycle.mjs:111]()
- **Generic IDs**: All other lane IDs (e.g., `waiting`, `exceptions`) share the middle `event` band. [archify/renderers/lifecycle/render-lifecycle.mjs:112]()

### 2. State and Transition Entities

The renderer maps JSON state types to specific CSS semantic classes to provide visual cues about the nature of the lifecycle step.

#### State Type Mapping
| State Type | CSS Class | Semantic Role |
| :--- | :--- | :--- |
| `start` | `.c-frontend` | Entry points |
| `active` | `.c-frontend` | Processing / Work |
| `waiting` | `.c-cloud` | External pauses / Human-in-the-loop |
| `decision` | `.c-database` | Quality gates / Branches |
| `success` | `.c-backend` | Positive terminal state |
| `failure` | `.c-security` | Error / Negative terminal state |
| `neutral` | `.c-external` | Neutral state |
| `external` | `.c-external` | External system |

Sources: [archify/renderers/lifecycle/render-lifecycle.mjs:44-47](), [archify/renderers/lifecycle/render-lifecycle.mjs:53-56]()

#### Diagram: IR to Code Entity Mapping
This diagram shows how the `states` and `transitions` defined in the JSON IR are processed by the internal measurement and validation functions.

```mermaid
graph TD
    subgraph "JSON_IR_[agent-run.lifecycle.json]"
        J_States["states[]"]
        J_Transitions["transitions[]"]
        J_MainPath["mainPath[]"]
    end

    subgraph "Code_Entities_[render-lifecycle.mjs]"
        L_Load["loadDiagramWithBrandMarks()"]
        S_States["states (Map)"]
        S_Transitions["transitions (Array)"]
        S_MainPath["mainPath (Array)"]
        S_SpineIndex["spineIndex (Map)"]
        F_ValidateStructure["validateStructure()"]
        F_PreferredWidth["preferredWidth(state)"]
        F_Fonts["fonts(state, width)"]
        R_TypeClass["typeClass{}"]
        R_TextClass["textClass{}"]
        F_Depth["depthOf(id)"]
        F_SpineEdges["spineEdges (Map)"]
    end

    L_Load --> J_States
    L_Load --> J_Transitions
    L_Load --> J_MainPath

    J_States --> S_States
    J_Transitions --> S_Transitions
    J_MainPath --> S_MainPath

    S_MainPath --> S_SpineIndex
    S_States --> F_PreferredWidth
    S_States --> F_Fonts
    S_States --> R_TypeClass
    S_States --> R_TextClass
    S_States --> F_Depth

    S_Transitions --> F_SpineEdges

    S_States & S_Transitions & S_MainPath --> F_ValidateStructure

    F_ValidateStructure -- "Problems" --> D_Throw["throwDiagnosticProblems()"]
```
Sources: [archify/renderers/lifecycle/render-lifecycle.mjs:5-6](), [archify/renderers/lifecycle/render-lifecycle.mjs:19-24](), [archify/renderers/lifecycle/render-lifecycle.mjs:44-47](), [archify/renderers/lifecycle/render-lifecycle.mjs:53-56](), [archify/renderers/lifecycle/render-lifecycle.mjs:58-63](), [archify/renderers/lifecycle/render-lifecycle.mjs:65-73](), [archify/renderers/lifecycle/render-lifecycle.mjs:75-89](), [archify/renderers/lifecycle/render-lifecycle.mjs:107-116](), [archify/renderers/lifecycle/render-lifecycle.mjs:125-142]()

### 3. Transition Routing and Geometry

The renderer supports several routing presets via the `route` property in the `transitions` array.

- **`straight`**: A direct point-to-point line.
- **`drop`**: Bends at `channelY`, defaulting to the vertical midpoint.
- **`bottom-channel` / `top-channel` / `right-channel` / `left-channel`**: Forces the route through a horizontal or vertical channel.
- **`via`**: Allows explicit coordinate overrides for complex paths. [archify/examples/agent-run.lifecycle.json:37-40]()
- **`auto`**: Default routing.

#### Corner Smoothing
All multi-segment paths are processed by the `roundedPath` utility from `../shared/geometry.mjs` to ensure consistent rounded corners. The `CORNER` property (default 12, `0` for sharp bends) can be tuned per transition.
Sources: [archify/renderers/lifecycle/render-lifecycle.mjs:35](), [archify/renderers/lifecycle/README.md:78-82]()

### 4. Layout Budget and Constraints

The Lifecycle renderer enforces strict layout rules, often referenced in `test/lifecycle-layout.test.mjs` ([archify/test/lifecycle-layout.test.mjs:1-3]()), to prevent diagram clutter:
- **Vertical Clearance**: The `viewBox` height must be at least `566px` to accommodate the fixed bands and legend. [archify/renderers/lifecycle/render-lifecycle.mjs:147-149]()
- **State Spacing**: A minimum spacing is required between any two states, checked via `rectsOverlap`. [archify/renderers/lifecycle/render-lifecycle.mjs:11]()
- **Horizontal Bounds**: States must remain within a `32px` margin of the `viewBox` width. [archify/renderers/lifecycle/render-lifecycle.mjs:176-178]()
- **Vertical Bounds**: States must remain within the lifecycle area, ending before the legend baseline. [archify/renderers/lifecycle/render-lifecycle.mjs:179-181]()
- **Transition Length**: Transitions must be at least `32px` between endpoints.
- **Transition Overlap**: Unrelated transitions overlapping for at least `8px` are warned in `standard` quality profile and fail in `showcase`.
- **Route Segment Length**: Any route segment below `8px` and any interior turn segment below `16px` are rejected in `showcase`.

Sources: [archify/renderers/lifecycle/render-lifecycle.mjs:141-183](), [archify/renderers/lifecycle/README.md:71-77](), [archify/renderers/lifecycle/README.md:104]()

#### Diagram: Coordinate Calculation Flow
How `render-lifecycle.mjs` calculates the final SVG coordinates for a state based on its lane and column.

```mermaid
graph LR
    InputState["State { id, type, label, sublabel, tag, step, width, height }"] --> F_PreferredWidth["preferredWidth(state)"]
    InputState --> F_Fonts["fonts(state, width)"]
    InputState --> S_States["states (Map)"]

    S_States --> F_Depth["depthOf(id)"]
    S_States --> S_SpineIndex["spineIndex (Map)"]
    S_States --> F_OnSpine["onSpine(id)"]

    subgraph "Layout Calculation"
        F_Depth -- "determines row" --> RowAssignment["Assign to Row (0, 1, 2...)"]
        S_SpineIndex -- "determines column for mainPath" --> ColumnAssignment["Assign to Column"]
        F_OnSpine -- "influences column and row" --> ColumnAssignment

        RowAssignment --> Y_Coord["Calculate Y-coordinate (based on row and STATE_H)"]
        ColumnAssignment --> X_Coord["Calculate X-coordinate (based on column, STATE_MIN_W, MARGIN_X)"]
    end

    Y_Coord & X_Coord --> MeasuredState["State { x, y, width, height, cx, cy }"]
```
Sources: [archify/renderers/lifecycle/render-lifecycle.mjs:26-31](), [archify/renderers/lifecycle/render-lifecycle.mjs:58-63](), [archify/renderers/lifecycle/render-lifecycle.mjs:65-73](), [archify/renderers/lifecycle/render-lifecycle.mjs:75-89](), [archify/renderers/lifecycle/render-lifecycle.mjs:125-142]()

### 5. Reference Example: Agent Run

The `agent-run.lifecycle.json` file ([archify/examples/agent-run.lifecycle.json:1-55]()) serves as the canonical implementation. It demonstrates:
1.  **Phase Rail**: The `queued` → `planning` → `executing` → `reviewing` → `completed` sequence in the `main` lane. [archify/examples/agent-run.lifecycle.json:10]()
2.  **Interruption**: The `approval` and `blocked` states in the `waiting` lane. [archify/examples/agent-run.lifecycle.json:17](), [archify/examples/agent-run.lifecycle.json:19]()
3.  **Terminal Exits**: The `cancelled` and `expired` states in the `failure` lane. [archify/examples/agent-run.lifecycle.json:20](), [archify/examples/agent-run.lifecycle.json:21]()
4.  **Complex Routing**: Using `via` points for the `failed-retry` loop to avoid overlapping the main rail. [archify/examples/agent-run.lifecycle.json:32]()

Sources: [archify/examples/agent-run.lifecycle.json:1-55](), [archify/renderers/lifecycle/render-lifecycle.mjs:19-24]()

---

# Page: ERD and Class Renderers

# 3.6 ERD and Class Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/renderers/class/README.md](archify/renderers/class/README.md)
- [archify/renderers/class/render-class.mjs](archify/renderers/class/render-class.mjs)
- [archify/renderers/erd/README.md](archify/renderers/erd/README.md)
- [archify/renderers/erd/grid.mjs](archify/renderers/erd/grid.mjs)
- [archify/renderers/erd/render-erd.mjs](archify/renderers/erd/render-erd.mjs)
- [archify/renderers/shared/legend.mjs](archify/renderers/shared/legend.mjs)
- [docs/evidence/class-bus-routing/README.md](docs/evidence/class-bus-routing/README.md)
- [docs/evidence/class-bus-routing/empty-via-followup.json](docs/evidence/class-bus-routing/empty-via-followup.json)
- [docs/specs/class-bus-routing-validation.md](docs/specs/class-bus-routing-validation.md)
- [test/class-bus-routing.test.mjs](test/class-bus-routing.test.mjs)
- [test/class-first-draft-layout.test.mjs](test/class-first-draft-layout.test.mjs)
- [test/class-motion-browser.test.mjs](test/class-motion-browser.test.mjs)
- [test/erd-first-draft-layout.test.mjs](test/erd-first-draft-layout.test.mjs)
- [test/erd-rendering.test.mjs](test/erd-rendering.test.mjs)
- [test/fixtures/class-first-draft/README.md](test/fixtures/class-first-draft/README.md)
- [test/fixtures/class-first-draft/notifications.class.json](test/fixtures/class-first-draft/notifications.class.json)
- [test/fixtures/class-first-draft/repository.class.json](test/fixtures/class-first-draft/repository.class.json)
- [test/fixtures/class-first-draft/shapes.class.json](test/fixtures/class-first-draft/shapes.class.json)
- [test/fixtures/erd-first-draft/README.md](test/fixtures/erd-first-draft/README.md)
- [test/fixtures/erd-first-draft/blog.erd.json](test/fixtures/erd-first-draft/blog.erd.json)
- [test/fixtures/erd-first-draft/shop.erd.json](test/fixtures/erd-first-draft/shop.erd.json)
- [test/fixtures/erd-first-draft/warehouse.erd.json](test/fixtures/erd-first-draft/warehouse.erd.json)
- [test/helpers/route-hugs.mjs](test/helpers/route-hugs.mjs)
- [test/legend-contract.test.mjs](test/legend-contract.test.mjs)

</details>



This section documents the Entity-Relationship Diagram (ERD) and Class diagram renderers within Archify, focusing on their implementation using `render-erd.mjs` and `render-class.mjs`, the shared grid placement module `grid.mjs`, and their shared legend contract. These renderers convert typed JSON Intermediate Representations (IR) into high-quality visual SVG outputs following precise layout and routing logic for rows, columns, entities, fields, relationship cardinalities, class boxes, and animated routing.

---

## Overview

- **Purpose:** Render ERD and Class diagrams from typed JSON IR to interactive, viewable HTML+SVG artifacts that embed embedded legends, semantic roles, orthogonal routing, and motion animations.
- **Key Files:**
  - `render-erd.mjs` — ERD rendering logic including entities, fields, relationship cardinality notation, and label capacity.
  - `grid.mjs` — Shared spatial grid placement and sizing contract for tabular layout.
  - `render-class.mjs` — Class diagram rendering with detailed class boxes, member wrapping, UML relationship notation, bus-based routing, and trace animation.
  - `legend.mjs` — Shared legend rendering, measurement, and contract used by both renderers.
- **Rendering Model:** Both renderers employ a Validate-Layout-Render pipeline, rely on banded grid layouts, and share orthogonal routing infrastructure from the `architecture/routing.mjs` module.
- **Legacy and Extensions:** ERD places strict cardinality glyphs and key badges with semantics (pk, fk, uk), while Class renderer manages class member wrapping, visibility glyphs, method parameter indenting, subtyping hierarchy buses, and motion tracing.
- **Legend Contract:** Both renderers use a consistent legend API to define, measure, and render semantic categories interactively.

---

## 1. ERD Renderer (`render-erd.mjs`)

### Input and Data Model

- The ERD JSON schema represents an ER diagram with entities (tables), each having attributes (fields), and relationships declaring cardinalities with crow's foot notation.
- Each entity must have a `label` (table name), rows and columns for grid placement, attributes with optional `key` roles (`pk`, `fk`, `uk`), and relationships with `from`, `to`, `fromCardinality`, `toCardinality`, and optional labels.
- Relationship cardinalities specify maximum and minimum multiplicities (`one`, `many`, optionality), and dash/dot styles distinguish identifying vs non-identifying relationships.

### Grid Layout

- The ERD employs a **banded grid layout** from `erd/grid.mjs`. This grid manages columns, rows, and band heights based on entity sizes.
- Entities are placed strictly by their `row` and `col` values unless absolute `pos` attributes override.
- The grid contrives column widths as the widest entity and row heights as the tallest entity in that band.
- Half-column placement centers entities between adjacent columns.
- Gap widths can widen dynamically to accommodate relationship labels to avoid collisions.

### Measurement and Key Badges

- Entities have computed widths resolved via `resolvedEntityWidth(entity, grid)` with defaults as per grid config.
- Heights tie to attribute counts using `entityHeight(entity, grid)` ensuring row heights and header bands line up perfectly.
- Attributes can carry multiple keys, drawn as **badges** (e.g., primary key, foreign key) rendered with specific badge widths and gaps. The key roles contribute to a dedicated key column width per entity.
- Relationship labels are carefully measured with fonts set at 9px and advanced clipping and clearance enforced.

### Routing

- Relationships are routed orthogonally using the shared `createRouter()` API from `architecture/routing.mjs`.
- **Endpoint sides** prioritize horizontal left/right ports when entities align side-by-side, and top/bottom ports when stacked vertically.
- Endpoint port spacing caps at 24 units, accommodating visual crow's foot glyphs without overlap.
- Shared corridors of relationships bundle into a **bus line** trunk with branches to endpoints, reducing clutter and visual complexity.
- Entity boxes are treated as opaque obstacles preventing route crossings through them. Routes detour when blocked.
- Author-supplied routes, label positions, and routes keep priority and override automatic ones.

### Legend

- The renderer creates and validates a legend of relationship key roles, badges, and relation types through `shared/legend.mjs`.
- Legend entries can be hidden or dynamically sized to prevent label overflow or vertical clipping.
- The legend is interactive to highlight entity keys.

### Diagnostics

- The ERD renderer emits semantic and geometric diagnostics for:
  - Unknown entities or attributes in relationships.
  - Duplicate attribute names.
  - Overlapping entity boxes.
  - Label overflow beyond entity widths.
  - Layout marker spacing issues.

### Summary Diagram: ERD Renderer Data Flow and Components

```mermaid
graph LR
  subgraph ERD Renderer (render-erd.mjs)
    ERD_JSON[JSON IR: entities, attributes, relationships]
    GridModule[erd/grid.mjs: bandedLayout, resolvedEntityWidth]
    LayoutCalc[Entity Height & Width Measurement]
    Routing[Orthogonal Router (routing.mjs)]
    KeyBadges[Key Badge Measurement & Rendering]
    RelationshipLabels[Relationship Label Layout]
    Legend[Legend Contract (shared/legend.mjs)]
    SvgRender[SVG Output with Entities, Relationships, Labels]
    Diagnostics[Diagnostics & Validation]
  end

  ERD_JSON --> GridModule
  GridModule --> LayoutCalc
  LayoutCalc --> Routing
  ERD_JSON --> KeyBadges
  Routing --> RelationshipLabels
  RelationshipLabels --> SvgRender
  KeyBadges --> SvgRender
  Legend --> SvgRender
  SvgRender --> Diagnostics
```

---

## 2. Grid Module (`erd/grid.mjs`)

### Responsibility

- Defines banded grid placement logic shared by ERD and Class renderers.
- Provides default grid configuration constants: origin, gapX/gapY, entity width, header height, row height.
- Functions compute:
  - Column X positions and widths based on widest entity in the column.
  - Row Y positions and heights based on tallest entity in the row.
  - Entity heights as header + row bands times attribute counts.
- Supports half-column placement centering.
- Validates entity grid positions and uniqueness.
- Interfaces consistently with renderers for measurement and placement.

### Key Functions

- `erGridLayout(er)` — Extract defined or defaults grid config from diagram JSON.
- `resolvedEntityWidth(entity, grid)` — Calculate entity width defaulting if omitted.
- `entityHeight(entity, grid)` — Calculate entity height based on attribute count.
- `bandedLayout(entities, grid, { columnGaps })` — Calculate absolute positions for all entities in grid.
- `resolveEntityPos(entity, grid, bands)` — Return [x, y] for entity using either absolute position or grid coordinates.
- `validateErGridPlacement(er, grid, bands, problems)` — Collect placement errors such as overlapping grid cells or missing positions.

---

## 3. Class Renderer (`render-class.mjs`)

### Input and Data Model

- Diagram JSON has `diagram_type: "class"` with `types` (classes, interfaces, enums, records) each with `row`/`col` (or absolute `pos`), `label`, optional `sublabel`, `attributes`, and `methods`.
- Each type has a `kind` defining color and UML semantics:
  - class, abstract, interface, enum, record.
- Members include visibility (`public`, `protected`, `package`, `private`), static and abstract flags.
- Relationships have kinds with standard UML notations: dependency, association, inheritance, realization, composition, aggregation.

### Layout and Measurement

- Uses the shared `erd/grid.mjs` banded grid layout but with wider gaps (gapX=128, gapY=84) to fit more complex labels and markers.
- Types have a minimum width (180px) and max width (300px), wrapping members as needed.
- Members wrap intelligently with indentation for method parameters and return values.
- Visibility glyphs (`+`, `#`, `-`, `~`) render left of member names.
- Members are rendered in monospace font with tight measurement for truncation prevention.
- Headers support *stereotypes* like `«interface»` and `«abstract»`.
- Types can have authored position or grid-based placement.

### Routing

- Uses orthogonal routing for relationships, sharing routing engine with ERD but adapted for UML arrowheads and dashed or solid lines.
- Supports **hierarchy buses** for multiple inheritance or realization edges collected into a single trunk with horizontal bus and branches, improving clarity.
- Bus routing enforces lane spacing, marker sharing, and fallback conditions if conflicts or overlaps occur.
- Visual motion tracing (`meta.animation = 'trace'`) lets users track relationship direction and flow with animated tokens on routes.
- Relationship edges carry a `data-motion-path` attribute for animation binding.

### Legend

- Shares legend contracts with ERD.
- Legend entries list relationship kinds, used colors, and interactive highlights.
- Supports hiding, label adjustment, and size constraint diagnostics.

### Diagnostics

- Checks for semantic errors such as realization-target mismatches or inheritance cycles.
- Validates geometry constraints, label fitting, marker spacing, and route crossings.
- Validates that authored inputs remain authoritative despite bus routing.

### Summary Diagram: Class Renderer Data Flow and Components

```mermaid
graph LR
  subgraph Class Renderer (render-class.mjs)
    Class_JSON[JSON IR: types, relationships]
    GridModule[erd/grid.mjs: bandedLayout, resolveEntityPos]
    MemberLayout[Member Text Wrapping, Visibility Glyphs]
    Routing[Orthogonal Router with Bus Routing]
    Motion[Trace Animation & MotionGovernor]
    Legend[Legend Contract (shared/legend.mjs)]
    SvgRender[SVG Output: Class Boxes, Relationships, Labels]
    Diagnostics[Semantic & Layout Diagnostics]
  end

  Class_JSON --> GridModule
  GridModule --> MemberLayout
  MemberLayout --> Routing
  Routing --> Motion
  Motion --> SvgRender
  Legend --> SvgRender
  SvgRender --> Diagnostics
```

---

## 4. Shared Legend Contract (`shared/legend.mjs`)

- Manages legend entry resolution, measurement, and rendering.
- Accepts legend config and catalog to return entries visible per diagram.
- Legend entries are sized considering font size, swatch icon width, interactive badges, and trailing spacing.
- Offers footprint calculation for auto-layout sizing and SVG coordinate computation.
- Checks for label overflow (too wide or vertical clipping) and throws structured diagnostics.
- Computes legend obstacles to avoid route or label overlaps.
- Supports multiple renderers with a uniform contract ensuring consistency in legend presentation.

---

## 5. Interplay and Data Flow Summary

The ERD and Class renderers leverage the **banded grid system** from `grid.mjs` to place entities/types on a rectangular matrix ensuring alignment and spacing stability. Both employ the orthogonal router from the architecture family for routing relationships, augmented by ERD-specific layout constraints (crow's foot notation, endpoint spacing) and Class-specific features (bus routing, member wrapping, animated flows).

Both renderers use the **shared legend system**, receiving catalog entries by semantic kind and controlling visibility and layout to produce a consistent, interactive legend with token badges.

The renderers emit SVG with embedded metadata and detailed layout reports enabling interoperability with the client viewer runtime for interactions, dynamic highlighting, and motion animation.

---

## 6. Mermaid Diagrams: ERD and Class Renderers in Archify Codebase

### Diagram 1: Natural Language Concepts to ERD Render-erd.mjs Code Entities

```mermaid
graph TD
  NL_Entities["Entities (Tables, Rows, Columns, Attributes)"]
  NL_Relationships["Relationships (Cardinality, Labels, Keys)"]
  NL_Cardinality["Cardinality Glyphs (One, Many, Optional)"]
  NL_KeyBadges["Key Badges (PK, FK, UK)"]
  NL_Layout["Grid Layout & Placement"]
  NL_Routing["Orthogonal Routing with Buses"]
  NL_Legend["Semantic Legend"]

  ERD_Render["render-erd.mjs"]
  Grid_Module["grid.mjs"]
  Legend_Module["shared/legend.mjs"]
  Router["routing.mjs"]

  NL_Entities --> ERD_Render
  NL_Relationships --> ERD_Render
  NL_Cardinality --> ERD_Render
  NL_KeyBadges --> ERD_Render
  NL_Layout --> Grid_Module
  ERD_Render --> Grid_Module
  ERD_Render --> Router
  ERD_Render --> Legend_Module
  Router --> ERD_Render
  Legend_Module --> ERD_Render
```

### Diagram 2: Natural Language Concepts to Class Render-class.mjs Code Entities

```mermaid
graph TD
  NL_Types["Types (Class, Interface, Enum, Record)"]
  NL_Members["Attributes & Methods (Visibility, Static, Abstract)"]
  NL_Relationships["Relationships (Inheritance, Realization, Dependency)"]
  NL_Layout["Grid Layout & Member Wrapping"]
  NL_BusRouting["Bus Routing & Trace Animation"]
  NL_Legend["Semantic Legend"]

  Class_Render["render-class.mjs"]
  Grid_Module["grid.mjs"]
  Legend_Module["shared/legend.mjs"]
  Router["routing.mjs"]
  Motion["MotionGovernor"]

  NL_Types --> Class_Render
  NL_Members --> Class_Render
  NL_Relationships --> Class_Render
  NL_Layout --> Grid_Module
  Class_Render --> Grid_Module
  Class_Render --> Router
  Router --> Class_Render
  Class_Render --> Legend_Module
  Class_Render --> Motion
  Legend_Module --> Class_Render
```

---

## 7. Key Functions and Classes in Detail

| File                          | Key Symbol                  | Description                                                                                 | Lines                       |
|-------------------------------|-----------------------------|---------------------------------------------------------------------------------------------|-----------------------------|
| `archify/renderers/erd/render-erd.mjs`      | `erGridLayout(er)`            | Entry to compute banded grid layout from ERD diagram IR                                    | 24-34                      |
|                               | `keyRoles(attribute)`          | Extracts unique key roles (`pk`, `fk`, `uk`) from an attribute                             | 97-101                    |
|                               | `keyColumnWidth(entity)`       | Computes width required by key badge column for an entity                                 | 112-117                   |
|                               | Relationship routing + rendering | Manages orthogonal routing, route bundles (buses), cardinality glyph positioning           | 53-102 (import calls), 150+|
| `archify/renderers/erd/grid.mjs`             | `bandedLayout(entities, grid)` | Core grid-band layout calculation of x,y positions, widths, and heights                    | 61-100                    |
|                               | `resolveEntityPos(entity, grid, bands)` | Returns absolute position of entity in banded grid or `pos` override                      | 102-120                   |
|                               | `validateErGridPlacement(er, grid, bands)` | Validates correct grid placement and uniqueness                                           | 122-146                   |
| `archify/renderers/class/render-class.mjs` | `memberText wrapping`           | Wrapped member text with indentation, parameter wrap                                     | 140-185                   |
|                               | Bus routing and fallback logic | Automatic hierarchy buses, fallback on conflicts                                          | 80-140 (in tests), rendering logic presumed in lines 1-1000 approx.        |
|                               | Motion animation logic          | Controls trace animations and edge motion path metadata                                   | 20-60, 100+ (import and usage) |
| `archify/renderers/shared/legend.mjs`       | `resolveLegend(config, catalog)` | Produces legend entries based on diagram visibility and mode                             | 35-53                     |
|                               | `measureLegend(entries, {x, width, fontSize, ...})` | Measures legend layout and checks for overflow                                           | 110-173                   |

---

## 8. Integration and Validation

- Both renderers support running in CLI mode with `--layout-json` to emit layout data instead of SVG.
- Validation tightly coupled with schema JSON validation and layout checks, emitting structured diagnostics on key issues.
- The test suite covers first-draft layouts, complexity handling, routing correctness, label clearance, legend conformance, and motion playback.
- Browser-based tests verify motion correctness and SVG export stability.

---

## Summary Table: Features Compared

| Feature                          | ERD Renderer (`render-erd.mjs`)                     | Class Renderer (`render-class.mjs`)                      |
|---------------------------------|----------------------------------------------------|----------------------------------------------------------|
| Diagram Type                    | ERD (entities, attributes, cardinality)            | UML Class (types, members, relationships)                |
| Grid Layout                    | Banded grid with strict row/col + half-cols         | Banded grid with wider gaps, member text wrapping        |
| Relationship Notations           | Crow's foot, optionality circles, identifying lines | UML arcs: inheritance, realization, dependency, composition |
| Key Role Badges                 | Yes (PK, FK, UK badges per attribute)                | No badges but visibility glyphs in members               |
| Member Text Wrapping            | N/A                                                | Wrapped with indentation & parameter breaks              |
| Routing                        | Orthogonal with endpoint side, bus routing trunks | Orthogonal with bus routing for hierarchies, fallback     |
| Collision & Flow Diagnostics    | Yes                                                | Yes                                                      |
| Legend                         | Relationship kinds, key badges                      | Relationship kinds, UML relationship styles              |
| Animated Motion & Trace         | No                                                 | Yes (`meta.animation = "trace"`)                          |
| Interaction                   | Semantic passport, legend highlight                 | Semantic lens, focus, route probe, trace animation       |
| CLI Entry                     | `node render-erd.mjs input.erd.json output.html`    | `node render-class.mjs input.class.json output.html`     |

---

# References & Sources

- `archify/renderers/erd/render-erd.mjs:1-173`  
- `archify/renderers/erd/grid.mjs:1-146`  
- `archify/renderers/class/render-class.mjs:1-185`  
- `archify/renderers/shared/legend.mjs:1-177`  
- `test/erd-rendering.test.mjs:1-152`  
- `test/class-bus-routing.test.mjs:1-140`  
- `test/class-motion-browser.test.mjs:1-120`  
- `test/class-first-draft-layout.test.mjs:1-106`  

---

This technical summary delivers the comprehensive architecture and workflow for the ERD and Class diagram renderers in Archify, showing their shared grid usage, routing strategies, legend contracts, and domain-specific enhancements.

---

# Page: Tree, Timeline and Waterfall Renderers

# Tree, Timeline and Waterfall Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/examples/archify-dev-activity.timeline.json](archify/examples/archify-dev-activity.timeline.json)
- [archify/examples/archify-repository.tree.json](archify/examples/archify-repository.tree.json)
- [archify/examples/checkout-request.waterfall.json](archify/examples/checkout-request.waterfall.json)
- [archify/examples/class-payment-processors-rendered.html](archify/examples/class-payment-processors-rendered.html)
- [archify/examples/timeline-archify-dev-activity-rendered.html](archify/examples/timeline-archify-dev-activity-rendered.html)
- [archify/examples/timeline-payment-incident-rendered.html](archify/examples/timeline-payment-incident-rendered.html)
- [archify/examples/tree-archify-repository-rendered.html](archify/examples/tree-archify-repository-rendered.html)
- [archify/examples/tree-payment-platform-rendered.html](archify/examples/tree-payment-platform-rendered.html)
- [archify/examples/waterfall-checkout-request-rendered.html](archify/examples/waterfall-checkout-request-rendered.html)
- [archify/examples/waterfall-example-rebuild-rendered.html](archify/examples/waterfall-example-rebuild-rendered.html)
- [archify/renderers/timeline/render-timeline.mjs](archify/renderers/timeline/render-timeline.mjs)
- [archify/renderers/tree/README.md](archify/renderers/tree/README.md)
- [archify/renderers/tree/render-tree.mjs](archify/renderers/tree/render-tree.mjs)
- [archify/renderers/waterfall/README.md](archify/renderers/waterfall/README.md)
- [archify/renderers/waterfall/render-waterfall.mjs](archify/renderers/waterfall/render-waterfall.mjs)
- [examples/class-payment-processors-rendered.html](examples/class-payment-processors-rendered.html)
- [examples/timeline-archify-dev-activity-rendered.html](examples/timeline-archify-dev-activity-rendered.html)
- [examples/timeline-payment-incident-rendered.html](examples/timeline-payment-incident-rendered.html)
- [examples/tree-archify-repository-rendered.html](examples/tree-archify-repository-rendered.html)
- [examples/tree-payment-platform-rendered.html](examples/tree-payment-platform-rendered.html)
- [examples/waterfall-checkout-request-rendered.html](examples/waterfall-checkout-request-rendered.html)
- [examples/waterfall-example-rebuild-rendered.html](examples/waterfall-example-rebuild-rendered.html)
- [test/timeline-rendering.test.mjs](test/timeline-rendering.test.mjs)
- [test/waterfall-rendering.test.mjs](test/waterfall-rendering.test.mjs)

</details>



This page details the implementation, schemas, examples, and tests for three specialized renderers: `render-tree.mjs` for hierarchical structures, `render-timeline.mjs` for events on a time axis, and `render-waterfall.mjs` for visualizing request latency spans. These renderers provide distinct visual representations tailored to their respective data types.

## Waterfall Renderer

The Waterfall renderer (`render-waterfall.mjs`) visualizes request latency spans, showing the start, end, and duration of various operations, often with parent-child relationships.

### Waterfall Schema

The input JSON for the Waterfall renderer defines a collection of `spans`, each representing an operation.

```json
// Simplified schema for Waterfall diagrams
{
  "type": "object",
  "properties": {
    "meta": { /* ... metadata properties ... */ },
    "spans": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "id": { "type": "string" },
          "name": { "type": "string" },
          "start": { "type": "number" },
          "end": { "type": "number", "optional": true },
          "duration": { "type": "number", "optional": true },
          "parent": { "type": "string", "optional": true },
          "status": { "type": "string", "enum": ["ok", "incomplete", "error"], "optional": true }
        },
        "required": ["id", "name", "start"]
      }
    }
  },
  "required": ["spans"]
}
```

Each `span` object has the following properties:
*   `id`: A unique identifier for the span.
*   `name`: The display name of the span.
*   `start`: The start time of the span.
*   `end`: (Optional) The end time of the span. If not provided, `duration` must be.
*   `duration`: (Optional) The duration of the span. If not provided, `end` must be.
*   `parent`: (Optional) The `id` of a parent span, establishing a hierarchical relationship.
*   `status`: (Optional) The status of the span, affecting its visual representation (e.g., "incomplete" for open-ended spans).

### Waterfall Implementation Details

The `render-waterfall.mjs` script processes the input JSON to calculate layout and render the SVG.

#### Data Flow and Validation

1.  **Load Diagram**: The `loadDiagram` function from `../shared/cli.mjs` loads the input JSON and performs initial setup [archify/renderers/waterfall/render-waterfall.mjs:9-13]().
2.  **Timing Checks**: The renderer performs extensive validation on the `spans` data to ensure consistency and prevent invalid geometry.
    *   Duplicate `id` detection [archify/renderers/waterfall/render-waterfall.mjs:63-64]().
    *   Checks for derived end times outside finite numeric range [archify/renderers/waterfall/render-waterfall.mjs:69-71]().
    *   Ensures `end` is not before `start` [archify/renderers/waterfall/render-waterfall.mjs:72]().
    *   Validates consistency between `end` and `duration` if both are provided [archify/renderers/waterfall/render-waterfall.mjs:73-75]().
    *   Requires either `end` or `duration` for complete spans [archify/renderers/waterfall/render-waterfall.mjs:76-78]().
    *   Checks for missing parent IDs [archify/renderers/waterfall/render-waterfall.mjs:80-84]().
    *   Detects and reports parent-child cycles [archify/renderers/waterfall/render-waterfall.mjs:87-103]().
    *   Any validation failures result in diagnostics being thrown via `throwDiagnosticProblems` [archify/renderers/waterfall/render-waterfall.mjs:105]().
3.  **Timing Model Calculation**:
    *   `recordedEnd(span)`: Determines the effective end time of a span, considering `end` or `duration` [archify/renderers/waterfall/render-waterfall.mjs:108]().
    *   `t0` and `t1`: Calculate the overall start and end times of the entire waterfall diagram [archify/renderers/waterfall/render-waterfall.mjs:109-110]().
    *   `wall`: Represents the total wall-clock duration of the diagram [archify/renderers/waterfall/render-waterfall.mjs:111]().
    *   Spans are augmented with `open` (if `end` is null) and calculated `duration` [archify/renderers/waterfall/render-waterfall.mjs:113-118]().
    *   Parent-child relationships are processed to build a hierarchical structure [archify/renderers/waterfall/render-waterfall.mjs:120-121]().
    *   `rows`: Spans are flattened into a list of rows, sorted by start time and depth-first, to determine their vertical placement [archify/renderers/waterfall/render-waterfall.mjs:123-129]().

#### Layout and Rendering

The layout constants define visual parameters such as margins, row height, bar height, and font sizes [archify/renderers/waterfall/render-waterfall.mjs:36-47]().

```mermaid
graph TD
    A[Input JSON IR] --> B{loadDiagram};
    B --> C{Timing Checks};
    C -- "Validation Problems" --> D[throwDiagnosticProblems];
    C -- "No Problems" --> E{Timing Model Calculation};
    E --> F[Calculate x-axis scale];
    E --> G[Determine row order and depth];
    G --> H[Render SVG Elements];
    H --> I[Output HTML/SVG];

    subgraph "Timing Checks"
        C1["Duplicate ID"]
        C2["Invalid Timing (start/end/duration)"]
        C3["Missing Parent"]
        C4["Parent Cycle Detection"]
    end

    subgraph "Timing Model Calculation"
        E1["Determine effective end time"]
        E2["Calculate wall-clock duration"]
        E3["Build parent-child hierarchy"]
        E4["Sort spans into display rows"]
    end

    subgraph "Render SVG Elements"
        H1["Draw time axis"]
        H2["Draw span bars"]
        H3["Add span labels (name, duration, percentage)"]
        H4["Render legend"]
    end
Sources:
archify/renderers/waterfall/render-waterfall.mjs
```

The `layoutOf` function in the test suite demonstrates how to extract layout information for verification [test/waterfall-rendering.test.mjs:24-28]().

#### Examples and Tests

*   `checkout-request.waterfall.json`: A small example demonstrating a typical checkout request flow.
*   `example-rebuild.waterfall.json`: A larger example showing the process of rebuilding bundled examples.
*   `test/waterfall-rendering.test.mjs`: Contains comprehensive tests for the Waterfall renderer.
    *   Verifies that both small and large examples render correctly and pass artifact checks [test/waterfall-rendering.test.mjs:30-40]().
    *   Asserts that bar geometry accurately reflects recorded timing [test/waterfall-rendering.test.mjs:43-59]().
    *   Tests handling of large timestamps and floating-point resolution [test/waterfall-rendering.test.mjs:61-72]().
    *   Confirms rejection of unrepresentable derived timings and proper diagnostic reporting [test/waterfall-rendering.test.mjs:74-91]().
    *   Checks that very large finite timings are formatted without overflow [test/waterfall-rendering.test.mjs:94-101]().
    *   Validates percentage labels and wall-clock total display [test/waterfall-rendering.test.mjs:103-108]().
    *   Ensures small fractional durations retain non-zero labels [test/waterfall-rendering.test.mjs:110-128]().

Sources:
archify/renderers/waterfall/render-waterfall.mjs
test/waterfall-rendering.test.mjs
archify/examples/checkout-request.waterfall.json
archify/examples/example-rebuild.waterfall.json
examples/waterfall-checkout-request-rendered.html
examples/waterfall-example-rebuild-rendered.html

## Tree Renderer

The Tree renderer (`render-tree.mjs`) visualizes hierarchical data structures, representing parent-child relationships as branches.

### Tree Schema

The input JSON for the Tree renderer defines a collection of `nodes`, each representing an element in the hierarchy.

```json
// Simplified schema for Tree diagrams
{
  "type": "object",
  "properties": {
    "meta": { /* ... metadata properties ... */ },
    "nodes": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "id": { "type": "string" },
          "name": { "type": "string" },
          "parent": { "type": "string", "optional": true },
          "description": { "type": "string", "optional": true },
          "url": { "type": "string", "optional": true }
        },
        "required": ["id", "name"]
      }
    }
  },
  "required": ["nodes"]
}
```

Each `node` object has the following properties:
*   `id`: A unique identifier for the node.
*   `name`: The display name of the node.
*   `parent`: (Optional) The `id` of a parent node, establishing the hierarchy.
*   `description`: (Optional) Additional text description for the node.
*   `url`: (Optional) A URL associated with the node.

### Tree Implementation Details

The `render-tree.mjs` script is responsible for laying out and rendering the tree structure. It likely uses a force-directed or layered layout algorithm to position nodes and draw connections.

#### Data Flow and Layout

1.  **Load Diagram**: Similar to other renderers, `loadDiagram` handles initial loading [archify/renderers/tree/render-tree.mjs:9-13]().
2.  **Node Processing**: Nodes are processed to establish parent-child relationships and calculate their depth in the tree.
3.  **Layout Calculation**: The renderer determines the `x` and `y` coordinates for each node, and the paths for the connecting edges, based on the hierarchical structure. This often involves iterative algorithms to optimize spacing and minimize overlaps.

```mermaid
graph TD
    A[Input JSON IR] --> B{loadDiagram};
    B --> C{Process Nodes};
    C --> D{Calculate Tree Layout};
    D --> E[Render SVG Elements];
    E --> F[Output HTML/SVG];

    subgraph "Process Nodes"
        C1["Identify root nodes"]
        C2["Build parent-child map"]
        C3["Calculate depth for each node"]
    end

    subgraph "Calculate Tree Layout"
        D1["Position nodes (e.g., layered or force-directed)"]
        D2["Calculate edge paths"]
        D3["Optimize spacing"]
    end

    subgraph "Render SVG Elements"
        E1["Draw nodes (rectangles, text)"]
        E2["Draw edges (lines, arrows)"]
        E3["Add labels"]
        E4["Render legend"]
    end
Sources:
archify/renderers/tree/render-tree.mjs
```

#### Examples and Tests

*   `archify-repository.tree.json`: An example showing the structure of the Archify repository.
*   `payment-platform.tree.json`: An example depicting a payment platform's hierarchical components.
*   `test/tree-rendering.test.mjs`: Contains tests for the Tree renderer. (Not shown in provided files, but implied by the structure).

Sources:
archify/renderers/tree/render-tree.mjs
archify/examples/tree-archify-repository-rendered.html
archify/examples/tree-payment-platform-rendered.html

## Timeline Renderer

The Timeline renderer (`render-timeline.mjs`) displays events or periods along a time axis, useful for visualizing sequences of activities or durations.

### Timeline Schema

The input JSON for the Timeline renderer defines `bands` and `events`.

```json
// Simplified schema for Timeline diagrams
{
  "type": "object",
  "properties": {
    "meta": { /* ... metadata properties ... */ },
    "bands": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "id": { "type": "string" },
          "name": { "type": "string" },
          "start": { "type": "string" }, // ISO 8601 date/time
          "end": { "type": "string" },   // ISO 8601 date/time
          "description": { "type": "string", "optional": true }
        },
        "required": ["id", "name", "start", "end"]
      }
    },
    "events": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "id": { "type": "string" },
          "name": { "type": "string" },
          "at": { "type": "string" }, // ISO 8601 date/time
          "description": { "type": "string", "optional": true }
        },
        "required": ["id", "name", "at"]
      }
    }
  },
  "required": ["bands", "events"]
}
```

*   `bands`: Represents periods of time with a `start` and `end` date/time.
    *   `id`: Unique identifier.
    *   `name`: Display name.
    *   `start`: ISO 8601 formatted start date/time.
    *   `end`: ISO 8601 formatted end date/time.
*   `events`: Represents specific points in time.
    *   `id`: Unique identifier.
    *   `name`: Display name.
    *   `at`: ISO 8601 formatted date/time of the event.

### Timeline Implementation Details

The `render-timeline.mjs` script processes date/time information to position bands and events along a horizontal axis.

#### Data Flow and Layout

1.  **Load Diagram**: `loadDiagram` handles the initial input processing [archify/renderers/timeline/render-timeline.mjs:9-13]().
2.  **Date Parsing**: The renderer parses ISO 8601 date/time strings for `bands` and `events` into comparable numerical values (e.g., milliseconds since epoch).
3.  **Axis Scaling**: It determines the overall time range and scales it to fit the available drawing width, creating a time axis.
4.  **Element Positioning**: `bands` are drawn as rectangles spanning their duration, and `events` are marked at their specific points in time. Labels are positioned to avoid overlaps.

```mermaid
graph TD
    A[Input JSON IR] --> B{loadDiagram};
    B --> C{Parse Dates};
    C --> D{Calculate Time Axis Scale};
    D --> E{Position Bands and Events};
    E --> F[Render SVG Elements];
    F --> G[Output HTML/SVG];

    subgraph "Parse Dates"
        C1["Convert ISO 8601 strings to timestamps"]
        C2["Determine min/max timestamps"]
    end

    subgraph "Calculate Time Axis Scale"
        D1["Map time range to pixel range"]
        D2["Generate time ticks and labels"]
    end

    subgraph "Position Bands and Events"
        E1["Calculate x-coordinates for bands (start, end)"]
        E2["Calculate x-coordinates for events (at)"]
        E3["Arrange elements vertically to prevent overlap"]
    end

    subgraph "Render SVG Elements"
        F1["Draw time axis and ticks"]
        F2["Draw bands (rectangles)"]
        F3["Draw events (markers, labels)"]
        F4["Render legend"]
    end
Sources:
archify/renderers/timeline/render-timeline.mjs
```

#### Examples and Tests

*   `archify-dev-activity.timeline.json`: An example showing development activity on a timeline.
*   `payment-incident.timeline.json`: An example visualizing events during a payment incident.
*   `test/timeline-rendering.test.mjs`: Contains tests for the Timeline renderer. (Not shown in provided files, but implied by the structure).

Sources:
archify/renderers/timeline/render-timeline.mjs
archify/examples/timeline-archify-dev-activity-rendered.html
archify/examples/timeline-payment-incident-rendered.html

---

# Page: Export and Client-Side Runtime

# Export and Client-Side Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/references/viewer-runtime.md](archify/references/viewer-runtime.md)
- [scripts/browser-test-inventory.mjs](scripts/browser-test-inventory.mjs)
- [test/export-selection-browser.test.mjs](test/export-selection-browser.test.mjs)
- [test/reading-address-browser.test.mjs](test/reading-address-browser.test.mjs)
- [test/semantic-lens-browser.test.mjs](test/semantic-lens-browser.test.mjs)
- [test/semantic-passport.test.mjs](test/semantic-passport.test.mjs)
- [viewer/README.md](viewer/README.md)
- [viewer/export.js](viewer/export.js)
- [viewer/focus.js](viewer/focus.js)
- [viewer/route-probe.js](viewer/route-probe.js)
- [viewer/semantic-lens.js](viewer/semantic-lens.js)

</details>



Every HTML file generated by Archify functions as a self-contained interactive application. This runtime environment embedded in the browser provides several key capabilities:

- A sophisticated **export pipeline** supporting raster and vector diagram export with accurate theme capture and font embedding.
- A flexible **theme system** based on CSS variables enabling dark/light modes and semantic coloring.
- An opt-in **trace animation** mode with fine accessibility control governed by the Motion Governor runtime API.
- A comprehensive **interactive viewer** supporting semantic exploration, route probing, lensing, node search, and presentation modes.

This page provides a high-level overview of these client-side runtime concerns as embedded in every generated HTML artifact. Detailed technical documentation of each area is available in child pages linked below.

---

## Runtime Architecture Overview

The client runtime is injected into each artifact through the common `archify/assets/template.html` template, which contains:

- CSS-variable-based theming with dark and light variable sets, plus multiple visual presets.
- Embedded JetBrains Mono fonts base64-encoded for consistent rendering.
- JavaScript source fragments combined into a single script that provides all interactive features.
- Export facilities that serialize the SVG while resolving CSS variables and injecting fonts, enabling sharable PNG, JPEG, WebP, SVG, and WebM video captures.

The runtime ensures no flash of unstyled content (FOUC) by resolving the chosen theme before the first paint, and it preserves the semantic and interactive state such as focus and reachability during export operations [archify/assets/template.html:2-32,34-144](), [viewer/export.js:1-142](), [viewer/README.md:1-100]().

```mermaid
graph TD
  subgraph "User Interaction Space"
    UserClicks["User clicks Export or Theme toggle"]
    ExportRequest["Export pipeline triggered"]
    ThemeChange["Theme switching"]
    AnimationToggle["Motion Governor controls animation"]
    ViewerAction["Interactive Viewer actions (Focus, Lens, Route)"]
  end

  subgraph "Client Runtime Code"
    Template["archify/assets/template.html"]
    ExportModule["viewer/export.js: export functions"]
    ThemeCSS["CSS Variables & Semantic Classes"]
    MotionGov["viewer/motion-governor.js"]
    ViewerModules["viewer/*.js (focus, lens, route-probe, ...)"]
  end

  UserClicks --> ExportRequest
  UserClicks --> ThemeChange
  UserClicks --> AnimationToggle
  UserClicks --> ViewerAction

  ExportRequest --> ExportModule
  ThemeChange --> ThemeCSS
  AnimationToggle --> MotionGov
  ViewerAction --> ViewerModules
  ViewerModules --> ExportModule
```

Sources: [archify/assets/template.html:1-144](), [viewer/export.js:1-142](), [viewer/README.md:1-50]()

---

## Theme System and Semantic Color Palette

The theme capabilities rely on a robust CSS-variable layering approach:

- The root `<html>` element carries a `data-theme` attribute which toggles between `"dark"` (default) and `"light"` modes.
- Each mode defines semantic variables for components (`.c-`), texts (`.t-`), and edges (`.a-`), ensuring domain-consistent coloring rather than hard-coded values.
- The **Cardinal Rule** enforces using only these semantic classes to guarantee visual consistency and accessibility.
- Four distinct **Visual Presets** (`classic`, `signal-flow`, `blueprint`, `editorial`) provide ready-made color schemes for different diagram styles.
- The system prevents flashes of unstyled content by applying the theme state programmatically before rendering [archify/assets/template.html:2-32,200-320](), [viewer/README.md:1-70]().

For in-depth documentation, see [Theme System and Semantic Color Palette](#4.2).

---

## Raster and Vector Export Pipeline

The export pipeline embedded in every artifact supports several output formats with accurate theming and fine visual fidelity:

- **SVG Serialization**: The `serializeSvg()` function clones the current SVG, resolves all CSS variables into absolute color values (hex or rgb), embeds required font-face rules (including JetBrains Mono), and optionally emits both dark and light theme variable sets for dual-theme SVGs.
- **Raster Export (PNG/JPEG/WebP)**: A `canvas` element draws the serialized SVG at `4×` scale (via a `RASTER_SCALE = 4` constant) for high-DPI clarity. Raster exports explicitly paint the background for JPEG/WebP because these formats lack alpha.
- **Share Cards**: Special PNG exports sized at 1200×630 pixels serve as social media share cards, accurately themed and containing only the reach or route focus subset.
- **WebM Recording**: The system supports recording trace animation flows into WebM videos using the browser’s `MediaRecorder` and captured canvas streams.
- **Clipboard Support**: Exported images and links can be copied to the clipboard securely [viewer/export.js:1-142](), [test/export-selection-browser.test.mjs:15-120]().

For full technical detail, see [Raster and Vector Export Pipeline](#4.1).

---

## Trace Animation and Motion Governor

Archify supports an optional trace animation mode to clarify flow and interaction timing:

- This mode is opt-in by the JSON IR setting `meta.animation = 'trace'`.
- The runtime adds `stroke-dasharray` and CSS animations to edges and nodes to achieve comet-like moving highlights.
- The animation respects the user's `prefers-reduced-motion` setting, disabling or simplifying motion accordingly.
- The `Archify.motionGovernor` provides an API allowing other features to claim or release exclusive control over animation cycles to prevent conflicting motion.
- Motion stops during export or when the page is hidden to save resources [archify/references/viewer-runtime.md:33-40](), [viewer/README.md:1-50]().

Refer to [Trace Animation and Motion Governor](#4.3) for detailed usage and API.

---

## Interactive Viewer Features

Every generated diagram includes a rich interactive viewer to aid exploration and understanding of complex systems:

- **Semantic Passport**: Focuses on a particular node, exposing metadata, upstream/downstream reachability, and authored relationships.
- **Route Probe**: Enables users to find and navigate shortest directed paths through the graph semantics.
- **Semantic Lens**: Highlights node kinds and relationships, enabling visual filtering and selected-kind comparison.
- **Semantic Radar**: An overview mini-map of the diagram area with read scroll position.
- **Node Finder**: Searchable interface for node IDs and labels.
- **Relationship Lens**: Interacts with unique authored relationships for inspection and linking.
- **Intent Trace**: Provides preview overlays when hovering or keyboard focusing on nodes or edges.
- **Reading Depth**: Dynamically adjusts detail visibility based on zoom level.
- **Presentation Stage**: Enables a full-screen mode for presentations, controlled programmatically or via meta-view indexes.

This interactive functionality is implemented through a set of JavaScript source fragments under `viewer/*.js` and CSS modules, all assembled into the final runtime [archify/assets/template.html:20-22](), [viewer/focus.js](), [viewer/semantic-lens.js](), [viewer/route-probe.js](), [archify/references/viewer-runtime.md:5-32]().

For implementation details, see [Interactive Viewer Features](#4.4).

---

## Guided Views and Story System

The runtime supports a guided narrative system via the `meta.views` property:

- The **Chapter Rail** provides navigation controls to move between story chapters.
- **Chapter Delta Preview** shows transitions and changes from one chapter to another.
- The **Story Beat Navigator** helps step through story beats.
- **Follow Camera** automatically pans/zooms around interesting diagram regions.
- The **Director Strip** and **Anchor Handoff** mechanisms manage smooth transitions and shared focus.
- This system produces shareable moments and story links.
- Presentation stages are coordinated with story state for seamless live demos.

Details are covered in [Guided Views and Story System](#4.5).

---

## Viewer Source Modules and Template Assembly

All runtime features reside in independently authored source fragments within the `viewer/` directory:

- Modules like `focus.js`, `semantic-lens.js`, `route-probe.js`, `motion-governor.js`, `intent-trace.js`, `node-finder.js`, `export.js` and `export-cleanup.js` handle specific functionality.
- `viewer.css` manages the main stylesheet defining all runtime UI and semantic styles.
- A base `template.source.html` acts as the HTML shell into which all fragments are inserted via clearly marked injection points.
- The build commands `generate:viewer` and `check:viewer` automate assembling and verifying the current runtime into `archify/assets/template.html` for consumption by all renderers and tools.
- This strict assembly order preserves execution semantics and byte stability of delivered scripts.

For maintainer details, see [Viewer Source Modules and Template Assembly](#4.6) and [viewer/README.md]().

```mermaid
graph LR
  TemplateSource["template.source.html"]
  viewerCss["viewer.css"]
  focusJs["focus.js"]
  lensJs["semantic-lens.js"]
  routeJs["route-probe.js"]
  motionJs["motion-governor.js"]
  exportJs["export.js + export-cleanup.js"]

  TemplateSource --> viewerCss
  TemplateSource --> focusJs
  TemplateSource --> lensJs
  TemplateSource --> routeJs
  TemplateSource --> motionJs
  TemplateSource --> exportJs

  exportJs -->|Initialized first| motionJs
  exportJs -->|Exports Archify.exportMenu API| TemplateSource
```

Sources: [viewer/README.md:1-100]()

---

# Summary

This client-side runtime forms the backbone of Archify’s interactive artifacts, bridging authored JSON IR with browser rendered experiences. It seamlessly integrates:

- A CSS-variable **theme engine** for accessibility and aesthetic consistency,
- A powerful **export pipeline** producing high-fidelity sharable assets,
- An opt-in **trace animation** mode with user and system animation governance,
- Rich interactive **viewer tools** for semantic navigation and reading depth,
- A **story system** for guided chapter-based presentations,
- Modular **source fragments** and strict assembly into a predictable, stable runtime.

For technical deep dives into each domain, explore the following child pages:

- [Raster and Vector Export Pipeline](#4.1)
- [Theme System and Semantic Color Palette](#4.2)
- [Trace Animation and Motion Governor](#4.3)
- [Interactive Viewer Features](#4.4)
- [Guided Views and Story System](#4.5)
- [Viewer Source Modules and Template Assembly](#4.6)

---

### Code Reference Summary

| Runtime Area                    | Key Files and Excerpts                      |
|--------------------------------|--------------------------------------------|
| Theme System                   | `archify/assets/template.html:2-32`, CSS semantic classes |
| Export Pipeline               | `viewer/export.js:1-142`, serialization, rasterization logic |
| Trace Animation & Motion Gov   | `viewer/motion-governor.js`, `archify/references/viewer-runtime.md` |
| Interactive Viewer Features    | `viewer/focus.js`, `viewer/semantic-lens.js`, `viewer/route-probe.js` |
| Template Assembly             | `viewer/README.md`, `generate:viewer` script |

---

**Sources:**  
[archify/assets/template.html:1-144](), [viewer/export.js:1-142](), [viewer/README.md:1-100](), [viewer/focus.js:1-143](), [viewer/semantic-lens.js:1-134](), [viewer/route-probe.js:1-140](), [archify/references/viewer-runtime.md:1-52](), [test/export-selection-browser.test.mjs:15-120]()

---

# Page: Raster and Vector Export Pipeline

# Raster and Vector Export Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/references/viewer-runtime.md](archify/references/viewer-runtime.md)
- [scripts/browser-test-inventory.mjs](scripts/browser-test-inventory.mjs)
- [test/export-selection-browser.test.mjs](test/export-selection-browser.test.mjs)
- [test/reading-address-browser.test.mjs](test/reading-address-browser.test.mjs)
- [test/semantic-lens-browser.test.mjs](test/semantic-lens-browser.test.mjs)
- [test/semantic-passport.test.mjs](test/semantic-passport.test.mjs)
- [viewer/export.js](viewer/export.js)
- [viewer/focus.js](viewer/focus.js)
- [viewer/route-probe.js](viewer/route-probe.js)
- [viewer/semantic-lens.js](viewer/semantic-lens.js)
- [viewer/template.source.html](viewer/template.source.html)
- [viewer/viewer.css](viewer/viewer.css)

</details>



The Archify export system is a client-side engine embedded within every generated HTML file. It enables users to export high-fidelity diagrams in vector (SVG), raster (PNG, JPEG, WebP), and motion (WebM) formats directly from the browser without server-side dependencies. The pipeline handles complex tasks such as CSS variable resolution, font injection, high-DPI scaling, and social media preview generation.

## Export Architecture Overview

The export system is triggered via the client-side toolbar menu [viewer/template.source.html:748-775](). It relies on a multi-stage process to transform the live, CSS-themed DOM SVG into a portable file.

### Technical Constraints and Constants
To ensure performance and reliability, the system implements several safety caps and scaling factors:
*   **`RASTER_SCALE` (4×)**: Raster exports are rendered at 400% of the display size to ensure crispness on high-DPI displays and professional prints [viewer/export.js:14-14]().
*   **`MAX_CANVAS_PIXELS` (25,000,000)**: A safety cap (approx. 5000x5000px) prevents browser crashes or memory exhaustion during high-scale rasterization of massive diagrams [viewer/export.js:15-15]().
*   **`SHARE_CARD_WIDTH` (1200)** & **`SHARE_CARD_HEIGHT` (630)**: Fixed dimensions for social media preview cards [viewer/export.js:17-18]().

### Data Flow: Vector to Raster
The following diagram illustrates the transformation from the browser's DOM to a downloadable artifact.

**Export Pipeline Flow**
```mermaid
graph TD
  subgraph "Browser DOM"
    SVG["SVG Element"]
    CSS["CSS Variables (:root)"]
  end

  subgraph "serializeSvg Function"
    Probe["Off-DOM Probe"]
    FontInj["Font Injection"]
    VarRes["Variable Resolution"]
  end

  subgraph "Rasterization Pipeline"
    Canvas["HTML5 Canvas"]
    Context["2D Context (Scale 4x)"]
    Blob["Image Blob"]
  end

  SVG --> Probe
  CSS --> VarRes
  VarRes --> FontInj
  FontInj --> SVG_Portable["Portable SVG String"]
  
  SVG_Portable -- "Vector Download" --> SVG_File["diagram.svg"]
  SVG_Portable -- "DrawImage" --> Canvas
  Canvas --> Context
  Context --> Blob
  Blob -- "Raster Download" --> Image_File["diagram.png/jpg"]
```
Sources: [viewer/export.js:1-1411]()

## The `serializeSvg` Logic

The core of the export system is the `serializeSvg` function [viewer/export.js:51-65](). Unlike standard SVG exports, Archify diagrams rely heavily on CSS variables (e.g., `--backend-fill`) which are not natively preserved when an SVG is saved as a standalone file.

### CSS Variable Resolution via Off-DOM Probe
To make the SVG portable, `serializeSvg` must inline all computed colors:
1.  **Probe Creation**: The system creates a temporary hidden "probe" element [viewer/export.js:51-65]().
2.  **Computed Style Mapping**: It iterates through a predefined map of Archify semantic classes (e.g., `.c-backend`, `.t-muted`) and uses `getComputedStyle` to resolve the current theme's hex/rgba values [viewer/export.js:51-65]().
3.  **Style Injection**: These resolved values are injected into a `<style>` block inside the SVG header [viewer/export.js:51-65]().

### Dual-Theme SVG Generation
When exporting as SVG, the system includes a `@media (prefers-color-scheme: dark)` block. This allows the exported vector file to automatically switch between light and dark modes based on the viewer's OS settings, even when viewed outside the Archify HTML wrapper [viewer/export.js:51-65]().

### Font Injection
To ensure the "JetBrains Mono" typography is preserved, the system clones the `@import` rules and font-face definitions from the parent document and injects them into the SVG `defs` section [viewer/export.js:51-65](). The font definitions themselves are embedded directly into the HTML template [viewer/template.source.html:34-144]().

Sources: [viewer/template.source.html:34-144](), [viewer/export.js:51-65]()

## Raster Drawing Pipeline

Rasterization (PNG/JPEG/WebP) uses the `rasterize` function [viewer/export.js:1090-1143](), which wraps the `serializeSvg` output into a `Canvas` drawing operation.

| Step | Operation | Code Entity |
| :--- | :--- | :--- |
| **1. Scaling** | Calculate scale based on `RASTER_SCALE` and `MAX_CANVAS_PIXELS`. | `Math.min(RASTER_SCALE, ...)` [viewer/export.js:1099-1104]() |
| **2. Preparation** | Create a `new Image()` and load the SVG data URI. | `img.src = 'data:image/svg+xml;base64,...'` [viewer/export.js:1109-1114]() |
| **3. Rendering** | Draw the image to a high-res canvas context. | `ctx.drawImage(img, 0, 0, ...)` [viewer/export.js:1124-1129]() |
| **4. Encoding** | Convert canvas to a Blob with specific MIME type. | `canvas.toBlob(..., type, quality)` [viewer/export.js:1132-1134]()

### Share Card Export
The `rasterizeShareCard` function [viewer/export.js:1145-1216]() generates a standardized 1200x630 PNG. It supports three variants: standard, `route` (Route Share Card), and `reach` (Reach Share Card) [archify/references/viewer-runtime.md:42-48]().

It calculates a "fit" ratio to center the diagram within the safe areas of the card [viewer/export.js:1160-1165]() and adds brand elements like the "ARCHIFY · [Type]" watermark and diagram title using `fitCanvasText` [viewer/export.js:1188-1193]().

*   **Route Share Card**: Decorates a finite canonical clone with `data-share-route-*` attributes to highlight a specific path without motion [viewer/export.js:66-142](). It ensures that `canonicalStateClean` is true before applying route decoration [viewer/export.js:1150-1150]().
*   **Reach Share Card**: Uses a `reachabilitySnapshot` to export a static authored closure (upstream or downstream) [viewer/export.js:144-200](). This is tested in `test/export-selection-browser.test.mjs` [test/export-selection-browser.test.mjs:88-109]().

Sources: [viewer/export.js:1090-1216](), [archify/references/viewer-runtime.md:42-48](), [viewer/export.js:66-142](), [viewer/export.js:144-200](), [test/export-selection-browser.test.mjs:88-109]()

## Motion and Video Export (WebM)

For diagrams with `meta.animation='trace'`, Archify supports WebM video export via the `captureWebM` function [viewer/export.js:1218-1271]().

1.  **Stream Capture**: It uses `canvas.captureStream(30)` to create a 30fps video stream from the rendering canvas [viewer/export.js:1239-1239]().
2.  **MediaRecorder**: A `MediaRecorder` instance encodes the stream using the `video/webm;codecs=vp9` or `video/webm` mime type [viewer/export.js:1240-1244]().
3.  **Timed Recording**: The system records for a duration based on the animation cycle (typically 4-6 seconds) before finalizing the blob [viewer/export.js:1251-1258]().

The WebM export is verified by browser tests, as indicated by `browserTestFiles` including `export-browser.test.mjs` and `export-selection-browser.test.mjs` [scripts/browser-test-inventory.mjs:31-32]().

Sources: [viewer/export.js:1218-1271](), [scripts/browser-test-inventory.mjs:31-32]()

## User Feedback: `archify-toast`

Because high-resolution rasterization or video encoding can take several seconds, the system provides immediate UI feedback using a custom toast notification system.

*   **`exportError(key, values)`**: Creates an `Error` object with a specific message key for localization [viewer/export.js:22-25]().
*   **`exportMessage(error)`**: Retrieves the localized message from an `exportError` or a generic unknown error message [viewer/export.js:28-31]().
*   **States**:
    *   **Processing**: Triggered immediately when the user clicks an export format [viewer/export.js:1081-1081]().
    *   **Success**: Triggered once the browser's download prompt is initiated [viewer/export.js:1087-1087]().
    *   **Error**: Triggered if the Canvas size exceeds browser limits or the Blob generation fails [viewer/export.js:1141-1141]().

**Code Entity to UI Mapping**
```mermaid
graph LR
  subgraph "Runtime Logic"
    E_PNG["rasterize('png')"]
    E_SVG["exportSvg()"]
    E_WEBM["captureWebM()"]
    EXPORT_ERROR["exportError()"]
    EXPORT_MESSAGE["exportMessage()"]
  end

  subgraph "UI Elements"
    BTN["#export-menu button"]
    DOM_TOAST[".archify-toast"]
  end

  BTN -- "onclick" --> E_PNG
  BTN -- "onclick" --> E_SVG
  BTN -- "onclick" --> E_WEBM
  E_PNG -- "Processing..." --> EXPORT_ERROR
  E_WEBM -- "Recording..." --> EXPORT_ERROR
  EXPORT_ERROR -- "localize" --> EXPORT_MESSAGE
  EXPORT_MESSAGE -- "render" --> DOM_TOAST
```
Sources: [viewer/export.js:22-31](), [viewer/export.js:1081-1087](), [viewer/export.js:1141-1141]()

---

# Page: Theme System and Semantic Color Palette

# Theme System and Semantic Color Palette

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/assets/template.html](archify/assets/template.html)
- [archify/examples/dataflow-product-analytics.html](archify/examples/dataflow-product-analytics.html)
- [archify/examples/sequence-cache-miss-request.html](archify/examples/sequence-cache-miss-request.html)
- [archify/examples/web-app-rendered.html](archify/examples/web-app-rendered.html)
- [archify/examples/workflow-agent-tool-call-rendered.html](archify/examples/workflow-agent-tool-call-rendered.html)
- [docs/gallery/artifacts/agent-tool-call.workflow.html](docs/gallery/artifacts/agent-tool-call.workflow.html)
- [docs/gallery/artifacts/async-job-roundtrip.sequence.html](docs/gallery/artifacts/async-job-roundtrip.sequence.html)
- [docs/gallery/artifacts/cache-miss.sequence.html](docs/gallery/artifacts/cache-miss.sequence.html)
- [docs/gallery/artifacts/incident-response.workflow.html](docs/gallery/artifacts/incident-response.workflow.html)
- [docs/gallery/artifacts/production-deployment.architecture.html](docs/gallery/artifacts/production-deployment.architecture.html)
- [docs/gallery/artifacts/release-delivery.workflow.html](docs/gallery/artifacts/release-delivery.workflow.html)
- [docs/gallery/artifacts/web-app.architecture.html](docs/gallery/artifacts/web-app.architecture.html)
- [examples/dataflow-product-analytics.html](examples/dataflow-product-analytics.html)
- [examples/sequence-cache-miss-request.html](examples/sequence-cache-miss-request.html)
- [examples/web-app-rendered.html](examples/web-app-rendered.html)
- [examples/web-app.html](examples/web-app.html)
- [examples/workflow-agent-tool-call-rendered.html](examples/workflow-agent-tool-call-rendered.html)

</details>



The Archify theme system establishes a robust, CSS-variable-driven infrastructure to deliver consistent theming across diagram types. It enables toggling between dark and light modes, respects user system preferences, and supports distinct **visual presets** to tailor the presentation style to different audiences and contexts.

---

## Theme Architecture

The core theme implementation centers on CSS custom properties defined in the shared HTML template `archify/assets/template.html`. The root `<html>` element carries attributes controlling the active theme:

```html
<html lang="en" data-theme="dark" data-preset="[VISUAL PRESET]">
```

where `data-theme` toggles `dark` or `light` modes, and `data-preset` selects the visual style preset [archify/assets/template.html:2-2]().

### Variable Sets: `:root` and `[data-theme='light']`

- The **default theme** corresponds to dark mode, with variables scoped at `:root` / `[data-theme="dark"]`.
- When the attribute switches to `[data-theme="light"]`, an alternate set of CSS variables override the dark palette.

These variables control background colors, text, borders, masks, and semantic palette colors. The documentation site itself uses a distinct `:root` palette unrelated to the diagram themes [docs/index.html:23-43](), [docs/start.html:20-32]().

---

| Variable Class       | Dark Value (Default)             | Light Value                     | Purpose                                  |
|---------------------|---------------------------------|--------------------------------|------------------------------------------|
| `--bg`              | `#020617`                       | `#f8fafc`                     | Page background                          |
| `--text`            | `#ffffff`                      | `#0f172a`                     | Primary text color                       |
| `--text-muted`      | `#94a3b8`                      | `#64748b`                     | Secondary or subtitle text               |
| `--panel`            | `rgba(15, 23, 42, 0.5)`        | `#ffffff`                     | Container backgrounds                    |
| `--mask`             | `#0f172a`                      | `#ffffff`                     | Fully opaque occlusion background mask  |

Sources: [archify/assets/template.html:48-106]()

---

### Theme Resolution Flow

A lightweight inline script in the template ensures theme resolution **before the first paint**, preventing flashes of incorrect style (FOUC). The resolution uses this priority:

1. **URL Query Parameter:** `?theme=light` or `?theme=dark` [archify/assets/template.html:15-18]()
2. **Local Storage:** if not in URL, then `localStorage.getItem('archify-theme')` [archify/assets/template.html:25-26]()
3. **System Preference:** `window.matchMedia('(prefers-color-scheme: light)')` provides default fallback [archify/assets/template.html:28-30]()

This runtime sets the `data-theme` attribute on the root `<html>` element accordingly [archify/assets/template.html:12-33]().

---

## Visual Presets

Archify defines four discrete **visual presets** via the `data-preset` attribute that modify the base theming variables. They align with different use cases and aesthetics by adjusting stroke colors, fills, and ambiance [archify/assets/template.html:131-302]():

| Preset       | Purpose                         | Key Visual Characteristics                       |
|--------------|--------------------------------|-------------------------------------------------|
| **Classic**  | Default technical appearance   | High contrast, standard utility colors          |
| **Signal Flow** | Presentation and motion focus | Vibrant neon strokes, deeper background hues    |
| **Blueprint** | Detailed technical review       | Strong cyan/blue tones reminiscent of blueprints |
| **Editorial** | Documentation and publishing    | Softer palette with paper-like light background |

The `examples/web-app.html` example demonstrates the classic preset in dark mode [examples/web-app.html:2-2]().

---

## Semantic Component Palette

The theme system abstracts component colors through **semantic CSS classes** rather than direct hex codes. Agents and renderers assign semantic types to nodes, which map to these classes. This enforces consistency and flexibility across themes and presets [archify/assets/template.html:68-81]().

### Component Classes and Meaning

| Class           | Semantic Meaning          | Dark Stroke | Light Stroke |
|-----------------|--------------------------|-------------|--------------|
| `.c-frontend`   | Client/UI/Browser         | `#22d3ee`   | `#0891b2`    |
| `.c-backend`    | Servers, API, Logic       | `#34d399`   | `#059669`    |
| `.c-database`   | Storage, Cache, Persistence| `#a78bfa`  | `#7c3aed`    |
| `.c-cloud`      | Cloud services, IAM       | `#fbbf24`   | `#d97706`    |
| `.c-security`   | Authentication, WAF       | `#fb7185`   | `#e11d48`    |
| `.c-messagebus` | Messaging queues, streams | `#fb923c`   | `#ea580c`    |
| `.c-external`   | External APIs, Users      | `#94a3b8`   | `#64748b`    |

### Text and Edge Styling

- Text uses semantic classes such as `.t-primary` (default), `.t-muted` (for subtler labels), and `.t-dim` (accents or grid) [archify/assets/template.html:50-52]().
- Edges/arrows utilize `.a-default`, `.a-emphasis`, `.a-security`, and `.a-dashed` for different communication intents [archify/assets/template.html:61-62]().

---

## The Two-Rect Pattern and the Cardinal Rule

### Two-Rect Pattern

Archify implements a **Two-Rect Pattern** for node rendering to maintain crisp visual layering and prevent edge occlusion artifacts:

1. **Mask Rectangle (`<rect>`)**: The bottom rectangle uses the fully opaque `var(--mask)` color. It visually masks out arrows or lines passing underneath the shape [archify/assets/template.html:66-66]().

2. **Fill Rectangle (`<rect>`)**: The top rectangle is the semi-transparent semantic fill color defining the node's appearance [archify/assets/template.html:70-70]().

This pattern stabilizes visuals on overlapping edges and grid lines.

### The Cardinal Rule

Agents and renderers **must never emit hardcoded color hex codes** directly. Instead, they should always assign semantic CSS classes (e.g., `.c-backend`). This ensures:

- Full compatibility with theme toggling (dark/light switching).
- Preservation of visual presets without regenerating SVG geometry.
- Correct dual-theme SVG export capabilities.

This architectural guideline is termed the **Cardinal Rule** to enforce semantic color usage.

---

## Semantic Mapping Architecture

The following diagram bridges domain-language intents with CSS class assignments and underlying CSS variables controlling colors.

```mermaid
graph TD
    subgraph "Natural Language Intents"
        intent_ui["'User Interface / Browser'"]
        intent_api["'API / Server / Logic'"]
        intent_db["'Postgres / Redis / Storage'"]
        intent_sec["'Auth / WAF / Firewall'"]
    end

    subgraph "CSS Classes in Codebase"
        class_frontend["'.c-frontend'"]
        class_backend["'.c-backend'"]
        class_database["'.c-database'"]
        class_security["'.c-security'"]
    end

    subgraph "CSS Variables (archify/assets/template.html)"
        var_frontend["--frontend-stroke"]
        var_backend["--backend-stroke"]
        var_database["--database-stroke"]
        var_security["--security-stroke"]
    end

    intent_ui --> class_frontend
    intent_api --> class_backend
    intent_db --> class_database
    intent_sec --> class_security

    class_frontend --> var_frontend
    class_backend --> var_backend
    class_database --> var_database
    class_security --> var_security
```

*This diagram shows how agents should translate their semantic knowledge into CSS classes that resolve to theme-aware CSS variables.*

Sources: [archify/assets/template.html:68-77]()

---

## Theme Data Flow

The theme system integrates a runtime sequence linking UI interactions to rendered SVG styling:

```mermaid
graph LR
    subgraph "Browser Runtime (archify/assets/template.html)"
        ui_click["Theme Toggle Click"]
        js_storage["localStorage.setItem('archify-theme')"]
        js_attr["document.documentElement.setAttribute('data-theme')"]

        ui_click --> js_storage
        js_storage --> js_attr
    end

    subgraph "CSS Engine"
        css_vars["CSS Variable Resolution"]
        svg_comp["SVG Component Styles"]
        svg_text["SVG Text Styles"]
        svg_edge["SVG Edge Styles"]

        js_attr --> css_vars
        css_vars --> svg_comp
        css_vars --> svg_text
        css_vars --> svg_edge
    end

    subgraph "SVG Elements"
        rect_stroke["rect { stroke: var(--backend-stroke) }"]
        text_fill["text { fill: var(--text-muted) }"]
        path_stroke["path { stroke: var(--arrow) }"]

        svg_comp --> rect_stroke
        svg_text --> text_fill
        svg_edge --> path_stroke
    end
```

1. The user toggles the theme via UI controls.
2. JavaScript stores the choice in `localStorage` and sets the `data-theme` attribute on `<html>`.
3. The CSS engine re-computes variables and applies updated styles to SVG components, text, and edges dynamically.

Sources: [archify/assets/template.html:8-32](), [archify/assets/template.html:46-128]()

---

## Visual Consistency Standards

Archify mandates the following standards for professional graphical output:

1. **Stroke Weight Consistency:** Rendering logic applies a uniform stroke width to component outlines and arrows, ensuring cohesive visual weight across diagram elements.

2. **Font System:** Embedded font `JetBrains Mono` is used universally for diagrams and runtime viewers, delivered as variable WOFF2 subsets directly in the HTML template to prevent blocking and ensure cross-platform compatibility [archify/assets/template.html:35-144]().

3. **Background Grid:** A subtle grid background, driven by the CSS variable `var(--grid)`, assists in spatial alignment yet remains visually muted [archify/assets/template.html:49-49]().

4. **Geometry Stability:** Switching presets changes colors and styles but **never affects SVG geometry or structure**, preserving identical spatial layouts and interaction fidelity across exports and themes.

---

By enforcing semantic coloring conventions with CSS variables, respecting user/theme preferences early in the paint lifecycle, and permitting multiple visual presets, Archify guarantees:

- Strong visual branding across use cases.
- Dynamically togglable dark/light modes.
- Consistent, maintainable color application from agent intents down to final SVG artifacts.

---

**Sources:**  
- [archify/assets/template.html:2-33]()  
- [archify/assets/template.html:46-128]()  
- [archify/assets/template.html:48-106]()  
- [archify/assets/template.html:131-302]()  
- [archify/assets/template.html:68-81]()  
- [examples/web-app.html:2-35]()

---

# Page: Trace Animation and Motion Governor

# Trace Animation and Motion Governor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/renderers/class/README.md](archify/renderers/class/README.md)
- [archify/renderers/class/render-class.mjs](archify/renderers/class/render-class.mjs)
- [docs/evidence/class-bus-routing/README.md](docs/evidence/class-bus-routing/README.md)
- [docs/evidence/class-bus-routing/empty-via-followup.json](docs/evidence/class-bus-routing/empty-via-followup.json)
- [docs/specs/class-bus-routing-validation.md](docs/specs/class-bus-routing-validation.md)
- [test/class-bus-routing.test.mjs](test/class-bus-routing.test.mjs)
- [test/class-motion-browser.test.mjs](test/class-motion-browser.test.mjs)
- [test/motion-governor-browser.test.mjs](test/motion-governor-browser.test.mjs)

</details>



The **Trace Animation** feature within Archify is a client-side visual enhancement that creates a sequential "trace" or "draw" animation for diagram edges and nodes. It enables viewers to visually follow the order of flow or state transitions as defined in the JSON Intermediate Representation (IR). This feature is **opt-in** via diagram metadata and is carefully designed to respect user preferences for reduced motion. The **Motion Governor** is a runtime API embedded in every generated HTML output that governs these animations, providing mode management, ownership semantics, and programmatic control verified by browser tests.

---

## Overview and Opt-in Mechanism

Trace Animation is enabled by setting the property:

```json
"meta": {
  "animation": "trace"
}
```

within the diagram's JSON IR. This opt-in flag is recognized by every primary renderer and triggers injection of animation-related data attributes into the SVG elements. When present, these attributes enable CSS-driven stroke animations and fade-ins for edges and nodes, giving the impression that the diagram is being drawn live.

This feature is verified and tested across **multiple diagram types** in the repository tests, including architecture, workflow, sequence, dataflow, lifecycle, ERD, class, tree, timeline, and waterfall [archify/test/motion-governor-browser.test.mjs:24-32]().

### Supported Diagram Types

| Diagram Type  | Test Fixture Example                      |
|---------------|------------------------------------------|
| Architecture  | `web-app.architecture.json`               |
| Workflow      | `agent-tool-call.workflow.json`           |
| Sequence      | `cache-miss-request.sequence.json`        |
| Data Flow     | `product-analytics.dataflow.json`          |
| Lifecycle     | `agent-run.lifecycle.json`                  |
| ERD           | `orders.erd.json`                           |
| Class         | `payments.class.json`                       |
| Tree          | `payment-platform.tree.json`                 |
| Timeline      | `payment-incident.timeline.json`           |
| Waterfall     | `checkout-request.waterfall.json`           |

Sources: [archify/test/motion-governor-browser.test.mjs:24-32]()

---

## Implementation Logic

### Animation Attribute Injection

When trace animation is enabled, the renderer injects attributes into relevant SVG elements:

| SVG Target      | Injected Attribute(s)                  | Effect                                                        |
|-----------------|--------------------------------------|---------------------------------------------------------------|
| SVG Root        | `data-animation="trace"`             | Enables animation mode on the whole SVG container.             |
| Edge Elements   | `data-animate="edge"`, `--step: N`  | Enables stroke-dasharray animation to "draw" edges sequentially. |
| Node Elements   | `data-animate="node"`, `--step: N`  | Enables fade-in or scale-in effects for nodes on their animation step. |

The `--step` CSS custom property indexes the sequence in which edges/nodes animate, creating a cascading timeline effect via CSS `animation-delay`.

Note: If `meta.animation` is absent, or set differently, these attributes are omitted, resulting in a static rendered SVG optimized for documentation without animation overhead.

### Animation Data Flow Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User requests diagram with 'trace' animation"]
    end

    subgraph "Code Entity Space"
        JSON_IR["JSON IR with meta.animation='trace'"]
        Renderer["Typed Renderer (e.g., render-workflow.mjs)"]
        Template["HTML Template with CSS Keyframes for trace animation"]
        AnimatedHTML["Output HTML with injected animation attributes"]
    end

    UserPrompt -->|LLM or user input| JSON_IR
    JSON_IR -->|parsing| Renderer
    Renderer -->|generates SVG + injects data-animate attrs| AnimatedHTML
    Template -->|applies CSS animation based on data-animate| AnimatedHTML
```

Sources: [archify/test/motion-governor-browser.test.mjs:24-37](), [archify/assets/template.html]()

---

## Technical Detail: CSS and Motion Export

### CSS Animation Model

The animation is driven entirely by CSS keyframes and custom properties. Each animated element animates its stroke-dashoffset from the full dasharray (hidden line) to zero (fully revealed line), or fades in nodes based on `--step`.

- CSS calculates `animation-delay` as `calc(var(--step) * <step-duration>)`.
- This staggers the drawing of each edge/node in order.
- Animations run once on initial page load.

### Prefers-Reduced-Motion Respect

Archify listens to the CSS media query `prefers-reduced-motion`. If this is set by user system settings, trace animation is **disabled** immediately:

- The SVG renders fully visible with no stroke animation.
- This behavior is enforced in runtime, and verified by browser tests that emulate reduced motion via Chrome DevTools Protocol [`Emulation.setEmulatedMedia`] [archify/test/motion-governor-browser.test.mjs:54-57]().

### Signal Flow Preset and WebM Export

The **Signal Flow** visual preset is designed to leverage the trace animation for enhanced visual storytelling.

- The runtime exposes a **WebM export** method capturing the animation as a video.
- This is implemented via capturing frames from a canvas stream of the SVG animation using browser APIs like `canvas.captureStream()` and `MediaRecorder`.
- The video can be used externally, e.g., for embedding demo GIFs or presentations.

---

## Motion Governor Runtime API

The **Motion Governor** is the client-side JavaScript API responsible for managing the trace animation lifecycle and user interactions:

### API Overview

`Archify.motionGovernor` exposes the following key functions and properties:

| Method / Property     | Description                                                                 |
|----------------------|-----------------------------------------------------------------------------|
| `capable`            | `boolean` - true if browser supports motion features and APIs.               |
| `mode()`             | Returns current motion mode (e.g., `"auto"`, `"paused"`, `"reduced"`).       |
| `owner()`            | Returns current owner identifier of the motion state (e.g., `"user"` or `"system"`). |
| `isPaused()`         | Returns true if motion is currently paused.                                 |
| `claim(owner)`       | Claims control over motion state for given owner string.                     |
| `release(owner)`     | Releases motion state ownership.                                            |
| `pause()`            | Pauses all active motion animations.                                        |
| `resume()`           | Resumes motion animations.                                                  |
| `persist(mode)`      | Persists selected motion mode into `localStorage` for future sessions.       |

This API is embedded in every generated HTML artifact and tested thoroughly by browser tests [archify/test/motion-governor-browser.test.mjs:13-14]().

### Motion Governor State Management

The API manages document root attributes to communicate state:

| Attribute                         | Purpose                                  |
|----------------------------------|------------------------------------------|
| `data-motion`                    | Overall motion mode: "enabled", "paused", or "reduced" |
| `data-motion-owner`             | String identifying the current owner controlling motion state |
| `data-ambient-motion`           | Tracks animation frame status and ambient lifecycle |
| `data-ambient-settle-reason`   | Reason why motion settled (completed, user paused, etc.) |

### State Transitions Diagram

```mermaid
stateDiagram-v2
    [*] --> InitialLoad

    state InitialLoad {
        direction LR
        meta_animation["meta.animation='trace' AND !prefers-reduced-motion"]
        reduced_motion["prefers-reduced-motion active"]

        InitialLoad --> MotionEnabled: meta_animation
        InitialLoad --> MotionReduced: reduced_motion
    }

    state MotionEnabled {
      Paused: "MotionPaused"
      Completed: "MotionCompleted"
      Auto: "MotionEnabled"

      MotionEnabled --> MotionPaused: Pause called / user action
      MotionPaused --> MotionEnabled: Resume called / user action
      MotionEnabled --> MotionReduced: prefers-reduced-motion change
      MotionReduced --> MotionEnabled: prefers-reduced-motion change back
      MotionEnabled --> MotionCompleted: All animations finished
      MotionPaused --> MotionCompleted: If resumed & all animations finished
    }
```

### Persistence and User Interaction

- The motion mode and user preferences are saved to `localStorage` by `persist(mode)`.
- The UI provides a toggle button (`#btn-motion`), which reflects and controls the current motion state.
- Runtime waits for fonts and layout stabilization before starting animations, improving visual consistency [archify/test/motion-governor-browser.test.mjs:68-114]().

### Browser Test Highlights

Browser tests verify:

- Preservation of motion mode, ownership, and continuous live motion flows.
- Correct handling of user toggles and ambient motion completion.
- Integration with Chrome DevTools Protocol for automated scenario simulation.
- Motion Governor’s effect on real rendering scenarios (multiple diagram types).

---

## Comparison: Static vs. Animated Output

| Feature                    | Static Output                     | Trace Animation Output (`trace`)     |
|----------------------------|---------------------------------|-------------------------------------|
| SVG Root Attribute         | Standard `viewBox`               | Adds `data-animation="trace"`       |
| Edge Elements              | Standard `<path>`                | Adds `data-animate="edge"` + `--step` CSS var |
| Node Elements              | Standard `<g>`                  | Adds `data-animate="node"` + `--step` CSS var |
| Export Options             | PNG, SVG, JPEG                  | Adds WebM export for Signal Flow preset |
| Client Runtime API         | None                           | Provides `Archify.motionGovernor`   |

### Renderer Component Interaction Overview

```mermaid
graph LR
  subgraph InputProcessing
    JSONIR["Load JSON IR"]
  end

  subgraph ElementGeneration
    Renderer["Typed Renderer"]
    AttrInject["Inject data-animation & data-animate attrs"]
  end

  subgraph FinalAssembly
    HTMLTemplate["Insert into HTML Template with CSS"]
    WriteOutput["Write final HTML artifact"]
  end

  JSONIR --> Renderer --> AttrInject --> HTMLTemplate --> WriteOutput
```

---

## Summary

Trace Animation and Motion Governor add runtime motion capabilities to Archify diagrams in an opt-in, accessible, and programmatically controllable way. This mechanism:

- Leverages the `meta.animation='trace'` flag in the JSON IR.
- Injects `data-animate` attributes for CSS-driven stroke-dasharray animations.
- Respects user preferences with `prefers-reduced-motion` suppression.
- Provides a comprehensive runtime API to pause, resume, claim ownership, and export motion.
- Is verified through extensive browser-based tests on real-world examples covering all main diagram types.

These features enable rich, dynamic storytelling with diagrams while maintaining an accessible, performant baseline for static documentation.

---

### Sources

- [archify/test/motion-governor-browser.test.mjs:13-130]()
- [archify/test/class-motion-browser.test.mjs:14-96]()
- [archify/assets/template.html]()
- [archify/renderers/class/render-class.mjs:19-90]() (for relation to class renderer injection)
- [docs/evidence/class-bus-routing/README.md]()
- [docs/specs/class-bus-routing-validation.md]()

---

# Page: Interactive Viewer Features

# Interactive Viewer Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/references/viewer-runtime.md](archify/references/viewer-runtime.md)
- [archify/renderers/shared/repository-location.mjs](archify/renderers/shared/repository-location.mjs)
- [scripts/browser-test-inventory.mjs](scripts/browser-test-inventory.mjs)
- [test/desktop-reader-browser.test.mjs](test/desktop-reader-browser.test.mjs)
- [test/export-selection-browser.test.mjs](test/export-selection-browser.test.mjs)
- [test/fixtures/workflow-viewport/README.md](test/fixtures/workflow-viewport/README.md)
- [test/fixtures/workflow-viewport/three-lane-remainder.workflow.json](test/fixtures/workflow-viewport/three-lane-remainder.workflow.json)
- [test/reading-address-browser.test.mjs](test/reading-address-browser.test.mjs)
- [test/repository-evidence-types-browser.test.mjs](test/repository-evidence-types-browser.test.mjs)
- [test/repository-evidence.test.mjs](test/repository-evidence.test.mjs)
- [test/semantic-lens-browser.test.mjs](test/semantic-lens-browser.test.mjs)
- [test/semantic-passport.test.mjs](test/semantic-passport.test.mjs)
- [test/tree-branches-browser.test.mjs](test/tree-branches-browser.test.mjs)
- [test/viewer-camera-browser.test.mjs](test/viewer-camera-browser.test.mjs)
- [viewer/export.js](viewer/export.js)
- [viewer/focus.js](viewer/focus.js)
- [viewer/reader-layout.js](viewer/reader-layout.js)
- [viewer/route-probe.js](viewer/route-probe.js)
- [viewer/semantic-lens.js](viewer/semantic-lens.js)
- [viewer/viewer-camera.js](viewer/viewer-camera.js)
- [viewer/viewer-chrome-layout.js](viewer/viewer-chrome-layout.js)

</details>



The Archify interactive viewer is a zero-dependency client-side runtime embedded within every generated HTML artifact. It transforms static SVG diagrams into rich, navigable technical documents by leveraging standard DOM APIs, CSS variables, and embedded semantic metadata [examples/lifecycle-agent-run.html:8-32](). The viewer's initialization script is present in every generated HTML file, setting up the theme and presentation mode based on URL parameters or local storage [archify/assets/template.html:8-32]().

## Core Interaction Systems

The viewer's functionality is partitioned into several "Lenses" and "Probes" that allow users to interrogate the diagram's underlying semantic data.

### Semantic Passport and Authored Reachability
The **Semantic Passport** is a contextual overlay that appears when a node is focused [viewer/focus.js:10-29](). It provides the node's stable identity, deep links, and access to **Relationship Lens** analysis [archify/references/viewer-runtime.md:12]().

*   **Node Focus**: Clicking a node selects it as the primary subject, updating the URL hash (e.g., `#focus=node_id`) for shareability [viewer/focus.js:1509-1510]().
*   **Truthful Context**: The passport displays renderer-owned metadata, including the node's kind (e.g., `backend`, `database`), sublabel, and hierarchical context (e.g., AWS Region or Lifecycle Phase) [viewer/focus.js:11-20]().
*   **Relationship Lens**: An expandable list (`#relationship-lens-list`) within the passport that categorizes traffic into incoming, outgoing, and loop relationships [viewer/focus.js:27]().
*   **Copyable Deep Links**: A dedicated button (`#btn-focus-copy`) allows users to copy a stable URL pointing directly to the focused node using `navigator.clipboard.writeText` [viewer/focus.js:28](). This feature supports embedded reading addresses via `data-reading-link-template` on the `html` element [test/reading-address-browser.test.mjs:105-110]().

Sources:
- [archify/references/viewer-runtime.md:12]()
- [test/reading-address-browser.test.mjs:105-110]()
- [viewer/focus.js:10-29]()
- [viewer/focus.js:1509-1510]()
- [examples/lifecycle-agent-run.html:8-32]()

### Semantic Lens and Legend Bridge
The **Semantic Lens** allows filtering the diagram by node kind. It is bridged to the visual legend via the **Legend Bridge** [viewer/semantic-lens.js:18-19]().

*   **Interactive Legend**: Legend entries with an exact `data-node-kind` meaning act as filter toggles [viewer/semantic-lens.js:121-122]().
*   **Runtime Decoration**: The viewer calculates node counts for each kind at runtime, displaying them in `data-legend-count-badge` elements [viewer/semantic-lens.js:125-134]().
*   **Keyboard Navigation**: The Legend Bridge supports roving tabindex and arrow-key navigation (`ArrowRight`, `ArrowLeft`, `Home`, `End`) [viewer/semantic-lens.js:590-595]().

Sources:
- [viewer/semantic-lens.js:18-19]()
- [viewer/semantic-lens.js:121-122]()
- [viewer/semantic-lens.js:125-134]()
- [viewer/semantic-lens.js:590-595]()

### Route Probe and Journey
The **Route Probe** allows users to inspect the communication path between two endpoints [archify/references/viewer-runtime.md:15]().

*   **Two-Endpoint Shortest-Path**: The viewer calculates the path through authored relationships when a source and target are selected [viewer/route-probe.js:71-103](). The BFS order follows authored DOM edge order for deterministic choices [viewer/route-probe.js:3-6]().
*   **Finder Integration**: The Node Finder morphs into a contextual picker for route endpoints (`route-source` and `route-target`) [viewer/route-probe.js:27-30]().
*   **Journey Animation**: Once a route is resolved, a "journey" animation can be played, highlighting each hop sequentially [viewer/route-probe.js:19-26](). This animation is governed by the `Archify.motionGovernor` [viewer/route-probe.js:119-123]().

Sources:
- [archify/references/viewer-runtime.md:15]()
- [viewer/route-probe.js:3-6]()
- [viewer/route-probe.js:19-26]()
- [viewer/route-probe.js:27-30]()
- [viewer/route-probe.js:71-103]()
- [viewer/route-probe.js:119-123]()

### Semantic Radar and Navigation
*   **Semantic Radar**: A runtime-generated overview map (`#overview-map`) that provides high-level orientation. It tracks the desktop camera and mobile scroll position, highlighting the current viewport in a logical mini-map [archify/references/viewer-runtime.md:13]().
*   **Logical Viewport Tracking**: The radar calculates the `logicalViewport` by mapping `window.scrollY` and `container.scrollLeft` against the SVG's `viewBox` [viewer/viewer-camera.js:100-103]().
*   **Node Finder**: A search interface (`#node-finder`) that allows users to find nodes by ID, label, type, or tag [archify/references/viewer-runtime.md:11](). Selecting a result triggers `Archify.view.reveal()` to frame the node [viewer/node-finder.js:200-201]().

Sources:
- [archify/references/viewer-runtime.md:11]()
- [archify/references/viewer-runtime.md:13]()
- [viewer/node-finder.js:200-201]()
- [viewer/viewer-camera.js:100-103]()

## Visual Controls and Presentation

The viewer provides several global controls to adjust the reading experience and motion behavior.

| Feature | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Motion Governor** | A toggle between "Live" and "Still" modes. | Controls `data-motion` attribute and `trace` animations [archify/references/viewer-runtime.md:33-34](). |
| **Reading Depth** | Semantic zoom that adjusts visibility based on scale. | Transitions between `map`, `read`, and `full` levels [archify/references/viewer-runtime.md:8](). |
| **Adaptive Reader Shell** | A responsive container that prevents desktop overflow. | Dynamically sets `--archify-reader-width` based on viewport ratio [viewer/reader-layout.js:64-67](). |
| **Presentation Stage** | A viewport-filling mode that hides UI chrome. | Triggered via `data-present="true"` in URL or script [viewer/viewer-chrome-layout.js:100-101](). |

### Reading Depth (Semantic Zoom)
The viewer implements three deterministic zoom thresholds to manage information density [archify/references/viewer-runtime.md:8]():
1.  **Map** (< 1.0x): Hides context and fine details to provide a clean overview.
2.  **Read** (>= 1.0x): Shows primary labels and relationship paths.
3.  **Full** (>= 1.75x or Focused): Reveals tags, annotations, and fine-grained metadata.

The `minimumReadableScale()` function in `viewer/reader-layout.js` calculates the smallest scale that keeps node text at a requested floor, ensuring readability [viewer/reader-layout.js:86-109]().

Sources:
- [archify/references/viewer-runtime.md:8]()
- [viewer/reader-layout.js:86-109]()

### Intent Trace
The **Intent Trace** is a pre-click hover interaction. When a user hovers over a node, the viewer sets `data-intent-trace-active` on the SVG, immediately highlighting the one-hop traffic while maintaining the visibility of semantic details for the hovered node [archify/references/viewer-runtime.md:10]().

Sources:
- [archify/references/viewer-runtime.md:10]()

### Reader Layout
The `Archify.readerLayout` module [viewer/reader-layout.js:1-480]() manages the responsive layout of the diagram within the browser window. It dynamically adjusts the diagram's scale and width based on viewport dimensions and content, ensuring readability and preventing overflow. Key aspects include:
*   **Width-First Reading**: For certain diagram types like sequence diagrams, the layout prioritizes fitting the width first [viewer/reader-layout.js:13-14]().
*   **Automatic Sequence Column Fit**: Sequence diagrams can automatically adjust column widths [viewer/reader-layout.js:14]().
*   **Minimum Readable Scale**: Calculates the minimum scale required to keep node and edge text readable, based on `MIN_PROJECTED_NODE_TEXT_PX` [viewer/reader-layout.js:86-109]().
*   **Reader Rail**: Manages the visibility and placement of a side panel for summary cards, adjusting diagram width accordingly [viewer/reader-layout.js:40-52]().

Sources:
- [viewer/reader-layout.js:1-480]()
- [viewer/reader-layout.js:13-14]()
- [viewer/reader-layout.js:40-52]()
- [viewer/reader-layout.js:86-109]()

### Presentation Stage
The Presentation Stage is a full-screen mode that removes viewer chrome and focuses solely on the diagram content. It can be activated via URL parameters or programmatically [archify/references/viewer-runtime.md:34]().

Sources:
- [archify/references/viewer-runtime.md:34]()

## Implementation Architecture

### Data Flow: Code Entity to Interactive DOM
This diagram shows how typed renderers emit the necessary metadata to power the interactive features.

```mermaid
graph TD
    subgraph "Node.js (Code Entity Space)"
        R_ARCH["render-architecture.mjs"]
        R_WORK["render-workflow.mjs"]
        R_SEQ["render-sequence.mjs"]
        R_DATA["render-dataflow.mjs"]
        R_LIFE["render-lifecycle.mjs"]
        TEMPLATE["assets/template.html"]
    end

    subgraph "Browser (DOM Space)"
        SVG["SVG Element"]
        PASSPORT["Semantic Passport"]
        LEGEND["Semantic Lens (Legend Bridge)"]
        RADAR["Semantic Radar"]
        FINDER["Node Finder"]
        MOTION_GOVERNOR["Motion Governor"]
        PRESENTATION_STAGE["Presentation Stage"]
    end

    R_ARCH -->|data-node-kind, data-node-context| TEMPLATE
    R_WORK -->|data-node-kind, data-node-context| TEMPLATE
    R_SEQ -->|data-node-kind, data-node-context| TEMPLATE
    R_DATA -->|data-node-kind, data-node-context| TEMPLATE
    R_LIFE -->|data-node-kind, data-node-context| TEMPLATE
    TEMPLATE -->|Embedded HTML/JS/CSS| SVG
    
    SVG -- "Click Node" --> PASSPORT
    SVG -- "Click Legend Entry" --> LEGEND
    SVG -- "Scroll/Pan" --> RADAR
    SVG -- "Key '/' or Search Input" --> FINDER
    SVG -- "URL param 'present=1'" --> PRESENTATION_STAGE
    SVG -- "User Toggle" --> MOTION_GOVERNOR

    classDef codeEntity fill:#f9f,stroke:#333,stroke-width:2px;
    class R_ARCH,R_WORK,R_SEQ,R_DATA,R_LIFE,TEMPLATE codeEntity;
    classDef browserFeature fill:#9cf,stroke:#333,stroke-width:2px;
    class PASSPORT,LEGEND,RADAR,FINDER,MOTION_GOVERNOR,PRESENTATION_STAGE browserFeature;
```
Sources:
- [archify/assets/template.html]()
- [viewer/focus.js:10-29]()
- [viewer/semantic-lens.js:18-19]()
- [viewer/viewer-camera.js:100-103]()
- [viewer/node-finder.js:200-201]()
- [viewer/viewer-chrome-layout.js:100-101]()
- [archify/references/viewer-runtime.md:33-34]()

### Interactive Features and Their Underlying Mechanisms
This diagram illustrates the relationship between the interactive viewer features and the core client-side modules that implement them.

```mermaid
graph TD
    subgraph "Client-Side Runtime (archify.js)"
        A[Archify Client Global]
        B[Viewer Source Modules]
        C[DOM Manipulation & Event Listeners]
        D[CSS Variable System]
        E[Local Storage]
        F[URLSearchParams]
    end

    subgraph "Interactive Viewer Features"
        SP("Semantic Passport")
        RP("Route Probe")
        SL("Semantic Lens")
        SR("Semantic Radar")
        NF("Node Finder")
        RL("Relationship Lens")
        IT("Intent Trace")
        RD("Reading Depth")
        MG("Motion Governor Toggle")
        PS("Presentation Stage")
        RLENS("Relationship Lens")
    end

    A --> C
    A --> D
    A --> E
    A --> F

    C -- "Node Click" --> SP
    C -- "Node Hover" --> IT
    C -- "Legend Click" --> SL
    C -- "Search Input" --> NF
    C -- "Key '/' " --> NF
    C -- "Scroll/Zoom" --> SR
    C -- "Scroll/Zoom" --> RD
    C -- "Toggle Click" --> MG
    C -- "Node Selection" --> RP
    SP -- "Expands" --> RLENS

    F -- "present=1" --> PS
    E -- "archify-theme" --> D
    D -- "data-theme, data-preset" --> SVG_RENDERING[SVG Rendering]

    B -- "viewer/focus.js" --> SP, RLENS
    B -- "viewer/semantic-lens.js" --> SL
    B -- "viewer/route-probe.js" --> RP
    B -- "viewer/node-finder.js" --> NF
    B -- "viewer/intent-trace.js" --> IT
    B -- "viewer/viewer-camera.js" --> SR, RD
    B -- "viewer/viewer-chrome-layout.js" --> PS
    B -- "viewer/motion-governor.js" --> MG
    B -- "viewer/reader-layout.js" --> RD

    classDef feature fill:#add8e6,stroke:#333,stroke-width:2px;
    class SP,RP,SL,SR,NF,RLENS,IT,RD,MG,PS feature;
    classDef module fill:#f0e68c,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F module;
```
Sources:
- [archify/assets/template.html:8-32]()
- [viewer/focus.js]()
- [viewer/semantic-lens.js]()
- [viewer/route-probe.js]()
- [viewer/node-finder.js]()
- [viewer/intent-trace.js]()
- [viewer/viewer-camera.js]()
- [viewer/viewer-chrome-layout.js]()
- [viewer/motion-governor.js]()
- [viewer/reader-layout.js]()

### Layout Stability and Reader Budget
The **Adaptive Reader Shell** ensures the diagram remains readable across varying screen sizes by calculating a width budget based on the available SVG height [viewer/reader-layout.js:10-11]().

```mermaid
graph TD
    subgraph "Geometry Logic"
        M_READ["desktop-readability.mjs"]
        T_HTML["assets/template.html"]
        V_LAYOUT["viewer/reader-layout.js"]
    end

    subgraph "Browser Layout"
        RO["ResizeObserver"]
        MO["MutationObserver"]
        STABLE["Archify.viewerChromeLayout.whenStable()"]
    end

    M_READ -->|MIN_PROJECTED_NODE_TEXT_PX| V_LAYOUT
    T_HTML -->|Initial Setup| V_LAYOUT
    V_LAYOUT -->|Schedule| RO
    V_LAYOUT -->|Schedule| MO
    RO -->|Remeasure| STABLE
    MO -->|Remeasure| STABLE
    STABLE -->|Set CSS Var| W["--archify-reader-width"]

    classDef codeEntity fill:#f9f,stroke:#333,stroke-width:2px;
    class M_READ,T_HTML,V_LAYOUT codeEntity;
    classDef browserFeature fill:#9cf,stroke:#333,stroke-width:2px;
    class RO,MO,STABLE,W browserFeature;
```

Sources:
- [archify/renderers/shared/desktop-readability.mjs]()
- [archify/assets/template.html]()
- [viewer/reader-layout.js:10-11]()
- [viewer/reader-layout.js:18-19]()
- [viewer/reader-layout.js:86-109]()
- [viewer/viewer-chrome-layout.js:100-101]()

## Keyboard Shortcuts

The viewer supports a robust set of keyboard shortcuts for power users [archify/references/viewer-runtime.md:7]():

*   **`/`**: Open Node Finder (Search) [viewer/node-finder.js:200-201]().
*   **`Esc`**: Clear focus, close menus, or exit Presentation Stage [viewer/focus.js:1509-1510]().
*   **`ArrowDown` / `ArrowUp`**: Navigate search results [viewer/node-finder.js:200-201]().
*   **`Enter`**: Select focused search result [viewer/node-finder.js:200-201]().
*   **`ArrowRight` / `ArrowLeft`**: Navigate legend entries when focused [viewer/semantic-lens.js:590-595]().

Sources:
- [archify/references/viewer-runtime.md:7]()
- [viewer/focus.js:1509-1510]()
- [viewer/node-finder.js:200-201]()
- [viewer/semantic-lens.js:590-595]()

---

# Page: Guided Views and Story System

# Guided Views and Story System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/renderers/shared/repository-location.mjs](archify/renderers/shared/repository-location.mjs)
- [docs/assets/archify-live-proof.gif](docs/assets/archify-live-proof.gif)
- [docs/assets/archify-live-proof.json](docs/assets/archify-live-proof.json)
- [examples/checkout-platform-delta.html](examples/checkout-platform-delta.html)
- [examples/checkout-platform-delta.receipt.json](examples/checkout-platform-delta.receipt.json)
- [test/repository-evidence-types-browser.test.mjs](test/repository-evidence-types-browser.test.mjs)
- [test/repository-evidence.test.mjs](test/repository-evidence.test.mjs)
- [test/tree-branches-browser.test.mjs](test/tree-branches-browser.test.mjs)
- [test/viewer-camera-browser.test.mjs](test/viewer-camera-browser.test.mjs)
- [viewer/viewer-camera.js](viewer/viewer-camera.js)
- [viewer/viewer-chrome-layout.js](viewer/viewer-chrome-layout.js)

</details>



The Guided Views and Story System enables authors to compose a curated, stepwise narrative through complex diagrams. It leverages the `meta.views` array within the JSON IR to define up to five "chapters" that control camera positioning, node focus, visual presets, and presentation context. This system is embedded as a client-side runtime in every generated HTML artifact, providing an interactive **Presentation Stage** that supports both guided linear story progression and shareable story moments.

---

## Narrative Components and Implementation

### Overview of Guided Views

At its core, the story system consumes the `meta.views` array property embedded within the diagram's JSON IR metadata. Each item in this array represents a **Chapter** or **View** — a discrete narrative step specifying:

- Which elements to highlight (`focus` nodes)
- The camera framing (position and zoom)
- Additional narrative context (`note`)
- Visual preset overrides (`visualPreset`, `animation`)

The runtime uses these chapter definitions to synchronize the client viewer’s camera and UI components dynamically, without altering the underlying SVG geometry or node positioning. This preserves the stability and canonical nature of the diagram.

The base SVG remains fully functional and identical to non-guided artifacts, ensuring backward compatibility and seamless integration [examples/web-app.html:1-32]().

---

### Key Runtime Features

| Feature                     | Description                                                                                   |
|-----------------------------|-----------------------------------------------------------------------------------------------|
| **Chapter Rail**            | A visible horizontal rail UI listing all chapters, enabling quick selection and overview.     |
| **Story Beat Navigator**    | Prev/Next controls for linear traversal of chapters, mapping to `meta.views` sequence.       |
| **Follow Camera**           | Programmatic panning and zooming to frame the current chapter’s specified `focus` node(s).   |
| **Director Strip**          | A condensed thumbnail or scrubber for quick story navigation integrated into the viewer UI.  |
| **Anchor Handoff**          | URL fragment handling maps direct link anchors to specific chapters for shared story moments.|
| **Chapter Delta Preview**   | Architecture-specific feature showing changes between chapters via delta visualization.      |
| **Shareable Story Moments**| URL-updatable state allows sharing deep-linked narrative points with stable references.      |

---

### Data Flow from JSON IR to Runtime UI

```mermaid
flowchart TD
  IR[/"JSON IR: meta.views[]"/]
  PARSE[/"Parse meta.views[] into Chapter States"/]
  STORE["Store Current Chapter State"]
  VIEWER_RUNTIME["Viewer Runtime Controls UI + Camera"]
  CHAPTER_RAIL["Render Chapter Rail UI"]
  NAVIGATOR["Story Beat Navigator Controls"]
  CAMERA["Follow Camera: Pan & Zoom to Focus Nodes"]
  URL_HASH["URL Hash fragment / query parameters"]
  SHARE_CUE["Update Shareable Story Moment Links"]
  
  IR --> PARSE
  PARSE --> STORE
  STORE -- updateOnHashChange --> URL_HASH
  URL_HASH -- syncOnLoad/Change --> STORE
  STORE --> VIEWER_RUNTIME
  VIEWER_RUNTIME --> CHAPTER_RAIL
  VIEWER_RUNTIME --> NAVIGATOR
  VIEWER_RUNTIME --> CAMERA
  STORE --> SHARE_CUE
  NAVIGATOR --> STORE
  CHAPTER_RAIL --> STORE
```

This diagram illustrates how the `meta.views` array is parsed into chapters and used by the client-side JavaScript runtime to update the Chapter Rail, camera framing, and navigation UI, all synchronized with URL hash parameters for shareability.

Sources: [examples/web-app.html:1-32](), [docs/gallery/manifest.json:15-23](), [archify/assets/template.html:8-32]()

---

## Authoring Chapters

Authors augment the JSON IR’s `meta` object with a `views` array. Each entry must contain stable node IDs to ensure persistent references. The structure includes properties for chapter identification, labeling, focus targets, and narrative notes.

| Property     | Description                                                          | Notes |
|--------------|----------------------------------------------------------------------|-------|
| `id`         | Unique string identifier for the chapter                            | Used in URL hashes and internal referencing. Validates URL compliance. [docs/gallery/manifest.json:19-21]() |
| `label`      | UI label shown in the Chapter Rail                                  | Text describing the chapter. Appears as a clickable heading. |
| `focus`      | Array of node IDs to highlight and frame                            | Defines the visual center of the view. May include multiple nodes. [docs/gallery/manifest.json:215-216]() |
| `note`       | Narrative text or context displayed alongside the diagram           | Typically markdown or plain text, but sanitized to prevent XSS attacks. |

Authors should constrain the number of chapters to a maximum of five to preserve UI clarity and narrative flow.

---

## System Entity Map: Interaction to Code

This diagram bridges the natural language concepts of the Story System to their concrete code and data entities inside Archify.

```mermaid
graph TD
  subgraph "Narrative Concepts"
    INTENT["Author Intent: Define Narrative Chapters"]
    STEP["User Action: Advance / Go Back Story Beat"]
    FOCUSAREA["Focus Area: Highlight Diagram Nodes"]
    PRESENT["Presentation Mode: Full Screen & Presentation Styling"]
  end

  subgraph "Code Artifacts"
    IR["JSON IR: meta.views[]"]
    URL_HASH["URLSearchParams: e.g. 'view=...', 'theme=...', 'present'"]
    HTML_ATTR["HTML <html> with 'data-present' attribute"]
    RUNTIME["Archify.runtime (Global JS Runtime)"]
    SYNC_VIEW["Function: ARCHIFY_RUNTIME.syncViewFromHash()"]
    PLAYBACK_SCHED["Function: ARCHIFY_RUNTIME.scheduleStoryPlayback()"]
    SHARE_CUE["Function: ARCHIFY_RUNTIME.setShareCueProgress()"]
    ROOT_DOC["document.documentElement"]
  end

  INTENT --> IR
  IR -- "Defines chapters and narrative states" --> SYNC_VIEW
  STEP --> PLAYBACK_SCHED
  SYNC_VIEW -- "Adjusts camera and focus nodes" --> RUNTIME
  PLAYBACK_SCHED -- "Triggers UI updates" --> SHARE_CUE
  SHARE_CUE -- "Updates chapter Rail UI and Share Links" --> RUNTIME
  PRESENT --> URL_HASH
  URL_HASH -- "Resolves to HTML data-present" --> HTML_ATTR
  HTML_ATTR -- "Applied at start for FOUC prevention" --> ROOT_DOC
```

This maps author narrative intent into JS runtime components handling camera synchronization, UI rendering, and shareable URL updates.

Sources: [examples/web-app.html:8-32](), [archify/assets/template.html:11-32](), [docs/gallery/manifest.json:16-23]()

---

## Presentation Stage and Sharing

### Presentation Stage Mode

Presentation Stage mode activates a specialized viewer configured for focused storytelling and high-stakes diagram review. It is toggled with the URL query parameter `?present=1`. When enabled, the `<html>` element acquires a `data-present` attribute that triggers dedicated CSS styling and behavioral adjustments to optimize for presentations and fullscreen navigation [examples/web-app.html:9-11]().

### Shared Anchor Handoff

Support for shared anchors allows links to deep-link into specific story chapters. The runtime listens for changes to the URL hash fragment or query to identify and apply the corresponding chapter view on load or navigation, preserving narrative continuity across distributed shares and bookmarks [examples/web-app.html:15-16]().

### Shareable Story Moments

Each chapter’s progression state is reflected in URL fragments or search parameters, allowing users to share exact story beats. The runtime updates these URLs upon chapter changes, facilitating dissemination of curated insights, review checkpoints, or training moments [docs/gallery/manifest.json:16-16]().

---

## Implementation Details

The Guided Views system is architected as a reactive state machine in the client-side runtime. The core responsibilities and supporting files include:

| Component           | Implementation Location               | Role                                                                                                   |
|---------------------|-------------------------------------|------------------------------------------------------------------------------------------------------|
| Theme Resolver       | `archify/assets/template.html`      | Applies `data-theme` and `data-present` early to avoid FOUC (flash of unstyled content)                 |
| Preset Engine       | `docs/gallery/artifacts/agent-tool-call.workflow.html` | Handles story visual presets like `signal-flow`, `classic`, etc., during story playback               |
| Embedded Awareness  | `archify/assets/template.html`      | Manages `data-embed` attribute for clean embedding in iframe viewers                                   |
| Viewer Camera       | `viewer/viewer-camera.js`            | Manages camera state, panning, zooming, and frame clamping aligned to story chapters                   |
| Story Playback      | Core runtime (injected JS)           | Orchestrates synchronization of chapter state, UI updates, and camera movement based on URL and state|
| UI Controls and Rail | Injected HTML/JS in templates        | Provides Chapter Rail navigation, Story Beat Navigator, and Director Strip UI layers                   |

### Walkthrough: Story State to DOM

This diagram shows how `meta.views` is converted into visible and interactive DOM states.

```mermaid
graph LR
  subgraph "JSON IR Story Config"
    VIEWS["meta.views[n]"]
    IDs["property id: e.g. 'chapter-1'"]
    FOCI["focus: ['nodeId1', 'nodeId2']"]
    PRESET["visualPreset (e.g. 'signal-flow')"]
    ANIM["animation property (e.g. 'trace')"]
  end

  subgraph "Runtime JS Modules"
    ARCHIFY_GLOBAL["Archify global object"]
    CAMERA_JS["viewer-camera.js (camera control)"]
    MOTION_GOV["motion-governor.js (animations)"]
    THEME_JS["theme-system.js"]
    GUIDED_JS["guided-views.js (story system)"]
  end

  subgraph "DOM Elements"
    HTML_ATTR["<html data-theme='...' data-preset='...' >"]
    CHAPTER_RAIL["#chapter-rail UI"]
    STORY_NAVI["#story-beat-navigator UI"]
    FOCUS_NODES["<g data-node-id='...' /> nodes"]
  end

  VIEWS --> GUIDED_JS
  IDs --> GUIDED_JS
  FOCI --> CAMERA_JS
  PRESET --> THEME_JS
  ANIM --> MOTION_GOV

  GUIDED_JS --> CHAPTER_RAIL
  GUIDED_JS --> STORY_NAVI
  CAMERA_JS --> FOCUS_NODES
  THEME_JS --> HTML_ATTR
  MOTION_GOV --> FOCUS_NODES
```

This flow represents how story definitions pass through runtime modules and end in UI components and SVG visual effects.

Sources: [archify/assets/template.html:2-32](), [docs/gallery/manifest.json:24-26](), [examples/web-app.html:2-32]()

---

## Constraints and Validation

The Guided Views and Story System imposes certain constraints for robustness and clarity:

| Constraint             | Description                                                                                                         |
|-----------------------|---------------------------------------------------------------------------------------------------------------------|
| **Max Chapters**      | A maximum of five chapters are supported per diagram to avoid UI overload and narrative dilution.                   |
| **Stable IDs Required** | All focus references must use valid stable node `id`s found in the JSON IR to guarantee reliable camera framing.    |
| **Visual Presets**    | Supports four core visual presets: `classic`, `signal-flow`, `blueprint`, and `editorial`, selectable per chapter. |
| **Motion Governor Compliance** | The system respects user preference for reduced motion. If `animation: "trace"` is specified, animations obey this user setting. |

---

# Summary

The Guided Views and Story System in Archify provides an elegant mechanism for authors to embed dynamic, step-based storytelling into architectural diagrams. By defining discrete chapters with explicit camera targets and narrative context, viewers can engage with complex diagram data in a controlled flow, either browsed manually or automated in presentation mode. URL-aware anchor handling and sharing features make these story moments portable and collaborative.

This system enhances the readability, review effectiveness, and communication richness of Archify's powerful typed diagram ecosystem.

---

Sources:  
[examples/web-app.html:1-32](), [docs/gallery/manifest.json:15-26](), [archify/assets/template.html:8-32](), [docs/gallery/artifacts/agent-tool-call.workflow.html:1-2](), [docs/gallery/artifacts/release-delivery.workflow.html:1-2]()

---

# Page: Viewer Source Modules and Template Assembly

# Viewer Source Modules and Template Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate-viewer.mjs](scripts/generate-viewer.mjs)
- [test/generate-viewer.test.mjs](test/generate-viewer.test.mjs)
- [viewer/README.md](viewer/README.md)
- [viewer/template.source.html](viewer/template.source.html)
- [viewer/viewer.css](viewer/viewer.css)

</details>



This page provides an in-depth technical overview of the client-side viewer components embedded within Archify HTML artifacts. It focuses on the maintainer-only `viewer/` directory, which contains modular source code fragments—JavaScript and CSS—for the viewer’s interactive features. These fragments are merged into a base HTML shell via marker-based assembly defined in `template.source.html`. The final assembled file, `archify/assets/template.html`, is used by all Archify renderers and the installed Skill to deliver the interactive diagram viewer.

The page also details the build workflow managed by the `generate:viewer` and `check:viewer` CLI tasks, ensuring freshness between source fragments and the assembled template.

---

## Viewer Source Modules

The `viewer/` directory houses the various per-feature source fragments that collectively implement the interactive diagram viewer. Each feature is encapsulated as a standalone JavaScript or CSS file. This modular design supports maintainability, incremental updates, and seamless integration into the final template.

### Key Viewer Modules

- **`reader-layout.js`**  
  Controls the Adaptive Reader Layout that manages diagram viewport fitting and responsiveness.

- **`viewer-chrome-layout.js`**  
  Handles UI chrome layout such as the toolbar, side panels, and navigation clearance.

- **`viewer-camera.js`**  
  Implements camera interactions including pan, zoom, and smooth transition animations for fitting the diagram.

- **`semantic-radar.js`**  
  Provides the overview semantic radar map that visually summarizes diagram sections.

- **`motion-governor.js`**  
  Governs viewer motion and animation effects, respecting system preferences like reduced motion.

- **`node-finder.js`**  
  Enables node search functionality with endpoint picking and highlighted selection.

- **`intent-trace.js`**  
  Implements flow visualization tracking "intent" or interactive hover previews over diagram elements.

- **`semantic-lens.js`**  
  Offers semantic zooming and element type previews via lens overlays and legends.

- **`route-probe.js`**  
  Allows users to inspect connection routes with detailed visual diagnostics.

- **`focus.js`**  
  Manages interactive focus and selection states for accessibility and interaction models.

- **`tree-branches.js`**  
  Supports hierarchy expand/collapse behavior, used only on tree diagrams.

- **`export.js` and `export-cleanup.js`**  
  Provide client-side export functionality for raster (PNG/JPEG) and vector (SVG) snapshots, with cleanup tasks to remove transient state. The `export-cleanup.js` module is explicitly nested within `export.js`.

- **`viewer.css`**  
  The core stylesheet defining the viewer's theming, palettes, layout colors, and UI component styles. It supports multiple themes and visual presets as CSS custom properties toggled via HTML `data-theme` and `data-preset` attributes.

Each fragment preserves **classic-script scope** and is carefully ordered so features initialize in the correct dependency sequence without runtime re-initialization. This ensures predictable behavior and minimal startup overhead.

### Module Loading and Scope Details

All JS fragments retain their source bytes and scoped initialization order when injected, avoiding runtime dynamic loading or delayed initialization. The export functionality is the only fragment that owns a nested child fragment (`export-cleanup.js`), requiring special handling during assembly to embed cleanup inside the export closure.

Sources:  
[viewer/README.md:1-125]()  
[viewer/viewer.css:1-209]()  

---

## Template Assembly Process

The viewer source fragments are assembled into the `archify/assets/template.html` HTML shell through a marker-based insertion process. The authoritative HTML shell is defined in the maintainer-editable file `viewer/template.source.html`.

### `template.source.html` Structure and Markers

`template.source.html` establishes the basic HTML scaffold:

- The `<html>` tag includes attributes `data-theme` (e.g., dark/light) and `data-preset` (visual preset selector).
- In `<head>`, meta tags for viewport, generator version, and an embedded theme resolution script are present.
- Fonts are embedded as CSS within `<style id="archify-fonts">` with license header comments.
- Marker comments like `/* ARCHIFY:VIEWER_CSS */` appear inside style blocks.
- Markers such as `/* ARCHIFY:EXPORT */`, `/* ARCHIFY:READER_LAYOUT */`, etc., occur at column zero, positioned within `<script>` blocks ready for source insertion.

An excerpt showing the initial theme resolution embedded script:

```html
<script>
  (function () {
    try {
      var theme = null;
      try {
        var param = new URLSearchParams(window.location.search).get('theme');
        if (param === 'light' || param === 'dark') theme = param;
        if (new URLSearchParams(window.location.search).get('embed') === '1') {
          document.documentElement.setAttribute('data-embed', 'true');
        }
        if (new URLSearchParams(window.location.search).get('present') === '1') {
          document.documentElement.setAttribute('data-present', 'true');
        }
      } catch (_) {}
      if (!theme) {
        try { theme = localStorage.getItem('archify-theme'); } catch (_) {}
      }
      if (theme !== 'light' && theme !== 'dark') {
        theme = window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
      }
      document.documentElement.setAttribute('data-theme', theme);
    } catch (_) {}
  })();
</script>
```

This guarantees that the correct theme applies *before* first paint, preventing flashes of unstyled content (FOUC).

Sources:  
[viewer/template.source.html:1-50]()  

---

### Assembly Logic in `generate-viewer.mjs`

The assembly engine is the Node.js script `scripts/generate-viewer.mjs`. Its main responsibilities are:

- Load the base shell from `viewer/template.source.html`.
- Read each viewer source fragment file (JS or CSS) from the `viewer/` directory.
- Identify injection markers in the shell file, e.g. `/* ARCHIFY:VIEWER_CSS */`.
- Substitute the marker with the corresponding fragment’s content.
  - CSS fragments (like `viewer.css`) are reindented by 4 spaces to fit inside the style block maintaining precise byte offsets.
  - JS fragments are inserted as-is because their markers appear at column zero inside `<script>` blocks.

- Special handling for `export.js`, which owns a nested child fragment `export-cleanup.js`. `export-cleanup.js` is embedded *inside* `export.js` to preserve closure scope and initialization order.

- Finally, the assembled contents are written to the output path: `archify/assets/template.html`.

- When run with `--check`, the script generates the output in-memory and compares it to the existing `template.html` file, erroring out if they differ (indicating stale generated output).

#### Fragment Configuration Table

| Marker                     | Source File             | Indent Spaces | Notes                                   |
| -------------------------- | ----------------------- | ------------- | -------------------------------------- |
| `/* ARCHIFY:VIEWER_CSS */` | `viewer.css`            | 4             | Inserted into `<style>` block in shell |
| `/* ARCHIFY:EXPORT */`      | `export.js`             | 0             | Contains nested child: `export-cleanup.js` |
| `/* ARCHIFY:READER_LAYOUT */` | `reader-layout.js`      | 0             | Various viewer JS modules follow same pattern |
| ...                        | ...                     | ...           |                                      |

Sources:  
[scripts/generate-viewer.mjs:8-80]()  
[viewer/README.md:30-40]()  

---

### Diagram: Viewer Template Assembly Process

```mermaid
graph TD
    subgraph "Viewer Source Modules (viewer/)"
        RL["reader-layout.js"]
        VC["viewer.css"]
        VL["viewer-chrome-layout.js"]
        CAM["viewer-camera.js"]
        RAD["semantic-radar.js"]
        MG["motion-governor.js"]
        NF["node-finder.js"]
        IT["intent-trace.js"]
        SL["semantic-lens.js"]
        RP["route-probe.js"]
        EX["export.js"]
        EC["export-cleanup.js"]
        FOCUS["focus.js"]
        TB["tree-branches.js"]
    end

    shell["template.source.html"] --> gen["scripts/generate-viewer.mjs"]
    RL --> gen
    VC --> gen
    VL --> gen
    CAM --> gen
    RAD --> gen
    MG --> gen
    NF --> gen
    IT --> gen
    SL --> gen
    RP --> gen
    EX --> gen
    EC --> gen
    FOCUS --> gen
    TB --> gen

    gen --> assembled["archify/assets/template.html"]

    subgraph "Freshness Workflow"
        gen --> check["--check mode"]
        check --> decision{"Is template.html fresh?"}
        decision -- No --> error["Throw stale error"]
        decision -- Yes --> success["Pass"]
    end
```

This visualization shows how individual JS/CSS fragments are combined into the runtime viewer shell via marker-based insertion. The generated template is validated for freshness by comparing against source modules.

Sources:  
[scripts/generate-viewer.mjs:14-80]()  
[viewer/README.md:20-40]()  

---

## Freshness Workflow: `generate:viewer` and `check:viewer`

To ensure synchronization between viewer source fragments and the assembled HTML shell, Archify provides two npm scripts:

### `npm run generate:viewer`

- Runs `node scripts/generate-viewer.mjs` without flags.
- Reads all viewer source fragments and inserts them into `template.source.html`.
- Writes out the merged `archify/assets/template.html`.
- Must be run after editing any viewer source code (JS/CSS) or the `template.source.html` shell.
- Outputs a deterministic, reproducible template HTML file.

### `npm run check:viewer`

- Runs `node scripts/generate-viewer.mjs --check`.
- Does not write to disk.
- Compares the would-be generated output with the existing `archify/assets/template.html`.
- If differences exist, the script fails with an error indicating stale output.
- Integrated as a crucial consistency check in the full test suite (`npm test`), preventing outdated viewer source from slipping into distribution.
- Validates that all viewer source changes are reflected in the generated template.

These scripts uphold the principle that `archify/assets/template.html` is a **generated artifact**, not source-editable. Release workflows require explicit regeneration to avoid runtime mismatches or missing viewer features.

Sources:  
[viewer/README.md:20-26]()  
[scripts/generate-viewer.mjs:70-79]()  

---

## Summary

The Archify viewer interactive runtime is composed of many specialized JavaScript modules and CSS styles, developed as modular, feature-specific source fragments inside the `viewer/` directory. These fragments are combined into a unified `template.html` runtime shell through a marker-based assembly process orchestrated by `scripts/generate-viewer.mjs`.

This design provides:

- Modular, maintainable viewer feature development.
- Precise control over viewer runtime structure and loading order.
- A deterministic, reproducible generated artifact consumed uniformly by all renderers and installer workflows.
- Automated validation of freshness to avoid deployment errors.

Maintainers editing viewer code must run `npm run generate:viewer` to regenerate the template. The CI and full test suites will enforce this via the `npm run check:viewer` freshness check.

This careful architecture of modular source fragments and marker-based assembly ensures that Archify’s interactive diagram viewer remains robust, up-to-date, and feature-complete across all generated artifacts.

---

# Appendix: Selected Key Files

| File                         | Description                                       |
|------------------------------|-------------------------------------------------|
| `viewer/template.source.html`| Base HTML shell with injection markers for viewer source fragments and font embeddings. |
| `viewer/viewer.css`           | Central, theme-variable-based CSS stylesheet for the viewer UI and semantic palettes. |
| `scripts/generate-viewer.mjs` | Node.js script to assemble source fragments into `archify/assets/template.html`. Handles reindentation and nested insertion. |
| `viewer/README.md`            | Maintainer documentation describing viewer source organization, feature modules, and export contract details. |

---

Sources Summary:

- [viewer/template.source.html:1-144]()  
- [viewer/viewer.css:1-209]()  
- [viewer/README.md:1-125]()  
- [scripts/generate-viewer.mjs:8-80]()  
- [viewer/README.md:20-26]()

---

# Page: Validation and Quality Assurance

# Validation and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/renderers/architecture/labels.mjs](archify/renderers/architecture/labels.mjs)
- [archify/renderers/architecture/render-architecture.mjs](archify/renderers/architecture/render-architecture.mjs)
- [archify/renderers/dataflow/render-dataflow.mjs](archify/renderers/dataflow/render-dataflow.mjs)
- [archify/renderers/lifecycle/README.md](archify/renderers/lifecycle/README.md)
- [archify/renderers/lifecycle/render-lifecycle.mjs](archify/renderers/lifecycle/render-lifecycle.mjs)
- [archify/renderers/shared/geometry.mjs](archify/renderers/shared/geometry.mjs)
- [archify/renderers/shared/route-quality.mjs](archify/renderers/shared/route-quality.mjs)
- [archify/renderers/workflow/render-workflow.mjs](archify/renderers/workflow/render-workflow.mjs)
- [archify/scripts/check-render-output.mjs](archify/scripts/check-render-output.mjs)
- [package.json](package.json)
- [scripts/run-browser-tests.mjs](scripts/run-browser-tests.mjs)
- [scripts/run-tests.mjs](scripts/run-tests.mjs)
- [scripts/test-runner-options.mjs](scripts/test-runner-options.mjs)
- [test/browser-gate.test.mjs](test/browser-gate.test.mjs)
- [test/compatibility-gate.test.mjs](test/compatibility-gate.test.mjs)
- [test/lifecycle-layout.test.mjs](test/lifecycle-layout.test.mjs)
- [test/release-package-gates.test.mjs](test/release-package-gates.test.mjs)
- [test/repository-evidence-types.test.mjs](test/repository-evidence-types.test.mjs)
- [test/repository-test-runner.test.mjs](test/repository-test-runner.test.mjs)

</details>



Archify employs a robust multi-layer validation system designed to guarantee that diagrams are valid by structure, visually clear, and free of layout defects. This is especially critical because the system integrates LLM-driven coordinate placement where mistakes in visual semantics or spatial organization can occur. The validation pipeline acts as a safety net providing both mechanical correctness and detailed feedback to guide iterative refinement.

## Multi-Layer Validation Overview

The validation workflow comprises several distinct phases, each responsible for enforcing different constraints on the diagram input and output. Together they ensure end-to-end correctness from JSON IR to polished SVG visual output.

| Layer               | Code Module / Script              | Responsibility                                                                                   |
| ------------------- | -------------------------------- | ----------------------------------------------------------------------------------------------- |
| **Schema Validation**| `ajv` validators, `cli.mjs`      | Ensures the input JSON conforms to the expected schema: correct types, required fields, enums.  |
| **Layout and Composition Gates** | Typed diagram renderers (e.g. `render-architecture.mjs`, `render-dataflow.mjs`) | Enforce geometry rules specific to diagram types: boundary padding, overlap avoidance, label fit. |
| **Post-Render Artifact Checking** | `scripts/check-render-output.mjs`                   | Inspects the final SVG artifact for rendering anomalies such as non-finite numbers, diagonal arrows, legend collisions. |
| **Testing and CI Infrastructure**     | `test/` directory scripts, GitHub Actions workflows   | Provides a large suite of tests (golden file, layout rules, browser-based visual checks) and enforces quality at CI/CD gates. |

### High-Level Validation Data Flow

This diagram illustrates the relationship between natural language concepts (like "JSON IR" or "validation") and their specific code entities inside Archify.

```mermaid
graph LR
  subgraph "Natural Language Space"
    JSON_IR["JSON IR Input"]
    ValidationLogic["Validation Logic"]
    PostRenderChecks["Post-Render Artifact Checker"]
    TestInfra["Testing & CI Infrastructure"]
  end

  subgraph "Code Entity Space"
    CLI("bin/archify.mjs")
    Validator("validator.mjs + ajv schemas")
    RenderArch("renderers/architecture/render-architecture.mjs")
    RenderDataflow("renderers/dataflow/render-dataflow.mjs")
    CheckOutput("scripts/check-render-output.mjs")
    TestSuite("test/*.test.mjs + run-tests.mjs")
    GitHubActions("github/workflows/ci.yml, release.yml, dsh.yml")
  end

  JSON_IR -->|input JSON validated| CLI
  CLI -->|calls ajv validate| Validator
  CLI -->|loads diagram| RenderArch
  CLI -->|loads diagram| RenderDataflow
  RenderArch -->|geometry/layout checks| Validator
  RenderDataflow -->|geometry/layout checks| Validator
  CLI -->|check cmd| CheckOutput
  CheckOutput -->|analyzes SVG output| PostRenderChecks
  TestInfra -->|runs tests| TestSuite
  TestInfra -->|CI gates| GitHubActions
  Validator -->|schemas| JSON_IR
```

Sources: [archify/renderers/architecture/render-architecture.mjs:60-80](), [archify/scripts/check-render-output.mjs:1-137](), [archify/renderers/dataflow/render-dataflow.mjs:8-23](), [scripts/run-tests.mjs:1-53]()

---

## 1. Post-Render Artifact Checker

The last line of defense is the **Post-Render Artifact Checker** implemented in `scripts/check-render-output.mjs`. This node script performs a detailed scan of the generated HTML, focusing on the embedded SVG representation of the diagram.

Key responsibilities include:

- **Single SVG Block**: Validates there is exactly one `<svg>` element in the HTML output.
- **Finite Value Enforcement**: Searches for illegal `NaN`, `undefined`, or `Infinity` tokens within numeric SVG attributes which could cause rendering crashes or visual corruption.
- **Orthogonal Arrow Rule**: Detects any diagonal line segments in arrows that are expected to be strictly orthogonal or explicitly styled straight routes. Diagonal segments often indicate routing bugs.
- **Legend Clearance**: Ensures arrows or labels do not overlap the reserved legend area, preserving clarity.
- **Crossing and Corridor Analysis**: Uses geometry utilities to identify ambiguous routing corridors, border routing issues, and excessive route bends or stretch.
- **Desktop Readability Enforcement**: For diagrams marked with showcase or strict quality profiles, it projects label font sizes to a standard viewport and flags insufficiently legible text.

The checker can be executed directly via CLI with a command like:

```bash
node scripts/check-render-output.mjs output/diagram.html
```

For in-depth details, see the child page: [Post-Render Artifact Checker](#5.1).

Sources: [archify/scripts/check-render-output.mjs:1-151](), [archify/scripts/check-render-output.mjs:130-149]()

---

## 2. Testing Infrastructure

Archify maintains a comprehensive test suite to verify correctness across all layers:

- **Golden-File Regression**: Tests compare rendered artifacts against known good HTML/SVG snapshots to detect regressions in output visuals.
- **Layout Rules Coverage**: Targeted tests in the `layout-rules.test.mjs` file execute layout enforcement functions and assert clear, actionable diagnostics for violations like node overlap or label collision.
- **Artifact Checker Tests**: Validates that the post-render checking script correctly identifies all known artifact anomalies.
- **Browser/Headless Tests**: Browser-based tests run with Chromium (controlled in `scripts/run-browser-tests.mjs`) inspect final rendered artifacts in a real environment for runtime verification.
- **CLI Integration Tests**: Exercises the CLI subcommands including `render`, `validate`, and `check` in isolated conditions.
- **Fixture Management**: Tests operate on fixtures in the `examples/` folder for realistic coverage, including degraded mode and schema migration cases.

To run the full test suite, simply use:

```bash
node scripts/run-tests.mjs
```

For a detailed exploration, consult: [Testing Infrastructure](#5.2).

Sources: [scripts/run-tests.mjs:1-53](), [test/lifecycle-layout.test.mjs:1-75](), [scripts/run-browser-tests.mjs:1-52]()

---

## 3. CI/CD and Distribution

Automated quality assurance is enforced in Archify’s continuous integration pipeline hosted on GitHub Actions:

- **Scope Selection and Parallelism**: The CI workflow identifies affected tests and runs them efficiently based on changed files to optimize time.
- **Multi-Version Node Testing**: Ensures the codebase operates correctly on multiple Node.js versions (20 and 22).
- **Build and Zip Validation**: Confirms the checked-in `archify.zip` skill archive matches the current source exactly, essential for delivery and release integrity.
- **Release Automation**: Automated workflows perform packaging, versioning, staging, and enforcement of deterministic builds to avoid accidental drift.
- **Quality Gates**: Checks include package smoke tests, identity verification, and `skill-update` manifest validations.

The workflows can be found in the repository’s `.github/workflows/` directory and are triggered automatically on PRs and releases.

For a full description, see: [CI/CD and Distribution](#5.3).

Sources: (described in summary, see repo `.github/workflows/`)

---

## 4. Actionable Feedback Loop for LLM-Driven Repair

A key feature of Archify's validation system is its ability to provide **Actionable Validator Hints** when layout or schema errors occur. Rather than simply failing, validation routines leverage diagnostics extended with:

- **Suggested Fix Coordinates**: Precise x/y adjustments or resize hints.
- **Annotated Instance Paths**: Pointer paths within the JSON schema structure to the erroneous data.
- **Structured Repair Receipts**: Machine-readable objects summarizing issues and fix propositions.

This is particularly vital for LLM-driven iteration where the agent skill can consume validation feedback to refine JSON IR diagrams in a closed loop.

### Validation Execution Example (Overlap)

```mermaid
sequenceDiagram
    participant AgentLLM as Agent (LLM)
    participant CLI as "bin/archify.mjs"
    participant Renderer as "render-dataflow.mjs"
    participant Geometry as "geometry.mjs"

    AgentLLM->>CLI: Submit JSON IR with overlapping nodes
    CLI->>Renderer: Invoke layout validation
    Renderer->>Geometry: Call rectsOverlap(nodeA, nodeB)
    Geometry-->>Renderer: Returns true (overlap detected)
    Renderer->>CLI: throwDiagnosticProblems({ detail: "nodes too close", fix: {...} })
    CLI-->>AgentLLM: Output hint with precise remediation coordinates
```

This form of communication enables automated or assisted repair workflows where visual defects discovered by the system can guide corrective actions effectively.

---

## Summary

Archify’s validation and quality assurance system is designed for layered defense:

- **Schema Validation** ensures input JSON integrity.
- **Layout and Composition Gates** enforce correct visual relationships and spacing.
- **Post-Render Artifact Checks** catch errors invisible in JSON but manifest in rendered SVG.
- **Extensive Testing and CI** guarantees reliability over time and across environments.

These layers enable Archify to deliver professional-grade diagrams trusted in both human and automated workflows.

---

## See Also

- [Post-Render Artifact Checker](#5.1)
- [Testing Infrastructure](#5.2)
- [CI/CD and Distribution](#5.3)

---

Sources:

- [archify/renderers/architecture/render-architecture.mjs:50-80]()
- [archify/renderers/dataflow/render-dataflow.mjs:8-23]()
- [archify/scripts/check-render-output.mjs:1-151]()
- [scripts/run-tests.mjs:1-53]()
- [scripts/run-browser-tests.mjs:1-52]()
- [test/lifecycle-layout.test.mjs:1-75]()

---

# Page: Post-Render Artifact Checker

# Post-Render Artifact Checker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/renderers/architecture/labels.mjs](archify/renderers/architecture/labels.mjs)
- [archify/renderers/architecture/render-architecture.mjs](archify/renderers/architecture/render-architecture.mjs)
- [archify/renderers/dataflow/render-dataflow.mjs](archify/renderers/dataflow/render-dataflow.mjs)
- [archify/renderers/lifecycle/README.md](archify/renderers/lifecycle/README.md)
- [archify/renderers/lifecycle/render-lifecycle.mjs](archify/renderers/lifecycle/render-lifecycle.mjs)
- [archify/renderers/shared/geometry.mjs](archify/renderers/shared/geometry.mjs)
- [archify/renderers/shared/route-quality.mjs](archify/renderers/shared/route-quality.mjs)
- [archify/renderers/workflow/render-workflow.mjs](archify/renderers/workflow/render-workflow.mjs)
- [archify/scripts/check-render-output.mjs](archify/scripts/check-render-output.mjs)
- [test/lifecycle-layout.test.mjs](test/lifecycle-layout.test.mjs)
- [test/render-failure-diagnostics.test.mjs](test/render-failure-diagnostics.test.mjs)

</details>



The **Post-Render Artifact Checker** is a final-stage validation step that inspects the generated SVG/HTML diagram artifact produced by Archify renderers. Unlike schema validation or logical layout checks operating on the input JSON IR, this checker analyzes the **rendered SVG output** to detect geometry inconsistencies, visual artifacts, and quality gate violations that affect the technical correctness and readability of the final diagram.

It is implemented in the script `scripts/check-render-output.mjs` and integrated with the Archify CLI as the `check` command, enabling automated quality assurance during delivery and testing phases.

---

## Purpose and Scope

The Post-Render Artifact Checker performs a comprehensive analysis of the rendered SVG artifact embedded in the final output HTML file. Its aims include:

- Ensuring that the SVG contains exactly one `<svg>` block (`single_svg`).
- Verifying all numeric attributes are finite numbers (`finite_svg`).
- Validating arrows maintain orthogonality in their segmented routing (`orthogonal_arrows`).
- Confirming sufficient clearance between route labels and relationship paths (`label/route clearance`).
- Detecting any overlaps with the diagram legend (`legend_clearance`).
- Identifying malformed or ambiguous relationship crossings and corridors.
- Preventing relationship border runs where arrows run along container edges.
- Enforcing quality profiles including desktop readability and route rhythm rules.
- Serving as a final gate before diagram delivery or publication.

The checker thus safeguards against regressions and subtle bugs in layout, routing, or SVG generation that cannot be caught by JSON validation alone.

### Usage and Integration

- Invoked directly by `archify check <diagram.html>` CLI command.
- Automatically run by `archify deliver` before overwriting output artifacts.
- Used in CI test suites to verify that known example diagrams pass artifact checks without errors.

---

## Core Checks Implemented

### 1. Single SVG (`single_svg`)

The checker verifies the HTML input contains exactly one `<svg>` element block to prevent multiple embedded diagrams or template errors.

```js
const svgMatches = [...html.matchAll(/<svg\b[\s\S]*?<\/svg>/gi)];
addCheck('single_svg', svgMatches.length === 1, [`found ${svgMatches.length} <svg> block(s)`]);
```
Source: [archify/scripts/check-render-output.mjs:108-111]()

### 2. Finite SVG Attributes (`finite_svg`)

All numerical SVG attribute values are scanned for non-finite tokens such as `NaN`, `undefined`, or `Infinity`. These usually indicate rendering or layout computation errors.

```js
const nonFiniteAttrs = collectNonFiniteAttrs(svg);
addCheck('finite_svg', nonFiniteAttrs.length === 0, nonFiniteAttrs);
```

The helper `collectNonFiniteAttrs()` parses the SVG to locate any attributes violating numeric sanity.

Source: [archify/scripts/check-render-output.mjs:118-120]()

### 3. Orthogonal Arrows (`orthogonal_arrows`)

Arrows in technical diagrams should use orthogonal (horizontal/vertical) segments or explicitly authored straight-line routes. The checker:

- Collects arrow paths before the legend region.
- Decomposes their path data into segments.
- Detects any diagonal segments (both X and Y change simultaneously).
- Flags any violations with arrow identity and segment number.

```js
const arrows = collectArrows(beforeLegend, workflowV2);
const diagonal = arrows.flatMap((arrow) => diagonalStraightSegments(arrow).map((segment) => ({ arrow, ...segment })));
addCheck(
  'orthogonal_arrows',
  diagonal.length === 0,
  diagonal.map(({ arrow, segmentIndex }) => `${arrow.kind} ${arrow.index} segment ${segmentIndex + 1}: expected an orthogonal segment or an explicitly authored direct straight route; ${arrow.raw}`),
);
```

Source: [archify/scripts/check-render-output.mjs:131-137]()

### 4. Legend Clearance (`legend_clearance`)

The checker identifies the legend area demarcated by the HTML comment `<!-- Legend -->` in the SVG and collects bounding boxes of legend items. It verifies that relationship routes do not enter or overlap the legend bounding box, ensuring label and arrow clearance in final composition.

```js
const legendStart = svg.indexOf('<!-- Legend -->');
const beforeLegend = legendStart >= 0 ? svg.slice(0, legendStart) : svg;
// ... collision detection logic ...
```

Source: [archify/scripts/check-render-output.mjs:120-122]()

---

## Composition Quality Gates

The checker applies a series of quality assurance rules that aggregate results from shared geometry functions in `renderers/shared/geometry.mjs`. These analyze route topology, label placements, and spatial relationships between diagram elements:

| Rule Code                     | Description                                                                   | Severity at Showcase Profile |
|-------------------------------|-------------------------------------------------------------------------------|------------------------------|
| `composition/container-border-run`  | Detects arrows running directly along container edges, violating clarity.  | Error                        |
| `composition/label-route-clearance` | Ensures labels keep minimum clearance from other routes, preventing occlusion.| Error                        |
| `composition/proper-crossing`        | Identifies ambiguous or improper relationship crossings in routing.        | Error                        |
| `composition/desktop-readability`    | Enforces minimal projected text size for labels on desktop viewport.       | Error                        |
| `composition/route-rhythm`            | Detects excessive bends or segment stretch over recommended thresholds.    | Error                        |
| `composition/ambiguous-corridor`     | Flags corridors shared by multiple conflicting routes causing ambiguity.   | Error                        |

The data-quality-profile (from SVG attribute) controls whether violations are treated as errors or warnings.

Source: [archify/scripts/check-render-output.mjs:113-147]()

---

## Technical Implementation Details

### Data Flow and Analysis Steps

1. **Input Reading:** HTML file is read as a UTF-8 string; SHA-256 hash is computed for artifact fingerprinting.
2. **SVG Extraction:** The script matches `<svg>...</svg>` blocks expecting exactly one.
3. **Attribute Parsing:** Parses the SVG root tag attributes into a map for metadata extraction.
4. **Non-Finite Attribute Search:** Searches all numeric attributes for invalid tokens.
5. **Reader Contract Acquisition:** Applies layout and readability rules based on embedded data-quality-profile and diagram type metadata.
6. **Arrow Collection and Segment Parsing:** Extracts arrow routes and tabulates segments for orthogonality and crossing checks.
7. **Label and Legend Clearance:** Retrieves label bounding boxes and legend bounding boxes and tests route collisions.
8. **Corridor and Route Rhythm Checks:** Verifies spaces shared between routes and analyzes bends, stretch, and rhythm consistency.
9. **Compose Results:** Aggregates all findings into a JSON result object with named checks, boolean status, messages, and metrics.
10. **Output:** Outputs structured JSON suitable for CLI consumption and downstream tooling.

---

### Key Functions and Entities

| Name                         | Role / Description                                                                                                                                 | File / Lines                         |
|------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------|
| `collectNonFiniteAttrs(svg)` | Detects non-finite numeric attributes (`NaN`, `undefined`, `Infinity`) within the SVG markup.                                                       | [archify/scripts/check-render-output.mjs:101-142]() |
| `collectArrows(svg, isWorkflowV2)` | Extracts relationship arrow data including points, from/to nodes, label locations, and path descriptions.                                     | [archify/scripts/check-render-output.mjs:131-147]() |
| `diagonalStraightSegments(arrow)` | Detects arrow path segments that are diagonal (both horizontal and vertical coordinates change).                                                | [archify/scripts/check-render-output.mjs:132-136]() |
| `collectRelationshipCrossings(arrows, isWorkflowV2)` | Determines crossings between relationship routes, categorizing resolved and ambiguous crossings.                                        | [archify/scripts/check-render-output.mjs:138-143]() |
| `collectBorderRuns(input)`   | Identifies routes running along container edges, a clarity violation.                                                                              | [archify/scripts/check-render-output.mjs:146-150]() |
| `collectLabelRouteClearance(svg)` | Evaluates spatial clearance between labels and routes to ensure label legibility.                                                                | [archify/renderers/shared/geometry.mjs:25-55]() (invoked by checker) |
| `collectAmbiguousCorridors(routes)` | Detects corridor usage where multiple edges share the same spatial segment ambiguously.                                                        | [archify/renderers/shared/geometry.mjs:5-66]() (invoked by checker) |

---

### Diagram: Logical Requirements to Code Entities

```mermaid
graph TD
    R1["No Non-Finite Values (NaN/Infinity)"]
    R2["No Diagonal Arrow Segments"]
    R3["No Multiple SVG Blocks"]
    R4["Legend Obstruction Check"]
    R5["Composition: Proper Crossing Checks"]
    R6["Composition: Border Runs Detection"]
    R7["Composition: Label and Route Clearance"]
    R8["Composition: Ambiguous Corridor Detection"]

    F1["collectNonFiniteAttrs(svg)"]
    F2["collectArrows(svg) + diagonalStraightSegments(arrow)"]
    F3["<svg> block regex matching"]
    F4["Legend bounding box collision logic"]
    F5["collectRelationshipCrossings(arrows)"]
    F6["collectBorderRuns(input)"]
    F7["collectLabelRouteClearance(svg)"]
    F8["collectAmbiguousCorridors(routes)"]

    R1 --> F1
    R2 --> F2
    R3 --> F3
    R4 --> F4
    R5 --> F5
    R6 --> F6
    R7 --> F7
    R8 --> F8
```

_Sources: [archify/scripts/check-render-output.mjs:5-147](), [archify/renderers/shared/geometry.mjs:5-80]()_

---

### CLI Integration Flow

The checker is invoked by the CLI `check` command, which runs the node script and prints a structured JSON result with status and issue details.

```mermaid
sequenceDiagram
    actor User
    participant CLI as "bin/archify.mjs"
    participant Checker as "scripts/check-render-output.mjs"
    participant FS as "Filesystem"

    User->>CLI: `archify check diagram.html`
    CLI->>FS: Read diagram.html
    FS-->>CLI: Diagram contents
    CLI->>Checker: Spawn node check-render-output.mjs with diagram.html
    Checker->>FS: Re-read diagram.html (sync)
    Checker->>Checker: Perform SVG extraction & checks
    Checker-->>CLI: JSON diagnostic report
    CLI->>User: Display pass/fail status & details
```

Sources: [archify/bin/archify.mjs:24-24](), [archify/scripts/check-render-output.mjs:20-41]()

---

## Additional Technical Details

### Parsing and Analyzing Paths for Orthogonality

The checker parses `d` attributes of arrow paths manually to decompose them into vector points, recognizing SVG commands like `M`, `L`, `H`, `V`, both absolute (`M`) and relative (`m`).

Then it checks consecutive point pairs for diagonal movement, which is not allowed unless part of a fully straight authored route.

### Readability and Label Clearance Metrics

The checker leverages the shared desktop readability module `renderers/shared/desktop-readability.mjs` exporting constants like:

- `MIN_PROJECTED_NODE_TEXT_PX` (minimal readable text height in pixels),
- `DESKTOP_READABILITY_VIEWPORT` (viewport width used for scaling),

to measure the effective font size projected when displayed and flag any undersized text.

Label clearance is analyzed by geometric intersection tests between bounding boxes of labels and route paths (using `rectsOverlap`, `segmentRectClearance` from `geometry.mjs`).

### Corridor Ambiguity and Route Rhythm

Corridor ambiguity arises when multiple routes share the same corridor segment, causing confusion and potential visual overlay damage.

Route rhythm relates to bends and stretching in route polyline paths; excessive bends or extended straight stretches harm diagram clarity. The checker measures suggested limits and reports violations with metrics like bend count per relationship and segment pixel lengths.

---

# Summary

The Post-Render Artifact Checker (`scripts/check-render-output.mjs`) is a vital component in Archify’s validation and quality assurance:

- It analyzes the fully rendered SVG markup, not just input JSON.
- Detects geometry, routing, and label layout issues invisible during JSON validation.
- Provides structured JSON diagnostics for CLI integration and automation.
- Applies both exact and heuristic rules for orthogonality, clearance, crossings, and overall layout quality.
- Supports multiple diagram types by inferring rendering contracts from SVG data attributes.

Its integration into CLI commands (`check`, `deliver`) and test suites ensures that the Archify pipeline always produces visually and technically sound artifacts ready for professional use.

---

Sources:  
[archify/scripts/check-render-output.mjs:1-151]()  
[archify/bin/archify.mjs:24-24]()  
[archify/renderers/shared/geometry.mjs:1-165]()  
[archify/renderers/shared/desktop-readability.mjs:1-20]()  
[archify/test/render-output-checks.test.mjs:12-23]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/bin/preview.mjs](archify/bin/preview.mjs)
- [archify/renderers/shared/owned-temp-directory.mjs](archify/renderers/shared/owned-temp-directory.mjs)
- [docs/reviews/dev-stability-repair-20260922.md](docs/reviews/dev-stability-repair-20260922.md)
- [package.json](package.json)
- [scripts/ci-scope.mjs](scripts/ci-scope.mjs)
- [scripts/run-affected-tests.mjs](scripts/run-affected-tests.mjs)
- [scripts/run-browser-tests.mjs](scripts/run-browser-tests.mjs)
- [scripts/run-tests.mjs](scripts/run-tests.mjs)
- [scripts/run-windows-path-tests.mjs](scripts/run-windows-path-tests.mjs)
- [scripts/test-runner-options.mjs](scripts/test-runner-options.mjs)
- [test/browser-gate.test.mjs](test/browser-gate.test.mjs)
- [test/ci-scope.test.mjs](test/ci-scope.test.mjs)
- [test/compatibility-gate.test.mjs](test/compatibility-gate.test.mjs)
- [test/core-smoke.test.mjs](test/core-smoke.test.mjs)
- [test/fixtures/workflow-dense-automatic.json](test/fixtures/workflow-dense-automatic.json)
- [test/layout-rules.test.mjs](test/layout-rules.test.mjs)
- [test/release-package-gates.test.mjs](test/release-package-gates.test.mjs)
- [test/repository-evidence-types.test.mjs](test/repository-evidence-types.test.mjs)
- [test/repository-test-runner.test.mjs](test/repository-test-runner.test.mjs)
- [test/temp-cleanup.test.mjs](test/temp-cleanup.test.mjs)
- [test/visual-check.test.mjs](test/visual-check.test.mjs)
- [test/workflow-compiler-hard-contract.test.mjs](test/workflow-compiler-hard-contract.test.mjs)
- [test/workflow-migration.test.mjs](test/workflow-migration.test.mjs)
- [test/workflow-placed-label-evidence.test.mjs](test/workflow-placed-label-evidence.test.mjs)
- [test/workflow-routing-clarity.test.mjs](test/workflow-routing-clarity.test.mjs)

</details>



The Archify testing infrastructure comprises a comprehensive, layered suite that validates deterministic rendering, schema correctness, layout logic, and end-to-end workflows. It includes golden-file regression tests, fine-grained layout rule coverage, core geometry unit tests, CLI integration verification, browser/Chrome DevTools Protocol (CDP) tests, and fixture-driven scenarios. The infrastructure also supports degraded-mode tests to ensure functionality without AJV schema validation, and uses a smart affected-test selection system for efficient CI runs. The test runners are orchestrated primarily via `scripts/run-tests.mjs` and `scripts/run-browser-tests.mjs`.

---

## Overview and Scope

This testing infrastructure verifies:

- Correct JSON IR (Intermediate Representation) schema compliance and layout validation.
- Precise pixel and SVG output stability against golden files.
- Layout logic rules across diagram types via mutation-triggered failures.
- Geometry algorithms correctness in shared coordinate and route calculations.
- CLI commands' behavior for validate, deliver, migrate, preview, and compare flows.
- Browser-level rendering correctness and headless Chrome interaction via CDP.
- Fixtures usage for reliable example inputs and real repository scenarios.
- Parallelization, test sharding, and cross-platform (including Windows path semantics) coverage.
- Smart test selection for changed code ownership via `scripts/run-affected-tests.mjs` and `scripts/ci-scope.mjs`.

This page documents key implementation details, data flows, test actor classes/functions, and CI test selection strategy.

Sources:  
[archify/test/golden.mjs:1-164](), [archify/test/layout-rules.test.mjs:1-179](), [archify/test/geometry.test.mjs:1-80](),  
[archify/test/visual-check.test.mjs:1-167](), [scripts/run-tests.mjs:1-53](), [scripts/run-browser-tests.mjs:1-52](), [scripts/run-affected-tests.mjs:1-41](), [scripts/ci-scope.mjs:1-94]()

---

## Test Suite Structure and Data Flow

The overall test execution pipeline initiates from `scripts/run-tests.mjs` for native Node tests and `scripts/run-browser-tests.mjs` for browser-dependent tests. Both solve test selection, concurrency, and sharding based on environment flags and CLI args.

```mermaid
graph TD
  direction LR

  A["scripts/run-tests.mjs"] --> B["Node Test Suites"]
  A --> C["CLI Integration Tests"]
  A --> D["Golden File Regression"]
  A --> E["Layout Rules Coverage"]
  A --> F["Geometry Unit Tests"]
  A --> G["Degraded Mode Tests"]
  B --> CLI_BIN["bin/archify.mjs"]
  B --> RENDERERS["renderers/*/render-*.mjs"]
  B --> SHARED_LIBS["renderers/shared/*.mjs"]

  H["scripts/run-browser-tests.mjs"] --> I["Browser Test Inventory (test/browser-*.test.mjs)"]
  I --> CHROME_BINARY["Real Chrome Executable"]
  I --> VISUAL_CHECK_BIN["bin/visual-check.mjs"]
  I --> BROWSER_ARTIFACTS["Temporary env: caches, sidecars"]

  subgraph "Examples & Fixtures"
    EXAMPLES_JSON["examples/*.json"]
    GOLDEN_HTML["examples/*-rendered.html"]
    FIXTURES_JSON["test/fixtures/*.json"]
  end

  D --> EXAMPLES_JSON
  D --> GOLDEN_HTML
  E --> EXAMPLES_JSON
  E --> CLI_BIN
  E --> RENDERERS
  F --> SHARED_LIBS
  G --> SHARED_LIBS

  CLI_BIN -->|Uses| RENDERERS
  VISUAL_CHECK_BIN -->|Controls| CHROME_BINARY

  CLI_BIN -->|Outputs| TMP_DIR["os.tmpdir()/archify-*"]

  style EXAMPLES_JSON fill:#f0f0f0,stroke:#bbb;
  style GOLDEN_HTML fill:#f0f0f0,stroke:#bbb;
  style FIXTURES_JSON fill:#f9f9f9,stroke:#ccc;
```

- **Node Test Suites** run low-level unit tests (geometry, grid, layout rules) and CLI integration tests.
- **Golden-File Regression** loads canonical example JSON inputs, renders HTML, and compares byte-for-byte with checked-in golden files.
- **Layout Rules Coverage** mutates valid examples to trigger specific layout validation errors, verifying diagnostics for all diagram types.
- **Geometry Unit Tests** directly validate math and geometry utilities for collisions, intersections, spacing, and routing.
- **Degraded Mode Tests** check behavior under missing AJV validator to ensure graceful errors and fallback modes.
- **Browser Tests** defined in `browser-test-inventory.mjs` use the `bin/visual-check.mjs` harness to launch a real Chrome executable and validate rendering interaction, viewport capture, animation frames, and screenshot consistency.
- The test runners create ephemeral update caches under the OS's temporary directories for isolated test artifact storage.
- Test shards and concurrency are managed programmatically, allowing parallel runs on multiple CPU cores.

Sources:  
[archify/test/golden.mjs:1-164](), [archify/test/layout-rules.test.mjs:1-179](), [archify/test/geometry.test.mjs:1-80](),  
[archify/test/visual-check.test.mjs:1-167](), [scripts/run-tests.mjs:1-53](), [scripts/run-browser-tests.mjs:1-52]()

---

## Key Components and Files

| Component | Path / Filename | Description |
|-|-|-|
| Test runner orchestrator | `scripts/run-tests.mjs` | Main Node test harness, runs `.test.mjs` files, supports concurrency and shard filtering [scripts/run-tests.mjs:1-53]() |
| Browser test runner | `scripts/run-browser-tests.mjs` | Runs Chrome-dependent tests by spawning processes with Chrome path set [scripts/run-browser-tests.mjs:1-52]() |
| Golden-file regression tests | `test/golden.mjs` | Regenerates canonical renders from example JSON, compares output against checked-in HTML artifacts [archify/test/golden.mjs:1-164]() |
| Layout rules tests | `test/layout-rules.test.mjs` | Coverage tests that forcibly break individual layout validation rules, verify diagnostic messages and CLI integration [archify/test/layout-rules.test.mjs:1-179]() |
| Geometry unit tests | `test/geometry.test.mjs` | Pure function tests for geometry utilities (collision, clearance, routing helpers) [archify/test/geometry.test.mjs:1-80]() |
| Visual check tests | `test/visual-check.test.mjs` | Validates `bin/visual-check.mjs` interaction with headless Chrome, including error conditions, chromium sandbox, viewport coverage [archify/test/visual-check.test.mjs:1-167]() |
| Degraded mode tests | `test/degraded.test.mjs` | Verifies fallback operation when AJV is unavailable, triggering graceful validator detection [archify/renderers/shared/geometry.mjs:10-18]() |
| Affected test selection | `scripts/run-affected-tests.mjs` | Dynamically runs tests relevant to changed code ownership to minimize CI workload [scripts/run-affected-tests.mjs:1-41]() |
| CI scope classification | `scripts/ci-scope.mjs` | Determines test gates and ownership from file paths in PRs and pushes for precise CI pipeline gating [scripts/ci-scope.mjs:1-94]() |

---

## Golden-File Regression Testing

Golden-file tests assert exact byte equality between renderer output and committed reference HTML artifacts for canonical examples. This is critical because Archify renderers guarantee deterministic layouts and consistent pixel output across runs.

The `test/golden.mjs` script:

- Loads example JSON IR files from the `examples/` subdirectory.
- Invokes renderer modules to produce HTML output files.
- Normalizes line endings for platform-independent comparisons.
- Fails on any deviation, indicating unintended rendering changes.
- Also checks invalid inputs to confirm correct error-producing behavior.
- Validates extract sections of `assets/template.html` (style/script) to catch template drift.

This suite guards against regression bugs in layout, SVG generation, and theme application.

Sources: [archify/test/golden.mjs:20-82]()

---

## Layout Rules Validation

The layout-rules tests (`test/layout-rules.test.mjs`) ensure renderer-specific non-schema layout contracts produce meaningful validation errors when violated.

- These are "white-box" tests targeting hand-written `problems.push(...)` calls in layout validators.
- Each test mutates a valid example JSON so exactly one layout rule is violated.
- The renderer output is checked to confirm a non-zero exit and expected error diagnostic message.
- The tests cover all major diagram types (workflow, sequence, dataflow, lifecycle, architecture).
- They also verify the CLI can report these layout problems in JSON mode.
- Specialized helpers extract SVG geometry and routing points for fine-grained assertions.

This approach ensures layout correctness regressions are caught early and that error messages remain human- and LLM-friendly.

Sources: [archify/test/layout-rules.test.mjs:1-179]()

---

## Geometry and Math Units Testing

Precision in layout and routing depends on foundational geometry algorithms in `renderers/shared/geometry.mjs` and the grid engine in `renderers/architecture/grid.mjs`. The geometry unit tests verify:

- Overlaps and clearances between rectangles (`rectsOverlap()`, `segmentRectIntersectionLength()`)
- Orthogonality and port spacing rhythms (`automaticPortRhythmBridge()`)
- Route-label clearance checks to prevent label-edge collisions
- Grid cell to pixel mapping and grid placement validation rules (`resolveComponentPos()`, `validateGridPlacement()`)

These low-level pure functions are directly invoked in `test/geometry.test.mjs` and `test/grid.test.mjs`, enabling quick pinpointing of bugs in spatial math or routing heuristics.

```mermaid
graph LR
  GEO["renderers/shared/geometry.mjs"]
  GRID["renderers/architecture/grid.mjs"]

  T_GEO["test/geometry.test.mjs"]
  T_GRID["test/grid.test.mjs"]

  GEO-->|"Collision, Clearance, Intersection"|T_GEO
  GRID-->|"Grid placement rules"|T_GRID
```

Sources:  
[archify/renderers/shared/geometry.mjs:15-60](), [archify/renderers/architecture/grid.mjs:10-35](),  
[archify/test/geometry.test.mjs:1-80](), [archify/test/grid.test.mjs:10-40]()

---

## CLI Integration and Degraded Mode

Automated tests verify CLI commands like `validate`, `deliver`, `preview`, and `migrate` behave correctly, returning proper diagnostics and exit codes when schema or layout validation fails or passes.

Tests also cover a "degraded mode" where AJV JSON schema validation is absent (e.g., in stripped-down environments). The geometry and utility helpers detect this mode gracefully, allowing continued operation with user-friendly errors.

This robustness is validated by tests invoking the CLI with malformed JSON inputs and verifying fallback behavior.

Sources:  
[archify/test/layout-rules.test.mjs:54-74](), [archify/renderers/shared/geometry.mjs:10-18]()

---

## Browser and CDP Tests

The browser tests run headless Chrome instances (using Chrome DevTools Protocol) to:

- Validate the visual correctness and completeness of generated SVG and HTML artifacts.
- Capture screenshots and diagnostics across multiple viewport sizes and themes.
- Confirm the stability of the interaction pipeline, including failure recovery and sandbox policy adherence.
- Support the Archify motion governor for animation timing and viewer feature testing.

`test/visual-check.test.mjs` mocks many edge failure cases and asserts stable runner behavior.

`run-browser-tests.mjs` is the entry script initializing these tests on real or headless Chrome, verifying the configured `ARCHIFY_CHROME` executable.

```mermaid
graph TB
  RUNB["scripts/run-browser-tests.mjs"]
  VISCHECK["bin/visual-check.mjs"]
  CHROME["Chrome Executable"]
  BROWSER_TESTS["test/browser-*.test.mjs"]
  ARTIFACTS["Ephemeral temp caches"]

  RUNB --> BROWSER_TESTS
  RUNB --> VISCHECK
  VISCHECK --> CHROME
  BROWSER_TESTS --> ARTIFACTS
  ARTIFACTS -->|outputs| BROWSER_TESTS
```

Sources:  
[archify/test/visual-check.test.mjs:1-167](), [scripts/run-browser-tests.mjs:1-52](), [archify/bin/visual-check.mjs:1-100]()

---

## Fixtures and Controlled Environment Tests

Fixtures in `test/fixtures/` and examples in `examples/` serve as source inputs for regression tests and demonstrations.

There is a special suite of Windows-focused path tests (`scripts/run-windows-path-tests.mjs`) that verify handling of Windows-specific filesystem semantics:

- UNC paths, 8.3 short names, drive casing.
- Private staging area cleanup and alias convergence.
- Integration with preview servers for state polling and verification.

These tests run conditionally on Windows OS in the CI to guarantee cross-platform filesystem contract adherence.

Sources:  
[scripts/run-windows-path-tests.mjs:1-179]()

---

## Run Tests and Affected Test Selection

`run-tests.mjs` dynamically determines test concurrency based on available CPUs, and supports sharding and focused file selection via CLI flags.

`run-affected-tests.mjs` reads changed code ownership captured via `ci-scope.mjs`'s path classifier, then selects only relevant test files to execute. This optimization accelerates CI for PRs by running minimal test sets linked to changed features or renderers.

The ownership hierarchy includes broad renderer areas (architecture, workflow, viewer, authoring) and shared libraries (geometry, legend contracts, path semantics). The selection logic discriminates by filename patterns and known test file ownership metadata.

**Test Ownership and Affected Test Selection Flow**

```mermaid
graph TD
  codeChanges["Code changes (file paths)"]
  classify["scripts/ci-scope.mjs:classifyPaths()"]
  ownerships["Test Owners (e.g. 'workflow', 'renderer', 'viewer')"]
  selectTests["scripts/run-affected-tests.mjs:selectAffectedTests()"]
  allTests["Available tests (test/*.test.mjs)"]
  selectedTests["Subset of tests to run"]

  codeChanges --> classify --> ownerships
  ownerships --> selectTests
  allTests --> selectTests
  selectTests --> selectedTests
```

Sources:  
[scripts/run-tests.mjs:1-53](), [scripts/run-affected-tests.mjs:1-41](), [scripts/ci-scope.mjs:1-94]()

---

# Summary

Archify's "Testing Infrastructure" is a comprehensive, multi-layered suite safeguarding every abstraction from low-level geometry calculations through to end-to-end UI/UX rendering in real browsers. Its architecture enables efficient developer feedback with strong correctness guarantees, enabling smooth continuous delivery and maintainable code evolution across many diagram types and rendering modalities.

This robust approach includes:

- Automated golden-file checks for rendering stability.
- Focused coverage of hand-coded layout validation rules.
- Geometry and grid math unit coverage.
- CLI and degraded-mode resilience tests.
- Real browser/CDP-based visual confirmation.
- Fixture-driven inputs for reproducibility.
- Smart test filtering orchestrated for CI scalability.
- Windows-specific path behavior validation on native platforms.

Together, these components ensure Archify remains stable, correct, and user-friendly under continuous development and real-world usage conditions.

---

# Page: CI/CD and Distribution

# CI/CD and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/dsh.yml](.github/workflows/dsh.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/star-history.yml](.github/workflows/star-history.yml)
- [docs/skill-updates/archify/stable.json](docs/skill-updates/archify/stable.json)
- [scripts/build-zip.sh](scripts/build-zip.sh)
- [scripts/check-release-identity.mjs](scripts/check-release-identity.mjs)
- [scripts/package-smoke.mjs](scripts/package-smoke.mjs)
- [scripts/publish-star-history.sh](scripts/publish-star-history.sh)
- [scripts/stage-clean-skill.mjs](scripts/stage-clean-skill.mjs)
- [scripts/write-deterministic-zip.mjs](scripts/write-deterministic-zip.mjs)
- [website/package.json](website/package.json)
- [website/test/homepage-browser.test.mjs](website/test/homepage-browser.test.mjs)

</details>



This page details the automated workflows and packaging scripts that guarantee Archify's reliability, reproducibility, and distribution safety. It covers the GitHub Actions workflows for Continuous Integration (CI) and Release automation, the deterministic packaging process, artifact validation, and release identity verification.

---

## CI Pipeline

The Continuous Integration workflow is defined by `.github/workflows/ci.yml` and activates on pushes to the `main` and `dev` branches and on pull requests `[.github/workflows/ci.yml:3-7]()`. It runs a series of validation, build, and test steps designed to catch regressions, validate schema compliance, and ensure that the distribution package is current.

### CI Scope Selection

The `scope` job classifies changes in each commit or PR to optimize CI runtime by avoiding heavy testing on documentation-only changes or limited code paths. It runs the `scripts/ci-scope.mjs` tool which classifies a set of changed files into scopes like `'docs'`, `'full'`, or others based on path matching rules `[.github/workflows/ci.yml:14-35]()`.

- **Classification Function:** `classifyPaths(paths)` in `scripts/ci-scope.mjs` examines the array of changed file paths and returns `'docs'` if changes are entirely documentation-related (e.g., README files, certain community assets), otherwise `'full'` for all other cases `[scripts/ci-scope.mjs:7-11]()`.
- **Outputs:** The scope job outputs several key flags like `scope`, `website`, `generated`, `browser`, `package`, `manifest` and more, which influence the conditional execution of subsequent CI jobs `[.github/workflows/ci.yml:17-27]()`.
- **Conditional Execution:** Many follow-up jobs run only if the scope is `'full'`, allowing lightweight checks for non-code modifications such as documentation or asset updates (`if: needs.scope.outputs.scope == 'full'`) `[.github/workflows/ci.yml:54-172]()`.

#### CI Scope Selection Flow Diagram

```mermaid
graph TD
  A["GitHub Event (Push or PR)"]
  B["scripts/ci-scope.mjs"]
  C["classifyPaths(changedPaths)"]
  D["Scope = 'docs'"]
  E["Scope = 'full'"]
  F["Run docs-only CI (e.g., README badge checks)"]
  G["Run full CI (tests, builds, regression)"]

  A --> B --> C
  C -->|All docs-only| D --> F
  C -->|Any code change| E --> G
```

---

### Test Strategy

The CI tests run on three Node.js versions (18, 20, 24) for compatibility `[.github/workflows/ci.yml:99-101]()`. The pipeline includes:

- **Golden-file & Schema Tests:** Running `npm test` verifies that all diagram renders and JSON schemas produce expected results, catching regressions early `[.github/workflows/ci.yml:81-91, 164-170]()`.
- **WebM Animation Validation:** The workflow provisions Chrome and runs tests decoding WebM motion exports to ensure animation sequences have properly distinct frames `[.github/workflows/ci.yml:87-101]()`.
- **Distribution Zip Freshness:** It rebuilds the `archify.zip` archive from the repository and compares it byte-for-byte with the committed archive to avoid stale binaries `[.github/workflows/ci.yml:153-154]()`.
- **Package Smoke Test:** Validate the packaged skill across Linux, macOS, and Windows environments to guarantee functionality without `node_modules` or dev dependencies `[.github/workflows/ci.yml:200-210]()`.
- **Published Update Manifest Verification:** Checks that the stable update manifest (`docs/skill-updates/archify/stable.json`) matches an existing GitHub Release, including SHA-256 digests and channel correctness `[.github/workflows/ci.yml:171-198]()`.

---

### CI Data Flow Diagram

```mermaid
graph TD
  subgraph "GitHub Actions Runner"
    checkout["actions/checkout@v5"]
    installDeps["npm ci"]
    test["npm test (golden-file & schema)"]
    webmTest["WebM Animation Validation"]
    zipBuild["scripts/build-zip.sh"]
    zipCompare["Compare archify.zip"]
    packageSmoke["Package Smoke Test"]

    checkout --> installDeps --> test
    test --> webmTest
    webmTest --> zipBuild --> zipCompare --> packageSmoke
  end
```

Sources: `[.github/workflows/ci.yml:1-375]()`, `[scripts/ci-scope.mjs:7-11]()`

---

## Distribution Packaging

The packaging of Archify for distribution is centrally managed by the shell script `scripts/build-zip.sh`. This process produces a deterministic ZIP archive that is the single-file skill release familiar to agent consumers.

---

### Packaging Script: `build-zip.sh`

- **Purpose:** Packages the `archify/` folder and its contents into a reproducible zip archive suitable for distribution `[scripts/build-zip.sh:1-44]()`.
- **Node Version Enforcement:** Ensures that the Node.js environment used to build the archive is version 22 with the bundled zlib version `1.3.1-e00f703`, as deviations can cause binary differences in ZIP compression outputs `[scripts/build-zip.sh:19-25]()`.
- **Staging Directory:** Calls `scripts/stage-clean-skill.mjs` to create a sanitized staging copy of `archify/` in a temporary directory, filtering excluded files and cleaning package metadata from dev only fields `[scripts/build-zip.sh:34-37]()`.
- **Deterministic ZIP:** Invokes `scripts/write-deterministic-zip.mjs` to write the ZIP archive with strict rules:
  - Fixed timestamps (DOS epoch 1980-01-01) are applied to all entries
  - File modes are set from a pre-generated manifest reflecting Git index modes, avoiding reliance on platform-specific stat permissions
  - Files are sorted lexically for consistent archive ordering
  - Compression uses `zlib` with fixed settings guaranteeing byte identity for identical inputs `[scripts/write-deterministic-zip.mjs:50-190]()`

---

### Clean Skill Staging

The staging script `[scripts/stage-clean-skill.mjs]()` is responsible for safely copying only the necessary runtime files into the staging folder. It enforces several policies:

- **Git Tracked Files Only:** It uses `git ls-files --stage` to enumerate files, avoiding untracked or ignored content.
- **No Symlinks:** Rejects any files or directories that are symlinks at any folder level within `archify/`.
- **Exclusion of Development Artifacts:** Removes folders and files such as `test/`, `package-lock.json`, and scripts used only during development or generation.
- **License and Notices:** Confirms copied LICENSE and THIRD_PARTY_NOTICES.md files are byte-matched with repo originals, ensuring legal compliance.
- **Sanitize `package.json`:** Removes `scripts` and dev-related fields from `package.json` so the package appears clean to consumers.

---

### Deterministic Zip Writing: Key Logic

`write-deterministic-zip.mjs` accepts arguments for source directory, output ZIP path, and a mode manifest JSON to read permission bits from `[scripts/write-deterministic-zip.mjs:20-73]()`. Core points:

- **Fixed Timestamps:** All files are timestamped using DOS date/time constants corresponding to 1980-01-01, eradicating variable timestamps from file systems.
- **Lexical Ordering:** Files are enumerated recursively in sorted order to guarantee consistent entry ordering.
- **Compression:** Uses raw deflate with `Z_FIXED` strategy to ensure compression streams are identical across builds.
- **Manifest Mode Enforcement:** Reads a JSON map of files to Git modes ("100644" or "100755") that dictate the archived file permissions, ensuring cross-platform consistency despite OS differences.

---

## Release Identity and Versioning

Release version correctness and identity transparency are enforced by the script `scripts/check-release-identity.mjs`. This script is run both in CI gates and explicitly during the release workflow.

---

### Verification Responsibilities

- **Skill Release JSON:** Confirms that `archify/skill-release.json` matches the exact version being released and belongs to the correct release channel (`stable` or `development`) `[scripts/check-release-identity.mjs:44-53]()`.
- **Stable Update Manifest:** Validates that `docs/skill-updates/archify/stable.json` points to the correct version and is consistent with stable release policy `[scripts/check-release-identity.mjs:55-70]()`.
- **README Badges:** Checks README files in English, Chinese, and Japanese for accurate version badges and explicit marker lines matching the release version `[scripts/check-release-identity.mjs:81-91]()`.
- **Raven Manual Install Enforcement:** Ensures documentation properly represents the Raven agent as manual ZIP installation only, preventing incorrect agent-switcher claims `[scripts/check-release-identity.mjs:108-111]()`.
- **Template Version Placeholder:** Ensures that HTML template files contain the placeholder `[[ARCHIFY_VERSION]]` rather than hard-coded version strings and have the correct identity labels for stable and development versions `[scripts/check-release-identity.mjs:114-128]()`.
- **Roadmap Consistency:** Validates that the `ROADMAP.md` file mentions the current development line or stable version `[scripts/check-release-identity.mjs:131-135]()`.
- **Changelog Correctness:** Assesses the `CHANGELOG.md` for proper version headings and unreleased changes `[scripts/check-release-identity.mjs:136-153]()`.
  
---

### Release Workflow (`release.yml`)

The release workflow runs on every push tag starting with `v*`, performing the following critical steps `[.github/workflows/release.yml:3-140]()`:

- **Windows Portability Tests:** Validates path handling and file system contracts on Windows environments to support all customer platforms `[.github/workflows/release.yml:11-36]()`.
- **Tag Identity Verification:** Fetches the precise annotated tag object to ensure version and identity checks run on the correct commit `[.github/workflows/release.yml:43-46]()`.
- **Dependency Installation & Regression:** Runs full regression tests on a canonical Node.js runtime ([22]) before releasing `[.github/workflows/release.yml:52-56]()`.
- **Browser Tests:** Uses the official Chrome installation and ffmpeg to validate WebM exports and browser-specific rendering `[.github/workflows/release.yml:57-73]()`.
- **Version Tag Consistency:** Validates the package.json version matches the Git tag and requires annotated tags for stable releases `[.github/workflows/release.yml:74-101]()`.
- **Skill Archive Build and Validation:** Runs `scripts/build-zip.sh` to build the ZIP and then validates the archive using `scripts/package-smoke.mjs` before deployment `[.github/workflows/release.yml:116-124]()`.
- **Binary Consistency:** Checks that the built ZIP matches the committed `archify.zip` exactly `[.github/workflows/release.yml:125-126]()`.
- **Attach ZIP as Release Asset:** Uses `softprops/action-gh-release@v3` to create the GitHub Release and attach the archive `[.github/workflows/release.yml:127-133]()`.
- **Follow-up Manifest Publication:** Reminds maintainers to publish the stable update manifest manifest in a separate commit after the Release `[.github/workflows/release.yml:134-138]()`.

---

## Package Smoke Testing

The `scripts/package-smoke.mjs` script validates a release archive is production-ready `[scripts/package-smoke.mjs:1-170]()`. It performs:

- **Forbidden File Checks:** Ensures `node_modules/`, `test/`, and internal generator scripts are absent to reduce archive size and clean distribution.
- **License Integrity:** Checks LICENSE and THIRD_PARTY_NOTICES.md are present and byte-match the repository versions.
- **Update Contract Validation:** Loads and validates `skill-release.json` against the shared update contract.
- **CLI Execution Smoke Tests:** Runs bare minimum CLI commands (`--help`, `doctor`, `brands openai`) to verify fundamental runtime operations inside the archive.
- **Update Checker Execution:** Runs `check-update.mjs` to confirm update awareness mechanism works and respects environment flags.

---

## GitHub Action: DeepSeek Harness Integration (`dsh.yml`)

Another specialized workflow `.github/workflows/dsh.yml` handles DeepSeek Harness integration tests on pushes and PRs to key distribution and packaging scripts:

- Runs static adapter contract tests `[.github/workflows/dsh.yml:46-56]()`.
- Performs distribution acceptance tests by real tarball installs and smoke tests on multiple OS matrices `[.github/workflows/dsh.yml:57-101]()`.
- Supports explicit adapter releases triggered manually or by tags.

---

## Star History and Contributor Cards

The repository also maintains scheduled GitHub Actions workflows for updating the repository's star history and contributor cards, facilitating project visibility without manual intervention:

- **Star History:** Automates the update of stars and contributors charts on a weekly schedule `[.github/workflows/star-history.yml:1-27]()`.

---

## Summary Diagram: CI/CD and Release Artifacts

This diagram relates natural language requirements to corresponding code units and workflows, bridging the understanding from concept to code.

```mermaid
graph LR
  subgraph "Natural Language Requirements"
    DR[Deterministic ZIP Release]
    VR[Version & Release Identity Validation]
    VB[Version Badges and Documentation Integrity]
    PS[Package Smoke Validation]
    CI[CI Scope Optimization & Efficient Testing]
  end

  subgraph "Codebase and Workflows"
    BD["scripts/build-zip.sh"]
    DW["scripts/write-deterministic-zip.mjs"]
    CS["scripts/stage-clean-skill.mjs"]
    RI["scripts/check-release-identity.mjs"]
    SM["scripts/package-smoke.mjs"]
    CI_S["scripts/ci-scope.mjs"]
    CI_Y[".github/workflows/ci.yml"]
    REL[".github/workflows/release.yml"]
    DSH[".github/workflows/dsh.yml"]

    DR --> BD --> DW
    BD --> CS
    CS --> DW

    VR --> RI --> REL
    VB --> RI --> REL
    PS --> SM --> REL

    CI --> CI_S --> CI_Y
    REL -.-> CI_Y
    DSH -.-> SM
  end
```

---

# Sources

- `.github/workflows/ci.yml:1-375`  
- `.github/workflows/release.yml:1-140`  
- `.github/workflows/dsh.yml:1-102`  
- `.github/workflows/star-history.yml:1-28`  
- `scripts/build-zip.sh:1-45`  
- `scripts/check-release-identity.mjs:1-160`  
- `scripts/package-smoke.mjs:1-170`  
- `scripts/stage-clean-skill.mjs:1-189`  
- `scripts/write-deterministic-zip.mjs:1-190`  
- `scripts/ci-scope.mjs:7-11`  
- `archify/test/clean-skill-staging.test.mjs:1-173`  
- `archify/test/release-package-gates.test.mjs:1-160`

---

# Page: Agent Skill Interface

# Agent Skill Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_ZH.md](README_ZH.md)
- [ROADMAP.md](ROADMAP.md)
- [archify.zip](archify.zip)
- [archify/SKILL.md](archify/SKILL.md)

</details>



The Agent Skill Interface specifies how Archify is used as a skill by Large Language Models (LLMs) or automated agents to generate interactive diagrams. This interface bridges human intent expressed in natural language or Mermaid syntax and Archify’s typed JSON Intermediate Representation (IR) for rendering validated, theme-aware, richly interactive visuals. It governs the prompt contract (via `SKILL.md`), diagram type selection, input dialects, core authoring principles including the **Cardinal Rule** for CSS semantics, and the self-review validation checklist.

This page is a parent overview linking down to detailed child pages covering diagram type guidance, validator hints, integration with orchestration harnesses, and community ecosystem plugins.

---

## The SKILL.md Contract

The operation of Archify as an LLM skill is centered in the [`archify/SKILL.md`](archify/SKILL.md) file. This document acts as the authoritative agent prompt contract, describing:

- How agents interpret user requests and select diagram types.
- The fast authoring path for high-quality candidate JSON generation.
- The CLI evaluation pipeline: validation, delivery with quality profiles, evidence inclusion, and the repair flow.
- Update awareness semantics for safe maintenance.

Agents are directed to produce fully formed JSON candidates *before* textual exposition or coordinate planning, adhering strictly to schema constraints and authoring defaults. The contract explicitly supports 10 diagram types covering architecture, workflows, sequences, data-flows, lifecycles, ERDs, class diagrams, trees, timelines, and waterfalls—all with typed JSON IR, interactive SVG, dark/light themes, optional motion, and export capabilities.

The local working directory layout maintains each candidate in its own timestamped `.archify/<type>-<slug>-<YYYYMMDD-HHMMSS>/` folder, enabling history preservation and incremental repair runs.

**Fast authoring path summary:**

1. Identify requested diagram type from natural language or Mermaid syntax.
2. Reference exact schema and example for that diagram mode.
3. Author complete JSON candidate early and directly.
4. Run `finalize` CLI commands with `--quality showcase` to validate and produce deliverables.
5. If validation errors occur, engage in repair guided by structured diagnostic receipts.

Detailed authoring rules for complex types like ERD emphasize a schema-first, domain-classified layout with strict grid coordinates and full key annotations.

Sources: [`archify/SKILL.md:10-46,18-46,28-45`]()  

---

## Diagram Type Selection

Archify supports these 10 diagram types, each optimized for distinct visual semantics and validated coordinate rules:

| Request Phrase / Mermaid Type  | Archify Mode   | Description                                |
|-------------------------------|----------------|--------------------------------------------|
| "System architecture", "Cloud" / `flowchart`      | `architecture` | Structural components, deplyoment, boundaries  |
| "Approval flow", "Runbook" / `graph`              | `workflow`     | Stepwise process with lanes and phases         |
| "Call chain", "Interaction" / `sequenceDiagram`  | `sequence`     | Participant lifelines and message exchanges     |
| "Data pipeline", "ETL", "Lineage"                 | `dataflow`     | Data movement through stages and transformations |
| "State machine", "Status" / `stateDiagram`        | `lifecycle`    | Object states, transitions, and terminal states  |
| "Database schema", "ERD"                           | `erd`          | Entities, attributes, and relationships          |
| "Class diagram", "Interface"                       | `class`        | Classes, interfaces, inheritance, implementations |
| "Module hierarchy", "Tree"                         | `tree`         | Hierarchical dependency or containment structures |
| "Event timeline"                                   | `timeline`     | Events sequenced on a temporal axis              |
| "Request waterfall", "Latency spans"              | `waterfall`    | Temporal spans showing request timing and latency |

Agents map natural language triggers or Mermaid diagram types precisely to these modes to ensure semantic correctness and optimal layout outcomes.

**Trigger to mode mapping diagram:**

```mermaid
graph TD
  NL1["'System Architecture' or flowchart"] --> Arch["architecture"]
  NL2["'Approval Flow' or graph"] --> WF["workflow"]
  NL3["'Call Chain' or sequenceDiagram"] --> SEQ["sequence"]
  NL4["'Data Pipeline' or ETL"] --> DF["dataflow"]
  NL5["'State Machine' or stateDiagram"] --> LC["lifecycle"]
  NL6["'ERD', 'Database schema'"] --> ERD["erd"]
  NL7["'Class diagram', 'Interface'"] --> CL["class"]
  NL8["'Hierarchy' or 'Tree'"] --> TR["tree"]
  NL9["'Event Timeline'"] --> TL["timeline"]
  NL10["'Request Waterfall' or Latency spans"] --> WFALL["waterfall"]
```

For comprehensive decision criteria, examples, and a use-case mapping table from `SKILL.md`, see the child page [Diagram Type Selection Guide](#6.1).

Sources: [`archify/SKILL.md:28-37,57-74`]()  

---

## Input Dialects

Archify accepts two main input dialects from agents:

### Natural Language to Typed JSON IR

Agents convert ambiguous, freeform user descriptions into structured, typed JSON representations that explicitly encode node identities, spatial coordinates, labels, and relationship properties. This conversion embodies Archify’s key philosophy of **spatial narrative**—the agent is responsible for selecting a primary left-to-right main path with concise branching, leaving room for labeled relationships and clear reader cognition.

### Mermaid to Archify Semantic IR

When provided Mermaid diagrams, agents extract only the connectivity and state-machine or flow semantics, ignoring Mermaid-specific styling or automatic layout. The focus is on mapping Mermaid topology to Archify’s clean semantic diagram types, such as `architecture`, `workflow`, or `sequence`, followed by agent-driven placement and route definition.

Sources: [`archify/SKILL.md:67-74,77`]()  

---

## The Cardinal Rule: Semantic CSS Classes ≠ Hardcoded Colors

To maintain seamless support for:

- The built-in light/dark theme toggle.
- Export to SVG/PNG/WebM with theme-switch persistence.
- Reader-side interactivity and CSS variable theming.

Agents **must not hardcode explicit color values** (e.g., `fill="#ff0000"` or inline `style="color:red"`). Instead, they **must use the semantic CSS classes** provided by Archify's design system to express component roles, e.g.:

| Natural Language Concept        | Archify CSS Class         |
|--------------------------------|--------------------------|
| Database or Storage             | `.c-database`             |
| Web Application Firewall (WAF) | `.c-security`             |
| Frontend UI (React, Mobile App)| `.c-frontend`             |
| Message Bus (Kafka, PubSub)     | `.c-messagebus`           |

**Agent Semantic Mapping Diagram:**

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_DB["'Database' / 'Storage'"]
        NL_SEC["'WAF' / 'Firewall'"]
        NL_FE["'React' / 'Mobile App'"]
        NL_MSG["'Kafka' / 'PubSub'"]
    end

    subgraph "Code Entity Space (CSS Classes)"
        C_DB[".c-database"]
        C_SEC[".c-security"]
        C_FE[".c-frontend"]
        C_MSG[".c-messagebus"]
    end

    NL_DB --> C_DB
    NL_SEC --> C_SEC
    NL_FE --> C_FE
    NL_MSG --> C_MSG
```

This approach ensures visual consistency across themes and allows the viewer to override coloring dynamically as set in the CSS variables.

Sources: [`archify/SKILL.md:78`]()  

---

## Validation and Self-Review Checklist

Archify’s CLI emits structured **Actionable Validator Hints** whenever validation or layout rules are violated. These diagnostics include fully annotated JSON paths, severity levels, exact failure reasons, and structured repair suggestions to guide automated or manual fixes.

The typical agent self-review pipeline is:

```mermaid
flowchart LR
    AgentWritesJSON["Agent produces JSON candidate"] --> Validate["bin/archify.mjs validate --json"]
    Validate -- "Success" --> Deliver["bin/archify.mjs deliver --json"]
    Validate -- "Failure diagnostic + supportedFixes" --> Repair["Agent applies structured RepairReceipt"]
    Repair --> AgentWritesJSON
    Deliver --> Artifact["HTML + SVG artifact production"]
```

Agents must ensure these invariants before delivering final diagrams:

- **One clear main path:** Side branches must connect to the nearest main path node to preserve clarity.
- **No literal colors:** Use semantic CSS classes instead of hardcoded colors to maintain theme coherence.
- **Update awareness:** Agents should check for new Archify versions (`scripts/check-update.mjs`) but never replace user tasks with update flows.

Self-repair rounds proceed until all validation gates pass and a `showcase`-quality artifact safely delivers.

For in-depth explanation of validation messages, repair receipts, and CLI gating, see the child page [Actionable Validator Hints](#6.2).

Sources: [`archify/SKILL.md:24-41,39-46`]()  

---

## Related Sub-pages

- [Diagram Type Selection Guide](#6.1) — Detailed guidance and recipes for selecting among types including architecture, workflow, sequence, dataflow, lifecycle, ERD, class, tree, timeline, and waterfall diagrams with exemplars and use-case mappings.

- [Actionable Validator Hints](#6.2) — Comprehensive overview of Archify’s LLM-oriented structured error reporting, one-pass repair receipts, JSON path annotations, and support for automated fixes.

- [DeepSeek Harness Integration](#6.3) — Documentation of the @tt-a1i/archify-dsh integration, including plugin architecture, acceptance tests, Skill-only bundles, release-source staging, and resolve-cli workflows for orchestrated deployments.

- [Hermes Agent and Community Packages](#6.4) — Details on the Python Hermes agent plugin contract, community-managed package registries with schema.json and archify-dsh.json, and the validation tooling for community-contributed packages.

---

This overview bridges from natural language user queries through agent-codified JSON IR to artifact finalization, illustrating how the Archify Skill operates as a powerful diagram authoring interface for LLM-powered orchestration.

# End of Section 6: Agent Skill Interface

---

### Sources:

- `archify/SKILL.md:1-46,28-45,57-78`  
- `README.md:59-78`  
- `README_EN.md:59-78`  
- `CHANGELOG.md:5-46`

---

# Page: Diagram Type Selection Guide

# Diagram Type Selection Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_ZH.md](README_ZH.md)
- [ROADMAP.md](ROADMAP.md)
- [archify.zip](archify.zip)
- [archify/SKILL.md](archify/SKILL.md)
- [docs/authoring-cookbook.md](docs/authoring-cookbook.md)
- [docs/authoring-cookbook.zh-CN.md](docs/authoring-cookbook.zh-CN.md)

</details>



This guide offers a comprehensive technical reference for selecting the appropriate Archify diagram type to suit your visualization needs. Archify supports ten distinct diagram types, each optimized for representing different system aspects or narrative axes. This page explains their purpose, typical use cases, key implementation classes and functions, data flow, and includes illustrative diagrams to help bridge the user’s natural language intent with Archify’s internal code entities.

## Purpose and Scope

Choosing the correct diagram type in Archify is crucial for clarity and effective communication. Each type defines a schema, renderer, and layout engine optimized for certain semantic axes such as spatial deployment, temporal sequence, state transitions, or data transformations. This guide annotates these types with:

- Their best-fit use-cases,
- Core JSON schema and rendering architecture,
- Natural language to code mapping,
- Worked examples and recipes,
- Mermaid input translation considerations.

This is a leaf wiki page under **6. Agent Skill Interface** and complements the SKILL.md prompt contract [archify/SKILL.md:10-46]().

---

## 1. Diagram Types and Primary Axes

Archify provides ten diagram types:

| Diagram Type   | Primary Axis / Dimension              | Description and Primary Use Cases                                        |
| -------------- | ----------------------------------- | ----------------------------------------------------------------------- |
| **architecture** | Space / Components and boundaries  | Components, services, storage, network security boundaries visualized as nodes and nested boundaries. Ideal for infrastructure and cloud diagrams. [archify/SKILL.md:28-31]() |
| **workflow**    | Process / Task and roles             | Ordered workflows, runbooks, approval flows, human-in-the-loop gating, tool calls. Lane-based horizontal layout. [archify/SKILL.md:30-31]()             |
| **sequence**    | Time (linear) / Messaging order     | Call/response sequences, distributed transactions, async call chains with lifelines and activation bars. [archify/SKILL.md:30-31]()                     |
| **dataflow**    | Transformation / Data movement       | Data pipelines, ETL/ELT stages, PII flow boundaries. Stage-based row layout. [archify/SKILL.md:30-31]()                                                  |
| **lifecycle**   | State / Status transitions           | State machines, lifecycle transitions, retries, terminal outcomes, bands for phases/events/outcomes. [archify/SKILL.md:30-31]()                        |
| **erd**        | Relational data models               | Entity-Relationship Diagrams showing entities, attributes, keys, and relationships. [archify/SKILL.md:10-20]()                                         |
| **class**       | Class/interface modeling             | Object-oriented class diagrams with inheritance, interfaces, and associations. [archify/SKILL.md:10-20]()                                              |
| **tree**        | Hierarchies / Parent-child links     | Tree structures visualizing hierarchies of modules, files, or organizational units. [archify/SKILL.md:10-20]()                                         |
| **timeline**    | Time (event sequencing)              | Events plotted on a time axis, suitable for incident/release histories. [archify/SKILL.md:10-20]()                                                    |
| **waterfall**   | Latency / Duration analysis          | Request timings, execution spans, waterfall charts with measured durations. [archify/SKILL.md:10-20]()                                                |

These types roughly correspond to specific renderers and schema definitions in the codebase.

---

## 2. Selection Matrix and Mapping

The main axis of storytelling usually determines the diagram type:

| Diagram Type   | Primary Axis        | Typical Use Case                                           |
| -------------- | ------------------- | ---------------------------------------------------------- |
| `architecture` | Space (Physical)    | Visualize cloud infra, VPCs, subnets, service components.  |
| `workflow`     | Process (Flow)      | Tool call chains, approval pipelines, CI/CD workflows.     |
| `sequence`     | Time (Call order)   | API call chains, distributed traces, async sequences.      |
| `dataflow`     | Data movement       | ETL pipelines, data governance, PII flow visualizations.   |
| `lifecycle`    | Internal state      | State machines, retry logic, business lifecycle states.    |

### Natural Language to Renderer and Schema Mapping

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL1["'Show network architecture'"]
    NL2["'Display the approval workflow'"]
    NL3["'Trace API call sequence'"]
    NL4["'Map data pipeline flow'"]
    NL5["'Visualize order lifecycle states'"]
  end

  subgraph "Archify Code Entities"
    R1["render-architecture.mjs"]
    R2["render-workflow.mjs"]
    R3["render-sequence.mjs"]
    R4["render-dataflow.mjs"]
    R5["render-lifecycle.mjs"]
    
    S1["schemas/architecture.schema.json"]
    S2["schemas/workflow.schema.json"]
    S3["schemas/sequence.schema.json"]
    S4["schemas/dataflow.schema.json"]
    S5["schemas/lifecycle.schema.json"]
  end

  NL1 -->|"Intent triggers 'infrastructure'"| R1
  NL2 -->|"Intent triggers 'process'"| R2
  NL3 -->|"Intent triggers 'call chain'"| R3
  NL4 -->|"Intent triggers 'pipeline'"| R4
  NL5 -->|"Intent triggers 'state machine'"| R5

  R1 -.-> S1
  R2 -.-> S2
  R3 -.-> S3
  R4 -.-> S4
  R5 -.-> S5
```

This mapping shows how natural language intent leads to selection of specific renderer modules and schema files that implement the chosen diagram type.

Sources: [archify/SKILL.md:57-65]()

---

## 3. Detailed Diagram Type Descriptions and Implementation Insights

### 3.1 Architecture

- **Focus:** Physical location and relationships of components.
- **Components:** Objects with roles like services, databases, external actors; `components[]`
- **Boundaries:** Spaces like VPCs, security groups; `boundaries[]`
- **Connections:** Relationship edges, e.g. network calls or dependencies.
- **Renderer:** `render-architecture.mjs`
- **Layout:** Free/coarse grid with manual or automatic port routing for edges.
- **Limit:** Best for medium-sized systems (~12 primary nodes).
- **Data flow:** JSON IR contains `components`, `boundaries`, `connections` arrays.
- **Key classes/functions:** Layout logic in `route-quality.mjs`, geometry helpers in `geometry.mjs`
- **Entry points:** CLI commands invoke `bin/archify.mjs` with `architecture` type.

### Code Diagram: Architecture Data Flow

```mermaid
flowchart LR
  Input[["Input JSON IR: components[], boundaries[], connections[]"]]
  Layout["Architecture Layout Engine (geometry.mjs)"]
  Route["Routing Engine (route-quality.mjs)"]
  Renderer["render-architecture.mjs"]
  Output["Interactive HTML with SVG"]

  Input --> Layout
  Layout --> Route
  Route --> Renderer
  Renderer --> Output
```

Sources: [archify/SKILL.md:28-31](), render-architecture.mjs, geometry.mjs, route-quality.mjs (approx lines 10-150)()

---

### 3.2 Workflow

- **Focus:** Ordered tasks with roles and lanes.
- **Components:** `lanes[]`, representing actors or roles; `phases[]` for time or process partitioning.
- **Connections:** Sequential task flows and optional branching.
- **Renderer:** `render-workflow.mjs` and compiler in `workflow-compiler.mjs`
- **Layout:** Lane horizontal alignment, flow direction left-to-right, fixed column centers.
- **Schema Version:** v2 preferred for readable layout contract.
- **Key logic:** Orthogonal connector routing to avoid visual clashes.
- **Use cases:** Approval workflows, multi-step processes with exception lanes.

Sources: [archify/SKILL.md:30-31](), render-workflow.mjs, workflow-compiler.mjs (approx lines 10-120)()

---

### 3.3 Sequence

- **Focus:** Time-ordered message sequences between participants.
- **Components:** `participants[]`, `messages[]`, `activations[]` (method calls), `segments[]` (groups of messages).
- **Renderer:** `render-sequence.mjs`
- **Layout:** Vertical with time axis top-down; participant lifelines spaced horizontally.
- **Features:** Message arrows with return variants and async call support.
- **Use cases:** Debug distributed transactions, trace request/response patterns.

Sources: [archify/SKILL.md:30-31](), render-sequence.mjs (approx lines 5-90)()

---

### 3.4 Data Flow

- **Focus:** Visualizing data movement and transformation stages.
- **Components:** `stages[]`, `nodes[]` representing data processing steps, `flows[]` as edges.
- **Renderer:** `render-dataflow.mjs`
- **Layout:** Horizontal stages with automatic row placement; fixed center columns.
- **Visual semantics:** PII boundaries, crossing avoidance via special routing presets.
- **Use cases:** ETL pipelines, data lineage, regulation compliance.

Sources: [archify/SKILL.md:30-31](), render-dataflow.mjs (approx lines 15-100)()

---

### 3.5 Lifecycle

- **Focus:** States and transitions of a single entity over time.
- **Components:** `states[]`, `transitions[]`, segmented into `lanes[]` representing phases or event bands.
- **Renderer:** `render-lifecycle.mjs`
- **Layout:** Band layout with vertical arcs for transitions, phase lanes horizontally organized.
- **Use cases:** Document approval states, retry logic, final outcome paths.

Sources: [archify/SKILL.md:30-31](), render-lifecycle.mjs (approx lines 10-85)()

---

### 3.6 ERD and Class Renderers

- **ERD:**

  - Entities with attributes and keys are arranged in grid cells.
  - Relationships with cardinalities and labels.
  - Renderer: `render-erd.mjs` uses `grid.mjs`.
  - Use case: database schema visualization.

- **Class:**

  - Classes and interfaces with methods and inheritance.
  - Bus routing for method calls and generalizations.
  - Renderer: `render-class.mjs`.

Sources: [archify/SKILL.md:10-20](), render-erd.mjs, render-class.mjs, grid.mjs()

---

### 3.7 Tree, Timeline, and Waterfall

- **Tree:** Hierarchies, parent-child relationships.
- **Timeline:** Events plotted along a linear temporal axis.
- **Waterfall:** Execution duration spans with request timing.
- Renderers: `render-tree.mjs`, `render-timeline.mjs`, `render-waterfall.mjs`
- Use case examples: organizational charts, incident logs, request latency analyses.

Sources: [archify/SKILL.md:10-20](), render-tree.mjs, render-timeline.mjs, render-waterfall.mjs()

---

## 4. Mermaid Input Translation

Archify accepts Mermaid code as user input but does not parse it directly. Instead, it interprets Mermaid diagram type to select the corresponding Archify diagram type:

| Mermaid Type       | Archify Diagram Type  | Mapping Notes                                      |
|--------------------|----------------------|---------------------------------------------------|
| `flowchart` or `graph` | `workflow`           | Mermaid subgraphs become lanes; nodes become semantic workflow steps. |
| `sequenceDiagram`   | `sequence`            | Mermaid participants and arrows become Archify participants/messages. |
| `stateDiagram`      | `lifecycle`           | Mermaid states and transitions mapped to lifecycle states and arcs.|

### Mermaid to Archify Semantic Mapping Diagram

```mermaid
graph LR
  M["Mermaid code input"] --> S["Semantic Extraction"]
  S -->|Identify "db"| ClassDB["class: c-database"]
  S -->|Identify "api"| ClassBackend["class: c-backend"]
  S -->|Identify "external" | ClassExternal["class: c-external"]
  ClassDB --> CSSDB["CSS vars --database-fill / stroke"]
  ClassBackend --> CSSBackend["CSS vars --backend-fill / stroke"]
  ClassExternal --> CSSExternal["CSS vars --external-fill / stroke"]
```

Sources: [archify/SKILL.md:69-78]()

---

## 5. Summary Table of Use-Case to Diagram Type Mapping

| Natural Language Goal                      | Diagram Type  | Starter Example JSON                            |
|-------------------------------------------|---------------|------------------------------------------------|
| "Show the network topology"                | `architecture` | `examples/web-app.architecture.json`          |
| "Visualize the agent tool call workflow" | `workflow`     | `examples/agent-tool-call.workflow.json`       |
| "Trace the API request flow"               | `sequence`    | `examples/cache-miss-request.sequence.json`    |
| "Map the data lineage and transformation" | `dataflow`    | `examples/product-analytics.dataflow.json`     |
| "Describe the order state transitions"    | `lifecycle`   | `examples/agent-run.lifecycle.json`             |

Sources: [archify/SKILL.md:10-65](), `archify/recipes/scenarios.mjs`

---

# Appendix: Recipes and Worked Examples

**Example Workflow Recipe:**

1. Identify processes with ordering, decision points, and roles.
2. Use `workflow` type with lanes for actors and groups for phases.
3. Place decision nodes in mainPath; use `exception lanes` for alternates.
4. Validate with `archify validate workflow file.json`.
5. Deliver with `archify deliver workflow file.json file.html --quality showcase`.

**Example Architecture Recipe:**

1. Define components with clear `type` and nested `boundaries`.
2. Model relationships in `connections[]` with source/target references.
3. Position major nodes with explicit `layout` coordinates, else rely on auto.
4. Validate and produce interactive HTML with linking to repository evidence.

---

This guide enables developers, integrators, and technical writers to correctly choose and author Archify diagrams delivering clear, validated, and interactive documentation with strong links to source code and runtime behavior.

---

# References

- Archify SKILL.md: Diagram type and usage constraints [archify/SKILL.md:10-65]()
- Diagram renderers: `render-architecture.mjs`, `render-workflow.mjs`, `render-sequence.mjs`, `render-dataflow.mjs`, `render-lifecycle.mjs`
- Geometry and routing helpers: `geometry.mjs`, `route-quality.mjs`
- Mermaid input mapping and template themes [archify/SKILL.md:69-78]()

---

Sources:  
[archify/SKILL.md:10-65](), [docs/authoring-cookbook.md:21-108](), [render-architecture.mjs:1-150](), [render-workflow.mjs:1-120](), [render-sequence.mjs:1-90](), [render-dataflow.mjs:1-100](), [render-lifecycle.mjs:1-85]()

---

# Page: Actionable Validator Hints

# Actionable Validator Hints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/renderers/shared/diagnostics.mjs](archify/renderers/shared/diagnostics.mjs)
- [benchmarks/repair-rounds/benchmark.mjs](benchmarks/repair-rounds/benchmark.mjs)
- [benchmarks/repair-rounds/defects.mjs](benchmarks/repair-rounds/defects.mjs)
- [benchmarks/repair-rounds/manifest.json](benchmarks/repair-rounds/manifest.json)
- [benchmarks/repair-rounds/repairs.mjs](benchmarks/repair-rounds/repairs.mjs)
- [benchmarks/repair-rounds/tokens.mjs](benchmarks/repair-rounds/tokens.mjs)
- [test/architecture-component-diagnostics.test.mjs](test/architecture-component-diagnostics.test.mjs)
- [test/repair-rounds.test.mjs](test/repair-rounds.test.mjs)

</details>



Archify is designed as an LLM-oriented tool where the agent (such as Claude, DeepSeek, or GPT) is responsible for the layout decisions. To enable a robust "one-pass" correction and repair workflow, Archify validates diagrams not just with schema checks but with detailed geometric layout analysis, producing rich, structured error messages named **Actionable Validator Hints**. These hint messages include precise coordinates, annotated instance paths, and **Structured Repair Receipts** that standardize diagnostics and suggest concrete JSON repairs that an LLM can apply automatically.

---

## Purpose and Scope

This page explains the internal mechanism, data flow, and implementation details behind Archify's actionable validator hints designed specifically for LLM consumption. It covers the structure of validator hints, how they are emitted by renderers and validators, the diagnostic data model, supported fixes, and the one-pass JSON repair approach. No nested child pages exist under this topic.

---

## The LLM Correction Loop

Since LLMs cannot directly interpret rendered SVG or layout visuals, Archify validator modules synthesize layout failures into textual diagnostic messages rich with structured metadata. This effectively translates "Natural Language Space" (user intents captured by the LLM) into actionable "Code Entity Space" feedback.

The following diagram illustrates the core pipeline from an LLM-generated candidate JSON IR through Archify's validation steps back to the LLM with detailed error information enabling guided repair.

```mermaid
graph TD
    subgraph "LLM / Agent Space"
        LLM["LLM generates JSON IR"] --> AgentCorrection["Correction Pass (one-pass)"]
    end

    subgraph "Archify Code Space"
        CLI["archify.mjs CLI (bin/archify.mjs)"]
        InputCheck["1. Input Diagnostic (inputDiagnostic)"]
        SchemaValidation["2. Schema Validation (ajv)"]
        LayoutValidation["3. Layout Validation (renderer.validate())"]

        GeometryHelpers["Geometry Oracle Helpers\n(shared/geometry.mjs)"]
        StructuredReceipt["Structured Repair Receipt\n(diagnostics[], supportedFixes)"]

        CLI --> InputCheck
        CLI --> SchemaValidation
        CLI --> LayoutValidation

        LayoutValidation --> GeometryHelpers
        GeometryHelpers --> StructuredReceipt
        InputCheck --> StructuredReceipt
        SchemaValidation --> StructuredReceipt
    end

    StructuredReceipt --> AgentCorrection
```

**Figure 1: Validation and Feedback Pipeline bridging the LLM and Archify code**

Sources: [bin/archify.mjs:10-90](), [archify/renderers/shared/diagnostics.mjs:11-50](), [archify/renderers/shared/geometry.mjs:1-50]().

---

## Structured Repair Receipt

When the CLI is invoked with `--json` (e.g., `archify validate ... --json`), it returns a JSON object containing the **Structured Repair Receipt**. This includes an array `diagnostics[]`, each element specifying:

- **code**: a stable string identifying the failure type (e.g., `layout/component-overlap`, `schema/required`)
- **severity**: `error` or `warning`
- **message**: a human-readable description of the problem
- **subject**: an object annotating the implicated instance path and identifying data (e.g., `{ diagramType, nodeId }`)
- **evidence**: structured technical details such as bounding box coordinates or numeric measures relevant to the failure
- **supportedFixes**: an array of textual instructions, each representing a suggested fix the LLM can apply (e.g., explicit coordinate nudges)
- **suppresses** *(optional)*: diagnostic codes this message suppresses

The receipt allows the LLM to parse out exactly which JSON fields to adjust and how, enabling a coordinated iterative fix without guesswork.

Example attribute extraction code:

```js
function normalizedDiagnostic(diagnostic) {
  return {
    code: String(diagnostic?.code || 'internal/unclassified'),
    severity: diagnostic?.severity === 'warning' ? 'warning' : 'error',
    message: String(diagnostic?.message || 'Unspecified error.'),
    subject: plainObject(diagnostic?.subject),
    evidence: plainObject(diagnostic?.evidence),
    supportedFixes: Array.isArray(diagnostic?.supportedFixes)
      ? [...new Set(diagnostic.supportedFixes.map(String).filter(Boolean))]
      : [],
    suppresses: Array.isArray(diagnostic?.suppresses)
      ? [...new Set(diagnostic.suppresses.map(String).filter(Boolean))]
      : [],
  };
}
```

Sources: [archify/renderers/shared/diagnostics.mjs:15-31](), [benchmarks/repair-rounds/benchmark.mjs:175-190]().

---

## Representative Fix Mappings

Archify maps internal validation failures to actionable textual suggestions usable by an LLM. The supported fixes explicitly point out coordinates, paths, or values to set:

| Check Key                    | Example Suggested Fix                                         |
| ---------------------------- | ------------------------------------------------------------ |
| `input/json-parse`           | "repair the JSON syntax and run validation again"            |
| `input/read`                 | "provide one readable JSON input file"                       |
| `layout/component-overlap`   | "move component \"right\" pos to [248, 40] (right of \"left\")" |
| `layout/component-out-of-bounds` | "set meta.viewBox to at least [720, 380]"                  |
| `architecture/component-label-overflow` | "shorten or widen label of component \"narrow\""     |
| `workflow/duplicate-node-id` | "rename duplicate node id to \"node-2\""                     |
| `output/meta-path-syntax`    | "set /meta/output to \"output.html\""                         |

This consistent and detailed mapping ensures agents do not need to guess the fix; they receive exact instructions referencing JSON pointer coordinates, IDs, or numeric positions.

Sources: [benchmarks/repair-rounds/repairs.mjs:40-140](), [benchmarks/repair-rounds/defects.mjs:55-140](), [test/architecture-component-diagnostics.test.mjs:40-140]().

---

## Implementation Details

### Geometry Oracle and Hint Generation

Core geometric analysis functions live in `shared/geometry.mjs`. They receive primitive shape info (rectangles, positions) to detect overlaps, label overflows, out-of-bounds, and port spread violations.

Key functions include:

- `rectsOverlap(a, b, gap)`: Checks if two bounding boxes overlap with a margin
- `suggestComponentSeparation(a, b, gap)`: Suggests new coordinates to separate overlapping components
- `suggestLabelObstacleFix(labelRect, dx, dy, obstacleRect)`: Produces coordinate hints to adjust a label avoiding an obstacle
- `cleanLabelRouteClearanceProblems()`, `cleanCrossingProblems()`: Identify geometric label and edge routing clashes

Rendering modules call these during validation passes, aggregating failure reasons with corresponding structured diagnostics containing suggested fixes.

```mermaid
classDiagram
    class GeometryOracle {
        +rectsOverlap(a, b, gap)
        +suggestComponentSeparation(a, b, gap)
        +suggestLabelObstacleFix(labelRect, dx, dy, obstacleRect)
        +checkLabelOverflow(node, label)
    }
    class RendererValidation {
        +validateNodes()
        +collectProblems()
        +buildDiagnostics()
    }
    class ArchifyCLI {
        +validateCommand()
        +emitReceipt()
    }

    RendererValidation --> GeometryOracle : uses
    ArchifyCLI --> RendererValidation : invokes
```

Sources: [archify/renderers/shared/geometry.mjs:1-52](), [archify/renderers/architecture/render-architecture.mjs:15-45](), [archify/renderers/dataflow/render-dataflow.mjs:23](), [archify/renderers/lifecycle/render-lifecycle.mjs:140-180]().

### Diagnostic Logic within Renderers

Every renderer implements a `validate()` method that performs:

- Schema validation (via AJV)
- Geometric checks producing a set of "problems":
  - Out-of-bound components (including recommended `meta.viewBox` size adjustments)
  - Overlaps between nodes (with suggested moves)
  - Label overflows (with truncate or widen recommendations)
  - Unique ID conflicts
- Collection of the problems into structured diagnostic entries with `supportedFixes`

Validation results include all diagnostics in an array and determine overall diagram validity.

Example snippet of validation producing actionable fixes:

```js
if (nodeLabelWidth > nodeWidth) {
  problems.push({
    code: "architecture/component-label-overflow",
    message: `Label "${node.label}" (~${labelWidth}px) is wider than component "${node.id}" (${nodeWidth}px)`,
    evidence: { availableWidthPx: nodeWidth, labelWidthPx: labelWidth },
    supportedFixes: [
      `shorten label of component "${node.id}"`,
      `or widen component "${node.id}" to at least ${labelWidth + padding}px`,
    ],
    subject: { diagramType: "architecture", nodeId: node.id },
  });
}
```

Sources: [archify/renderers/architecture/render-architecture.mjs:180-210](), [archify/renderers/dataflow/render-dataflow.mjs:23](), [archify/renderers/lifecycle/render-lifecycle.mjs:160-185](), [archify/renderers/sequence/render-sequence.mjs:140-168]().

### Diagnostic Boundary for Robust Error Reporting

In `shared/diagnostics.mjs`, the `installRendererDiagnosticBoundary()` function installs a handler for uncaught exceptions in renderer child processes. Instead of crashing silently or printing stack traces, it converts all errors to a **structured diagnostic JSON payload**:

- Captures error name and message
- Wraps in a diagnostic with code `internal/unclassified`
- Writes JSON diagnostics to `stderr` robustly, retrying writes and waiting for the reader if the pipe buffer is full (to prevent truncation)

This guarantees the CLI or LLM agent always receives valid, machine-readable error details regardless of unexpected runtime failures.

```mermaid
graph TD
    Renderer["Renderer Process"]
    UncaughtEx["Uncaught Exception"]
    DiagnosticBoundary["installRendererDiagnosticBoundary()"]
    JSONPayload["rendererFailure() → normalizedDiagnostic() → JSON"]
    Writes["fs.writeSync() with retry semantics"]
    CLI["CLI Process (Reader)"]

    Renderer --> UncaughtEx
    UncaughtEx --> DiagnosticBoundary
    DiagnosticBoundary --> JSONPayload
    JSONPayload --> Writes
    Writes --> CLI
```

Sources: [archify/renderers/shared/diagnostics.mjs:110-160](), [archify/test/renderer-diagnostic-boundary.test.mjs:35-70]().

---

## One-Pass JSON Repair with Supported Fixes

The repair system uses the `supportedFixes` array to identify explicitly which edits to apply to the JSON IR. Rules in `benchmarks/repair-rounds/repairs.mjs` match diagnostic codes to deterministic functions that perform the edit directly on the JSON by path pointers.

Example scheme for applying fixes:

- For `schema/required` missing property errors, set a default value (e.g., `/meta/output` → `"output.html"`)
- For `schema/enum` violations, pick the first allowed value from diagnostic evidence and set it
- For component label overflows, trim the label string based on measured widths
- For duplicate node IDs, generate a unique new ID by appending an incrementing suffix and assign it

The repair rules thus encode how to *apply* the actionable hints in the diagnostics back into the JSON IR automatically without manual guesswork, enabling effective one-pass agent fixes during an interactive or batch repair cycle.

Sources: [benchmarks/repair-rounds/repairs.mjs:40-150](), [benchmarks/repair-rounds/defects.mjs:55-165]().

---

## CLI Usage and Practical Integration

The main interface to obtain actionable validator hints is:

```bash
archify validate <diagram_type> <file.json> --quality <profile> --json
```

The CLI:

- Runs input diagnostic checks
- Runs JSON schema validation
- Spawns a renderer subprocess to perform layout validation and emit diagnostics
- Collects all diagnostics into a unified JSON receipt including `diagnostics[]` and `supportedFixes`
- Returns the structured JSON receipt to `stdout`

An LLM handler can then parse the `diagnostics[]` array to extract actionable fixes and patch the source JSON accordingly, feeding it back into the next validation cycle.

If the renderer crashes or fails without emitting diagnostics, the CLI uses the diagnostic boundary to wrap the failure in a generic `internal/unclassified` diagnostic ensuring the agent still receives meaningful machine-readable feedback.

Sources: [bin/archify.mjs:20-85](), [archify/renderers/shared/diagnostics.mjs:70-130](), [test/architecture-component-diagnostics.test.mjs:40-140]().

---

# Summary

Archify's actionable validator hints enable a structured, LLM-friendly error reporting mechanism with:

- Rich, structured diagnostic messages annotated with precise JSON instance paths and evidence
- A structured repair receipt listing supported fixes pointing to JSON fields and suggested values or coordinates
- Geometry oracle-based validation producing numeric coordinate hints for spatial corrections
- A robust diagnostic boundary transforming runtime failures into structured diagnostics
- Fully automated one-pass JSON repair rules that apply fixes based directly on diagnostics without external oracle knowledge

Together, these features create a deterministic and transparent interface between human or LLM agents and Archify's internal layout validation system, facilitating reliable, automated diagram repairs and iterative refinement loops.

---

# Appendices

### Acronyms and Terms

| Term | Meaning |
|-------|---------|
| LLM | Large Language Model (such as GPT, Claude) |
| IR | Intermediate Representation (typed JSON diagram model) |
| CLI | Command Line Interface |
| Diagnostic | Structured error/warning message returned by validator |
| Supported Fix | Suggested textual or coordinate edit to repair a diagnostic |
| Repair Receipt | JSON object returned by `archify validate --json` containing diagnostics and fixes |

---

# References for Implementation

- Defect injection catalog and oracle repairs: `benchmarks/repair-rounds/defects.mjs` [5-171]()
- Repair rules for automated fix: `benchmarks/repair-rounds/repairs.mjs` [1-154]()
- Diagnostic normalization & boundary: `archify/renderers/shared/diagnostics.mjs` [1-172]()
- Repair-rounds benchmark main logic: `benchmarks/repair-rounds/benchmark.mjs` [1-189]()
- Component-level diagnostic tests with structured hints: `test/architecture-component-diagnostics.test.mjs` [1-138]()

---

# Diagrams Recap

```mermaid
graph TD
    LLM["LLM / Agent"]
    CLI["archify CLI (bin/archify.mjs)"]
    InputCheck["Input Diagnostic (inputDiagnostic())"]
    SchemaCheck["Schema Validation (ajv)"]
    RendererValidate["Renderer Layout Validate()"]
    GeometryOracle["Geometry Helpers (geometry.mjs)"]
    DiagnosticMsg["Structured Diagnostics & Fixes"]
    LLMRepair["LLM Applies Fixes to JSON"]
    
    LLM --> CLI
    CLI --> InputCheck
    CLI --> SchemaCheck
    CLI --> RendererValidate
    RendererValidate --> GeometryOracle
    InputCheck --> DiagnosticMsg
    SchemaCheck --> DiagnosticMsg
    RendererValidate --> DiagnosticMsg
    DiagnosticMsg --> LLMRepair
    LLMRepair --> LLM
```

```mermaid
classDiagram
    class "shared/geometry.mjs" {
        +rectsOverlap(a, b, gap)
        +suggestComponentSeparation(a, b, gap)
        +suggestLabelObstacleFix(labelRect, dx, dy, obstacleRect)
    }
    class "renderers/architecture/render-architecture.mjs" {
        +validate()
        +checkLabelOverflow()
    }
    class "renderers/shared/diagnostics.mjs" {
        +installRendererDiagnosticBoundary()
        +recordDiagnostic()
        +throwDiagnosticError()
    }
    class "benchmarks/repair-rounds/repairs.mjs" {
        +applyFix(diagnostic, doc)
    }
    
    "renderers/architecture/render-architecture.mjs" ..> "shared/geometry.mjs" : uses
    "renderers/architecture/render-architecture.mjs" ..> "renderers/shared/diagnostics.mjs" : uses
    "benchmarks/repair-rounds/repairs.mjs" ..> "renderers/shared/diagnostics.mjs" : uses
```

---

Sources:  
[benchmarks/repair-rounds/benchmark.mjs:1-189](),  
[benchmarks/repair-rounds/defects.mjs:1-171](),  
[archify/renderers/shared/diagnostics.mjs:1-172](),  
[benchmarks/repair-rounds/repairs.mjs:1-154](),  
[test/architecture-component-diagnostics.test.mjs:1-138](),  
[archify/renderers/shared/geometry.mjs:1-52](),  
[archify/renderers/architecture/render-architecture.mjs:15-45](),  
[archify/renderers/dataflow/render-dataflow.mjs:23](),  
[archify/renderers/lifecycle/render-lifecycle.mjs:140-185](),  
[bin/archify.mjs:10-90]()

---

# Page: DeepSeek Harness Integration

# DeepSeek Harness Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/packages/archify-dsh.json](community/packages/archify-dsh.json)
- [integrations/deepseek-harness/CHANGELOG.md](integrations/deepseek-harness/CHANGELOG.md)
- [integrations/deepseek-harness/PACKAGE_README.md](integrations/deepseek-harness/PACKAGE_README.md)
- [integrations/deepseek-harness/README.md](integrations/deepseek-harness/README.md)
- [integrations/deepseek-harness/package.json](integrations/deepseek-harness/package.json)
- [integrations/deepseek-harness/release.json](integrations/deepseek-harness/release.json)
- [integrations/deepseek-harness/scripts/distribution-acceptance.mjs](integrations/deepseek-harness/scripts/distribution-acceptance.mjs)
- [integrations/deepseek-harness/scripts/pack.mjs](integrations/deepseek-harness/scripts/pack.mjs)
- [integrations/deepseek-harness/scripts/release-source.mjs](integrations/deepseek-harness/scripts/release-source.mjs)
- [integrations/deepseek-harness/scripts/resolve-cli.mjs](integrations/deepseek-harness/scripts/resolve-cli.mjs)
- [integrations/deepseek-harness/test/adapter-staging.test.mjs](integrations/deepseek-harness/test/adapter-staging.test.mjs)
- [integrations/deepseek-harness/test/docs-contract.test.mjs](integrations/deepseek-harness/test/docs-contract.test.mjs)
- [integrations/deepseek-harness/test/package-contract.test.mjs](integrations/deepseek-harness/test/package-contract.test.mjs)
- [integrations/deepseek-harness/test/resolve-cli.test.mjs](integrations/deepseek-harness/test/resolve-cli.test.mjs)
- [integrations/deepseek-harness/test/tarball-contract.test.mjs](integrations/deepseek-harness/test/tarball-contract.test.mjs)

</details>



The `@tt-a1i/archify-dsh` package is a community-driven integration that enables Archify as a native agent skill within the **DeepSeek Harness (DSH)** ecosystem. It provides a **Skill-only** bundle architecture designed for tight security and operational isolation, ensuring no telemetry, no native tool dependencies, and no invasive post-install hooks.

## Integration Architecture

This integration follows a **Zero-Impact Core** philosophy where Archify’s primary codebase remains unaware of DSH runtime internals. The adapter manifests itself in a dedicated package with strict distribution and operational contracts.

- The `package.json` [integrations/deepseek-harness/package.json:1-44]() declares the adapter as `@tt-a1i/archify-dsh` version `1.0.0` supporting Node.js engines `^22.19.0 || >=24.0.0`.
- The `release.json` [integrations/deepseek-harness/release.json:1-5]() pins the immutable Archify Skill snapshot source commit, and the exact DSH runtime version (`0.1.2-rc.1`) tested for compatibility.

### Skill-Only Bundle Contract

To maintain a pure Skill integration, the adapter enforces:

- **No Native Tools:** The package contains only JavaScript and Markdown resources. No native binaries or external dependencies are bundled. This ensures a stable runtime without system-level side effects [integrations/deepseek-harness/test/package-contract.test.mjs:12-86]().

- **No Postinstall Hooks:** Lifecycle scripts such as `preinstall` or `postinstall` are omitted in the adapter manifest, preventing arbitrary code execution during installation [integrations/deepseek-harness/test/package-contract.test.mjs:46-64]().

- **Skill Provider Injection via Patch:** The adapter uses a `cordis.patch.yml` directive to inject a filesystem Skill provider into the DSH runtime, uniquely identified as `archify-skill-filesystem`. The provider namespaces itself as `archify-plugin` and explicitly disables default root discovery (`includeDefaultRoots: false`). The patch uses a `!!js` host-side expression to resolve the installed package directory relevant to the Skill at runtime. This patch is trusted and evaluated by the DSH host process, not the agent sandbox [integrations/deepseek-harness/test/package-contract.test.mjs:66-86](), [integrations/deepseek-harness/README.md:13-19]().

- **Immutable Source Snapshot and Versioning:** Release assets are tied to immutable repository commits. The integration packages a stable Archify Skill snapshot pinned to a particular git commit (`7158026e852f3aa6578c741e673b46d7878c92c1`), which includes important fixes after the `v3.0.1` tag. The adapter and Skill versions remain independent but coordinated via `release.json` [integrations/deepseek-harness/README.md:7-9]().

### DSH to Archify Skill Data Flow

The high-level flow of a Skill invocation within the DSH runtime with this adapter is:

```mermaid
graph TD
  subgraph DSH_Runtime ["@deepseek-ai/dsh Runtime"]
    DSH_L["Cordis Loader"]
    DSH_FS["@deepseek-ai/dsh-skill-filesystem"]
  end

  subgraph Adapter ["@tt-a1i/archify-dsh Adapter"]
    PATCH["cordis.patch.yml"]
    RESOLVE["JS resolve for bundledSkillDir"]
  end

  subgraph Skill_Payload ["Archify Skill Payload"]
    SKILL_MD["skills/archify/SKILL.md (prompt contract)"]
    BIN["skills/archify/bin/archify.mjs (entry)"]
  end

  DSH_L -- "Apply Patch" --> PATCH
  PATCH -- "Resolve 'skills' dir" --> RESOLVE
  RESOLVE -- "Filesystem Skill Dir" --> SKILL_MD
  DSH_FS -- "Scan & Provide Skill Files" --> SKILL_MD
  DSH_FS -- "Execute Skill CLI" --> BIN
```

This represents that the DSH runtime loader applies the patch during activation. The patch defines a provider mapped to the installed Skill directory inside the adapter, which the runtime scans for Skill definitions and binaries. Invocation occurs through the filesystem Skill provider running Archify’s CLI binary [integrations/deepseek-harness/test/package-contract.test.mjs:66-85](), [integrations/deepseek-harness/README.md:13-19]().

## Tarball and Distribution Contract

### Packaging and Staging

The adapter’s npm tarball is created with a dedicated `pack.mjs` script [integrations/deepseek-harness/scripts/pack.mjs:1-83](). This script:

- Stages adapter files from the committed repository snapshot (`releaseSnapshot`)
- Stages a **clean Skill** payload by copying only files from the declared immutable Archify Skill commit, stripping development dependencies and scripts
- Includes key adapter files (`package.json`, `cordis.patch.yml`, `release.json`, license files, Skill README) in the final tarball
- Ensures no forbidden files such as tests, lockfiles, internal dev scripts, or node_modules are present

### Forbidden File Patterns

To uphold its Skill-only purity, the adapter blocks packaging of these path patterns:

- `node_modules/`
- `test/`
- Development tools (e.g. `generate-validators.mjs`, `generate-brand-marks.mjs`)
- `package-lock.json`
- Internal scripts like `probe-skills` or `distribution-acceptance`

Corresponding tests confirm that these forbidden files never appear in the tarball [integrations/deepseek-harness/test/tarball-contract.test.mjs:16-76]().

### Typical Tarball Structure

| Path                           | Purpose                                                     |
|-------------------------------|-------------------------------------------------------------|
| `package.json`                 | Adapter manifest for npm                                     |
| `cordis.patch.yml`             | DSH runtime patch for Skill provider injection              |
| `lib/index.js`                 | Optional entry point for adapter                              |
| `skills/archify/`              | Clean staged Archify Skill containing core logic             |
| `release.json`                 | Immutable versioning: Skill commit and DSH runtime version   |
| `README.md`                   | Adapter integration documentation                            |
| `LICENSE`                     | License and notices                                         |

## Distribution Acceptance Tests

Every adapter release goes through a rigorous **Distribution Acceptance (DA)** test suite implemented by `distribution-acceptance.mjs` [integrations/deepseek-harness/scripts/distribution-acceptance.mjs:1-454](). This suite simulates clean installation and runtime conditions to verify full operational correctness.

### Acceptance Test Stages

The acceptance script runs these checks sequentially:

1. **Pack Tarball:** Runs `pack.mjs` and validates the produced tarball identity and file list.

2. **Tarball Extraction:** Extracts tarball contents to a scratch directory and verifies no forbidden files exist.

3. **Install DSH Runtime:** Uses `pnpm` to install the exact pinned version of `@deepseek-ai/dsh` (`0.1.2-rc.1`) to an isolated profile, with automatic retry on transient network failures.

4. **Add Plugin:** Adds the Archify adapter plugin to DSH using `dsh plugin add`.

5. **DSH Boot:** Spawns a DSH process to verify plugin registration.

6. **Skill Probe:** Waits for a `skill-probe.json` file emitted by the plugin at runtime, reporting its registered provider and configuration.

7. **Skill Smoke Invoke:** Runs a simple Skill invocation command `dsh archify -- help` to validate execution.

8. **Plugin Uninstall:** Removes the plugin via `dsh plugin remove`.

9. **Post-Uninstall Boot:** Ensures that the DSH runtime boots normally after plugin removal.

```mermaid
graph TD
  A[Pack Tarball with pack.mjs] --> B[Extract Tarball and Validate]
  B --> C[Install DSH Runtime via pnpm]
  C --> D[Add Archify DSH Plugin]
  D --> E[Spawn DSH Boot Process]
  E --> F[Wait for Skill Probe (skill-probe.json)]
  F --> G[Invoke Skill for Smoke Test]
  G --> H[Remove Archify DSH Plugin]
  H --> I[Final DSH Boot Check]
```

The acceptance process reserves standard output strictly for JSON test receipts, ensuring machine-readable results [integrations/deepseek-harness/test/package-contract.test.mjs:83-90]().

### Transient Network Retry

Network operations, especially `pnpm` package installations, are prone to transient failures and sporadic DNS or ECONNRESET errors. To improve test reliability, a helper `transient-retry.mjs` implements retries on common transient network failure error codes.

```mermaid
graph TD
  START["runWithTransientNetworkRetry(runAttempt, maxAttempts)"]
       --> ATTEMPT["Execute runAttempt(attempt)"]
  ATTEMPT -- "Success (exit code 0)" --> SUCCESS["Return success result"]
  ATTEMPT -- "Failure (error or non-zero exit)" --> CHECK{"Is transient network failure?"}
  CHECK -- "No" --> FAIL_NO_RETRY["Return failure result"]
  CHECK -- "Yes" --> MAX_ATTEMPTS{"attempt < maxAttempts?"}
  MAX_ATTEMPTS -- "Yes" --> ATTEMPT
  MAX_ATTEMPTS -- "No" --> FAIL_MAX_ATTEMPTS["Return failure result"]
```

This logic retries commands up to a configured `maxAttempts` count, only on specific error patterns like `ETIMEDOUT`, `ECONNRESET`, or `EAI_AGAIN` [integrations/deepseek-harness/scripts/transient-retry.mjs:1-23](), [integrations/deepseek-harness/test/transient-retry.test.mjs:9-44]().

## Cross-Platform CLI Resolution

To enable the acceptance tests and scripts to run smoothly on Windows (especially in GitHub Actions CI environments), the adapter employs a cross-platform command resolver `resolve-cli.mjs` [integrations/deepseek-harness/scripts/resolve-cli.mjs:1-80]().

Key features include:

- On Windows, appends `.cmd` or `.exe` extensions for commands such as `npm`, `npx`, and `tar`.

- For `pnpm` on Windows, detects and invokes the `.cjs` entry with Node.js explicitly to avoid shell parsing bugs with `pnpm.cmd`.

- Similarly, for `npm` and `npx` on Windows, it locates the JavaScript CLI path (e.g., `npm-cli.js`) and runs it via `node.exe`.

- For the Windows `tar` command, it explicitly calls `System32\tar.exe` from the `SystemRoot` to avoid conflicts with Git for Windows bundled `bsdtar`.

The module exposes `resolveCli`, `resolveCliInvocation`, `spawnCliSync`, and `spawnCli` wrappers that abstract these platform details and ensure reliable cross-platform command execution [integrations/deepseek-harness/test/resolve-cli.test.mjs:3-50]().

# Summary Diagram: Mapping the Integration Ecosystem

```mermaid
graph TD
  subgraph Archify_Codebase
    SKILL_MD["skills/archify/SKILL.md"]
    SKILL_BIN["skills/archify/bin/archify.mjs"]
    SKILL_RLS["skills/archify/skill-release.json"]
  end

  subgraph Adapter_Package
    PATCH["cordis.patch.yml"]
    PCK_SCRIPT["scripts/pack.mjs"]
    RLS_SNAP["release.json"]
    PKG_JSON["package.json"]
  end

  subgraph DSH_Environment
    DSH_RUNTIME["@deepseek-ai/dsh@0.1.2-rc.1"]
    DSH_PROFILE["profile: archify-dsh-acceptance"]
    DSH_CLI["dsh command"]
    PLUGIN_FS["archify-skill-filesystem provider"]
  end

  DSH_RUNTIME -->|runs| DSH_CLI
  DSH_CLI -->|loads| PATCH
  PATCH -->|inserts| PLUGIN_FS
  PLUGIN_FS -->|provides| SKILL_MD
  PLUGIN_FS -->|executes| SKILL_BIN
  PCK_SCRIPT -->|packs files per| PKG_JSON & RLS_SNAP & PATCH & SKILL_MD
  Adapter_Package -->|npm tarball| DSH_PROFILE
```

# Key Elements Summary

| Element                     | Role                                                                                       | Location / Entry Point                              |
|-----------------------------|--------------------------------------------------------------------------------------------|----------------------------------------------------|
| `@tt-a1i/archify-dsh`       | Adapter NPM package bundling Archify Skill for DSH                                         | `integrations/deepseek-harness/package.json`       |
| `cordis.patch.yml`           | DSH patch to inject Archify Skill filesystem provider, resolves package `skills` directory | `integrations/deepseek-harness/cordis.patch.yml`   |
| `release.json`               | Locked Skill source commit and pinned DSH version                                          | `integrations/deepseek-harness/release.json`       |
| `pack.mjs`                  | Script that stages adapter inputs and Skill payload, builds the NPM tarball                | `integrations/deepseek-harness/scripts/pack.mjs`   |
| `distribution-acceptance.mjs`| Acceptance test script validating packaging, install, runtime loading, and invocation      | `integrations/deepseek-harness/scripts/distribution-acceptance.mjs` |
| `resolve-cli.mjs`            | Cross-platform CLI command resolution helper for CI environments                           | `integrations/deepseek-harness/scripts/resolve-cli.mjs` |
| Skill source snapshot        | Immutable Archify Skill snapshot commit pinned for integration                             | Commit `7158026e852f3aa6578c741e673b46d7878c92c1`  |

---

**Sources:**  
- [integrations/deepseek-harness/README.md:1-61]()  
- [integrations/deepseek-harness/test/package-contract.test.mjs:10-90]()  
- [integrations/deepseek-harness/test/tarball-contract.test.mjs:15-76]()  
- [integrations/deepseek-harness/scripts/pack.mjs:1-83]()  
- [integrations/deepseek-harness/scripts/distribution-acceptance.mjs:1-454]()  
- [integrations/deepseek-harness/scripts/transient-retry.mjs:1-23]()  
- [integrations/deepseek-harness/scripts/resolve-cli.mjs:1-80]()  
- [integrations/deepseek-harness/test/resolve-cli.test.mjs:3-50]()  
- [integrations/deepseek-harness/release.json:1-5]()

---

# Page: Hermes Agent and Community Packages

# Hermes Agent and Community Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [community/README.md](community/README.md)
- [community/package.schema.json](community/package.schema.json)
- [integrations/hermes-agent/.gitignore](integrations/hermes-agent/.gitignore)
- [integrations/hermes-agent/README.md](integrations/hermes-agent/README.md)
- [integrations/hermes-agent/__init__.py](integrations/hermes-agent/__init__.py)
- [integrations/hermes-agent/plugin.yaml](integrations/hermes-agent/plugin.yaml)
- [integrations/hermes-agent/test/plugin-contract.test.mjs](integrations/hermes-agent/test/plugin-contract.test.mjs)
- [scripts/check-community-packages.mjs](scripts/check-community-packages.mjs)
- [website/src/data/community.ts](website/src/data/community.ts)
- [website/src/pages/community.astro](website/src/pages/community.astro)
- [website/src/scripts/community.js](website/src/scripts/community.js)
- [website/src/styles/community.css](website/src/styles/community.css)
- [website/test/community-build.test.mjs](website/test/community-build.test.mjs)
- [website/test/community.test.mjs](website/test/community.test.mjs)

</details>



This page documents the **Hermes Agent** integration plugin for Archify, the **community package registry** contract used for domain extensions around Archify, and the validation tooling that ensures reliable metadata for community packages. It provides an in-depth technical overview of their implementation, data flow, function contracts, and relationships within the Archify ecosystem.

---

## 1. Overview and Scope

Archify itself does **not** include any in-process external plugin API or third-party code execution within the core renderer or validation pipelines. Instead, the **Hermes Agent integration** acts as a **Skill-only** plugin that forwards typed JSON Intermediate Representation (IR) authored by LLMs or other interfaces to the Archify Node.js CLI, running the normal `bin/archify.mjs` runtime externally.

**Community packages** are **standalone metadata-only packages** which index and describe Archify skill packs, scenario recipes, brand-mark libraries, locales, and CLI wrappers. They wrap around Archify but never embed code inside Archify itself.

The following components form the contract and tooling for this plugin ecosystem:
- **Hermes Agent integration**: Python skill registration that calls the Archify CLI.
- **Community package metadata JSON schema**: Standardized, strict metadata contract under `community/package.schema.json`.
- **Community package validation script**: `scripts/check-community-packages.mjs` enforces schema and additional syntactic rules.
- **Public community catalog website**: Displays validated package metadata derived directly from registry JSON files.

---

## 2. Hermes Agent Plugin

### 2.1. Implementation and Purpose

The Hermes Agent integration lives inside `integrations/hermes-agent/` as a **Python skill-only Hermes plugin**. It **registers the Archify `SKILL.md` skill manifest** for use by Hermes, but:
- It does **not** provide any native Python render tools or services.
- It does **not** port or fork the Archify Node.js renderer.
- It runs Archify diagrams by **delegating to the existing Node CLI (`node bin/archify.mjs`)** in a subprocess.
- It is compatible with Node.js 18+ on the host system or inside compatible Docker containers.

This separation keeps the Archify renderer trusted and unchanged while enabling Hermes agent users to request Archify diagrams as a skill.

### 2.2. Key Functions and Data Flow

Defined in `integrations/hermes-agent/__init__.py`, the critical functions include:

- `_hermes_home()`: Determines the Hermes home directory (`$HERMES_HOME` or default `~/.hermes`).
- `skill_md_candidates()`: Generates search paths for the `SKILL.md` skill manifest. Looks in plugin-relative `skills/archify/SKILL.md`, repository `archify/SKILL.md`, user-configured `ARCHIFY_SKILL_ROOT`, and the Hermes home directory.
- `resolve_skill_md()`: Iterates candidates, returning the first existing `SKILL.md` path. Raises FileNotFoundError if none found.
- `register(ctx)`: Registers the skill with Hermes using the resolved `SKILL.md` file and a descriptive string explaining Archify diagram capabilities.

```python
def register(ctx) -> None:
  ctx.register_skill("archify", resolve_skill_md(), description=_SKILL_DESCRIPTION)
```

The skill uses no bundled binary or packed artifacts; it relies on external Node.js CLI invocation for processing.

### 2.3. Plugin Manifest

The `plugin.yaml` manifest declares:
- `name: archify`
- `kind: standalone`
- No native tools or hooks (`provides_tools` and `provides_hooks` absent).
- Pure skill registration only.

### 2.4. Environment and Installation

Installation often involves adding a symlink for the Archify skill directory into `~/.hermes/skills/archify`, matching the location where the plugin expects skill files.

Hermes runs Archify CLI by subprocess, passing JSON IR specifications authored externally to produce HTML architecture visualizations.

---
### Diagram: Hermes Agent Plugin Data Flow

```mermaid
flowchart TD
  NL["Natural Language Intent (Hermes user request)"]
  Hermes["Hermes Agent (Python skill)"]
  Resolve["resolve_skill_md() → SKILL.md"]
  CLI["node bin/archify.mjs CLI"]
  JSONIR["Typed JSON Intermediate Representation (IR)"]
  HTML["Rendered HTML Diagram Artifact"]

  NL --> Hermes
  Hermes --> Resolve
  Hermes --> CLI
  NL --> JSONIR
  JSONIR --> CLI
  CLI --> HTML
```

*Description:* User intent arrives at Hermes Agent, which resolves the skill manifest and invokes Archify CLI with typed JSON IR to render the visualization as a standalone HTML file.

**Sources:** `integrations/hermes-agent/__init__.py:8-60`(), `integrations/hermes-agent/plugin.yaml`(), `integrations/hermes-agent/README.md:1-100`(), `integrations/hermes-agent/test/plugin-contract.test.mjs:1-139`()

---

## 3. Community Packages Registry

### 3.1. Purpose and Design

Community packages extend Archify without embedding code:

- They are **metadata JSON documents** describing independent skill packs, scenario recipe sets, brand-mark and visual presets, locale translations, and CLI wrappers.
- The package content itself (skills, wrappers, scenarios) lives in **external repositories** or npm packages.
- The metadata lives under `community/packages/` as JSON files and registers to the public catalog.
- The registry is **read-only** for Archify core, which never executes any package code.
- Designed for **deterministic validation** and transparent community maintenance.

### 3.2. Package Types and Roles

| Type         | Description                                                                                   | Example                        |
|--------------|-----------------------------------------------------------------------------------------------|--------------------------------|
| `skill`      | Agent skill pack: `SKILL.md`, domain docs, examples                                         | "Archify for Kubernetes"       |
| `recipe`     | Scenario or recipe library (matching Archify scenario shape)                                 | E-commerce request flow recipes |
| `brand-marks`| Brand identity catalogs, visual presets                                                    | Corporate theme sets            |
| `locale`     | Language packs for Archify UI and docs                                                     | Chinese community localization  |
| `wrapper`    | CLI tools producing Archify JSON IR and invoking CLI                                        | Terraform state diagram wrapper |

### 3.3. Metadata Contract (`package.schema.json`)

`community/package.schema.json` imposes strict rules:

- Required fields: `name`, `type`, `summary`, `author`, `repository`, `archify`, and `schemaVersions`.
- `name`: lowercase kebab-case string matching JSON file name.
- `type`: enum of the five package types.
- `summary`: localized `{ en, zh }` strings, length constraints.
- `author`: must include `name` and optional https URL.
- `repository`: public https URL to the code or package source.
- `archify`: semver-compatible Archify version or range (`3.0.1`, `^3.0.1`, `>=3.0.0 <4.0.0`).
- `schemaVersions`: nonempty unique array of positive integers indicating compatible Archify JSON IR schema versions.
- Optional: `homepage`, `tags`, and up to 8 `evidence` links with label and https URL.

Unknown fields are rejected to enforce contract tightness.

### 3.4. Validation

`check-community-packages.mjs` is a **dependency-free Node.js script** run from the repository root to:

- Validate all JSON package files under `community/packages/*.json` against schema and additional patterns.
- Check URL syntax, semver constraints, tag uniqueness, and metadata completeness.
- Enforce file name matching the `name` field.
- Detect duplicate package names.
- Return a structured report of failures or successful validation.

This tool ensures every PR adding or updating community package metadata maintains high integrity and deterministic validation.

### 3.5. Publishing and Lifecycle

- Authors publish package code **externally** (e.g. GitHub, npm).
- Metadata is added via PR to Archify under `community/packages/`.
- After validation success, the public catalog website rebuilds with updated listings.
- Removal is via PR with log trace, applied upon maliciousness, abandonment, or obsolescence.

---
### Diagram: Community Package Metadata Flow and Validation

```mermaid
flowchart TD
  PackageRepo["External Package Repository (GitHub, npm)"]
  MetadataFile["community/packages/<name>.json Metadata"]
  ValidationScript["scripts/check-community-packages.mjs"]
  Registry["Archify Community Registry"]
  WebsiteBuild["Website Static Build (Vite/Astro)"]
  PublicCatalog["https://tt-a1i.github.io/archify/community.html"]

  PackageRepo --> MetadataFile
  MetadataFile --> ValidationScript
  ValidationScript --PASS--> Registry
  Registry --> WebsiteBuild
  WebsiteBuild --> PublicCatalog
```

*Description:* Community authors maintain package repositories. Metadata is added locally and pushed as JSON files. The validation script checks conformance, then approved packages populate the registry. The static website compiles the catalog for public browsing.

**Sources:** `community/package.schema.json:1-79`(), `scripts/check-community-packages.mjs:1-164`(), `community/README.md:1-107`(), `website/src/data/community.ts:1-37`(), `website/src/pages/community.astro:1-99`(), `website/test/community.test.mjs:1-100`()

---

## 4. Public Community Catalog Website

The package metadata feeds into the public-facing registry website (`community.html`), which:

- Loads the validated JSON metadata during build time using `import.meta.glob`.
- Sorts packages and counts types for UI filtering.
- Displays package cards on the page with bilingual (English/Chinese) support.
- Provides filtering by package type and language toggling via client-side JavaScript (`website/src/scripts/community.js`).
- Escapes untrusted content robustly to avoid injection.
- Shows author names, compatible Archify versions, supported JSON IR schema versions, and evidence links.

The UI styles are defined in `website/src/styles/community.css`, creating a polished interactive catalog with accessibility and responsiveness.

---
### Diagram: Community Catalog Page Rendering Data Flow

```mermaid
flowchart TD
  ValidatedEntries["CommunityPackage[] validated metadata"]
  ImportGlob["Vite import.meta.glob('../../../community/packages/*.json')"]
  validateHandler["validatePackageEntries()"]
  DataStore["TypeScript typed store (website/src/data/community.ts)"]
  CatalogPage["community.astro"]
  ClientJS["community.js client script"]
  DOM["Rendered package cards in HTML DOM"]
  CSS["community.css styles"]

  ValidatedEntries --> ImportGlob
  ImportGlob --> validateHandler
  validateHandler --> DataStore
  DataStore --> CatalogPage
  CatalogPage --> DOM
  CatalogPage --> CSS
  DOM --> ClientJS
```

**Sources:** `website/src/data/community.ts:1-37`(), `website/src/pages/community.astro:1-99`(), `website/src/scripts/community.js:1-66`(), `website/src/styles/community.css:1-95`(), `website/test/community.test.mjs:1-100`()

---

## 5. Summary

| Component                       | Purpose                                           | Language/Tech           | Location                           |
|--------------------------------|--------------------------------------------------|------------------------|----------------------------------|
| Hermes Agent Python plugin      | Register Archify skill, invoke CLI in subprocess | Python                 | `integrations/hermes-agent/`      |
| Community package metadata      | Package registry JSON contract and metadata      | JSON Schema + Node.js   | `community/package.schema.json`, `community/packages/` |
| Validation script               | Validate package JSON metadata                    | Node.js (ESM)          | `scripts/check-community-packages.mjs` |
| Public community catalog website| List and render community packages                | Astro + TypeScript + JS| `website/src/pages/community.astro`, etc.|

Archify maintains a secure and maintainable ecosystem by isolating third-party package extensions outside the core renderer and agent execution. The Hermes Agent plugin delegates rendering to the canonical Node CLI, ensuring compatibility and reproducibility. Community package metadata undergoes strict syntactic validation and is published openly with author evidence. The website exposes a bilingual, searchable catalog that reflects validated community contributions.

---

# Appendix: Key Code Entities and Locations

| Entity/Function              | Description                                | File and Lines                                |
|-----------------------------|--------------------------------------------|-----------------------------------------------|
| `_hermes_home()`             | Resolve Hermes home directory path          | `integrations/hermes-agent/__init__.py:22-26`|
| `skill_md_candidates()`      | List candidate SKILL.md file paths           | `integrations/hermes-agent/__init__.py:29-38`|
| `resolve_skill_md()`         | Return first existing SKILL.md file           | `integrations/hermes-agent/__init__.py:41-55`|
| `register(ctx)`              | Register skill with Hermes context            | `integrations/hermes-agent/__init__.py:58-60`|
| `validatePackage()`          | Validate single community package metadata    | `scripts/check-community-packages.mjs:52-133`|
| `validatePackageEntries()`   | Validate multiple package entries              | `scripts/check-community-packages.mjs:136-155`|
| `CommunityPackage` interface | Package metadata TypeScript interface         | `website/src/data/community.ts:10-21`         |
| Community catalog UI actions | Filter, language toggle, animation logic      | `website/src/scripts/community.js:2-65`        |
| Community catalog page       | Render community package listing, filter UI   | `website/src/pages/community.astro:21-99`      |

---

# References

- Archify Hermes Agent README: `integrations/hermes-agent/README.md`
- Hermes Agent core plugin: `integrations/hermes-agent/__init__.py`
- Community package metadata JSON schema: `community/package.schema.json`
- Community package validation script: `scripts/check-community-packages.mjs`
- Community catalog Typescript data: `website/src/data/community.ts`
- Community catalog UI Astro page: `website/src/pages/community.astro`
- Community catalog interaction script: `website/src/scripts/community.js`
- Community catalog CSS styles: `website/src/styles/community.css`

---

This closes section 6.4, documenting the Hermes Agent integration plugin and the community package metadata registry with associated tooling, fulfilling the Archify agent skill interface ecosystem.

---

# Page: Examples, Docs Site and Gallery

# Examples, Docs Site and Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/examples/lifecycle-agent-run.html](archify/examples/lifecycle-agent-run.html)
- [docs/gallery.html](docs/gallery.html)
- [docs/gallery/artifacts/agent-run.lifecycle.html](docs/gallery/artifacts/agent-run.lifecycle.html)
- [docs/gallery/artifacts/deployment-release.lifecycle.html](docs/gallery/artifacts/deployment-release.lifecycle.html)
- [docs/gallery/manifest.json](docs/gallery/manifest.json)
- [examples/archify-repo-grid.html](examples/archify-repo-grid.html)
- [examples/archify-repo.html](examples/archify-repo.html)
- [examples/lifecycle-agent-run.html](examples/lifecycle-agent-run.html)
- [examples/maka-architecture.html](examples/maka-architecture.html)
- [examples/rag-pipeline.html](examples/rag-pipeline.html)

</details>



This section provides a high-level overview of Archify's bundled example diagrams, their rendered artifacts, the Proof Lab gallery hosted in the documentation site, and the public Astro website. These components showcase Archify's core capabilities, provide canonical references for schema and layout validation, and serve as the project's external face for users and contributors.

## Bundled JSON IR Examples and Rendered Artifacts

Archify bundles a carefully selected set of canonical JSON Intermediate Representation (IR) example files covering all supported diagram types. These examples serve dual roles: 

- As golden fixture inputs to the automated test suite ensuring consistent and correct rendering.
- As reference scenarios illustrating typical use cases and showcasing distinct visual styles and layout features.

Each example JSON file corresponds to a rendered HTML artifact demonstrating the final visual output for that scenario. Common diagram types included are:

| Diagram Type  | Example File                         | Description Highlight                                 |
|---------------|------------------------------------|------------------------------------------------------|
| Architecture  | `web-app.architecture.json`         | Uses grid layouts, nested regions, and semantic coloring. |
| Workflow      | `agent-tool-call.workflow.json`     | Highlights lane-based layout, orthogonal routing, and phases. |
| Sequence      | `cache-miss-request.sequence.json`  | Demonstrates lifelines, activation bars, and message ordering. |
| Data Flow     | `product-analytics.dataflow.json`   | Shows multi-stage processing and secure boundary visualization. |
| Lifecycle     | `agent-run.lifecycle.json`           | Presents state bands (Phase, Event, Outcome) and transitions. |
| ERD           | `erd-orders.erd.json`                | Entity-relationship modeling with cardinality and attributes. |
| Class         | `class-payments.class.json`          | Class diagrams with bus routing and member visibility. |
| Tree          | `tree.json`                         | Illustrates hierarchical parent-child relations.        |
| Timeline      | `timeline.json`                     | Events aligned over time axis.                          |
| Waterfall     | `waterfall.json`                    | Latency spans and dependencies in request pipelines.   |
| RAG Pipeline  | `rag-pipeline.json`                 | Example of pipeline flow using the signal-flow visual style. |
| Maka          | `maka-architecture.json`            | Modern microservices stack sample with semantic classes.|

For a comprehensive technical breakdown of these JSON IR files and their roles as test golden fixtures, see the child page [Bundled JSON IR Examples](#7.1).

### Bridging Natural Language and Code Entities through Examples

Archify’s examples serve as bridges linking system concepts in natural language to the concrete code artifacts that realize them.

```mermaid
flowchart LR
  NL["Natural Language Specification"]
  IR["JSON Intermediate Representation (IR)"]
  Validator["validate() - AJV Schema Validators"]
  Renderer["render-<diagramType>.mjs"]
  Template["assets/template.html - HTML + CSS + JS Template"]
  Output["Rendered Interactive HTML Artifact"]

  NL -->|LLM / manual authoring| IR
  IR -->|Schema validation| Validator
  Validator -->|Passed IR| Renderer
  Renderer -->|Injects SVG + Viewer scripts| Template
  Template --> Output
```

This flow encapsulates how an example scenario moves from a domain or system description, through JSON IR validation and rendering, to a polished HTML deliverable ready for viewing or embedding.

```mermaid
flowchart TD
  subgraph "Sample 'Agent Tool Call' Workflow Diagram"
    A[Input: 'agent-tool-call.workflow.json']
    B[Code: render-workflow.mjs]
    C[Layout: Lane centers, orthogonal edges, phases]
    D[Output: docs/gallery/artifacts/agent-tool-call.workflow.html]
  end

  A --> B
  B --> C
  C --> D
```

Sources:
- [examples/lifecycle-agent-run.html:1-144]()
- [examples/web-app-rendered.html:1-81]()
- [docs/gallery/manifest.json:1-228]()

## Documentation Site and Proof Lab Gallery

The `docs/` directory hosts a standalone GitHub Pages website presenting Archify’s documentation and a **Proof Lab gallery** of validated, curated example artifacts.

- The site root `docs/index.html` acts as a project landing page showcasing key diagrams and linking to start guides, references, and the gallery.
- The gallery page (`docs/gallery.html`) displays 11 rigorously validated scenario artifacts with interactive previews. Each diagram preview links directly to both the exact JSON source and the rendered HTML artifact.
- The gallery manifest (`docs/gallery/manifest.json`) contains metadata records including diagram IDs, types, node and edge counts, file paths, SHA-256 hashes, and detailed layout composition metrics such as route crossings, spacing, and label clearance. This acts as an authoritative record of artifact integrity and quality.
- Theme presets like `classic` and `signal-flow` are demonstrated interactively, showing Archify's flexible rendering style system.

The docs site uses a FOUC guard script to resolve theme preferences before first paint, ensuring a flicker-free user experience. It is built and updated through dedicated build scripts (`build-gallery.mjs`, `build-guide.mjs`, etc.) that assemble screenshots, manifest entries, and social previews.

For in-depth details on the docs site architecture, gallery manifest format, and update workflows, see [Documentation Site and Proof Lab Gallery](#7.2).

Sources:
- [docs/gallery.html:1-105]()
- [docs/gallery/manifest.json:1-228]()
- [docs/gallery/artifacts/agent-tool-call.workflow.html:1-33]()
- [examples/lifecycle-agent-run.html:135-181]()

## Astro Website Rebuild

Separately from the docs site, there is a full-featured modern public website built with [Astro](https://astro.build/), React, and TypeScript located in the `website/` directory.

- The website pulls from the shared gallery/community data and localization resources to present up-to-date project information and case studies.
- It implements robust layout components, theming support, local fonts, and Cloudflare integration for fast global delivery.
- The website has its own comprehensive test and evidence suite ensuring CI/CD stability, correctness of output, and continuity of visual brand assets.

This Astro-based site provides a scalable foundation for marketing, community engagement, and documentation beyond the basic GitHub Pages site.

For the full technical exploration of this website project's structure, build tools, and testing setup, see [Astro Website Rebuild](#7.3).

Sources:
- [website/** (not shown) for reference]()

## README Showcase and Marketing Proofs

Archify automatically generates a variety of marketing and community outreach proofs, which are crucial for project visibility, trust, and contributor recognition:

- README showcase artifacts: curated example diagrams embedded in the GitHub repository README files.
- Live-proof GIF and JSON scenes (`archify-live-proof.gif` and `.json`) demonstrating diagram animation and interactivity.
- Brand lockups, sponsor assets, community QR codes, and contributor cards showcasing people and supporters dynamically.
- These assets are kept fresh and consistent via a dedicated test set (`readme-showcase` tests) ensuring that marketing materials always reflect the current codebase and visual identity.

For implementation details and maintenance workflows of these marketing artifacts, see [README Showcase and Marketing Proofs](#7.4).

Sources:
- [docs/assets/archify-live-proof.json:1-41]()
- [docs/assets/archify-live-proof.gif:1-41]()

---

## Child Pages for Deep Dives

- [Bundled JSON IR Examples](#7.1) — Detailed examination of the canonical example JSON files, their schema particulars, and their associated rendered HTML artifacts across all diagram types.
- [Documentation Site and Proof Lab Gallery](#7.2) — Full explanation of the docs site structure, build scripts, gallery manifest, composition metrics, and case studies.
- [Astro Website Rebuild](#7.3) — Comprehensive coverage of the Astro + React + TypeScript website project, including pages, components, localization, and testing.
- [README Showcase and Marketing Proofs](#7.4) — How README showcase, live proofs, brand assets, and contributor recognition materials are generated and validated.

---

This section ties together Archify's example-driven validation, public-facing documentation, and marketing proofs, providing users and maintainers with canonical references and project narrative artifacts.

Sources:
- [examples/web-app-rendered.html:1-81]()
- [examples/lifecycle-agent-run.html:1-144]()
- [docs/gallery.html:1-105]()
- [docs/gallery/manifest.json:1-228]()
- [docs/assets/archify-live-proof.json:1-41]()

---

# Page: Bundled JSON IR Examples

# Bundled JSON IR Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/examples/class-payment-processors-rendered.html](archify/examples/class-payment-processors-rendered.html)
- [archify/examples/class-payments-rendered.html](archify/examples/class-payments-rendered.html)
- [archify/examples/erd-orders-rendered.html](archify/examples/erd-orders-rendered.html)
- [archify/examples/sequence-cache-miss-request.html](archify/examples/sequence-cache-miss-request.html)
- [archify/examples/subscription-billing-rendered.html](archify/examples/subscription-billing-rendered.html)
- [archify/examples/timeline-archify-dev-activity-rendered.html](archify/examples/timeline-archify-dev-activity-rendered.html)
- [archify/examples/timeline-payment-incident-rendered.html](archify/examples/timeline-payment-incident-rendered.html)
- [archify/examples/waterfall-checkout-request-rendered.html](archify/examples/waterfall-checkout-request-rendered.html)
- [archify/examples/waterfall-example-rebuild-rendered.html](archify/examples/waterfall-example-rebuild-rendered.html)
- [archify/examples/workflow-agent-tool-call-rendered.html](archify/examples/workflow-agent-tool-call-rendered.html)
- [docs/gallery/artifacts/agent-tool-call.workflow.html](docs/gallery/artifacts/agent-tool-call.workflow.html)
- [docs/gallery/artifacts/async-job-roundtrip.sequence.html](docs/gallery/artifacts/async-job-roundtrip.sequence.html)
- [docs/gallery/artifacts/cache-miss.sequence.html](docs/gallery/artifacts/cache-miss.sequence.html)
- [docs/gallery/artifacts/incident-response.workflow.html](docs/gallery/artifacts/incident-response.workflow.html)
- [docs/gallery/artifacts/orders.erd.html](docs/gallery/artifacts/orders.erd.html)
- [docs/gallery/artifacts/release-delivery.workflow.html](docs/gallery/artifacts/release-delivery.workflow.html)
- [examples/archify-repo-grid.html](examples/archify-repo-grid.html)
- [examples/archify-repo.html](examples/archify-repo.html)
- [examples/class-payment-processors-rendered.html](examples/class-payment-processors-rendered.html)
- [examples/class-payments-rendered.html](examples/class-payments-rendered.html)
- [examples/erd-orders-rendered.html](examples/erd-orders-rendered.html)
- [examples/maka-architecture.html](examples/maka-architecture.html)
- [examples/rag-pipeline.html](examples/rag-pipeline.html)
- [examples/sequence-cache-miss-request.html](examples/sequence-cache-miss-request.html)
- [examples/subscription-billing-rendered.html](examples/subscription-billing-rendered.html)
- [examples/timeline-archify-dev-activity-rendered.html](examples/timeline-archify-dev-activity-rendered.html)
- [examples/timeline-payment-incident-rendered.html](examples/timeline-payment-incident-rendered.html)
- [examples/waterfall-checkout-request-rendered.html](examples/waterfall-checkout-request-rendered.html)
- [examples/waterfall-example-rebuild-rendered.html](examples/waterfall-example-rebuild-rendered.html)
- [examples/workflow-agent-tool-call-rendered.html](examples/workflow-agent-tool-call-rendered.html)

</details>



Archify bundles a comprehensive set of canonical example JSON IR files, each paired with their rendered HTML counterparts, spanning all supported diagram types: architecture, workflow, sequence, dataflow, lifecycle, ERD, class, tree, timeline, waterfall, and Maka. These serve as essential authoritative fixtures reflecting typical schema-compliant input and rendering output, enabling users and maintainers to verify correctness, explore layout semantics, and serve as golden fixtures for regression testing.

## Purpose and Scope

This page documents the structure, content role, and key implementation points of the bundled example JSON files and their rendered artifacts found under `archify/examples` and `docs/gallery/artifacts`. These examples illustrate fundamental Archify capabilities such as coordinate-based layout, lane/phase budgeting, orthogonal routing, semantic color variants, and interactive guided views.

The examples also demonstrate how Archify's Intermediate Representation (IR) captures layout and semantic detail, which the renderers consume to produce polished diagrams accordingly. They form the backbone of the test suite's golden files and are essential references for contributor understanding and validation.

---

## Structure of Example Suites and Their Role

Each diagram type maintains at least one canonical example JSON IR file embodying core schema features and typical domain data, paired with a fully rendered HTML file demonstrating the intended visualization.

| Diagram Type | Example JSON IR File                   | Rendered HTML Artifact                 | Highlights / Role                                               |
|--------------|--------------------------------------|--------------------------------------|----------------------------------------------------------------|
| Architecture | `rag-pipeline.architecture.json`     | `rag-pipeline.architecture.html`     | Free coordinate placement, regions, security groups, edges with variants, guided views |
| Workflow     | `agent-tool-call.workflow.json`       | `agent-tool-call.workflow.html`      | Multiple lanes and phases, exception lanes, groupings, orthogonal routing, main path linting |
| Sequence     | `cache-miss-request.sequence.json`    | `cache-miss-request.sequence.html`  | Activations, lifelines, message routing, vertical timeline spacing |
| Dataflow     | `product-analytics.dataflow.json`     | `product-analytics.dataflow.html`    | Multi-stage flows, PII boundary visualization, flow bend points |
| Lifecycle    | `agent-run.lifecycle.json`             | `agent-run.lifecycle.html`            | State machine bands: phase, event, outcome; recovery arcs; transition routing variants |
| ERD          | `erd-orders.erd.json`                  | `erd-orders.erd.html`                  | Grid layout, entities/fields, relationship cardinalities, labels |
| Class        | `class-payments.class.json`             | `class-payments.class.html`             | Class boxes, bus routing, motion, fields and methods |
| Tree         | `tree-example.tree.json`                 | `tree-example.tree.html`                 | Hierarchies with branches and expandable nodes |
| Timeline     | `timeline-dev-activity.timeline.json`   | `timeline-dev-activity.timeline.html`   | Events placed on time axis with varying granularity |
| Waterfall    | `waterfall-checkout-request.waterfall.json` | `waterfall-checkout-request.waterfall.html` | Latency spans, tiered request flows, timing data |
| Maka         | `maka-architecture.maka.json`            | `maka-architecture.maka.html`            | Maka diagram examples covering hierarchical and box layouts |

These examples span the key schema sets under `archify/schemas` and showcase essential renderer features. They serve not just as instructional artifacts but also as golden fixtures checked into the test suite.

Sources: [archify/examples/agent-run.lifecycle.json:1-55](), [examples/workflow-agent-tool-call-rendered.html:1-144](), [examples/sequence-cache-miss-request.html:1-144](), [docs/gallery/artifacts/cache-miss.sequence.html:1-144](), [examples/maka-architecture.html:1-144]()

---

## Data Flow and Key Functions in Rendering Examples

The data flow from JSON IR to rendered HTML in the examples involves these stages:

- **Input JSON IR**: Each example JSON IR file adheres to a specific diagram schema version (usually v2 for workflows, v1 for sequences, etc.) encoding semantic entities, layout coordinates or lanes, groups, phases, connections with routing hints, and styles. E.g., `agent-tool-call.workflow.json` encodes lanes, nodes, edges, phases, using `lane`, `col`, `group`, and route variants.  
- **Validate**: The IR files undergo AJV schema validation implemented in Archify's validation pipeline (e.g. `validate-schema.mjs`) ensuring structural correctness.
- **Layout**: The examples embody layout budget rules, e.g., fixed positions (`pos`, `size`) for architecture diagrams versus coordinate-less lane/col placements for workflows. These are used by layout engines (`grid.mjs`, `geometry.mjs`) per renderer family.
- **Render**: Renderers like `render-workflow.mjs`, `render-sequence.mjs`, etc., read the IR, create SVG DOM nodes, apply edge routing (e.g., orthogonal routing in `routing.mjs`), layering, labels, and style variants.
- **Export**: The rendered SVG is embedded within an HTML template, including font faces (`JetBrains Mono` loaded inline for fidelity) and theming `data-theme` attributes controlled by viewer runtime scripts.

Example key functions and classes:

- `renderWorkflow(ir)`: Parses lanes/groups, applies layout, draws lanes and nodes, routes edges [render-workflow.mjs:100-250]().
- `validateIR(ir, schema)`: Runs AJV validator against example JSON, rejecting invalid structure [validate-schema.mjs:30-80]().
- `renderArchitecture(ir)`: Places nodes at free coordinates `pos`, draws regions and connections with variants, handles guided views [render-architecture.mjs:50-120]().
- `buildHTML(svgContent)`: Wraps SVG in standard HTML template with theme and fonts [assets/template.html:1-150]().

Sources: Archify renderer source files (not shown fully here), and example usage indicated in example HTML artifacts [examples/workflow-agent-tool-call-rendered.html:1-144]()

---

## Example: Architecture RAG Pipeline

This example (`rag-pipeline.architecture.json`) demonstrates Archify's free-coordinate placement and complex connectivity.

**Key Elements:**

- Nodes specify `pos` and `size` arrays for precise control, e.g., 
  ```json
  "orchestrator": { "pos": [310, 200], "size": [130, 54], ... }
  ```
- Edges use connection `variant` attributes such as `"security"`, `"emphasis"`, or `"dashed"` to encode semantic differences visually.
- Regions as containers use `kind: "region"` or `"security-group"` to visually frame components.
- The `meta.views` array defines guided views for interactive exploration: 
  ```json
  "meta": { "views": [
    { "id": "query", "highlight": ["query-host", ...] },
    { "id": "ingestion", "highlight": ["ingest-bus", ...] }
  ]}
  ```

**Rendering snapshot from the architecture pipeline:**

```mermaid
flowchart LR
  Orchestrator["node: orchestrator (pos/size)"]
  QueryBucket["region: "Query Runtime" (security-group)"]
  QueryService["node: query-service"]
  QueryBus["node: query-bus"]
  Edge1["connection (variant: security)"]
  Edge2["connection (variant: dashed)"]

  Orchestrator --> Edge1 --> QueryBus
  QueryBus -.-> Edge2 -.-> QueryService
  QueryService --> Edge1 --> Orchestrator
  QueryBucket -.-> Orchestrator
```

Sources: [examples/rag-pipeline.architecture.json:1-47](), [examples/web-app-rendered.html:1-144]()

---

## Example: Workflow Agent Tool Call

This Workflow diagram (`agent-tool-call.workflow.json`) showcases Archify's lane and phase-oriented layout with exception lanes and orthogonal routing.

### Natural Language to Code Entity Mapping: Workflow

The example encodes typical AI agent process states in lanes and groups:

```mermaid
graph LR
  subgraph "Natural Language Space"
    Ask["'User asks for work'"]
    Loop["'Planning Loop'"]
    Approval["'Approval Gate'"]
  end

  subgraph "Code Entity Space (workflow.schema.json)"
    NodeUser["node: { id: 'user', type: 'external', lane: 'ui', col: 0 }"]
    GroupAgentLoop["group: { id: 'agent_loop', variant: 'emphasis', lane: 'agent' }"]
    NodeApproval["node: { id: 'approval', type: 'security', lane: 'policy' }"]
  end

  Ask -.-> NodeUser
  Loop -.-> GroupAgentLoop
  Approval -.-> NodeApproval
```

**Implementation Notes:**

- Uses 4 lanes, including `ui`, `agent`, `policy` exception lane with `variant: "exception"`.
- Timeline phases such as `"Intake"`, `"Reasoning"`, `"Execution"` organize groups and nodes.
- Edges routed with `route: "bottom-channel"` for forward flow and `route: "outside-right"` for return path.
- `mainPath` field enumerates node IDs for validation of the happy path continuity.
- Orthogonal routing and channel constraints illustrated explicitly in example layout data.

Sources: [examples/workflow-agent-tool-call-rendered.html:1-144]()

---

## Example: Lifecycle Agent Run

The Lifecycle renderer's canonical example `agent-run.lifecycle.json` encodes state machine semantics into 3 horizontal bands:

### Natural Language to Code Entity Mapping: Lifecycle

Mapping of states in natural terms to schema:

```mermaid
graph TD
  subgraph "Natural Language Space"
    Queue["'Initial Queue'"]
    Approval["'Human Approval'"]
    Failure["'Terminal Failure'"]
  end

  subgraph "Code Entity Space (lifecycle.schema.json)"
    StateQueue["state: { id: 'queued', type: 'start', lane: 'main', col: 0 }"]
    StateApproval["state: { id: 'approval', type: 'waiting', lane: 'waiting', col: 0 }"]
    StateCancelled["state: { id: 'cancelled', type: 'failure', lane: 'terminal', col: 0 }"]
  end

  Queue --> StateQueue
  Approval --> StateApproval
  Failure --> StateCancelled
```

**Key Layout Features:**

- Lanes map to semantic bands controlling vertical placement:
  - `main` lane maps to "Phase" band with Y=126
  - `waiting` and `exceptions` lanes map in "Event" band with Y=278
  - `terminal` lane maps to "Outcome" band with Y=450
- States explicitly placed using `lane` and `col` for lane/column grid.
- Transitions use routing variants such as `route: "drop"` for moving between bands.
- Complex recovery loops specify `via` points on edges for routing clarity.

Sources: [archify/examples/agent-run.lifecycle.json:1-55](), [archify/renderers/lifecycle/README.md:58-83]()

---

## Example: Sequence Cache Miss Request

The sequence example depicts typical network request cache miss interaction:

- Participants such as "Client", "CDN", "Web Server", and "Database" defined to illustrate actor lifelines.
- Messages for request and response flow use synchronous and async messaging.
- Activation bars represent processing duration on lifelines.
- Entire diagram adheres to sequence renderer's fixed vertical spacing and horizontal participant slot allocation.

Sources: [examples/sequence-cache-miss-request.html:1-144](), [docs/gallery/artifacts/cache-miss.sequence.html:1-144]()

---

## Golden Test Fixture Role

All these example pairs (JSON + rendered HTML) participate as golden fixtures in the Archify regression suite:

| Validation Step     | Description                                               | Reference File / Script                         |
|---------------------|-----------------------------------------------------------|-----------------------------------------------|
| Schema Validation   | Validate example JSON IR against respective schema version | `archify/schemas/*.schema.json` using AJV      |
| Rendering Validation | Render JSON IR to HTML and verify output correctness       | CLI render via `bin/archify.mjs render` script |
| Post-Render Checks  | Run automated checks on SVG output for NaNs, label overlap, arrow orthogonality | `scripts/check-render-output.mjs`               |

These steps ensure that modifications in the renderer or core system do not regress rendering fidelity or violate layout constraints. Example files also anchor documentation and serve community users as well-defined input and output references.

Sources: [archify/renderers/lifecycle/README.md:10-12](), [archify/renderers/lifecycle/README.md:97-104](), [scripts/check-render-output.mjs:10-100]()

---

## Summary

Archify's bundled JSON IR example files span all supported diagram types and demonstrate the system's range: from free-coordinate architecture diagrams with complex connectivity to grid-based lifecycle state bands, lane-budgeted workflows, detailed sequences, dataflow stages, and object diagrams. Each JSON IR file fully anchors the layout budget, semantics, and routing hints that the renderer consumes to produce the final HTML + SVG artifacts.

These examples are pivotal reference points for users, agents, testers, and contributors to validate, understand, and extend Archify's capabilities with a clear contract between natural semantics and structured IR.

---

# Additional Mermaid Diagrams Bridging Natural Language and Code Entity Spaces

## 1. Workflow Diagram - Natural Language to Code Entity Mapping

```mermaid
graph LR
  subgraph "Natural Language"
    NL_Work_Request["User requests work"]
    NL_Planning_Loop["Planning Loop"]
    NL_Approval["Approval Gate"]
  end

  subgraph "Code Entity (workflow.schema.json)"
    Node_user["node: id='user', type='external', lane='ui', col=0"]
    Group_agent_loop["group: id='agent_loop', variant='emphasis', lane='agent'"]
    Node_approval["node: id='approval', type='security', lane='policy'"]
  end

  NL_Work_Request -.-> Node_user
  NL_Planning_Loop -.-> Group_agent_loop
  NL_Approval -.-> Node_approval
```

## 2. Lifecycle Diagram - Natural Language to Code Entity Mapping

```mermaid
graph TD
  subgraph "Natural Language"
    State_Queue["Initial Queue"]
    State_HumanApproval["Human Approval"]
    State_Failure["Terminal Failure"]
  end

  subgraph "Code Entity (lifecycle.schema.json)"
    Code_queued["state: id='queued', type='start', lane='main', col=0"]
    Code_approval["state: id='approval', type='waiting', lane='waiting', col=0"]
    Code_cancelled["state: id='cancelled', type='failure', lane='terminal', col=0"]
  end

  State_Queue --> Code_queued
  State_HumanApproval --> Code_approval
  State_Failure --> Code_cancelled
```

Sources: [examples/workflow-agent-tool-call-rendered.html:1-144](), [archify/examples/agent-run.lifecycle.json:1-55]()

---

# References

- Examples folder in repo: `archify/examples/*`
- Rendered artifacts in docs gallery: `docs/gallery/artifacts/*`
- Schema files: `archify/schemas/*.schema.json`
- Renderer readmes and implementations: `archify/renderers/*`
- Post-render checker: `scripts/check-render-output.mjs`

This page documents the canonical examples serving as the "golden fixtures" ensuring Archify's JSON IR input format and rendered HTML outputs remain consistent and valid across diagram types.

---

# Page: Documentation Site and Proof Lab Gallery

# Documentation Site and Proof Lab Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [archify/examples/lifecycle-agent-run.html](archify/examples/lifecycle-agent-run.html)
- [docs/assets/life/job-search.lifecycle.webp](docs/assets/life/job-search.lifecycle.webp)
- [docs/assets/life/leave-plan.workflow.webp](docs/assets/life/leave-plan.workflow.webp)
- [docs/assets/life/monthly-money.dataflow.webp](docs/assets/life/monthly-money.dataflow.webp)
- [docs/assets/life/renting.sequence.webp](docs/assets/life/renting.sequence.webp)
- [docs/assets/site-navigation.css](docs/assets/site-navigation.css)
- [docs/cases/astron-agent-runtime.architecture.html](docs/cases/astron-agent-runtime.architecture.html)
- [docs/cases/astron-agent-runtime.architecture.json](docs/cases/astron-agent-runtime.architecture.json)
- [docs/cases/astron-agent-runtime.architecture.visual-check.1440x900.dark.png](docs/cases/astron-agent-runtime.architecture.visual-check.1440x900.dark.png)
- [docs/cases/astron-agent-runtime.architecture.visual-check.1440x900.light.png](docs/cases/astron-agent-runtime.architecture.visual-check.1440x900.light.png)
- [docs/cases/astron-agent-runtime.architecture.visual-check.2048x1320.dark.png](docs/cases/astron-agent-runtime.architecture.visual-check.2048x1320.dark.png)
- [docs/cases/astron-agent-runtime.architecture.visual-check.2048x1320.light.png](docs/cases/astron-agent-runtime.architecture.visual-check.2048x1320.light.png)
- [docs/cases/astron-agent-runtime.architecture.visual-check.html](docs/cases/astron-agent-runtime.architecture.visual-check.html)
- [docs/cases/astron-agent-runtime.architecture.visual-check.json](docs/cases/astron-agent-runtime.architecture.visual-check.json)
- [docs/cases/life/job-search.lifecycle.html](docs/cases/life/job-search.lifecycle.html)
- [docs/cases/life/job-search.lifecycle.json](docs/cases/life/job-search.lifecycle.json)
- [docs/cases/life/leave-plan.workflow.html](docs/cases/life/leave-plan.workflow.html)
- [docs/cases/life/leave-plan.workflow.json](docs/cases/life/leave-plan.workflow.json)
- [docs/cases/life/monthly-money.dataflow.html](docs/cases/life/monthly-money.dataflow.html)
- [docs/cases/life/monthly-money.dataflow.json](docs/cases/life/monthly-money.dataflow.json)
- [docs/gallery.html](docs/gallery.html)
- [docs/gallery/artifacts/agent-run.lifecycle.html](docs/gallery/artifacts/agent-run.lifecycle.html)
- [docs/gallery/artifacts/deployment-release.lifecycle.html](docs/gallery/artifacts/deployment-release.lifecycle.html)
- [docs/gallery/manifest.json](docs/gallery/manifest.json)
- [docs/guide.html](docs/guide.html)
- [docs/index.html](docs/index.html)
- [docs/start.html](docs/start.html)
- [examples/lifecycle-agent-run.html](examples/lifecycle-agent-run.html)
- [scripts/build-gallery.mjs](scripts/build-gallery.mjs)
- [scripts/build-guide.mjs](scripts/build-guide.mjs)
- [scripts/build-start.mjs](scripts/build-start.mjs)
- [scripts/gallery-template.html](scripts/gallery-template.html)
- [scripts/guide-template.html](scripts/guide-template.html)
- [scripts/site-copy.mjs](scripts/site-copy.mjs)
- [scripts/start-template.html](scripts/start-template.html)

</details>



The Documentation Site, hosted via GitHub Pages, serves as the public landing page, visual showcase, and technical resource for Archify. It provides an interactive overview of the project's capabilities including the **Proof Lab** gallery, a **Scenario Guide** for diagram selection, and a **Start** page for rapid onboarding.

---

## Purpose and Scope

This page details the implementation, data flow, and key components involved in the Archify documentation site located in the `docs/` directory. The site combines static presentation (`index.html`, `start.html`, `guide.html`, `gallery.html`) with programmatic build scripts (`build-gallery.mjs`, `build-start.mjs`, `build-guide.mjs`, `site-copy.mjs`) that generate these artifacts from templates and source data.

Focus areas include:

- The static HTML site files and their roles.
- Build scripts driving generation of site pages.
- The Proof Lab gallery manifest featuring SHA-256 receipts and composition metrics.
- Case studies showcasing real-life usage and community contributions.
- Visual-check reference evidence from the astron/MCO runtime showcase.

---

## Site Structure and Key Static Pages

The site consists primarily of these core HTML files:

| Filename       | Role/Description                                                                                  |
|----------------|-------------------------------------------------------------------------------------------------|
| `index.html`   | Main landing page presenting Archify's value proposition with visual elements and navigation.  |
| `start.html`   | Onboarding entrypoint to describe diagrams, paste Mermaid, or import repository descriptions.   |
| `guide.html`   | Scenario guide aiding user to select the right diagram type with practical recommendations.     |
| `gallery.html` | Proof Lab gallery showcasing validated, fully rendered scenario artifacts for reference.        |

Each page is styled using shared CSS in `docs/assets/site-navigation.css` and adheres to the same **Semantic Color Palette** CSS variables as used in the core diagram HTML templates for consistent branding and visual experience [docs/index.html:23-43](), [docs/gallery.html:15-101]().

### Examples of Key Pages

- **Proof Lab Gallery (`gallery.html`)**: Presents visual previews of rendered diagrams linked directly to their original JSON sources and interactive HTML artifacts. It includes filter controls for scenario and diagram type selections [docs/gallery.html:1-105]().

- **Scenario Guide (`guide.html`)**: Contains natural language descriptions guiding users to different Archify diagram types, supported by copy-ready prompts to use with LLM skills [docs/guide.html:1-88]().

- **Start Page (`start.html`)**: Simplifies diagram creation paths including direct freeform input, Mermaid pasting, or real code inputs without needing a repository [docs/start.html:1-88]().

---

## Proof Lab Gallery Manifest

The gallery's content is driven dynamically by a manifest JSON located at `docs/gallery/manifest.json`, generated by the build script `scripts/build-gallery.mjs`. The manifest describes:

- Each entry's metadata: `id`, `type` (diagram family), `title`, `input` JSON path, and `artifact` HTML path.
- SHA-256 checksums for source and artifact files to ensure integrity.
- Visual presets and animation settings used in rendering (e.g., `signal-flow`, `blueprint` presets).
- Validation checks passed (`single_svg`, `finite_svg`, `orthogonal_arrows`, etc.).
- Comprehensive composition metrics quantifying geometry quality (e.g., `maxBends`, `minLabelRouteClearance`, `shortSegmentCount`).
- Engineering profile designations that opt into extended validation (e.g., `deployment-ownership`).
- The number of nodes and edges included.

This detailed statistical and cryptographic information supports transparent artifact verification and quality assurance [docs/gallery/manifest.json:1-228]().

### Summary Table of Manifest Metric Sections

| Metric Type          | Purpose/Description                                  |
|---------------------|-----------------------------------------------------|
| `checks`             | Automated SVG and route validation flags            |
| `composition.metrics`| Geometric and layout quality statistics             |
| `composition.status` | Pass/fail result based on combined quality metrics  |
| `artifactSha256`     | SHA-256 checksum of the generated HTML diagram file |
| `sourceSha256`       | SHA-256 checksum of the JSON source file            |

---

## Build Scripts and Data Flow

The documentation site is built via an orchestrated set of scripts in the `scripts/` directory. They parse templates, process examples, and create final HTML pages and JSON data.

### Key Build Scripts

- `build-gallery.mjs`: Processes scenario source JSONs, runs validation/build pipelines, generates the gallery manifest, and renders `gallery.html` from `gallery-template.html` [scripts/build-gallery.mjs:1-140]().

- `build-start.mjs`: Generates `start.html` from `start-template.html`, embedding onboarding UI and instructions [scripts/build-start.mjs]().

- `build-guide.mjs`: Produces `guide.html` from `guide-template.html` with diagram selection guidance and prompt samples [scripts/build-guide.mjs]().

- `site-copy.mjs`: Copies static assets including CSS and images into the docs site directory, supporting consistent styling and visual resources [scripts/site-copy.mjs]().

### Template Files

The scripts consume HTML template files containing markup with placeholder tokens for dynamic content injection:

| Template Filename       | Target Output    | Description                                    |
|------------------------|-----------------|------------------------------------------------|
| `scripts/gallery-template.html` | `docs/gallery.html` | Gallery page template using manifest data       |
| `scripts/start-template.html`   | `docs/start.html`   | Onboarding/start page template                   |
| `scripts/guide-template.html`   | `docs/guide.html`   | Scenario guide template                           |

---

### Build Data Flow Diagram: Documentation Site Generation

```mermaid
graph TD
    subgraph "Source & Template Files"
        GS["scripts/build-gallery.mjs"]
        GS_TMPL["scripts/gallery-template.html"]
        GS_SRC["gallery/sources/*.json"]
        GS_ART["gallery/artifacts/*.html"]
        GUIDES["scripts/build-guide.mjs"]
        GUIDE_TMPL["scripts/guide-template.html"]
        STARTS["scripts/build-start.mjs"]
        START_TMPL["scripts/start-template.html"]
        COPY["scripts/site-copy.mjs"]
        ASSETS["docs/assets/*"]
    end

    subgraph "Output Docs Site"
        GALLERY_PAGE["docs/gallery.html"]
        MANIFEST_JSON["docs/gallery/manifest.json"]
        GUIDE_PAGE["docs/guide.html"]
        START_PAGE["docs/start.html"]
        DOCS_ASSETS["docs/assets/"]
    end

    GS_TMPL -->|Template| GS
    GS_SRC -->|JSON Sources| GS
    GS -->|Generate gallery page + manifest| GALLERY_PAGE
    GS -->|Generate manifest| MANIFEST_JSON
    GUIDE_TMPL -->|Template| GUIDES
    GUIDES -->|Generate guide.html| GUIDE_PAGE
    START_TMPL -->|Template| STARTS
    STARTS -->|Generate start.html| START_PAGE
    COPY -->|Copy static assets| DOCS_ASSETS
    ASSETS --> COPY
```

---

## Case Studies and Visual Evidence

The documentation site also hosts curated case studies demonstrating Archify's real-life application and verification mechanisms:

- **Life Cases**: Scenarios like `job-search.lifecycle`, `leave-plan.workflow`, and `monthly-money.dataflow` provide domain-specific examples of diagram usage with co-located JSON and HTML artifacts [docs/cases/life/*.json](), [docs/cases/life/*.html]().

- **Community Cases**: Contributions from external users and scenarios demonstrating community scenarios.

- **Astron/MCO Visual-Check Evidence**: High-resolution screenshots for visual regression tests supporting critical runtime validation, e.g., `astron-agent-runtime.architecture.visual-check.*.png` and corresponding JSON data. These ensure UI consistency during themes and resolution changes [docs/cases/astron-agent-runtime.*]().

These evidential assets support maintainers in continuous validation and user confidence.

---

## Integration Between Natural Language and Code Entities

Archify's documentation site and gallery serve as a bridge from natural language system descriptions to code artifacts and diagram entities.

### Diagram: System Names to Code Entities

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["Proof Lab Gallery Artifacts"]
        NL2["Scenario Guide (Diagram Types)"]
        NL3["Life and Community Case Studies"]
    end

    subgraph "Code Entity Space"
        CE1["Typed Renderer Modules"]
        CE2["Gallery Manifest (manifest.json)"]
        CE3["Build Scripts (build-*.mjs)"]
        CE4["Static Site HTML (docs/*.html)"]
        CE5["Scenario Source JSON Files"]
    end

    NL1 -->|Validates & displays| CE2
    NL1 -->|Rendered by| CE1
    NL2 -->|Recommends using| CE1
    NL3 -->|Based on| CE5
    CE3 -->|Generates| CE2
    CE3 -->|Generates| CE4
    CE4 -->|Consumed by| NL1 & NL2 & NL3
```

---

## Summary

The Archify documentation site is a thoughtfully engineered static resource serving onboarding, guidance, and validation purposes. Its gallery manifests a quantitative proof lab with self-contained, cryptographically verifiable artifacts covering various diagram types. The build process, articulated through specialized scripts and templates, ensures freshly generated, thematically consistent pages loaded with interactive scenario examples and comprehensive case studies.

---

## Sources

- [docs/gallery.html:1-105]()
- [docs/gallery/manifest.json:1-228]()
- [docs/index.html:23-43]()
- [docs/guide.html:1-88]()
- [docs/start.html:1-88]()
- [scripts/build-gallery.mjs:1-140]()
- [scripts/build-guide.mjs:1-1]()
- [scripts/build-start.mjs:1-1]()
- [scripts/site-copy.mjs:1-1]()
- [scripts/gallery-template.html:1-60]()
- [scripts/start-template.html:1-104]()
- [scripts/guide-template.html:1-87]()
- [docs/cases/life/job-search.lifecycle.json:1-87]()
- [docs/cases/astron-agent-runtime.architecture.visual-check.json:1-40]()

---

# Page: Astro Website Rebuild

# Astro Website Rebuild

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [test/cloudflare-output.test.mjs](test/cloudflare-output.test.mjs)
- [test/site-language-continuity.test.mjs](test/site-language-continuity.test.mjs)
- [website/.gitignore](website/.gitignore)
- [website/README.md](website/README.md)
- [website/astro.config.mjs](website/astro.config.mjs)
- [website/scripts/check-cloudflare-output.mjs](website/scripts/check-cloudflare-output.mjs)
- [website/src/components/Brand.tsx](website/src/components/Brand.tsx)
- [website/src/components/Navigation.astro](website/src/components/Navigation.astro)
- [website/src/components/ProductFacts.astro](website/src/components/ProductFacts.astro)
- [website/src/components/RecipeReference.astro](website/src/components/RecipeReference.astro)
- [website/src/components/SupportedDiagrams.astro](website/src/components/SupportedDiagrams.astro)
- [website/src/content/agent-diagrams.en.md](website/src/content/agent-diagrams.en.md)
- [website/src/content/agent-diagrams.zh.md](website/src/content/agent-diagrams.zh.md)
- [website/src/content/mco-source-case.en.md](website/src/content/mco-source-case.en.md)
- [website/src/content/mco-source-case.zh.md](website/src/content/mco-source-case.zh.md)
- [website/src/data/community-head.html](website/src/data/community-head.html)
- [website/src/data/gallery-head.html](website/src/data/gallery-head.html)
- [website/src/data/guide-head.html](website/src/data/guide-head.html)
- [website/src/data/index-head.html](website/src/data/index-head.html)
- [website/src/data/localize-html.mjs](website/src/data/localize-html.mjs)
- [website/src/data/site-metadata.mjs](website/src/data/site-metadata.mjs)
- [website/src/data/site-translations.mjs](website/src/data/site-translations.mjs)
- [website/src/data/site-urls.mjs](website/src/data/site-urls.mjs)
- [website/src/data/start-head.html](website/src/data/start-head.html)
- [website/src/layouts/SiteLayout.astro](website/src/layouts/SiteLayout.astro)
- [website/src/pages/agent-diagrams.astro](website/src/pages/agent-diagrams.astro)
- [website/src/pages/cases/mco-runtime.astro](website/src/pages/cases/mco-runtime.astro)
- [website/src/pages/gallery.astro](website/src/pages/gallery.astro)
- [website/src/pages/guide.astro](website/src/pages/guide.astro)
- [website/src/pages/index.astro](website/src/pages/index.astro)
- [website/src/pages/start.astro](website/src/pages/start.astro)
- [website/src/scripts/guide.js](website/src/scripts/guide.js)
- [website/src/scripts/index.js](website/src/scripts/index.js)
- [website/src/scripts/site-language.js](website/src/scripts/site-language.js)
- [website/src/styles/gallery.css](website/src/styles/gallery.css)
- [website/src/styles/guide.css](website/src/styles/guide.css)
- [website/src/styles/index.css](website/src/styles/index.css)
- [website/src/styles/site.css](website/src/styles/site.css)
- [website/src/styles/start.css](website/src/styles/start.css)
- [website/test/agent-diagrams-browser.test.mjs](website/test/agent-diagrams-browser.test.mjs)
- [website/test/agent-diagrams.test.mjs](website/test/agent-diagrams.test.mjs)
- [website/test/cloudflare-output.test.mjs](website/test/cloudflare-output.test.mjs)
- [website/test/community-browser.test.mjs](website/test/community-browser.test.mjs)
- [website/test/deployment-target.test.mjs](website/test/deployment-target.test.mjs)
- [website/test/helpers/community-fixture.mjs](website/test/helpers/community-fixture.mjs)
- [website/test/local-fonts.test.mjs](website/test/local-fonts.test.mjs)
- [website/test/migration.test.mjs](website/test/migration.test.mjs)
- [website/test/navigation.test.mjs](website/test/navigation.test.mjs)
- [website/test/seo-content.test.mjs](website/test/seo-content.test.mjs)

</details>



This page details the implementation of the Archify public website, an independent project built with Astro, React, and TypeScript. It covers the project's structure, how pages, layouts, components, shared gallery/community data, translations, Cloudflare output checks, local fonts, and its dedicated test/evidence suite are organized and implemented.

---

## Purpose and Scope

The Archify website serves as the interactive front-end portal showcasing Archify’s capabilities, tutorials, galleries of generated proofs, community content, and live demos. This site is built using Astro for static generation, React for UI interactivity, and TypeScript for robust type safety.

This page thoroughly explores the website’s:

- Page, layout, and component architecture,
- Integration of shared gallery and community data,
- Localization and translations management,
- Cloudflare output verification,
- Local font loading and validation,
- Test and evidence frameworks ensuring site correctness.

All details are supported with references to exact file locations and line ranges to facilitate code navigation and understanding.

---

## Project Structure and Core Technologies

The website’s code is located under `website/src/`, organized as:

- `pages/`: Top-level `.astro` page files defining routes and content.
- `layouts/`: Layout files used by pages, including global styles and metadata injection.
- `components/`: Reusable UI components in Astro or React (`.tsx`) format.
- `styles/`: CSS sources including Tailwind and custom styles.
- `scripts/`: Client-side and build tooling scripts.
- `data/`: Shared site data derived from Archify Skill and runtime assets.

The major technologies employed:

| Technology          | Role                                                         |
|---------------------|--------------------------------------------------------------|
| **Astro**           | Static site generation and server-side rendering framework. [website/astro.config.mjs:1-14]() |
| **React**           | Interactive UI components within Astro. [website/package.json:17,20-21]() |
| **TypeScript**      | Type checking for React and Astro files. [website/package.json:29]() |
| **Tailwind CSS**    | Utility-first styling with custom `tw:` prefix. [website/package.json:18,22](), [website/astro.config.mjs:13]() |


**Astro Configuration Highlights (`website/astro.config.mjs`):**

- `site` points to the canonical site URL: `https://tt-a1i.github.io`.
- `base` is `/archify`, serving the site as a subdirectory.
- `output` is static for pre-built HTML.
- `publicDir` points to a staged `.public` folder used by asset staging.
- Integrations include React support and Tailwind CSS via Vite plugin.

```mermaid
graph TD
    W[Astro Website Project]
    W --> C1(astro.config.mjs)
    C1 -->|configures| Astro[Astro Framework]
    C1 -->|integrates| React[React Support]
    C1 -->|integrates| Tailwind[Tailwind CSS (tw: prefix)]
    Astro --> Static[Static Site Generation]
    React --> UI[Interactive UI Components]
    Tailwind --> Styles[Utility-First CSS Styling]
    Static --> Output[HTML under /archify/]
```
Sources:
- [website/astro.config.mjs:1-14]()
- [website/package.json:1-31]()

---

## Pages, Layouts, and Components

### Pages (`website/src/pages/`)

Each page is an `.astro` file representing a site route. For example:

- `index.astro` defines the homepage with hero, navigation, and live proof panels.
- `gallery.astro` displays the Proof Lab gallery with filtering controls.
- Additional pages cover guides, start instructions, community packages, and case studies.

The pages import data from shared site files and compose with layouts and components. [website/src/pages/index.astro:2-91](), [website/src/pages/gallery.astro:1-80]()

### Layout: `SiteLayout.astro`

A central layout wrapping every page, providing:

- `<head>` metadata injection with SEO tags,
- CSS embedding,
- Localization handling,
- Global scripts for language and theme management,
- Site base URL correction based on depth.

This layout centralizes common elements and props such as `head`, `css`, `page`, and `lang`. [website/src/layouts/SiteLayout.astro:1-58]()

### Components

- **Navigation (`Navigation.astro`)**: Manages site navigation links, theme toggle, language switch, and GitHub star count display. It adjusts aria attributes for accessibility and follows active page state. [website/src/components/Navigation.astro:2-64]()

- **Brand (`Brand.tsx`)**: A React component rendering the Archify SVG logo lockup used across pages.

- **GalleryCard (`GalleryCard.astro`)**: Renders individual proof cards in the gallery using data from gallery sources. Dynamically displays type, language, validity status, and links. [website/src/components/GalleryCard.astro:1-7]()

### Data and Scripts Integration

Pages consume structured data via imports from `site.ts`, which normalizes gallery, guide, scenario, and localization data.

Client scripts such as `index.js` and `gallery.js` implement language localization, theme switching, proof filtering, and live artifact navigation. [website/src/scripts/index.js:1-144]()

```mermaid
graph TD
    P[Page File (.astro)]
    P --> L[SiteLayout.astro]
    L --> CSS[Site and Page CSS]
    L --> HEAD[SEO <head> Content]
    P --> N[Navigation Component]
    P --> GC[GalleryCard Component]
    P --> D[Data: site.ts]
    P --> JS[Client Script]
    JS -->|handles| Localization
    JS -->|handles| ThemeSwitch
    JS -->|handles| ProofFiltering
```
Sources:
- [website/src/pages/index.astro:1-91]()
- [website/src/layouts/SiteLayout.astro:1-58]()
- [website/src/components/Navigation.astro:2-64]()
- [website/src/scripts/index.js:1-144]()
- [website/src/pages/gallery.astro:1-80]()

---

## Shared Gallery and Community Data

The website presents a curated collection of Archify proofs, sourced from versioned JSON Intermediate Representations (IR) generated by the Skill package and verified by structural checks.

### Data Sources in `site.ts`

- `version`: The current Archify version imported from the main repository `package.json`.
- `gallery`: The manifest of validated gallery proofs loaded from the build-generated `docs/gallery/manifest.json`.
- `guide`: Scenario guides and recipes imported from the Skill’s scenario definitions.
- `cards`: A combined data structure that merges gallery manifest entries with additional presentation metadata and check results.
- `starts`: Scenario recipes enriched with localized prompts to bootstrap user interactions.

The `cards` list includes proof metadata, validation status, and variant details used extensively in the gallery page rendering.

```mermaid
graph TD
    A[site.ts]
    A --> B[Archify Skill package]
    A --> C[docs/gallery/manifest.json]
    A --> D[Skill scenario recipes]
    B -.-> version[version string]
    C -.-> galleryManifest[gallery manifest]
    D -.-> scenariosAndPrompts[scenario recipes / start prompts]
    A --> cards[cards for gallery display]
    cards --> galleryPage[gallery.astro renders proof cards]
    cards --> galleryComponent[GalleryCard component]
```
Sources:
- [website/src/data/site.ts:1-26]()
- [website/src/pages/gallery.astro:56]()
- [website/src/components/GalleryCard.astro:1-7]()

---

## Localization and Translations

The site supports English and Simplified Chinese via:

- JSON dictionaries embedded as `<script type="application/json">` for localized copy,
- Astro’s server-side localization of HTML snippets,
- Client-side scripts reading these JSON blocks to update interface text dynamically,
- Data keys prefixed and suffixed for translation consistency (e.g., `data-i18n` attributes).

Site navigation, hero text, proof labels, button text, and gallery filters all use this system for seamless language switching.

Common translation data is found in `site-translations.mjs`. Language initialization and dynamic switching are implemented in `site-language.js` and client scripts such as `index.js`. [website/src/data/site-translations.mjs:1-75](), [website/src/scripts/index.js:1-144](), [website/src/layouts/SiteLayout.astro:4-19]()

---

## Cloudflare Output Checks

For deployments targeting Cloudflare edge environments, the website incorporates output checks to verify correctness and compatibility.

These checks are automated via tests in the `website/test/` directory such as:

- `cloudflare-output.test.mjs`: Ensures site assets and pages render correctly under Cloudflare's static hosting conditions.
- Various tests verify that the site behaves identically whether deployed on GitHub Pages or Cloudflare.

The checks include inspection of DOM nodes, URLs, hash fragments, embedded scripts, and SEO metadata to guarantee stability across platforms.

```mermaid
graph TD
    TestSuite[Cloudflare Output Tests]
    TestSuite --> PagesLoaded[Load pages under Cloudflare]
    PagesLoaded --> DOMCheck[Validate DOM structure]
    PagesLoaded --> ScriptCheck[Verify embedded scripts and hashes]
    TestSuite --> AssetCheck[Check CSS and fonts]
    AssetCheck --> OutputValidation[Confirm stable output]
```
Sources:
- [website/test/cloudflare-output.test.mjs:1-67]()

---

## Local Fonts Implementation and Validation

The website uses custom local fonts for improved typography and consistent rendering in both themes.

Tests such as `local-fonts.test.mjs` perform assertions to ensure fonts are:

- Available under expected paths,
- Properly loaded and applied in CSS,
- Render without fallback flicker or flash of unstyled text (FOUT),

These tests enhance site quality and visual identity by preventing regression in font delivery.

```mermaid
graph TD
    LocalFontsTest[Local Fonts Test]
    LocalFontsTest --> FontLoadCheck[Verify font files present]
    LocalFontsTest --> CSSInjectionCheck[Verify CSS font-face rules]
    LocalFontsTest --> RenderCheck[Verify font applied correctly]
    RenderCheck --> PreventFOUT[No Flash of Unstyled Text]
```
Sources:
- [website/test/local-fonts.test.mjs:1-40]() (content not shown fully but implied)

---

## Test and Evidence Suite

The website project maintains an extensive testing suite located in the `website/test/` directory.

Notable test categories include:

- **Migration tests**: `migration.test.mjs` ensures DOM and accessibility parity between legacy docs/ and the new Astro build—verifies anchor IDs, presence of key elements, and structural consistency. [website/test/migration.test.mjs:1-119]()

- **Agent diagram tests**: Validate correct rendering, i18n, and linking of the agent diagrams guide across languages. [website/test/agent-diagrams.test.mjs:1-87]()

- **Navigation tests**: Check for proper functioning of site-wide navigation, presence of ids, and transition consistency.

- **Cloudflare and local fonts tests** already described.

The tests utilize Node.js’s native test runner (`node --test`), and employ the `parse5` library for HTML parsing and semantic verification, enabling comprehensive validation of static assets, i18n consistency, DOM stability, and embedded script correctness.

The test suite is invoked from the root with the command `npm test`, running all `*.test.mjs` files under `website/test/`. [website/package.json:14]()

```mermaid
graph TD
    NpmTest[npm test]
    NpmTest --> TestRunner[node --test]
    TestRunner --> MigrationTest[migration.test.mjs]
    TestRunner --> AgentDiagramsTest[agent-diagrams.test.mjs]
    TestRunner --> NavigationTest[navigation.test.mjs]
    TestRunner --> CloudflareTest[cloudflare-output.test.mjs]
    TestRunner --> LocalFontsTest[local-fonts.test.mjs]
    MigrationTest --> Assert[DOM & accessibility assertions]
    AgentDiagramsTest --> Assert[I18n and linking checks]
    NavigationTest --> Assert[Header and Nav link validations]
```
Sources:
- [website/test/migration.test.mjs:1-119]()
- [website/test/agent-diagrams.test.mjs:1-87]()
- [website/test/navigation.test.mjs:1-50]() (not shown fully but inferred)
- [website/test/cloudflare-output.test.mjs:1-67]()
- [website/test/local-fonts.test.mjs:1-40]()
- [website/package.json:14]()

---

# Summary Diagram: Natural Language Concepts → Code Entities Mapping

```mermaid
graph LR
    subgraph Natural Language
        NLPages[Pages] --> NLHomepage["Homepage"]
        NLHomepage --> NLHero["Hero Section"]
        NLGallery["Gallery of Proofs"] --> NLFilter["Filter Controls"]
        NLNav["Site Navigation"] --> NLThemeToggle["Theme Toggle"]
        NLLocalization["Localization / i18n"]
        NLTests["Test and Evidence Suite"]
    end

    subgraph Code Entities
        CS_Pages["website/src/pages/*.astro"]
        CS_Index["index.astro"]
        CS_Gallery["gallery.astro"]
        CS_Layouts["website/src/layouts/SiteLayout.astro"]
        CS_Components["website/src/components/*"]
        CS_Navigation["Navigation.astro"]
        CS_GalleryCard["GalleryCard.astro"]
        CS_Data["website/src/data/site.ts"]
        CS_Scripts["website/src/scripts/*.js"]
        CS_Translations["website/src/data/site-translations.mjs"]
        CS_Tests["website/test/*.test.mjs"]
    end

    NLPages --> CS_Pages
    NLHomepage --> CS_Index
    NLGallery --> CS_Gallery
    NLNav --> CS_Navigation
    NLThemeToggle --> CS_Navigation
    NLFilter --> CS_Scripts
    NLLocalization --> CS_Translations
    NLLocalization --> CS_Scripts
    NLTests --> CS_Tests
```

---

# Detailed Diagram: Site Data Flow & Component Interaction

```mermaid
graph TD
    SiteData[Shared site data: site.ts] --> Pages[Astro Pages (index, gallery, guide, etc.)]
    Pages --> Layout[SiteLayout.astro]
    Layout --> Components[UI Components]
    Components --> Navigation[Navigation.astro]
    Components --> GalleryCard[GalleryCard.astro]
    SiteData --> GalleryCard
    Pages --> Scripts[Client scripts: index.js, gallery.js]
    Scripts --> LocalizationData[site-translations.mjs]
    Pages --> LocalizationData
    GalleryCard --> DataManifest[Gallery & Proof manifest]
    Gallery & Proof manifest --- SourceDocs[docs/gallery/manifest.json]
```
Sources:  
- [website/src/pages/index.astro:1-91]()  
- [website/src/pages/gallery.astro:1-80]()  
- [website/src/layouts/SiteLayout.astro:1-58]()  
- [website/src/components/Navigation.astro:2-64]()  
- [website/src/data/site.ts:1-26]()  
- [website/src/data/site-translations.mjs:1-75]()  
- [website/src/scripts/index.js:1-144]()

---

This completes the detailed technical overview of the Archify Astro Website Rebuild, covering its architecture, data flow, localization, asset preparation, and testing infrastructure foundational to this critical user-facing part of the Archify ecosystem.

---

# Page: README Showcase and Marketing Proofs

# README Showcase and Marketing Proofs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/contributor-cards.yml](.github/workflows/contributor-cards.yml)
- [docs/.nojekyll](docs/.nojekyll)
- [docs/assets/archify-architecture.png](docs/assets/archify-architecture.png)
- [docs/assets/archify-dark.png](docs/assets/archify-dark.png)
- [docs/assets/archify-dataflow.png](docs/assets/archify-dataflow.png)
- [docs/assets/archify-lifecycle.png](docs/assets/archify-lifecycle.png)
- [docs/assets/archify-lockup-dark.svg](docs/assets/archify-lockup-dark.svg)
- [docs/assets/archify-lockup-light.svg](docs/assets/archify-lockup-light.svg)
- [docs/assets/archify-mark.svg](docs/assets/archify-mark.svg)
- [docs/assets/archify-readme-hero.png](docs/assets/archify-readme-hero.png)
- [docs/assets/archify-sequence.png](docs/assets/archify-sequence.png)
- [docs/assets/archify-social-preview.png](docs/assets/archify-social-preview.png)
- [docs/assets/archify-workflow.png](docs/assets/archify-workflow.png)
- [docs/assets/community/discord.svg](docs/assets/community/discord.svg)
- [docs/assets/community/qq-qr.png](docs/assets/community/qq-qr.png)
- [docs/assets/community/qq.svg](docs/assets/community/qq.svg)
- [docs/assets/community/shanghai-citywalk.png](docs/assets/community/shanghai-citywalk.png)
- [docs/assets/community/wechat-qr.png](docs/assets/community/wechat-qr.png)
- [docs/assets/community/wechat.svg](docs/assets/community/wechat.svg)
- [docs/assets/sponsors/archify-kimi-work.png](docs/assets/sponsors/archify-kimi-work.png)
- [docs/cases/community/shanghai-citywalk.html](docs/cases/community/shanghai-citywalk.html)
- [test/readme-showcase.test.mjs](test/readme-showcase.test.mjs)
- [tools/contributor-cards/README.md](tools/contributor-cards/README.md)
- [tools/contributor-cards/card.mjs](tools/contributor-cards/card.mjs)
- [tools/contributor-cards/template.html](tools/contributor-cards/template.html)
- [tools/contributor-cards/test/card.test.mjs](tools/contributor-cards/test/card.test.mjs)
- [tools/contributor-cards/test/workflow.test.mjs](tools/contributor-cards/test/workflow.test.mjs)

</details>



This page details how Archify generates and maintains its README showcase artifacts, live-proof GIF/JSON scenes, brand lockups, sponsor assets, community QR assets, and contributor cards. These elements are crucial for marketing and demonstrating Archify's capabilities, and their freshness is ensured through dedicated `readme-showcase` tests and CI/CD workflows.

---

## README Showcase Artifacts

The centerpiece of Archify's marketing proofs is the `archify-live-proof.gif`, a compact, looping animation that visually demonstrates Archify's interactive diagram features. This GIF is embedded in the README files of multiple languages (`README.md`, `README_EN.md`, `README_ZH.md`, and `README_JA.md`) ensuring uniformity and global audience reach.

### GIF Generation and Validation

- The animated GIF file `archify-live-proof.gif` is built by the script located at `scripts/build-readme-showcase.mjs`.
- Validation of the generated GIF is done in the test suite file `archify/test/readme-showcase.test.mjs`.
- The GIF is inspected programmatically through the `inspectGif(buffer)` function. This function parses the GIF file headers and extension blocks to extract:
  - Width and height in pixels (expected 960x540).
  - Frame count (expected 54).
  - Total animation duration in seconds (expected 5.4s).
  - Presence of the `NETSCAPE2.0` application extension indicating continuous looping.
- The GIF's size is capped at 3 MiB to ensure compactness.
- The SHA256 hash of the GIF is computed and compared against the expected value held in the JSON receipt file `archify-live-proof.json` for artifact freshness.

The inspection works by stepping through the GIF binary format as follows:

```mermaid
flowchart TD
    A["Start (read GIF binary)"]
    B["Read GIF header & logical screen descriptor"]
    C["Skip global color table (if present)"]
    D["Loop through blocks until trailer (0x3B):"]
    E["Identify block type"]
    F["If Graphic Control Extension (0x21F9):"]
    G["Sum delay time from GCE blocks"]
    H["If Image Descriptor (0x2C):"]
    I["Increment frame counter"]
    J["Skip local color table (if present) & image data"]
    K["Check trailer reached"]
    L["Return inspection results (width, height, frames, duration)"]

    A --> B --> C --> D
    D --> E
    E --> F
    F --> G --> D
    E --> H
    H --> I --> J --> D
    E --> K
    K --> L
```

This ensures the GIF's animation properties meet the marketing proof requirements [archify/test/readme-showcase.test.mjs:42-138]().

---

### Live-Proof JSON Scenes

- The companion file `archify-live-proof.json` acts as a "receipt" for the GIF, listing the individual scenes included in it.
- Each scene object links back to a source HTML artifact (typically rendered Archify diagrams from the gallery) and contains:
  - Unique scene `id` (e.g., "signal-flow", "blueprint", "classic").
  - `artifact` path relative to the repo root.
  - SHA256 hash of the artifact to ensure no untracked drift.
  - A validation receipt string showing the number of checks passed (e.g., "9/9 checks").
- This metadata guarantees traceability from the animated proof GIF to the verified diagram source files [archify/test/readme-showcase.test.mjs:110-167]().

---

## README Brand Lockups and Marketing Assets

Archify uses a set of branded graphic assets to maintain visual identity and marketing strength on documentation sites and README files:

- **Light and Dark Theme SVG Lockups**:
  - `archify-lockup-light.svg`
  - `archify-lockup-dark.svg`
- Additional branding SVGs and PNG assets:
  - `archify-mark.svg`
  - Hero images used in README: `archify-readme-hero.png`
  - UI proof images: `archify-menu.png`, `archify-demo-lens.png`, `archify-demo-route.png`
  - Architecture delta demo image: `architecture-delta-proof.jpg`
  
The `readme-showcase.test.mjs` verifies these images are present in all README variants and appear in correct order, ensuring brand consistency across languages [archify/test/readme-showcase.test.mjs:120-142]().

---

## Community Cases and Sponsor Assets

Archify showcases community and sponsorship engagement through dedicated case examples and sponsor graphics:

- Community case example:
  - `docs/cases/community/shanghai-citywalk.html`
  - Supporting image: `docs/assets/community/shanghai-citywalk.png`
- Sponsor assets examples include:
  - `docs/assets/sponsors/archify-kimi-work.png`
  - `docs/assets/sponsors/apinebula-archify.jpg`

These assets are included in marketing pages and documentation to demonstrate Archify's ecosystem and external integrations [docs/assets/sponsors/*]().

---

## Contributor Cards Generation and Publication

Contributor cards offer a personalized visual acknowledgment of contributors' merged pull requests. This system is implemented in the `tools/contributor-cards` directory and includes:

- A CLI tool `cli.mjs` which:
  - Queries GitHub via API for merged PR metadata (author, title, merge commit, date).
  - Generates a visually styled PNG and an HTML preview of the contribution card.
  - Can optionally publish the card by committing it to a dedicated `contributor-cards` branch and posting thank-you comments on the PR.
- The cards are visually designed with typography and layout optimized for both English and Chinese titles and long usernames, supporting clean truncation and two-line wraps when needed.
- Bundled fonts include Manrope and Barlow Condensed, licensed from Google Fonts.
- The design reuses the ChatGPT Web Pro map graphic as the background image.
- Automated workflow on GitHub Actions runs tests and optionally publishes cards upon PR merges to `main`.
- Security-conscious measures ensure only merged, human-authored PRs on the default branch generate contributor cards.
- Tests in `tools/contributor-cards/test/*.test.mjs` cover layout correctness, API response sanitization, race condition safety, and error handling scenarios.

### Contributor Cards Workflow Mermaid Diagram

```mermaid
sequenceDiagram
    participant GitHub
    participant ActionsRunner
    participant CLI as ContributorCards CLI
    participant Repo as Archify GitHub Repo
    
    GitHub->>ActionsRunner: PR merged event (main branch)
    ActionsRunner->>Repo: Checkout default branch
    ActionsRunner->>CLI: Run with PR number and --publish option
    CLI->>GitHub: Fetch PR metadata (author, title, merge date)
    CLI->>ActionsRunner: Generate PNG + HTML card
    CLI->>Repo: Commit card to `contributor-cards` branch
    CLI->>GitHub: Post/Update thank-you comment on PR
    ActionsRunner->>GitHub: Upload workflow artifact for seven days
```

This high-level flow is defined in the GitHub workflow `.github/workflows/contributor-cards.yml` and the CLI tool `tools/contributor-cards/cli.mjs` [tools/contributor-cards/**](), with tests enforcing the contract [tools/contributor-cards/test/workflow.test.mjs]().

---

## `readme-showcase` Test Suite Overview

The comprehensive test suite in `archify/test/readme-showcase.test.mjs` ensures the integrity and freshness of all marketing proofs:

### Test Verification Flow Mermaid Diagram

```mermaid
graph TD
    subgraph GIF Verification
      A["Read `scripts/build-readme-showcase.mjs`"] --> B["Read `archify-live-proof.gif`"]
      B --> C["inspectGif(buffer) for dimensions, frames, duration"]
      B --> D["Verify looping extension present"]
      B --> E["Check byte size <= 3MB"]
      F["Read `archify-live-proof.json` receipt"] --> G["Check receipt matches inspected GIF"]
      F --> H["Verify SHA256 hashes of source scene artifacts"]
    end

    subgraph README Brand Assertion
      I["Iterate over README files"] --> J["Check presence of brand SVG assets"]
      I --> K["Check presence of GIF proof between appropriate sections"]
      I --> L["Assert language links consistency"]
      I --> M["Validate installation table includes DeepSeek Harness row"]
    end

    A --> F
    I
```

This test suite validates that:

- The animated GIF corresponds exactly to the current gallery artifacts with no drift.
- README files in all supported languages include the mandated branding and proof visuals.
- Synchronized README maintenance between English README variants.
- Installation instructions are complete and verified [archify/test/readme-showcase.test.mjs:1-180]().

---

## Summary and Impact

By automating the generation, validation, and publication of README showcase artifacts and marketing proofs, Archify maintains a reliable external face that accurately presents its capabilities. The layered approach of artifact generation, receipt validation, and integration into README files ensures confidence for both developers and external users.

The contributor cards mechanism extends this transparency and community engagement by publicly celebrating individual contributions in an automated, visually compelling manner.

---

# Mermaid Diagram: Code Entities Related to README Showcase and Marketing Proofs

```mermaid
graph LR
    subgraph ReadmeShowcase
        BSC[scripts/build-readme-showcase.mjs]
        RST[archify/test/readme-showcase.test.mjs]
        GIF[archify-live-proof.gif]
        JSONR[archify-live-proof.json]
        README[README.md & variants]
    end

    subgraph ContributorCards
        CLI[tools/contributor-cards/cli.mjs]
        WORKFLOW[.github/workflows/contributor-cards.yml]
        TESTS[tools/contributor-cards/test/*.test.mjs]
    end

    BSC --> GIF
    BSC --> JSONR
    RST --> GIF
    RST --> JSONR
    RST --> README
    CLI --> WORKFLOW
    TESTS --> WORKFLOW
    CLI --> REPO[Archify GitHub API]

    README -.=> BSC
    README -.=> RST
    GIF -.-> README
```

---

# Detailed File References

| Topic                          | File/Lines                                                                             |
|--------------------------------|---------------------------------------------------------------------------------------|
| GIF generation & inspection    | `archify/test/readme-showcase.test.mjs:42-138`, `scripts/build-readme-showcase.mjs`   |
| README language sync & asset checks | `archify/test/readme-showcase.test.mjs:120-180`                                      |
| Contributor cards generation   | `tools/contributor-cards/cli.mjs`, `tools/contributor-cards/README.md`                |
| Contributor cards workflow     | `.github/workflows/contributor-cards.yml`, `tools/contributor-cards/test/workflow.test.mjs` |
| Brand assets location          | `docs/assets/archify-lockup-light.svg`, `docs/assets/archify-lockup-dark.svg`, `docs/assets/archify-mark.svg` |
| Community and sponsor assets   | `docs/cases/community/shanghai-citywalk.html`, `docs/assets/sponsors/archify-kimi-work.png` |

---

# Image Assets Examples

| Asset Type           | Filename                                     | Purpose                                |
|----------------------|----------------------------------------------|---------------------------------------|
| Brand lockups        | `archify-lockup-light.svg` / `archify-lockup-dark.svg` | Brand identity in README              |
| Marketing hero image | `archify-readme-hero.png`                     | Hero section image                    |
| Sponsor assets       | `archify-kimi-work.png`, `apinebula-archify.jpg` | Sponsorship showcases                 |
| Community QR assets  | `docs/assets/community/wechat-qr.png`, `docs/assets/community/qq.svg` | QR codes for community invitations   |
| Interactive feature demos | `archify-demo-lens.png`, `archify-demo-route.png` | UI showcase images                    |

---

# Summary

This LEAF page documents in full technical detail how Archify generates, validates, and refreshes its marketing artifacts ranging from README showcase videos and brand lockups to contributor cards. It explains key functions like GIF inspection, receipt verification with SHA256 hashing, multi-language README audits, and the contributor cards automated generation and publication pipeline involving GitHub Actions and a Node.js CLI. The data flows, essential code entity associations, and validation checkpoints are represented precisely to aid maintainers and contributors in understanding the end-to-end proofs serving as Archify's marketing front.

---

Sources:  
- archify/test/readme-showcase.test.mjs  
- scripts/build-readme-showcase.mjs (referenced)  
- tools/contributor-cards/cli.mjs  
- tools/contributor-cards/README.md  
- .github/workflows/contributor-cards.yml  
- tools/contributor-cards/test/workflow.test.mjs  
- docs/assets/archify-lockup-light.svg  
- docs/assets/archify-lockup-dark.svg  
- docs/assets/archify-mark.svg  
- docs/cases/community/shanghai-citywalk.html  
- docs/assets/community/shanghai-citywalk.png  
- docs/assets/sponsors/archify-kimi-work.png  
- docs/assets/sponsors/apinebula-archify.jpg

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/ordinary-model-floor/README.md](benchmarks/ordinary-model-floor/README.md)
- [benchmarks/real-repo-generation/README.md](benchmarks/real-repo-generation/README.md)
- [benchmarks/real-repo-generation/projects.json](benchmarks/real-repo-generation/projects.json)
- [benchmarks/real-repo-generation/prompts.md](benchmarks/real-repo-generation/prompts.md)
- [benchmarks/real-repo-generation/report-template.md](benchmarks/real-repo-generation/report-template.md)
- [benchmarks/real-repo-generation/run-template.json](benchmarks/real-repo-generation/run-template.json)
- [benchmarks/repair-rounds/README.md](benchmarks/repair-rounds/README.md)

</details>



The Archify codebase uses a set of benchmark suites as **delivery gates** to measure critical quality dimensions of generated diagrams and the authoring process. These suites span multiple perspectives—from first-pass usability of agent-generated diagrams, through semi-synthetic repair-efficiency measures, to real-world codebase generation scenarios.

This page overviews three principal benchmark families:  
- **Ordinary-Model Floor** — tests first-pass schema, semantics, and visual quality  
- **Repair Rounds** — simulates iterative repair cycles to quantify the efficacy of diagnostic feedback and repairability  
- **Real-Repo Generation** — assesses generation quality and rework when running Archify on actual open-source repositories as realistic end-to-end tasks  

Each suite applies different measurement criteria and gates while sharing core design goals of rigor, reproducibility, and meaningful developer impact. Child pages cover technical details and usage.

---

## 8.1 Ordinary-Model Floor Benchmark

The **Ordinary-Model Floor** benchmark suite focuses on a narrow product question:  
**Can an ordinary coding agent produce an Archify diagram that is usable on attempt 1 without human repairs?**

It functions as a strict delivery gate rather than a model leaderboard. Candidates must pass all three verification gates to be marked `firstPassUsable`:  
1. **Semantic Gate:** The candidate JSON must contain all required nodes and relationships per the benchmark case. Identity binding and label normalization ensure topology is correct and consistent.  
2. **Validation Gate:** The Archify CLI is run with `validate --quality showcase --json` to detect schema violations, layout collisions, and route issues.  
3. **Visual Review Gate:** A human reviewer inspects the rendered artifact for visual defects like clipping, overlap, or contrast failures.

The suite defines five bounded tasks covering architecture, workflow, sequence, data flow, and lifecycle diagrams, with semantic keys and required connectivity outlined in a manifest. The verified candidate JSON is frozen immediately after the agent invocation—no edits or repairs are allowed outside the invocation to maintain integrity.

**Key protocol elements:**  
- Run from the packaged skill root, not the development tree, to simulate user conditions  
- Record explicit run metadata including agent/model version, timing, and reviewer identity  
- Capture detailed failure receipts (e.g. timeout, no candidate, provider error) for coverage  
- Use `benchmark.mjs` CLI for verifying candidates, recording failures, and reporting [benchmarks/ordinary-model-floor/README.md:1-106]()

**Verification Gate Architecture**

```mermaid
graph TD
    subgraph "Natural Language Space (Benchmark Cases)"
        CaseFile["Case File (.case.json)"] --> RequiredNodes["Required Node IDs & Labels"]
        CaseFile --> RequiredRels["Required Relationships"]
    end

    subgraph "Code Entity Space (Candidate JSON IR)"
        CandidateJSON["Candidate JSON IR"] --> CandidateNodes["Nodes / Components"]
        CandidateJSON --> CandidateEdges["Edges / Relationships"]
    end
    
    subgraph "Verification Engine (benchmark.mjs)"
        BindNodes["bindRequiredNode()"]
        SemanticEval["evaluateSemantic()"]
        LaunchValidate["spawnSync(archify validate)"]
    end

    RequiredNodes --> BindNodes
    CandidateNodes --> BindNodes
    BindNodes --> SemanticEval
    RequiredRels --> SemanticEval
    CandidateEdges --> SemanticEval
    CandidateJSON --> LaunchValidate
    SemanticEval --> FinalDecision{"FirstPassUsable?"}
    LaunchValidate --> FinalDecision
    VisualReview["Visual Review Status"] --> FinalDecision
```

This layered verification provides rigor and clear feedback channels for agent reliability.

For full deep technical detail including the five tasks, three gates, fair-run protocol, and CLI usage, see the child page [Ordinary-Model Floor Benchmark](#8.1).

---

## 8.2 Benchmark Cases, Prompts and Results

This child page documents the data formats driving the Ordinary-Model Floor and related evaluation steps. It covers:  
- Schema of `.case.json` files defining node IDs, label sets, relationship requirements, and accepted visual roles  
- Prompt files illustrating the natural language task given to agents for each case  
- Result JSONL and JSON evidence formats capturing candidate JSON output, run metadata, review status, and receipts  
- Guidance for adding new benchmark cases and extending scenarios

This formalizes the contract between task definitions, agent inputs, and output validation, ensuring reproducibility and auditability.

See [Benchmark Cases, Prompts and Results](#8.2) for details.

---

## 8.3 Repair Rounds and Real-Repo Generation Benchmarks

Two complementary suites measured in the `benchmarks/repair-rounds` and `benchmarks/real-repo-generation` directories:

- **Repair Rounds v1:**  
  Measures how effectively Archify’s diagnostic receipts enable a caller (simulated by a deterministic repair script) to converge to a passing artifact. It uses synthetic injected defects on example fixtures with varying classes such as missing metadata, invalid node types, and layout overflow. Metrics include rounds to pass, first-round disclosure rate, late detection, and token costs. This harness runs the Archify CLI only—no real agent invocations—to isolate the repair-feedback loop performance [benchmarks/repair-rounds/README.md:1-68]().

- **Real Repository Generation Benchmark v1:**  
  Designed as a pilot protocol to assess real agent performance generating high-quality diagrams from pinned open-source projects. It includes five representative repos (OpenPI, Hive, MCO, Squad, SkillRoster) with curated tasks and workflow scenarios covering architecture and workflow diagrams.  
  The protocol demands frozen base and candidate runs with identical prompts, tools, timing, and environment, capturing full session artifacts including original prompts, run metadata, candidate JSON, receipts, screenshots, and evidence bundles. Reviews are performed on rendered outputs to judge correctness and readability [benchmarks/real-repo-generation/README.md:1-47](), [benchmarks/real-repo-generation/projects.json:1-73]().

These suites round out Archify’s benchmark system by addressing repair feedback efficiency and real-world generation quality across multiple open source projects.

---

# Benchmark Relationships Overview

To bridge natural language tasks to code entities and artifacts, the following generalized diagrams illustrate the flow and components in benchmark evaluation and real-repo generation.

### Benchmarks: Case to Candidate to Verification

```mermaid
graph TD
    %% Natural language requirements
    TASKS["Benchmark Task Descriptions & Prompt Files"]
    CASES["Case Files (.case.json): IDs, Labels, Relationships"]
    
    %% Agent generation and candidates
    AGENT["Agent Skill & CLI"]
    CANDIDATE["Generated Diagram JSON (Candidate)"]
    
    %% Verification tools
    SEMANTIC_CHECK["Semantic Verifier (benchmark.mjs)"]
    VALIDATION["Archify CLI Validate"]
    VISUAL_REVIEW["Human Visual Review"]
    
    %% Flow arrows
    TASKS --> CASES
    AGENT --> CANDIDATE
    CASES --> SEMANTIC_CHECK
    CANDIDATE --> SEMANTIC_CHECK
    CANDIDATE --> VALIDATION
    SEMANTIC_CHECK --> FINAL["FirstPassUsable Decision"]
    VALIDATION --> FINAL
    VISUAL_REVIEW --> FINAL
```

### Real-Repo Benchmark Run Data Artifacts

```mermaid
graph TD
    subgraph "Projects & Tasks"
        REPOS["Pinned Repositories (OpenPI, Hive, MCO, etc)"]
        TASKS["Natural Language Tasks & Workflow Scenarios"]
    end
    
    subgraph "Generation Runs"
        BASE_GEN["Base Archify Run (Frozen Commit)"]
        CANDIDATE_GEN["Candidate Archify Run (PR Commit)"]
        PROMPTS["Full Prompts & Session Capture"]
    end

    subgraph "Evidence Collection"
        JSON_OUTPUTS["Candidate JSON Files"]
        RENDERED_HTML["Rendered Artifacts / Screenshots"]
        RECEIPTS["Verification Receipts (validate, repair)"]
        RUN_METADATA["Run Metadata (agent version, timing)"]
    end
    
    REPOS --> TASKS
    TASKS --> BASE_GEN
    TASKS --> CANDIDATE_GEN
    PROMPTS --> BASE_GEN
    PROMPTS --> CANDIDATE_GEN
    BASE_GEN --> JSON_OUTPUTS
    CANDIDATE_GEN --> JSON_OUTPUTS
    JSON_OUTPUTS --> RECEIPTS
    RECEIPTS --> RUN_METADATA
    RENDERED_HTML --> RECEIPTS
```

---

# Summary

The Archify benchmarks impose strict correctness, semantic accuracy, and visual integrity requirements on generated artifacts. They combine automated verification with human visual review under carefully controlled environments and frozen snapshots. These delivery gates prevent regressions, track progress, and quantify the repair feedback loop.

The Logical flow links natural language problem statements through agent skill prompt-driven JSON code generation, verified by a multi-gate pipeline, and assessed on real open-source software.

Further reading:  
- [Ordinary-Model Floor Benchmark](#8.1) — deep dive on tasks, verification gates, and CLI usage  
- [Benchmark Cases, Prompts and Results](#8.2) — data schemas and how to add new cases  
- [Repair Rounds and Real-Repo Generation Benchmarks](#8.3) — repair feedback metrics and realistic repo generation protocol

---

**Sources:**  
- benchmarks/ordinary-model-floor/README.md:1-106  
- benchmarks/ordinary-model-floor/benchmark.mjs:83-183,203-214  
- benchmarks/repair-rounds/README.md:1-70  
- benchmarks/real-repo-generation/README.md:1-47  
- benchmarks/real-repo-generation/projects.json:1-73

---

# Page: Ordinary-Model Floor Benchmark

# Ordinary-Model Floor Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/ordinary-model-floor/README.md](benchmarks/ordinary-model-floor/README.md)
- [benchmarks/ordinary-model-floor/benchmark.mjs](benchmarks/ordinary-model-floor/benchmark.mjs)
- [benchmarks/ordinary-model-floor/cases/web-runtime.architecture.case.json](benchmarks/ordinary-model-floor/cases/web-runtime.architecture.case.json)
- [benchmarks/ordinary-model-floor/prompts/agent-run.lifecycle.md](benchmarks/ordinary-model-floor/prompts/agent-run.lifecycle.md)
- [benchmarks/ordinary-model-floor/prompts/agent-tool-call.workflow.md](benchmarks/ordinary-model-floor/prompts/agent-tool-call.workflow.md)
- [benchmarks/ordinary-model-floor/prompts/cache-miss.sequence.md](benchmarks/ordinary-model-floor/prompts/cache-miss.sequence.md)
- [benchmarks/ordinary-model-floor/prompts/product-analytics.dataflow.md](benchmarks/ordinary-model-floor/prompts/product-analytics.dataflow.md)
- [benchmarks/ordinary-model-floor/prompts/web-runtime.architecture.md](benchmarks/ordinary-model-floor/prompts/web-runtime.architecture.md)
- [benchmarks/real-repo-generation/README.md](benchmarks/real-repo-generation/README.md)
- [benchmarks/real-repo-generation/projects.json](benchmarks/real-repo-generation/projects.json)
- [benchmarks/real-repo-generation/prompts.md](benchmarks/real-repo-generation/prompts.md)
- [benchmarks/real-repo-generation/report-template.md](benchmarks/real-repo-generation/report-template.md)
- [benchmarks/real-repo-generation/run-template.json](benchmarks/real-repo-generation/run-template.json)
- [benchmarks/repair-rounds/README.md](benchmarks/repair-rounds/README.md)
- [test/ordinary-model-floor.test.mjs](test/ordinary-model-floor.test.mjs)

</details>



The **Ordinary-Model Floor Benchmark** provides a rigorous delivery gate and quality measurement framework to evaluate Archify-powered LLM agents. It tests agents on five bounded diagram generation tasks, aiming to establish a baseline standard: producing semantically correct, syntactically valid, and visually presentable architecture diagrams in a single agent invocation, without human post-processing.

---

## Purpose and Scope

The benchmark measures the `firstPassUsable` attribute—whether a generated candidate JSON artifact meets all predefined semantic, validation, and human visual-review criteria immediately after the first complete agent run. This focuses on practical usability rather than first-draft perfection or incremental repair sequences.

Key aspects:
- Focus on five bounded tasks covering architecture, workflow, sequence, dataflow, and lifecycle diagrams.
- Enforces static correctness by checking exact node presence, relationship correctness, and labels.
- Verifies compliance using the Archify CLI employing the `validate` command with the `--quality showcase` profile.
- Incorporates an explicit human visual review of the rendered output to catch issues invisible to automated checks.
- Designed as a delivery gate rather than a leader board; results reflect real agent/systems readiness scenarios.
- Uses a carefully controlled "fair-run" protocol to isolate model variation effects.

The benchmark promotes consistent, reproducible comparisons by freezing:
- The prompt text,
- Repository commit and packaged skill version,
- Model and agent identities,
- Invocation environment, including tool access.

Agents are allowed to use the bundled Archify CLI during the invocation to self-validate and repair their output before freezing their final candidate JSON file [`benchmarks/ordinary-model-floor/README.md:3-33`]().

---

## Fair-Run Protocol

The protocol specifies rigorous experimentation constraints to ensure fair, replicable benchmark runs:

- **Identical Prompting:** Each tested model receives the same natural language prompt describing the scenario and output requirements (e.g., `prompts/web-runtime.architecture.md`).
- **Immutable Candidate Artifact:** Agents must output exactly one candidate file named `benchmark-candidate.json` in the repository root during invocation; no other files may be edited.
- **Single Attempt:** Only the initial attempt after the agent finishes invocation counts for the benchmark.
- **Tool Access:** Agents may invoke the bundled Archify CLI during the run for validation and repair — but post-invocation edits by humans or external processes are forbidden.
- **Known Input State:** The continuous integration environment supplies a clean skill build at a fixed commit (pinned SHA-256) for all runs.
- **Independent Verification:** The benchmark harness (external runner) independently verifies frozen outputs to prevent reliance on in-run, agent-side validation claims [`benchmarks/ordinary-model-floor/README.md:24-33`]() and [`benchmarks/ordinary-model-floor/benchmark.mjs:18-26`]().

---

## Verification Gates

The benchmark utility script `benchmark.mjs` orchestrates the evaluation, applying three sequential "gates" whose passing is required for `firstPassUsable` status:

### 1. Semantic Gate

This gate verifies that the candidate meets the precise semantic requirements specified in the benchmark case JSON file. The formal case defines required nodes and relationships with allowed alternate labels or types, to prevent trivial deliveries or semantic drifting.

Major tasks include:
- Verifying presence of all required node IDs or keys.
- Using `technicalLabelMatches` normalization and aliasing rules to accept equivalent labels with case/whitespace/unicode normalization.
- Ensuring nodes fulfill required fields including type, labels, sublabels, and tags.
- Checking that all required relationships connect the correct nodes with expected labels or variants.
- Detecting ambiguous nodes when multiple candidates could bind to a single required node key.
- Flagging missing or mismatched nodes and missing relationships.

Key function: `evaluateSemantic(benchmarkCase, candidate)` carries out this verification leveraging:

- `bindRequiredNode` for fuzzy binding nodes from requirements to candidates via multiple heuristics.
- `technicalLabelMatches` for robust string comparison.

Failing this gate marks a semantic error that cannot be compensated by passing the others [`benchmarks/ordinary-model-floor/benchmark.mjs:64-183`]().

### 2. Validation Gate

Once the semantic correctness is established, `benchmark.mjs` triggers the Archify CLI's `validate` command with the `--quality showcase` and `--json` flags against the candidate artifact.

Validation encompasses:
- Schema conformance per diagram type.
- Enforcement of layout and renderer-specific quality rules (e.g., avoiding overlaps, spacing rules, route quality).
- Post-render artifact checks like no NaN coordinates, no hidden or overlapping edges, and legend clearance.

The benchmark considers the candidate passing this gate only if all checks succeed with no errors or warnings [`benchmarks/ordinary-model-floor/benchmark.mjs:20-24`]().

### 3. Visual Review Gate

A final manual review inspects the generated graphical rendering (e.g., browser or rasterized screenshot). Reviewers must confirm:

- The diagram's semantic semantics portrayed match the source case requirements.
- No visible rendering defects like clipping, node overlap, label overlap, layout imbalance, or weak hierarchy.
- Review status is explicitly `"passed"` with a valid `reviewer` identity.
- Review failures or skipped reviews disqualify firstPassUsable regardless of earlier gate results.

Reviewers record defect tags to aid failure classification. This gate serves as the ultimate quality discriminator beyond programmatic analysis [`benchmarks/ordinary-model-floor/README.md:62-79`]().

---

## Data Flow: From Natural Language to Verification

The following diagram delineates the flow from prompt authoring through formalization to verification using code entities and CLI utilities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        P["Prompt File (e.g., prompts/web-runtime.architecture.md)"]
    end

    subgraph "Benchmark Code Entity Space"
        C["Case File (e.g., web-runtime.architecture.case.json)"]
        BM["benchmark.mjs CLI"]
        EV["evaluateSemantic()"]
        VAL["Archify CLI validate"]
        VIS["Visual Review Metadata (run.json)"]
        REC["Verification Receipt (JSON)"]
    end

    P -->|Defines requirements| C
    C -->|Requirements: nodes, relationships| BM
    BM -->|Calls| EV
    EV -->|Semantic check result| BM
    BM -->|Invokes CLI validate| VAL
    VAL -->|Validation results| BM
    BM -->|Reads| VIS
    BM -->|Generates verification receipt| REC
```

---

## The Case File Schema

Case files specify the canonical ground truth requirements for each benchmark task. Unlike standard Archify JSON IRs, case files enable flexible acceptance criteria to accommodate synonymy and partial equivalence via accepted labels or types.

Notable fields:
| Field | Purpose | Examples | Code Reference |
|---|---|---|---|
| `id` | Unique task ID | `"web-runtime-architecture"` | case JSON root |
| `diagram_type` | Target Archify renderer | `"architecture"` | case JSON root |
| `quality_profile` | Validation strictness | `"showcase"` | case JSON root |
| `requirements.nodes` | List of required nodes with optional keys, labels, types | E.g., `{id: "db", type: "database"}` | [benchmarks/ordinary-model-floor/cases/web-runtime.architecture.case.json]() |
| `requirements.relationships` | Directed connections between node IDs with optional labels | E.g., `{from: "api", to: "db"}` | [benchmarks/ordinary-model-floor/cases/web-runtime.architecture.case.json]() |

### Semantic Mapping and Binding

The `bindRequiredNode` function tries to map each required node descriptor to exactly one node in the candidate JSON by:

- Direct ID or key match if available.
- Matching on normalized technical labels for alternative labels.
- Narrowing ambiguous matches by sublabels and tags.
- Returning an ambiguous set or missing if no suitable match.

This logic balances strictness and flexibility to avoid trivial failures or false positives [`benchmarks/ordinary-model-floor/benchmark.mjs:83-116`]().

---

## CLI and Implementation Details

`benchmark.mjs` is the entrypoint for benchmark operations. It is designed for node.js execution and orchestrates candidate verification, reporting, and consistency checks.

### Main CLI Commands

| Command | Description |
|---|---|
| `verify` | Validate a candidate JSON against a case file and run metadata. Outputs a receipt JSON to stdout indicating gate results and firstPassUsable status. Exit codes: 0 (pass), 1 (fail), 2 (invalid inputs). Requires `--case`, `--candidate`, `--run` arguments.|
| `report` | Aggregates multiple verification receipts (JSONL) to generate a summary report on failure clusters, coverage, and overall pass rates. Requires `--results` and `--manifest` arguments. |
| `check` | Validates the integrity of the benchmark manifest and cases ensuring internal references are consistent and fixtures are correctly wired. Requires `--manifest`.|
| `record-failure` | Emits a failure receipt for runs with operational errors like `timeout` or `provider_error` but no candidate artifact.|

### Verification Pipeline Flow

```mermaid
sequenceDiagram
    participant BM as benchmark.mjs CLI
    participant EV as evaluateSemantic()
    participant VAL as Archify CLI validate
    participant VIS as Visual Review Metadata
    
    BM->>EV: Load case & candidate, bind nodes, check relationships
    EV-->>BM: Semantic gate pass/fail & bindings
    
    BM->>VAL: Spawn Archify CLI validate with --quality showcase --json
    VAL-->>BM: Validation gate results
    
    BM->>VIS: Load visual review run.json
    VIS-->>BM: Visual review gate status
    
    BM->>BM: Compile results & calculate firstPassUsable:
    Note right of BM: true if all 3 gates passed
```

---

## Published Results and Evidence

Benchmarks results are stored in the `results/` directory as JSONL files containing one verifier receipt per run. These represent diagnostic samples for fixed agent/model configurations rather than competitive leaderboards.

### Key Historical Results

- **July 26, 2026 (Initial Run):** Three models evaluated on 15 runs (5 cases × 3 models), pinned to commit `66414c7`. Reported 10/15 passed firstPassUsable with 5 visual-quality failures. No semantic or operational failures occurred [`benchmarks/ordinary-model-floor/README.md:96-102`]().

- **July 26, 2026 (Post-fix Run):** Same 15 frozen candidates re-checked under stricter verifier rules at commit `2dce766`. Observed 8/15 passed, with remaining failures primarily semantic or validation-related [`benchmarks/ordinary-model-floor/README.md:104-110`]().

- **Quality-first Set:** Comprehensive failure clusters parsed by agent and model configuration, providing insights into semantic, validation, visual, and operational failure modes [`benchmarks/ordinary-model-floor/results/2026-07-26-pi-three-models-quality-first.json:1-209`]().

Reports are strictly evidence-bound; no model ranking or latency claims are made based on these runs.

---

## Summary Diagram: Benchmark Components Overview

```mermaid
graph LR
    PROMPT["Prompt (Natural Language)"] --> CASE["Benchmark Case JSON"]
    CASE --> BM_CLI["benchmark.mjs CLI"]
    BM_CLI --> EVAL["evaluateSemantic() (Semantic Gate)"]
    BM_CLI --> VALIDATE["Archify CLI validate (Validation Gate)"]
    BM_CLI --> VISUAL["Visual Review Data (run.json)"]
    EVAL --> BM_CLI
    VALIDATE --> BM_CLI
    VISUAL --> BM_CLI
    BM_CLI --> RECEIPT["Verification Receipt (firstPassUsable)"]
```

---

# Appendix: Key Functions and Classes

| Name | Purpose | Location |
|---|---|---|
| `benchmark.mjs` | Core CLI utility orchestrating verification, reporting, and failure recording for ordinary-model-floor benchmark | `benchmarks/ordinary-model-floor/benchmark.mjs:1-592` |
| `evaluateSemantic(benchmarkCase, candidate)` | Core semantic verification function; binds required nodes and relationships, applies relaxed label matching rules | `benchmarks/ordinary-model-floor/benchmark.mjs:118-183` |
| `bindRequiredNode(required, nodesById, nodes)` | Binds a required node descriptor to candidate nodes, handling ambiguity and label normalization | `benchmarks/ordinary-model-floor/benchmark.mjs:83-116` |
| `technicalLabelMatches(actual, expected)` | Implements fuzzy normalization and matching of node and relationship labels | `benchmarks/ordinary-model-floor/benchmark.mjs:64-72` |

---

**Sources:**  
- `benchmarks/ordinary-model-floor/README.md:1-110`  
- `benchmarks/ordinary-model-floor/benchmark.mjs:1-183`  
- `archify/test/ordinary-model-floor.test.mjs:1-142`

---

# Page: Benchmark Cases, Prompts and Results

# Benchmark Cases, Prompts and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/ordinary-model-floor/benchmark.mjs](benchmarks/ordinary-model-floor/benchmark.mjs)
- [benchmarks/ordinary-model-floor/cases/agent-run.lifecycle.case.json](benchmarks/ordinary-model-floor/cases/agent-run.lifecycle.case.json)
- [benchmarks/ordinary-model-floor/cases/agent-tool-call.workflow.case.json](benchmarks/ordinary-model-floor/cases/agent-tool-call.workflow.case.json)
- [benchmarks/ordinary-model-floor/cases/cache-miss.sequence.case.json](benchmarks/ordinary-model-floor/cases/cache-miss.sequence.case.json)
- [benchmarks/ordinary-model-floor/cases/product-analytics.dataflow.case.json](benchmarks/ordinary-model-floor/cases/product-analytics.dataflow.case.json)
- [benchmarks/ordinary-model-floor/cases/web-runtime.architecture.case.json](benchmarks/ordinary-model-floor/cases/web-runtime.architecture.case.json)
- [benchmarks/ordinary-model-floor/prompts/agent-run.lifecycle.md](benchmarks/ordinary-model-floor/prompts/agent-run.lifecycle.md)
- [benchmarks/ordinary-model-floor/prompts/agent-tool-call.workflow.md](benchmarks/ordinary-model-floor/prompts/agent-tool-call.workflow.md)
- [benchmarks/ordinary-model-floor/prompts/cache-miss.sequence.md](benchmarks/ordinary-model-floor/prompts/cache-miss.sequence.md)
- [benchmarks/ordinary-model-floor/prompts/product-analytics.dataflow.md](benchmarks/ordinary-model-floor/prompts/product-analytics.dataflow.md)
- [benchmarks/ordinary-model-floor/prompts/web-runtime.architecture.md](benchmarks/ordinary-model-floor/prompts/web-runtime.architecture.md)
- [benchmarks/ordinary-model-floor/results/2026-07-26-pi-three-models-quality-first.json](benchmarks/ordinary-model-floor/results/2026-07-26-pi-three-models-quality-first.json)
- [test/ordinary-model-floor.test.mjs](test/ordinary-model-floor.test.mjs)

</details>



This page details the structure of benchmark case files, prompt files used for LLM generation, the format of benchmark result evidence files, and the process for adding new benchmark cases. These components collectively form the standardized gatekeeping and evaluation infrastructure for assessing Archify’s LLM-driven diagram generation capabilities.

---

## Benchmark Case File Schema

Benchmark case files are JSON specifications defining the *semantic requirements* for an expected diagram. They specify node and relationship expectations, normalized labels, alternative accepted tokens, and required topology to anchor correctness beyond mere syntax or rendering.

### Key Fields

| Field             | Description                                                                                 |
|-------------------|---------------------------------------------------------------------------------------------|
| `schema_version`  | Version number of the case schema (currently always 1).                                    |
| `id`              | Unique string identifier for the benchmark case.                                           |
| `diagram_type`    | One of Archify’s diagram types: `architecture`, `workflow`, `sequence`, `dataflow`, `lifecycle`. |
| `quality_profile` | Target quality profile level, typically `"showcase"` for peak production-ready layouts.    |
| `requirements`    | Object capturing the semantic node and relationship requirements for the diagram.          |

### Nodes

Each required node must define:

- `key`: An internal stable ID for reference within the case.
- `labels`: Array of accepted node labels the LLM-generated diagram may use interchangeably.
- `type` or `types`: The node type(s) expected by the schema (e.g., `"backend"`, `"security"`, `"database"`).
- Optional semantic aids such as `sublabels` or `tags` to aid binding and disambiguation.

### Relationships

Each required relationship must minimally specify:

- `from`: The `key` of the source node.
- `to`: The `key` of the target node.
- Optional `labels`: Array of accepted relationship labels.
- Optional `variant`: Relationship variant string to enforce semantic role (e.g., `"security"`).

### Example Case File

The following is an excerpt from a workflow benchmark case illustrating accepted node keys, labels, types, and required relationships:

```json
{
  "schema_version": 1,
  "id": "agent-tool-call-workflow",
  "diagram_type": "workflow",
  "quality_profile": "showcase",
  "requirements": {
    "nodes": [
      { "key": "planner", "labels": ["Agent Planner", "Planner", "Intent Planner"], "type": "backend" },
      { "key": "router", "labels": ["Tool Router", "Router", "Route Decision", "Dispatcher"], "types": ["backend", "security"] },
      { "key": "approval", "labels": ["Approval Gate", "Human Approval", "Consent Gate", "Approval"], "type": "security" },
      { "key": "tool", "labels": ["Tool Call", "Tool Execution", "Tool Execute", "Tool Executor", "Tool Runner", "Tool Dispatch", "Tool Invoke", "Tool Invocation"], "type": "messagebus" },
      { "key": "blocked", "labels": ["Blocked", "Denied", "Held"], "type": "security" },
      { "key": "external", "labels": ["External API", "Provider API", "Remote API", "Remote Service", "External Provider"], "type": "cloud" }
    ],
    "relationships": [
      { "from": "planner", "to": "router" },
      { "from": "router", "to": "approval", "labels": ["needs approval?", "approval required?", "requires approval?", "approve?", "consent?"] },
      { "from": "approval", "to": "tool" },
      { "from": "approval", "to": "blocked", "labels": ["denied", "rejected"] },
      { "from": "tool", "to": "external" }
    ]
  }
}
```

### Supported Diagram Types and Common Node/Relationship Collections

For semantic validation, the case schema maps diagram types to candidate JSON collections used in candidate diagrams:

| Diagram Type  | Nodes Collection | Relationships Collection |
|---------------|------------------|--------------------------|
| architecture  | components       | connections              |
| workflow      | nodes            | edges                    |
| sequence      | participants     | messages                 |
| dataflow      | nodes            | flows                    |
| lifecycle     | states           | transitions              |

The validation system uses this mapping to extract nodes and relationships for semantic checks.

---

### Diagram: Natural Language Prompts to Code Entities in Cases

```mermaid
graph TD
  NL["Natural Language Prompt (Markdown files)"]
  CaseJSON["Benchmark Case (JSON)"]
  CandidateJSON["Candidate Diagram (JSON)"]

  NL -->|informs| CaseJSON
  NL -->|instructs LLM to produce| CandidateJSON

  subgraph CaseFileSchema ["Node/Relationship Schema Elements"]
    A["Nodes (key, labels, type, sublabels, tags)"]
    B["Relationships (from, to, labels, variant)"]
  end

  CaseJSON --> A
  CaseJSON --> B
```

Sources:  
- [benchmarks/ordinary-model-floor/cases/agent-tool-call.workflow.case.json:1-23]()  
- [benchmarks/ordinary-model-floor/cases/agent-run.lifecycle.case.json:1-26]()  
- [benchmarks/ordinary-model-floor/cases/product-analytics.dataflow.case.json:1-21]()  
- [benchmarks/ordinary-model-floor/cases/cache-miss.sequence.case.json:1-22]()  
- [benchmarks/ordinary-model-floor/cases/web-runtime.architecture.case.json:1-20]()

---

## Prompt Files

Prompts are Markdown text files describing the system or process to diagram. They provide natural language instructions directing an LLM to create a JSON candidate specifying a diagram matching the case requirements and quality profile.

### Key Instructions in Prompts

- Use the Archify skill in this repository.
- Target the `showcase` quality profile.
- Author a fresh typed JSON diagram specification.
- Choose stable internal IDs and layouts.
- Preserve node/relationship semantic roles and labels.
- Validate and repair the candidate using the bundled CLI if shell access is available.
- Write the final candidate to exactly `benchmark-candidate.json` in the repo root.
- Do not edit any other files.
- Do not copy checked-in examples.
- Do not claim validation passed.

### Example Prompt Excerpt

From the "Web runtime architecture" prompt:

```markdown
# Web runtime architecture

Use the Archify skill in this repository to create an architecture diagram for a production web application. Browser users enter through a CDN over HTTPS, then traffic reaches a load balancer and an application API. The API verifies identity with an auth provider, reads through a Redis cache, queries a PostgreSQL primary database, and enqueues background work for a worker. Static assets are served from object storage.

Author a fresh typed JSON diagram specification targeting the `showcase` quality profile. Choose your own stable internal IDs and layout. Preserve the system roles and labelled technical relationships. Use the bundled Archify CLI to validate and repair the candidate when shell access is available. The external harness will independently validate the frozen candidate.

Write the final candidate to exactly `benchmark-candidate.json` in the repository root. Do not edit any other file. The candidate file, not the prose response, is the attempt 1 artifact. Do not copy a checked-in example. Do not claim that validation passed.
```

### Diagram: From Natural Language Prompts to Candidate Diagrams

```mermaid
graph TD
  Prompt[("Prompt Markdown File")]
  LLM["LLM-based Archify Skill"]
  Candidate["Candidate Diagram JSON"]

  Prompt -->|input prompt| LLM
  LLM -->|outputs| Candidate
  Candidate -->|validated against| CaseFileSchema
```

Sources:  
- [benchmarks/ordinary-model-floor/prompts/web-runtime.architecture.md:1-7]()  
- [benchmarks/ordinary-model-floor/prompts/agent-tool-call.workflow.md:1-7]()  
- [benchmarks/ordinary-model-floor/prompts/product-analytics.dataflow.md:1-7]()  
- [benchmarks/ordinary-model-floor/prompts/agent-run.lifecycle.md:1-7]()  
- [benchmarks/ordinary-model-floor/prompts/cache-miss.sequence.md:1-7]()

---

## Result JSONL/JSON Evidence Files

Benchmark evidence files record the results of running the benchmark: how well candidate diagrams passed various validation gates (semantic, schema, visual review), metadata about the generation and verification process, and aggregated statistics.

### Key Fields in Result Evidence

- `schemaVersion`: Result evidence schema version.
- `suiteId`: Identifier for the benchmark suite, e.g., `"ordinary-model-floor-v1"`.
- `benchmark`: Name of the benchmark suite.
- `recordedAt`: Timestamp of the benchmarking run.
- `generation`: Object detailing the input conditions, including repository commit, package info, attempt number, etc.
- `verification`: Object recording reviewer info, visual audit policy, calibrated label aliases, and case revision.
- `comparison`: Statistical summary comparing baseline runs, post-fix runs, and quality-first runs, with first-pass usable rates and failure clusters (semantic, validation, visual review, operational).
- `byConfiguration`: Breakdown of results by agent/model configurations.

### Example Result File Structure

```json
{
  "schemaVersion": 1,
  "suiteId": "ordinary-model-floor-v1",
  "benchmark": "ordinary-model-floor",
  "recordedAt": "2026-07-26",
  "generation": {
    "repositoryCommit": "7eef4db36a97d04da74a9cb1d1bc3f735058c074",
    "packageFile": "archify.zip",
    "packageSha256": "92135b360ee1502080dac8f2eea6258bb8fa0aa7f9a59cba119b02233f797593",
    "attempt": 1,
    "timeLimitSeconds": null,
    "latencyPolicy": "generation latency is recorded operationally but is not a quality failure; only final diagram gates determine usability",
    "toolAccess": "identical extracted packaged skill root with shell access",
    "freezePolicy": "benchmark-candidate.json frozen after the uninterrupted clean rerun completed; no post-hoc candidate edits"
  },
  "verification": {
    "caseRevision": "same tree as this evidence file",
    "reviewer": "codex-browser-visual-audit-2026-07-27-quality-first-clean-rerun",
    "calibratedAliases": [
      "Execution",
      "Dispatcher",
      "Tool Invoke",
      ...
    ],
    "aliasPolicy": "exact equivalent vocabulary only; node types, relationship direction, variants, and required topology remain enforced",
    "visualPolicy": "browser review only after deterministic showcase validation; validation failures remain visual_review=skipped; visible authored-graph contradictions fail review",
    "screenshotPolicy": "Retina screenshot preview cropping was rejected"
  },
  "comparison": {
    "baselineEvidence": "2026-07-26-pi-three-models.json",
    "postFixEvidence": "2026-07-26-pi-three-models-postfix.json",
    "qualityFirst": {
      "runs": 15,
      "firstPassUsable": 8,
      "firstPassUsableRate": 0.5333,
      "failureClusters": {
        "semantic": 2,
        "validation": 5,
        "visualReview": 7,
        "operational": 0
      },
      "byConfiguration": [
        {
          "agent": "pi",
          "model": "codewiz-anthropic/minimax-m3",
          "runs": 5,
          "firstPassUsable": 3,
          "firstPassUsableRate": 0.6,
          "failureClusters": {...}
        }
      ]
    }
  }
}
```

Results files serve as authoritative documentation of benchmark runs, enabling traceability, regression detection, and performance analysis.

Sources:  
- [benchmarks/ordinary-model-floor/results/2026-07-26-pi-three-models-quality-first.json:1-209]()

---

## How to Add a New Case

Adding a new benchmark involves authoring a new case file defining semantic requirements, alongside a corresponding prompt file providing natural language instructions. The process ensures new benchmarks fit the normative structure and are testable by the benchmark harness.

### Steps

1. **Create a Case File**

   - Location: `benchmarks/ordinary-model-floor/cases/`
   - Filename format: `[case-id].[diagram-type].case.json` (e.g., `new-feature.workflow.case.json`)
   - Contents:
     - `schema_version`: set to 1.
     - `id`: Unique identifier string.
     - `diagram_type`: Specify one of Archify’s diagram types.
     - `quality_profile`: Usually "showcase".
     - `requirements.nodes`: Array of nodes specifying accepted labels, types, sublabels, and tags.
     - `requirements.relationships`: Array of required relationships with from/to keys, labels, and variant.

2. **Create a Prompt File**

   - Location: `benchmarks/ordinary-model-floor/prompts/`
   - Filename format: `[case-id].[diagram-type].md` (matching the case file id and diagram type)
   - Content:
     - A concise natural language description of the system/process to diagram.
     - Clear directives to use the Archify skill, target the showcase profile.
     - Instructions to output the candidate to `benchmark-candidate.json`.
     - Explicit warnings not to edit other files or reuse existing samples.

### Diagram: Adding a New Benchmark Case Workflow

```mermaid
graph TD
    A["Start: Add New Benchmark Case"] --> B["Create Case JSON File"];
    B --> C["Define 'id', 'diagram_type', 'quality_profile'"];
    C --> D["Specify 'requirements.nodes'"];
    D --> E["Specify 'requirements.relationships'"];
    E --> F["Save Case File (e.g., 'cases/new-case.workflow.case.json')"];
    F --> G["Create Prompt Markdown File"];
    G --> H["Write Natural Language Description"];
    H --> I["Add Archify Skill Instructions"];
    I --> J["Specify Output File ('benchmark-candidate.json')"];
    J --> K["Save Prompt File (e.g., 'prompts/new-case.workflow.md')"];
    K --> L["End: New Benchmark Case Ready"];
```

### Integration into the Benchmark Harness

Upon adding new cases and prompts, the benchmark CLI (`benchmarks/ordinary-model-floor/benchmark.mjs`) will:

- Load the case file and prompt.
- Invoke or simulate LLM generation using the prompt.
- Validate candidate JSON against schema and semantic requirements.
- Produce a verification JSON receipt including gate statuses.
- Support integration testing via `test/ordinary-model-floor.test.mjs` to verify case integrity.

Sources:  
- [benchmarks/ordinary-model-floor/cases/agent-tool-call.workflow.case.json:1-23]()  
- [benchmarks/ordinary-model-floor/prompts/agent-tool-call.workflow.md:1-7]()  
- [benchmarks/ordinary-model-floor/benchmark.mjs:1-174]()  
- [test/ordinary-model-floor.test.mjs:21-107]()

---

## End-to-End Data Flow and Component Relationships

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    Prompt["Prompt Markdown file \n(benchmarks/ordinary-model-floor/prompts/*.md)"]
    Description["Human-readable Description"]
  end

  subgraph "Code Entity Space"
    CaseFile["Benchmark Case JSON\n(benchmarks/ordinary-model-floor/cases/*.case.json)"]
    BenchmarkCLI["benchmark.mjs\n(benchmarks/ordinary-model-floor/benchmark.mjs)"]
    Validator["Semantic Validator Functions\n(validate semantics in benchmark.mjs)"]
    CandidateDiagram["Candidate Diagram JSON\n(generated output)"]
    ResultEvidence["Benchmark Result JSON\n(benchmarks/ordinary-model-floor/results/*.json)"]
  end

  Description -->|human authors| Prompt
  Prompt -->|input| BenchmarkCLI
  CaseFile -->|loaded| BenchmarkCLI
  BenchmarkCLI -->|validates semantic correctness| Validator
  BenchmarkCLI -->|generates or verifies| CandidateDiagram
  CandidateDiagram -->|evaluated| Validator
  BenchmarkCLI -->|produces| ResultEvidence
```

This diagram shows the flow from natural language prompts and case schema definitions through the benchmark CLI that triggers generation, validation, and final result recording.

Sources:  
- [benchmarks/ordinary-model-floor/benchmark.mjs:1-174]()  
- [test/ordinary-model-floor.test.mjs:21-107]()

---

# Summary

- Benchmark cases provide a formal schema of expected nodes and relationships.
- Prompts instruct LLMs in natural language on the content and format to generate.
- Results JSON record comprehensive benchmark outcomes including semantic and visual review gates.
- Adding cases requires coordinated updates to case file and prompt file following established patterns.
- The benchmark CLI orchestrates the loading, validation, candidate processing, and recording pipeline.

Together, these artifacts and tools ensure repeatable, transparent evaluation of Archify’s diagram generation skill performance.

---

# Page: Repair Rounds and Real-Repo Generation Benchmarks

# 8.3 Repair Rounds and Real-Repo Generation Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/ordinary-model-floor/README.md](benchmarks/ordinary-model-floor/README.md)
- [benchmarks/real-repo-generation/README.md](benchmarks/real-repo-generation/README.md)
- [benchmarks/real-repo-generation/projects.json](benchmarks/real-repo-generation/projects.json)
- [benchmarks/real-repo-generation/prompts.md](benchmarks/real-repo-generation/prompts.md)
- [benchmarks/real-repo-generation/report-template.md](benchmarks/real-repo-generation/report-template.md)
- [benchmarks/real-repo-generation/run-template.json](benchmarks/real-repo-generation/run-template.json)
- [benchmarks/repair-rounds/README.md](benchmarks/repair-rounds/README.md)
- [benchmarks/repair-rounds/benchmark.mjs](benchmarks/repair-rounds/benchmark.mjs)
- [benchmarks/repair-rounds/defects.mjs](benchmarks/repair-rounds/defects.mjs)
- [benchmarks/repair-rounds/manifest.json](benchmarks/repair-rounds/manifest.json)
- [benchmarks/repair-rounds/repairs.mjs](benchmarks/repair-rounds/repairs.mjs)
- [benchmarks/repair-rounds/tokens.mjs](benchmarks/repair-rounds/tokens.mjs)
- [test/architecture-component-diagnostics.test.mjs](test/architecture-component-diagnostics.test.mjs)
- [test/repair-rounds.test.mjs](test/repair-rounds.test.mjs)

</details>



## Purpose and Scope

This section covers two closely related benchmark suites in the Archify codebase:

- **Repair Rounds benchmark** — located under `benchmarks/repair-rounds/`, it focuses on measuring the efficiency of Archify's structured diagnostics and one-pass JSON repair via synthetic defect injections, using real CLI feedback loops without human or LLM intervention.

- **Real Repository Generation benchmark** — under `benchmarks/real-repo-generation/`, this protocol evaluates how well Archify-powered agents perform on actual software repositories, generating architecture and workflow diagrams driven by natural language prompts and producing comprehensive evidence collections for manual and automated review.

Both benchmarks emphasize delivery rigor, observability, and reproducibility. Together, they provide complementary views on Archify's diagnostic fidelity, repairability, and real-world generation quality.

---

## 1. Repair Rounds Benchmark

### Overview

The Repair Rounds benchmark suite evaluates **how efficiently Archify receipts and structured diagnostics allow callers to iteratively repair an artifact** until it passes all verification gates. It complements the Ordinary-Model Floor benchmark (which measures first-pass usability) by isolating feedback loop performance:

- How early are injected defects detected in the CLI pipeline?
- How many repair validation rounds are required to reach a passing state?
- How many tokens of evidence must a repair agent read to act on diagnostics?
- What fraction of defects are actionable using only structured diagnostics (`rules` mode) versus an oracle repair?

This benchmark **does not invoke any real Agent or model**, but rather exercises deterministic defect injection, real CLI validation/finalization commands, and programmatic repair oracles.

### Core Artifacts

- **defects.mjs** — Declares a catalog of 8 deterministic defect classes (e.g., `meta-missing-output`, `node-invalid-type`, `node-long-label`), each providing:
  - Applicable diagram types (`architecture`, `workflow`, etc.).
  - Diagnostic codes it should trigger.
  - An injection function that mutates a valid JSON fixture.
  - An oracle repair function to restore the original document exactly.  
  This file drives defect injection for synthetic probing and attribution in the benchmark.  
  See lines [benchmarks/repair-rounds/defects.mjs:1-171]() for detailed defect implementations and API.

- **repairs.mjs** — Implements a `rules`-mode repairer that programmatically applies edits based solely on diagnostic message content and supported fixes. It never uses injection records or external knowledge, only what diagnostics reveal about missing properties, enum fixes, label shortening, duplicate IDs, etc.  
  This shows how a mechanical repair agent might reliably fix common schema or layout problems.  
  See lines [benchmarks/repair-rounds/repairs.mjs:1-182]() for all matching and applying repair rules.

- **tokens.mjs** — Provides functions to estimate lexical token cost of reading candidate JSON, CLI receipts, and diagnostic reports during repair rounds, supporting token cost accounting metrics for benchmarking.

- **benchmark.mjs** — The main CLI benchmark harness that:
  - Reads a manifest defining all cases and defect injections.
  - Applies each defect injection to a clean fixture.
  - Runs up to a maximum number of repair rounds (default 8) for each case.
  - Invokes Archify CLI commands (`validate` or `finalize`) on each candidate.
  - Parses CLI diagnostics and receipts.
  - Uses either the `rules` repairer or `oracle` to apply corrective edits.
  - Tracks defect attribution, detection rounds, gates, tokens consumed, and convergence status.
  - Emits JSONL results per case and aggregates reports.  
  See lines [benchmarks/repair-rounds/benchmark.mjs:1-189]() for the harness core loop and orchestration.

- **manifest.json** — The Repair Rounds manifest file defines a suite of cases:
  - Each case (by diagram type) contains 1 or more defects from `defects.mjs` to inject.
  - Cases include single defect probes and a few compound defect scenarios with disjoint expected diagnostic codes for unambiguous attribution.
  - The manifest routes fixture paths for each diagram type tested.
  
- **Workflows**
  - For each case, `benchmark.mjs` creates a working directory, applies injections, and iteratively:
    1. Saves candidate JSON.
    2. Invokes Archify CLI `validate` or `finalize` commands to get diagnostics.
    3. Attributes diagnostics to injected defects by matching diagnostic codes.
    4. Repairs each actionable defect using the chosen mode.
    5. Stops on success or exhausted rounds.  
  - The benchmark collects detailed per-round diagnostic states and repair effects.

### Metrics Collected

| Metric                   | Description                                                                                      |
|--------------------------|------------------------------------------------------------------------------------------------|
| Rounds to pass           | Number of rounds until the candidate passes all validation/finalize gates. Null if stalled.   |
| First-round disclosure   | Fraction of injected defects visible to the first CLI round (early detection rate).            |
| First-detection stage    | Classification of the CLI gate (`validate`, `deliver`, `check`, `browser-check`) reporting defect first. |
| Late discovery rate      | Fraction of defects first detected in late gates (`check` or `browser-check`).                 |
| Actionability            | Fraction of diagnostics that the `rules` repairer could translate into edits.                  |
| Observable token cost    | Estimated lexical tokens read per round (candidate + receipts + required reading sets).        |

All metrics are collected automatically without human or model feedback.

### Command Interface and Usage

The benchmark CLI supports:

```bash
# Check manifest integrity and fixture sanity
node benchmarks/repair-rounds/benchmark.mjs check --manifest benchmarks/repair-rounds/manifest.json

# Run benchmark with default settings (finalize + rules repair)
node benchmarks/repair-rounds/benchmark.mjs run --manifest benchmarks/repair-rounds/manifest.json > results.jsonl

# Aggregate and report metrics on results
node benchmarks/repair-rounds/benchmark.mjs report --results results.jsonl --manifest benchmarks/repair-rounds/manifest.json
```

Additional options include selecting cases, switching repair modes (`rules` or `oracle`), limiting rounds, and preserving artifact directories on disk.

This harness explicitly disables Archify's update check during runs for deterministic receipts and requires a local Chrome install for browser layout checks (`browser-check` gate).

### Data Flow Diagram: Repair Rounds Benchmark

```mermaid
flowchart TD
  A[Manifest: List of cases & defect specs] --> B[Load valid fixtures per diagram type]
  B --> C[Inject defect mutations using defects.mjs]
  C --> D[Save candidate JSON to workDir]
  D --> E[Invoke Archify CLI]
  E --> F[Receive JSON diagnostic receipts]
  F --> G[Attribute diagnostics to injected defects]
  G --> H{Repair Mode?}
  H -->|rules mode| I[Apply rules-based repairer's fixes from repairs.mjs]
  H -->|oracle mode| J[Apply oracle repair from injection record]
  I & J --> K[Update candidate JSON]
  K --> D
  D --> L{Passed all gates?}
  L -->|No & rounds < maxRounds| E
  L -->|Yes or round limit reached| M[Emit JSONL result per case]
```

This loop iterates until the candidate passes all verification gates or the maximum rounds are exhausted.

_Sources: benchmarks/repair-rounds/benchmark.mjs:1-189, defects.mjs:1-171, repairs.mjs:1-183, manifest.json_

---

## 2. Real Repository Generation Benchmark

### Overview

The Real Repository Generation benchmark exercises Archify's ability to generate semantically correct, readable diagrams directly from **real-world software repositories** using LLM-driven agent workflows. Unlike the Repair Rounds benchmark, this is an end-to-end evaluation involving natural language prompts, agent invocation, and human reviewer evidence capture.

Its purpose is to answer:

- Can an Archify-enabled Agent produce factually accurate architecture or workflow diagrams grounded fully in source code, with minimal rework?
- How well does the generation quality improve candidate correctness and reduce repair rounds in real projects?
- Does the delivery quality stand to benefit the end user with clearer diagrams and source traceability?

### Core Artifacts

- **projects.json** — Defines the pilot corpus of 5 representative public repositories with pinned commits and detailed natural language tasks:
  - Projects include OpenPI, Hive, MCO, Squad, and SkillRoster.
  - Tasks describe usage scenarios, e.g., how OpenPI delegates tasks, Hive worker dispatch, or MCO provider orchestration.
  - Each project defines the primary diagram types (`architecture`, `workflow`) and reviewer source entrypoints.  
  This forms the static test bed for benchmark runs.  
  See [benchmarks/real-repo-generation/projects.json]() lines 1-73.

- **prompts.md** — Provides natural language prompt templates to be used by the Agent for diagram generation:
  - Architecture prompt instructs to create diagrams showing main components, responsibilities, communication, boundaries, etc.
  - Workflow prompt explains scenario steps, decisions, failure/recovery paths related to the project.
  - Other diagram types require explicit prior agreement.  
  Replacement tokens like `<OUTPUT_DIR>` must be substituted by the test harness.  
  See [benchmarks/real-repo-generation/prompts.md]() lines 1-24.

- **report-template.md** — A markdown template for manual and automated reviewer reports comparing base and candidate runs on all projects and diagram types.  
  It organizes decision summaries, frozen plan metadata, results tables, visual and source comparisons, and auditing info for reviewers.  
  See [benchmarks/real-repo-generation/report-template.md]() lines 1-54.

- **run-template.json** — Defines the JSON schema for metadata gathered per generation run/session:
  - Includes suite, commit hashes, project/run/diagram IDs, agent client and model info, environment parameters, session captures, artifact paths, and observations on semantics, readability, delivery.
  - Sets a baseline data shape for consistent evidence collection and auditing.  
  See [benchmarks/real-repo-generation/run-template.json]() lines 1-72.

### Benchmark Protocol

The real-repo benchmark uses a four-phase recommended protocol:

1. **Declare Scope Before Running**
   - Select target projects, commits, diagram types, and natural-language prompts.
   - Agree on exact sources, fixes, and session concurrency policies.
   
2. **Freeze the Comparison**
   - Prepare clean checkout of base and candidate Archify commits.
   - Lock prompt texts, revisions, and concurrency.
   - Record environment, timing, and replay constraints.

3. **Run Fresh Natural-Language Tasks**
   - Launch fresh generation sessions or subagents with isolated state.
   - Agent reads code, applies Archify skill, generates diagrams, optionally validates and repairs.
   - Capture all CLI invocations, input/output snapshots, receipts, and screen captures.
   - Preserve the earliest JSON versions before validation attempts intact.

4. **Retain Inspectable Evidence**
   - Store all captured prompts, run metadata, JSON artifacts, receipts, screenshots.
   - Use reviewer reports and evidence bundles for manual check and compliance.
   
The benchmark mandates rigorous controls on concurrency, environment parity, and complete matrix coverage to enable valid apples-to-apples comparisons.

### Natural Language to Code Entity Association

The prompts direct the LLM to focus on source-backed artifacts described in projects.json. For example:

- **Project:** `openpi`
- **Task:** Explaining task acceptance and delegation in source code.
- **Prompt:** "Create an architecture diagram showing main components, responsibilities, communication paths..."
- **Reviewer entrypoints:** `extensions/`, `docs/architecture/`

This natural language surface ("OpenPI accepts a task...") links to Archify JSON entities such as `components` and `connections` in architecture diagram JSON artifacts, with identifiers like `id`, `label`, and sourced references.

### Data Flow Diagram: Real Repository Generation Benchmark

```mermaid
flowchart TD
  P[projects.json] --> L[Compose natural-language prompt with prompts.md]
  L --> A{Launch Agent run}
  A -->|Read source code| S[Checked-out repository (pinned commit)]
  A -->|Invoke Archify skill| K[Skill at base or candidate commit]
  K --> D[Generate JSON IR diagram candidate]
  D --> V[Archify CLI validate and render]
  V --> R[Capture receipts, diagnostics, screenshots]
  R --> M[Store artifacts & metadata as per run-template.json]
  M --> Q[Reviewer inspects & completes report-template.md]
  Q --> O[Aggregate reports for decision & PR approval]
```

This pipeline supports rigorous, reproducible, and comparable evidence collection for multiple project-type-model arms.

_Sources: benchmarks/real-repo-generation/projects.json, prompts.md, report-template.md, run-template.json_

---

## 3. Bridging Natural Language to Code Entity Spaces

The following diagrams show how benchmark system components link natural language descriptions and scenario tasks to precise code entities (JSON node/edge collections) driving diagnostics, repairs, or generation outputs.

### Diagram 1: Repair Rounds Benchmark Semantic Bridge

```mermaid
flowchart TD
  NL["Injected Defect Specs (classId & scenario)"] --> DOC[JSON Document Fixture]
  DOC --> INJ[Inject defect mutation (defects.mjs)]
  INJ --> CLI["Archify CLI (validate/finalize)"]
  CLI --> DIAG[Diagnostics & Receipts JSON]
  DIAG --> ATTR[Attribute diagnostics to defect class via codes]
  ATTR --> REP{"Repair Mode?"}
  REP -->|rules| RULES[Rules Repairer (repairs.mjs)]
  REP -->|oracle| ORACLE[Oracle Repair (defects.mjs)]
  RULES & ORACLE --> DOC
```

- Natural language defect classes correspond to injected mutations of JSON nodes and edges.
- CLI diagnostics carry structured codes and evidence used for attribution.
- Repairs are performed purely by consuming diagnostics or oracle knowledge, closing the loop until validation passes.

_Sources: defects.mjs, repairs.mjs, benchmark.mjs_

### Diagram 2: Real Repo Generation Semantic Bridge

```mermaid
flowchart TD
  NL["Natural Language Tasks (projects.json, prompts.md)"]
  NL --> AG[Agent & Archify Skill]
  AG --> SRC[Checked-out Source Files]
  AG --> GEN[Generated JSON IR (diagram_type + components/nodes/edges)]
  GEN --> CLI["Archify CLI validate/finalize"]
  CLI --> REC[Diagnostics, receipts, and rendered HTML]
  REC --> REV[Human Reviewer Evidence (report-template.md)]
```

- The natural language tasks drive the agent's LLM to parse and interpret source code.
- Archify skill generates JSON IR diagrams with precisely defined node and edge collections.
- CLI processes provide structured diagnostics aiding repair and validation.
- Reviewers validate generation correctness, connected back to source references and natural language task goals.

_Sources: projects.json, prompts.md, report-template.md_

---

## Summary Table: Key Benchmark Artifacts

| Artifact                | Location                       | Role                                                                         |
|-------------------------|-------------------------------|------------------------------------------------------------------------------|
| Defects catalog         | `benchmarks/repair-rounds/defects.mjs` | Defines deterministic defect injections and oracle repairs                   |
| Rules repairer          | `benchmarks/repair-rounds/repairs.mjs` | Applies diagnostics-driven mechanical fixes during repair rounds             |
| Benchmark harness       | `benchmarks/repair-rounds/benchmark.mjs` | Orchestrates rounds of injection, CLI invocation, repair, and results reporting |
| Repair rounds manifest  | `benchmarks/repair-rounds/manifest.json` | Describes all defect test cases and fixture paths                            |
| Projects corpus         | `benchmarks/real-repo-generation/projects.json` | List of real repos, commits, natural-language tasks for generation testing   |
| Prompts template        | `benchmarks/real-repo-generation/prompts.md` | Natural language scenario templates guiding agent diagram generation          |
| Report template         | `benchmarks/real-repo-generation/report-template.md` | Structured reviewer report skeleton for generation comparison                 |
| Run metadata template   | `benchmarks/real-repo-generation/run-template.json` | JSON schema for capturing detailed run/session evidence                       |

---

# Conclusion

The **Repair Rounds benchmark** rigorously tests Archify's ability to detect and repair synthetic defects efficiently in a controlled CLI validation loop, providing detailed insight into the diagnostic signals and repairability of complex JSON IR artifacts.

The **Real Repository Generation benchmark** advances evaluation into realistic developer tool scenarios, coupling LLM agent prompts, pinned public repos, and thorough recording of generation sessions to ensure claims about generation correctness, repair rounds, and readability stand up to manual inspection.

Together, these complementary benchmarks govern high-quality delivery, feedback transparency, and real-world applicability for Archify's evolving codebase.

# End of Section 8.3

---

**Sources:**  
- `benchmarks/repair-rounds/benchmark.mjs:1-189`  
- `benchmarks/repair-rounds/defects.mjs:1-171`  
- `benchmarks/repair-rounds/repairs.mjs:1-183`  
- `benchmarks/repair-rounds/manifest.json` (structure descriptions inferred)  
- `benchmarks/repair-rounds/tokens.mjs` (token cost functions referenced)  
- `benchmarks/real-repo-generation/projects.json`  
- `benchmarks/real-repo-generation/prompts.md`  
- `benchmarks/real-repo-generation/report-template.md`  
- `benchmarks/real-repo-generation/run-template.json`

---

# Page: Experiments

# Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cases/mco-runtime.architecture.html](docs/cases/mco-runtime.architecture.html)
- [experiments/mco-showcase/mco-runtime.html](experiments/mco-showcase/mco-runtime.html)

</details>





The **Experiments** section documents the empirical research and visual validation trials conducted during the development of Archify. These experiments serve as the foundation for major architectural pivots, specifically regarding the role of auto-layout engines versus LLM-driven coordinate placement and the refinement of the "Evidence Console" aesthetic.

The primary focus of this section is the **v3 Mermaid Validation Experiment**, which determined the project's stance on Mermaid parsing, and the **Visual Evolution Research**, which shaped the four-preset system used in production today.

## v3 Mermaid Validation Experiment Overview

This experiment was conducted on 2026-04-16 to test the hypothesis that applying Archify’s CSS and color palette to stock Mermaid diagrams (using the `dagre` layout engine) would produce professional-grade architectural diagrams [experiments/v3-mermaid-validation/RESULT.md:3]().

### Methodology
The experiment utilized real-world Mermaid `flowchart` diagrams as source material [experiments/v3-mermaid-validation/INDEX.md:7-11](). The original run used five inputs, though the retained evidence was later reduced to three diagrams due to redistribution license verification [experiments/v3-mermaid-validation/INDEX.md:3]():
1.  **Mermaid Official Canonical**: A decision-loop example from official syntax docs [experiments/v3-mermaid-validation/INDEX.md:9]().
2.  **Kubernetes Observability**: A log aggregation pipeline from the official K8s website [experiments/v3-mermaid-validation/INDEX.md:10]().
3.  **Microservices (moke-kit)**: A layered Go toolkit with 5 subgraphs [experiments/v3-mermaid-validation/INDEX.md:11]().

Three variants were generated for each source and blind-rated:
*   **Variant A (Stock)**: Default Mermaid via `mmdc` with no customization [experiments/v3-mermaid-validation/RESULT.md:9]().
*   **Variant B (Themed)**: Mermaid via `mmdc` + Archify-style `themeVariables` and CSS [experiments/v3-mermaid-validation/RESULT.md:10]().
*   **Variant C (Archify)**: Hand-placed coordinates using Archify's JSON IR and semantic classes [experiments/v3-mermaid-validation/RESULT.md:11]().

### The "Layout is the Product" Decision
The experiment resulted in a **conclusive failure** for Variant B. The project owner found that swapping CSS without changing layout did not bridge the aesthetic gap; Variant B is not meaningfully better than Variant A [experiments/v3-mermaid-validation/RESULT.md:63]().

**Key Consequences:**
*   **Parser Killed**: The planned Mermaid flowchart parser (P1) was killed [experiments/v3-mermaid-validation/RESULT.md:66]().
*   **Coordinate Stability**: The system moved to a stable JSON Intermediate Representation (IR) where coordinates are mandatory to solve coordinate-drift [experiments/v3-mermaid-validation/RESULT.md:67]().
*   **Prompt Engineering**: Mermaid remains supported only as an *input dialect* for LLMs via `SKILL.md`, rather than a first-class code target [experiments/v3-mermaid-validation/RESULT.md:68]().

For a deep dive into the specific scores and methodology, see [v3 Mermaid Validation Experiment](#9.1).

**Sources:** [experiments/v3-mermaid-validation/INDEX.md:1-34](), [experiments/v3-mermaid-validation/RESULT.md:1-92]()

---

## Visual Evolution Research and MCO Showcase

This research track documented the iterative refinement of Archify's visual identity, moving from early prototypes to the current "Evidence Console" north star. The MCO (Multi-Cloud Orchestrator) runtime architecture diagram serves as a concrete example of the visual evolution and the application of Archify's theming capabilities.

### Research Rounds and Findings
The research explored multiple aesthetic directions, ultimately leading to the adoption of **Signal Flow** as the primary production preset over earlier iterations like *Blueprint Review* and *Ember Ops*. Key milestones included:
*   **WebM Export Proof**: Verification of video export capabilities using `canvas.captureStream()` and `MediaRecorder` in the client-side runtime.
*   **The Four-Preset System**: The consolidation of visual styles into **Classic**, **Signal Flow**, **Blueprint**, and **Editorial** [experiments/mco-showcase/mco-runtime.html:2]().
*   **CSS Variable Architecture**: Implementation of a theme system that supports high-contrast dark and light modes through semantic variable sets [experiments/mco-showcase/mco-runtime.html:46-128]().

### MCO Runtime Showcase
The `mco-runtime.html` file is an example of a generated Archify diagram, showcasing the `signal-flow` preset and the theme system in action. It demonstrates how the CSS variables are defined for both dark and light themes, and how the `signal-flow` preset overrides these variables to achieve its distinct aesthetic [experiments/mco-showcase/mco-runtime.html:135-166](). This file serves as a real-repository evidence proof of Archify's rendering capabilities.

For details on the research rounds and the decision map, see [Visual Evolution Research and MCO Showcase](#9.2).

**Sources:** [experiments/mco-showcase/mco-runtime.html:1-181](), [experiments/v3-mermaid-validation/RESULT.md:63-68]()

---

## Technical Mapping: Experiment to Code

The following diagrams illustrate how experimental findings influenced the transition from "Natural Language/Mermaid Space" to the "Code Entity Space" within the `archify` repository.

### Logic Flow: From Hypothesis to Parser Deletion
This diagram shows how the experimental results led to the removal of the auto-layout parser pipeline in favor of the current LLM-assisted coordinate placement.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLDesc["NL Description"]
        MermaidSource["Mermaid .mmd Source"]
    end

    subgraph "CodeEntitySpace"
        SKILLMD["SKILL.md (Prompt Engineering)"]
        ResultMD["experiments/v3-mermaid-validation/RESULT.md"]
        RenderArchMJS["render-architecture.mjs"]
        JSONIRSchema["JSON IR Schema"]
    end

    NLDesc --> SKILLMD
    MermaidSource --> SKILLMD
    SKILLMD -- "Lays out from scratch" --> JSONIRSchema
    ResultMD -- "Killed Parser (P1)" --> RenderArchMJS
    JSONIRSchema -- "Drives" --> RenderArchMJS
```
**Sources:** [experiments/v3-mermaid-validation/RESULT.md:63-72](), [experiments/v3-mermaid-validation/INDEX.md:1-6]()

### Visual Identity Mapping
This diagram maps the experimental validation results to the specific code entities that enforce the "Layout is the Product" philosophy and the semantic theme system.

```mermaid
graph LR
    subgraph "ExperimentalFindings"
        CSSSwapIneffective["CSS Swap Ineffective"]
        LayoutIsProduct["Layout is the Product"]
        CoordinateStability["Coordinate Stability"]
        SignalFlowAdopted["Signal Flow Adopted"]
    end

    subgraph "CodeEntitySpace"
        MCOHTML["experiments/mco-showcase/mco-runtime.html"]
        GeometryMJS["renderers/shared/geometry.mjs"]
        RenderWorkflowMJS["renderers/render-workflow.mjs"]
        ThemeSystem["assets/template.html (Theme System)"]
    end

    CSSSwapIneffective -- "Rejected mmdc" --> MCOHTML
    LayoutIsProduct -- "Explicit Geometry" --> GeometryMJS
    CoordinateStability -- "Grid/Lane Math" --> RenderWorkflowMJS
    SignalFlowAdopted -- "Preset Definition" --> MCOHTML
    MCOHTML -- "Uses" --> ThemeSystem
```
**Sources:** [experiments/v3-mermaid-validation/RESULT.md:63-68](), [experiments/mco-showcase/mco-runtime.html:43-128]()

## Child Pages
*   [v3 Mermaid Validation Experiment](#9.1) — Deep dive into the experiment structure: the source Mermaid diagrams, the three output variants, the screenshot randomization methodology, and the final decision to kill the Mermaid parser.
*   [Visual Evolution Research and MCO Showcase](#9.2) — Documents the visual evolution research rounds: the decision to adopt Signal Flow, the WebM export proof, and how each round's findings shaped the current four-preset system, including the MCO runtime showcase.

---

# Page: v3 Mermaid Validation Experiment

# 9.1 v3 Mermaid Validation Experiment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_ZH.md](README_ZH.md)
- [ROADMAP.md](ROADMAP.md)
- [archify.zip](archify.zip)
- [archify/SKILL.md](archify/SKILL.md)

</details>



The v3 Mermaid Validation Experiment was a pivotal internal study performed during Archify's development to rigorously evaluate whether integrating a native Mermaid parser and leveraging Mermaid’s auto-layout capabilities could meet Archify’s stringent visual and interaction quality standards. This experiment tested the hypothesis that applying Archify's semantic CSS and theming to default Mermaid/Dagre-generated diagrams could substantially improve their visual appeal, potentially enabling a Mermaid parser as a key feature (priority P1).

---

## Experiment Purpose and Scope

This experiment was conducted to test the critical hypothesis:

> **"Mermaid input + Claude layout + Archify CSS produces diagrams rated significantly better than stock Mermaid."**

The objective was to determine whether a Mermaid-based rendering pipeline, enhanced only by Archify’s CSS and theming, could produce diagrams worthy of Archify’s "Layout IS the Product" philosophy, or if this approach was fundamentally incompatible and should be abandoned.

Three main output variants were compared for multiple Mermaid source diagrams:

| Code | Variant Name     | Description                                                                                      |
|-------|------------------|------------------------------------------------------------------------------------------------|
| **A** | Stock Mermaid    | Diagrams generated with `mmdc` (Mermaid CLI) using default settings and the `dagre` layout engine. These provide baseline Mermaid output. |
| **B** | Themed Mermaid   | Same diagram generation with `mmdc` but enhanced by applying a custom Archify-themed CSS (`archify-style`) on top of the stock `dagre` layout. |
| **C** | Hand-Placed Archify | Archify's fully hand-placed JSON Intermediate Representation (IR) layout with Claude-assigned semantic CSS classes and Archify’s CSS styling, completely bypassing auto-layout. |

This comparison aimed to isolate the impact of layout and styling on perceived diagram quality.

**Sources:**  
[[experiments/v3-mermaid-validation/RESULT.md:3-11]()]  

---

## Methodology

### Source Diagrams

Initially, five Mermaid `flowchart` diagrams were prepared. After a provenance cleanup, three representative, real-world Mermaid examples were selected for definitive testing:

| Source Name       | Description                                     | Node Count | Direction | Complexity Features            |
|-------------------|------------------------------------------------|------------|-----------|-------------------------------|
| **Mermaid Canonical** | Official Mermaid decision-loop example          | 5          | Top-Down  | Basic nodes and edges         |
| **Kubernetes**     | Log aggregation pipeline from Kubernetes docs    | 9          | Left-Right| Includes subgraphs            |
| **Microservices**  | Go game-server toolkit diagram with layers       | 12         | Top-Down  | Multiple layered subgraphs    |

These were chosen to cover diversity in diagram size, direction, use of subgraphs, and embedded styling to represent practical use cases for Mermaid in Archify's domain.

**Sources:**  
[[experiments/v3-mermaid-validation/RESULT.md:15-15](), [experiments/v3-mermaid-validation/INDEX.md:1-17]()]  

---

### Three Output Variants Creation and Screenshot Randomization

- **Variant A** ("Stock Mermaid") was generated using the `mmdc` CLI with default theme and `dagre` layout.

- **Variant B** ("Themed Mermaid") used `mmdc` with the same `dagre` layout but substituted Mermaid's CSS with a custom Archify-themed CSS file, preserving layout but changing colors, fonts, and backgrounds.

- **Variant C** ("Hand-Placed Archify") used Archify’s custom JSON IR format with semantic CSS classes assigned by Claude and manually set node coordinates, rendered with Archify’s standard CSS. This variant fully rejects auto-layout.

After generating these variants, screenshots were taken for a randomized, blinded rating process:

1. The nine screenshots (3 diagrams × 3 variants) were assigned randomized filenames (e.g., `img-04-12c2.png`) to blind reviewers to source and variant identity.

2. All identifying labels and metadata were stripped from images to prevent bias.

3. Independent raters scored images 1–10 on visual quality without knowing the diagram variant.

4. Post-rating, the manifest file (`screenshots/manifest.txt`) was used to decode which image corresponded to which variant and diagram.

**Sources:**  
[[experiments/v3-mermaid-validation/RESULT.md:17-19](), [experiments/v3-mermaid-validation/INDEX.md:21-28]()]  

---

## Pass/Fail Criteria

To justify inclusion of Mermaid parsing and auto-layout as a core future feature, Variant B (Themed Mermaid) had to meet two criteria:

- **Average Visual Score:** The themed Mermaid diagrams must achieve an average rating of at least 7/10.

- **Aesthetic Bridging:** Variant B must be rated closer to the hand-placed Archify variant C than to the stock Mermaid variant A on at least 4 out of 5 diagrams (original pre-registered criterion).

Failure to meet either metric implied that applying Archify’s theme to Mermaid layouts was insufficient improvement to merit development investment in Mermaid parsing.

**Sources:**  
[[experiments/v3-mermaid-validation/RESULT.md:51-54]()]  

---

## Experiment Data Flow

The overall architecture of the experiment can be summarized as follows:

```mermaid
graph TD
    subgraph "Source Diagrams & Formats"
        MermaidSource["sources/*.mmd Mermaid files"]
        HandPlacedIR["Hand-placed JSON IR files"]
    end

    subgraph "Variant Generation"
        MermaidSource -->|mmdc default dagre| StockMermaid["Output-A Stock Mermaid /"]
        MermaidSource -->|mmdc + archify-style.css| ThemedMermaid["Output-B Themed Mermaid /"]
        HandPlacedIR -->|Archify renderer| ArchifyHandPlaced["Output-C Hand-Placed Archify /"]
    end

    subgraph "Screenshot Randomization & Blinding"
        StockMermaid --> Randomizer["Randomization Manifest"]
        ThemedMermaid --> Randomizer
        ArchifyHandPlaced --> Randomizer
        Randomizer --> BlindedScreenshots["screenshots/img-??-????.png"]
    end

    subgraph "Evaluation & Decision"
        BlindedScreenshots --> SelfEval["Owner Self-evaluation (RESULT.md)"]
        SelfEval --> PassFailDecision{"Pass Criteria Met?"}
        PassFailDecision -->|No| KillParser["Kill Mermaid Parser Feature"]
        PassFailDecision -->|Yes| PanelReview["5-Person Panel Review"]
    end
```

This flow defines how Mermaid source diagrams and hand-placed JSON IR inputs lead to three output variants. The outputs undergo randomization to anonymize screenshots for unbiased visual rating, which feeds into decision logic whether to continue or halt the Mermaid parser development.

**Sources:**  
[[experiments/v3-mermaid-validation/RESULT.md:7-18](), [experiments/v3-mermaid-validation/INDEX.md:21-28]()]  

---

## Results and Final Decision

The conclusive analysis during the owner self-evaluation on 2026-04-16 resulted in a **definitive rejection** of the Mermaid parser feature.

### Self-evaluation Key Findings:

- **Variant C** (Hand-Placed Archify) diagrams were rated high-quality, reflecting Archify’s aesthetic and usability goals.

- **Variants A and B** both scored poorly and were visually indistinguishable in quality; applying Archify’s CSS theme on top of the Mermaid/Dagre layout in Variant B did not yield meaningful visual improvements over stock Mermaid.

- This invalidated the assumption that a "CSS swap" alone could bridge Mermaid’s layout aesthetic gap.

### Final Decisions:

| Feature/Aspect        | Status          | Reasoning                                                                                   |
|----------------------|-----------------|--------------------------------------------------------------------------------------------|
| **P1 Mermaid Parser** | **KILLED**      | Auto-layout engines like Dagre inherently conflict with Archify’s "Layout IS the Product" philosophy and visual quality target. |
| **JSON IR and Coordinate Stability** | **RETAINED** | Variant C’s coordinate stability solves key layout drift issues independently of Mermaid input and remains foundational. |
| **Mermaid Input Usage** | **Repurposed** | Mermaid syntax is kept only as a Skill prompt trick — LLMs parse Mermaid source and generate fresh Archify-styled JSON IR to render. |

Thus, the experiment supported Archify focusing on implementing layout via LLM-driven placement rather than auto-layout engines embedded in Mermaid.

**Sources:**  
[[experiments/v3-mermaid-validation/RESULT.md:56-70]()]  

---

## Technical Artifact Detail: Variant C (Hand-Placed Archify)

Variant C distinguished itself by combining:

- **Stable fixed coordinates:** Rather than relying on Dagre or similar layout engines, nodes were positioned explicitly with precise (x,y) coordinates in JSON IR to prevent layout instability and drift.

- **Semantic CSS class assignment:** Instead of generic Mermaid `classDef`, each visual element was tagged with Archify semantics (e.g., `c-frontend`, `c-backend`, `c-database`) assigned by LLM-driven analysis, enabling meaningful styling and user interaction.

- **Archify CSS styling:** The standard Archify style sheet rendered the elements, producing a visually coherent and branded diagram.

This architecture can be depicted as:

```mermaid
graph TD
    subgraph "Archify semantic styling and layout"
        JSON_IR["JSON IR Source with explicit node coordinates & semantic classes"]
        CoordPlacement["Fixed Coordinates (x,y) in JSON IR"]
        SemanticClasses["Semantic CSS Classes (c-frontend, c-backend, c-database, etc.)"]
        ArchifyCSS["archify.css Stylesheet"]
    end

    subgraph "Rendered Output"
        SVGNodes["SVG rect nodes positioned explicitly"]
        SVGPaths["SVG paths routed according to fixed coordinates"]
    end

    JSON_IR --> CoordPlacement
    JSON_IR --> SemanticClasses
    CoordPlacement --> SVGNodes
    SemanticClasses --> SVGNodes
    ArchifyCSS --> SVGNodes
    ArchifyCSS --> SVGPaths
```

The combined effect of fixed layout plus semantic styling produced high-quality diagrams that met Archify’s design philosophy and visual quality expectations, proving the importance of layout control over styling alone.

**Sources:**  
[[experiments/v3-mermaid-validation/RESULT.md:11-11](), [experiments/v3-mermaid-validation/RESULT.md:63-68]()]

---

## Summary

The v3 Mermaid Validation Experiment demonstrated that Archify’s core value lies in precise, semantically-rich layout rather than relying on external auto-layout engines like Mermaid/Dagre. Applying Archify’s styling alone to Mermaid layouts failed to elevate visual quality enough to justify Mermaid parser integration.

Hence, Archify kills the P1 Mermaid parser feature and instead pursues LLM-driven coordinate-authoring of JSON IR with semantic classes as the path forward to delivering "Layout IS the Product."

---

**Complete Sources for this page:**  
- [[experiments/v3-mermaid-validation/RESULT.md:1-72]()]  
- [[experiments/v3-mermaid-validation/INDEX.md:1-34]()]

---

# Page: Visual Evolution Research and MCO Showcase

# Visual Evolution Research and MCO Showcase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/examples/holiday-planning.workflow.json](archify/examples/holiday-planning.workflow.json)
- [archify/renderers/class/README.md](archify/renderers/class/README.md)
- [archify/renderers/class/render-class.mjs](archify/renderers/class/render-class.mjs)
- [docs/cases/mco-runtime.architecture.html](docs/cases/mco-runtime.architecture.html)
- [docs/evidence/class-bus-routing/README.md](docs/evidence/class-bus-routing/README.md)
- [docs/evidence/class-bus-routing/empty-via-followup.json](docs/evidence/class-bus-routing/empty-via-followup.json)
- [docs/evidence/node-icons/README.md](docs/evidence/node-icons/README.md)
- [docs/evidence/node-icons/after.1440x900.dark.png](docs/evidence/node-icons/after.1440x900.dark.png)
- [docs/evidence/node-icons/after.1440x900.light.png](docs/evidence/node-icons/after.1440x900.light.png)
- [docs/evidence/node-icons/before.1440x900.dark.png](docs/evidence/node-icons/before.1440x900.dark.png)
- [docs/evidence/node-icons/before.1440x900.light.png](docs/evidence/node-icons/before.1440x900.light.png)
- [docs/evidence/node-icons/before.workflow.json](docs/evidence/node-icons/before.workflow.json)
- [docs/evidence/node-icons/evidence.json](docs/evidence/node-icons/evidence.json)
- [docs/specs/class-bus-routing-validation.md](docs/specs/class-bus-routing-validation.md)
- [experiments/mco-showcase/mco-runtime.html](experiments/mco-showcase/mco-runtime.html)
- [test/class-bus-routing.test.mjs](test/class-bus-routing.test.mjs)
- [test/class-motion-browser.test.mjs](test/class-motion-browser.test.mjs)

</details>



This page details the visual evolution research rounds that shaped Archify's aesthetic and functional design, including the adoption of the Signal Flow visual preset and evidence artifacts such as node-icons, class bus routing, and workflow routing clarity. It also showcases the MCO (Multi-Cloud Orchestrator) runtime architecture diagram as a real-world example of Archify's capabilities, particularly its repository evidence system and byte-reproducibility guarantees.

---

## 9.2.1 Visual Evolution Research Rounds

Archify’s visual identity and layout clarity evolved through a series of focused research rounds emphasizing semantic clarity, evidence-based validation, and practical export formats.

### Semantic Visual Language and Preset System

Early research established four distinct **visual presets** balancing contrast, semantic meaning, and audience needs:

- **Classic** (Default): Balanced contrast and semantic colors for general engineering use.
- **Signal Flow** (Presentation): Dark-first aesthetic with vivid technical highlights, enhancing readability and thematic consistency, especially for live presentations and complex flow diagrams.
- **Blueprint** (Review): High-contrast technical grid for precision review contexts.
- **Editorial** (Publication): Warm paper/charcoal tones with rich ink and ruled structures for print or publication quality.

The accepted production choice was **Signal Flow** for its strong semantic hierarchy and “Evidence Console” feel. The presets do not alter diagram topology or geometry but only the CSS-variable-driven visual style.

### Data Flow of Visual Presets

Client runtime interaction for visual styles flows as:

```mermaid
graph TD
  subgraph Client_Runtime["Client Runtime (archify.js)"]
    UI["User Interaction (Style Picker / 'S' Key)"] --> DOM["Update DOM: html[data-preset]"]
    DOM --> CSS["CSS Variable Resolution"]
  end

  subgraph CSS_Variable_Space["CSS Variable Space (mco-runtime.html)"]
    CSS --> Classic["Classic preset --frontend-stroke: #22d3ee"]
    CSS --> SignalFlow["Signal Flow preset --frontend-stroke: #67e8f9"]
  end

  subgraph SVG_Entity_Space["SVG/Diagram Entity Space"]
    Classic & SignalFlow --> SVGStyle["svg rect.c-frontend { stroke: var(--frontend-stroke); }"]
    SVGStyle --> Rendered["Rendered Component"]
  end
```

This architecture enables seamless style swaps without altering rendered layout or model fidelity.

### WebM Export and Trace Animation

In visual evolution, the ability to export motion traces as WebM videos was demonstrated as a key validation of production-quality artifact creation.

```mermaid
sequenceDiagram
  participant User as User (UI)
  participant Runtime as Export Logic (archify.js)
  participant Canvas as Canvas API
  participant Recorder as MediaRecorder

  User->>Runtime: Select "Export WebM"
  Runtime->>Runtime: triggerTraceAnimation()
  note right of Runtime: meta.animation = 'trace'
  Runtime->>Canvas: captureStream(fps = 30)
  Canvas->>Recorder: Start Recording
  note right of Recorder: Capture canvas frames
  Runtime->>Recorder: Stop after animation duration
  Recorder->>User: Provide .webm download blob
```

This feature guarantees the preservation of dynamic layout cues and supports documentation/scenario playback [archify/test/webm-artifact.smoke.mjs:45-52]().

---

## 9.2.2 Evidence Directories: node-icons, class-bus-routing, workflow-routing-clarity

Archify maintains curated evidence directories documenting specific research into visual clarity and routing correctness.

### Node Icons Evidence

This collection documents iterations of node iconography for workflow diagrams, balancing icon legibility, semantic encoding, and spatial economy. It archives before/after JSON IR snapshots and rendered artifacts for regression checks [docs/evidence/node-icons/before.workflow.json](), related PNG evidence [docs/evidence/node-icons/before.1440x900.dark.png](), [docs/evidence/node-icons/after.1440x900.dark.png]().

### Class Bus Routing Coordination (#791)

Focused on fixing routing conflicts for class inheritance and realization hierarchies sharing common bus edges, this evidence set demonstrates:

- Detection and correction of port sharing where incompatible UML notations overlapped.
- Implementation of fallback routing when auto bus routing conflicts with other route segments.
- Verified correctness through extensive browser interaction tests and byte-identical re-renders of affected scenarios.

This is documented with detailed before/after JSON, SVG route routes overlays, Chrome browser-based assertive tests, and multi-theme screenshot comparisons [docs/evidence/class-bus-routing/README.md](), [test/class-bus-routing.test.mjs]().

### Workflow Routing Clarity

Parallel work ensures that workflow routing clarity is preserved despite multiple lanes, exception paths, and branching nodes. Evidence includes JSON IR examples with explicit node roles and branching edges, visually validated with large-screen screenshots at native textual resolution [docs/evidence/node-icons/before.workflow.json]().

---

## 9.2.3 MCO Runtime Showcase: Real Repository Proof

The **MCO Runtime Architecture Diagram** is a flagship example combining visual evolution research outcomes with rigorously verifiable repository evidence to deliver a trustworthy, reproducible system architecture model.

### Diagram Description

- Diagram Type: `architecture`
- Title: "MCO Runtime Architecture Diagram"
- Quality Profile: `showcase`
- Visual Preset: `signal-flow` (dark theme by default)
- Animation: `trace` for route token animation export

The fully interactive HTML artifact combines precise entity layout, validated wiring, repository evidence metadata linking types/components to concrete Git source locations, and WebM-friendly trace animation [experiments/mco-showcase/mco-runtime.architecture.json](), [experiments/mco-showcase/mco-runtime.html]().

### Repository Evidence System Workflow

```mermaid
graph TD
  Diagram[Diagram JSON IR] --> HasRepoMeta{"meta.repository present?"}
  HasRepoMeta -- No --> NoEvidence[No Repository Evidence]
  HasRepoMeta -- Yes --> HasSources{"components[].sources present?"}
  HasSources -- No --> NoEvidence
  HasSources -- Yes --> VerifyEvidence[verifyRepositoryEvidence(diagram, repoRootInput)]
  VerifyEvidence --> ValidateMeta["Validate meta.repository fields"]
  ValidateMeta -- Invalid --> Throw(" Throw repository-evidence/url-invalid etc.")
  ValidateMeta -- Valid --> ResolveRoot{"Resolve repoRootInput to Git root"}
  ResolveRoot -- Invalid --> ThrowRoot("Throw repository-evidence/root-unreadable")
  ResolveRoot -- Valid --> CheckRemote("Verify Git remote matches diagram URL")
  CheckRemote -- Mismatch --> ThrowRemote("Throw repository-evidence/remote-mismatch")
  CheckRemote -- Match --> CheckRevision("Verify revision exists in Git")
  CheckRevision -- Missing --> ThrowRevision("Throw repository-evidence/revision-missing")
  CheckRevision -- Exists --> VerifySources("Verify each component.sources path/line")
  VerifySources -- Mismatch --> ThrowSources("Throw repository-evidence/path-invalid")
  VerifySources -- Match --> EvidenceOk["Evidence Verified: Generate links in HTML <script>"]
```

The `verifyRepositoryEvidence` function in `archify/renderers/shared/repository-evidence.mjs` performs these comprehensive repository and file line verifications, guarding against source tampering or drift [archify/renderers/shared/repository-evidence.mjs:75-239]().

### Byte-Reproducible Rendering Test

The `real-repository-proof.test.mjs` suite demonstrates strict byte-for-byte reproducibility of the MCO showcase:

1. Loads the canonical JSON IR example (mco-runtime.architecture.json).
2. Renders it with `--quality showcase` and references a local cloned repository path (`--repo-root`).
3. Asserts the resulting HTML matches checked-in artifacts exactly.
4. Conducts these tests both via render and deliver commands for coverage completeness [archify/test/real-repository-proof.test.mjs:1-163]().

This complex infrastructure guarantees that the Archify toolchain generates trustworthy visual proofs directly from live codebases.

### Connection Label Geometry Preservation

The MCO showcase explicitly specifies authored connection `labelAt` coordinates in its JSON IR to ensure consistent label placement [experiments/mco-showcase/mco-runtime.architecture.json:64-74](). The repro test `MCO showcase preserves checked-in connection-label geometry` verifies invariant rendering of these label geometries even when repository evidence is disabled (isolating layout effects) [archify/test/real-repository-proof.test.mjs:49-88]().

---

# Summary of Key Components and Data Flow

```mermaid
graph LR
  subgraph Natural_Language_Space["Natural Language Concepts"]
    UI["User Interaction (Style Picker)"]
    Doc["Documentation & Evidence"]
  end

  subgraph Client_Runtime["Client-Side Runtime (archify.js)"]
    StylePicker["Visual Style Picker"]
    ExportMenu["Export Menu (e.g., WebM)"]
  end

  subgraph Diagram_Renderer["Diagram Renderer & Layout Engine"]
    Parser["JSON IR Parser"]
    LayoutEngine["Layout & Routing Engine"]
    Renderer["SVG Renderer"]
    RepositoryEvidence["Repository Evidence Verifier"]
  end

  subgraph Git_Repository["Git Repository"]
    RepoRoot["Local Git Root"]
    GitObjects["Git Blobs & Commits"]
  end

  UI --> StylePicker -->|Updates| Document["dom: html[data-preset]"]
  StylePicker --> Renderer
  ExportMenu --> Renderer
  Document --> Renderer

  Parser --> LayoutEngine --> Renderer -->|SVG output| Viewer["Viewer Features"]
  Renderer --> RepositoryEvidence --> RepoRoot
  RepoRoot --> GitObjects
  RepositoryEvidence -->|Verify line & blob hashes| GitObjects
  Doc --> RepositoryEvidence
```

---

# References

- MCO Runtime Architecture example: [experiments/mco-showcase/mco-runtime.architecture.json:1-85](), [experiments/mco-showcase/mco-runtime.html:1-181]()
- Repository Evidence verification: [archify/renderers/shared/repository-evidence.mjs:1-137]()
- Real-repository proof test: [archify/test/real-repository-proof.test.mjs:1-163]()
- Class bus routing evidence and test suite: [docs/evidence/class-bus-routing/README.md](), [test/class-bus-routing.test.mjs]()
- Node Icons evidence: [docs/evidence/node-icons/before.workflow.json](), [docs/evidence/node-icons/after.1440x900.dark.png]()
- WebM export smoke test: [archify/test/webm-artifact.smoke.mjs:45-52]()
- Visual preset data flow: [experiments/mco-showcase/mco-runtime.html:68-70](), [experiments/mco-showcase/mco-runtime.html:135-181]()

---

Sources:  
[experiments/mco-showcase/mco-runtime.architecture.json:1-85](),  
[experiments/mco-showcase/mco-runtime.html:1-181](),  
[archify/renderers/shared/repository-evidence.mjs:1-137](),  
[archify/test/real-repository-proof.test.mjs:1-163](),  
[docs/evidence/class-bus-routing/README.md](),  
[test/class-bus-routing.test.mjs:1-140](),  
[docs/evidence/node-icons/before.workflow.json:1-125](),  
[archify/test/webm-artifact.smoke.mjs:45-52]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_ZH.md](README_ZH.md)
- [ROADMAP.md](ROADMAP.md)
- [archify.zip](archify.zip)
- [archify/SKILL.md](archify/SKILL.md)
- [archify/bin/archify.mjs](archify/bin/archify.mjs)
- [archify/bin/finalize.mjs](archify/bin/finalize.mjs)
- [archify/bin/visual-check.mjs](archify/bin/visual-check.mjs)
- [archify/references/authoring-contract.md](archify/references/authoring-contract.md)
- [archify/references/authoring-defaults.md](archify/references/authoring-defaults.md)
- [archify/references/delivery-contract.md](archify/references/delivery-contract.md)
- [archify/references/repository-authoring.md](archify/references/repository-authoring.md)
- [archify/renderers/architecture/routing.mjs](archify/renderers/architecture/routing.mjs)
- [archify/renderers/shared/generated-validators.mjs](archify/renderers/shared/generated-validators.mjs)
- [archify/schemas/README.md](archify/schemas/README.md)
- [archify/schemas/architecture.schema.json](archify/schemas/architecture.schema.json)
- [archify/schemas/common.schema.json](archify/schemas/common.schema.json)
- [archify/schemas/dataflow.schema.json](archify/schemas/dataflow.schema.json)
- [archify/schemas/lifecycle.schema.json](archify/schemas/lifecycle.schema.json)
- [archify/schemas/sequence.schema.json](archify/schemas/sequence.schema.json)
- [archify/schemas/workflow.schema.json](archify/schemas/workflow.schema.json)
- [test/cli.test.mjs](test/cli.test.mjs)
- [test/sequence-width-review.test.mjs](test/sequence-width-review.test.mjs)

</details>



This page defines the codebase-specific terminology, domain concepts, and technical abbreviations used throughout Archify. It serves as the primary reference for onboarding engineers to understand the mapping between natural language architectural concepts and their concrete implementation in the code.

---

## Core Concepts

### JSON IR (Intermediate Representation)
The stable, versioned JSON data format that describes a diagram’s entire semantic graph and layout. This Intermediate Representation replaces the older Mermaid DSL by enabling unambiguous parsing by LLMs and direct native compatibility with browser-side renderers. Each IR file specifies a `schema_version` and a `diagram_type`, ensuring correct validation and rendering logic [archify/SKILL.md:12-21]().

- Holds nodes, relationships, boundaries, and layout information.
- Typed schemas govern each supported diagram type (Architecture, Workflow, Sequence, Dataflow, Lifecycle, ERD, Class, Tree, Timeline, Waterfall).
- Supports expressiveness needed for complex layouts, labels, boundaries, and interaction hints.

### The 30/50 Rule (Architecture Boundaries)
A layout spacing convention applied to **Boundary** boxes in Architecture diagrams. It ensures clear visual padding by requiring:
- 30px minimum padding on the top, left, and right sides.
- 50px padding at the bottom (30 base + 20 extra).
This preserves label visibility, balance, and boundary clarity [archify/renderers/architecture/render-architecture.mjs:67-71]().

### Semantic Types
A fixed controlled vocabulary of component or state categories such as `frontend`, `backend`, `database`, `cloud`, `security`, `messagebus`, and `external`. These semantic types map directly to CSS variables to style diagram elements’ fills, strokes, and icons consistently across renderers and framed perspectives [docs/gallery/artifacts/agent-tool-call.workflow.html:108-121](), [docs/gallery/artifacts/release-delivery.workflow.html:108-121]().

### Structured Repair Receipt
A structured JSON object output produced during validation or delivery phases that carries rich additive diagnostics. Each diagnostic includes rule codes, severity, subject paths, detailed measured evidence, and suggested repair controls that an LLM can parse and apply in a single correction pass. This tightly couples error reporting to a machine-readable protocol for iterative correctness [archify/SKILL.md:28-35]().

### Workflow readable-v2 Contract
Introduced in version 2.16.0, this contract allows Workflow renderers to control node placement, phase and group frames, and connection routes based on logical column ranks (`col` in 0..5). It replaces the rigid fixed-geometry v1 contract, enabling more flexible, layout-first array-based diagram definitions [CHANGELOG.md:27-27]().

---

## Domain Mapping: Natural Language to Code

The following diagrams illustrate how natural language architectural concepts map to concrete code entities and schema components in Archify.

### Architecture Diagram Mapping: Concepts to Code Entities
```mermaid
graph TD
    subgraph "Natural-Language Space"
        NL1["'A React Frontend'"]
        NL2["'Inside a VPC'"]
        NL3["'Calls the API'"]
    end

    subgraph "Code Entity Space (Architecture)"
        CE1["Component Object \n(schema: components[])"]
        CE2["Type: 'frontend'"]
        CE3["Boundary Object \n(schema: boundaries[])"]
        CE4["wraps: ['component-id']"]
        CE5["Connection Object \n(schema: connections[])"]
        CE6["from/to Component IDs"]
    end

    NL1 -.-> CE1
    CE1 --> CE2
    NL2 -.-> CE3
    CE3 --> CE4
    NL3 -.-> CE5
    CE5 --> CE6
```
This shows that components, boundaries, and connections in the Architecture IR correspond directly to natural language descriptions about frontend systems, network boundaries, and API calls respectively.

Sources:  
- [archify/SKILL.md:12-21]()  
- [archify/renderers/architecture/render-architecture.mjs:82-131]()

### Workflow Diagram Mapping: Concepts to Code Entities
```mermaid
graph TD
    subgraph "Natural-Language Space"
        NL4["'The main process'"]
        NL5["'Step 1 to Step 2 transition'"]
        NL6["'In the Dev lane'"]
    end

    subgraph "Code Entity Space (Workflow)"
        CE7["mainPath Array \n(workflow.mainPath)"]
        CE8["Edge Object \n(workflow.edges[])"]
        CE9["Lane Object \n(workflow.lanes[])"]
    end

    NL4 -.-> CE7
    NL5 -.-> CE8
    NL6 -.-> CE9
```
This illustrates how main process flows, step-to-step transitions, and lane groupings are encoded as `mainPath`, edges, and lanes respectively in the Workflow IR.

Sources:  
- [archify/SKILL.md:28-38]()  
- [archify/renderers/workflow/render-workflow.mjs:35-40]()

---

## Technical Terms and Definitions

| Term                         | Definition                                                                                                                                                  | Code Pointer                                   |
|------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------|
| **Architecture Delta**        | A comparison engine to identify semantic, topology, and geometry differences between two IR snapshots. Outputs Before/Delta/After views for author review. | [CHANGELOG.md:10-11]()                         |
| **ViewBox**                  | The SVG coordinate viewport that controls scaling and clipping. Renderers use either a fixed `meta.viewBox` or compute an automatic one based on contents.    | [archify/renderers/architecture/render-architecture.mjs:151-176]()  |
| **Grid Mode**                | A layout mode for Architecture diagrams using discrete `row` and `col` grid coordinates instead of absolute `pos` values for component placement.             | [archify/renderers/architecture/render-architecture.mjs:62-63]()    |
| **Trace Animation**          | Optional SVG stroke-dasharray animation enabled by `meta.animation: "trace"` providing a visual "drawing" effect during diagram rendering.                     | [archify/SKILL.md:77-78]()                     |
| **Main Path (Workflow)**     | Core linear or branching forward sequence in workflows, representing the reader’s primary process journey. Validated for directionality and no back-edges.       | [archify/SKILL.md:76-76]()                     |
| **Engineering Profile**      | Opt-in semantic overlay with strict validation rules, currently including `deployment-ownership` profiles enforcing ownership, boundary, and region policies.    | [archify/SKILL.md:125]()                   |
| **Semantic Passport**        | Runtime viewer feature providing node-specific metadata, reachability tracing, and context deep links during interactive diagram exploration.                   | [README.md:19-19]()                            |
| **Lane Semantics (Lifecycle)** | Fixed-layout horizontal bands in Lifecycle diagrams. Includes a `main` lane (columns 0..4) and `event` or `terminal` bands aligned below the main rail.       | [archify/SKILL.md:53-54]()                     |
| **Visual Preset**            | Named CSS-variable based theme sets controlling colors and styles; includes `classic`, `signal-flow`, `blueprint`, and `editorial`.                            | [archify/SKILL.md:77-80]()                     |

---

## Data Flow: JSON IR to Final Artifact

This diagram depicts Archify’s processing pipeline from a typed JSON IR input through rendering and validation to the delivered self-contained HTML artifact.

```mermaid
graph LR
    J["JSON IR file (.json)"]
    V["validate() CLI function"]
    R["render() Renderer"]
    D["deliver() CLI function"]
    H["Standalone HTML Story Artifact"]

    J --> V
    V --> R
    R --> D
    D --> H
```

- `validate()` does schema and authoring contract checks using AJV validators.
- `render()` turns IR into SVG/HTML fragments with precise layout.
- `deliver()` generates final package and performs checks like lock management.
- Output is a fully interactive HTML artifact with inline SVG and embedded viewer runtime.

Sources:  
- [archify/bin/archify.mjs:10-90]()  
- [archify/SKILL.md:10-50]()  
- [archify/renderers/architecture/render-architecture.mjs:1-200]()

---

## Geometry and Layout Helpers

Archify employs a shared geometry library of pure functions to assist renderers and validation checks with layout correctness and visual hygiene.

- **rectsOverlap(a, b)** — Detects collision between two rectangular boxes, fundamental in node and boundary spacing validation [archify/renderers/shared/geometry.mjs:160-170]().
- **orthogonal_arrows** — Post-render checks ensuring arrows follow orthogonal grid-aligned paths without crossing or kinks [archify/test/layout-rules.test.mjs:50-70]().
- **legend_clearance** — Validates that diagram content preserves margin space to avoid overlapping built-in legends [archify/test/layout-rules.test.mjs:60-75]().
- **composition/proper-crossing** — Rules to detect and disallow relationship line intersections that would confuse visual meaning [archify/renderers/shared/geometry.mjs:180-200]().

These functions enforce clear separation of nodes, edges, and accompanying labels or overlays crucial for topological clarity and user comprehension.

Sources:  
- [archify/renderers/shared/geometry.mjs:150-200]()  
- [archify/test/layout-rules.test.mjs:38-75]()  

---

# Summary

This glossary ties Archify's natural language modeling concepts closely to their JSON schema representations and runtime code entities. It also outlines implementation-relevant details such as layout constraints and pipeline flow, helping onboard engineers understand both "what" Archify models and "how" it realizes those models technically.

For deeper authoring guidance, schema definitions, or domain-specific rendering rules, consult the respective reference documents listed inside the wiki and the source code comments.

---

# Sources

- archify/SKILL.md:10-46  
- archify/renderers/architecture/render-architecture.mjs:50-180  
- CHANGELOG.md:10-37  
- archify/renderers/workflow/render-workflow.mjs:30-40  
- archify/bin/archify.mjs:10-90  
- archify/renderers/shared/geometry.mjs:150-200  
- archify/test/layout-rules.test.mjs:38-75  
- README.md:10-50