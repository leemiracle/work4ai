<!-- source: DeepWiki mcp.deepwiki.com · repo hugohe3/ppt-master · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started.md](docs/getting-started.md)
- [requirements.txt](requirements.txt)
- [skills/.claude-plugin/plugin.json](skills/.claude-plugin/plugin.json)

</details>



This page provides a high-level technical overview of setting up the PPT Master environment, configuring project folders, and running your first AI-driven presentation generation. PPT Master bridges natural language prompts and document sources to natively editable DrawingML `.pptx` presentations and video outputs [skills/.claude-plugin/plugin.json:3-4]().

---

## 1. Installation and Directory Architecture

Before running the agent, you must maintain separation between the installed plugin skill directory, your working folder, and active project instances [docs/getting-started.md:20-29](). Dependencies are managed through `requirements.txt` referencing the core package [requirements.txt:1-13]().

- **Installed skill directory**: Contains `SKILL.md`, workflows, and python tools under `skills/ppt-master/` [docs/getting-started.md:26-26]().
- **Working folder**: A persistent directory opened in your agent host where projects are structured [docs/getting-started.md:27-27]().
- **Active project**: Initialized under `<working-folder>/projects/<generated-project-name>/` for each generation run [docs/getting-started.md:28-28]().

For detailed dependency installation, plugin/marketplace registration via `skills/.claude-plugin/plugin.json`, Windows-specific setups, and optional Node.js/Playwright extras, see [Installation and Platform Setup](#2.1).

Sources: [docs/getting-started.md:20-43](), [requirements.txt:1-13](), [skills/.claude-plugin/plugin.json:1-25]()

---

## 2. Environment Configuration Overview

PPT Master relies on environment variables for backends like image generation, TTS narration, and web search. Configuration is resolved via a local `.env` file copied from templates [docs/getting-started.md:1-83]().

For detailed resolution order, provider keys for image backends (`OPENAI_API_KEY`, etc.), and voice synthesis settings, see [Environment Configuration (.env)](#2.2).

Sources: [docs/getting-started.md:1-83]()

---

## 3. Project Initialization and Workflow Routes

By default, PPT Master executes **free design** from sources (PDF, DOCX, URL, Markdown) without requiring a template [docs/getting-started.md:46-48](). When matching a specific brand or communication style, you can leverage existing `.pptx` decks through two primary routes [docs/getting-started.md:50-56]().

```mermaid
graph TD
    UserReq["UserRequest"] --> RouteChoice{Route Selection}
    RouteChoice -->| "Edit Native PPTX" | EditRoute["projects/working_workspace/ (Edit Native)"]
    RouteChoice -->| "Create Template" | TemplateRoute["templates/design_spec.md (Create Template)"]
    RouteChoice -->| "Free Design" | FreeRoute["projects/generated-project/ (Free Generation)"]
    
    EditRoute --> PptxToSvg["pptx_to_svg.py"]
    TemplateRoute --> TemplateImport["pptx_template_import.py"]
    FreeRoute --> Strategist["Strategist Role (strategist.md)"]
```
Sources: [docs/getting-started.md:46-83]()

---

## 4. End-to-End Generation Pipeline

The generation lifecycle transitions user instructions from **Natural Language Space** down to **Code Entity Space** using specialized AI roles and Python scripts.

```mermaid
graph TD
    User["User (Natural Language)"] -->| "Input Sources" | Strategist["StrategistRole (strategist.md)"]
    Strategist -->| "Generate Spec" | Spec["design_spec.md / spec_lock.md"]
    
    Spec -->| "Read Spec" | Executor["ExecutorRole (executor-base.md)"]
    Executor -->| "Generate SVG" | RawSVG["svg_output/*.svg"]
    
    RawSVG -->| "Transform" | Finalizer["finalize_svg.py"]
    Finalizer -->| "Clean SVG" | FinalSVG["svg_final/*.svg"]
    
    FinalSVG -->| "Convert" | Converter["svg_to_pptx.py"]
    Converter -->| "Output Presentation" | Output["exports/*.pptx"]

    subgraph "Python Tool Space"
        Finalizer["finalize_svg.py"]
        Converter["svg_to_pptx.py"]
        ProjectMgr["project_manager.py"]
    end
```
Sources: [docs/getting-started.md:1-83]()

---

