<!-- source: DeepWiki mcp.deepwiki.com · repo hugohe3/ppt-master · page 6 Template and Design System · fetched 2026-11-19 -->

# Template and Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/templates-architecture.md](docs/templates-architecture.md)
- [docs/templates-guide.md](docs/templates-guide.md)
- [docs/zh/templates-architecture.md](docs/zh/templates-architecture.md)

</details>



## Purpose and Scope

The Template and Design System provides a comprehensive library of approximately 12,000 design assets under `skills/ppt-master/templates/` that constrain and enable all AI-generated SVG content in PPT Master. This asset repository consists of modular brand identities, communication styles, layout structures, full deck replicas, visualization charts and tables, vector icons, sound effects, JSON schemas, and technical guidelines that govern native PowerPoint compatibility.

This page serves as the parent overview for the design system. For granular implementation details, refer to the child pages:
- [Chart and Table Template Library](#6.1) — SVG visualization templates, index JSON lookups, and authoring conventions.
- [Icon and Sound Library](#6.2) — 11,600+ vector icon collections and UI audio assets.
- [Design Guidelines and Spec Schemas](#6.3) — Canvas formats, color roles, typography ramps, and JSON spec schemas.
- [PowerPoint Compatibility Rules](#6.4) — SVG banned features blacklist, opacity workarounds, and DrawingML mappings.
- [Brand, Style, Layout and Deck Libraries](#6.5) — Reusable template kinds, index files, fusion rules, and application paths.

**Sources**: [docs/templates-architecture.md:7-10](), [docs/templates-guide.md:7-14]()

---

## Design System Architecture

The design system operates as a multi-tier constraint framework bridging Natural Language requirements to Code Entity generation. The following diagram illustrates how high-level architectural rules map directly to underlying code assets and pipeline scripts.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["User Presentation Intent<br/>(Prompt / Topic / Source)"]
        Strategist["Strategist Role<br/>(Two-stage Confirmation)"]
    end

    subgraph "Code Entity Space"
        DesignGuidelines["Design Guidelines<br/>references/design_spec_reference.md"]
        CanvasFormats["Canvas Formats<br/>skills/ppt-master/scripts/project_utils.py"]
        LayoutLibrary["Layout & Deck Workspaces<br/>templates/layouts/ & decks/"]
        BrandLibrary["Brand Identity Presets<br/>templates/brands/"]
        StyleLibrary["Style Communication Presets<br/>templates/styles/"]
        ChartLibrary["Visualization Templates<br/>templates/charts/ & tables/"]
        IconLibrary["Vector Icons<br/>templates/icons/"]
    end

    subgraph "Execution Pipeline"
        Executor["Executor Roles<br/>(executor-structure, chart, etc.)"]
        EmbedIcons["embed_icons.py<br/>(data-icon replacement)"]
        FinalizeSvg["finalize_svg.py<br/>(6-step SVG transformation)"]
        SvgToPptx["svg_to_pptx.py<br/>(DrawingML compilation)"]
    end

    UserIntent --> Strategist
    DesignGuidelines -.constrains.-> Strategist
    CanvasFormats -.initializes.-> Strategist
    
    Strategist -->|generates spec_lock.md| Executor
    LayoutLibrary -.provides structure.-> Executor
    BrandLibrary -.provides identity.-> Executor
    StyleLibrary -.provides method.-> Executor
    ChartLibrary -.references.-> Executor
    
    Executor -->|outputs raw SVG| EmbedIcons
    IconLibrary -->|source vectors| EmbedIcons
    EmbedIcons --> FinalizeSvg
    FinalizeSvg -->|production SVG| SvgToPptx
```

**Architecture Explanation**:
- **Natural Language Space** captures user intent and transforms it via the `Strategist` role into concrete project specifications. [docs/templates-guide.md:55-62]()
- **Code Entity Space** houses the physical files under `templates/`, including brand presets, layout structures, chart libraries, and icon inventories. [docs/templates-architecture.md:13-21]()
- **Execution Pipeline** consumes these assets through specialized `Executor` roles, processes vector placeholders via `embed_icons.py`, sanitizes output with `finalize_svg.py`, and compiles DrawingML via `svg_to_pptx.py`. [docs/templates-architecture.md:100-101]()

**Sources**: [docs/templates-architecture.md:13-26](), [docs/templates-guide.md:55-62]()

---

## Template Classification (Brand / Style / Layout / Deck)

PPT Master utilizes a four-tier classification model for its reusable templates, allowing modular fusion without requiring monolithic presentation packages. Each workspace keeps its own `kind` and ID.

| Kind | Library Workspace Root | What it Contributes | Originating Workflow |
|---|---|---|---|
| **Brand** | `templates/brands/<id>/` | Identity segment only: color, typography, logo, voice, icon style | `workflows/create-template/create-brand.md` [docs/templates-architecture.md:17-17]() |
| **Style** | `templates/styles/<id>/` | Portable direction: communication method, page-role vocabulary, visual defaults | `workflows/create-template/create-style.md` [docs/templates-architecture.md:18-18]() |
| **Layout** | `templates/layouts/<id>/` | Brand-neutral structure: canvas, page structure, semantic text roles, SVG roster | `workflows/create-template/create-layout.md` [docs/templates-architecture.md:19-19]() |
| **Deck** | `templates/decks/<id>/` | Presentation family: application context + integrated identity and structure | `workflows/create-template/create-deck.md` [docs/templates-architecture.md:20-20]() |

**Sources**: [docs/templates-architecture.md:13-21](), [docs/templates-architecture.md:24-27]()

---

## Child Pages Overview

### 6.1 Chart and Table Template Library
The visualization library contains over 70 standardized SVG chart templates and 6 table templates located under `templates/charts/` and `templates/tables/`. These templates are indexed via `charts_index.json` and `tables_index.json` for programmatic lookup by AI executors. For detailed categories, usage scenarios, and authoring rules, see [Chart and Table Template Library](#6.1).

**Sources**: [docs/templates-architecture.md:89-99]()

### 6.2 Icon and Sound Library
The asset repository includes over 11,600 vector icons distributed across five major collections (chunk-filled, tabler-filled, tabler-outline, phosphor-duotone, and simple-icons) integrated via `data-icon` placeholders and `embed_icons.py`. Additionally, UI and interface sound effects are maintained under `templates/sounds/` with `sounds_index.json`. For full integration details, see [Icon and Sound Library](#6.2).

**Sources**: [docs/templates-architecture.md:89-99]()

### 6.3 Design Guidelines and Spec Schemas
Project generation is constrained by rigorous specifications defined in `design_spec_reference.md`, `spec_lock_reference.md`, and JSON schemas under `schemas/`. These files dictate canvas aspect ratios (e.g., `ppt169`), color roles, typographic ramps, and page rhythm structures. For schema definitions, see [Design Guidelines and Spec Schemas](#6.3).

**Sources**: [docs/templates-architecture.md:100-105]()

### 6.4 PowerPoint Compatibility Rules
To ensure all generated vector elements compile flawlessly into native DrawingML slide decks, `shared-standards-core.md` enforces strict compatibility rules. This includes an SVG banned-features blacklist (disallowing `<style>`, `mask`, `foreignObject`, `textPath`), opacity workarounds, and explicit shape mappings. For the complete compatibility specification, see [PowerPoint Compatibility Rules](#6.4).

**Sources**: [docs/templates-architecture.md:100-105]()

### 6.5 Brand, Style, Layout and Deck Libraries
Templates are managed as four parallel rule bundles. The library utilizes index JSON files for fast discovery, enforces 5 standard page types (`cover`, `chapter`, `content`, `ending`, `TOC`), and applies fusion rules during project initialization via `apply_template.py` and `mirror_template_materialize.py`. For deep architectural mechanics, see [Brand, Style, Layout and Deck Libraries](#6.5).

**Sources**: [docs/templates-architecture.md:13-26](), [docs/templates-architecture.md:100-105]()

---

