<!-- source: DeepWiki mcp.deepwiki.com · repo hugohe3/ppt-master · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/project-positioning.md](docs/project-positioning.md)
- [docs/what-is-ppt.md](docs/what-is-ppt.md)
- [docs/why-ppt-master.md](docs/why-ppt-master.md)
- [skills/ppt-master/SKILL.md](skills/ppt-master/SKILL.md)

</details>



## Purpose and Scope

This document provides a high-level technical introduction to PPT Master: its definition, problem domain, core architectural components, and primary workflows. PPT Master is an AI-driven presentation generation system that converts source documents, topics, images, or existing decks into natively editable DrawingML PPTX files (and videos) through multi-role collaboration and deterministic Python script pipelines [skills/ppt-master/SKILL.md:4-10](), [docs/project-positioning.md:13-17]().

Sources: [skills/ppt-master/SKILL.md:4-10](), [docs/project-positioning.md:13-17]()

## What is PPT Master

PPT Master operates as an AI-driven workflow ("skill") within agent-capable environments (such as Claude Code or Cursor) [skills/ppt-master/SKILL.md:4-10](). Unlike traditional tools that produce flattened slide images or basic text boxes, PPT Master compiles constrained 2D vector graphics into fully editable PowerPoint DrawingML objects [docs/why-ppt-master.md:21-41]().

The system accepts diverse inputs—including PDFs, DOCX files, URLs, Markdown files, raw topics, images, or existing `.pptx` decks—and routes them through specialized processing pipelines to deliver professional presentations [skills/ppt-master/SKILL.md:4-10](), [docs/project-positioning.md:13-17]().

Sources: [skills/ppt-master/SKILL.md:4-10](), [docs/why-ppt-master.md:21-41](), [docs/project-positioning.md:13-17]()

## Problem Domain

PPT Master resolves several fundamental bottlenecks in automated presentation generation:

1. **The "Flat Image" Limitation**: Many AI tools output static images or HTML screenshots. PPT Master leverages the architectural equivalence between absolute-coordinate SVG and DrawingML vectors, utilizing deterministic scripts to translate shapes, paths, gradients, and text directly into native Office Open XML elements [docs/why-ppt-master.md:21-41]().
2. **Logic Before Layout**: A compelling deck requires rigorous structural reasoning before visual styling [docs/project-positioning.md:27-31](). The Strategist role and supporting workflows settle the narrative mode (e.g., pyramid, narrative, briefing) and information hierarchy beforehand [docs/why-ppt-master.md:42-48]().
3. **Native Depth & Reusability**: Rather than pasting identical chrome across every slide, the system structures decks with real slide masters (`p:sldMaster`), layouts (`p:sldLayout`), and reusable Brand, Style, Layout, and Deck workspaces [skills/ppt-master/SKILL.md:4-6](), [docs/why-ppt-master.md:21-30]().
4. **Local Data Sovereignty**: All conversion, validation, generation, and packaging operations execute locally on the user's machine [docs/project-positioning.md:34-36]().

Sources: [docs/why-ppt-master.md:21-48](), [docs/project-positioning.md:27-36](), [skills/ppt-master/SKILL.md:4-6]()

## System Architecture & Data Flow

The system coordinates natural language intent with deterministic Python tool execution. The following diagrams bridge Natural Language Space to Code Entity Space.

### Diagram 1: Ingestion and Planning Space
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL1["'Convert this PDF document'"]
        NL2["'Plan the deck structure and narrative'"]
        NL3["'Configure project workspace'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE1["source_to_md.py"]
        CE2["Strategist_Role"]
        CE3["project_manager.py"]
    end

    subgraph StorageSpace["Project Workspace Storage"]
        FS1["projects/<project_name>/source.md"]
        FS2["projects/<project_name>/design_spec.md"]
        FS3["projects/<project_name>/spec_lock.md"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
    CE1 --> FS1
    CE2 --> FS2
    CE2 --> FS3
    CE3 --> FS1

    Sources: [skills/ppt-master/SKILL.md:25-51](), [docs/why-ppt-master.md:42-48]()
```

### Diagram 2: Execution and Export Pipeline Space
```mermaid
graph TB
    subgraph NaturalLanguageSpace2["Natural Language Space"]
        NL4["'Generate slide SVGs and images'"]
        NL5["'Finalize and clean SVG assets'"]
        NL6["'Export to native PPTX or video'"]
    end

    subgraph CodeEntitySpace2["Code Entity Space"]
        CE4["Executor_Roles"]
        CE5["finalize_svg.py"]
        CE6["svg_to_pptx.py"]
        CE7["powerpoint_video.py"]
    end

    subgraph StorageSpace2["Project Artifact Storage"]
        FS4["projects/<project_name>/svg_output/"]
        FS5["projects/<project_name>/svg_final/"]
        FS6["projects/<project_name>/export/deck.pptx"]
        FS7["projects/<project_name>//export/video.mp4"]
    end

    NL4 -.-> CE4
    NL5 -.-> CE5
    NL6 -.-> CE6
    NL6 -.-> CE7
    CE4 --> FS4
    FS4 --> CE5
    CE5 --> FS5
    FS5 --> CE6
    CE6 --> FS6
    FS5 --> CE7
    CE7 --> FS7

    Sources: [skills/ppt-master/SKILL.md:25-51](), [docs/why-ppt-master.md:21-41]()
```

Sources: [skills/ppt-master/SKILL.md:25-51](), [docs/why-ppt-master.md:21-48]()

## Core Capabilities

- **Multi-Role AI Collaboration**: Coordinates specialized roles—Strategist, Image Generator, Template Designer, and Executor variants—to handle planning, content structuring, visual asset creation, and SVG authoring [skills/ppt-master/SKILL.md:4-10]().
- **Robust SVG Post-Processing**: Automatically embeds icons, crops images, fixes aspect ratios, and packs self-contained assets via `finalize_svg.py` [docs/why-ppt-master.md:27-28]().
- **DrawingML Translation**: Compiles vector primitives into native PowerPoint objects, tables, charts, and equations through `svg_to_pptx.py` [docs/why-ppt-master.md:21-41]().
- **Advanced Multimedia**: Supports notes-to-audio synchronization (`notes_to_audio.py`) and automated PowerPoint-driven video production (`powerpoint_video.py`) [skills/ppt-master/SKILL.md:4-10]().

Sources: [skills/ppt-master/SKILL.md:4-10](), [docs/why-ppt-master.md:21-41]()

## Navigation
For detailed technical breakdowns, refer to the following documentation areas:
- **Architecture**: Core design, runtime routing, and prompt layering.
- **Roles**: Strategist, Image Generator, Executor variants, and Template Designer specifications.
- **Tools**: Complete Python script catalog (`skills/ppt-master/scripts/`).
- **Templates**: Design assets, brand libraries, charts, and icons (`skills/ppt-master/templates/`).
- **Workflows**: Practical end-to-end execution guides (Generate, Create Template, Edit Native).

Sources: [skills/ppt-master/SKILL.md:25-51]()

---

