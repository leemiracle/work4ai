<!-- source: DeepWiki mcp.deepwiki.com · repo tt-a1i/archify · page 1 Archify Overview · fetched 2026-11-19 -->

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

