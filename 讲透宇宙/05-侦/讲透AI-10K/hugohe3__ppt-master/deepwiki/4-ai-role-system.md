<!-- source: DeepWiki mcp.deepwiki.com · repo hugohe3/ppt-master · page 4 AI Role System · fetched 2026-11-19 -->

# AI Role System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [skills/ppt-master/SKILL.md](skills/ppt-master/SKILL.md)

</details>



## Purpose and Scope

The AI Role System is the collaborative engine of PPT Master, implementing a multi-role pipeline where specialized AI agents—including the Strategist, Image Generator/Searcher, Executor variants, and Template Designer—work in strict sequence to transform source documents into high-quality, natively editable presentation decks [AGENTS.md:18-21](). This architecture eliminates blank-page syndrome by delegating visual design, layout composition, and structural planning to automated roles, producing design drafts that compile into DrawingML PPTX [skills/ppt-master/SKILL.md:4-10]().

As a parent page, this section provides a high-level overview of the role architecture and workflow routing. For granular rules, protocols, and implementation specifics, refer to the child pages listed below.

Sources: [AGENTS.md:18-21](), [skills/ppt-master/SKILL.md:1-10]()

---

## Role Inventory

The system defines specialized roles through reference specifications in the prompt and rule directories. 

| Role ID | Primary Responsibility | Activation Condition | Child Page Link |
|---------|------------------------|---------------------|-----------------|
| **Strategist** | Two-stage confirmation & Design Spec generation (`design_spec.md`, `spec_lock.md`) | Default Generate workflow | [Strategist Role](#4.2) |
| **Image Generator & Searcher** | Unified Prompt Structure, asset resource management, web image licensing | Conditional on image manifests or web retrieval | [Image Generator and Searcher Roles](#4.3) |
| **Executor Variants** | SVG authoring (`executor-base`, `executor-structured`, `executor-chart`, etc.) | Post-strategy routing | [Executor Roles](#4.4) |
| **Template Designer** | Reusable global library asset creation via workspace imports | `/create-template` workflow | [Template Designer Role](#4.5) |

For coordination rules and blocking checkpoints governing these roles, see [Role Collaboration Protocol](#4.1).

Sources: [AGENTS.md:7-47](), [skills/ppt-master/SKILL.md:43-51]()

---

## Architecture and Pipeline

The system enforces a strict serial execution model where steps execute sequentially to maintain context integrity [skills/ppt-master/SKILL.md:23-25](). The workflow bridges natural language inputs through the AI roles into precise vector and code structures.

### Pipeline Workflow Diagram

```mermaid
graph TB
    Input["Source Content<br/>(PDF/DOCX/URL/MD)"]
    
    subgraph "Phase 1: Planning (Natural Language Space)"
        Strat["Strategist Role<br/>[skills/ppt-master/references/strategist.md]"]
        Spec["design_spec.md / spec_lock.md"]
        ConfUI["confirm_ui/server.py<br/>(Interactive Confirmation)"]
    end
    
    subgraph "Phase 2: Asset Prep"
        ImgGen["Image Generator / Searcher<br/>[skills/ppt-master/references/image-generator.md]"]
        ImgDir["images/image_prompts.json<br/>(Resource Manifest)"]
        ImgTool["image_gen.py / image_search.py"]
    end
    
    subgraph "Phase 3: Visual Construction (Code Entity Space)"
        Router["routing.md<br/>(Route Selector)"]
        ExecBase["executor-base.md"]
        ExecStruct["executor-structured.md"]
        ExecChart["executor-chart.md"]
        SvgOut["svg_output/<br/>(Raw SVG Pages)"]
    end
    
    Input --> Strat
    Strat --> ConfUI
    ConfUI --> Spec
    
    Spec --> Decision{Asset Type?}
    Decision -->|"AI Images"| ImgGen
    Decision -->|"Web Search"| ImgTool
    Decision -->|"Layout Only"| Router
    
    ImgGen --> ImgDir
    ImgDir --> ImgTool
    ImgTool --> Router
    
    Router --> ExecBase
    Router --> ExecStruct
    Router --> ExecChart
    
    ExecBase & ExecStruct & ExecChart --> SvgOut
    
    subgraph "Phase 4: Post-Processing & Export"
        Finalize["finalize_svg.py<br/>(svg_finalize/)"]
        Export["svg_to_pptx.py<br/>(DrawingML Compiler)"]
    end
    
    SvgOut --> Finalize --> Export
```

Sources: [AGENTS.md:18-34](), [skills/ppt-master/SKILL.md:23-57](), [skills/ppt-master/workflows/routing.md:1-20]()

---

## Role Summaries

### Strategist Role
The Strategist acts as the presentation architect, orchestrating a two-stage confirmation process (communication contract and template selection, followed by the full solution) [AGENTS.md:25-25](). It generates `design_spec.md` and `spec_lock.md`, which serve as the immutable blueprint for subsequent execution phases.
*   For details, see [Strategist Role](#4.2).

Sources: [AGENTS.md:20-25](), [skills/ppt-master/SKILL.md:47-47]()

### Image Generator and Searcher Roles
Activated conditionally when visual assets are required, these roles manage prompt optimization using the Unified Prompt Structure, resource status types (Pending/Existing/Placeholder), and web license tiers via `image_gen.py` and `image_search.py` [AGENTS.md:24-24]().
*   For details, see [Image Generator and Searcher Roles](#4.3).

Sources: [AGENTS.md:24-25](), [skills/ppt-master/SKILL.md:45-45]()

### Executor Roles
Executor variants (`executor-base`, `executor-structured`, `executor-chart`, etc.) construct the actual page SVGs adhering strictly to `spec_lock.md` and page rhythm tags [AGENTS.md:27-28](). They translate abstract design specs into concrete layout geometries, data visualizations, and tables.
*   For details, see [Executor Roles](#4.4).

Sources: [AGENTS.md:27-31](), [skills/ppt-master/SKILL.md:45-45]()

### Template Designer Role
Invoked via the `/create-template` workflow, the Template Designer extracts layout and brand assets from reference files using `pptx_template_import.py`, organizing workspaces under `templates/` for registration [AGENTS.md:37-37]().
*   For details, see [Template Designer Role](#4.5).

Sources: [AGENTS.md:37-37](), [skills/ppt-master/SKILL.md:49-49]()

---

## Technical Constraints and SVG Space

To bridge Natural Language Space with Code Entity Space, generated SVGs must comply with strict rendering rules and blacklists (such as prohibiting `mask` elements or `foreignObject` tags) before being compiled into editable DrawingML shapes [skills/ppt-master/references/shared-standards-core.md:1-50]().

### SVG to DrawingML Mapping Logic

```mermaid
graph LR
    subgraph "Natural Language & SVG Space"
        S_Path["<path d='...'>"]
        S_Rect["<rect rx='...'>"]
        S_Img["<image href='...'>"]
        S_Txt["<text> / <tspan>"]
        S_Icon["<use data-icon='...'>"]
    end

    subgraph "Python Toolchain"
        Final["finalize_svg.py<br/>[skills/ppt-master/scripts/svg_finalize/]"]
        Conv["svg_to_pptx.py<br/>[skills/ppt-master/scripts/svg_to_pptx/]"]
    end

    subgraph "DrawingML Code Entity Space"
        D_Cust["<a:custGeom>"]
        D_Prst["<a:prstGeom prst='roundRect'>"]
        D_Pic["<p:pic> (Image Element)"]
        D_Txt["<p:txBody> (Editable Text)"]
        D_Icon["<a:path> (Vector Icon)"]
    end

    S_Path --> Final
    S_Rect --> Final
    S_Img --> Final
    S_Txt --> Final
    S_Icon --> Final

    Final --> Conv
    Conv --> D_Cust
    Conv --> D_Prst
    Conv --> D_Pic
    Conv --> D_Txt
    Conv --> D_Icon
```

Sources: [skills/ppt-master/references/shared-standards-core.md:1-50](), [AGENTS.md:38-40]()

---

## Child Pages

- [Role Collaboration Protocol](#4.1) — Detail mandatory role switching, Global Execution Discipline rules, BLOCKING vs non-BLOCKING steps, GATE prerequisites, the spec_lock re-read requirement, and confirm-surface rules.
- [Strategist Role](#4.2) — Document strategist workflow, two-stage confirmation, design_spec.md, spec_lock.md, canvas formats, and Confirm UI integration.
- [Image Generator and Searcher Roles](#4.3) — Explain image generation triggers, Unified Prompt Structure, reference catalogs, resource status types, and license tiers.
- [Executor Roles](#4.4) — Document executor variants, page_rhythm tags, semantic-svg, topology-assembly, and template adherence rules.
- [Template Designer Role](#4.5) — Describe template creation workflows, reference extraction scripts, workspace outputs, and template registration.

---

