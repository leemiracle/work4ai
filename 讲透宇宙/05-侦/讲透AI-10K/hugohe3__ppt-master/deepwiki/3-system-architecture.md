<!-- source: DeepWiki mcp.deepwiki.com · repo hugohe3/ppt-master · page 3 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/technical-design.md](docs/technical-design.md)
- [docs/templates-architecture.md](docs/templates-architecture.md)
- [skills/ppt-master/SKILL.md](skills/ppt-master/SKILL.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the PPT Master system architecture, explaining how its core subsystems work together to transform source documents, topics, images, or existing decks into natively editable DrawingML PowerPoint presentations (and video outputs). The architecture is built around a **Design Draft** philosophy: the AI serves as a specialized design director providing a high-quality starting point, while deterministic Python toolchains convert these designs into production-ready `.pptx` or `.mp4` artifacts [[docs/technical-design.md:7-11]]().

This is a parent page. Detailed mechanics of route selection, workflow dispatch, and prompt layering are covered in child pages:
- [Route Selection and Workflow Dispatch](#3.1)
- [Prompt Layering and Artifact Ownership](#3.2)

---

## 1. Core Subsystems

PPT Master is organized into five coordinated subsystems that separate AI reasoning, engineering toolchains, design assets, and presentation surfaces.

```mermaid
graph TB
    subgraph "Skill Package & AI Roles"
        A1["AGENTS.md / SKILL.md<br/>Entry & Anchors"]
        A2["Strategist & Executor Roles<br/>Natural Language Space"]
    end
    
    subgraph "Python Toolchain"
        B1["project_manager.py<br/>Lifecycle"]
        B2["finalize_svg.py<br/>SVG Pipeline"]
        B3["svg_to_pptx.py<br/>DrawingML Export"]
    end
    
    subgraph "Template & Asset Library"
        C1["templates/brands/ & styles/<br/>Identity & Rules"]
        C2["templates/layouts/ & decks/<br/>Structure & Prototypes"]
    end
    
    subgraph "Viewer & Output"
        D1["index.html<br/>Web Viewer"]
        D2["exports/*.pptx<br/>DrawingML Decks"]
    end
    
    A1 --> A2
    A2 --> B2
    B2 --> B3
    B3 --> D2
    C1 -.applied via.-> A2
    C2 -.applied via.-> A2
    D1 -.indexes.-> D2
```

| Subsystem | Primary Components | Role in Architecture |
|---|---|---|
| **Skill Package & AI Anchors** | `AGENTS.md`, `skills/ppt-master/SKILL.md` [skills/ppt-master/SKILL.md:1-20](), role definitions | Establishes absolute path anchors, global execution discipline, and sequential role switching. |
| **Python Toolchain** | `skills/ppt-master/scripts/` (~370 scripts) | Handles deterministic source ingestion, quality validation, SVG transformation, and PPTX/MP4 compilation. |
| **Template Library** | `templates/` (Brands, Styles, Layouts, Decks) | Provides reusable design systems, SVG chart/table components, and over 11,600 vector icons. |
| **Web Viewer** | `viewer.html`, `index.html`, GitHub Pages | Provides interactive slide previewing and project gallery indexing. |

Sources: [AGENTS.md:1-17](), [skills/ppt-master/SKILL.md:1-25](), [docs/technical-design.md:15-56]()

---

## 2. End-to-End Data Flow

The system processes inputs through a unidirectional data pipeline with mandatory validation gates between stages. 

```mermaid
graph LR
    Source["Source Inputs<br/>(PDF/DOCX/URL/Topic)"] --> Ingest["source_to_md.py / project_manager.py"]
    Ingest --> Plan["Strategist Role<br/>design_spec.md / spec_lock.md"]
    Plan --> Exec["Executor Roles<br/>Raw SVG Generation"]
    Exec --> Quality["svg_quality_checker.py<br/>Validation Gate"]
    Quality --> Post["finalize_svg.py<br/>Post-Processing Pipeline"]
    Post --> Export["svg_to_pptx.py<br/>DrawingML Output (.pptx / .mp4)"]
```

1. **Intake & Factual Research**: Sources are converted to normalized Markdown via `source_to_md.py` dispatchers [docs/technical-design.md:75](), or researched via `topic-research` [AGENTS.md:24]().
2. **Planning & Specification**: The Strategist role establishes the communication contract, generating `design_spec.md` and `spec_lock.md` [docs/technical-design.md:77]().
3. **Execution**: Specialized Executor roles author project-canonical SVG pages under strict layout and topology constraints [skills/ppt-master/SKILL.md:80-92]().
4. **Post-Processing & Validation**: SVGs undergo quality checks (`svg_quality_checker.py`) [docs/technical-design.md:34]() and stabilization transformations (`finalize_svg.py`) [docs/technical-design.md:122]().
5. **Export**: The compilation engine (`svg_to_pptx.py`) maps canonical SVG elements into native DrawingML presentation objects [docs/technical-design.md:35]().

Sources: [docs/technical-design.md:73-105](), [AGENTS.md:20-33]()

---

## 3. Route Selection and Workflow Dispatch

PPT Master supports three mutually exclusive top-level artifact routes: **Generate PPTX**, **Create Template**, and **Edit Native PPTX**. The routing engine evaluates user intent and input payloads to select the correct execution authority and profile.

For detailed information on route preconditions, mutation models, generation profiles (quick-generate, beautify-pptx, image-to-pptx), and workflow registries, see [Route Selection and Workflow Dispatch](#3.1).

Sources: [AGENTS.md:20-33](), [skills/ppt-master/workflows/routing.md:1-20]()

---

## 4. Prompt Layering and Artifact Ownership

Instruction and prompt files are strictly layered to maintain token-budget efficiency and behavioral clarity. `SKILL.md` anchors the root execution rules, `references/` houses domain-specific standards and guidelines, and `workflows/` dictates step-by-step operational procedures. Each artifact within a project is strictly owned by a designated layer or script.

For detailed breakdowns of prompt layering rules, token-budget constraints, and artifact ownership boundaries, see [Prompt Layering and Artifact Ownership](#3.2).

Sources: [AGENTS.md:42-45](), [docs/rules/prompt-layers.md:1-15]()

---

## 5. Technical Bridge: SVG to DrawingML & File System

PPT Master leverages SVG as a project-specific intermediate language because it shares DrawingML's two-dimensional coordinate system, avoiding the reflow complexities of HTML [docs/technical-design.md:13-16](). 

### File System Layout
Projects and templates are isolated within predictable directory trees under the repository root:
- `skills/ppt-master/scripts/`: Deterministic Python toolchain [[skills/ppt-master/SKILL.md:28]]().
- `skills/ppt-master/workflows/`: Procedural step guides for AI agents.
- `templates/`: Global asset repository for brands, styles, layouts, decks, charts, and icons [docs/templates-architecture.md:15-21]().
- `projects/`: Working directory for active project states, intermediate SVGs, specs, and exports [docs/templates-architecture.md:85]().

Sources: [docs/technical-design.md:13-26](), [docs/templates-architecture.md:15-85]()

---

