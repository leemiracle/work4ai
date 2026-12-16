<!-- source: DeepWiki mcp.deepwiki.com · repo hugohe3/ppt-master · page 5 Tool Ecosystem · fetched 2026-11-19 -->

# Tool Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/technical-design.md](docs/technical-design.md)

</details>



The Tool Ecosystem comprises a comprehensive Python suite containing approximately 370 scripts located under `skills/ppt-master/scripts/` [AGENTS.md:1-44](). These utilities bridge the gap between raw natural language AI outputs and production-ready, natively editable DrawingML PowerPoint presentations (`.pptx`), audio tracks, and video files [docs/technical-design.md:1-11](). By enforcing strict compliance with the **Global Execution Discipline** and DrawingML compatibility standards, the tool suite handles everything from project lifecycle initialization to advanced SVG post-processing, quality assurance, and source conversion [docs/technical-design.md:11-37]().

This is a parent page providing a high-level architectural overview of the tool categories and their integration into workflow steps. For detailed technical specifications, implementation mechanics, and command arguments, refer to the child pages:
* **Project Lifecycle Tools** [Project Lifecycle Tools](#5.1) — Project initialization, source importing, specification validation, and project context management.
* **Quality Assurance Tools** [Quality Assurance Tools](#5.2) — SVG compliance verification, batch validation, visual reviews, and delivery checks.
* **SVG Processing Pipeline** [SVG Processing Pipeline](#5.3) — The 6-step SVG transformation pipeline managed by `finalize_svg.py` and its subpackages.
* **Export and Conversion Tools** [Export and Conversion Tools](#5.4) — DrawingML conversion, OOXML structure patching, animations, and transitions.
* **Source Conversion Tools** [Source Conversion Tools](#5.5) — Multi-format document ingestion into structured Markdown and conversion profiles.
* **Image Generation and Treatment Tools** [Image Generation and Treatment Tools](#5.6) — Multi-provider AI image generation, web search, image treatment, and watermark removal.
* **Audio Narration and Live Preview Tools** [Audio Narration and Live Preview Tools](#5.7) — Text-to-speech narration, synchronization, and the `svg_editor/server.py` live preview server.
* **Video Production Tools** [Video Production Tools](#5.8) — Motion planning, video sound mixing, subtitles, and MP4 rendering.
* **Visualization Recall and Chart Tools** [Visualization Recall and Chart Tools](#5.9) — Programmatic chart/table template lookup, semantic tables, and verification registries.

**Sources:** [AGENTS.md:1-44](), [docs/technical-design.md:1-37]()

---

## System Architecture: Natural Language to Code Entities

The tool suite acts as an automated translation layer between high-level human intent or source documentation and deterministic code structures like DrawingML shapes, SVG intermediate representations, and structured metadata.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_Source["User Source Material<br/>(PDF, DOCX, URL, Topic)"]
        AI_Roles["AI Execution Roles<br/>(Strategist, Executor)"]
    end

    subgraph CodeEntitySpace["Code Entity Space (scripts/)"]
        S2M["source_to_md.py"]
        PM["project_manager.py"]
        FS["finalize_svg.py"]
        QC["svg_quality_checker.py"]
        S2P["svg_to_pptx.py"]
    end

    subgraph ArtifactSpace["Artifact Space"]
        Markdown["Markdown + Profiles"]
        RawSVG["svg_output/*.svg"]
        FinalSVG["svg_final/*.svg"]
        PPTX["Project.pptx (DrawingML)"]
    end

    NL_Source -->|"raw document"| S2M
    S2M -->|"parsed md"| PM
    PM -->|"workspace init"| AI_Roles
    AI_Roles -->|"authoring"| RawSVG
    RawSVG -->|"pre-flight check"| QC
    QC -->|"pass"| FS
    FS -->|"normalized assets"| FinalSVG
    FinalSVG -->|"compile"| S2P
    S2P -->|"native output"| PPTX
```

**Sources:** [AGENTS.md:5-30](), [docs/technical-design.md:45-80]()

---

## Tool Categories and Workflow Integration

The tool suite is divided into functional categories that attach to specific workflow stages, ensuring that artifact generation follows deterministic paths [docs/technical-design.md:30-43]().

```mermaid
graph LR
    subgraph ToolCategories["Tool Categories"]
        LC[Project Lifecycle]
        SC[Source Conversion]
        SP[SVG Processing]
        QA[Quality Assurance]
        EX[Export & Conversion]
        MG[Image & Audio]
    end

    subgraph WorkflowStages["Workflow Execution"]
        W1[Source Intake]
        W2[Workspace Setup]
        W3[AI Authoring]
        W4[Validation & Finalize]
        W5[PPTX / MP4 Export]
    end

    SC --> W1
    LC --> W2
    MG --> W3
    SP --> W4
    QA --> W4
    EX --> W5
```

For detailed guides on how these tools operate within end-to-end workflows, see the child pages or workflow guides [AGENTS.md:20-34]().

**Sources:** [AGENTS.md:20-34](), [docs/technical-design.md:30-43]()

---

## Overview of Tool Sub-Topics

### 5.1. Project Lifecycle Tools
Encompasses workspace initialization, project validation, specification tracking, and metadata management [docs/technical-design.md:38-42](). Key entry points include `project_manager.py` for subcommands (`init`, `import-sources`, `validate`, `info`, `page-context`), helper modules under `project_management/`, `update_spec.py`, and project transcript logging [docs/technical-design.md:36-42](). For full details, see [Project Lifecycle Tools](#5.1).

**Sources:** [docs/technical-design.md:36-42]()

### 5.2. Quality Assurance Tools
Provides technical verification and linting across assets, ensuring strict adherence to the banned features blacklist and visual rubrics [docs/technical-design.md:34-35](). Tools include `svg_quality_checker.py`, `batch_validate.py`, `visual_review.py` (utilizing Playwright PNG rendering), `pptx_delivery_check.py`, and `prompt_audit.py`. This category also houses the test suite under `scripts/tests/` [AGENTS.md:44-45](). For full details, see [Quality Assurance Tools](#5.2).

**Sources:** [docs/technical-design.md:34-35](), [AGENTS.md:44-45]()

### 5.3. SVG Processing Pipeline
Transforms raw AI-generated SVG files into clean, PowerPoint-compatible assets through a deterministic transformation pipeline managed by `finalize_svg.py` and the `svg_finalize/` subpackage [docs/technical-design.md:13-26](). Steps include embedding icons, cropping and embedding images, fixing aspect ratios, flattening text, and converting rounded rectangles to paths [docs/technical-design.md:13-26](). For full details, see [SVG Processing Pipeline](#5.3).

**Sources:** [docs/technical-design.md:13-26]()

### 5.4. Export and Conversion Tools
Handles the translation of project-canonical SVG representations into native DrawingML PowerPoint structures (`.pptx`) via `svg_to_pptx.py` and related OOXML manipulation modules [docs/technical-design.md:35-36](). Also includes reverse conversion utilities (`pptx_to_svg.py`), animation configurators, and gradient/font embedders [docs/technical-design.md:35-36](). For full details, see [Export and Conversion Tools](#5.4).

**Sources:** [docs/technical-design.md:35-36]()

### 5.5. Source Conversion Tools
Dispatches source documents (PDF, DOCX, PPTX, Excel, and web links) through `source_to_md.py` and specialized converters to output clean Markdown paired with `conversion_profile.json` contracts [AGENTS.md:24](). For full details, see [Source Conversion Tools](#5.5).

**Sources:** [AGENTS.md:24]()

### 5.6. Image Generation and Treatment Tools
Manages multi-provider AI image generation (`image_gen.py`), web image searching (`image_search.py`), image treatment, watermarking removal, and LaTeX mathematical formula rendering (`latex_render.py`) [AGENTS.md:20-25](). For full details, see [Image Generation and Treatment Tools](#5.6).

**Sources:** [AGENTS.md:20-25]()

### 5.7. Audio Narration and Live Preview Tools
Powers text-to-speech audio generation (`notes_to_audio.py`), narration synchronization, and the `svg_editor/server.py` FastAPI/HTTP authoring preview server [AGENTS.md:33](). For full details, see [Audio Narration and Live Preview Tools](#5.7).

**Sources:** [AGENTS.md:33]()

### 5.8. Video Production Tools
Drives the video rendering pipeline using `video_motion_plan.py`, `powerpoint_video.py`, sound mixers, and subtitle generators to produce synchronized MP4 deliveries [AGENTS.md:29](). For full details, see [Video Production Tools](#5.8).

**Sources:** [AGENTS.md:29]()

### 5.9. Visualization Recall and Chart Tools
Provides programmatic lookup and schema validation for charts and tables via `visualization_recall.py`, `visualization_catalog.py`, and structured JSON indices [docs/technical-design.md:58-60](). For full details, see [Visualization Recall and Chart Tools](#5.9).

**Sources:** [docs/technical-design.md:58-60]()

---

## Common Command Quick Reference

Frequently invoked automation scripts across project workflows:

```bash
# Initialize a new project workspace
python3 skills/ppt-master/scripts/project_manager.py init my_project --format ppt169

# Convert source documents to Markdown
python3 skills/ppt-master/scripts/source_to_md.py input.pdf

# Post-process generated SVG assets
python3 skills/ppt-master/scripts/finalize_svg.py projects/my_project

# Export verified project to native DrawingML PPTX
python3 skills/ppt-master/scripts/svg_to_pptx.py projects/my_project
```

**Sources:** [AGENTS.md:5-12](), [docs/technical-design.md:75-80]()

---

