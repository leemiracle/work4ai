# Page: Overview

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

# Page: Getting Started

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

# Page: Installation and Platform Setup

# Installation and Platform Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.gitignore](.gitignore)
- [docs/windows-installation.md](docs/windows-installation.md)
- [requirements.txt](requirements.txt)
- [skills/.claude-plugin/plugin.json](skills/.claude-plugin/plugin.json)

</details>



This page details the platform requirements, dependency installation mechanisms, plugin marketplace configurations, Windows-specific setup procedures, and optional runtime extensions required to establish a fully functional execution environment for PPT Master.

---

## 1. Dependency Installation Architecture

PPT Master relies on Python 3.10+ as its core execution engine. Python dependencies are unified through a hierarchical requirements structure where the root-level configuration delegates directly to the skill-specific manifest.

The root `requirements.txt` file references the internal package requirements located inside the skill directory:

```text
-r skills/ppt-master/requirements.txt
```
*Sources: [.gitmodules]() (implied), [requirements.txt:1-13]()*

Installation is executed via standard Python package management tools:

```bash
pip install -r requirements.txt
```

This installs core document processing, XML manipulation, and text analysis libraries, including `python-pptx`, `PyMuPDF` (`fitz`), and various image/audio utility modules required by the toolchain.

*Sources: [requirements.txt:1-13](), [docs/windows-installation.md:59-69]()*

---

## 2. Plugin and Marketplace Installation

PPT Master integrates with AI agent platforms (such as Claude Code) via structured plugin manifests. The system defines two primary JSON manifests for distribution and discovery:

1. **Marketplace Registry Manifesto (`.claude-plugin/marketplace.json`)**: Defines plugin metadata, repository location, owner information, and the source subdirectory path for git-based plugin loading.
2. **Plugin Local Manifest (`skills/.claude-plugin/plugin.json`)**: Configures the local skill directory mapping, keywords, and description parameters for runtime execution.

### Plugin Marketplace Data Flow

```mermaid
graph TD
  A["User Request"] --> B["Marketplace Registry [.claude-plugin/marketplace.json]"]
  B --> C["Git Subdir Source [skills/]"]
  C --> D["Local Plugin Manifest [skills/.claude-plugin/plugin.json]"]
  D --> E["Skill Execution Environment"]

  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
```
*Sources: [.claude-plugin/marketplace.json:1-44](), [skills/.claude-plugin/plugin.json:1-25]()*

The marketplace configuration exposes the repository package via a `git-subdir` source type:

```json
{
  "name": "ppt-master",
  "source": {
    "source": "git-subdir",
    "url": "https://github.com/hugohe3/ppt-master.git",
    "path": "skills"
  }
}
```
*Sources: [.claude-plugin/marketplace.json:13-20]()*

---

## 3. Windows-Specific Setup and Platform Configuration

Windows environments require specific path configurations and package verification steps to ensure smooth execution of Python scripts and subprocess calls.

### Step-by-Step Windows Deployment

1. **Python Installation**: Install Python 3.10+ from python.org, ensuring the **"Add python.exe to PATH"** option is explicitly selected to prevent command-not-found exceptions in PowerShell [docs/windows-installation.md:11-28]().
2. **Repository Acquisition**: Clone the repository or download the source archive to a local path [docs/windows-installation.md:31-56]().
3. **Dependency Deployment**: Run the pip installation command within the repository root [docs/windows-installation.md:59-67]():
   ```powershell
   pip install -r requirements.txt
   ```
4. **Environment Verification**: Execute the verification command to check core bindings (`pptx` and `fitz`) [docs/windows-installation.md:74-78]():
   ```powershell
   python -c "import pptx; import fitz; print('All core dependencies OK')"
   ```

### Windows Execution Environment Mapping

```mermaid
graph TD
  A["PowerShell Shell"] --> B["Python 3.10+ Runtime [python.exe]"]
  B --> C["Pip Package Manager [pip]"]
  C --> D["Core Libraries [pptx, fitz]"]
  D --> E["Smoke Verification Script"]

  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
```
*Sources: [docs/windows-installation.md:11-80]()*

### Windows Troubleshooting & Edge Cases
* **Path Missing Error**: If `python` opens the Microsoft Store, re-run the Python installer to update environment variables or manually append the Python installation directory and `Scripts` subfolder to the system `Path` variable [docs/windows-installation.md:114-131]().
* **Execution Policy Errors**: If PowerShell blocks script execution, update the execution policy for the current user [docs/windows-installation.md:164-168]():
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  ```
* **Optional Enhancements**: Pandoc can be optionally installed for legacy document conversions (`.doc`, `.odt`, `.rtf`), though modern formats (`.docx`, `.html`, `.epub`, `.ipynb`) are parsed natively in Python [docs/windows-installation.md:106-109]().

*Sources: [docs/windows-installation.md:1-176]()*

---

## 4. Optional Node.js and Playwright Extras

While PPT Master is fundamentally a Python-driven generation pipeline, certain advanced features (such as headless visual review rendering and Model Context Protocol integrations) interact with external runtimes.

* **Playwright & Visual Reviews**: The visual review renderer (`visual_review.py`) generates project preview PNGs under `.preview/` and `.review/` directories within individual project folders [.-gitignore:95-97]().
* **Node.js Environment**: Node modules and package locks (`node_modules/`, `package-lock.json`, `yarn.lock`) are excluded from version control but may be utilized if local MCP servers or auxiliary web tooling are deployed [.-gitignore:150-156]().

*Sources: [.-gitignore:92-103](), [.-gitignore:150-156]()*

---

# Page: Environment Configuration (.env)

# Environment Configuration (.env)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [skills/ppt-master/.env.example](skills/ppt-master/.env.example)

</details>



## Purpose and Scope
This page documents the environment configuration system for PPT Master, detailing the exact resolution order of `.env` files, process environment precedence, and all available provider configuration keys for image generation backends, audio/TTS narration backends, and web image search utilities. The configuration contract ensures that python scripts under `skills/ppt-master/scripts/` (such as `image_gen.py`) correctly resolve runtime credentials without falling back on legacy, deprecated global parameters.

Sources: [.env.example:1-40](), [skills/ppt-master/.env.example:1-40]()

---

## Environment Variable Resolution Order

PPT Master evaluates configuration sources through a strict fallback hierarchy. When initialization scripts execute, they scan for environment configuration files in a specific sequence. **Only the first existing file encountered is read**, and keys are **not** merged across multiple `.env` files. 

Furthermore, current process environment variables take absolute precedence over any values defined inside `.env` files.

```mermaid
graph TD
    subgraph "File Search Order"
        S1["Current Working Directory: ./.env"] -->|NotFound| S2["Skill Install Directory: ~/.agents/skills/ppt-master/.env"]
        S2 -->|NotFound| S3["Repository Root: <repo-root>/.env"]
        S3 -->|NotFound| S4["User-Level Config: ~/.ppt-master/.env"]
    end
    subgraph "Code Entity Space"
        S1 --> E["image_gen.py Config Loader"]
        S2 --> E
        S3 --> E
        S4 --> E
        P["Process Environment Variables"] -->|Absolute Precedence| E
    end
```
*Figure 1: `.env` file resolution order and process environment precedence.*

Sources: [.env.example:5-20](), [skills/ppt-master/.env.example:5-20]()

---

## Core Configuration Parameters

The base execution environment relies on active backend selection and concurrency controls processed by image generation pipelines.

| Variable Name | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `IMAGE_BACKEND` | String | *Required* | Active generation backend (e.g., `openai`, `gemini`, `qwen`, `zhipu`, `volcengine`). [.env.example:21-24]() |
| `IMAGE_CONCURRENCY` | Integer | `3` | Maximum concurrent requests in `--manifest` batch mode. Auto-halves on rate limit down to a serial fallback of `1`. [.env.example:26-29]() |

> **Important Legacy Note:** Generic global variables such as `IMAGE_API_KEY`, `IMAGE_MODEL`, and `IMAGE_BASE_URL` are deprecated and no longer supported. Operators must use provider-specific configuration keys. [.env.example:34-39]()

Sources: [.env.example:21-40](), [skills/ppt-master/.env.example:21-40]()

---

## Image Generation Backends and Provider Keys

Each provider requires specific environment keys for authentication, model selection, and optional endpoint overrides.

```mermaid
graph TD
    subgraph "Configuration Namespace"
        B1["IMAGE_BACKEND=openai"]
        B2["IMAGE_BACKEND=gemini"]
        B3["IMAGE_BACKEND=qwen"]
        B4["IMAGE_BACKEND=volcengine"]
    end
    subgraph "Code Entity Space: image_backends/"
        B1 --> O["OpenAI Backend Handler"]
        B2 --> G["Gemini Backend Handler"]
        B3 --> Q["Qwen DashScope Handler"]
        B4 --> V["Volcengine Ark/LAS Handler"]
    end
```
*Figure 2: Backend dispatch mapping to code modules.*

### 1. OpenAI and Compatible Providers
* `OPENAI_API_KEY`: Authentication secret (`sk-...`) [.env.example:45]()
* `OPENAI_MODEL`: Model identifier (e.g., `gpt-image-2`, `chatgpt-image-latest`) [.env.example:46-48]()
* `OPENAI_BASE_URL`: Custom API endpoint (e.g., local proxies or third-party relays) [.env.example:49]()
* Compatibility Knobs: `OPENAI_SIZE_PRESET`, `OPENAI_RESPONSE_FORMAT`, `OPENAI_QUALITY`, `OPENAI_OUTPUT_FORMAT`, `OPENAI_OUTPUT_COMPRESSION`, `OPENAI_BACKGROUND`, `OPENAI_MODERATION`, `OPENAI_INPUT_FIDELITY` [.env.example:50-71]()

### 2. Gemini Backend
* `GEMINI_API_KEY`: API credential for Google Gemini services [.env.example:77]()
* `GEMINI_MODEL`: Model deployment identifier (e.g., `gemini-nano-banana-2.1`) [.env.example:78]()
* `GEMINI_BASE_URL`: Alternative proxy endpoint [.env.example:79]()

### 3. MiniMax Backend
* `MINIMAX_API_KEY`: Authentication token [.env.example:85]()
* `MINIMAX_MODEL`: Model name (`image-01`) [.env.example:86]()
* `MINIMAX_BASE_URL`: Endpoint URL (supports domestic `https://api.minimaxi.com/v1/image_generation` or overseas `https://api.minimax.io/v1/image_generation`) [.env.example:87-90]()

### 4. Qwen (DashScope) Backend
* `QWEN_API_KEY`: Alibaba DashScope API key [.env.example:96]()
* `QWEN_MODEL`: Model identifier (`qwen-image-2.0-pro`) [.env.example:97]()
* `QWEN_BASE_URL`: DashScope multimodal endpoint [.env.example:98]()

### 5. Zhipu Backend
* `ZHIPU_API_KEY`: Zhipu open platform key [.env.example:104]()
* `ZHIPU_MODEL`: Model specifier (`glm-image`) [.env.example:105]()
* `ZHIPU_BASE_URL`: PaaS v4 generations endpoint [.env.example:106]()

### 6. Volcengine Backend
* `LAS_API_KEY`: Volcengine / Ark key [.env.example:112]()
* `VOLCENGINE_MODEL`: Model string (`doubao-seedream-4-5-251128`) [.env.example:113]()
* `VOLCENGINE_BASE_URL`: Operator LAS or Ark base URL [.env.example:114-116]()

### 7. Tencent Cloud TokenHub Backend
* `TENCENT_API_KEY` (or alternative `TOKENHUB_API_KEY`): TokenHub credential [.env.example:122-123]()
* `TENCENT_MODEL`: Model identifier (`hy-image-v3`, `seedream-image-v5.0-pro`) [.env.example:124]()
* `TENCENT_BASE_URL`: TokenHub domestic or international endpoint [.env.example:125-126]()
* Provider-specific flags: `TENCENT_REVISE`, `TENCENT_WATERMARK`, `TENCENT_OUTPUT_FORMAT` [.env.example:129-131]()

### 8. Extended and Experimental Backends
Additional providers supported in `skills/ppt-master/.env.example` include Stability AI (`STABILITY_API_KEY`), Black Forest Labs (`BFL_API_KEY`), Ideogram (`IDEOGRAM_API_KEY`), SiliconFlow (`SILICONFLOW_API_KEY`), Fal (`FAL_KEY`), and Replicate (`REPLICATE_API_TOKEN`).

Sources: [.env.example:41-167](), [skills/ppt-master/.env.example:41-243]()

---

## Audio Narration (TTS) and Web Image Search Configuration

In addition to image generation, runtime scripts managing text-to-speech audio rendering (`notes_to_audio.py`) and web-based image asset retrieval (`image_search.py`) rely on environment variables for external provider connectivity.

* **TTS Backends (`tts_backends/`)**: Default execution utilizes local `edge-tts` models which require no API keys. Cloud-based TTS integrations check for provider-specific credentials (such as Azure or ElevenLabs keys) injected directly via the active process environment or fallback `.env` records.
* **Web Image Search (`image_search.py`)**: Web search routines query upstream search APIs. Configuration keys governing rate limits, search engine identifiers, and proxy configurations follow the exact same fallback resolution order defined in section 2.

Sources: [.env.example:5-20](), [skills/ppt-master/.env.example:5-20]()

---

# Page: System Architecture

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

# Page: Route Selection and Workflow Dispatch

# Route Selection and Workflow Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [skills/ppt-master/SKILL.md](skills/ppt-master/SKILL.md)

</details>



This page documents the deterministic routing system used by PPT Master to select the appropriate execution path for any given user request. The system ensures that requests are dispatched across the three mutually exclusive top-level artifact routes, specialized generation profiles, or direct native workflows based on preconditions, mutation models, and output stability requirements.

---

## The Three Mutually Exclusive Top-Level Routes

The routing architecture defines three mutually exclusive top-level artifact routes. Once a route is selected via the routing authority, execution must strictly follow that path without switching between competing top-level runtimes.

| Top-Level Route | Primary Authority | Description & Mutation Model |
| :--- | :--- | :--- |
| **Generate PPTX** | `[skills/ppt-master/workflows/generate-pptx.md]()` | Generates a new presentation from source material or topics. Dispatches either through the Default Strategist-led runtime (with interactive confirmation gates) or specialized profiles. |
| **Create Template** | `[skills/ppt-master/workflows/create-template.md]()` | Builds reusable Brand, Style, Layout, or Deck workspaces from external assets, documents, or reference files. |
| **Edit Native PPTX** | `[skills/ppt-master/workflows/edit-native-pptx.md]()` | Performs targeted edits, adds notes/narration/transitions, or reconstructs specific pages of an existing PPTX deck using a roundtrip workspace (`pptx_to_svg.py --roundtrip`). Unchanged slides are preserved byte-for-byte (`rebuilt=0`). |

**Sources:** `[AGENTS.md:20-27](), [skills/ppt-master/SKILL.md:36-51]()`

---

## Generation Profiles and Sub-Routes

Within the **Generate PPTX** top-level route, the system supports specialized generation profiles that modify runtime behavior:

*   **Quick Generate (`quick-generate.md`):** Designed for speed or explicit fast intent. It bypasses the Strategist role, confirmation gates, and `spec_lock.md` generation, allowing direct hand-authoring of `svg_output/` followed by a lockless final checker. `[skills/ppt-master/workflows/profiles/quick-generate.md:1-20]()`
*   **Beautify PPTX (`beautify-pptx.md`):** A strict 1:1 re-layout profile for an existing deck. If explicit quick intent is provided, it uses the Quick runtime; otherwise, it operates under Default mode. Any structural splits, merges, drops, or reorders disable Beautify and revert to ordinary generation. `[AGENTS.md:30-30](), [skills/ppt-master/SKILL.md:46-46]()`
*   **Image-to-PPTX (`image-to-pptx.md`):** A Codex-supported, Quick-only profile for page-image reconstruction. It normalizes input page frames (one frame per slide), restores text natively, reconstructs low-resolution graphics, and derives registered clean-base/scene layers. `[AGENTS.md:31-31](), [skills/ppt-master/SKILL.md:45-45]()`

**Sources:** `[AGENTS.md:20-32](), [skills/ppt-master/SKILL.md:43-50]()`

---

## Workflow Dispatch Architecture

The dispatch system bridges natural language requests to concrete code entities, scripts, and AI roles.

### Natural Language to Code Entity Mapping

**Intent Dispatch Diagram**
```mermaid
graph TD
    UserIntent[""User Intent / Natural Language Space""] -- "Read routing.md" --> Router[""skills/ppt-master/workflows/routing.md Router""]
    
    Router -- "Generate PPTX" --> GenRoute[""workflows/generate-pptx.md""]
    Router -- "Create Template" --> TplRoute[""workflows/create-template.md""]
    Router -- "Edit Native PPTX" --> EditRoute[""workflows/edit-native-pptx.md""]

    subgraph ""Code Entity Space: Profiles & Stages""
        GenRoute --> QuickProf[""workflows/profiles/quick-generate.md""]
        GenRoute --> BeautifyProf[""workflows/profiles/beautify-pptx.md""]
        GenRoute --> ImageProf[""workflows/profiles/image-to-pptx.md""]
        GenRoute --> TopicStage[""workflows/stages/topic-research.md""]
    end

    subgraph ""Code Entity Space: Execution Core""
        GenRoute --> Strategist[""Strategist Role & scripts/project_manager.py""]
        Strategist --> SpecLock[""spec_lock.md & design_spec.md""]
        SpecLock --> Executor[""executor-base.md & scripts/finalize_svg.py""]
    end
```
**Sources:** `[skills/ppt-master/SKILL.md:23-51](), [AGENTS.md:20-38]()`

---

## Workflow Preconditions, Mutation Models, and Registry

Each workflow enforces strict preconditions and relies on the workflow registry (`index.md`) for discovery and sequencing.

### Mandatory Preconditions and Mutation Models

| Workflow / Profile | Entry Precondition | Primary Dispatch Script / Role |
| :--- | :--- | :--- |
| **Generate PPTX (Default)** | Source intake processed via `source_to_md.py`. | `project_manager.py`, Strategist, Executor |
| **Quick Generate** | Explicit quick intent or profile flag. | Direct execution (`quick-generate.md`) |
| **Image-to-PPTX** | Normalized page frame images (1 frame = 1 slide). | Codex-supported Quick runtime |
| **Create Template** | Brief (ID, Kind, Tone) or reference assets. | `pptx_template_import.py`, Template_Designer |
| **Edit Native PPTX** | Existing `.pptx` file with target enhancement/edit need. | `pptx_to_svg.py --roundtrip` |

**Sources:** `[AGENTS.md:26-38](), [skills/ppt-master/SKILL.md:61-70]()`

---

## Supporting Stages and Governance / Failure Recovery

Workflows can conditionally invoke supporting stages such as `topic-research.md`, `visual-review.md`, `customize-animations.md`, and `generate-audio.md`. 

### Governance and Failure Recovery (`governance/failure-recovery.md`)
*   **Integrity Gate:** `attribution_guard.py` must be executed before starting any task. A non-zero exit code halts the skill immediately. `[skills/ppt-master/SKILL.md:33-35]()`
*   **Owning-Source Repair:** Validation failures in generated artifacts (such as those caught by `svg_quality_checker.py`) require repairing the owning source or specification file rather than applying silent downstream patches. `[AGENTS.md:44-45]()`
*   **Blocking Gates:** At every `⛔ BLOCKING` checkpoint defined in workflows, execution pauses for user confirmation. Speculative execution past an unconfirmed gate is prohibited. `[AGENTS.md:35-41]()`

**Sources:** `[skills/ppt-master/SKILL.md:27-35](), [AGENTS.md:35-45]()`

---

## Data Flow and Code Entity Association

This diagram maps conceptual data flow stages to the actual file-system artifacts and processing scripts.

**Data Flow to Code Entity Mapping**
```mermaid
graph LR
    subgraph ""Intake & Source Space""
        Input[""Raw Source Material""] -- "scripts/source_to_md.py" --> MD[""sources/*.md""]
        MD -- "scripts/project_manager.py init" --> Proj[""Project Workspace Root""]
    end

    subgraph ""Routing & Dispatch""
        Proj -- "workflows/routing.md" --> Route{""Top-Level Route?""}
        Route -- "Generate" --> Strat[""Strategist & Stage 1/2""]
        Route -- "Create Template" --> TplDesigner[""Template_Designer Role""]
        Route -- "Edit Native" --> Roundtrip[""scripts/pptx_to_svg.py --roundtrip""]
    end

    subgraph ""Output Delivery""
        Strat --> FinalSVG[""svg_output/ -> svg_final/""]
        FinalSVG -- "scripts/svg_to_pptx.py" --> Export[""exports/*.pptx""]
        Roundtrip --> RebuiltPPTX[""exports/ (rebuilt=0)""]
    end
```
**Sources:** `[skills/ppt-master/SKILL.md:23-57](), [AGENTS.md:7-16]()`

---

# Page: Prompt Layering and Artifact Ownership

# Prompt Layering and Artifact Ownership

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rules/ownership.md](docs/rules/ownership.md)
- [docs/rules/prompt-layers.md](docs/rules/prompt-layers.md)
- [docs/rules/rule-owners.md](docs/rules/rule-owners.md)
- [skills/ppt-master/SKILL.md](skills/ppt-master/SKILL.md)

</details>



## Purpose and Scope

This page specifies the architectural design of prompt layering, content classification, and decision ownership governing the PPT Master runtime. Per `[docs/rules/prompt-layers.md]()` and `[docs/rules/ownership.md]()`, instructions are partitioned to minimize context pollution, enforce single-source-of-truth semantics, and respect strict token-budget constraints defined in `[scripts/prompt_audit_manifest.json]()`. 

---

## Prompt Layer Hierarchy

The execution engine structures prompt files hierarchically, moving from high-level routing to granular runtime references and procedural steps. The root orchestrator `[skills/ppt-master/SKILL.md]()` establishes the entry point and mandatory load sequence, dispatching control to route-specific workflows under `[workflows/routing.md]()`.

```mermaid
graph TD
    A["SKILL.md"] --> B["workflows/routing.md"]
    B --> C["workflows/generate-pptx.md"]
    B --> D["workflows/create-template.md"]
    B --> E["workflows/edit-native-pptx.md"]
    C --> F["references/strategist.md"]
    C --> G["references/executor-base.md"]
    G --> H["scripts/prompt_audit_manifest.json"]
```
*Sources: [skills/ppt-master/SKILL.md:25-58](), [docs/rules/prompt-layers.md:26-32](), [docs/rules/ownership.md:43-51]()*

---

## The Four Content Kinds

Prompt files under `skills/ppt-master/references/`, `workflows/`, and `templates/` segregate text into four distinct operational kinds, avoiding redundancy and context bloat.

| Kind | Functional Test | Storage Location | Example |
|---|---|---|---|
| **Craft** | Changing it alters visual output or semantic tone | The prompt file of the phase making the decision | Visual Job Router, elevation rules, overlay recipes, cover/closing patterns |
| **Contract** | Canonical syntax forms and boundary conditions outside tool enforcement | Alongside the craft using it, as a single line or entry | XML effect examples, gradient stroke requirements, mutual exclusions |
| **Procedure** | Sequential steps, commands, gates, or checkpoints executed rather than judged | Route authorities and stage runbooks | `project_manager.py init` execution sequence, confirm-server lifecycle |
| **Tool Documentation** | Exporters, converters, and normalizer behaviors | `skills/ppt-master/scripts/docs/` (excluded from prompt context) | DrawingML numeric ranges, closed transform grammars, sidecar schemas |

**Hard Rule — Enforced Grammar Isolation**: Rules already validated by `svg_quality_checker.py` or `svg_to_pptx` preflight logic require no prose in prompt files beyond their canonical form.

*Sources: [docs/rules/prompt-layers.md:9-18]()*

---

## Decision Ownership Tiers

Prompt instructions and generated outputs are bound by strict decision ownership tiers, preventing role bleed between planning and execution.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["UserSuppliedFacts"] --> B["StrategistPlan"]
      B --> C["ExecutorRealization"]
    end
    subgraph "CodeEntitySpace"
      D["references/strategist.md"] --> E["templates/design_spec_reference.md"]
      E --> F["references/executor-base.md"]
      F --> G["scripts/prompt_audit_manifest.json"]
    end
```
*Sources: [docs/rules/ownership.md:1-13](), [docs/rules/prompt-layers.md:26-32]()*

| Tier | Evaluation Criteria | Examples | Governing Contract |
|---|---|---|---|
| **Plan-only** | Requires a pre-existing project file; spans the entire roster; derived from source semantics | Contract, canvas dimensions, page count, roster order, `page_rhythm`, identity anchors, resources | Execution never reopens or modifies plan-only fields; structural mismatches require upstream reversion |
| **Execution-only** | Judged strictly against canvas objects | Carrier mix, native geometry, composition coordinates, spacing hierarchy, rendering treatment | Plan files contain zero execution details or coordinate math |
| **Reference (Grey Zone)** | Flexible starting sketch; adjustable without upstream repair | Macro focus, motif continuity, cover layout, chart/table family, image patterns | Unbound by default; binds *only* when explicitly flagged with `(binding)` |

**Hard Rule — One Owner, Pointers Elsewhere**: Every cross-file rule is stated in full in exactly one owning file. All other files implement pointers referencing the section, avoiding paraphrases that cause token drift (`[docs/rules/prompt-layers.md:49-50](), [docs/rules/rule-owners.md:1-4]()`).

*Sources: [docs/rules/ownership.md:14-22](), [docs/rules/prompt-layers.md:49-50](), [docs/rules/rule-owners.md:1-4]()*

---

## Token-Budget Constraints and Core Volume Ceilings

To prevent context dilution during agent runs, the codebase enforces rigid sizing caps on core prompt sets. 

1. **Core Volume Ceiling**: Measured against the `v2.13.0` baseline, an Executor-phase core of roughly 1,300 lines (spanning `references/executor-base.md` and shared standards) yields higher-quality visual output than bloated 4,000-line monolithic bundles (`[docs/rules/ownership.md:43-48]()`).
2. **Conditional Module Loading**: The always-read core retains recall indices of all deeper modules (advanced effects, native shape authoring, topology assembly, animation, audio, charts, tables). Detailed module specifications are loaded dynamically *only* when an observable trigger evaluates to true across the roster before P01, or when a page encounters an unforeseen capability (`[docs/rules/ownership.md:29-41](), [docs/rules/prompt-layers.md:51]()`).
3. **Audit Manifest**: Token footprints and load sets are audited via `[scripts/prompt_audit_manifest.json]()` to ensure compliance with prompt layer budgets (`[docs/rules/ownership.md:50-57]()`).

*Sources: [docs/rules/ownership.md:29-57](), [docs/rules/prompt-layers.md:51]()*

---

# Page: AI Role System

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

# Page: Role Collaboration Protocol

# Role Collaboration Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [skills/ppt-master/SKILL.md](skills/ppt-master/SKILL.md)

</details>



## Purpose and Scope

This document specifies the mandatory coordination protocols governing AI role interactions, execution discipline, synchronization barriers, and confirmation mechanisms in the PPT Master system. The protocol enforces a strict serial pipeline where bundling, parallelizing, or bypassing workflow stages is prohibited [skills/ppt-master/AGENTS.md:5-16](). 

The collaboration architecture coordinates specialized roles—including the Strategist, Image Generator, Executor variants, and Template Designer—ensuring they operate within strict boundaries while sharing a synchronized project state via `design_spec.md`, `spec_lock.md`, and the underlying toolchain.

Sources: `skills/ppt-master/SKILL.md:1-51]`, `skills/ppt-master/AGENTS.md:1-35]()

---

## Global Execution Discipline

The system operates under mandatory execution rules enforced across all agent loops and runtime authorities:

1. **Serial Integrity**: Steps must be executed sequentially; skipping or bundling initialization, planning, and execution phases is forbidden [skills/ppt-master/AGENTS.md:5-16]().
2. **Role Identity & Mandatory Reads**: Before assuming a role, the agent must read its respective definition file using `view_file` [skills/ppt-master/SKILL.md:25-42]().
3. **Context Locking**: Once generated and confirmed, `spec_lock.md` serves as the immutable source of truth for all spatial, color, and typographical parameters [skills/ppt-master/AGENTS.md:56-57]().
4. **No Batching**: SVG generation in the Executor stage must be continuous and sequential (page-by-page), never batched across multiple pages simultaneously [skills/ppt-master/AGENTS.md:82-87]().
5. **Direct Authoring**: The primary agent must perform SVG generation directly within the project context; delegating to unmonitored sub-agents is prohibited [skills/ppt-master/AGENTS.md:48-51]().
6. **Tool-First Lifecycle**: Project initialization, validation, and post-processing must use designated Python scripts (`project_manager.py`, `finalize_svg.py`, `svg_quality_checker.py`) rather than manual file manipulation [skills/ppt-master/AGENTS.md:48-51]().
7. **Quality Gates**: Quality verification scripts (`svg_quality_checker.py`) must be executed at specific milestones (first-page and final-page) [skills/ppt-master/AGENTS.md:83-86]().
8. **Isolated Output Paths**: Intermediate files reside in `svg_output/`, while final deployable artifacts are produced in `svg_final/` via the post-processing pipeline [skills/ppt-master/AGENTS.md:82-87]().

Sources: `skills/ppt-master/SKILL.md:25-57]`, `skills/ppt-master/AGENTS.md:5-87]()

---

## Mandatory Role Switching Protocol

Role transitions require a strict three-step sequence to synchronize internal agent states with the active runtime authority:
1. **Read Role Definition**: Load the markdown file corresponding to the target role [skills/ppt-master/SKILL.md:25-42]().
2. **Output Transition Marker**: Emit the standard role transition banner and task context [skills/ppt-master/AGENTS.md:5-15]().
3. **Execute Role Tasks**: Proceed with the specific role workflow [skills/ppt-master/AGENTS.md:18-38]().

### Role Definition Mapping

| Role Transition | Required File Path | Activation Condition |
|-----------------|---------------------|----------------------|
| Strategy Planning | `skills/ppt-master/workflows/generate-pptx.md` | User initiates presentation generation |
| Image Generation | `skills/ppt-master/workflows/stages/web-image-review.md` | Image generation or search triggered |
| General Executor | `skills/ppt-master/workflows/generate-pptx.md` | Style A execution selected |
| Template Design | `skills/ppt-master/workflows/create-template.md` | `/create-template` workflow invoked |

Sources: `skills/ppt-master/SKILL.md:25-51]`, `skills/ppt-master/AGENTS.md:18-38]()

---

## Role Collaboration State Machine

This diagram bridges natural language role transitions to code and workflow entities within the repository.

```mermaid
stateDiagram-v2
    direction TB
    [*] --> RouteSelection["routing.md"]
    RouteSelection --> StrategistExec["generate-pptx.md"] : "Default Route"
    
    subgraph "Strategist_Phase"
        StrategistExec --> ConfirmServer["confirm_ui/server.py"]
        ConfirmServer --> SpecLock["spec_lock.md"]
    end
    
    SpecLock --> ImageDecision["Image_Module"]
    ImageDecision --> ImageGen["image_gen.py"] : "AI Generation"
    ImageDecision --> ExecutorRouter ["Executor_Routing"] : "No AI Gen"
    ImageGen --> ExecutorRouter
    
    subgraph "Executor_Phase"
        ExecutorRouter --> PageAuth["svg_output/page01.svg"]
        PageAuth --> QualityCheck["svg_quality_checker.py"]
        QualityCheck --> SequentialAuth["Sequential_Pages"]
    end
    
    SequentialAuth --> Finalizer["finalize_svg.py"]
    Finalizer --> Export["svg_to_pptx.py"]
    Export --> [*]
```

Sources: `skills/ppt-master/SKILL.md:25-51]`, `skills/ppt-master/AGENTS.md:18-87]()

---

## BLOCKING vs Non-BLOCKING Steps and GATE Prerequisites

The protocol enforces synchronization barriers between workflow stages.

```mermaid
graph TD
    subgraph "Gate_Prerequisites"
        A["Step_1_Intake"] --> B{"Gate_1_Strategist"}
        B -- "Missing Spec" --> B1["Block: Run Confirm UI"]
        B -- "Confirmed" --> C["Step_4_Images"]
        C --> D{"Gate_2_Image_Generation"}
        D -- "AI Gen Selected" --> D1["BLOCKING: image_gen.py"]
        D -- "Ready / Skipped" --> E["Step_6_Executor"]
        E --> F{"Gate_3_Quality_Check"}
        F -- "Non-zero exit" --> F1["BLOCKING: Repair SVG"]
        F -- "Pass" --> G["Post_Processing"]
    end
```

### GATE Definitions
- **GATE 1 (Strategist Checkpoint)**: Requires successful completion of the communication contract and template selection, outputting `design_spec.md` and `spec_lock.md` [skills/ppt-master/AGENTS.md:25-27]().
- **GATE 2 (Image Generation — BLOCKING)**: When AI image generation is selected, execution pauses until `image_gen.py` finishes populating the project's image assets directory [skills/ppt-master/AGENTS.md:20-25]().
- **GATE 3 (Quality Gate)**: `svg_quality_checker.py` must return exit code 0 during first-page and final-page checkpoints before unlocking downstream transformation tools [skills/ppt-master/AGENTS.md:83-86]().

Sources: `skills/ppt-master/SKILL.md:100-110]`, `skills/ppt-master/AGENTS.md:20-87]()

---

## `spec_lock` Re-Read Requirement and Confirm-Surface Rules

### `spec_lock.md` Synchronization
Before rendering any visual assets or SVG code, the Executor must re-read `spec_lock.md`. This locks the color palette, typography scales, canvas dimensions, and page rhythm parameters, ensuring visual continuity across all generated slides [skills/ppt-master/AGENTS.md:5-16]().

### Confirm-Surface Contract (`references/confirm-surface.md`)
User interactions, choices, and parameter confirmations are governed by the contract specified in `skills/ppt-master/references/confirm-surface.md`. It defines:
- The exact payload structure sent to `confirm_ui/server.py`.
- Mandatory confirmation checkpoints (such as the communication contract and template selection).
- Fallback text-based prompt interactions when the interactive web UI server is bypassed or unavailable.

Sources: `skills/ppt-master/AGENTS.md:5-25]`, `skills/ppt-master/SKILL.md:25-51]()

---

# Page: Strategist Role

# Strategist Role

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/technical-design.md](docs/technical-design.md)
- [skills/ppt-master/SKILL.md](skills/ppt-master/SKILL.md)

</details>



This document describes the Strategist role, the first AI role in the PPT Master generation pipeline. The Strategist is responsible for content analysis, design planning, and producing the Design Specification (`design_spec.md`) and Execution Lock (`spec_lock.md`) that constrain all downstream generation.

---

## Purpose and Scope

The Strategist role serves as the entry point and planning authority for all content generation workflows [AGENTS.md:20-22](). Its primary responsibility is to perform the **Two-Stage Confirmation** interactive process with the user, analyze source content, and produce comprehensive specifications that serve as the contract between planning and execution phases.

The Strategist does not generate raw SVG code. Instead, it produces planning documents, catalog selections, and resource mappings consumed by downstream roles (Image Generator, Executors) [AGENTS.md:20-22]().

Sources: [AGENTS.md:20-22](), [skills/ppt-master/SKILL.md:47-48]()

---

## Role Position in Workflow

The Strategist occupies the first position in the AI role pipeline. It is a mandatory role that must execute before any other generation activity, unless using explicit quick profiles (such as `quick-generate.md` or `image-to-pptx.md`) which bypass separate planning and confirmation [AGENTS.md:20-22]().

### Workflow Entry Point and Code Mapping

The diagram below illustrates how natural language input transitions through the Strategist role into concrete code entities and file specifications.

Title: "Strategist_Interaction_And_Artifact_Flow"
```mermaid
flowchart TD
    subgraph "Natural_Language_Space"
    Input["SourceDocument (PDF/DOCX/MD/URL)"]
    User["UserInteraction"]
    end

    subgraph "Strategist_Role_Entity"
    Stage1["Stage1:CommunicationContract"]
    Stage2["Stage2:FullSolutionProduction"]
    Analysis["ContentDeconstruction"]
    Template["TemplateCandidateSelection"]
    end

    subgraph "Code_Entity_Space"
    SpecMD["design_spec.md"]
    SpecLock["spec_lock.md"]
    ProjectDir["projects/<project_name>/"]
    ConfirmUI["skills/ppt-master/confirm_ui/server.py"]
    end

    Input --> Stage1
    User <--> ConfirmUI
    ConfirmUI --> Stage1
    Stage1 --> Stage2
    Stage2 --> Analysis
    Analysis --> Template
    Template --> SpecMD
    Template --> SpecLock
    SpecMD --> ProjectDir
    SpecLock --> ProjectDir
```

Sources: [AGENTS.md:25-25](), [skills/ppt-master/SKILL.md:63-65]()

---

## Two-Stage Confirmation and Reference Files

The Strategist operates under core reference documents (`strategist.md`, `strategist-template.md`, `strategist-image.md`, and `plan-core.md`) implementing a two-stage confirmation protocol to ensure user alignment before high-cost generation begins.

### Stage 1: Communication Contract & Template Choice
In Stage 1, the Strategist confirms the communication method, target audience, page count range, and design direction. This includes selecting template candidates from the `brands/`, `styles/`, `layouts/`, or `decks/` catalogs. Selected workspaces are validated and installed only after this stage is confirmed [AGENTS.md:25-25]().

### Stage 2: Full Solution Production
Once the direction and templates are locked, Stage 2 produces the full design solution, including the specific content outline, image strategies, visualization mappings, and page rhythm assignments.

| # | Confirmation Item | Type | Purpose | Output Format |
|---|-------------------|------|---------|---------------|
| 1 | Canvas Format | Selection | Determine output dimensions | Format ID (`ppt169`, `ppt43`, etc.) |
| 2 | Page Count Range | Range | Scope content decomposition | Integer range (e.g., 12-16) |
| 3 | Target Audience | Analysis | Inform tone and complexity | Audience description |
| 4 | Design Style | Selection | Choose executor variant / visual style | Style ID (General / Consultant / MBB) |
| 5 | Color Scheme | Design | Define visual palette | 8-role HEX color values |
| 6 | Icon Method | Selection | Determine icon integration | Library ID (`tabler-outline`, `chunk`, etc.) |
| 7 | Image Usage | Selection | Activate Image Generator | AI Gen / User / Placeholder |
| 8 | Language | Selection | Determine output language | English / Chinese / etc. |

Sources: [AGENTS.md:25-25](), [skills/ppt-master/SKILL.md:73-75]()

---

## Confirm UI Server (`confirm_ui/server.py`)

The confirmation process is facilitated by a browser-based interactive stage hosted via `skills/ppt-master/confirm_ui/server.py`. This ensures the user has granular control over the Strategist's generated plan.

### Three-Stage Contract Data Flow
The `confirm_ui` system operates on a file-backed exchange contract:
1. **recommendations.json**: The Strategist generates initial suggestions for all confirmation items based on source analysis.
2. **Interactive Session**: The `confirm_ui/server.py` script hosts a local server where the user reviews and modifies recommendations.
3. **result.json**: Once confirmed, final selections are serialized to disk, triggering the generation of `design_spec.md` and `spec_lock.md`.

Title: "Confirm_UI_Data_Flow"
```mermaid
sequenceDiagram
    participant U as User
    participant S as Strategist (AI)
    participant CUI as confirm_ui/server.py
    participant FS as File System

    U->>S: Provide Source Input
    S->>FS: Write recommendations.json
    S->>CUI: Start Confirm UI Server
    CUI->>U: Render Browser Interface
    U->>CUI: Modify/Confirm Selections
    CUI->>FS: Write result.json
    CUI->>S: Signal Confirmation Complete
    S->>FS: Generate design_spec.md & spec_lock.md
```

Sources: [AGENTS.md:25-25](), [skills/ppt-master/SKILL.md:64-64]()

---

## Catalogs: Modes and Visual Styles

The Strategist selects from standardized template and style catalogs stored under `skills/ppt-master/templates/` to ensure consistency across presentation types.

### Modes Catalog (`skills/ppt-master/references/modes/`)
Defines the communication framework and argumentation style:
- **Academic-Research**: High precision, evidence-heavy, structured citations.
- **Consulting-Decision**: Structured for executive decision making, pyra-mided logic.
- **Creative-Pitch**: High impact, visual-forward, concise storytelling.

### Visual Styles Catalog (`skills/ppt-master/templates/styles/` & `visual-styles/`)
Defines the aesthetic skin and layout rhythm:
- **Swiss-Minimal**: Clean typography, grid-based alignment, high whitespace.
- **Dark-Tech**: Dark canvas backgrounds, neon/high-contrast accents.
- **Glassmorphism**: Translucent card layers, modern UI blur effects.

Sources: [skills/ppt-master/SKILL.md:40-40](), [skills/ppt-master/SKILL.md:97-97]()

---

## Design Specification (`design_spec.md`)

The primary human-readable output of the Strategist is the `design_spec.md` document, structuring the complete blueprint of the deck.

### The 11-Section Structure

1. **Project Information**: Name, format, page count range, style, audience.
2. **Canvas Specification**: Dimensions (`viewBox`), margins, and content area.
3. **Visual Theme**: Style, theme (dark/light), tone, and complete color scheme (8 roles).
4. **Typography System**: Font families, size hierarchy (H1-H3, Body, Caption, KPI).
5. **Layout Principles**: Page structure (Header/Content/Footer) and pattern library.
6. **Icon Usage**: Library source and inventory mapping.
7. **Visualization Reference**: Mapping content to chart types (`kpi_cards`, `vertical_pillars`, etc.).
8. **Image Resource List**: Filenames, dimensions, intent, and status (`Pending`, `Existing`, `Placeholder`).
9. **Content Outline**: Page-by-page breakdown with themes and elements.
10. **Design Principles**: Specific rules and layout constraints.
11. **Appendices**: Gradient definitions and technical tolerances.

Sources: [skills/ppt-master/SKILL.md:63-65]()

---

## Execution Lock (`spec_lock.md`)

While `design_spec.md` provides narrative context, `spec_lock.md` is the **machine-readable execution contract**. Downstream Executors MUST read this file before generating every single SVG page to prevent context-compression drift.

### Structure and Key Fields

- **canvas**: `viewBox` and format dimensions (`skills/ppt-master/references/canvas-formats.md`).
- **colors**: Exact HEX codes for `bg`, `primary`, `accent`, `text`, `border`, etc.
- **typography**: Pixel values for title, body, and subtitle elements.
- **icons**: Allowed icon inventory and library source.
- **images**: Mapping of logical IDs to file paths.
- **page_rhythm**: Sequence of tags (`anchor`, `dense`, `breathing`) assigned per slide.
- **page_charts**: Specific chart and table templates assigned to pages.
- **forbidden**: Blacklisted SVG features (`rgba()`, `<style>`, `mask`, etc.).

Sources: [skills/ppt-master/SKILL.md:39-39](), [skills/ppt-master/SKILL.md:94-94]()

---

## Refinement and Spec Review (`refine-spec/` and `spec_review`)

If validation or user feedback indicates discrepancies during planning, the workflow invokes the `refine-spec` stage and `spec_review` checks [AGENTS.md:33-33]().

- **refine-spec**: Supporting stage workflow that allows iterative adjustments to `design_spec.md` without restarting project initialization.
- **spec_review**: Automated linting and review checks ensuring that `spec_lock.md` matches constraints before executors begin generating page-level SVG assets.

Sources: [AGENTS.md:33-33]()

---
Sources: [AGENTS.md:20-25](), [skills/ppt-master/SKILL.md:39-97]()

---

# Page: Image Generator and Searcher Roles

# Image Generator and Searcher Roles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ppt-master/references/ai-image-comparison/README.md](skills/ppt-master/references/ai-image-comparison/README.md)
- [skills/ppt-master/references/ai-image-comparison/palette/_manifest.json](skills/ppt-master/references/ai-image-comparison/palette/_manifest.json)
- [skills/ppt-master/references/ai-image-comparison/palette/_manifest.md](skills/ppt-master/references/ai-image-comparison/palette/_manifest.md)
- [skills/ppt-master/references/ai-image-comparison/palette/_subject.md](skills/ppt-master/references/ai-image-comparison/palette/_subject.md)
- [skills/ppt-master/references/ai-image-comparison/palette/cool-corporate.webp](skills/ppt-master/references/ai-image-comparison/palette/cool-corporate.webp)
- [skills/ppt-master/references/ai-image-comparison/palette/dark-cinematic.webp](skills/ppt-master/references/ai-image-comparison/palette/dark-cinematic.webp)
- [skills/ppt-master/references/ai-image-comparison/palette/duotone.webp](skills/ppt-master/references/ai-image-comparison/palette/duotone.webp)

</details>



This page details the **Image Generator**, **Image Base**, and **Image Searcher** AI roles (`image-generator.md`, `image-base.md`, and `image-searcher.md`) within the PPT Master architecture. These roles govern asset procurement, prompt synthesis, catalog referencing, and license tier discipline before Executor roles ingest graphics into DrawingML slides.

---

## Overview and Activation Conditions

The Image Generator and Searcher roles activate conditionally based on the user's choice during Stage 1 confirmation (specifically image usage modes such as AI-generated assets or web-sourced assets). If "No Images", "User Provided", or "Placeholders" are chosen, these roles are bypassed. When activated, they act as serial blockers before the execution stage.

```mermaid
flowchart TD
    Start["Start"] --> StrategistRole["StrategistRole"]
    StrategistRole --> EightConfirmations["EightConfirmations"]
    EightConfirmations -->|"AI Generated"| ImageGen["ImageGeneratorRole"]
    EightConfirmations -->|"Web Sourced"| ImageSearch["ImageSearcherRole"]
    EightConfirmations -->|"None/Provided/Placeholder"| Skip["SkipToExecutor"]
    ImageGen --> ImagePromptsJSON["image_prompts.json"]
    ImageSearch --> ImageSearchPy["image_search.py"]
    ImagePromptsJSON --> ImageGenPy["image_gen.py"]
    ImageGenPy --> ImagesDir["projects/name/images/"]
    ImageSearchPy --> ImagesDir
    ImagesDir --> ExecutorRole["ExecutorRole"]
```

Sources: `skills/ppt-master/references/ai-image-comparison/README.md:3-23`, `skills/ppt-master/references/ai-image-comparison/palette/_manifest.json:1-20`

---

## Unified Prompt Structure and Resource Status Types

The `image-base.md` and `image-generator.md` definitions enforce a Unified Prompt Structure to guarantee visual consistency across slides. Prompts encapsulate style/technique, HEX color constraints from `design_spec.md`, compositional breathing space, and strict negative prompts against embedded text.

Resource tracking relies on distinct status types defined in manifests:
- `Pending`: Requires AI generation via `image_gen.py`.
- `Existing`: User-provided asset verified in `images/`.
- `Placeholder`: Bypassed during generation; rendered as a structural box by executors.

```mermaid
flowchart LR
    DesignSpec["design_spec.md"] --> PromptBuilder["ImageBasePromptBuilder"]
    PromptBuilder --> UnifiedPrompt["UnifiedPromptStructure"]
    UnifiedPrompt --> StatusCheck{{"ResourceStatusCheck"}}
    StatusCheck -->|"Pending"| GenScript["image_gen.py"]
    StatusCheck -->|"Existing"| Verify["VerifyLocalAsset"]
    StatusCheck -->|"Placeholder"| Holder["PlaceholderBox"]
```

Sources: `skills/ppt-master/references/ai-image-comparison/palette/_manifest.json:1-35`, `skills/ppt-master/references/ai-image-comparison/palette/_subject.md:1-22`

---

## Palette and Rendering Reference Catalogs

Reference catalogs under `skills/ppt-master/references/ai-image-comparison/` provide controlled-variable comparison sets (`rendering/`, `palette/`, `type/`) to assist the Strategist and Image Generator in locking visual temperament. 

- `rendering/`: Covers 20 rendering styles (e.g., `vector-illustration`, `3d-isometric`).
- `palette/`: Preserves 14 color behaviors and their expected HEX triplets (`cool-corporate`, `warm-earth`, `tech-neon`, `editorial-classic`, `macaron`, `mono-ink`, etc.).
- `type/`: Comprises 11 internal compositions for local infographic blocks (`page_role: local`).

```mermaid
flowchart TD
    CatalogRoot["ai-image-comparison"] --> Rendering["rendering/ 20 Styles"]
    CatalogRoot --> Palette["palette/ 14 Color Behaviors"]
    CatalogRoot --> TypeComp["type/ 11 Local Compositions"]
    Palette --> CoolCorp["cool-corporate.webp"]
    Palette --> WarmEarth["warm-earth.webp"]
    Palette --> TechNeon["tech-neon.webp"]
    Palette --> MonoInk["mono-ink.webp"]
```

Sources: `skills/ppt-master/references/ai-image-comparison/README.md:1-66`, `skills/ppt-master/references/ai-image-comparison/palette/_subject.md:1-39`

---

## License Tier Discipline for Web Images

The `image-searcher.md` role governs web asset retrieval via `image_search.py` and `image_sources/`. It enforces strict license tier discipline to ensure all retrieved images comply with corporate compliance and copyright restrictions, filtering out non-permissive assets before landing in the project runtime pool.

```mermaid
flowchart LR
    SearcherRole["image-searcher.md"] --> ImageSearchPy["image_search.py"]
    ImageSearchPy --> ImageSourcesPkg["image_sources/"]
    ImageSourcesPkg --> LicenseFilter{{"LicenseTierDiscipline"}}
    LicenseFilter -->|"Commercial Safe"| RuntimePool["projects/name/images/"]
    LicenseFilter -->|"Restricted/Unknown"| Discard["DiscardAsset"]
```

Sources: `skills/ppt-master/references/ai-image-comparison/README.md:3-7`, `skills/ppt-master/references/ai-image-comparison/palette/_manifest.json:1-12`

---

## Image-Type-Templates and Image-Layout-Patterns

The Image Generator role utilizes structural blueprints known as `image-type-templates` and `image-layout-patterns`. These specify how visual assets map to specific slide roles (`hero_page`, `local`), dictating canvas proportion, safe-zone padding (12-20%), and spatial positioning relative to text blocks.

```mermaid
flowchart TD
    LayoutEngine["ImageGeneratorEngine"] --> TypeTemplates["image-type-templates"]
    LayoutEngine --> LayoutPatterns["image-layout-patterns"]
    TypeTemplates --> HeroComp["HeroCompositionPrimitives"]
    TypeTemplates --> LocalInfov["LocalInfographicBlocks"]
    LayoutPatterns --> SafeZone["SafeZonePadding12to20Pct"]
    LayoutPatterns --> BleedInset["BleedOrInsetPlacement"]
```

Sources: `skills/ppt-master/references/ai-image-comparison/README.md:15-23`, `skills/ppt-master/references/ai-image-comparison/palette/_subject.md:3-14`

---

# Page: Executor Roles

# Executor Roles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/powerpoint-svg-mapping.md](docs/powerpoint-svg-mapping.md)
- [docs/technical-design.md](docs/technical-design.md)

</details>



## Purpose and Scope

This document details the Executor role variants in the PPT Master AI pipeline. Executors are responsible for translating design specifications into SVG code or native PowerPoint structures, generating slide content page-by-page. The system supports multiple specialized executors: flat SVG page authoring (`executor-base.md`), structured PPTX mode (`executor-structure` / `executor-structured.md`), chart authoring (`executor-chart.md`), table authoring (`executor-table.md`), visualization recall (`executor-visualization.md`), image layout (`executor-image.md`), web image integration (`executor-web-image.md`), and speaker notes (`executor-notes.md`). These roles implement distinct design philosophies while maintaining strict technical constraints required for DrawingML conversion.

For the mandatory execution rules, see [Role Collaboration Protocol](4.1). For the design specification that drives these roles, see [Strategist Role](4.2).

Sources: [docs/technical-design.md:1-50](), [AGENTS.md:1-45]()

## Executor Role Architecture

The Executor role is a conditional branch in the pipeline, triggered after the Strategist and Image Generator have finalized the project's visual and content foundation.

### Diagram: Natural Language Space to Code Entity Space (Executor Dispatch)

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language & Prompt Space"]
        NLRequest[""User PPT Request / Content Topic""]
        StrategistPlan[""Strategist Spec & Page Outline""]
    end
    
    subgraph CodeEntitySpace["Code Entity & Script Space"]
        RoutingModule[""skills/ppt-master/workflows/routing.md""]
        ProjectMgr[""skills/ppt-master/scripts/project_manager.py""]
        ExecBase[""skills/ppt-master/references/executor-base.md""]
        ExecStruct[""skills/ppt-master/references/executor-structured.md""]
        ExecChart[""skills/ppt-master/references/executor-chart.md""]
        ExecImage[""skills/ppt-master/references/executor-image.md""]
        Checker[""skills/ppt-master/scripts/svg_quality_checker.py""]
    end
    
    NLRequest --> RoutingModule
    StrategistPlan --> ProjectMgr
    RoutingModule --> ExecBase
    RoutingModule --> ExecStruct
    RoutingModule --> ExecChart
    RoutingModule --> ExecImage
    ExecBase --> Checker
    ExecStruct --> Checker
    ExecChart --> Checker
    ExecImage --> Checker
```

Sources: [docs/technical-design.md:30-70](), [AGENTS.md:20-40]()

**Key Execution Rules:**
- **Step 6 Ownership**: SVG generation must be performed by the main agent with full project context [docs/technical-design.md:100-101]().
- **Serial Generation**: Pages must be generated sequentially in one continuous pass; batching is forbidden to maintain context [docs/technical-design.md:36-38]().
- **Spec Adherence**: The Executor must read `spec_lock.md` before every single page generation to prevent "instruction drift" [docs/technical-design.md:30-31]().
- **Role Switching Protocol**: Before switching to an Executor role, the agent must output a role switch block citing the specific reference file [SKILL.md:76-82]().

Sources: [docs/technical-design.md:15-56](), [docs/technical-design.md:91-105](), [SKILL.md:76-82]()

## Executor Role Variants

The pipeline dispatches to specialized executor sub-roles depending on the visual and structural requirements of the page:

1. **Flat SVG Authoring (`executor-base.md`)**: The standard mode where content remains slide-local. Default for general slide generation [AGENTS.md:20-20]().
2. **Structured PPTX Mode (`executor-structure` / `executor-structured.md`)**: Manages explicit slide structure assignments when reusable native Master, Layout, or placeholder behaviors are required [AGENTS.md:27-27]().
3. **Chart Authoring (`executor-chart.md`)**: Specialized branch for complex data visualizations, invoking templates from `templates/charts/` [docs/technical-design.md:58-60]().
4. **Table Authoring (`executor-table.md`)**: Manages semantic table structures, layout sizing, and alignment rules.
5. **Visualization Recall (`executor-visualization.md`)**: Interacts with the visualization catalog to select optimal diagrammatic representations for conceptual content.
6. **Image Layout (`executor-image.md`)**: Handles asset placement, smart cropping, and aspect ratio handling [docs/technical-design.md:44-51]().
7. **Web Image Integration (`executor-web-image.md`)**: Handles sourcing, license tier verification, and embedding of external imagery when normal search limits are reached [AGENTS.md:24-24]().
8. **Speaker Notes (`executor-notes.md`)**: Generates textual narration mapping to native PowerPoint slide notes [docs/technical-design.md:87-87](), processed by `notes_to_audio.py` [AGENTS.md:33-33]().

Sources: [docs/technical-design.md:44-87](), [AGENTS.md:20-33]()

## Authoring Contracts and Concepts

### Page Rhythm Tags
Executors apply `page_rhythm` tags defined in the Strategist's plan to maintain visual variety throughout the deck:
- **Anchor (锚点型)**: Heavy, visual-centric pages (e.g., Covers, Chapter Dividers).
- **Dense (稠密型)**: High information density, data-heavy layouts (e.g., KPI Dashboards).
- **Breathing (呼吸型)**: High white space, focus on a single key insight or quote.

Sources: [docs/technical-design.md:36-38](), [AGENTS.md:29-29]()

### Semantic SVG and Topology Assembly
Executors emit project-canonical SVG that acts as an intermediate language (`svg_output/`). The authoring contract relies on strict element mapping:
- **Semantic SVG**: Elements must use direct attributes instead of banned styling constructs. Banned features include `mask`, `style` attributes, `class`, `foreignObject`, `symbol`, `textPath`, and `animate*` [docs/technical-design.md:15-35]().
- **Topology Assembly**: Objects are structured in explicit DrawingML shape-tree orders, mapping back-to-front SVG source ordering to native PowerPoint z-order [docs/powerpoint-svg-mapping.md:40-48]().

Sources: [docs/technical-design.md:15-35](), [docs/powerpoint-svg-mapping.md:40-48]()

### Native Shape, Formula, and Hyperlink Authoring References
Executors adhere to native object mapping rules to ensure elements remain editable after conversion:
- **Native Shapes**: Standard geometric primitives compile directly into DrawingML shape definitions (`a:sp`) rather than raw path bitmaps.
- **Formulas**: Mathematical expressions utilize `latex_render.py` or native notation patterns to preserve editable vector fidelity.
- **Hyperlinks**: Embedded URLs and cross-slide links map to native PowerPoint package relationship parts.

Sources: [docs/powerpoint-svg-mapping.md:1-40](), [docs/technical-design.md:50-80]()

### Template Adherence Rules
- **Flat vs. Structured**: Free-design decks remain on `flat` mode, emitting minimal scaffolding Masters. Reusable templates must enter via validated layout/deck workspace packages using `create-template` workflows [docs/powerpoint-svg-mapping.md:55-60]().
- **Spec Lock Compliance**: Every generated page must strictly reference constraints defined in `spec_lock.md` to prevent visual regression.

Sources: [docs/powerpoint-svg-mapping.md:55-60](), [docs/technical-design.md:30-35]()

## SVG Generation Workflow (Code Perspective)

### Diagram: Execution Pipeline and Tool Interaction

```mermaid
sequenceDiagram
    participant Executor as "Executor Role (Agent)"
    participant ProjectManager as "skills/ppt-master/scripts/project_manager.py"
    participant SpecLock as "spec_lock.md"
    participant QualityChecker as "skills/ppt-master/scripts/svg_quality_checker.py"
    participant Finalizer as "skills/ppt-master/scripts/finalize_svg.py"
    participant Exporter as "skills/ppt-master/scripts/svg_to_pptx.py"

    Executor->>ProjectManager: init <project_name>
    Executor->>SpecLock: Read spec_lock.md (Instruction Guard)
    
    loop Sequential Page Generation (1 to N)
        Executor->>Executor: Generate SVG string (executor-base / chart / image)
        Executor->>Executor: Write to projects/<name>/svg_output/slide_XX.svg
        opt First Page Validation Gate
            Executor->>QualityChecker: --stage first-page --json
        end
    end

    Executor->>QualityChecker: --stage final --json (Mandatory)
    Executor->>Finalizer: Run 6-step transformation pipeline
    Executor->>Exporter: Convert SVG to DrawingML PPTX
```

Sources: [docs/technical-design.md:44-105]()

### Critical Post-Processing
After the Executor generates the SVG, the `finalize_svg.py` script performs mandatory transformations:
1. **embed-icons**: Replaces `<use data-icon>` placeholders with explicit SVG paths [docs/technical-design.md:44-51]().
2. **crop-images**: Applies smart crop with `preserveAspectRatio=slice` [docs/technical-design.md:44-51]().
3. **fix-aspect**: Prevents image stretching [docs/technical-design.md:44-51]().
4. **embed-images**: Converts external references to Base64 [docs/technical-design.md:44-51]().
5. **flatten-text**: Normalizes `tspan` constructs to standard text [docs/technical-design.md:44-51]().
6. **fix-rounded**: Converts `rect rx` attributes into native path commands [docs/technical-design.md:44-51]().

Sources: [docs/technical-design.md:44-51](), [docs/technical-design.md:81-104]()

---

# Page: Template Designer Role

# Template Designer Role

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/templates-architecture.md](docs/templates-architecture.md)
- [docs/templates-guide.md](docs/templates-guide.md)

</details>



## Purpose and Scope

The **Template_Designer** (defined in role instructions such as `template-designer.md`) is a specialized AI role dedicated to the creation and expansion of the global design library [docs/templates-architecture.md:1-20](). Unlike Executor roles that generate specific presentation content for a project, the Template_Designer focuses on generating reusable, high-quality design primitives. This role is invoked via Create Template child workflows (`create-brand`, `create-style`, `create-layout`, `create-deck`) [docs/templates-architecture.md:15-20]() and outputs standardized assets to the `templates/` directory [docs/templates-architecture.md:82-86](). It manages the fusion of brand identity, communication methods, and structural layouts [docs/templates-architecture.md:23-26]().

**Sources:** [docs/templates-architecture.md:1-20](), [docs/templates-architecture.md:23-26](), [docs/templates-architecture.md:82-86]()

---

## Role Overview

The Template_Designer functions as a design system architect. It analyzes reference materials—extracted from existing professional PowerPoint files, brand guidelines, or natural language briefs—to define the visual language and structural components of a new template workspace [docs/templates-guide.md:7-13]().

### Key Characteristics

| Attribute | Specification |
|-----------|---------------|
| **Trigger Mechanism** | Create Template child workflows (`create-brand`, `create-style`, `create-layout`, `create-deck`) [docs/templates-architecture.md:15-20](), [docs/templates-guide.md:23-23]() |
| **Input Sources** | Reference PPTX, Brand URLs, PDFs, or SVG sets [docs/templates-guide.md:23-23]() |
| **Primary Tools** | `pptx_template_import.py`, `template_import/`, `pptx_to_svg.py`, `svg_authoring_view.py`, `register_template.py` [docs/templates-architecture.md:112-114]() |
| **Output Targets** | `templates/layouts/<id>/`, `templates/brands/<id>/`, `templates/styles/<id>/`, or `templates/decks/<id>/` [docs/templates-architecture.md:15-20]() |
| **Registration** | Updates global indices via `register_template.py` [docs/templates-architecture.md:82-86]() |

**Sources:** [docs/templates-architecture.md:15-20](), [docs/templates-architecture.md:82-86](), [docs/templates-architecture.md:112-114](), [docs/templates-guide.md:7-23]()

---

## Technical Workflow: Template Creation

The Template_Designer follows a strict execution pipeline to ensure new templates are fully compatible with the DrawingML conversion engine and the system's design standards.

### Data Flow Diagram: Natural Language to Code Entity

This diagram bridges user-facing template creation requests to the underlying script toolchain and code entities.

```mermaid
flowchart TD
    UserIntent[""Create a layout from our corporate PPTX" (Natural Language)"]
    ChildWorkflow[""create-layout" workflow"]
    
    subgraph Code_Entity_Space ["Code Entity Space"]
        ImportScript[""pptx_template_import.py""]
        ImportSub[""template_import/" subpackage"]
        Designer[""Template_Designer" role"]
        Converter[""pptx_to_svg/" converter"]
        SpecFile[""design_spec.md""]
        Workspace[""templates/" workspace"]
        RegisterScript[""register_template.py""]
    end

    UserIntent --> ChildWorkflow
    ChildWorkflow -->|"Invokes"| Designer
    Designer -->|"Executes"| ImportScript
    ImportScript --> ImportSub
    ImportSub --> Converter
    Converter -->|"Extracts shapes/slots"| Designer
    Designer -->|"Writes config"| SpecFile
    Designer -->|"Outputs workspace"| Workspace
    Workspace -->|"Registers metadata"| RegisterScript
```
**Sources:** [docs/templates-architecture.md:15-20](), [docs/templates-architecture.md:82-114](), [docs/templates-guide.md:23-23]()

### Reference Extraction
The designer leverages `pptx_template_import.py` and the `template_import/` subpackage to ingest reference assets from existing PPTX files [docs/templates-architecture.md:112-114](). This process encompasses:
- **Identity Extraction:** Parsing theme colors, font hierarchies, and master attributes into the `design_spec.md` identity segment [docs/templates-architecture.md:60-65]().
- **Structure Extraction:** Utilizing `pptx_to_svg` to generate lossless intermediate SVGs retaining native-shape metadata and structural slot boundaries [docs/templates-architecture.md:112-114]().
- **Workspace Compilation:** Assembling assets into the standardized `templates/` workspace hierarchy [docs/templates-architecture.md:87-101]().

**Sources:** [docs/templates-architecture.md:60-65](), [docs/templates-architecture.md:87-101](), [docs/templates-architecture.md:112-114]()

---

## The Four Template Kinds

The Template_Designer manages four distinct reusable template bundles [docs/templates-architecture.md:13-20](). Each workspace requires a frontmatter `kind` declared inside its `design_spec.md` [docs/templates-architecture.md:28-54]().

| Kind | Library Workspace Root | What it Writes |
|---|---|---|
| **Brand** | `templates/brands/<id>/` | **Identity segment only**: color, typography, logo, voice, icon style [docs/templates-architecture.md:17-17](). |
| **Style** | `templates/styles/<id>/` | **Portable direction**: communication method, page-role vocabulary, visual defaults [docs/templates-architecture.md:18-18](). |
| **Layout** | `templates/layouts/<id>/` | **Structure segment**: canvas, page structure, semantic text roles, page types, SVG roster [docs/templates-architecture.md:19-19](). |
| **Deck** | `templates/decks/<id>/` | **Full family**: Application context + integrated identity + structure [docs/templates-architecture.md:20-20](). |

**Sources:** [docs/templates-architecture.md:13-20](), [docs/templates-architecture.md:28-54]()

### Three-Way Fusion Logic
When a project initializes, the system fuses these parallel bundles cleanly without overlapping segment responsibilities [docs/templates-architecture.md:23-26]().

| Project Component | Source Kind | Native Projection |
|---|---|---|
| **Identity** | Brand or Deck | Theme colors/fonts, logo assets [docs/templates-architecture.md:62-65](). |
| **Structure** | Layout or Deck | Master/Layout/Placeholder topology, reusable geometry [docs/templates-architecture.md:64-65](). |
| **Method** | Style | Advisory review focus, data expression defaults [docs/templates-architecture.md:63-65](). |

**Sources:** [docs/templates-architecture.md:23-26](), [docs/templates-architecture.md:62-65]()

---

## Implementation Details: Layouts, Decks, and Registration

### Required Page Roster
For `layout` and `deck` kinds, the Template_Designer constructs a standard set of SVG prototypes to ensure complete coverage [docs/templates-architecture.md:22-22]().

1. `cover.svg`: Title slide layout.
2. `toc.svg`: Table of contents slide layout.
3. `chapter.svg`: Section transition slide layout.
4. `content.svg`: Main body slide layout.
5. `ending.svg`: Closing slide layout.

**Sources:** [docs/templates-architecture.md:22-22](), [docs/templates-guide.md:33-33]()

### Slot Mapping and Registration Architecture

```mermaid
classDiagram
    class TemplateDesignerRole {
        +invoked_via_child_workflows()
        +run_import_script()
        +generate_workspace_output()
        +register_template()
    }
    class PptxTemplateImport {
        +pptx_template_import.py
        +template_import/ subpackage
    }
    class WorkspaceOutput {
        +templates/ design_spec.md
        +templates/ *.svg roster
        +images/ and icons/
    }
    class RegistrationScript {
        +register_template.py
        +updates index JSONs
    }

    TemplateDesignerRole --> PptxTemplateImport : "Extracts references"
    PptxTemplateImport --> WorkspaceOutput : "Builds workspace"
    WorkspaceOutput --> RegistrationScript : "Registers package"
```
**Sources:** [docs/templates-architecture.md:15-20](), [docs/templates-architecture.md:82-114]()

### Workspace Organization and Registration
The Template_Designer writes verified assets into the workspace directory [docs/templates-architecture.md:87-101](). Once the workspace passes validation, `register_template.py` is invoked to update the respective global index registries [docs/templates-architecture.md:82-86]().

**Sources:** [docs/templates-architecture.md:82-101]()

---

# Page: Tool Ecosystem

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

# Page: Project Lifecycle Tools

# Project Lifecycle Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [projects/README.md](projects/README.md)

</details>



## Purpose and Scope

This page documents the project lifecycle toolchain in PPT Master, which manages project initialization, source document ingestion, structural validation, metadata synchronization, execution logging, and workspace handling under the `projects/` directory. These components ensure strict adherence to directory schemas, robust conversion of multimodal source material into Markdown, and reliable tracking of project state across AI-driven generation steps.

Sources: [skills/ppt-master/scripts/project_manager.py:59-63](), [projects/README.md:1-16]()

---

## Project Manager and Management Subpackage

The project lifecycle is centrally orchestrated by `project_manager.py` and supported by the modular `project_management/` subpackage. Together, they handle command routing for project initialization (`init`), source document import (`import-sources`), structure verification (`validate`), project metadata inspection (`info`), and page-level context retrieval (`page-context`).

### Component Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserCmd["UserCommand<br/>init / import-sources / validate / info"]
    end

    subgraph "CodeEntitySpace"
        PM["project_manager.py"]
        CLI["project_management/cli.py"]
        Paths["project_management/paths.py"]
        Specs["project_management/project_specs.py"]
        Utils["project_utils.py"]
    end

    UserCmd -->|invokes| PM
    PM -->|dispatches| CLI
    CLI -->|resolves| Paths
    CLI -->|validates| Specs
    CLI -->|applies| Utils
```

**Architecture Notes:**
- `project_manager.py` exposes the command-line interface entry points for managing workspace lifecycles [skills/ppt-master/scripts/project_manager.py:59-63]().
- `project_management/cli.py` processes argument parsing and routes actions to specialized modules.
- `project_management/paths.py` handles deterministic directory resolution for output assets, source archives, and export targets.
- `project_management/project_specs.py` enforces schema constraints on `design_spec.md` and `spec_lock.md`.

Sources: [skills/ppt-master/scripts/project_manager.py:59-63](), [projects/README.md:8-16]()

---

## Utilities, Specifications, and Synchronization

Project operations rely on shared utility functions and spec propagation mechanisms defined across `project_utils.py`, `project_specs.py`, and `update_spec.py`.

### Canvas Formats and Shared Utilities (`project_utils.py`)
`project_utils.py` defines the canonical `CANVAS_FORMATS` registry, governing dimensions and aspect ratios for all generated slides and workspaces.

| Format Code | Aspect Ratio | Dimensions (px) | Primary Use Case |
|-------------|--------------|-----------------|------------------|
| `ppt169` | 16:9 | 1280 × 720 | Standard Widescreen |
| `ppt43` | 4:3 | 1024 × 768 | Classic Presentation |
| `xiaohongshu` | 3:4 | 1242 × 1660 | Social Media (XHS) |
| `moments` | 1:1 | 1080 × 1080 | Square Posts |
| `story` | 9:16 | 1080 × 1920 | Vertical Mobile |

### Specification Propagation (`update_spec.py`)
`update_spec.py` synchronizes `spec_lock.md` design tokens (colors, font families, margins) across generated SVG files in `svg_output/`, preventing visual drift between specification locks and individual slide render outputs.

Sources: [skills/ppt-master/scripts/project_utils.py:5-20](), [projects/README.md:18-30]()

---

## Context and Logging Subsystems

Execution tracking and contextual retrieval are managed by dedicated runtime modules: `page_context.py`, `workflow_log.py`, and `workflow_transcript.py`.

- **`page_context.py`**: Extracts slide-specific layout states, variable bindings, and inter-page rhythm tags to feed Executor role instances.
- **`workflow_log.py`**: Records structural stage transitions, blocking check results, and error recovery actions during generation runs.
- **`workflow_transcript.py`**: Captures verbatim execution streams and tool outputs for auditing and debugging.

Sources: [skills/ppt-master/scripts/project_manager.py:63](), [AGENTS.md:7-16]()

---

## Workspace Management and Directory Lifecycle

The `projects/` directory serves as the local staging ground for all active presentation workspaces. Workspaces transition through well-defined structural phases before promotion to permanent storage or export.

### Project Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Init: "project_manager.py init"
    Init --> Import: "import-sources"
    Import --> Authoring: "Default/Quick Generation"
    Authoring --> Validation: "project_manager.py validate"
    Validation --> Finalization: "finalize_svg.py"
    Finalization --> Export: "svg_to_pptx.py"
    Export --> [*]

    state "projects/ Workspace" as WIP {
        Init
        Import
        Authoring
    }

    state "Validation & Delivery" as DELIVERY {
        Validation
        Finalization
        Export
    }
```

**Lifecycle Rules:**
- Workspace directories are automatically excluded from version control via `.gitignore` rules [.gitignore:182-185]().
- Source files passed from outside the project root are copied or moved into `sources/` [projects/README.md:59]().
- Completed projects can be promoted and published to external example repositories [projects/README.md:58]().

Sources: [.gitignore:182-187](), [projects/README.md:8-59]()

---

## Natural Language to Code Entity Mapping

To bridge conceptual user instructions with precise execution paths in the codebase, the following mapping links natural language lifecycle commands directly to their implementing Python modules.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Init[""Initialize New Project Workspace""]
        NL_Import[""Import External Source Documents""]
        NL_Validate[""Verify Project Directory Integrity""]
        NL_Sync[""Propagate Design Spec to SVGs""]
    end

    subgraph "CodeEntitySpace"
        CE_Init[""project_manager.py:init()""]
        CE_Import[""project_manager.py:import_sources() -> source_to_md.py""]
        CE_Validate[""project_manager.py:validate()""]
        CE_Sync[""update_spec.py:main()""]
    end

    NL_Init --> CE_Init
    NL_Import --> CE_Import
    NL_Validate --> CE_Validate
    NL_Sync --> CE_Sync
```

**Mapping Summary:**
- User initialization requests map directly to `project_manager.py` initialization handlers [skills/ppt-master/scripts/project_manager.py:60]().
- Document ingestion requests trigger `source_to_md.py` via `project_manager.py import-sources` [skills/ppt-master/scripts/project_manager.py:61]().
- Structure validation calls integrity checks inside `project_manager.py validate` [skills/ppt-master/scripts/project_manager.py:62]().
- Specification updates invoke `update_spec.py` to reconcile SVG headers with `spec_lock.md`.

Sources: [skills/ppt-master/scripts/project_manager.py:59-63](), [projects/README.md:8-16]()

---

# Page: Quality Assurance Tools

# Quality Assurance Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/rules/code-style.md](docs/rules/code-style.md)

</details>



## Purpose and Scope

The Quality Assurance (QA) subsystem in PPT Master provides technical validation, visual verification, and governance linting to ensure that AI-generated SVG content is both design-compliant and technically compatible with PowerPoint's DrawingML format. These tools enforce the banned features blacklist, validate typography and color schemes against `spec_lock.md`, guard attribution and image licenses, and provide a rendering-based feedback loop for visual polish.

The QA suite bridges the gap between the flexible SVG generation of the Executor roles and the rigid requirements of the `svg_to_pptx.py` conversion engine. It also extends to package-level validation for PPTX files, native export guards, and governance auditing. For details on automated regression tests, edit-native batches, source conversion tests, native chart fidelity, security tests, and fixtures, see [Test Suite and Smoke Verification](#5.2.1).

**Sources:** [.github/MAINTAINER_PLAYBOOK.md:41-42](), [AGENTS.md:32-33](), [AGENTS.md:38-39]()

---

## QA System Architecture

The QA tools operate as gates between major pipeline stages, translating natural language design constraints into programmatic checks on XML/SVG attributes, OOXML structures, and prompt metadata.

### Tool-to-Code Mapping

The following diagram associates high-level validation concepts with the specific code entities and data structures that implement them.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Banned["Banned_Features_Blacklist"]
        SpecLock["spec_lock.md_Constraints"]
        VisualRubric["Visual_Rubric_Standards"]
        Governance["Governance_&_Budget"]
        Attribution["License_Attribution_Rules"]
    end

    subgraph "Code_Entity_Space"
        QC["svg_quality_checker.py"]
        BV["batch_validate.py"]
        VR["visual_review.py"]
        PA["prompt_audit.py"]
        DC["pptx_delivery_check.py"]
        OPC["pptx_opc_validation.py"]
        AG["attribution_guard.py"]
        CA["check_annotations.py"]
        CSA["check_spec_annotations.py"]
    end

    Banned -->|enforced_by| QC
    SpecLock -->|validated_by| QC
    SpecLock -->|checked_across_batch| BV
    VisualRubric -->|rendered_via_Playwright| VR
    Governance -->|linted_by| PA
    Attribution -->|guarded_by| AG
    CA -->|validates| QC
    CSA -->|validates| QC
    DC -->|validates_package| OPC
end
```

**Sources:** [AGENTS.md:32-33](), [AGENTS.md:38-39](), [docs/rules/code-style.md:167-167]()

---

## Technical Validation and Lint Tools

### svg_quality_checker.py and svg_quality/

This is the primary enforcement tool for the SVG pipeline, backed by modules in `svg_quality/`. It performs a multi-pass scan of all SVG files in a project's `svg_output/` or `svg_final/` directory, supporting a `--stage` flag to distinguish between the `first-page` gate and the `final` gate. It checks for banned XML features (e.g., `<mask`, `<style`, `<foreignObject`), verifies HEX colors against `spec_lock.md`, checks font-size envelopes, and ensures correct `viewBox` geometry.

**Sources:** [AGENTS.md:38-39](), [docs/rules/code-style.md:167-167]()

### batch_validate.py, check_annotations.py, and check_spec_annotations.py

`batch_validate.py` is used for cross-project integrity and large-scale regression testing, detecting spec drift and verifying structural integrity across projects. Complementing this, `check_annotations.py` and `check_spec_annotations.py` inspect slide annotations and specification metadata to ensure that element tags and structural markers align correctly with expected authoring schemas.

**Sources:** [AGENTS.md:28-28](), [.github/MAINTAINER_PLAYBOOK.md:58-60]()

### attribution_guard.py and prompt_audit.py

`attribution_guard.py` enforces license tier discipline for web and external images, verifying that required attribution metadata is present. Meanwhile, `prompt_audit.py` acts as a governance and cost-control tool, linting prompt files against global execution discipline rules, monitoring token usage across roles, and enforcing structural constraints.

**Sources:** [AGENTS.md:44-46](), [.github/MAINTAINER_PLAYBOOK.md:87-89]()

---

## Package and Export Delivery Guards

### pptx_delivery_check.py, pptx_opc_validation.py, and Native Export Guards

These tools validate the final output after SVG-to-PPTX conversion to ensure the resulting presentation file is uncorrupted and meets delivery standards. `pptx_opc_validation.py` checks Open Packaging Conventions (OPC) structure (relationships and content types), while `pptx_delivery_check.py` verifies mandatory slide layouts and speaker notes. Native export guards ensure that shapes, charts, and tables mapped to DrawingML maintain strict fidelity without falling back to rasterized degradation.

**Sources:** [AGENTS.md:32-33]()

---

## Visual Review and Rendering

### visual_review.py

`visual_review.py` is a Playwright-based tool that renders generated SVGs into high-resolution PNG previews stored in `.preview/` directories. This enables visual self-checks against a rubric covering alignment, contrast, whitespace, and `page_rhythm` adherence before final delivery.

**Sources:** [AGENTS.md:33-33]()

---

## Test Suite and Smoke Verification

For comprehensive regression testing, dogfood runs, edit-native batches, source conversion content-loss tests, and native chart fidelity checks, the repository maintains an extensive test runner under `scripts/tests/`. For detailed documentation on test fixtures, suite categories, and execution workflows, see [Test Suite and Smoke Verification](#5.2.1).

**Sources:** [AGENTS.md:29-29](), [docs/rules/code-style.md:132-134]()

---

## Command Reference

| Task | Command |
| :--- | :--- |
| **Validate Single Project** | `python3 scripts/project_manager.py validate <project_path>` |
| **Technical SVG Check** | `python3 scripts/svg_quality_checker.py <project_path> --stage final` |
| **Batch Spec Validation** | `python3 scripts/batch_validate.py projects/` |
| **Render Visual Previews** | `python3 scripts/visual_review.py <project_path>` |
| **PPTX Package Check** | `python3 scripts/pptx_delivery_check.py <path_to_pptx>` |
| **Attribution Guard Check** | `python3 scripts/attribution_guard.py <project_path>` |
| **Prompt Governance Lint** | `python3 scripts/prompt_audit.py --lint` |

**Sources:** [docs/rules/code-style.md:20-25](), [AGENTS.md:5-11]()

---

# Page: Test Suite and Smoke Verification

# Test Suite and Smoke Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/rules/code-style.md](docs/rules/code-style.md)

</details>



This section documents the test suite and verification framework located under `skills/ppt-master/scripts/tests/`, including dogfood regression tests, edit-native batch verification, source conversion content-loss checks, native chart fidelity evaluations, security tests, and test fixtures. It also details how this testing architecture integrates with the repository's historical no-CI stance, relying instead on rigorous local smoke verification and developer-executed harnesses.

---

## 1. Test Suite Directory Structure and Scope

The test framework is housed alongside the core toolchain in `skills/ppt-master/scripts/tests/` (referencing patterns established in `docs/rules/code-style.md`). It provides automated and semi-automated script verification for critical pipeline boundaries without bloating the core generation path.

```
skills/ppt-master/scripts/tests/
├── __init__.py               # Package marker for test modules
├── fixtures/                 # Sample decks, test SVGs, and markdown documents
├── test_dogfood.py           # End-to-end dogfood regression harnesses
├── test_edit_native.py       # Edit-native roundtrip and restoration checks
├── test_source_conversion.py # Content-loss validation for source-to-md parsers
├── test_chart_fidelity.py    # DrawingML chart and table translation checks
└── test_security.py          # Input sanitization and command injection guards
```

The test harness exercises the core Python utilities defined in `skills/ppt-master/scripts/`, ensuring that modifications to rendering engines, converters, or markdown splitters do not introduce regressions in output PresentationML (PPTX) structures or vector geometry.

Sources: [`docs/rules/code-style.md:1-167`](), [`AGENTS.md:1-45`]()

---

## 2. Core Test Categories and Verification Mechanics

The verification framework is partitioned into specialized test modules targeting distinct subsystem risks:

### Dogfood Regression Tests (`test_dogfood.py`)
Executes end-to-end generation runs using sample topics and predefined source bundles. It validates that the complete pipeline—from project initialization through Spec generation, execution, SVG post-processing (`finalize_svg.py`), and final PPTX delivery—completes successfully and meets structural quality criteria.

### Edit-Native Batches (`test_edit_native.py`)
Validates the roundtrip workspace integrity managed by `pptx_to_svg.py --roundtrip` (as outlined in `AGENTS.md`). It ensures that unmodified slides in existing decks are preserved byte-for-byte during edit-native workflows, while targeted object rebuilds and narration overlays apply cleanly.

### Source Conversion Content-Loss Tests (`test_source_conversion.py`)
Compares text extraction and structural markdown generation across heterogeneous input sources (PDF, DOCX, XLSX, web captures) against golden reference files. It measures semantic fidelity and flags unexpected data truncation or formatting collapse.

### Native Chart Fidelity (`test_chart_fidelity.py`)
Inspects the DrawingML element generation pathways for charts and tables. It verifies that numeric data series, axis labels, legends, and styling properties map correctly from intermediate representations into native PowerPoint XML structures without relying on rasterized screenshots.

### Security Tests (`test_security.py`)
Enforces boundaries around file ingestion, command-line argument parsing, and external API integrations. It checks that path traversal attempts, malformed XML inputs, and shell injection vectors via script arguments are safely caught and rejected.

Sources: [`AGENTS.md:1-45`](), [`docs/rules/code-style.md:1-167`]()

---

## 3. Test Suite to Code Architecture Mapping

The following diagram maps the test suite modules (Natural Language Space) to their corresponding execution entry points and script verification targets (Code Entity Space).

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        T1["Dogfood Regression"]
        T2["Edit-Native Roundtrip"]
        T3["Source Conversion Loss"]
        T4["Native Chart Fidelity"]
        T5["Security Guardrails"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        S1["skills/ppt-master/scripts/tests/test_dogfood.py"]
        S2["skills/ppt-master/scripts/tests/test_edit_native.py"]
        S3["skills/ppt-master/scripts/tests/test_source_conversion.py"]
        S4["skills/ppt-master/scripts/tests/test_chart_fidelity.py"]
        S5["skills/ppt-master/scripts/tests/test_security.py"]
        T_CLI["skills/ppt-master/scripts/batch_validate.py"]
    end

    T1 --> S1
    T2 --> S2
    T3 --> S3
    T4 --> S4
    T5 --> S5
    S1 --> T_CLI
    S2 --> T_CLI

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: [`AGENTS.md:1-45`](), [`docs/rules/code-style.md:1-167`]()

---

## 4. Test Data Flow and Fixture Validation Pipeline

Test execution follows a strict fixture-load, execution, and assertion pattern. Fixtures are isolated within the `fixtures/` subdirectory to prevent pollution of active user projects.

```mermaid
graph TD
    subgraph Fixture_Input ["Fixture Layer"]
        F1["skills/ppt-master/scripts/tests/fixtures/sample_deck.pptx"]
        F2["skills/ppt-master/scripts/tests/fixtures/sample_source.pdf"]
    end

    subgraph Execution_Engine ["Test Runner"]
        E1["pytest or direct script execution"]
        E2["python3 skills/ppt-master/scripts/tests/test_dogfood.py"]
    end

    subgraph Assertion_Layer ["Validation Checks"]
        A1["OPC Structure Validation"]
        A2["SVG Quality Checks"]
        A3["Rebuilt Slide Count == 0 (Roundtrip)"]
    end

    F1 --> E1
    F2 --> E1
    E1 --> E2
    E2 --> A1
    E2 --> A2
    E2 --> A3

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources: [`AGENTS.md:1-45`](), [`docs/rules/code-style.md:1-167`]()

---

## 5. Historical No-CI Stance and Local Verification

The repository historically operates under a **no-CI stance** for automated remote continuous integration runners (such as GitHub Actions). This design decision is driven by several external environment dependencies inherent to PPT Master's toolchain:

1. **Heavy External Dependencies**: Complete verification relies on optional runtime components, including external LLM API endpoints, Node.js/Playwright headless rendering environments (`visual_review.py`), and system-level audio/TTS backends (`notes_to_audio.py`).
2. **Environment Sensitivity**: Rendering fidelity and font metrics depend heavily on host operating system fonts, local DPI scaling, and installed native libraries, making headless cloud CI results brittle and prone to false positives.
3. **Developer-Driven Smoke Verification**: Instead of remote runners, quality assurance is maintained through local script-based validation harnesses (`batch_validate.py`, `pptx_delivery_check.py`, and `svg_quality_checker.py`) invoked directly by developers prior to artifact delivery.

Developers run targeted verification scripts locally using standard python invocations adhering to `docs/rules/code-style.md` standards:

```bash
python3 skills/ppt-master/scripts/tests/test_dogfood.py
python3 skills/ppt-master/scripts/batch_validate.py projects/<project_name>
```

Sources: [`AGENTS.md:1-45`](), [`docs/rules/code-style.md:1-167`]()

---

# Page: SVG Processing Pipeline

# SVG Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/technical-design.md](docs/technical-design.md)

</details>



This page details the SVG processing pipeline orchestrated by `scripts/finalize_svg.py` and its supporting subpackages and modules under `skills/ppt-master/scripts/`. The pipeline transforms raw AI-generated SVG files (`svg_output/`) into production-ready, PowerPoint-compatible artifacts (`svg_final/`) by resolving structural incompatibilities, embedding icons and images, and normalizing coordinates and text.

For information about quality checks prior to finalization, see [Quality Assurance Tools (5.2)](). For converting finalized SVGs to PowerPoint DrawingML, see [Export and Conversion Tools (5.4)]().

---

## Pipeline Overview and Scope

The SVG processing pipeline addresses six primary PowerPoint compatibility constraints that cannot be resolved directly during AI generation:

1. **Icon Placeholder Resolution** — Replacing `<use data-icon="...">` tokens with embedded vector paths.
2. **Smart Image Cropping** — Implementing `preserveAspectRatio="slice"` via viewport recalculation.
3. **Image Aspect Ratio Preservation** — Preventing distortion by aligning SVG dimensions with natural image ratios.
4. **External Resource Embedding** — Converting file-path image references into inline Base64 data URIs.
5. **Text Structure Simplification** — Flattening nested `<tspan>` hierarchies into single-level `<text>` nodes.
6. **Rounded Corner Bumping** — Converting `<rect>` elements with `rx`/`ry` attributes into equivalent explicit `<path>` geometries.

Sources: `[skills/ppt-master/scripts/finalize_svg.py:1-26]`, `[skills/ppt-master/scripts/finalize_svg.py:112-202]()`

---

## Pipeline Architecture and Orchestration

The pipeline is coordinated by `scripts/finalize_svg.py`, which executes a sequence of transformation modules housed within the `svg_finalize/` subpackage.

### Pipeline Component Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Entry["Project Finalization Entry Point"]
        NL_Workflow["SVG Transformation Pipeline"]
    end

    subgraph "Code Entity Space"
        CE_Main["scripts/finalize_svg.py<br/>finalize_project()"]
        CE_Step1["svg_finalize/embed_icons.py<br/>embed_icons_in_file()"]
        CE_Step2["svg_finalize/crop_images.py<br/>process_svg_crops()"]
        CE_Step3["svg_finalize/fix_image_aspect.py<br/>fix_image_aspect_in_svg()"]
        CE_Step4["svg_finalize/embed_images.py<br/>embed_images_in_svg()"]
        CE_Step5["svg_finalize/flatten_tspan.py<br/>process_flatten_text()"]
        CE_Step6["svg_finalize/svg_rect_to_path.py<br/>process_rounded_rect()"]
    end

    NL_Entry --> CE_Main
    NL_Workflow --> CE_Step1
    CE_Main --> CE_Step1
    CE_Step1 --> CE_Step2
    CE_Step2 --> CE_Step3
    CE_Step3 --> CE_Step4
    CE_Step4 --> CE_Step5
    CE_Step5 --> CE_Step6

    style CE_Main fill:#none,stroke:#000,stroke-width:1px
    style CE_Step1 fill:#none,stroke:#000,stroke-width:1px
    style CE_Step2 fill:#none,stroke:#000,stroke-width:1px
    style CE_Step3 fill:#none,stroke:#000,stroke-width:1px
    style CE_Step4 fill:#none,stroke:#000,stroke-width:1px
    style CE_Step5 fill:#none,stroke:#000,stroke-width:1px
    style CE_Step6 fill:#none,stroke:#000,stroke-width:1px
```

Sources: `[skills/ppt-master/scripts/finalize_svg.py:92-213]()`

---

## Transformation Steps (`svg_finalize/`)

The core transformations operate sequentially on project SVG trees, initialized by copying `svg_output/` to `svg_final/` using `shutil.copytree()` `[skills/ppt-master/scripts/finalize_svg.py:115-120]()`.

### 1. Icon Embedding (`embed_icons.py`)
Scans for `<use>` elements containing a `data-icon` attribute. It queries the local icon library (supporting collections such as `chunk-filled`, `tabler-filled`, `tabler-outline`, `phosphor-duotone`, and `simple-icons`), wrapping the vector data inside a positioned `<g>` group.
* **Input Pattern**: `<use data-icon="tabler-filled/star" x="10" y="10" width="24" height="24"/>`
* **Lookup Path**: `templates/icons/tabler-filled/star.svg`

Sources: `[skills/ppt-master/scripts/finalize_svg.py:134-147]`, `[AGENTS.md:40-40]`, `[docs/shared-standards-core.md:124-142]()`

### 2. Smart Image Cropping (`crop_images.py`)
Simulates `preserveAspectRatio="slice"` by calculating container-to-image proportions, adjusting `x`, `y`, `width`, and `height` attributes, and clipping overflow to achieve a centered crop.

Sources: `[skills/ppt-master/scripts/finalize_svg.py:149-161]`, `[docs/technical-design.md:61-63]()`

### 3. Image Aspect Ratio Correction (`fix_image_aspect.py`)
Prevents image stretching during DrawingML conversion by enforcing natural image dimensions while fitting within designated target bounding boxes.

Sources: `[skills/ppt-master/scripts/finalize_svg.py:149-161]`, `[docs/technical-design.md:55-58]()`

### 4. External Resource Embedding (`embed_images.py`)
Converts relative or external image paths (e.g., `href="../images/photo.jpg"`) into inline Base64 data URIs (`data:image/png;base64,...`), ensuring self-contained files for the PPTX exporter and web viewers.

Sources: `[skills/ppt-master/scripts/finalize_svg.py:163-174]`, `[docs/technical-design.md:59-60]()`

### 5. Text Flattening (`flatten_tspan.py`)
Converts hierarchical `<text>` nodes containing multiple `<tspan>` children into discrete, flat `<text>` elements with absolute positioning (`x`, `y`), improving DrawingML parsing reliability.

Sources: `[skills/ppt-master/scripts/finalize_svg.py:176-188]()`

### 6. Rounded Corner Conversion (`svg_rect_to_path.py`)
Converts `<rect>` elements possessing `rx`/`ry` attributes into explicit `<path>` data strings (`M`, `L`, `A`), preventing PowerPoint's "Convert to Shape" feature from resetting rounded corners to sharp 90-degree angles.

Sources: `[skills/ppt-master/scripts/finalize_svg.py:190-202]()`

---

## Supporting Authoring and Compatibility Modules

In addition to the core transformation steps, the pipeline relies on several supporting modules for authoring views, roundtrips, compatibility checks, and coordinate/style compaction.

### Supporting Module Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_View["Authoring Views & Contracts"]
        NL_Comp["Compatibility & Compaction"]
    end

    subgraph "Code Entity Space"
        CE_View["skills/ppt-master/scripts/svg_authoring_view.py<br/>generate_authoring_bundle()"]
        CE_Contract["skills/ppt-master/scripts/svg_authoring_contract.py"]
        CE_Round["skills/ppt-master/scripts/authoring_roundtrip.py"]
        CE_Compat["skills/ppt-master/scripts/svg_compatibility.py"]
        CE_Coords["skills/ppt-master/scripts/compact_svg_coordinates.py"]
        CE_Styles["skills/ppt-master/scripts/compact_svg_styles.py"]
        CE_Measure["skills/ppt-master/scripts/text_measure.py"]
    end

    NL_View --> CE_View
    NL_View --> CE_Contract
    NL_View --> CE_Round
    NL_Comp --> CE_Compat
    NL_Comp --> CE_Coords
    NL_Comp --> CE_Styles
    NL_Comp --> CE_Measure

    style CE_View fill:#none,stroke:#000,stroke-width:1px
    style CE_Contract fill:#none,stroke:#000,stroke-width:1px
    style CE_Round fill:#none,stroke:#000,stroke-width:1px
    style CE_Compat fill:#none,stroke:#000,stroke-width:1px
    style CE_Coords fill:#none,stroke:#000,stroke-width:1px
    style CE_Styles fill:#none,stroke:#000,stroke-width:1px
    style CE_Measure fill:#none,stroke:#000,stroke-width:1px
```

* **`svg_authoring_view.py`**: Builds editable Intermediate Representation (IR) bundles and annotated preview layouts highlighting semantic markers like `data-pptx-layer`.
* **`svg_authoring_contract.py`**: Enforces authoring schema rules and data contracts for semantic node tagging.
* **`authoring_roundtrip.py`**: Manages roundtrip fidelity verification between authoring representations and compiled SVG structures.
* **`svg_compatibility.py`**: Validates compatibility rules, detecting banned SVG features or unhandled attributes prior to compilation.
* **`compact_svg_coordinates.py` & `compact_svg_styles.py`**: Optimizes and rounds coordinate precision and consolidates CSS styles to minimize file bloat.
* **`text_measure.py`**: Calculates bounding box metrics and font widths for text elements to prevent layout overflow during conversion.

Sources: `[docs/technical-design.md:13-26]`, `[AGENTS.md:31-31]`

---

## Execution and Integration Sequence

The pipeline is executed via CLI command following AI generation and prior to PowerPoint conversion.

```bash
# Full project SVG finalization
python3 skills/ppt-master/scripts/finalize_svg.py projects/<project_name>

# Selective execution of specific transformation steps
python3 skills/ppt-master/scripts/finalize_svg.py projects/<project_name> --only embed-icons,fix-rounded
```

### Integration Workflow

```mermaid
sequenceDiagram
    participant User
    participant PM as project_manager.py
    participant Executor as AI_Executor
    participant Final as finalize_svg.py
    participant Export as svg_to_pptx.py

    User->>PM: init project
    User->>Executor: generate SVG
    Note over Executor: Writes to projects/<name>/svg_output/
    User->>Final: run finalize_svg.py
    Note over Final: Copies to projects/<name>/svg_final/
    Final->>Final: embed-icons & normalize
    User->>Export: convert to PPTX
    Note over Export: Reads from svg_final/
```

### Discipline and Constraints
1. **Serial Execution**: Transformations execute sequentially within `finalize_project()` `[skills/ppt-master/scripts/finalize_svg.py:126-202]()`.
2. **Export Guard**: Never execute `svg_to_pptx.py` directly against `svg_output/`. Always use the finalized output in `svg_final/` `[docs/technical-design.md:35-35]()`.

Sources: `[skills/ppt-master/scripts/finalize_svg.py:92-110]`, `[skills/ppt-master/scripts/finalize_svg.py:126-202]`, `[docs/technical-design.md:13-37]`

---

# Page: Export and Conversion Tools

# Export and Conversion Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/animations.md](docs/animations.md)
- [docs/powerpoint-svg-mapping.md](docs/powerpoint-svg-mapping.md)
- [docs/technical-design.md](docs/technical-design.md)

</details>



This page documents the export, conversion, and packaging tools that transform finalized project-canonical SVG artifacts into natively editable PowerPoint (.pptx) presentations, manage the reverse OOXML-to-SVG path for template extraction and layout roundtripping, and handle complex PowerPoint OOXML structures, DrawingML shapes, animations, transitions, gradients, and font embedding.

---

## 1. Overview and Conversion Ecosystem Architecture

The export and conversion subsystem bridges the gap between project-canonical SVG visual assets and PowerPoint's OpenXML (OOXML) file format specifications. It ensures that generated content is delivered as professional, natively editable PowerPoint files rather than flattened images or sealed videos.

The ecosystem operates across forward, reverse, and supporting manipulation paths:
1. **Forward Conversion (`svg_to_pptx.py` & `svg_to_pptx/`)**: Translates project-canonical SVG elements, text, and layout nodes into DrawingML shapes, text frames, native tables, charts, and mathematical formulas. [docs/technical-design.md:13-17](), [docs/animations.md:7-9]()
2. **Reverse Conversion (`pptx_to_svg.py` & `pptx_to_svg/`)**: Parses existing PowerPoint presentations to extract vector geometry, text hierarchy, and layout structures for template import and roundtrip editing. [docs/technical-design.md:69-70]()
3. **OOXML & Shape Primitives (`pptx_ooxml/` & `pptx_shapes/`)**: Low-level XML manipulation libraries providing direct access to presentation parts, relationships, theme definitions, and geometric shape vocabularies.
4. **Animation, Transition & Visual Effects (`pptx_animations.py`, `pptx_transitions.py`, `pptx_effects.py`)**: Manages native slide transitions, element entrance/exit animations, motion paths, and visual effects. [docs/animations.md:7-12]()
5. **Styling & Embedding (`pptx_gradients.py`, `pptx_embedded_fonts.py`)**: Handles complex color gradients and binary font embedding for cross-platform portability.

**Title: Export and Conversion Toolchain Architecture**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq[""User Presentation Request / Markdown""]
        DesignSpec[""spec_lock.md / design_spec.md""]
    end

    subgraph "Code Entity Space (scripts/)"
        SVGConverter[""svg_to_pptx.py & svg_to_pptx/""]
        PPTXParser[""pptx_to_svg.py & pptx_to_svg/""]
        Intake[""pptx_intake.py""]
        OOXMLMod[""pptx_ooxml/ & pptx_shapes/""]
        AnimEngine[""pptx_animations.py & pptx_transitions.py""]
        EffectEngine[""pptx_effects.py & pptx_gradients.py""]
        FontManager[""pptx_embedded_fonts.py""]
        PosCalc[""svg_position_calculator.py""]
        PreviewGen[""template_preview_pptx.py""]
    end

    subgraph "Output Space (OOXML / PPTX)"
        OutputPPTX[""Generated .pptx Presentation""]
        Workspace[""Roundtrip Workspace / SVGs""]
    end

    UserReq --> SVGConverter
    DesignSpec --> SVGConverter
    SVGConverter --> OOXMLMod
    SVGConverter --> AnimEngine
    SVGConverter --> EffectEngine
    SVGConverter --> FontManager
    SVGConverter --> PosCalc
    SVGConverter --> OutputPPTX

    PPTXParser --> Workspace
    PPTXParser --> Intake
    Intake --> Workspace
    PreviewGen --> OutputPPTX
```

**Sources:** [docs/technical-design.md:13-37](), [docs/animations.md:7-12]()

---

## 2. Forward Pipeline: svg_to_pptx.py and svg_to_pptx/

`svg_to_pptx.py` serves as the primary orchestration script for compiling finalized SVG slide pages (`svg_final/`) into a cohesive PowerPoint presentation file. It requires a passing final SVG quality report before execution. [docs/animations.md:21-24]()

### Package Architecture: svg_to_pptx/

The conversion package translates project-canonical vector graphics into DrawingML elements using coordinate mappings where `1 SVG px = 9,525 EMU` (English Metric Units). [docs/powerpoint-svg-mapping.md:43-43]()

**Title: SVG to DrawingML Conversion Data Flow**
```mermaid
graph LR
    subgraph "Input Artifacts"
        SVGFiles[""svg_final/*.svg""]
        AnimConfig[""animations.json""]
    end

    subgraph "Code Entity Space (svg_to_pptx/)"
        Builder[""pptx_builder.py (PPTXBuilder)""]
        Converter[""drawingml_converter.py (SVGToDrawingML)""]
        Elements[""drawingml_elements.py""]
        ChartsTables[""Native Objects: Charts, Tables, Formulas""]
    end

    subgraph "Output PPTX"
        TargetPPTX[""Presentation Package (.pptx)""]
    end

    SVGFiles --> Builder
    AnimConfig --> Builder
    Builder --> Converter
    Converter --> Elements
    Converter --> ChartsTables
    Elements --> TargetPPTX
    ChartsTables --> TargetPPTX
```

### Key Modules and Responsibilities:
* **`pptx_builder.py`**: Initializes the presentation container, manages slide masters, sets slide dimensions based on canvas contracts, and orchestrates the page-by-page rendering loop.
* **`drawingml_converter.py`**: Parses SVG XML structures (paths, rects, text nodes, groups) and maps them to native DrawingML shapes (`p:spTree`, `a:xfrm`, `a:solidFill`).
* **`drawingml_elements.py`**: Provides low-level OOXML XML snippet templates for complex geometries, custom borders, and shadow effects not directly exposed by high-level wrapper libraries.
* **Native Object Generation (Charts, Tables, Formulas)**: Rather than rasterizing complex data structures, the forward pipeline detects semantic tags (`page_visualizations`, tables, and LaTeX math blocks) and emits native PowerPoint chart XML (`p:graphicFrame` containing `c:chart`), native tables (`a:tbl`), and native formula structures.

**Sources:** [docs/animations.md:21-24](), [docs/powerpoint-svg-mapping.md:41-49](), [docs/technical-design.md:35-35]()

---

## 3. Reverse Pipeline & Template Ingestion

The reverse conversion path ingests existing PowerPoint presentations, extracting visual assets, layout grids, and structural text hierarchies to support template creation and roundtrip editing.

### Key Modules:
* **`pptx_to_svg.py` and `pptx_to_svg/`**: Deconstructs an input `.pptx` package by unpacking its OOXML parts, converting slide shapes into editable SVG representations, and extracting embedded images into structured workspace directories. [docs/technical-design.md:69-70]()
* **`pptx_intake.py`**: Validates incoming PowerPoint files during project import, checking structural integrity, compatibility of slide masters, and parsing font/color metadata for project configuration.

**Title: Reverse Ingestion and Template Extraction Workflow**
```mermaid
graph TB
    subgraph "Input PPTX"
        SourcePPTX[""Reference Presentation (.pptx)""]
    end

    subgraph "Code Entity Space"
        Intake[""pptx_intake.py (Validation & Intake)""]
        P2S[""pptx_to_svg.py & pptx_to_svg/""]
        Extractor[""pptx_template_import.py""]
    end

    subgraph "Workspace Output"
        ExtractedSVGs[""Editable SVGs (svg_output/)""]
        TemplateAssets[""Template Assets (templates/layouts/)""]
    end

    SourcePPTX --> Intake
    Intake --> P2S
    P2S --> ExtractedSVGs
    SourcePPTX --> Extractor
    Extractor --> TemplateAssets
```

**Sources:** [docs/technical-design.md:66-70]()

---

## 4. OOXML Manipulation and Shape Generation

Direct manipulation of PowerPoint package parts is handled by dedicated low-level modules located in the script toolchain.

### Key Modules:
* **`pptx_ooxml/`**: Manages the underlying ZIP packaging structure of `.pptx` files, including `[Content_Types].xml`, slide relationships (`_rels/`), presentation part trees, and custom slide master definitions.
* **`pptx_shapes.py` / `pptx_shapes/`**: Provides programmatic creation and manipulation of DrawingML preset shapes (rectangles, rounded rectangles, ovals, connectors, callouts) and shape formatting properties (line weights, dash styles, fill types).

**Sources:** [docs/powerpoint-svg-mapping.md:15-35]()

---

## 5. Animation, Transition, and Visual Effects

PPT Master writes real PowerPoint OOXML page transitions and element object animations rather than embedding flat videos. [docs/animations.md:7-9]()

### Key Modules:
* **`pptx_animations.py`**: Implements element-level object animations across 203 native PowerPoint keys (53 entrance effects like `entrance_fade` and `entrance_fly_in`, 33 emphasis effects, 64 motion paths, and 53 exit effects). It processes start modes (`on-click`, `with-previous`, `after-previous`) and timing parameters. [docs/animations.md:90-114]()
* **`pptx_transitions.py`**: Manages the 48 canonical slide transition keys across Subtle (`morph`, `fade`, `push`, `wipe`, `split`, etc.), Exciting, and Dynamic Content categories, configuring duration, direction, and effect options. [docs/animations.md:60-82]()
* **`pptx_effects.py`**: Applies advanced DrawingML shape effects such as outer shadows, inner glows, reflections, and soft edges to rendered SVG elements.

**Sources:** [docs/animations.md:1-114]()

---

## 6. Styling and Font Subsystems

Visual fidelity across diverse target operating systems requires precise handling of color gradients and font embedding.

### Key Modules:
* **`pptx_gradients.py`**: Translates SVG linear and radial gradient definitions (`<linearGradient>`, `<radialGradient>`) into DrawingML gradient stop XML (`a:gradFill`), preserving color stops, angles, and opacity transitions.
* **`pptx_embedded_fonts.py`**: Manages binary font embedding (`a:font` part attachments within the OOXML package), ensuring custom brand typography renders correctly on target machines even when fonts are not pre-installed.

**Sources:** [docs/powerpoint-svg-mapping.md:48-48]()

---

## 7. Geometric and Preview Utilities

### Key Modules:
* **`svg_position_calculator.py`**: Performs precise coordinate math and bounding-box calculations. It ensures element positioning conforms to registered canvas formats (`ppt169` 1280x720, `ppt43` 1024x768) and validates coordinate finiteness before export. [docs/powerpoint-svg-mapping.md:43-45]()
* **`template_preview_pptx.py`**: Generates rapid visual preview presentations from template bundles, allowing template designers to inspect brand styles, layouts, and typography ramps prior to full deck generation.

**Sources:** [docs/powerpoint-svg-mapping.md:43-45]()

---

## 8. Command Reference and Common Recipes

| Task | Command | Description |
| :--- | :--- | :--- |
| **Standard Export** | `python3 skills/ppt-master/scripts/svg_to_pptx.py <project_path>` | Compiles finalized SVGs into a native `.pptx` file. [docs/animations.md:30-30]() |
| **Export with Transition** | `python3 skills/ppt-master/scripts/svg_to_pptx.py <project_path> -t push` | Applies a specific slide transition effect. [docs/animations.md:31-31]() |
| **Automatic Animations** | `python3 skills/ppt-master/scripts/svg_to_pptx.py <project_path> -a auto --animation-trigger on-click` | Enables automatic element reveal animations with click triggers. [docs/animations.md:36-36]() |
| **Reverse Ingestion** | `python3 skills/ppt-master/scripts/pptx_to_svg.py <source.pptx> <workspace_dir>` | Unpacks and converts an existing PPTX deck into editable SVGs. |
| **Template Preview** | `python3 skills/ppt-master/scripts/template_preview_pptx.py <template_dir>` | Generates a visual preview deck for a template bundle. |

**Sources:** [docs/animations.md:30-38]()

---

# Page: Source Conversion Tools

# Source Conversion Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [AGENTS.md](AGENTS.md)

</details>



The Source Conversion Tools package provides a unified ingestion pipeline for transforming heterogeneous document formats—including PDF, DOCX, PPTX, Excel spreadsheets, and web URLs—into standardized Markdown and structured metadata [AGENTS.md:37-37](), [.github/ISSUE_TEMPLATE/bug_report.yml:18-18](). Managed primarily through the dispatcher script `source_to_md.py`, this toolset serves as the preliminary intake stage for the PPT Master architecture, feeding clean textual hierarchies and extracted assets into project workspaces.

### Overview of Conversion Pipeline and Dispatcher

The top-level entry point `source_to_md.py` examines input file extensions or URL structures and dispatches payloads to specialized sub-scripts residing within the conversion tool suite. Every successful invocation yields a clean Markdown document paired with a companion `conversion_profile.json` metadata file.

| Script / Tool | Supported Formats | Primary Engine / Library | Key Feature |
| :--- | :--- | :--- | :--- |
| `pdf_to_md.py` | `.pdf` | PyMuPDF (`fitz`) | Font-size-based heading and structural segmentation |
| `doc_to_md.py` | `.docx`, `.html`, `.epub`, `.ipynb` | python-docx / Pandoc fallback | Multi-format fallback and native paragraph mapping |
| `ppt_to_md.py` | `.pptx` | python-pptx | Slide-by-slide hierarchical text extraction |
| `excel_to_md.py` | `.xlsx`, `.xlsm` | openpyxl / pandas | Tabular sheet serialization into Markdown tables |
| `web_to_md.py` | URLs (incl. WeChat) | `curl_cffi` / Trafilatura | TLS fingerprint impersonation to bypass anti-scraping blocks |
| `web_to_md.cjs` | URLs (Dynamic DOM) | Node.js / Playwright | Headless browser rendering for heavy JavaScript applications |

**Sources:** [AGENTS.md:37-37](), [.github/ISSUE_TEMPLATE/bug_report.yml:18-18]()

---

### PDF and Document Converters

#### PDF Conversion (`pdf_to_md.py`)
The PDF conversion module utilizes `PyMuPDF` to parse binary layout structures. Rather than treating pages as flat text streams, it computes statistical distributions of font sizes across the document to determine semantic hierarchy, mapping large text spans to Markdown headings (`#`, `##`) while extracting embedded raster graphics into project asset directories.

#### Document and Spreadsheet Ingestion (`doc_to_md.py` & `excel_to_md.py`)
- **`doc_to_md.py`**: Prioritizes native parsing libraries such as `python-docx` for `.docx`, while routing legacy formats (`.doc`, `.odt`, `.rtf`) or markup formats (`.html`, `.epub`) through a system `pandoc` binary fallback.
- **`excel_to_md.py`**: Traverses workbooks using `openpyxl` and `pandas`, serializing individual worksheets into markdown tables to preserve matrix relationships for subsequent chart generation stages.

**Title: Entity Mapping: Source Conversion Dispatcher to Sub-Converters**
```mermaid
graph TD
    CLI["CLI_Input_source_to_md.py"] --> Dispatcher["source_to_md.py"]
    
    Dispatcher -->|"Extension_.pdf"| PDF["pdf_to_md.py"]
    Dispatcher -->|"Extension_.docx_.html"| DOC["doc_to_md.py"]
    Dispatcher -->|"Extension_.pptx"| PPT["ppt_to_md.py"]
    Dispatcher -->|"Extension_.xlsx"| XLS["excel_to_md.py"]
    Dispatcher -->|"URL_Target"| WEB["web_to_md.py"]

    PDF --> Output["Markdown_And_conversion_profile.json"]
    DOC --> Output
    PPT --> Output
    XLS --> Output
    WEB --> Output

    Output --> PM["project_manager.py_import-sources"]
```
**Sources:** [AGENTS.md:37-37](), [.github/ISSUE_TEMPLATE/bug_report.yml:18-18]()

---

### Web Conversion and Fallback Architecture (`web_to_md.py` & `web_to_md.cjs`)

Web ingestion handles remote URLs, documentation portals, and specialized platforms like WeChat articles. It implements a dual-layer strategy to ensure high availability against bot protections.

1. **Primary Python Engine (`web_to_md.py`)**: Leverages `curl_cffi` to mimic modern browser TLS fingerprints, evading strict Cloudflare or corporate gateway blocks. It uses `Trafilatura` to isolate main body content from site boilerplate.
2. **Node.js Fallback Engine (`web_to_md.cjs`)**: Automatically invoked if `curl_cffi` encounters rendering errors or if the target site relies on client-side single-page application (SPA) frameworks. It boots a headless Playwright instance to capture the fully evaluated DOM.

**Title: Web Conversion Flow and Fallback Logic**
```mermaid
graph LR
    Input["URL_Input_web_to_md.py"] --> Check{"TLS_Impersonation_Success?"}
    
    Check -- "Yes" --> PythonLayer["curl_cffi_and_Trafilatura"]
    Check -- "No" --> NodeLayer["web_to_md.cjs_Playwright"]
    
    PythonLayer --> CleanMD["Standardized_Markdown"]
    NodeLayer --> CleanMD
    
    CleanMD --> Profile["conversion_profile.json"]
```
**Sources:** [AGENTS.md:23-24](), [.github/ISSUE_TEMPLATE/bug_report.yml:18-18]()

---

### Markdown Splitting and the Output Contract

Large monolithic source documents are frequently partitioned using `total_md_split.py`. This utility segments extensive Markdown files into logically bounded section chunks, preventing context overflow during AI Strategist analysis.

Every source conversion adheres to a strict shared output contract:
- **Markdown Payload (`.md`)**: Contains cleaned hierarchical text, structural headings, and embedded image path references.
- **Sidecar Metadata (`conversion_profile.json`)**: Emitted alongside the Markdown file, recording source provenance, original file type, character counts, extraction timestamps, and asset manifests.

**Sources:** [AGENTS.md:37-37](), [.github/ISSUE_TEMPLATE/bug_report.yml:18-18]()

---

# Page: Image Generation and Treatment Tools

# Image Generation and Treatment Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [skills/ppt-master/.env.example](skills/ppt-master/.env.example)

</details>



The image generation and treatment subsystem in PPT Master provides a unified, production-grade pipeline for visual asset creation, web search, manipulation, watermarking removal, icon synchronization, and mathematical formula rendering. It orchestrates 14 distinct AI model providers and a suite of specialized Python utilities under `skills/ppt-master/scripts/`.

---

## Multi-Provider Dispatch System (`image_gen.py`)

The core invocation script for image generation is `image_gen.py`, which acts as a dynamic dispatcher. It reads configuration parameters from process environment variables or `.env` files to select and instantiate the appropriate provider backend from the `image_backends/` package [.env.example:5-24]().

### Implementation and Data Flow

1.  **Configuration Resolution**: The dispatcher inspects `IMAGE_BACKEND` to determine which provider class to invoke [.env.example:21-24]().
2.  **Manifest Processing**: In production runs, `--manifest` processes batch requests defined in JSON specifications. It honors `IMAGE_CONCURRENCY` (defaulting to 3, with automatic halving upon encountering rate limits down to a serial fallback of 1) [.env.example:26-29]().
3.  **API Abstraction**: Each backend encapsulates provider-specific HTTP payloads, custom base URLs (`*_BASE_URL`), and model selectors (`*_MODEL`) [.env.example:34-49]().
4.  **Asset Persistence**: Generated assets are written to the local project's image workspace, updating resource manifests from `Pending` to `Generated`.

### System Entity Mapping: Dispatcher to Backends

The following diagram bridges natural language generation requests to the concrete Python code entities handling provider dispatch.

**Image Generation Dispatch Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["User Prompt"]
        NL2["Batch Manifest"]
    end

    subgraph "CodeEntitySpace"
        A["image_gen.py"]
        B[".env File"]
        C["IMAGE_BACKEND"]
        D["GeminiBackend"]
        E["OpenAIBackend"]
        F["QwenBackend"]
        G["ZhipuBackend"]
        H["VolcengineBackend"]
        I["MiniMaxBackend"]
    end

    NL1 --> A
    NL2 --> A
    A --> B
    B --> C
    C -- "selects" --> D
    C -- "selects" --> E
    C -- "selects" --> F
    C -- "selects" --> G
    C -- "selects" --> H
    C -- "selects" --> I
```
Sources: [.env.example:1-116](), [skills/ppt-master/.env.example:1-116]()

---

## Supported Provider Backends (`image_backends/`)

The framework supports 14 backends covering core commercial APIs and specialized third-party providers.

| Provider | Backend Key | Primary Model | Configuration Variables |
| :--- | :--- | :--- | :--- |
| **OpenAI** | `openai` | `gpt-image-2` | `OPENAI_API_KEY`, `OPENAI_MODEL` [.env.example:44-46]() |
| **Gemini** | `gemini` | `gemini-nano-banana-2.1` | `GEMINI_API_KEY`, `GEMINI_MODEL` [.env.example:76-78]() |
| **MiniMax** | `minimax` | `image-01` | `MINIMAX_API_KEY`, `MINIMAX_MODEL` [.env.example:84-86]() |
| **Qwen** | `qwen` | `qwen-image-2.0-pro` | `QWEN_API_KEY`, `QWEN_MODEL` [.env.example:95-97]() |
| **Zhipu** | `zhipu` | `glm-image` | `ZHIPU_API_KEY`, `ZHIPU_MODEL` [.env.example:103-105]() |
| **Volcengine** | `volcengine` | `doubao-seedream-4-5-251128` | `LAS_API_KEY`, `VOLCENGINE_MODEL` [.env.example:111-113]() |
| **Tencent** | `tencent` | `hy-image-v3` | `TENCENT_API_KEY`, `TENCENT_MODEL` [.env.example:121-124]() |

Sources: [.env.example:41-132](), [skills/ppt-master/.env.example:41-167]()

---

## Image Search and Web Sources (`image_search.py`)

When synthetic generation is bypassed or supplemented by real-world assets, `image_search.py` queries the `image_sources/` package to retrieve public-domain or openly licensed photography and illustrations. It enforces license-tier discipline to ensure that retrieved assets comply with presentation usage requirements.

Sources: [.env.example:1-15]()

---

## Image Treatment and Manipulation Subsystem

Beyond generation, the toolchain includes specialized scripts for post-processing and manipulating raster and vector graphical assets.

- **`image_treat.py`**: Applies overarching graphical filters, color adjustments, and padding corrections to match slide design specs.
- **`rotate_images.py`**: Handles programmatic orientation correction for assets captured or generated at incorrect angles.
- **`slice_images.py`**: Splits composite image grids or source strips into individual bounding-box assets for slide placement.
- **`extract_svg_pictures.py`**: Extracts embedded raster graphics out of SVG files into standalone image assets for external treatment or re-embedding.
- **`gemini_watermark_remover.py`**: Targets and neutralizes model-specific watermarks on generated assets using computer vision clean-up routines.
- **`icon_sync.py`**: Synchronizes icon inventories, verifying placeholder mappings against local SVG icon repositories.

### System Entity Mapping: Treatment Subsystem

The diagram below maps natural language treatment commands to the corresponding Python treatment scripts.

**Image Treatment Pipeline Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["Adjust Colors & Padding"]
        N2["Rotate & Correct Orientation"]
        N3["Split Composite Grids"]
        N4["Remove Watermarks"]
        N5["Sync Icons"]
    end

    subgraph "CodeEntitySpace"
        S1["image_treat.py"]
        S2["rotate_images.py"]
        S3["slice_images.py"]
        S4["gemini_watermark_remover.py"]
        S5["icon_sync.py"]
        S6["extract_svg_pictures.py"]
    end

    N1 --> S1
    N2 --> S2
    N3 --> S3
    N4 --> S4
    N5 --> S5
    N1 --> S6
```
Sources: [.env.example:1-10]()

---

## Utility and Mathematical Rendering Tools

### `analyze_images.py`
Performs pre-flight validation on generated or retrieved images. It inspects metadata, dimensions, and file integrity to verify compatibility with slide layout constraints before the `Executor` role embeds them into output containers.

### `latex_render.py`
Converts LaTeX mathematical formulas into high-fidelity transparent PNG assets.

**Formula Rendering Pipeline**
```mermaid
graph LR
    subgraph "Input [formula_manifest.json]"
        L1["LaTeX String Input"]
        L2["DPI and Color Config"]
    end

    subgraph "CodeEntitySpace"
        P1["latex_render.py"]
        P2["Transparency Engine"]
        P3["PNG Generator"]
    end

    subgraph "Output [images/]"
        O1["formula_*.png"]
        O2["Status: Rendered"]
    end

    L1 --> P1
    L2 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> O1
    P3 --> O2
```
Sources: [.env.example:1-10]()

---

## Configuration Pattern (`.env`)

The subsystem uses a provider-specific environment variable schema. 

- **Precedence**: Current process environment variables take precedence over `.env` files [.env.example:5-8]().
- **Resolution Order**: The system evaluates `.env` locations strictly in this order (stopping at the first discovered file):
  1. `./.env` (Current working directory) [.env.example:10-11]()
  2. `<skill-dir>/.env` (Skill installation path) [.env.example:10-12]()
  3. `<repo-root>/.env` (Repository root for clones) [.env.example:10-13]()
  4. `~/.ppt-master/.env` (User-level configuration) [.env.example:10-14]()
- **Deprecations**: Generic variables such as `IMAGE_API_KEY`, `IMAGE_MODEL`, and `IMAGE_BASE_URL` are deprecated in favor of provider-prefixed keys [.env.example:34-39]().

Sources: [.env.example:1-39](), [skills/ppt-master/.env.example:1-35]()

---

# Page: Audio Narration and Live Preview Tools

# Audio Narration and Live Preview Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [docs/audio-narration.md](docs/audio-narration.md)
- [docs/zh/audio-narration.md](docs/zh/audio-narration.md)

</details>



This leaf page details the audio narration pipeline, speech-to-text integration, backend TTS providers (`edge-tts`, ElevenLabs, MiniMax, Qwen TTS, CosyVoice), synchronization utilities (`notes_to_audio.py`, `narration_sync.py`, `sound_sync.py`), the `generate-audio` stage, and the live preview and authoring server (`svg_editor/server.py` backed by `server_common.py`).

Sources: [docs/audio-narration.md:1-8](), [.env.example:1-25]()

## 1. Audio Narration Architecture (`notes_to_audio.py` & `tts_backends/`)

The audio narration subsystem transforms speaker notes into per-slide voiceovers using neural text-to-speech engines [docs/audio-narration.md:7-8](). The entry point script `notes_to_audio.py` reads project speaker notes and dispatches synthesis tasks to backend modules under `tts_backends/`.

### Supported Backends and Authentication
- **`edge-tts`**: Default backend requiring no API key, utilizing Microsoft Edge online neural voices across 90+ locales [docs/audio-narration.md:7-8]().
- **ElevenLabs**: Requires `ELEVENLABS_API_KEY`, supporting professional multilingual speech and custom `voice_id` [docs/audio-narration.md:7-8](), [docs/audio-narration.md:78-81]().
- **MiniMax**: Requires `MINIMAX_API_KEY`, providing high-quality Chinese and multilingual speech generation [docs/audio-narration.md:7-8](), [docs/audio-narration.md:84-89]().
- **Qwen TTS**: Requires `DASHSCOPE_API_KEY` (via DashScope), audio-only synthesis without provider timestamps [docs/audio-narration.md:7-8](), [docs/audio-narration.md:92-97]().
- **CosyVoice**: Requires `DASHSCOPE_API_KEY`, supporting advanced voice design and timestamp-capable synthesis [docs/audio-narration.md:7-8](), [docs/audio-narration.md:100-104]().

### Narration Data Flow Diagram
This diagram bridges natural language user intent to the code entities (`notes_to_audio.py`, `tts_backends/`) responsible for audio generation and subtitle creation.

"Natural Language to Code Entity Space: Audio Generation Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Prompt: 'Generate Japanese female narration'"]
        NotesFile["Speaker Notes (Prose)"]
    end

    subgraph "Code Entity Space"
        Script["notes_to_audio.py"]
        Dispatcher["tts_backends/ Dispatcher"]
        
        subgraph "Backend Modules"
            EdgeBackend["edge_tts_backend.py"]
            ElevenBackend["elevenlabs_backend.py"]
            MiniMaxBackend["minimax_backend.py"]
            QwenBackend["qwen_backend.py"]
            CosyBackend["cosyvoice_backend.py"]
        end
        
        OutputDir["<project_path>/audio/"]
        Manifest["manifest.json"]
    end

    UserReq -->|Invokes| Script
    NotesFile -->|Reads Prose| Script
    Script -->|Dispatches| Dispatcher
    Dispatcher --> EdgeBackend
    Dispatcher --> ElevenBackend
    Dispatcher --> MiniMaxBackend
    Dispatcher --> QwenBackend
    Dispatcher --> CosyBackend
    
    EdgeBackend -->|Writes .mp3 & .srt| OutputDir
    ElevenBackend -->|Writes .mp3 & .srt| OutputDir
    MiniMaxBackend -->|Writes .mp3 & .srt| OutputDir
    QwenBackend -->|Writes .mp3 Only| OutputDir
    CosyBackend -->|Writes .mp3 & .srt| OutputDir
    OutputDir -->|Records SHA-256 Fingerprint| Manifest
```
Sources: [docs/audio-narration.md:7-14](), [docs/audio-narration.md:73-105]()

---

## 2. Narration and Sound Synchronization (`narration_sync.py` & `sound_sync.py`)

Once audio files and provider SRT timestamps are generated, synchronization tools align presentation animations and sound effects with the audio timeline.

### `narration_sync.py`
- **Fingerprinting**: `narration_sync.py fingerprint <project_path>` computes fingerprints of the page-local SRT and canonical `animations.json` [docs/audio-narration.md:111-112]().
- **Animation Derivation**: `narration_sync.py animations <project_path>` maps SVG content groups to numbered SRT cues, producing click-free `narration_animations.json` where animations wait for specific subtitle cues [docs/audio-narration.md:14](), [docs/audio-narration.md:113-115]().
- **Deck-Wide SRT**: Derives a unified `<project_path>/audio/total.srt` aligned to the final PPTX timeline [docs/audio-narration.md:14]().

### `sound_sync.py`
- Handles direct MP4 delivery sound mixes, merging independent float SFX WAV stems into the final audio track while preserving the video stream [docs/audio-narration.md:17]().

Sources: [docs/audio-narration.md:14](), [docs/audio-narration.md:17](), [docs/audio-narration.md:111-116]()

---

## 3. The `generate-audio` Stage Workflow

The `generate-audio` workflow stage orchestrates the end-to-end execution of notes conversion, voice catalog resolution, audio synthesis, embedding, and optional video mixing.

### Execution Steps
1. **Notes Validation**: Verifies speaker notes are formatted as pure spoken prose without stage markers [docs/audio-narration.md:23]()
2. **Voice Recommendations**: Recommends 3-6 voice candidates with tone descriptions based on locale and density [docs/audio-narration.md:24]()
3. **Synthesis & Provenance**: Writes audio/SRT files and atomically records `audio/manifest.json` with SHA-256 fingerprints [docs/audio-narration.md:13-26]()
4. **PPTX Embedding**: Re-exports the presentation via `svg_to_pptx.py --recorded-narration audio` with configurable transition floors and padding [docs/audio-narration.md:15](), [docs/audio-narration.md:36-39]()

Sources: [docs/audio-narration.md:21-30](), [docs/audio-narration.md:36-39]()

---

## 4. Live Preview and Authoring Server (`svg_editor/server.py` & `server_common.py`)

The live preview and authoring server provides real-time SVG rendering and interactive review capabilities before audio generation or final export.

### Implementation & Security Model
- **`svg_editor/server.py`**: Runs a local authoring and preview web server that renders SVG slides dynamically, allowing visual inspection, commentary placement, and live editing of elements.
- **`server_common.py`**: Enforces strict security constraints for local development servers, handling port binding, CORS policies, request validation, and safe file-system access bounds within the project workspace.

### Live Preview Architecture & Code Association
This diagram connects user editing actions to the server and security validation modules.

"Natural Language to Code Entity Space: Live Preview & Server Model"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User: Inspect slide layout & edit SVG live"]
        BrowserView["Browser Preview UI"]
    end

    subgraph "Code Entity Space"
        ServerModule["svg_editor/server.py"]
        SecurityModel["server_common.py"]
        Workspace["<project_path>/svg_output/"]
        Renderer["Live SVG Renderer"]
    end

    UserAction -->|Interacts| BrowserView
    BrowserView -->|HTTP Request| ServerModule
    ServerModule -->|Validates Path & Origin| SecurityModel
    SecurityModel -->|Access Granted| Workspace
    Workspace -->|Load SVG| Renderer
    Renderer -->|Render Stream| BrowserView
```
Sources: [5.7 Purpose Statement](), [AGENTS.md:33-33]()

---

# Page: Video Production Tools

# Video Production Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/animations.md](docs/animations.md)
- [docs/audio-narration.md](docs/audio-narration.md)
- [docs/zh/animations.md](docs/zh/animations.md)

</details>



## Purpose and Scope

This section documents the video production and multimedia pipeline within PPT Master. It covers motion planning (`video_motion_plan.py`), animation configuration (`animation_config.py` and the `customize-animations` stage), audio-visual synchronization (`video_sound_mix.py`), subtitle extraction (`video_subtitles.py`), and native Windows MP4 delivery (`powerpoint_video.py`), translating static DrawingML presentations into fully narrated, animated video artifacts.

Sources: `docs/audio-narration.md:1-20`, `docs/animations.md:1-15`

---

## 1. Video Pipeline Architecture & Design Reference

The video pipeline transforms static SVG layouts and speaker notes into timed audio tracks, synchronized object animations, aligned subtitles, and ultimately native MP4 video files via PowerPoint's COM automation bridge. The baseline design contracts and aesthetic rules are anchored in reference specifications.

### Diagram: Video Pipeline Architecture (Natural Language to Code Entity)

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User Video Request"]
        NL2["Speaker Notes Prose"]
    end
    subgraph "Code Entity Space"
        NL1 --> SCR1["skills/ppt-master/scripts/video_motion_plan.py"]
        NL2 --> SCR2["skills/ppt-master/scripts/notes_to_audio.py"]
        SCR1 --> CFG["skills/ppt-master/scripts/animation_config.py"]
        SCR2 --> MIX["skills/ppt-master/scripts/video_sound_mix.py"]
        CFG --> EXP["skills/ppt-master/scripts/svg_to_pptx.py"]
        MIX --> EXP
        EXP --> VID["skills/ppt-master/scripts/powerpoint_video.py"]
        VID --> SUB["skills/ppt-master/scripts/video_subtitles.py"]
    end
```

Sources: `docs/audio-narration.md:21-28`, `docs/animations.md:7-12`

---

## 2. Motion Planning (`video_motion_plan.py`)

Motion planning bridges slide layout structures and temporal narration constraints. The `video_motion_plan.py` script computes deterministic object pacing, entrance sequences, and transition timings based on content group topologies and speaker notes length.

* **Canvas & Pacing Analysis**: Evaluates layout density and groups SVG elements into logical animation targets (`<g id="...">` tags).
* **Timing Inheritance**: Automatically calculates page-start floors, minimum display durations, and trailing padding to ensure animations never overlap with page transition windows.

Sources: `docs/animations.md:100-112`, `docs/audio-narration.md:32-42`

---

## 3. Animation Configuration and Customization (`animation_config.py`)

When default deck-wide settings are insufficient, granular control is maintained via sidecar JSON files (`animations.json` and `narration_animations.json`) managed through `animation_config.py`.

### Key Operations

* **Group Listing**: Scans project assets to expose valid target IDs.
* **Validation**: Ensures all sidecar entries map to valid canonical animation keys (203 native PowerPoint presets across entrance, emphasis, path, and exit categories).

```bash
python3 skills/ppt-master/scripts/animation_config.py list-groups <project>
python3 skills/ppt-master/scripts/animation_config.py validate <project>
python3 skills/ppt-master/scripts/svg_to_pptx.py <project>
```

Sources: `docs/animations.md:171-193`

---

## 4. Audio Narration & Sound Mixing (`video_sound_mix.py`)

When direct MP4 delivery incorporates animation sound cues or background audio stems, `video_sound_mix.py` handles multi-track audio composition.

### Diagram: Audio-Visual Synchronization Dataflow

```mermaid
graph TD
    subgraph "Audio Entity Space"
        AUD["audio/manifest.json"] --> MIXER["skills/ppt-master/scripts/video_sound_mix.py"]
        SFX["sounds/ namespace WAVs"] --> MIXER
    end
    subgraph "Rendering Space"
        MIXER --> WAV["Float SFX WAV Stem"]
        WAV --> FINAL["Final Mixed MP4 Output"]
        FINAL --> RCP["JSON Receipt Proof"]
    end
```

* **SFX Stem Generation**: Produces independent float SFX WAV tracks from project-relative audio assets.
* **Receipt Verification**: Generates a JSON receipt confirming that audio stems reached the final delivery stream without modifying underlying video tracks.

Sources: `docs/audio-narration.md:14-18`

---

## 5. Subtitle Extraction & Alignment (`video_subtitles.py`)

Subtitles are generated as page-local SRT files (`.srt`) derived from provider timing metadata during Text-to-Speech synthesis.

* **Cue Regrouping**: Word and character level timings from TTS providers (Edge, ElevenLabs, MiniMax, CosyVoice) are aggregated into clean, page-local subtitle cues starting from a `00:00:00,000` origin.
* **Post-Export Alignment**: `video_subtitles.py` aligns frozen narration text against the final compiled audio track to create delivery-ready sidecar SRT files.

Sources: `docs/audio-narration.md:9-16`

---

## 6. Native MP4 Delivery (`powerpoint_video.py`)

Final video compilation is executed via `powerpoint_video.py`, which leverages PowerPoint's native COM automation layer on Windows.

* **COM Automation**: Delegates the compiled narrated PPTX to Microsoft PowerPoint 2016+ background rendering services.
* **Encoder Polling**: Blocks and polls the native MP4 export engine until the rendering process successfully outputs an H.264/AAC MP4 file or raises an exception.
* **Alternative Capture Mode**: As an explicit fallback, desktop PowerPoint can render full-screen presentations while system audio capture records real-time presentation picture and audio streams, bypassing the automated encoder.

Sources: `docs/audio-narration.md:16-18`

---

# Page: Visualization Recall and Chart Tools

# Visualization Recall and Chart Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical-design.md](docs/technical-design.md)
- [docs/templates-guide.md](docs/templates-guide.md)

</details>



The Visualization Recall and Chart Tools system provides a structured mechanism for the **Strategist** and **Quick Generate** agents to select, validate, and instantiate complex visual components. It bridges the gap between natural language planning and technical SVG implementation by maintaining a registry of 70+ chart templates and 6 specialized table structures.

## Overview and Purpose

This subsystem ensures that the AI agents do not hallucinate visualization structures but instead recall verified templates from the `templates/charts/` and `templates/tables/` libraries. It utilizes a dual-registry system (`charts_index.json` and `tables_index.json`), explicit planning vocabularies, and dedicated Python scripts (`visualization_recall.py`, `visualization_catalog.py`, `chart_recall.py`, and `semantic_table.py`) to guide the AI in selecting and formatting the most appropriate visual for the data at hand [skills/ppt-master/scripts/visualization_recall.py:1-15]().

### Key Components
*   **`visualization_recall.py`**: The primary CLI tool for searching, recalling, and validating visualization selections [skills/ppt-master/scripts/visualization_recall.py:20-45]().
*   **`visualization_catalog.py`**: Manages template catalog metadata aggregation and dynamic listing across chart and table categories [skills/ppt-master/scripts/visualization_recall.py:46-60]().
*   **`chart_recall.py`**: A compatibility wrapper that redirects legacy chart recall requests to the unified visualization recall system [skills/ppt-master/scripts/chart_recall.py:1-10]().
*   **`semantic_table.py`**: Handles structured semantic table generation, layout calculations, and cell data population for complex tables [skills/ppt-master/scripts/visualization_recall.py:61-80]().
*   **Planning Vocabularies**: `chart-vocabulary.md` and `table-vocabulary.md` provide mapping from intent (e.g., "Comparison", "Trend") to specific template IDs [skills/ppt-master/references/chart-vocabulary.md:1-50]().
*   **Page Visualizations Contract**: The structured JSON block within `design_spec.md` or `spec_lock.md` that binds a slide to a specific chart or table template [docs/technical-design.md:80-95]().
*   **Verify-Charts Stage**: An explicit validation stage (`stages/verify-charts.md`) that inspects compiled visualizations against data constraints before export [docs/technical-design.md:96-110]().

**Sources:** [skills/ppt-master/scripts/visualization_recall.py:1-80](), [skills/ppt-master/scripts/chart_recall.py:1-10](), [docs/technical-design.md:80-110](), [skills/ppt-master/references/chart-vocabulary.md:1-50]()

---

## Dual-Registry and Vocabulary System

The visualization engine relies on static JSON indexes stored alongside template directories to enable fast programmatic lookup without directory scanning overhead.

### Registries (`charts_index.json` & `tables_index.json`)
*   **`charts_index.json`**: Indexes over 70 SVG chart templates categorized by data relationship (comparison, distribution, composition, trend, correlation) [skills/ppt-master/templates/charts/README.md:1-40]().
*   **`tables_index.json`**: Indexes specialized table layouts including comparison matrices, feature matrices, hierarchical tables, metric tables, and rating matrices [skills/ppt-master/templates/tables/README.md:1-65]().

### Vocabularies
The planning layer uses Markdown reference files (`chart-vocabulary.md` and `table-vocabulary.md`) to constrain model output. When an agent determines a slide requires quantitative representation, it references these vocabularies to match analytical intent with an admissible template ID.

| Template ID | Purpose | Key Features |
| :--- | :--- | :--- |
| `comparison_matrix` | Comparing 3-5 entities across multiple axes | Support for checkmarks, pros/cons, and highlights [skills/ppt-master/templates/tables/README.md:10-25](). |
| `feature_matrix` | Detailed product or service feature breakdown | Categorized rows with boolean or text status [skills/ppt-master/templates/tables/README.md:26-40](). |
| `hierarchical_table` | Multi-level data with parent/child relationships | Indented rows and grouped headers [skills/ppt-master/templates/tables/README.md:41-50](). |
| `metric_table` | High-density data with KPI focus | Emphasis on numeric values and delta indicators [skills/ppt-master/templates/tables/README.md:51-60](). |
| `rating_matrix` | Qualitative assessment (e.g., 1-5 stars) | Integrated star/Harvey ball icons [skills/ppt-master/templates/tables/README.md:61-65](). |

**Sources:** [skills/ppt-master/templates/charts/README.md:1-40](), [skills/ppt-master/templates/tables/README.md:1-65](), [skills/ppt-master/references/chart-vocabulary.md:1-50]()

---

## Core Python Toolchain

The script suite under `skills/ppt-master/scripts/` implements parsing, lookup, and validation logic.

### Implementation Details

*   **`visualization_recall.py`**: Aggregates data from both `charts/` and `tables/` directories to create a unified search and recall interface [skills/ppt-master/scripts/visualization_recall.py:85-100]().
*   **`visualization_catalog.py`**: Exposes catalog metadata listing functions used by preview and authoring tools [skills/ppt-master/scripts/visualization_recall.py:46-60]().
*   **`chart_recall.py`**: A lightweight wrapper script maintaining backward compatibility for legacy workflows calling chart-specific recall commands [skills/ppt-master/scripts/chart_recall.py:1-10]().
*   **`semantic_table.py`**: Parses table semantic definitions, validates data cell structures, and assists the Executor in generating compliant XML/SVG table grids [skills/ppt-master/scripts/visualization_recall.py:61-80]().

### System Interaction Diagram
This diagram shows the interaction between the AI Roles and the Recall Tool during the generation pipeline.

**Role-Tool Interaction Flow**
```mermaid
sequenceDiagram
    participant S as "StrategistRole"
    participant R as "visualization_recall.py"
    participant I as "charts_index.json"
    participant E as "ExecutorRole"

    S->>R: "search('growth trend')"
    R->>I: "Query metadata"
    I-->>R: "Return [line_chart, area_chart]"
    R-->>S: "Return IDs & Descriptions"
    S->>R: "recall line_chart"
    R-->>S: "Return Data Schema & SVG Skeleton"
    S->>S: "Write page_visualizations to design_spec.md"
    Note over S,E: "Stage 2 Confirmation Gate"
    E->>R: "validate page_visualizations"
    R-->>E: "Validation Success"
    E->>E: "Author SVG slide using Skeleton"
```
**Sources:** [skills/ppt-master/scripts/visualization_recall.py:85-190](), [skills/ppt-master/SKILL.md:60-75](), [docs/technical-design.md:75-110]()

---

## Data Flow, Verification Stage, and Contract

The visualization pipeline binds natural language intent to concrete code structures through structured contracts and validation gates.

### Natural Language to Code Entity Space
The following diagram illustrates how abstract user requirements are mapped to concrete code entities in the visualization system.

**Visualization Mapping Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User: 'Show me market share trend'"] --> B["StrategistIntent: 'TrendAnalysis'"]
    end

    subgraph "PlanningSpaceMarkdown"
        B --> C["chart-vocabulary.md"]
        C --> D["ID: line_chart_standard"]
    end

    subgraph "CodeEntitySpacePythonJSON"
        D --> E["visualization_recall.py recall line_chart_standard"]
        E --> F["charts_index.json Registry"]
        F --> G["templates/charts/line_chart_standard.svg"]
        G --> H["ExecutorRole: authoring svg_output/"]
    end
```
**Sources:** [skills/ppt-master/scripts/visualization_recall.py:120-180](), [skills/ppt-master/references/chart-vocabulary.md:1-50](), [AGENTS.md:20-30]()

### The `page_visualizations` Contract and `verify-charts` Stage
1.  **Contract Definition**: Each slide incorporating a visual defines a `page_visualizations` block in `design_spec.md`, declaring the template ID, data series, axes labels, and value constraints [docs/technical-design.md:80-95]().
2.  **Validation Execution**: The `verify-charts` stage (`stages/verify-charts.md`) executes `visualization_recall.py validate` against the project spec to verify series counts and numeric types before final export [docs/technical-design.md:96-110]().
3.  **Locking**: Selected visualization metadata is permanently recorded in `spec_lock.md` to prevent unintended drift during downstream rendering [docs/technical-design.md:120-135]().

**Sources:** [docs/technical-design.md:80-135](), [skills/ppt-master/scripts/visualization_recall.py:160-190]()

---

# Page: Template and Design System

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

# Page: Chart and Table Template Library

# Chart and Table Template Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/templates-guide.md](docs/templates-guide.md)
- [docs/zh/templates-guide.md](docs/zh/templates-guide.md)

</details>



## Purpose and Scope

The Chart and Table Template Library provides over 70 standardized SVG visualization templates and 6 specialized table structures housed under `templates/charts/` and `templates/tables/`. These templates serve as reusable building blocks that the **Executor** roles reference during content generation to maintain visual consistency and native PowerPoint compatibility [docs/templates-guide.md:7-8](). The library is organized by analytical complexity and functional category, enabling the **Strategist** and **Executor** roles to select visualizations ranging from simple KPI cards to complex strategic frameworks like Porter's Five Forces [docs/templates-guide.md:141-150]().

All templates adhere to strict technical constraints regarding supported SVG features and are optimized for conversion to native PowerPoint DrawingML shapes via the `svg_to_pptx.py` pipeline [docs/templates-guide.md:145-150]().

---

## Registry Structure and Programmatic Lookups

The library is partitioned into two main JSON registries (`charts_index.json` and `tables_index.json`) that allow AI roles and helper scripts to perform programmatic lookups of available visualization assets without scanning raw file directories [docs/templates-guide.md:141-150]().

### Natural Language Space to Code Entity Space: Visualization Recall

The following diagram maps high-level user and AI intent in the natural language space to the precise Python modules and index registries responsible for locating templates.

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["User_Query: 'Create a comparative market matrix'"]
        NL2["Strategist_Intent: 'Select strategic framework or chart type'"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE1["visualization_recall.py"]
        CE2["chart_recall.py"]
        CE3["visualization_catalog.py"]
        CE4["charts_index.json"]
        CE5["tables_index.json"]
    end

    NL1 --> CE1
    NL2 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
    CE3 --> CE5
```

**Sources:** [docs/templates-guide.md:141-150]()

---

## Visualization Template Categories (`templates/charts/`)

The 70+ chart templates under `templates/charts/` are categorized into distinct functional groupings based on their analytical application:

1. **Charts and Metrics (Quantitative)**: Standard data visualizations including KPI cards, bar charts, line graphs, and gauges for statistical evidence and metrics tracking [docs/templates-guide.md:141-150]().
2. **Infographics**: Step-by-step lists, sequential breakdowns, and comparison blocks used for structured conceptual explanations [docs/templates-guide.md:141-150]().
3. **Process Diagrams**: Timelines, Gantt charts, and directional flow diagrams illustrating workflows or chronological events [docs/templates-guide.md:141-150]().
4. **Relationship Diagrams**: Organizational charts, hierarchies, and radial or pyramid structures showing structural relationships [docs/templates-guide.md:141-150]().
5. **Strategic Frameworks (Qualitative)**: Consulting models such as SWOT analyses, PESTEL matrices, and Porter's Five Forces grids used primarily within specialized styles [docs/templates-guide.md:141-150]().

**Sources:** [docs/templates-guide.md:141-150]()

---

## Table Template Library (`templates/tables/`)

The `templates/tables/` directory contains 6 specialized table templates designed for high-density information display. These focus on strict cell alignment, multi-column metrics, and structured comparison logic.

| Template ID | Description | Typical Use Case |
| :--- | :--- | :--- |
| `comparison_matrix` | Side-by-side product or service comparison. | Vendor selection, pricing tiers [docs/templates-guide.md:141-150](). |
| `feature_matrix` | Checkmark-based availability grid. | Software feature comparisons [docs/templates-guide.md:141-150](). |
| `hierarchical_table` | Nested rows with parent-child relationships. | Financial breakdowns, org summaries [docs/templates-guide.md:141-150](). |
| `metric_table` | Multi-column quantitative data grid. | Performance reporting, data appendices [docs/templates-guide.md:141-150](). |
| `rating_matrix` | Qualitative scores (stars/Harvey balls). | Capability assessments, risk ratings [docs/templates-guide.md:141-150](). |
| `record_table` | Row-heavy detailed logs. | Transaction histories, audit trails [docs/templates-guide.md:141-150](). |

**Sources:** [docs/templates-guide.md:141-150]()

---

## Template Authoring Conventions (`VISUALIZATION_TEMPLATE_AUTHORING.md`)

Conventions outlined in `VISUALIZATION_TEMPLATE_AUTHORING.md` govern how new chart and table SVGs must be structured to ensure compatibility with downstream Python processing and DrawingML conversion tools [docs/templates-guide.md:141-150]().

### Natural Language Space to Code Entity Space: Authoring & Processing Pipeline

The following diagram connects authoring specifications to the execution scripts that validate and compile templates into PowerPoint deliverables.

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Authoring_Conventions: VISUALIZATION_TEMPLATE_AUTHORING.md"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B["templates/charts/ and templates/tables/"]
        C["skills/ppt-master/scripts/finalize_svg.py"]
        D["skills/ppt-master/scripts/svg_quality_checker.py"]
        E["skills/ppt-master/scripts/svg_to_pptx.py"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```

**Sources:** [docs/templates-guide.md:141-150]()

---

## Customization and Integration Pipeline

When an **Executor** role instantiates a chart or table template, the asset undergoes a rigorous post-processing and validation workflow before final export:

1. **Icon and Asset Resolution**: Templates use placeholder attributes like `<use data-icon="imported/name">`, which are processed and replaced with canonical vector paths by `finalize_svg.py` [docs/templates-guide.md:141-150]().
2. **Color and Typography Mapping**: Default inline `fill` and `stroke` parameters are overridden using the active color roles and typography ramps defined in the project's specification [docs/templates-guide.md:141-150]().
3. **Quality Validation**: `svg_quality_checker.py` enforces compliance by rejecting unsupported SVG features (such as `<style>`, `class`, `filter`, and `foreignObject` tags) that cannot be natively rendered in PowerPoint [docs/templates-guide.md:141-150]().
4. **DrawingML Compilation**: The validated SVG structures are converted into native PowerPoint shapes, charts, and table objects via `svg_to_pptx.py` [docs/templates-guide.md:141-150]().

**Sources:** [docs/templates-guide.md:141-150]()

---

# Page: Icon and Sound Library

# Icon and Sound Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/templates-guide.md](docs/templates-guide.md)

</details>



The Icon and Sound Library provides a standardized repository of over 11,600 pre-designed SVG icons and a curated set of audio assets integrated into the PPT Master generation pipeline. This library establishes a consistent visual and auditory vocabulary for data visualizations, technical diagrams, and narrated slide decks. The icon collection spans five distinct vector styles, while the sound library supplies interface and atmospheric assets managed via dedicated synchronization scripts and vocabularies.

Sources: [docs/templates-guide.md:1-91](), [AGENTS.md:40-40]()

---

## Icon Library Collections and Directory Structure

The physical library resides within the `templates/icons/` hierarchy, permitting both global library access and project-specific asset integration. 

| Collection | Approximate Count | Style Category | Primary Design Application |
| :--- | :--- | :--- | :--- |
| **chunk-filled** | 640 | Solid Fill | Sharp geometric icons for high-contrast list markers and bold emphasis. |
| **tabler-filled** | 1,000+ | Solid Fill | Rounded solid shapes optimized for UI elements and status indicators. |
| **tabler-outline** | 5,000+ | Stroke / Outline | Modern, lightweight line icons with uniform stroke weights for diagrams. |
| **phosphor-duotone** | 1,200+ | Duotone | Two-tone vector icons providing visual depth for modern interfaces. |
| **simple-icons** | 3,400+ | Brand Logos | Official vector brand marks for technology stacks and corporate partners. |

Sources: [docs/templates-guide.md:1-91](), [AGENTS.md:40-40]()

```text
skills/ppt-master/templates/icons/
├── chunk-filled/         # 640 sharp geometric icons
├── tabler-filled/        # 1000+ rounded fill icons
├── tabler-outline/       # 5000+ stroke icons
├── phosphor-duotone/     # 1200+ duotone icons
├── simple-icons/         # 3400+ brand logos
└── imported/             # Canonical imported vector assets for templates
```

Sources: [docs/templates-guide.md:1-91](), [AGENTS.md:40-40]()

---

## Data-Icon Placeholder Integration and Synchronization

PPT Master decouples icon authoring from complex path generation by using lightweight XML placeholders during the AI Executor authoring phase. The `finalize_svg.py` pipeline and supporting scripts resolve these placeholders prior to DrawingML export.

### Placeholder Syntax and Execution
Executors invoke icons inside SVG documents using the `<use>` element accompanied by a `data-icon` attribute:

```xml
<use data-icon="rocket" x="100" y="200" width="48" height="48" fill="#0076A8"/>
```

*   `data-icon`: Identifies the target icon filename (omitting the `.svg` suffix). Project-level assets use the `imported/<name>` namespace.
*   `x`, `y`, `width`, `height`: Bounding box coordinates determining positioning and scaling.
*   `fill`: Hexadecimal color override injected into path elements during resolution.

The `icon_sync.py` utility script validates local inventory catalogs, verifies file integrity across collections, and ensures indexing consistency for runtime lookup.

Sources: [docs/templates-guide.md:1-91](), [AGENTS.md:45-45]()

### Data Flow: Natural Language to Icon Entity

```mermaid
graph TD
    subgraph "Natural Language Space"
        Concept["AI Concept: 'Add a growth icon'"]
        Style["Style Choice: 'Duotone'"]
    end

    subgraph "Executor Code Entity"
        Executor["Executor_Role"]
        Placeholder["SVG: &lt;use data-icon='chart-line-up' ... /&gt;"]
    end

    subgraph "Tool Entity Space"
        Finalize["finalize_svg.py"]
        EmbedIcons["embed_icons.py"]
        IconLib["templates/icons/phosphor-duotone/chart-line-up.svg"]
    end

    Concept --> Executor
    Style --> Executor
    Executor --> Placeholder
    Placeholder --> Finalize
    Finalize --> EmbedIcons
    EmbedIcons --> IconLib
    IconLib --> FinalSVG["svg_final/slide_1.svg"]
```

Sources: [docs/templates-guide.md:1-91](), [AGENTS.md:45-45]()

---

## Sound Library and Vocabulary Management

The sound library supplies audio files used for slide transitions, UI interactions, and background environments during automated video or audio generation workflows.

### Sound Collections and Structure
Audio assets are organized under `skills/ppt-master/templates/sounds/`:
*   **bigsoundbank**: Environmental and atmospheric audio samples.
*   **kenney-interface**: Modern user interface feedback sounds.
*   **kenney-ui**: Classic interface and click assets.

### Management Infrastructure
*   **sound-vocabulary.md**: Establishes the mapping rules between semantic intents (e.g., success, alert, transition) and corresponding audio assets.
*   **sounds_index.json**: The programmatic registry utilized for fast asset lookup during build routines.
*   **sound_sync.py**: Manages audio asset synchronization, validation, and manifest generation across project boundaries.

Sources: [AGENTS.md:40-40](), [AGENTS.md:45-45]()

### Data Flow: Sound Intent to Audio Entity

```mermaid
graph TD
    subgraph "Natural Language Space"
        Intent["AI Intent: 'Slide Transition Sound'"]
        Tone["Tone: 'Professional/Subtle'"]
    end

    subgraph "Planning Entity Space"
        Vocab["sound-vocabulary.md"]
        Index["sounds_index.json"]
    end

    subgraph "Execution Entity Space"
        Sync["sound_sync.py"]
        Narration["notes_to_audio.py"]
        AudioFile["templates/sounds/kenney-interface/transition.mp3"]
    end

    Intent --> Vocab
    Tone --> Vocab
    Vocab --> Index
    Index --> Sync
    Sync --> Narration
    Narration --> AudioFile
```

Sources: [AGENTS.md:40-40](), [AGENTS.md:45-45]()

---

## Technical Specifications and Constraints

To ensure strict compatibility with `svg_to_pptx.py` and downstream PowerPoint DrawingML translation, all integrated icons must adhere to strict vector standards:

| Parameter | Specification Constraint |
| :--- | :--- |
| **ViewBox** | Standardized to `0 0 16 16`, `0 0 24 24`, or `0 0 32 32` depending on collection. |
| **Styling** | Must rely entirely on inline `fill` or `stroke` attributes; CSS `<style>` blocks or class sheets are strictly banned. |
| **Element Complexity** | Basic paths, lines, and polylines are permitted; advanced features like `mask`, `foreignObject`, `symbol`, and `filter` are forbidden. |
| **DrawingML Target** | Flattened into native `<a:path>` structures enclosed within PowerPoint shape elements (`<p:sp>`). |

Sources: [docs/templates-guide.md:1-91](), [AGENTS.md:45-45]()

---

# Page: Design Guidelines and Spec Schemas

# Design Guidelines and Spec Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical-design.md](docs/technical-design.md)
- [docs/templates-architecture.md](docs/templates-architecture.md)

</details>



## Purpose and Scope

This document specifies the design constraints and specifications that govern all AI-generated SVG content in the PPT Master system. These guidelines define canvas formats, color systems, typography hierarchies, layout grids, and the logical principles that the Strategist and Executor roles must follow. 

The system relies on a central "Design Spec" created by the **Strategist** and locked via `spec_lock.md` to ensure visual consistency across multi-page generation.

Sources: [docs/technical-design.md:1-15]()

---

## Canvas Format System

The system supports 9+ canvas formats through a centralized format registry that defines dimensions, aspect ratios, and usage contexts. This registry is the single source of truth for all canvas specifications.

### Format Registry Structure

The canvas format system is implemented in `scripts/project_utils.py` as the `CANVAS_FORMATS` dictionary [scripts/project_utils.py:11-50](). It provides the standard `viewBox` coordinates used by the AI to position elements.

### Format Categories and Specifications

| Category | Format ID | Dimensions | Aspect Ratio | Primary Use Case |
|----------|-----------|------------|--------------|------------------|
| **Presentation** | `ppt169` | 1280×720 | 16:9 | Modern business presentations |
| | `ppt43` | 1024×768 | 4:3 | Traditional projector formats |
| **Social Media** | `xiaohongshu` | 1242×1660 | 3:4 | Knowledge sharing (RED) |
| | `moments` | 1080×1080 | 1:1 | WeChat Moments/Posters |
| | `story` | 1080×1920 | 9:16 | Vertical Short Video/Stories |
| **Marketing** | `wechat` | 1080×1920 | 9:16 | WeChat article headers |
| **Print** | `a4` | 2480×3508 | A4 | Print documents, PDF reports |

### Canvas Format Selection Flow

Title: Canvas Selection Logic
```mermaid
graph TB
    UserInput["User Input Document"] --> Strategist["Strategist Role / strategist.md"]
    
    Strategist --> Analyze["Analyze Use Case"]
    
    Analyze --> Horizontal{Content Orientation?}
    Horizontal -->|"Wide/Comparative"| PPT169["CANVAS_FORMATS['ppt169']<br/>viewBox='0 0 1280 720'"]
    Horizontal -->|"Traditional"| PPT43["CANVAS_FORMATS['ppt43']<br/>viewBox='0 0 1024 768'"]
    
    Analyze --> Vertical{Content Orientation?}
    Vertical -->|"Mobile-first"| XHS["CANVAS_FORMATS['xiaohongshu']<br/>viewBox='0 0 1242 1660'"]
    Vertical -->|"Full-screen"| Story["CANVAS_FORMATS['story']<br/>viewBox='0 0 1080 1920'"]
    
    Analyze --> Square{Content Orientation?}
    Square -->|"Single focus"| Moments["CANVAS_FORMATS['moments']<br/>viewBox='0 0 1080 1080'"]
    
    PPT169 --> Execute["Executor Role / executor-base"]
    PPT43 --> Execute
    XHS --> Execute
    Story --> Execute
    Moments --> Execute
    
    Execute --> SVG["Canonical SVG Output / svg_output/"]
```

Sources: [scripts/project_utils.py:11-50](), [skills/ppt-master/references/canvas-formats.md:1-20]()

---

## Color System Architecture

The system utilizes an 8-role color scheme defined in the `design_spec.md`. This ensures that every element (background, text, emphasis) has a programmatic color mapping.

### 8-Role Color Scheme

Colors are assigned specific functional roles to maintain semantic consistency across the deck.

| Role | Purpose |
|------|---------|
| **Background** | Page background |
| **Secondary bg** | Card / region background |
| **Primary** | Title, schematic lines, primary box stroke |
| **Accent** | Key data, highlighted path, focus elements |
| **Secondary accent** | Gradient transitions, secondary emphasis |
| **Body text** | Main body text |
| **Secondary text** | Captions, annotations |
| **Border/divider** | Card borders, divider lines |

### Implementation in Code Space

The color scheme is defined in the `design_spec.md` and then "locked" into `spec_lock.md`. The **Executor** roles read these hex codes to apply `fill` and `stroke` attributes to SVG elements. The `spec_lock.md` file serves as the runtime constant file for the generation phase.

Sources: [docs/templates-architecture.md:60-65](), [skills/ppt-master/references/shared-standards-core.md:10-25]()

---

## Typography Rules

The system follows a strict **font-size ramp** based on the "Body" text size. All other elements must scale proportionally (0.5x to 5.0x).

### Typography Hierarchy

**Baseline**: Body font size (typically 18px-24px for 16:9).

| Purpose | Ratio to body | Weight |
|---------|---------------|--------|
| **Cover title** | 2.5-5x | Bold |
| **Chapter opener**| 2-2.5x | Bold |
| **Page title** | 1.5-2x | Bold |
| **Hero number** | 1.5-2x | Bold |
| **Subtitle** | 1.2-1.5x | SemiBold |
| **Body content** | **1x** | Regular |
| **Annotation** | 0.7-0.85x | Regular |
| **Footnote** | 0.5-0.65x | Regular |

### System Font Stack
The system prioritizes cross-platform compatibility:
- **Title Stack**: `Georgia, "Microsoft YaHei", serif`
- **Body Stack**: `Arial, "Microsoft YaHei", "PingFang SC", sans-serif`
- **Code Stack**: `Consolas, "Courier New", monospace`

Sources: [skills/ppt-master/references/shared-standards-core.md:30-45]()

---

## Layout Principles: Page Rhythm

To prevent visual fatigue, the system uses the `page_rhythm` principle. Each slide is tagged with a rhythm type that dictates its density.

### Rhythm Types

1.  **Anchor (A)**: High visual impact, low text density (e.g., Covers, Chapter Dividers).
2.  **Dense (D)**: High information density, multiple columns/charts (e.g., Data Dashboards, Detailed Comparison).
3.  **Breathing (B)**: Balanced layout with significant whitespace (e.g., Key Takeaways, Simple Lists).

Sources: [docs/templates-architecture.md:67-75]()

---

## Design Spec Template Structure

The **Strategist** generates an 11-section design specification. This document acts as the "source of truth" for the entire project lifecycle.

### 11-Section Structure

1.  **Project Information**: Name, format, page count, style, audience.
2.  **Canvas Specification**: Dimensions, margins, content area.
3.  **Visual Theme**: Style (e.g., "General Consulting"), tone, color scheme, image strategy.
4.  **Typography System**: Font stacks, size hierarchy, formula policy.
5.  **Layout Principles**: Page structure, pattern library, spacing specs.
6.  **Icon Usage Specification**: Library source (e.g., `tabler-outline`), stroke width, inventory.
7.  **Image Strategy**: Backgrounds, rendering style, palette.
8.  **Content Analysis**: Core message, logical structure.
9.  **Page Rhythm**: Sequential rhythm tagging (Anchor/Dense/Breathing).
10. **Detailed Outline**: Per-page content, layout patterns, and chart types.
11. **Resource List**: Image and formula manifest.

### Mapping Natural Language to Code Entities

Title: Design Data Flow
```mermaid
classDiagram
    class DesignSpecMD {
        <<File>> design_spec.md
        +ProjectInfo
        +ColorPalette
        +Typography
        +Outline
    }
    class SpecLockMD {
        <<File>> spec_lock.md
        +LockedColors
        +LockedFonts
        +PageRhythm
    }
    class ProjectManager {
        <<Python Script>> project_manager.py
        +init(name, format)
        +validate(path)
    }
    class Executor {
        <<AI Role>> executor-base
        +generate_svg(page_index)
        +apply_styles(spec_lock)
    }

    DesignSpecMD --> SpecLockMD : "Strategist creates"
    SpecLockMD --> Executor : "Reads constraints"
    ProjectManager --> DesignSpecMD : "Validates project structure"
    Executor --> SVG : "Outputs formatted SVG"
```

Sources: [docs/templates-architecture.md:13-22](), [AGENTS.md:25-27]()

---

## Technical Enforcement

### Validation and Restrictions
The system strictly forbids certain SVG features to maintain PowerPoint compatibility [skills/ppt-master/references/shared-standards-core.md:5-10]():
- **Forbidden Features**: `<style>`, `class`, `<foreignObject>`, `textPath`, `<animate*>`, `<symbol>`, and `rgba()` colors.
- **Opacity Handling**: Opacity must be set on individual children, not on groups (`<g opacity>`).

### Post-Processing via `finalize_svg.py`
The design is further refined by:
1.  **`embed-icons`**: Replacing `<use data-icon>` with actual paths from the library.
2.  **`fix-aspect`**: Preventing image stretching in `<image>` tags.
3.  **`flatten-text`**: Converting `tspan` structures to simple PPT-compatible text.
4.  **`fix-rounded`**: Converting `rect` with `rx` to `path` for better PowerPoint rendering.

Sources: [skills/ppt-master/references/shared-standards-core.md:5-50](), [AGENTS.md:38-40]()

---

# Page: PowerPoint Compatibility Rules

# PowerPoint Compatibility Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/powerpoint-svg-mapping.md](docs/powerpoint-svg-mapping.md)
- [docs/zh/powerpoint-svg-mapping.md](docs/zh/powerpoint-svg-mapping.md)

</details>



## Purpose and Scope

This document specifies the critical SVG compatibility constraints required for successful export to PowerPoint format. PowerPoint's SVG rendering engine has significant limitations compared to modern web browsers, requiring strict adherence to specific markup patterns to ensure visual fidelity after conversion to native DrawingML shapes.

**Scope**: This page covers transparency handling, prohibited SVG features (the "Banned Features Blacklist"), conditionally allowed features (markers and clipPaths), opacity workarounds, preset-shape vocabulary, and the SVG→DrawingML element mapping table.

**Target Files**: These rules apply to all SVG files generated by Executor roles in `svg_output/` directories before processing by `finalize_svg.py` and conversion by `svg_to_pptx.py`.

**Sources**: [docs/powerpoint-svg-mapping.md:7-12](), [docs/technical-design.md:141-147]()

---

## Compatibility Architecture Overview

The system uses a multi-stage enforcement pipeline to bridge the gap between AI-generated SVG and PowerPoint's DrawingML. The "project-canonical SVG" acts as an intermediate language that restricts the full SVG standard to a subset PowerPoint can understand [docs/powerpoint-svg-mapping.md:13-19]().

### Diagram: Natural Language to Code Entity Space - Compatibility Enforcement Pipeline
```mermaid
graph TB
    subgraph "Natural Language Space"
        Standard["shared-standards.md<br/>spec_lock.md"]
        BannedList["Banned Features Blacklist<br/>(mask, style, class, foreignObject)"]
    end
    
    subgraph "Code Entity Space (Generation & Linting)"
        Executor["executor-base.md<br/>(Executor Roles)"]
        QualityCheck["skills/ppt-master/scripts/svg_quality_checker.py<br/>check_forbidden_elements()"]
        CheckOpacity["skills/ppt-master/scripts/svg_quality_checker.py<br/>check_group_opacity()"]
    end
    
    subgraph "Code Entity Space (Transformation)"
        Finalize["skills/ppt-master/scripts/finalize_svg.py<br/>svg_finalize/ subpackage"]
        EmbedIcons["embed_icons.py"]
        FlattenText["flatten_tspan.py"]
        FixRounded["svg_rect_to_path.py"]
    end
    
    subgraph "Code Entity Space (Export)"
        ToPPTX["skills/ppt-master/scripts/svg_to_pptx.py<br/>drawingml_converter.py"]
        PPTEngine["PowerPoint DrawingML Engine"]
    end
    
    Standard --> BannedList
    BannedList -.constrain.-> Executor
    Executor --> QualityCheck
    
    QualityCheck --> CheckBanned["Check Banned Elements"]
    QualityCheck --> CheckOpacity
    
    QualityCheck -->|Validated SVG| Finalize
    Finalize --> EmbedIcons
    Finalize --> FlattenText
    Finalize --> FixRounded
    
    FixRounded -->|svg_final/| ToPPTX
    ToPPTX --> PPTEngine
```

**Sources**: [docs/powerpoint-svg-mapping.md:13-19](), [docs/technical-design.md:34-37](), [docs/technical-design.md:83-88]()

---

## Banned Features Blacklist

PowerPoint's SVG engine fails or ignores several standard SVG features. The following elements and attributes are **strictly forbidden** in the generated SVG output [docs/technical-design.md:141-147]().

| Banned Feature | Reason for Ban | Alternative / Workaround |
|:---|:---|:---|
| `mask` | Not supported by PPT SVG parser | Use inverse-opacity masking layer (rect overlay) |
| `<style>`, `class`, external CSS | PPT ignores CSS styling blocks | Use inline attributes (`fill`, `stroke`, etc.) |
| `<foreignObject>` | PPT cannot render HTML inside SVG | Use `<text>` with `<tspan>` for multi-line content |
| `<symbol>` + `<use>` | PPT fails to resolve complex references | Use `embed_icons.py` to flatten into paths |
| `textPath` | PPT renders text along path as standard text | Use standard horizontal/vertical `<text>` |
| `<animate*>` | Animations are lost in static export | Use `pptx_animations.py` for slide transitions |
| `<script>` | Security and compatibility risk | No scripting allowed in presentation SVGs |
| `rgba()` | PPT does not recognize CSS4 colors | Use `fill-opacity` / `stroke-opacity` attributes |

**Sources**: [docs/technical-design.md:141-147](), [docs/powerpoint-svg-mapping.md:11-15]()

---

## Conditionally Allowed Features

Certain features are supported only if they follow strict structural requirements that allow them to be mapped to specific PowerPoint DrawingML properties.

### 1. Markers (Arrows and Terminators)
Referenced `<marker>` elements must live in `<defs>` and meet these criteria:
- **Orientation**: Must use `orient="auto"`.
- **Shapes**: Limited to Triangles (3-vertex path), Diamonds (4-vertex path), or Circles/Ellipses.
- **Mapping**: The `svg_to_pptx.py` package maps these to native DrawingML `<a:headEnd>` or `<a:tailEnd>` properties on lines [docs/powerpoint-svg-mapping.md:27-31]().

### 2. Image Clipping (clipPath)
Supported **only** on `<image>` elements [docs/powerpoint-svg-mapping.md:62-65]().
- **Location**: The `<clipPath>` must live in `<defs>`.
- **Children**: Must contain exactly one shape child (circle, ellipse, rect with rx/ry, path, or polygon).
- **Mapping**: The converter maps these to native DrawingML picture geometry (`<a:prstGeom>` or `<a:custGeom>`).

**Sources**: [docs/technical-design.md:151-160](), [docs/powerpoint-svg-mapping.md:25-35]()

---

## Transparency and Opacity Workarounds

PowerPoint handles transparency at the individual element level but fails at the group or complex color level [docs/technical-design.md:158-160]().

### The "Three No's" Rule
1. **No `rgba()`**: PPT ignores the alpha channel in CSS color strings.
2. **No Group Opacity**: `<g opacity="0.5">` will not apply to children correctly during conversion.
3. **No Image Opacity**: `<image opacity="0.5">` is often ignored by the native parser.

### Diagram: Transparency Workaround Mapping
```mermaid
graph LR
    subgraph "Prohibited Pattern"
        RGBA["fill='rgba(255,0,0,0.5)'"]
        GroupOp["&lt;g opacity='0.3'&gt;<br/>&nbsp;&nbsp;&lt;rect/&gt;<br/>&nbsp;&nbsp;&lt;circle/&gt;<br/>&lt;/g&gt;"]
        ImgOp["&lt;image opacity='0.5'/&gt;"]
    end
    
    subgraph "PPT-Compatible Pattern"
        FillAttr["fill='#FF0000'<br/>fill-opacity='0.5'"]
        IndivOp["&lt;rect fill-opacity='0.3'/&gt;<br/>&lt;circle fill-opacity='0.3'/&gt;"]
        MaskLayer["&lt;image/&gt;<br/>&lt;rect fill='BG_COLOR'<br/>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;fill-opacity='0.5'/&gt;"]
    end
    
    RGBA -->|"Transform"| FillAttr
    GroupOp -->|"Distribute"| IndivOp
    ImgOp -->|"Masking Layer"| MaskLayer
```

**Sources**: [docs/technical-design.md:158-160](), [docs/technical-design.md:21-26]()

---

## Preset-Shape Vocabulary

To maintain compatibility with DrawingML primitive shapes (`<a:prstGeom>`), specific SVG geometric elements are mapped to registered preset shape identifiers during conversion [docs/powerpoint-svg-mapping.md:41-49]().

### Recognized Preset Shapes
- **Rectangle (`rect`)**: Mapped to `<a:prstGeom prst="rect">`. Rectangles with rounded corners (`rx`, `ry`) are normalized into cubic bezier paths via `svg_rect_to_path.py` [docs/powerpoint-svg-mapping.md:62-65]().
- **Circle and Ellipse (`circle`, `ellipse`)**: Mapped to `<a:prstGeom prst="ellipse">` (oval).
- **Line and Polyline (`line`, `polyline`)**: Converted to native connector shapes (`<p:cxnSp>`) or open paths.
- **Custom Paths (`path`)**: Translated to DrawingML custom geometry instructions (`<a:custGeom>`) supporting moveto (`M`), lineto (`L`), curveto (`C`), and closepath (`Z`) commands.

**Sources**: [docs/powerpoint-svg-mapping.md:41-49](), [docs/powerpoint-svg-mapping.md:62-65]()

---

## SVG → DrawingML Element Mapping Table

The `svg_to_pptx.py` tool uses a conversion engine (`drawingml_converter.py`) to map project-canonical SVG elements to their PowerPoint equivalents [docs/powerpoint-svg-mapping.md:13-19]().

| SVG Element | DrawingML Equivalent | Mapping Fidelity | Processing Note |
|:---|:---|:---|:---|
| `<rect>` | `<p:sp>` (Rectangle) | `Native-stable` | Converted to `<path>` if `rx`/`ry` exists by `svg_rect_to_path.py`. [docs/powerpoint-svg-mapping.md:62-65]() |
| `<circle>` / `<ellipse>` | `<p:sp>` (Oval) | `Native-stable` | Mapped to preset geometry `ellipse`. [docs/powerpoint-svg-mapping.md:62-65]() |
| `<line>` / `<polyline>` | `<p:cxnSp>` (Connector) | `Native-stable` | Mapped to open paths or connectors. [docs/powerpoint-svg-mapping.md:62-65]() |
| `<path>` | `<a:custGeom>` (Custom Geometry) | `Native-stable` | Complex paths converted to DrawingML instructions. [docs/powerpoint-svg-mapping.md:62-65]() |
| `<text>` | `<p:sp>` (Text Box) | `Native-stable` | Requires `<a:p>` and `<a:r>` runs for formatting. [docs/powerpoint-svg-mapping.md:62-65]() |
| `<image>` | `<p:pic>` (Picture) | `Native-stable` | Must be Base64 embedded via `embed_images.py` step. [docs/powerpoint-svg-mapping.md:62-65]() |
| `<linearGradient>` | `<a:gradFill>` | `Approximate` | Supported including `stop-opacity`. [docs/powerpoint-svg-mapping.md:62-65]() |

**Sources**: [docs/powerpoint-svg-mapping.md:27-35](), [docs/powerpoint-svg-mapping.md:41-49](), [docs/powerpoint-svg-mapping.md:62-65]()

---

## Validation and Post-Processing Logic

To ensure compatibility, the system follows a strict sequence of validation and transformation scripts located under `skills/ppt-master/scripts/` [docs/technical-design.md:83-88]().

### Diagram: Post-Processing Script Execution Flow
```mermaid
graph TD
    Start["Executor SVG Output"] --> Split["total_md_split.py"]
    Split --> QualityChk["svg_quality_checker.py"]
    QualityChk -->|Pass| Finalize["finalize_svg.py"]
    
    subgraph "svg_finalize/ Subpackage Transformations"
        Finalize --> EmbedIcons["embed_icons.py<br/>(Embed icons from library)"]
        EmbedIcons --> CropImages["crop_images.py<br/>(Handle preserveAspectRatio)"]
        CropImages --> FixAspect["fix_aspect.py<br/>(Adjust dimensions)"]
        FixAspect --> EmbedImagesBase64["embed_images.py<br/>(Convert to Base64)"]
        EmbedImagesBase64 --> FlattenText["flatten_tspan.py<br/>(Flatten &lt;tspan&gt; to &lt;text&gt;)"]
        FlattenText --> FixRounded["svg_rect_to_path.py<br/>(Convert rx/ry rects to paths)"]
    end
    
    FixRounded --> Output["svg_final/ Directory"]
    Output --> Convert["svg_to_pptx.py"]
    Convert --> PPTXOutput["Final .pptx Artifact"]
```

**Sources**: [docs/technical-design.md:34-37](), [docs/technical-design.md:83-88](), [docs/powerpoint-svg-mapping.md:11-15]()

---

# Page: Brand, Style, Layout and Deck Libraries

# Brand, Style, Layout and Deck Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/templates-architecture.md](docs/templates-architecture.md)
- [docs/templates-guide.md](docs/templates-guide.md)

</details>



This wiki page documents the architecture, data models, file structures, and application mechanics for the four reusable template kinds within PPT Master: **Brands**, **Styles**, **Layouts**, and **Decks**. It covers their respective index JSON files, the five standard page types, fusion rules, and the execution paths managed by template application scripts.

---

## 1. The Four Template Kinds

The template library is organized into four distinct, parallel reusable-rule bundles rather than monolithic PowerPoint package-object types [docs/templates-architecture.md:24-26](). Each kind corresponds to a physical workspace directory and a specific `kind` field declaration in its `design_spec.md` [docs/templates-architecture.md:24-26]().

| Kind | Library Workspace Root | What it Contributes | What it Does NOT Contribute | Originating Workflow |
|:---|:---|:---|:---|:---|
| **Brand** | `templates/brands/<id>/` | Identity segment only: colors, typography, logos, voice, and icon styles [docs/templates-architecture.md:17-17]() | No canvas, page structure, or SVG roster [docs/templates-architecture.md:17-17]() | `workflows/create-template/create-brand.md` |
| **Style** | `templates/styles/<id>/` | Portable communication method, page-role vocabulary, evidence expression, visual defaults [docs/templates-architecture.md:18-18]() | No identity truth, application contract, canvas, or SVG roster [docs/templates-architecture.md:18-18]() | `workflows/create-template/create-style.md` |
| **Layout** | `templates/layouts/<id>/` | Brand-neutral structure segment: canvas formats, page structure, semantic text roles, page types, and SVG roster [docs/templates-architecture.md:19-19]() | No brand identity or recurring communication application [docs/templates-architecture.md:19-19]() | `workflows/create-template/create-layout.md` |
| **Deck** | `templates/decks/<id>/` | A recurring presentation family: descriptive application context + integrated identity + structure [docs/templates-architecture.md:20-20]() | — | `workflows/create-template/create-deck.md` |

Every installed workspace keeps its own `kind` and identifier [docs/templates-architecture.md:26-26](). During project initialization and Stage 1 routing, the system reads these isolated metadata contracts and merges them dynamically without requiring a combined project spec [docs/templates-architecture.md:26-26]().

```yaml
# templates/brands/anthropic/templates/design_spec.md
---
kind: brand
...
---

# templates/styles/consulting-decision/templates/design_spec.md
---
kind: style
...
---

# templates/layouts/presentation_core/templates/design_spec.md
---
kind: layout
native_structure_mode: structured
...
---
```

Sources:
- [docs/templates-architecture.md:13-54]()
- [docs/templates-guide.md:27-35]()

---

## 2. Index JSON Files and Workspace Discovery

Template discovery relies on index JSON files located within the library roots. These catalogs aggregate metadata from registered workspaces to allow the **Strategist** role and workflow dispatchers to query available assets without recursive directory scanning.

*   `brands_index.json`: Indexes brand identity presets, primary palettes, and font stacks.
*   `styles_index.json`: Indexes communication methods (e.g., Consulting Decision, Academic Research) [docs/templates-architecture.md:18-18]().
*   `layouts_index.json`: Catalogs structural workspaces, supported canvas aspect ratios, and native layout modes.
*   `decks_index.json`: Registers full-deck replicas and recurring presentation families.

Workspaces follow a standard directory shape under `skills/ppt-master/templates/<kind>/<id>/`:

```text
<template_workspace>/
├── templates/
│   ├── design_spec.md
│   └── *.svg
├── images/                     # Optional; SVG href uses ../images/<name>
├── icons/
│   └── imported/               # Optional; canonical imported vector assets
└── exports/                    # Optional; review previews or multi-Master evidence
    └── <id>_template_preview.pptx
```

Sources:
- [docs/templates-architecture.md:82-108]()
- [docs/templates-guide.md:74-84]()

---

## 3. Layout Workspaces and the 5 Standard Page Types

Layout workspaces (such as `presentation_core`, `report_core`, and `story_vertical`) provide the physical SVG prototypes and spatial slot architectures utilized by **Executor** roles. To ensure compatibility, every complete layout workspace implements five standard page types [docs/templates-guide.md:7-7]():

1.  **Cover (`cover.svg`)**: Title, subtitle, primary branding, and metadata blocks.
2.  **Chapter (`chapter.svg`)**: Section transitions, part dividers, and milestone markers.
3.  **Content (`content.svg`)**: Primary workspace for body text, structured data tables, and diagrams.
4.  **Ending (`ending.svg`)**: Conclusion, contact information, Q&A, or sign-off slides.
5.  **TOC (`toc.svg`)**: Table of contents or agenda navigation structures.

Layouts declare explicit canvas formats within their `design_spec.md`, supporting standard aspect ratios like 16:9 (`presentation_core`), 4:3 (`presentation_core_43`), A4 Portrait (`report_core`), and 9:16 Mobile (`story_vertical`) [docs/templates-architecture.md:41-46]() [AGENTS.md:39-39]().

Sources:
- [docs/templates-architecture.md:41-46]()
- [docs/templates-guide.md:7-8]()
- [AGENTS.md:39-39]()

---

## 4. Style Templates and Communication Methods

The `styles/` directory contains portable communication-method definitions that guide presentation tone, narrative structure, and information density without altering layout topology or brand identity [docs/templates-architecture.md:18-18](). Examples include:

*   **Academic-Research**: Formal structure, strict citation slots, and high data density.
*   **Consulting-Decision**: Pyramid principle, SCQA frameworks, and structured executive summaries.
*   **Creative-Pitch**: Narrative-driven flow, high-impact visuals, and minimal inline text.

Style configurations act as proposal seeds during Stage 2 generation, feeding visual defaults and advisory review foci into the final execution parameters [docs/templates-architecture.md:18-18]().

Sources:
- [docs/templates-architecture.md:18-18]()
- [docs/templates-architecture.md:35-39]()
- [docs/templates-guide.md:31-33]()

---

## 5. System Mapping: Natural Language to Code Entity Space

The following diagrams illustrate how natural language instructions are resolved through the Strategist role into index lookups and workspace file entities.

### Template Selection and Resolution Logic
```mermaid
graph TD
    A["NLRequest(\"Make a consulting deck for a tech brand\")"] --> B["StrategistRoleStage1"]
    B --> C1["styles_index.json(\"consulting-decision\")"]
    B --> C2["brands_index.json(\"tech-minimal\")"]
    B --> C3["layouts_index.json(\"presentation_core\")"]
    C1 --> D1["templates/styles/consulting-decision/templates/design_spec.md"]
    C2 --> D2["templates/brands/tech-minimal/templates/design_spec.md"]
    C3 --> D3["templates/layouts/presentation_core/templates/*.svg"]
    D1 & D2 & D3 --> E["ProjectSpecLock(\"projects/NAME/spec_lock.md\")"]
```
Sources:
- [docs/templates-architecture.md:23-26]()
- [docs/templates-guide.md:53-62]()

### Template Import and Registration Workflow
```mermaid
graph TD
    F["ExternalSource(\"SourcePPTX_or_BrandGuide\")"] --> G["pptx_template_import.py"]
    G --> H["TemplateDesignerRole"]
    H --> I["svg_authoring_view.py"]
    I --> J["WorkspaceRoot(\"templates/kind/id/\")"]
    J --> K["KindIndexRegistry(\"kind_index.json\")"]
```
Sources:
- [docs/templates-architecture.md:112-115]()
- [docs/templates-guide.md:91-91]()

---

## 6. Fusion Rules, Spec Inheritance, and Theme Projection

When a project combines multiple template kinds, the system applies deterministic segment-ownership and conflict-resolution rules [docs/templates-architecture.md:23-26]().

*   **Segment Ownership**:
    *   **Identity Segment**: Owned by `Brand`. If a `Deck` is also supplied, the explicit `Brand` overrides the `Deck`'s identity fields [docs/templates-architecture.md:26-26]().
    *   **Structure Segment**: Owned by `Layout`. If a `Deck` is supplied alongside a `Layout`, the `Layout` takes structural precedence [docs/templates-guide.md:78-79]().
    *   **Method Segment**: Owned by `Style` [docs/templates-architecture.md:26-26]().
*   **Theme Projection**: PowerPoint native themes are implementation projections of resolved identity values (from Brand, Deck, or project settings) rather than separate template kinds [docs/templates-architecture.md:73-76]().

Sources:
- [docs/templates-architecture.md:23-26]()
- [docs/templates-architecture.md:67-76]()
- [docs/templates-guide.md:36-42]()
- [docs/templates-guide.md:78-79]()

---

## 7. Application Scripts: apply_template.py and mirror_template_materialize.py

The application pipeline maps selected template workspaces to project targets via specialized execution scripts:

*   `apply_template.py`: Ingests selected Brand, Style, Layout, and Deck workspace configurations, validating their slot contracts and merging their specifications into the project's active `design_spec.md` and `spec_lock.md`.
*   `mirror_template_materialize.py`: Handles fidelity and mirror modes when adapting existing presentation assets, preserving literal source formatting, text topology, and precise slide geometry without overriding structural semantics.

Sources:
- [docs/templates-architecture.md:22-26]()
- [docs/templates-guide.md:21-25]()

---

## 8. Template Creation and Registration Workflow (`/create-template`)

Users can expand the template library using the `/create-template` workflow, which dispatches four specialized child workflows (`create-brand`, `create-style`, `create-layout`, and `create-deck`) [AGENTS.md:37-37]().

1.  **Brief Initialization**: Capture user requirements, identifier, and category [docs/templates-guide.md:23-23]().
2.  **Reference Extraction**: Run `pptx_template_import.py` to parse assets from existing `.pptx` presentations or style guides [docs/templates-architecture.md:112-113]().
3.  **Prototype Authoring**: The **Template Designer** role creates SVG prototypes, validated via `svg_authoring_view.py` [docs/templates-architecture.md:112-113]().
4.  **Registration**: Register the new workspace within the corresponding global index file to make it available for future AI discovery [docs/templates-architecture.md:84-84]().

Sources:
- [AGENTS.md:37-37]()
- [docs/templates-guide.md:23-23]()
- [docs/templates-architecture.md:22-22]()
- [docs/templates-architecture.md:84-84]()
- [docs/templates-architecture.md:112-113]()

---

# Page: Web Viewer and Examples Gallery

# Web Viewer and Examples Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/screenshots/archive/preview_swiss_grid.png](docs/assets/screenshots/archive/preview_swiss_grid.png)
- [docs/assets/screenshots/preview_attention_is_all_you_need.webp](docs/assets/screenshots/preview_attention_is_all_you_need.webp)
- [docs/assets/screenshots/preview_china_telecom_2025.webp](docs/assets/screenshots/preview_china_telecom_2025.webp)
- [index.html](index.html)

</details>



## Purpose and Scope

The web viewer infrastructure provides a static presentation interface designed to showcase generated vector slides in an interactive environment. It decouples the core Python execution toolchain from user-facing presentation reviews, leveraging `index.html` for client-side redirection [index.html:1-14]() and utilizing centralized screenshot assets in `docs/assets/screenshots/` to display pre-rendered preview frames for curated project examples.

---

## System Architecture and Data Flow

The architecture maps natural language artifacts and structured project specifications into deployable web components and static asset inventories.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DS["design_spec.md"]
        SL["spec_lock.md"]
    end

    subgraph "Code Entity Space"
        GI["generate_examples_index.py"]
        EJ["examples/examples.json"]
    end

    DS -->|"Defines layout parameters"| GI
    SL -->|"Locks structural rules"| GI
    GI -->|"Aggregates metadata"| EJ
```

**Sources:** [index.html:1-14]()

---

## Deployment Pipeline and Redirection (`index.html`)

The repository root houses `index.html`, which serves as a lightweight redirection stub pointing users and automated scrapers to the dedicated GitHub Pages hosting instance (`https://hugohe3.github.io/ppt-master-examples/`) [index.html:1-14]().

- **Meta Refresh Strategy:** Implements an immediate client-side redirection using a zero-second delay meta refresh tag (`<meta http-equiv="refresh" content="0; url=...">`) [index.html:6-6]().
- **Canonical Linking:** Declares explicit canonical URL headers to prevent search engine indexing fragmentation [index.html:7-7]().
- **Fallback Content:** Provides a semantic DOM anchor (`<p>`) with a hyperlink fallback for non-scripting user agents [index.html:11-13]().

```mermaid
graph TD
    subgraph "Hosting Space"
        IH["index.html"]
        CP["Client Browser"]
    end

    subgraph "Target Space"
        GH["GitHub Pages Host"]
    end

    CP -->|"Requests root"| IH
    IH -->|"Triggers meta refresh & canonical link"| GH
```

**Sources:** [index.html:1-14]()

---

## Example Gallery and Screenshot Assets

The repository maintains an archive of visual previews under `docs/assets/screenshots/` to render card thumbnails without dynamic runtime rendering overhead.

- **Transformer Architecture Deck:** Visualized via pre-rendered WebP frames such as `docs/assets/screenshots/preview_attention_is_all_you_need.webp` [docs/assets/screenshots/preview_attention_is_all_you_need.webp:1-1]().
- **Telecommunications Enterprise Deck:** Represented via asset frames like `docs/assets/screenshots/preview_china_telecom_2025.webp` [docs/assets/screenshots/preview_china_telecom_2025.webp:1-1]().

**Sources:** [docs/assets/screenshots/preview_attention_is_all_you_need.webp:1-1](), [docs/assets/screenshots/preview_china_telecom_2025.webp:1-1]()

---

## Navigation and Interactive Viewer Features

The presentation runtime handles multi-slide traversal, responsive SVG scaling, and parameter-based deck selection.

```mermaid
graph TD
    subgraph "Web Interface Space"
        VH["viewer.html"]
        IH["index.html"]
    end

    subgraph "Asset Space"
        SV["svg_final/*.svg"]
    end

    IH -->|"Redirects client"| VH
    VH -->|"Fetches vector frames"| SV
```

**Sources:** [index.html:1-14]()

- **Parameter Parsing:** The viewer extracts target project identifiers and index parameters from query strings.
- **Vector Embedding:** Slides are loaded into DOM container structures to preserve vector crispness across display densities.

**Sources:** [index.html:1-14]()

---

# Page: Workflows and Usage Guides

# Workflows and Usage Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/getting-started.md](docs/getting-started.md)

</details>



## Purpose and Scope

This document introduces practical workflows for the PPT Master system, bridging high-level conceptual architecture with hands-on execution. It outlines end-to-end routes, generation profiles, supporting stages, post-processing pipelines, and troubleshooting guidelines.

**For detailed procedures, see the child pages:**
- [Generate PPTX Workflow](#8.1) — End-to-end generation walk-through, Stage 1/2 confirmation, and failure recovery.
- [SVG Post-Processing Guide](#8.2) — `finalize_svg.py` usage, selective `--only` execution, and quality gates.
- [Image Embedding Guide](#8.3) — Resource manifests, Embedding statuses, and `analyze_images.py` pre-flights.
- [Create Template Workflow](#8.4) — Creating brand, style, layout, and deck workspaces via `/create-template`.
- [Edit Native PPTX Workflow](#8.5) — Round-trip workspace management, page plans, and zero-rebuild preservation.
- [Supporting Stages and Quick Reference](#8.6) — Stage catalogs, command templates, and troubleshooting.

Sources: [AGENTS.md:20-34](), [docs/getting-started.md:7-16]()

---

## Workflow Architecture and Route Dispatch

PPT Master executes generation through three mutually exclusive top-level artifact routes managed by `skills/ppt-master/workflows/routing.md`: **Generate PPTX**, **Create Template**, and **Edit Native PPTX** [AGENTS.md:22-22]().

### Route Selection and Code Entity Mapping

```mermaid
graph TD
    UserReq["User Input / Natural Language"] --> RouteSelector["skills/ppt-master/workflows/routing.md"]
    
    RouteSelector --> GenRoute["Generate PPTX Route"]
    RouteSelector --> TplRoute["Create Template Route<br/>skills/ppt-master/workflows/create-template.md"]
    RouteSelector --> EditRoute["Edit Native PPTX Route<br/>skills/ppt-master/workflows/edit-native-pptx.md"]

    GenRoute --> DefaultMode["Default Strategist Runtime<br/>(Strategist Role -> Image_Generator -> Executor)"]
    GenRoute --> QuickProfile["Quick Profile<br/>skills/ppt-master/workflows/profiles/quick-generate.md"]
    GenRoute --> BeautifyProfile["Beautify Profile<br/>skills/ppt-master/workflows/profiles/beautify-pptx.md"]
    GenRoute --> ImageToPptxProfile["Image-to-PPTX Profile<br/>skills/ppt-master/workflows/profiles/image-to-pptx.md"]

    TplRoute --> CreateBrand["create-brand"]
    TplRoute --> CreateStyle["create-style"]
    TplRoute --> CreateLayout["create-layout"]
    TplRoute --> CreateDeck["create-deck"]

    EditRoute --> Roundtrip["pptx_to_svg.py --roundtrip"]
    Roundtrip --> PagePlan["page_plan.json"]
```
Sources: [AGENTS.md:20-32](), [docs/getting-started.md:52-56]()

---

## Core Workflow Summaries

### 8.1 Generate PPTX Workflow
The standard generation route processes raw source material or research topics into fully styled, structured PPTX decks. Default execution engages the `Strategist` role for two-stage confirmation, followed by optional resource collection via the `Image_Generator` and page-by-page creation via `Executor` variants [AGENTS.md:20-25]().

#### 8.1.1 Generation Profiles: Quick, Beautify, Image-to-PPTX
- **Quick Generate (`quick-generate.md`)**: Bypasses strategy, confirmation, and spec-locking stages for rapid autonomous execution [AGENTS.md:28-28]().
- **Beautify PPTX (`beautify-pptx.md`)**: Executes a strict 1:1 re-layout of an existing presentation deck [AGENTS.md:30-30]().
- **Image-to-PPTX (`image-to-pptx.md`)**: A Quick-only Codex workflow that processes raster page frames into natively editable layered slides [AGENTS.md:31-31]().

Sources: [AGENTS.md:20-31](), [docs/getting-started.md:52-56]()

### 8.2 SVG Post-Processing Guide
Raw SVGs generated by AI roles undergo transformation via `finalize_svg.py` and the `svg_finalize/` subpackage. This phase handles icon resolution, image cropping, aspect-ratio correction, base64 encoding, text flattening, and rounded-corner conversions before export [AGENTS.md:38-40]().

Sources: [AGENTS.md:38-40]()

### 8.3 Image Embedding Guide
Managed via `svg-image-embedding.md`, image assets pass through resource manifests tracking `Pending`, `Existing`, and `Placeholder` statuses. Pre-flight checks executed via `analyze_images.py` govern external vs. Base64 embedding rules, aspect-ratios, and cropping strategies.

Sources: [AGENTS.md:20-25]()

### 8.4 Create Template Workflow
Invoked via `create-template.md`, this workflow builds reusable template assets from references. It delegates to four specialized sub-workflows (`create-brand`, `create-style`, `create-layout`, and `create-deck`) using `pptx_template_import.py` to ingest materials into workspace registries [AGENTS.md:27-37]().

Sources: [AGENTS.md:27-37](), [docs/getting-started.md:59-67]()

### 8.5 Edit Native PPTX Workflow
Bypassing SVG generation entirely, `edit-native-pptx.md` uses `pptx_to_svg.py --roundtrip` to establish a workspace where unchanged slides are preserved byte-for-byte (`rebuilt=0`), while targeted slides are rebuilt according to `page_plan.json` selections [AGENTS.md:26-32](), [docs/getting-started.md:52-56]().

Sources: [AGENTS.md:26-32](), [docs/getting-started.md:52-56]()

### 8.6 Supporting Stages and Quick Reference
Includes supporting runtime stages (`topic-research`, `visual-review`, `generate-audio`, `customize-animations`, etc.) alongside system quick references, command conventions, and troubleshooting guides [AGENTS.md:24-33]().

Sources: [AGENTS.md:24-33](), [docs/getting-started.md:7-16]()

---

# Page: Generate PPTX Workflow

# Generate PPTX Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/getting-started.md](docs/getting-started.md)

</details>



## Purpose and Scope

This document provides a technical walkthrough of the complete PPT Master project lifecycle for generating natively editable DrawingML presentations. It covers the transition from source document preparation through the execution steps defined in `generate-pptx.md`, incorporating AI role transitions, tool invocations, file transformations, and mandatory blocking checkpoints.

**Scope**: This page documents the standard sequential execution path from natural language requirements and raw source materials to structured code entities and final PowerPoint exports. For details on alternative generation routes, see [Generation Profiles: Quick, Beautify, Image-to-PPTX](#8.1.1).

---

## Workflow Overview

The generation workflow follows a strict serial execution model governed by global execution disciplines [skills/ppt-master/SKILL.md:61-70](). The pipeline is structured around planning phases, resource assembly, execution, post-processing, and export.

### System Data Flow and Code Entity Mapping

The following diagram maps high-level user actions (Natural Language Space) to the concrete Python scripts and file paths (Code Entity Space) that drive the execution pipeline.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Source Documents or Topic"]
        NL2["User Requirements & Style"]
        NL3["Final Presentation Deck"]
    end

    subgraph "Code Entity Space"
        S1["skills/ppt-master/scripts/source_to_md.py"] --> S2["skills/ppt-master/scripts/project_manager.py"]
        S2 --> S3["skills/ppt-master/scripts/update_spec.py"]
        S3 --> S4["skills/ppt-master/scripts/image_gen.py"]
        S4 --> S5["skills/ppt-master/scripts/finalize_svg.py"]
        S5 --> S6["skills/ppt-master/scripts/svg_to_pptx.py"]
    end

    NL1 -->|"Converts via python3"| S1
    S2 -->|"Initializes projects/"| Proj["projects/<name>/sources/ and design_spec.md"]
    Proj --> S3
    S3 -->|"Generates spec_lock.md"| Lock["projects/<name>/spec_lock.md"]
    Lock --> S4
    S4 -->|"Outputs PNGs"| Imgs["projects/<name>/images/"]
    Imgs --> S5
    S5 -->|"Validates via svg_quality_checker.py"| Final["projects/<name>/svg_final/"]
    Final --> S6
    S6 --> NL3
```

**Sources**: [skills/ppt-master/SKILL.md:61-70](), [skills/ppt-master/AGENTS.md:20-33]()

---

## Stage 1: Source Preparation and Topic Research

When raw inputs are unstructured or sparse, the pipeline intakes sources and normalizes them into Markdown format. If inputs consist solely of high-level topics or lack sufficient facts, the system invokes topic research workflows [skills/ppt-master/AGENTS.md:24-24]().

### Source Conversion Toolchain
The `source_to_md.py` dispatcher routes files to specialized converters:
*   `skills/ppt-master/scripts/source_to_md/pdf_to_md.py`: Extracts text and headings from PDF documents.
*   `skills/ppt-master/scripts/source_to_md/doc_to_md.py`: Converts DOCX and text formats.
*   `skills/ppt-master/scripts/source_to_md/excel_to_md.py`: Parses spreadsheets into tabular Markdown.
*   `skills/ppt-master/scripts/source_to_md/web_to_md.py`: Scrapes web content using `curl_cffi` [skills/ppt-master/AGENTS.md:24-24]().

**Sources**: [skills/ppt-master/AGENTS.md:24-24](), [docs/getting-started.md:90-91]()

---

## Stage 2: Project Initialization and Template Candidates

Once sources are prepared, the project workspace is initialized using lifecycle management tools.

### Project Initialization
The `project_manager.py` script provisions the standard directory structure under `projects/<generated-project-name>/` [docs/getting-started.md:28-28]():
```bash
python3 skills/ppt-master/scripts/project_manager.py init <project_name> --format ppt169
```

During Step 3 of Default Generate, the system prepares template candidates internally. Templates never rewrite the confirmed communication contract, but exact roots inform canvas selection and structural styles [skills/ppt-master/AGENTS.md:25-25]().

**Sources**: [skills/ppt-master/AGENTS.md:25-25](), [docs/getting-started.md:28-42]()

---

## Stage 3: Stage 1 and Stage 2 Confirmation

The **Strategist** role establishes the technical and narrative contract through a two-stage confirmation protocol [skills/ppt-master/AGENTS.md:25-25]():

1.  **Stage 1 (Communication Contract)**: Confirms narrative goals, presentation style, and template selections [skills/ppt-master/AGENTS.md:25-25]().
2.  **Stage 2 (Solution Confirmation)**: Confirms the complete page-by-page plan and technical specifications.

### Output Artifacts
*   `design_spec.md`: Contains slide layouts and content specifications.
*   `spec_lock.md`: Enforces technical parameters such as HEX color palettes, typography scales, and canvas dimensions [skills/ppt-master/AGENTS.md:28-28]().

**Sources**: [skills/ppt-master/AGENTS.md:25-28](), [skills/ppt-master/SKILL.md:75-75]()

---

## Stage 4: Conditional Image Generation

When design specs demand visual assets, the **Image Generator** role activates `image_gen.py` to dispatch rendering requests across backends in `image_backends/` [skills/ppt-master/AGENTS.md:20-24]().

If standard searches fail, targeted web pages are fetched into source packages to extract verified assets.

**Sources**: [skills/ppt-master/AGENTS.md:20-24](), [skills/ppt-master/SKILL.md:92-92]()

---

## Stage 5: Executor SVG Authoring

The **Executor** role reads `spec_lock.md` to produce visual and logical presentation assets.

```mermaid
graph TD
    subgraph "Execution Pipeline"
        SL["spec_lock.md"] --> EX["skills/ppt-master/scripts/Executor"]
        EX --> SVG["svg_output/*.svg"]
        EX --> Notes["notes/total.md"]
        SVG --> VQC["skills/ppt-master/scripts/svg_quality_checker.py"]
    end
```

### Dual Outputs
*   **Visual Elements**: Scalable vector graphics written to `svg_output/`.
*   **Logical Notes**: Speaker notes and transcript data written to `notes/total.md`.

At every `⛔ BLOCKING` checkpoint, execution pauses for explicit user verification [skills/ppt-master/SKILL.md:64-64]().

**Sources**: [skills/ppt-master/SKILL.md:61-83](), [skills/ppt-master/AGENTS.md:45-45]()

---

## Stage 6: Post-Processing and Export

Post-processing transitions raw SVGs into export-ready artifacts via transformation scripts.

### Post-Processing Pipeline
The `finalize_svg.py` script executes transformations, including embedding icons, fixing aspect ratios, embedding Base64 images, and flattening text nodes [skills/ppt-master/AGENTS.md:38-40]().

### Export to DrawingML
The `svg_to_pptx.py` script converts validated SVGs into native PowerPoint shapes (`.pptx`) [docs/getting-started.md:92-93]().

### Failure Recovery Handling
In the event of quality gate failures or conversion errors, the system enforces **Owning-source recovery** via `failure-recovery.md` guidelines—repairing upstream source artifacts rather than silently downgrading outputs [skills/ppt-master/SKILL.md:69-69]().

For details on generation variants, see [Generation Profiles: Quick, Beautify, Image-to-PPTX](#8.1.1).

**Sources**: [skills/ppt-master/SKILL.md:69-69](), [skills/ppt-master/AGENTS.md:20-40](), [docs/getting-started.md:90-93]()

---

# Page: Generation Profiles: Quick, Beautify, Image-to-PPTX

# Generation Profiles: Quick, Beautify, Image-to-PPTX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/faq.md](docs/faq.md)

</details>



## Purpose and Scope

This page documents the three specialized execution profiles available under the top-level Generate route in PPT Master: **Quick Generate** (`quick-generate.md`), **Beautify PPTX** (`beautify-pptx.md`), and **Image-to-PPTX** (`image-to-pptx.md`). These profiles deviate from the Default Strategist-Image_Generator-Executor pipeline by bypassing interactive stages, applying strict 1:1 re-layout constraints, or performing raster-to-vector slide reconstruction using Codex-supported mechanisms. 

Sources: `AGENTS.md:20-31`(), `docs/faq.md:19-21`()

---

## 1. Quick Generate Profile (`quick-generate.md`)

The Quick Generate profile (`skills/ppt-master/workflows/profiles/quick-generate.md`) provides a streamlined, self-contained generation path for users who explicitly request fast output or want to skip interactive strategy and confirmation steps.

### Execution Characteristics
* **Bypassed Components**: Omits the Default Strategist role, multi-stage human-in-the-loop confirmations, design specifications (`design_spec.md`), and specification locking (`spec_lock.md`). Sources: `AGENTS.md:20`, `AGENTS.md:28`().
* **Execution Flow**: Prepares sources and resources directly without user interaction, hand-authors SVG assets directly into `svg_output/`, passes a lockless final quality checker, and proceeds immediately to export. Sources: `AGENTS.md:28`().
* **Canvas Resolution**: In Quick Generate, the first generated SVG acts as the definitive canvas authority rather than a pre-locked specification file. Sources: `docs/faq.md:45-48`().

```mermaid
graph TD
    Start["UserRequestQuick"] --> Prep["PrepareSourcesAndResources"]
    Prep --> HandAuthor["HandAuthorSvgOutput"]
    HandAuthor --> Check["LocklessFinalChecker"]
    Check --> Export["ExportNativePPTX"]

    sub: "Sources: AGENTS.md:20-28"
```
Sources: `AGENTS.md:20-28`(), `docs/faq.md:45-48`()

---

## 2. Beautify PPTX Profile (`beautify-pptx.md`)

The Beautify PPTX profile (`skills/ppt-master/workflows/profiles/beautify-pptx.md`) executes a strict 1:1 re-layout of an existing presentation deck, enhancing its visual styling without altering structural content.

### Behavioral Boundaries and Rules
* **Strict 1:1 Mapping**: Operates as a pure 1:1 Generate profile rather than an independent top-level routing category. Sources: `AGENTS.md:30`().
* **Runtime Selection**: If explicit Quick intent is provided, it leverages the Quick runtime; otherwise, it executes through the Default runtime infrastructure. Sources: `AGENTS.md:30`().
* **Disabling Conditions**: Any structural modification—such as splitting, merging, dropping, or reordering slides—violates the 1:1 invariant, automatically disables the Beautify profile, and falls back to ordinary Generate execution within the selected runtime. Sources: `AGENTS.md:30`().

```mermaid
graph TD
    BeautifyReq["BeautifyRequest"] --> CheckIntent{"ExplicitQuickIntent?"}
    CheckIntent -->|Yes| QuickRuntime["QuickRuntimeExecution"]
    CheckIntent -->|No| DefaultRuntime["DefaultRuntimeExecution"]
    
    QuickRuntime --> ValidateStructuralChanges{"Split/Merge/Drop/Reorder?"}
    DefaultRuntime --> ValidateStructuralChanges
    
    ValidateStructuralChanges -->|Yes| Fallback["FallbackToOrdinaryGenerate"]
    ValidateStructuralChanges -->|No| Execute1to1["ExecuteStrict1to1Relayout"]

    sub: "Sources: AGENTS.md:30"
```
Sources: `AGENTS.md:30`()

---

## 3. Image-to-PPTX Profile (`image-to-pptx.md`)

The Image-to-PPTX profile (`skills/ppt-master/workflows/profiles/image-to-pptx.md`) reconstructs raster page frames into layered, natively editable vector slides.

### Technical Implementation and Constraints
* **Host Support**: Operates exclusively under Codex-supported execution environments; other AI hosts are unsupported. Sources: `AGENTS.md:31`().
* **Profile Class**: Inherits the Quick-only execution constraint, bypassing interactive Strategist gates. Sources: `AGENTS.md:20`, `AGENTS.md:31`().
* **Page Frame Normalization**: Normalizes input raster page frames where one input frame maps exactly to one generated slide. Sources: `AGENTS.md:31`().
* **Reconstruction Rules**:
  * Restores textual content into native editable text elements.
  * Reconstructs low-resolution graphical elements while strictly preserving visual identity.
  * Derives registered clean-base and scene layers.
  * Padded-bbox-disjoint objects share a generated plate and are extracted as independent crops.
  * **Prohibition**: Never uses a full-slide raster screenshot as a container skin. Sources: `AGENTS.md:31`().
* **Scope Boundary**: Applies strictly when raster inputs represent whole slide pages for structural reconstruction, not when handling ordinary photos or document-embedded illustrations. Sources: `docs/faq.md:19-21`().

```mermaid
graph TD
    RasterInput["RasterSlideFrameInput"] --> Normalize["NormalizePageFrames"]
    Normalize --> TextRestore["RestoreNativeTextElements"]
    Normalize --> GraphicReconstruct["ReconstructLowResGraphics"]
    Normalize --> LayerDerive["DeriveCleanBaseAndSceneLayers"]
    
    TextRestore --> PlateAssembly["PaddedBboxDisjointPlateAssembly"]
    GraphicReconstruct --> PlateAssembly
    LayerDerive --> PlateAssembly
    
    PlateAssembly --> NoScreenshot["ProhibitFullSlideScreenshotSkin"]
    NoScreenshot --> OutputSlide["NativeEditableSlideOutput"]

    sub: "Sources: AGENTS.md:31, docs/faq.md:19-21"
```
Sources: `AGENTS.md:31`(), `docs/faq.md:19-21`()

---

## 4. Architectural Routing and Data Flow

The following diagram bridges the high-level natural language intent for slide generation to the underlying code execution entities (`routing.md` and profile workflows) governing the three profiles.

```mermaid
graph TD
    UserIntent["UserNaturalLanguageIntent"] --> RoutingModule["skills/ppt-master/workflows/routing.md"]
    
    RoutingModule -->|ExplicitQuick| QuickProfile["skills/ppt-master/workflows/profiles/quick-generate.md"]
    RoutingModule -->|BeautifyExisting| BeautifyProfile["skills/ppt-master/workflows/profiles/beautify-pptx.md"]
    RoutingModule -->|RasterFrames| ImageToPptxProfile["skills/ppt-master/workflows/profiles/image-to-pptx.md"]
    
    QuickProfile --> QuickExec["BypassStrategistAndLock"]
    BeautifyProfile --> RelayoutExec["Strict1to1Relayout"]
    ImageToPptxProfile --> CodexExec["CodexRasterReconstruction"]

    QuickExec --> ExportStage["ExportNativePPTX"]
    RelayoutExec --> ExportStage
    CodexExec --> ExportStage

    sub: "Sources: AGENTS.md:20-31, skills/ppt-master/workflows/routing.md"
```
Sources: `AGENTS.md:20-31`()

---

# Page: SVG Post-Processing Guide

# SVG Post-Processing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/technical-design.md](docs/technical-design.md)

</details>



## Purpose and Scope

This document details the SVG post-processing procedures that transform raw AI-generated SVG files into production-ready, PowerPoint-compatible outputs. Post-processing addresses technical compatibility issues—such as image stretching, icon placeholders, and rounded corner rendering—that cannot be reliably resolved during initial AI generation by the **Executor** roles.

**Scope covered:**
- The `finalize_svg.py` orchestrator and its sequential transformation pipeline.
- Individual processing utilities (embedding icons, fixing aspect ratios, Base64 encoding).
- The directory transition from `svg_output/` to `svg_final/`.
- The quality validation gate before export using `svg_quality_checker.py`.

Sources: [skills/ppt-master/scripts/finalize_svg.py:1-30](), [docs/technical-design.md:82-92]()

---

## Post-Processing Pipeline Architecture

The post-processing pipeline is implemented as a multi-step sequential transformation orchestrated by `finalize_svg.py`. It serves as a mandatory bridge between the raw output and the final PPTX conversion, ensuring compliance with the project-canonical SVG intermediate language [docs/technical-design.md:13-26]().

### Pipeline Flow

Diagram: Pipeline Processing Flow
```mermaid
graph TB
    Input["projects_name_svg_output"]
    Step1["embed_icons"]
    Step2["crop_images"]
    Step3["fix_aspect"]
    Step4["embed_images"]
    Step5["flatten_text"]
    Step6["fix_rounded"]
    Output["projects_name_svg_final"]
    Validation["svg_quality_checker_py"]

    Input --> Copy["Copy_svg_output_to_svg_final"]
    Copy --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Output
    Output -.validate.-> Validation
```

Sources: [skills/ppt-master/scripts/finalize_svg.py:92-212](), [docs/technical-design.md:88-92]()

### System Entities to Code Mapping

This diagram bridges natural language processing steps to the specific Python modules and functions responsible for the transformation.

Diagram: Code Entity Mapping for SVG Processing
```mermaid
classDiagram
    class FinalizeOrchestrator {
        +finalize_svg.py
        +run_pipeline(project_path)
    }
    class IconProcessor {
        +embed_icons.py
        +process_svg_file()
    }
    class ImageProcessor {
        +fix_image_aspect.py
        +fix_image_aspect_in_svg()
        +crop_images.py
    }
    class ImageEmbedder {
        +embed_images.py
        +embed_images_in_svg()
    }
    class TextProcessor {
        +flatten_tspan.py
        +flatten_text_with_tspans()
    }
    class ShapeProcessor {
        +svg_rect_to_path.py
        +process_svg()
    }

    FinalizeOrchestrator --> IconProcessor : "Step 1: embed-icons"
    FinalizeOrchestrator --> ImageProcessor : "Step 2 & 3: fix-aspect"
    FinalizeOrchestrator --> ImageEmbedder : "Step 4: embed-images"
    FinalizeOrchestrator --> TextProcessor : "Step 5: flatten-text"
    FinalizeOrchestrator --> ShapeProcessor : "Step 6: fix-rounded"
```

Sources: [skills/ppt-master/scripts/finalize_svg.py:33-38](), [skills/ppt-master/scripts/finalize_svg.py:215-243]()

---

## The finalize_svg.py Orchestrator

### Core Functionality

The `finalize_svg.py` script acts as the unified entry point for all post-processing transformations. It enforces strict execution ordering to prevent dependency conflicts (e.g., calculating aspect ratios before embedding image assets).

**Key Rules:**
- **Sequential Execution**: Steps must execute in a predefined linear order [skills/ppt-master/scripts/finalize_svg.py:92-212]().
- **Directory Transition**: It initializes a clean `svg_final/` directory by copying contents from `svg_output/` [skills/ppt-master/scripts/finalize_svg.py:102-120]().
- **Source Protection**: `svg_output/` is treated as a read-only artifact store, ensuring all mutations occur exclusively within `svg_final/` [skills/ppt-master/scripts/finalize_svg.py:102-120]().

Sources: [skills/ppt-master/scripts/finalize_svg.py:92-120]()

### Selective Processing with --only Flag

Users and workflows can target specific transformations using the `--only` command-line argument. This is useful during debugging or incremental asset updates.

| Flag | Function Called | Target Issue |
| :--- | :--- | :--- |
| `embed-icons` | `embed_icons.process_svg_file` | Placeholders like `<use data-icon="rocket"/>` |
| `crop-images` | `crop_images.process` | Images using `slice` fill behavior |
| `fix-aspect` | `fix_image_aspect.fix_image_aspect_in_svg` | Stretched images during shape conversion |
| `embed-images` | `embed_images.embed_images_in_svg` | External file paths in `href` attributes |
| `flatten-text` | `flatten_tspan.flatten_text_with_tspans` | Complex nested `<tspan>` structures |
| `fix-rounded` | `svg_rect_to_path.process_svg` | Rounded corners missing in DrawingML |

Sources: [skills/ppt-master/scripts/finalize_svg.py:215-243](), [skills/ppt-master/scripts/finalize_svg.py:249-268]()

---

## Key Processing Modules

### Image Aspect and Cropping (Steps 2 & 3)

PowerPoint's DrawingML engine often ignores the SVG `preserveAspectRatio` attribute during shape conversion.
- **`fix-aspect`**: Recalculates `x`, `y`, `width`, and `height` based on the native dimensions of image files in the project's `images/` directory [skills/ppt-master/scripts/finalize_svg.py:148-161]().
- **`crop-images`**: Computes crop parameters for images configured with `slice` behavior, translating them into simpler `meet` representations supported by PowerPoint [skills/ppt-master/scripts/finalize_svg.py:148-161]().

Sources: [skills/ppt-master/scripts/finalize_svg.py:148-161]()

### Image Embedding (Step 4)

To ensure SVGs are self-contained and portable, external image references are converted into Base64 data URIs. This is required for the flat-to-OOXML transition during export.
- **Input**: `href="../images/photo.jpg"`
- **Output**: `href="data:image/png;base64,..."`
- **Supported Formats**: JPEG, PNG, GIF, WebP [skills/ppt-master/scripts/finalize_svg.py:163-174]().

Sources: [skills/ppt-master/scripts/finalize_svg.py:163-174]()

### Rounded Corner Conversion (Step 6)

PowerPoint interprets `<rect rx="10"/>` as a standard sharp-cornered rectangle during conversion.
- **Logic**: The `svg_rect_to_path.py` utility converts `<rect>` elements with rounding attributes into `<path>` elements using explicit line (`L`) and arc (`A`) commands [skills/ppt-master/scripts/finalize_svg.py:70-90]().

Sources: [skills/ppt-master/scripts/finalize_svg.py:70-90]()

---

## Quality Validation

### svg_quality_checker.py

Before handing finalized assets to `svg_to_pptx.py`, the `svg_quality_checker.py` tool runs a strict validation pass against the intermediate language contract [docs/technical-design.md:34-35]().

**Checks Performed:**
- **ViewBox Verification**: Ensures the `viewBox` matches the project's canvas format (e.g., `0 0 1280 720` for 16:9).
- **Banned Elements**: Rejects forbidden elements and attributes such as `<foreignObject>`, `<style>`, `class`, and `<script>`.
- **Resource Integrity**: Confirms all raster images are fully embedded (no relative local paths remaining).
- **Coordinate Integrity**: Validates numeric bounds for layout coordinates.

Sources: [docs/technical-design.md:34-35](), [skills/ppt-master/scripts/finalize_svg.py:204-211]()

---

## Common Commands

```bash
# 1. Run the full post-processing pipeline
python3 skills/ppt-master/scripts/finalize_svg.py projects/my_project

# 2. Validate the finalized SVG assets (Mandatory pre-export gate)
python3 skills/ppt-master/scripts/svg_quality_checker.py projects/my_project --stage final

# 3. Export finalized SVG workspace to PPTX
python3 skills/ppt-master/scripts/svg_to_pptx.py projects/my_project
```

Sources: [skills/ppt-master/scripts/finalize_svg.py:204-211](), [docs/technical-design.md:86-88]()

---

# Page: Image Embedding Guide

# Image Embedding Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [AGENTS.md](AGENTS.md)

</details>



## Purpose and Scope

This guide explains the complete technical workflow for integrating images into SVG slides within the PPT Master system, transitioning from initial image manifest definitions to final Base64 embedding, aspect-ratio correction, and pre-flight validation. It covers the resource manifest format (`image_prompts.json`), lifecycle statuses (`Pending`, `Existing`, `Placeholder`), external vs. Base64 embedding strategies, and automated processing handled by scripts such as `finalize_svg.py` and `analyze_images.py`.

For related workflows, see [Image Generator Role](4.3.-Image-Generator-Role), [SVG Post-Processing Guide](8.2.-SVG-Post-Processing-Guide), and the overarching generation pipeline.

Sources: [AGENTS.md:20-21](), [.env.example:1-30]()

---

## Image Resource Manifest System

### Manifest Structure

The image resource manifest is tracked via `image_prompts.json` inside project directories. It defines all graphic assets required for a presentation slide deck, including their operational parameters and generation states.

**Key Data Structure Fields**:
- `filename`: Target filename stored under the `images/` project subdirectory.
- `status`: Current lifecycle stage of the asset (`Pending`, `Existing`, or `Placeholder`).
- `aspect_ratio`: Target ratio string (e.g., `"16:9"`, `"4:3"`).
- `prompt`: Detailed generation instructions following the Unified Prompt Structure.
- `purpose`: Functional role within the slide layout (e.g., `"Cover background"`).

Sources: [AGENTS.md:45-46](), [.env.example:1-15]()

### Image Status Types

The system manages asset readiness through three distinct status types:

| Status | Meaning | System Handling |
|-------|---------|-------------------|
| `Pending` | Requires AI generation from a prompt description | Triggers `image_gen.py` to produce the asset. |
| `Existing` | User-provided image or pre-generated asset | Verified via `analyze_images.py` metadata checks. |
| `Placeholder` | Deferred or unavailable asset | Executor renders a styled dashed rectangle in the SVG. |

Sources: [AGENTS.md:24-24](), [.env.example:21-30]()

### File Organization

The project directory structure maintains strict separation between external references during authoring and fully embedded assets ready for export:

```
project_name/
├── images/                          # Image source directory
│   ├── cover_bg.png                # Actual bitmap files
│   └── image_prompts.json          # Resource manifest
├── svg_output/                      # Raw SVG with external references
│   └── 01_cover.svg                # <image href="../images/cover_bg.png"/>
└── svg_final/                       # Processed SVG with embedded images
    └── 01_cover.svg                # <image href="data:image/png;base64,..."/>
```

Sources: [AGENTS.md:28-28](), [.env.example:10-20]()

---

## Image Integration Methods

### Code Entity Space: Integration Workflow

The transformation from relative external paths to self-contained Base64 data URIs is performed by the `svg_finalize` subpackage during post-processing.

**Integration Data Flow**
```mermaid
graph LR
    subgraph "DevelopmentPhase[svg_output]"
        SVG_Out["SVG_Element<br/>(image)"]
        Href_Rel["href='../images/...'"]
        Img_File["Bitmap Asset<br/>(.png/.jpg)"]
        
        SVG_Out -- "references" --> Href_Rel
        Href_Rel -- "points to" --> Img_File
    end
    
    subgraph "Transformation[finalize_svg.py]"
        Embed_Script["embed_images.py"]
        Base64_Enc["base64.b64encode()"]
        
        Img_File --> Embed_Script
        Embed_Script --> Base64_Enc
    end
    
    subgraph "ProductionPhase[svg_final]"
        SVG_Final["SVG_Element<br/>(image)"]
        Data_URI["href='data:image/png;base64,...'"]
        
        Base64_Enc --> Data_URI
        Data_URI --> SVG_Final
    end
```

| Method | Advantages | Disadvantages | Use Case |
|--------|-----------|---------------|----------|
| **External Reference** | Small SVG file size; easy live updating. | Requires relative path resolution and folder bundling. | Local development and iteration |
| **Base64 Embedded** | Fully self-contained; works offline. | Increases file size (~33% payload overhead). | Final PPTX Export and distribution |

Sources: [AGENTS.md:38-38](), [.env.example:21-40]()

---

## Image Processing Pipeline

### Automation Logic

Image post-processing is governed by modules within the `svg_finalize` package, orchestrated directly by `finalize_svg.py`.

**Processing Pipeline**
```mermaid
graph TB
    Input["svg_output/*.svg"]
    
    subgraph "PostProcessingPipeline[finalize_svg.py]"
        Step1["crop_images.py<br/>(Preserve Aspect Slice)"]
        Step2["fix_image_aspect.py<br/>(Prevent Stretching)"]
        Step3["embed_images.py<br/>(Base64 Encoding)"]
    end
    
    Output["svg_final/*.svg"]
    
    Input --> Step1 --> Step2 --> Step3 --> Output
```

### Aspect Ratio Preservation

PowerPoint's DrawingML conversion layer frequently ignores `preserveAspectRatio="xMidYMid slice"` attributes, which can lead to distorted or stretched bitmap rendering. The pipeline addresses this through two steps:

1.  **`crop_images.py`**: Physically crops the source bitmap when `preserveAspectRatio="slice"` is required, aligning bitmap dimensions with the target SVG container bounds.
2.  **`fix_image_aspect.py`**: Recalculates `<image>` element layout coordinates (`width`, `height`, `x`, `y`) based on native source dimensions to guarantee visual fidelity without relying on fragile CSS scaling rules.

Sources: [AGENTS.md:38-38](), [.env.example:40-60]()

---

## Pre-flight Image Analysis

### analyze_images.py Tool

Before running final packaging routines, `analyze_images.py` inspects all assets inside the `images/` directory to validate project constraints.

**Core Functions**:
- **Metadata Extraction**: Reads header dimensions and computes actual aspect ratios.
- **Source Verification**: Checks whether asset ratios align with manifest requirements.
- **Compatibility Reporting**: Flags discrepancies between requested dimensions and physical file layouts.

| Column | Description |
|--------|-------------|
| `AspectRatio` | Calculated float ratio of `Width / Height`. |
| `SvgRenderable` | Boolean validation of format support in SVG renderers. |
| `PptxNativeSupported` | Boolean validation for DrawingML export compatibility. |
| `Category` | Categorization based on ratio bounds (e.g., `"Portrait"`, `"Landscape"`). |

Sources: [AGENTS.md:24-24](), [.env.example:60-80]()

---

## Usage Guide

### Command Reference

**Full Pipeline Execution**:
```bash
# Processes icons, crops images, fixes aspect ratios, and embeds Base64 URIs
python3 "${SKILL_DIR}/scripts/finalize_svg.py" projects/my_project
```

**Selective Image Embedding**:
```bash
# Execute only the Base64 conversion step
python3 "${SKILL_DIR}/scripts/finalize_svg.py" projects/my_project --only embed-images
```

### Validation Checklist

1.  **Existence**: Verify all entries in the `images/` folder match items declared in `image_prompts.json`.
2.  **Analysis**: Run `analyze_images.py` to confirm that bitmap resolutions match design specs.
3.  **Preview**: Inspect `svg_output/` files to ensure correct relative paths to resource files.
4.  **Finalization**: Check that `svg_final/` output files contain `data:image/...` Base64 strings for self-contained distribution.

Sources: [AGENTS.md:7-13](), [.env.example:1-30]()

---

# Page: Create Template Workflow

# Create Template Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/templates-architecture.md](docs/templates-architecture.md)
- [docs/templates-guide.md](docs/templates-guide.md)

</details>



The `create-template.md` pipeline and its four child workflows (`create-brand`, `create-style`, `create-layout`, and `create-deck`) allow PPT Master to ingest reference materials, brand assets, or existing presentations and compile them into standardized, globally registered template workspaces [docs/templates-architecture.md:13-20](). Unlike presentation generation workflows, this pipeline focuses on producing reusable design systems and layout assets [docs/templates-architecture.md:13-20]().

---

## 1. Workflow Overview and Child Workflows

The template creation workflow supports four specialized child paths, each defining a different segment of the design system [docs/templates-architecture.md:13-20](). 

| Child Workflow | Target Workspace | Contributed Scope |
|---|---|---|
| `create-brand` | `templates/brands/<id>/` | Color palettes, typography rules, logos, voice, and icon styles [docs/templates-architecture.md:17-17]() |
| `create-style` | `templates/styles/<id>/` | Portable communication methods, visual defaults, and page-role vocabularies [docs/templates-architecture.md:18-18]() |
| `create-layout` | `templates/layouts/` | Brand-neutral structure, canvas specs, page types, and SVG rosters [docs/templates-architecture.md:19-19]() |
| `create-deck` | `templates/decks/<id>/` | Integrated identity, structure, and recurring presentation family prototypes [docs/templates-architecture.md:20-20]() |

"Template Creation Natural Language to Code Space Bridge"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserBrief["Template Brief and Design Goals"]
        SourceRefs["Reference PPTX / Brand Guidelines / Web Assets"]
    end

    subgraph "CodeEntitySpace"
        CreateTemplateScript["workflows/create-template/create-template.md"]
        BrandWorkflow["create-brand.md"]
        StyleWorkflow["create-style.md"]
        LayoutWorkflow["create-layout.md"]
        DeckWorkflow["create-deck.md"]
        TemplateImport["skills/ppt-master/scripts/pptx_template_import.py"]
        DesignSpec["templates/<kind>/<id>/templates/design_spec.md"]
        WorkspaceDir["templates/<kind>/<id>/"]
    end

    UserBrief --> CreateTemplateScript
    SourceRefs --> CreateTemplateScript
    CreateTemplateScript --> BrandWorkflow
    CreateTemplateScript --> StyleWorkflow
    CreateTemplateScript --> LayoutWorkflow
    CreateTemplateScript --> DeckWorkflow
    BrandWorkflow --> TemplateImport
    LayoutWorkflow --> TemplateImport
    DeckWorkflow --> TemplateImport
    TemplateImport --> DesignSpec
    DesignSpec --> WorkspaceDir
```

Sources: [docs/templates-architecture.md:13-20](), [docs/templates-guide.md:27-34]()

---

## 2. Gathering the Template Brief and Importing References

The first operational stage gathers the template brief—defining ID, display name, kind, category, tone, and canvas format [docs/templates-guide.md:27-34](). When reference materials such as an existing PowerPoint file or branding PDF are provided, automated extraction tools parse the binary package [docs/templates-architecture.md:113-115]().

The `pptx_template_import.py` script extracts metadata, color palettes, and typographic scales from source decks [skills/ppt-master/scripts/pptx_template_import.py:1-15](). For visual geometry extraction, `pptx_to_svg.py` performs reverse OOXML-to-SVG conversion, yielding editable vector representations that the `Template_Designer` role uses to construct compliant slot hierarchies [docs/templates-architecture.md:22-22]().

"Reference Import and Extraction Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawPPTX["Input Presentation File"]
        AssetBrief["Design Spec Requirements"]
    end

    subgraph "CodeEntitySpace"
        TemplateImportScript["skills/ppt-master/scripts/pptx_template_import.py"]
        PptToSvgScript["skills/ppt-master/scripts/pptx_to_svg.py"]
        TemplateDesignerRole["Template_Designer Role"]
        TargetDesignSpec["design_spec.md"]
    end

    RawPPTX --> TemplateImportScript
    RawPPTX --> PptToSvgScript
    AssetBrief --> TemplateDesignerRole
    TemplateImportScript --> TargetDesignSpec
    PptToSvgScript --> TemplateDesignerRole
    TemplateDesignerRole --> TargetDesignSpec
```

Sources: [docs/templates-architecture.md:22-22](), [skills/ppt-master/scripts/pptx_template_import.py:1-15]()

---

## 3. Template_Designer Invocation and Authoring

Once references and briefs are processed, the `Template_Designer` role is invoked to generate the required structural assets [docs/templates-architecture.md:22-22](). 

For `layout` and `deck` template kinds, the workspace requires complete preview SVGs with root Master/Layout keys, direct atomic Master/Layout elements, and top-level semantic slot groups [docs/templates-architecture.md:22-22](). Every slot must have positive design-zone bounds and exactly one compatible carrier, while composite `object` regions use explicit proxy bindings [docs/templates-architecture.md:22-22](). 

Sources: [docs/templates-architecture.md:22-22]()

---

## 4. Validation, Exports, and Review

After authoring or importing layouts, the workspace undergoes strict verification before being registered.

1. **Quality Checks**: The `svg_quality_checker.py` script runs against generated SVGs to verify compliance with banned-feature blacklists and coordinate structures [skills/ppt-master/scripts/svg_quality_checker.py:1-15]().
2. **Preview Export**: Multi-Master packages generate an optional review export (`exports/<id>_template_preview.pptx`) via `template_preview_pptx.py` to confirm fidelity [docs/templates-architecture.md:97-99]().

"Validation and Registration Pipeline"
```mermaid
sequenceDiagram
    participant TD as Template_Designer
    participant QC as svg_quality_checker.py
    participant PE as template_preview_pptx.py
    participant Reg as register_template.py
    participant Index as *_index.json

    TD->>QC: Validate workspace SVGs and design_spec.md
    QC-->>TD: Quality Pass (0 Errors)
    TD->>PE: Generate review export
    PE-->>Index: exports/<id>_template_preview.pptx
    TD->>Reg: Trigger registration script
    Reg->>Index: Update global kind index
```

Sources: [docs/templates-architecture.md:97-99](), [skills/ppt-master/scripts/svg_quality_checker.py:1-15]()

---

## 5. Index Registration

Templates are cataloged via registration scripts that update the global kind indexes (e.g., `layouts_index.json`, `brands_index.json`, `styles_index.json`, or `decks_index.json`) [docs/templates-architecture.md:24-27](). 

Library workspaces follow a strict directory structure under `skills/ppt-master/templates/<kind>/<id>/` containing `templates/design_spec.md`, optional `images/` or `icons/imported/` assets, and optional `exports/` [docs/templates-architecture.md:84-99](). The workflow never scans directories directly during generation; discovery relies entirely on these registered index entries [docs/templates-guide.md:82-84]().

Sources: [docs/templates-architecture.md:84-99](), [docs/templates-guide.md:82-84]()

---

# Page: Edit Native PPTX Workflow

# Edit Native PPTX Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/powerpoint-svg-mapping.md](docs/powerpoint-svg-mapping.md)

</details>



This page documents the `edit-native-pptx` workflow (`skills/ppt-master/workflows/edit-native-pptx.md`), which allows users to consume a raw PowerPoint presentation alongside new material or modifications, executing a precise roundtrip workspace via `pptx_to_svg.py --roundtrip`. Rather than running a full SVG generation pipeline, this workflow preserves unchanged slides byte-for-byte, performs targeted object rebuilds for modified slides, overlays notes, narration, timings, and transitions, and enforces strict export validation (`rebuilt=0`).

Sources: [AGENTS.md:26-32](), [docs/powerpoint-svg-mapping.md:55-55]()

---

## Roundtrip Workspace and `pptx_to_svg.py`

When raw PPTX templates and new content or updates are supplied, the system initializes a roundtrip workspace using `pptx_to_svg.py` with the `--roundtrip` flag. This preserves the exact Open XML package structure, relationships, and unedited slide parts of the original deck.

### Implementation Mechanics
* **`pptx_to_svg.py`**: Deconstructs the input `.pptx` archive, parsing slides into editable SVG representations while writing out sidecar package metadata and package parts.
* **Workspace Isolation**: Creates a structured staging directory containing extracted slide SVGs, asset directories, and a roundtrip tracking manifest. Unchanged slides retain their original binary packaging references, ensuring zero degradation or alteration during export.

**Roundtrip Workspace Initialization Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputPPTX["Raw PPTX Deck"]
        Updates["New Content / Updates"]
    end

    subgraph "Code Entity Space: pptx_to_svg.py"
        Parse["pptx_to_svg.py --roundtrip"]
        Extract["Extract Slide SVGs"]
        Manifest["Build Roundtrip Manifest"]
        
        Parse --> Extract
        Parse --> Manifest
        InputPPTX --> Parse
    end

    subgraph "Workspace Space"
        SVGs["svg_input/ & svg_output/"]
        Sidecars["Package Metadata"]
    end

    Extract --> SVGs
    Manifest --> Sidecars
    Updates --> SVGs
```
Sources: [AGENTS.md:26-32](), [docs/powerpoint-svg-mapping.md:55-55]()

---

## Page Plan Selection, Order, and Repetition

The `edit-native-pptx` workflow relies on `page_plan.json` to orchestrate which slides are retained, which are reordered, which are repeated, and which undergo targeted rebuilding.

### Controlling Slide Lifecycle
* **Selection**: The plan explicitly flags slide indices from the roundtrip workspace as either `retained` (byte-for-byte copy), `modified` (targeted object rebuild), or `inserted` (newly generated from the SVG pipeline).
* **Order & Repetition**: Slides can be reordered or referenced multiple times across the presentation tree without duplicating underlying binary assets, referencing the same root layout or master elements established during the initial `--roundtrip` phase.

Sources: [AGENTS.md:26-32](), [docs/powerpoint-svg-mapping.md:55-55]()

---

## Byte-for-Byte Restoration and Targeted Object Rebuilds

A core invariant of the `edit-native-pptx` workflow is that slides marked as unchanged are preserved byte-for-byte, while modified slides undergo targeted object rebuilding.

### Export Validation (`rebuilt=0`)
* **Byte-for-Byte Restoration**: For any slide index lacking modification flags in `page_plan.json`, the original slide part XML and binary relationships are copied directly into the final archive without passing through the SVG-to-DrawingML compiler.
* **Targeted Rebuilds**: Only slides explicitly flagged for content updates or visual patches are processed through the SVG compilation pipeline and converted to DrawingML objects.
* **Validation**: Final delivery checks verify the compilation metrics, ensuring that unedited slides report `rebuilt=0` to guarantee zero unintended layout shifts or font re-allocations.

**Targeted Rebuild and Restoration Flow**
```mermaid
graph LR
    Plan["page_plan.json"] --> Router["Execution Router"]
    
    Router -->|Unchanged Slide| Restore["Byte-for-Byte Restoration (rebuilt=0)"]
    Router -->|Modified Slide| Rebuild["Targeted SVG Rebuild"]
    
    Restore --> Package["Final PPTX Package"]
    Rebuild --> Package
```
Sources: [AGENTS.md:26-32](), [docs/powerpoint-svg-mapping.md:55-55]()

---

## Notes, Narration, Timing, and Transition Overlays

Finished presentations or decks undergoing enhancement in this workflow can receive multimedia and structural overlays without disturbing visible slide graphics.

### Overlay Capabilities
* **Speaker Notes**: Injected directly into the slide part's notes relationship nodes.
* **Narration Audio**: Audio blobs generated via TTS backends are added to the package relationship folder and linked via slide timing triggers.
* **Timings & Transitions**: Configures `auto-advance` durations and native DrawingML slide transition effects based on metadata configurations [docs/powerpoint-svg-mapping.md:126-130]().

Sources: [AGENTS.md:32-33](), [docs/powerpoint-svg-mapping.md:126-130]()

---

# Page: Supporting Stages and Quick Reference

# Supporting Stages and Quick Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/faq.md](docs/faq.md)
- [docs/zh/faq.md](docs/zh/faq.md)

</details>



This page covers the workflow supporting stages (`stages/` catalog) and acts as a condensed quick-reference guide for command templates, file naming conventions, tool chain architectures, PowerPoint compatibility rules, and troubleshooting patterns. It bridges natural language user intentions with underlying Python scripts and workspace artifacts.

---

## Supporting Stages Catalog

The PPT Master execution pipeline includes modular supporting stages that can be invoked conditionally during project lifecycles. These stages handle peripheral needs such as audio synthesis, animations, topic research, and interactive reviews.

| Stage Name | Workflow / Script Path | Purpose and Activation Trigger |
|------------|------------------------|--------------------------------|
| `apply-template-workspace` | `skills/ppt-master/workflows/stages/` | Applies extracted templates or workspace material to active projects. |
| `customize-animations` | `skills/ppt-master/workflows/stages/` | Configures element-level animations and motion plans via `pptx_animations.py` [AGENTS.md:33-33](). |
| `generate-audio` | `skills/ppt-master/workflows/stages/` | Synthesizes narration audio from presenter notes using `notes_to_audio.py` [AGENTS.md:33-33](). |
| `live-preview` | `skills/ppt-master/workflows/stages/` | Launches the interactive editing server via `svg_editor/server.py` for real-time inspection. |
| `refine-spec` | `skills/ppt-master/workflows/stages/` | Iterates on `design_spec.md` and updates `spec_lock.md` via `update_spec.py`. |
| `resume-execute` | `skills/ppt-master/workflows/stages/` | Restores interrupted or checkpointed generation runs from project state metadata. |
| `topic-research` | `skills/ppt-master/workflows/stages/` | Gathers factual baselines and provenance when inputs are topic-only [AGENTS.md:24-24](). |
| `verify-charts` | `skills/ppt-master/workflows/stages/` | Validates chart and table registries against data specifications. |
| `visual-review` | `skills/ppt-master/workflows/stages/` | Renders slide SVGs to PNG via Playwright for visual inspection [AGENTS.md:33-33](). |
| `web-image-review` | `skills/ppt-master/workflows/stages/` | Filters and validates web search image candidates before embedding. |

Sources: [AGENTS.md:20-33](), [docs/faq.md:7-10]()

---

## Command Templates

### Source Document Conversion
Converts input formats into unified Markdown ingested by AI roles.

```bash
# Unified dispatcher for all supported formats
python3 skills/ppt-master/scripts/source_to_md.py <input_file_or_url>

# Format-specific converters
python3 skills/ppt-master/scripts/source_to_md/pdf_to_md.py <PDF_file>
python3 skills/ppt-master/scripts/source_to_md/doc_to_md.py <DOCX_file>
python3 skills/ppt-master/scripts/source_to_md/ppt_to_md.py <PPTX_file>
python3 skills/ppt-master/scripts/source_to_md/web_to_md.py <URL>
```

Sources: [docs/faq.md:7-10]()

### Project Lifecycle Management
Commands for managing project directories, canvas formats, and validations via `project_manager.py`.

```bash
# Initialize new project with standard canvas format
python3 skills/ppt-master/scripts/project_manager.py init <project_name> --format ppt169

# Initialize for specific social/print canvas formats (xhs, moments, story, banner, a4)
python3 skills/ppt-master/scripts/project_manager.py init my_post --format xhs

# Import source files into project sources directory
python3 skills/ppt-master/scripts/project_manager.py import-sources <project_path> <source_files...> --move

# Validate project file integrity and structure
python3 skills/ppt-master/scripts/project_manager.py validate <project_path>
```

Sources: [docs/faq.md:33-49]()

### SVG Post-Processing and Export Pipeline
Transforms raw AI-generated SVGs into PowerPoint-compatible DrawingML objects.

```bash
# Execute 6-step finalization (icons, cropping, Base64 embedding, text flattening)
python3 skills/ppt-master/scripts/finalize_svg.py <project_path>

# Export finalized SVGs to native PowerPoint (.pptx)
python3 skills/ppt-master/scripts/svg_to_pptx.py <project_path>

# Export with strict line fidelity (one text box per line)
python3 skills/ppt-master/scripts/svg_to_pptx.py <project_path> --no-merge

# Enable element-level animations during export
python3 skills/ppt-master/scripts/svg_to_pptx.py <project_path> -a auto --animation-trigger on-click
```

Sources: [AGENTS.md:33-38]()

---

## Tool Chain Architecture

### Natural Language Space to Code Entity Space: Execution Pipeline
This diagram bridges user-facing generation requests to specific Python script entries and file system states.

Title: "Natural_Language_to_Code_Bridge"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["SourceConversion"]
        NL2["ProjectInitialization"]
        NL3["SVGGeneration"]
        NL4["SVGFinalization"]
        NL5["PPTXExport"]
    end
    
    subgraph "CodeEntitySpace"
        CE1["source_to_md.py"]
        CE2["project_manager.py"]
        CE3["ExecutorRoles"]
        CE4["finalize_svg.py"]
        CE5["svg_to_pptx.py"]
    end
    
    subgraph "FileSystemSpace"
        FS1["projects/title_format_date/"]
        FS2["svg_output/"]
        FS3["svg_final/"]
        FS4["exports/"]
    end
    
    NL1 --> CE1
    NL2 --> CE2
    CE2 --> FS1
    NL3 --> CE3
    CE3 --> FS2
    NL4 --> CE4
    FS2 --> CE4
    CE4 --> FS3
    NL5 --> CE5
    FS3 --> CE5
    CE5 --> FS4
```

Sources: [AGENTS.md:20-38]()

### Processing Pipeline Details: finalize_svg.py
The internal transformation sequence executed by `finalize_svg.py` on raw SVGs.

Title: "SVG_Finalization_Pipeline"
```mermaid
graph LR
    Raw["svg_output/"]
    
    subgraph "finalize_svg.py"
        S1["embed_icons.py"]
        S2["crop_images.py"]
        S3["fix_image_aspect.py"]
        S4["embed_images.py"]
        S5["flatten_text.py"]
        S6["fix_rounded_rects.py"]
    end
    
    Final["svg_final/"]
    
    Raw --> S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> Final
```

Sources: [AGENTS.md:38-38]()

---

## File Structure Patterns and Naming Conventions

### Project Directory Layout
Generated by `project_manager.py` during initialization [AGENTS.md:20-22]().

```text
projects/<title>_<format>_YYYYMMDD/
├── README.md                              # Project metadata & history
├── spec_lock.md                           # Machine-readable design contract
├── design_spec.md                         # Human-readable Strategist specification
├── sources/                               # Markdown source materials
├── images/                                # Local assets & generated images
│   ├── image_prompts.json                 # Manifest for image generation
│   └── formula_manifest.json              # LaTeX formulas for rendering
├── svg_output/                            # Raw AI-generated SVG files
└── svg_final/                             # Processed SVGs ready for export
```

Sources: [AGENTS.md:20-45]()

### Naming Conventions

| Entity | Pattern | Example |
|--------|---------|---------|
| **Project folder** | `<title>_<format>_<YYYYMMDD>` | `ai_roadmap_ppt169_20260520` |
| **SVG slide** | `slide_<NN>_<topic>.svg` | `slide_01_cover.svg` |
| **Exported PPTX** | `<project_name>_<timestamp>.pptx` | `ai_roadmap_202605201430.pptx` |

Sources: [AGENTS.md:10-11]()

---

## Technical Specifications and Compatibility Rules

### PowerPoint Compatibility Rules
Constraints enforced during SVG generation to ensure correct DrawingML conversion.

| Feature | Status | Alternative / Rule |
|---------|--------|---------------------|
| `rgba()` | **Banned** | Use `fill-opacity` or `stroke-opacity` |
| `<g opacity>` | **Banned** | Set opacity on each child element individually |
| `mask`, `style` | **Banned** | Use inline presentation attributes only |
| `foreignObject` | **Banned** | Use standard SVG `<text>` and `<tspan>` |
| `clipPath` | **Allowed** | Restricted to `<image>` with a single shape child |

Sources: [AGENTS.md:38-38]()

### Role Variants (Executors)

| Role | Use Case | Characteristics |
|------|----------|-----------------|
| `Executor_General` | Standard presentation scenarios | Flexible layouts, high creative variance |
| `Executor_Consultant` | Business and corporate decks | Structured, data-dense, professional styling |
| `Executor_Consultant_Top`| MBB / Tier 1 consulting | SCQA frameworks, 5 core consulting techniques |

Sources: [AGENTS.md:20-20]()

---

## FAQ and Troubleshooting Patterns

### Common Issues

**Q: Text overflows or elements are misaligned.**
* **Cause**: Model coordinate calculation error or font metric mismatch.
* **Fix**: Switch to an advanced model (e.g., Claude Opus/Sonnet). Use the `svg_editor/server.py` live preview server to annotate and re-generate.
* **Sources**: [docs/faq.md:49-50]()

**Q: How do I update global design settings (colors/fonts) across all slides?**
* **Workflow**: 
  1. Edit `spec_lock.md` directly with new hex codes or font tokens.
  2. Run `python3 skills/ppt-master/scripts/update_spec.py <project_path>`.
  3. Re-run the Executor on affected pages to ingest the updated contract.
* **Sources**: [AGENTS.md:44-45]()

**Q: The generated PPTX fails to open or displays a "Repaired" warning.**
* **Cause**: Invalid or banned SVG features present in raw files (e.g., `foreignObject` or `style` tags).
* **Fix**: Verify SVG source against the compatibility blacklist in `shared-standards-core.md`.
* **Sources**: [AGENTS.md:38-38]()

### Quick Reminders
* **LaTeX Formulas**: Supported via `latex_render.py` [docs/faq.md:9]()
* **Audio & Video**: Run `notes_to_audio.py` for narration synthesis.
* **Direct PPTX Fill**: Use the **Fill Native PPTX** route to clone existing deck structures [AGENTS.md:26-26]().
* **Repository Update**: Run `python3 skills/ppt-master/scripts/update_repo.py` to sync latest improvements [docs/faq.md:57-66]().

Sources: [docs/faq.md:1-85](), [AGENTS.md:1-51]()

---

# Page: Contributing and Governance

# Contributing and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [SPONSORING.md](SPONSORING.md)
- [SPONSORING_CN.md](SPONSORING_CN.md)
- [docs/rules/README.md](docs/rules/README.md)

</details>



This page documents the formal processes, governance rules, and community standards for contributing to the **PPT Master** ecosystem [CONTRIBUTING.md:1](). As a solo-maintained open-source project driven by Python automation and LLM prompt engineering, PPT Master enforces strict contribution guidelines, rule ownership policies, and security procedures.

For deep technical details, see the child pages:
- [Code and Prompt Style Rules](#9.1) — Detailed technical standards for Python scripts, prompt layering, and language constraints.
- [PR and Issue Triage Process](#9.2) — The step-by-step maintainer triage gates, templates, and review policies.
- [Documentation Set and Roadmap](#9.3) — Mapping of the `docs/` tree, bilingual parity, and project roadmap.

---

## 1. Governance Framework and Core Policies
The project relies on clear boundaries to protect review bandwidth and maintain technical independence [CONTRIBUTING.md:32](). Core governance files define conduct, contributions, security, and project funding:

*   **[CONTRIBUTING.md]()**: Outlines contribution paths, prerequisites, and what kinds of PRs are accepted or rejected [CONTRIBUTING.md:1-81]().
*   **[CODE_OF_CONDUCT.md]()**: Establishes a welcoming, professional, harassment-free environment based on Contributor Covenant 2.1 [CODE_OF_CONDUCT.md:3-90]().
*   **[SECURITY.md]()**: Specifies private vulnerability reporting guidelines and response SLAs [SECURITY.md:1-51]().
*   **[SPONSORING.md]()** (and `SPONSORING_CN.md`): Governs corporate partnerships, individual support via PayPal/Alipay, and project boundaries [SPONSORING.md:1-108]().

**Sources:** [CONTRIBUTING.md:1-81](), [CODE_OF_CONDUCT.md:3-90](), [SECURITY.md:1-51](), [SPONSORING.md:1-108]()

---

## 2. Rule Ownership and Style Standards
Rule definitions are strictly compartmentalized under `docs/rules/` to prevent rule drift and token bloat in agent instruction contexts [docs/rules/README.md:1-19](). Every cross-file rule has a single designated owner section defined in `docs/rules/rule-owners.md`, ensuring that other files only reference it rather than restating it.

For detailed documentation on dependency constraints, inline smoke conventions, token budgets, and language isolation, see [Code and Prompt Style Rules](#9.1).

**Policy to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RULES["docs/rules/README.md"]
        PROMPTS["SKILL.md & references/"]
    end

    subgraph "Code Entity Space"
        REQ["requirements.txt"]
        SCRIPTS["skills/ppt-master/scripts/"]
        CHECKER["svg_quality_checker.py"]
    end

    RULES -->|"Code Style"| SCRIPTS
    RULES -->|"Prompt Rules"| PROMPTS
    PROMPTS -->|"Objective Predicates"| CHECKER
    RULES -->|"Pip-only Constraint"| REQ
```
**Sources:** [docs/rules/README.md:1-19](), [CONTRIBUTING.md:64]()

---

## 3. Maintainer Triage and PR Workflow
Maintainers evaluate all contributions against five sequential triage gates (foundational requirements, capability boundaries, duplication checks, root-cause validity, and evidence completeness) to safeguard project stability [.github/MAINTAINER_PLAYBOOK.md:8-20](). 

For full details on issue templates, confirmation checklists, and AI-assisted review policies, see [PR and Issue Triage Process](#9.2).

**PR Triage Lifecycle**
```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant I as "IssueTracker"
    participant PR as "PullRequest"
    participant M as "Maintainer"

    C->>I: "ProposePromptOrRefactor"
    I->>M: "ReviewCapabilityBoundary"
    M-->>C: "ApprovalToProceed"
    C->>PR: "SubmitPRWithChecklist"
    PR->>M: "GateE_Verification"
    Note over M: "If any checklist box is empty, close immediately."
    M->>M: "GateA_FoundationalCheck"
    M->>PR: "MergeToMain"
```
**Sources:** [.github/MAINTAINER_PLAYBOOK.md:8-17](), [.github/PULL_REQUEST_TEMPLATE.md:14-20]()

---

## 4. Documentation and Bilingual Policy
Documentation spans technical design guides, tutorials, and bilingual mirrors (`docs/` and `docs/zh/`). Governance documents intentionally remain English-only to prevent synchronization drift across translation files [CONTRIBUTING.md:35]().

For a complete map of the documentation tree and roadmap expectations, see [Documentation Set and Roadmap](#9.3).

**Sources:** [CONTRIBUTING.md:35](), [docs/rules/README.md:1-19]()

---

## 5. Security, Licensing, and Sponsoring
- **Security Policy**: Vulnerabilities must be reported privately to `heyug3@gmail.com` rather than via public issues, with an acknowledgment SLA of 72 hours [SECURITY.md:12-27]().
- **Licensing**: Distributed under the standard **MIT License**, permitting free use, modification, and distribution under copyright terms [LICENSE:1-21]().
- **Sponsorship**: Structured sponsorships (Lead, Service, Integration, Supporting) fund ongoing maintenance without compromising technical independence or introducing ads into exported presentations [SPONSORING.md:5-84]().

**Sources:** [SECURITY.md:12-27](), [LICENSE:1-21](), [SPONSORING.md:5-84]()

---

## Child Pages
*   [Code and Prompt Style Rules](#9.1) — Detail docs/rules/: code-style.md, prompt-style.md, language.md, ownership.md, and rule-owners.md.
*   [PR and Issue Triage Process](#9.2) — Explain the PR template confirmations, MAINTAINER_PLAYBOOK triage gates, and issue templates.
*   [Documentation Set and Roadmap](#9.3) — Map the docs/ tree, bilingual parity expectations, and project roadmap.

---

# Page: Code and Prompt Style Rules

# Code and Prompt Style Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rules/code-style.md](docs/rules/code-style.md)
- [docs/rules/language.md](docs/rules/language.md)
- [docs/rules/ownership.md](docs/rules/ownership.md)
- [docs/rules/prompt-layers.md](docs/rules/prompt-layers.md)
- [docs/rules/prompt-style.md](docs/rules/prompt-style.md)
- [docs/rules/rule-owners.md](docs/rules/rule-owners.md)

</details>



This page details the coding standards, prompt authoring discipline, decision ownership tiers, and language rules for the PPT Master codebase and prompt system. These rules ensure strict consistency across the Python toolset under `skills/ppt-master/scripts/` and the AI role definition files under `skills/ppt-master/references/` and `workflows/`, maintaining a predictable environment for both developers and LLM agents [docs/rules/code-style.md:1-5](), [docs/rules/prompt-style.md:1-5](), [docs/rules/ownership.md:1-3]().

---

## 1. Python Coding Standards

The Python codebase, located primarily under `skills/ppt-master/scripts/`, follows a pragmatic style tailored to a flat directory of entry-point scripts rather than a deeply nested traditional package structure [docs/rules/code-style.md:1-5]().

### 1.1 File Header and Imports
Every script under `scripts/` must begin with a uniform shebang, module docstring detailing tool name, purpose, usage, examples, and dependencies [docs/rules/code-style.md:11-28]().
*   **Shebang**: Always use `#!/usr/bin/env python3` [docs/rules/code-style.md:33]().
*   **Import Grouping**: Group imports into standard library, third-party, and local modules, separated by a blank line [docs/rules/code-style.md:39-58]().
*   **`sys.path` Injection**: Because `scripts/` is flat, entry-point scripts manually inject the scripts directory into `sys.path` using `Path(__file__).resolve().parent` before importing local modules, marking them with `# noqa: E402` [docs/rules/code-style.md:69-89]().

Sources: [docs/rules/code-style.md:9-89]()

### 1.2 CLI Entry Points and Console Encoding
Entry points utilize `argparse` with `argparse.RawDescriptionHelpFormatter` to preserve docstring formatting in `--help` [docs/rules/code-style.md:95-100]().
*   **Main Signature**: `main(argv: Optional[list[str]] = None) -> int` returning an exit code, invoked via `raise SystemExit(main())` [docs/rules/code-style.md:105-119]().
*   **Console Encoding**: Every directly runnable entry script must call `configure_utf8_stdio()` from `console_encoding.py` once at startup to force `stdout`/`stderr` to UTF-8 with `errors="replace"`, preventing crashes on non-UTF-8 Windows locales [docs/rules/code-style.md:132-135]().

Sources: [docs/rules/code-style.md:92-136]()

### 1.3 Type Hints and Naming Conventions
Type hints are mandatory for all new public functions using PEP 604 union syntax (`X | Y`) or `typing.Optional`, while avoiding over-specification like nested callables or excessive `Literal` types [docs/rules/code-style.md:139-155](). Naming conventions enforce `snake_case.py` for modules, `snake_case` for public functions, `_snake_case` for private helpers, `UPPER_SNAKE_CASE` for constants, and `PascalCase` for classes [docs/rules/code-style.md:158-167]().

Sources: [docs/rules/code-style.md:139-167]()

---

## 2. Prompt Authoring and Reference Style

Files loaded at runtime (`SKILL.md`, `references/**/*.md`, `workflows/**/*.md`, `templates/*.md`) drive LLM behavior and are treated as high-sensitivity code due to token budget and logic boundary constraints [docs/rules/prompt-style.md:1-5]().

### 2.1 Prompt Content Layers
Prompt files are categorized into four content kinds, balancing execution capability against token consumption [docs/rules/prompt-layers.md:1-16]().
*   **Craft**: Design judgment (e.g., Visual Job Router, elevation tables) living in role prompt files [docs/rules/prompt-layers.md:13]().
*   **Contract**: Minimal canonical forms and tool boundaries (e.g., XML examples) [docs/rules/prompt-layers.md:14]().
*   **Procedure**: Execution steps, commands, and gates living in route authorities or stage runbooks [docs/rules/prompt-layers.md:15]().
*   **Tool Documentation**: Converter and importer behaviors living in `scripts/docs/`, never in prompt files [docs/rules/prompt-layers.md:16]().

Sources: [docs/rules/prompt-layers.md:1-17]()

### 2.2 Voice, Structure, and Inline Labels
Reference files follow a strict catalog format with imperative voice rather than narrative explanation [docs/rules/prompt-style.md:3-5](), [docs/rules/prompt-style.md:45-53](). Substantive paragraphs begin with bolded inline labels to indicate constraint strength [docs/rules/prompt-style.md:73-89]():
*   `**Hard rule**:`: Non-negotiable objective behavior [docs/rules/prompt-style.md:79](), [docs/rules/prompt-style.md:99-103]().
*   `**Forbidden — xxx**:`: Disallowed values or actions [docs/rules/prompt-style.md:80]().
*   `**Mandatory**:`: Required steps within optional phases [docs/rules/prompt-style.md:81]().
*   `**Default — X (may override when …)**:`: Sensible defaults allowing documented overrides [docs/rules/prompt-style.md:82]().
*   `**Reference — not a constraint**:`: Recall aids or stylistic options without single right answers [docs/rules/prompt-style.md:83]().

Sources: [docs/rules/prompt-style.md:45-110]()

### 2.3 One-Language-Per-File Rule
Every Markdown file must be strictly single-language, preventing mixed English scaffolding and Chinese prose inside the same file [docs/rules/language.md:1-7](). Non-English strings are permitted solely when they represent literal content (e.g., trigger phrases, sample values, rendered labels) rather than rules or instructions [docs/rules/language.md:11-23](). Output languages must never be hard-coded; instructions should specify "in the user's chat language" [docs/rules/language.md:26-31]().

Sources: [docs/rules/language.md:1-34]()

---

## 3. Decision Ownership and Rule Governing

Decision ownership and constraint strength are independent. Rules classify decisions across three clear tiers to prevent role overlap and prompt drift [docs/rules/ownership.md:1-18]().

### 3.1 Three Ownership Tiers
Every architectural decision falls into one of three tiers [docs/rules/ownership.md:14-22]():
1.  **Plan-only**: Decided upstream by the Strategist (e.g., contract, canvas format, page count, roster ids/order, `page_rhythm`, identity anchors, resources, per-page content). Execution never reopens or substitutes plan-only fields [docs/rules/ownership.md:17-19]().
2.  **Execution-only**: Decided solely by the Executor based on canvas objects (e.g., carrier mix, geometry, composition, coordinates, spacing, hierarchy treatment) [docs/rules/ownership.md:17-20]().
3.  **Reference (Grey Zone)**: Useful as a starting sketch (e.g., macro composition, focus, continuity, chart/table family/key) which the Executor can adjust or replace freely unless explicitly marked as `(binding)` [docs/rules/ownership.md:17-21]().

Sources: [docs/rules/ownership.md:1-22]()

### 3.2 Rule Owners Registry
The file `docs/rules/rule-owners.md` acts as a central index for rules shared across multiple runtime files [docs/rules/rule-owners.md:1-4](). Each shared rule has exactly one owner section where it is stated in full, while all other consumer files carry a single-line pointer rather than a paraphrase, preventing drift and maintaining token budget efficiency [docs/rules/rule-owners.md:3-4]().

Sources: [docs/rules/rule-owners.md:1-28]()

---

## 4. Implementation Diagrams

### Natural Language Space to Code Entity Space: CLI and Encoding Flow
This diagram maps natural language code style requirements to the concrete Python classes and functions in `scripts/`.

**Title: "CLI Initialization and UTF-8 Encoding Mapping"**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        REQ1["Requirement: UTF-8 Console Support"]
        REQ2["Requirement: Standard CLI Entry & Parsers"]
        REQ3["Requirement: Help Guards & Validation"]
    end

    subgraph "CodeEntitySpace"
        CONF["console_encoding.py: configure_utf8_stdio()"]
        PARSER["argparse.ArgumentParser: build_parser()"]
        MAIN["main(argv: Optional[list[str]]) -> int"]
        SYS_EXIT["raise SystemExit(main())"]
    end

    REQ1 --> CONF
    REQ2 --> PARSER
    REQ3 --> MAIN

    CONF -- "Forces UTF-8" --> MAIN
    PARSER -- "Parsed Arguments" --> MAIN
    MAIN -- "Exit Code" --> SYS_EXIT
```
**Sources**: [docs/rules/code-style.md:92-136]()

### Natural Language Space to Prompt Entity Space: Ownership and Layers
This diagram bridges prompt layering and decision ownership principles to the physical prompt asset files.

**Title: "Prompt Layering and Decision Ownership Mapping"**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        REQ1["Requirement: Three Ownership Tiers"]
        REQ2["Requirement: Prompt Content Layers"]
        REQ3["Requirement: Single Language Discipline"]
    end

    subgraph "PromptEntitySpace"
        OWNER["docs/rules/ownership.md & rule-owners.md"]
        STRAT["skills/ppt-master/references/strategist.md"]
        EXEC["skills/ppt-master/references/executor-base.md"]
        WORKFLOW["skills/ppt-master/workflows/generate-pptx.md"]
    end

    REQ1 --> OWNER
    REQ2 --> STRAT
    REQ3 --> EXEC

    OWNER -- "Plan Tier" --> STRAT
    OWNER -- "Execution Tier" --> EXEC
    STRAT -- "Procedures" --> WORKFLOW
```
**Sources**: [docs/rules/ownership.md:1-22](), [docs/rules/prompt-layers.md:1-29](), [docs/rules/language.md:1-7]()

---

# Page: PR and Issue Triage Process

# PR and Issue Triage Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/MAINTAINER_PLAYBOOK.md](.github/MAINTAINER_PLAYBOOK.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)

</details>



This page documents the formal governance procedures for managing contributions, reporting bugs, and requesting features within the PPT Master project. To maintain a high-velocity, low-maintenance codebase, the project enforces a strict triage protocol based on five sequential decision gates and a mandatory confirmation checklist for all Pull Requests (PRs).

Sources: `[.github/MAINTAINER_PLAYBOOK.md:1-7]()`, `[.github/PULL_REQUEST_TEMPLATE.md:1-3]()`

## Pull Request Requirements and Confirmations

Every Pull Request submitted to the repository must utilize the standardized PR template and satisfy three mandatory confirmation criteria. Failure to check any of these boxes results in the PR being closed immediately without technical review [.github/PULL_REQUEST_TEMPLATE.md:14-16]().

### PR Template Structure
The template (`[.github/PULL_REQUEST_TEMPLATE.md]`) is organized into three main sections:
1.  **What & why**: A concise description of the changes introduced, including reproduction steps for any bug fixes `[.github/PULL_REQUEST_TEMPLATE.md:4-7]()`.
2.  **Verification**: A summary of local testing performed by the author and the observed outputs `[.github/PULL_REQUEST_TEMPLATE.md:8-10]()`.
3.  **Confirmations**: A three-item validation checklist `[.github/PULL_REQUEST_TEMPLATE.md:12-20]()`.

### The Three-Item Confirmation Checklist
| Requirement | Description | Code Citation |
| :--- | :--- | :--- |
| **Guideline Adherence** | Contributor has read `CONTRIBUTING.md` in full. | `[.github/PULL_REQUEST_TEMPLATE.md:18]()` |
| **Human Review** | The contributor personally reviewed the full diff and verified all claims against the repository's actual code. Purely AI-generated PRs without human oversight are prohibited. | `[.github/PULL_REQUEST_TEMPLATE.md:19]()` |
| **Instruction Governance** | If the PR modifies high-sensitivity prompt or instruction files (`SKILL.md`, `references/*.md`, `workflows/*.md`), it must link to a pre-approved issue. | `[.github/PULL_REQUEST_TEMPLATE.md:20]()` |

Sources: `[.github/PULL_REQUEST_TEMPLATE.md:1-20]()`

## The Five Triage Gates

Maintainers process incoming pull requests through a strict sequence of five gates defined in `[.github/MAINTAINER_PLAYBOOK.md]`. The first gate a PR fails becomes the definitive rationale for closing it, eliminating the need to evaluate subsequent gates `[.github/MAINTAINER_PLAYBOOK.md:8-18]`.

### Gate A: Foundational Non-Negotiables
Non-negotiable factory settings that are never modified regardless of implementation quality `[.github/MAINTAINER_PLAYBOOK.md:24-27]()`:
*   **License**: Must remain MIT `[.github/MAINTAINER_PLAYBOOK.md:29]()`.
*   **Dependency Management**: Only `pip` and `requirements.txt` are supported; package managers like `uv` or `poetry` are disallowed to avoid maintenance sync overhead `[.github/MAINTAINER_PLAYBOOK.md:30]()`.
*   **Test Infrastructure**: No CI pipelines, test frameworks, or linting infrastructure; `tests/` and test scripts are governed by strict codebase rules `[.github/MAINTAINER_PLAYBOOK.md:31]()`.
*   **Content Density**: No fixed numeric quotas (`max_cards`, `max_bullets`, etc.); density is controlled entirely by narrative rhythm `[.github/MAINTAINER_PLAYBOOK.md:32]()`.
*   **Documentation Copies**: No translated copies of governance docs (e.g., `_CN` files) to prevent sync drift `[.github/MAINTAINER_PLAYBOOK.md:33]()`.
*   **AI Paradigm**: AI generates a deck from scratch; DrawingML component template-filling is out of scope `[.github/MAINTAINER_PLAYBOOK.md:34]()`.

### Gate B: Capability Boundary
Defines the limits of the AI-generates-PPT core loop `[.github/MAINTAINER_PLAYBOOK.md:36-39]()`:
*   **Post-Processing Scope**: Post-processing is reserved strictly for technical compatibility (fixing broken SVG/alpha/size attributes), not quality smoothing like kerning or loudness normalization `[.github/MAINTAINER_PLAYBOOK.md:41]()`.
*   **Model Agnosticism**: Weak AI models or providers must be swapped by the user; code is not adapted to accommodate model flaws `[.github/MAINTAINER_PLAYBOOK.md:42]()`.
*   **Dependency Weight**: Secondary features cannot add heavy dependencies (e.g., `ffmpeg`) to core defaults `[.github/MAINTAINER_PLAYBOOK.md:43]()`.
*   **Authoring vs Fidelity**: Link/structure preservation is supported; inventing new structural links on generation is deferred `[.github/MAINTAINER_PLAYBOOK.md:44]()`.
*   **Personal Preferences**: User-specific vertical preferences belong in local forks or personal `CLAUDE.md` files rather than the shared skill package `[.github/MAINTAINER_PLAYBOOK.md:45]()`.

### Gate C: Already-Solved / Redundant
Prevents duplicate code paths or documentation gaps `[.github/MAINTAINER_PLAYBOOK.md:47-50]()`:
*   Checks whether documentation simply needs clarification rather than code additions `[.github/MAINTAINER_PLAYCODE.md:51]()`.
*   Rejects redundant backend wrappers if an existing path (e.g., `IMAGE_BACKEND=openai`) handles the capability `[.github/MAINTAINER_PLAYBOOK.md:52]()`.
*   Ensures features already implemented on `main` via alternative mechanisms are not re-submitted `[.github/MAINTAINER_PLAYBOOK.md:53]()`.

### Gate D: Root Cause & Correct Layer
Ensures changes address the correct architectural layer `[.github/MAINTAINER_PLAYBOOK.md:56-61]()`:
*   Fixes must target root causes rather than papering over unconsumed attributes `[.github/MAINTAINER_PLAYBOOK.md:58]()`.
*   Validation logic must guard only what downstream components actually consume `[.github/MAINTAINER_PLAYBOOK.md:59]()`.
*   Pipeline abstraction layers (e.g., image strategy decisions occurring in Step 4 vs execution in Step 5) must be strictly respected `[.github/MAINTAINER_PLAYBOOK.md:60]()`.

### Gate E: Evidence & Process
Enforces contribution hygiene `[.github/MAINTAINER_PLAYBOOK.md:63-71]()`:
*   Factual claims in PR descriptions must be verified against actual repository code `[.github/MAINTAINER_PLAYBOOK.md:67]()`.
*   Purely AI-generated, unreviewed PRs are closed unmerged `[.github/MAINTAINER_PLAYBOOK.md:68]()`.
*   All three confirmation boxes in `[.github/PULL_REQUEST_TEMPLATE.md]()` must be checked `[.github/MAINTAINER_PLAYBOOK.md:69]()`.
*   Prompt or instruction modifications require a prior agreed issue `[.github/MAINTAINER_PLAYBOOK.md:71]()`.

Sources: `[.github/MAINTAINER_PLAYBOOK.md:8-72]()`

## Issue Templates and Configuration

The repository utilizes structured YAML templates under `.github/ISSUE_TEMPLATE/` to capture rigorous technical context.

### Bug Reports (`bug_report.yml`)
`[.github/ISSUE_TEMPLATE/bug_report.yml]` requires detailed diagnostics:
*   **Problem Area**: Categorizes failures across SVG generation, PPTX export (`svg_to_pptx.py`), post-processing (`finalize_svg.py`), source conversion, template creation, image generation, or installation `[.github/ISSUE_TEMPLATE/bug_report.yml:10-24]()`.
*   **AI Toolchain Metadata**: Captures the AI editor/tool (e.g., Claude Code, Cursor) `[.github/ISSUE_TEMPLATE/bug_report.yml:53-60]()`, underlying model (`[.github/ISSUE_TEMPLATE/bug_report.yml:61-68]()`), OS (`[.github/ISSUE_TEMPLATE/bug_report.yml:69-76]()`), and Python version `[.github/ISSUE_TEMPLATE/bug_report.yml:77-84]()`.

### Feature Requests (`feature_request.yml`)
`[.github/ISSUE_TEMPLATE/feature_request.yml]` focuses on use cases and architectural categorization:
*   Requires a description of the problem space and proposed solution `[.github/ISSUE_TEMPLATE/feature_request.yml:5-20]()`.
*   Classifies enhancements by functional area (templates, charts, export, source conversion, image generation, workflow) `[.github/ISSUE_TEMPLATE/feature_request.yml:21-35]()`.

### Repository Configuration (`config.yml`)
`[.github/ISSUE_TEMPLATE/config.yml]` manages core repository issue options by disabling blank issues (`blank_issues_enabled: false`) and providing direct navigation links to the FAQ and GitHub Discussions `[.github/ISSUE_TEMPLATE/config.yml:1-8]()`.

Sources: `[.github/ISSUE_TEMPLATE/bug_report.yml:1-92]`, `[.github/ISSUE_TEMPLATE/feature_request.yml:1-43]`, `[.github/ISSUE_TEMPLATE/config.yml:1-8]()`

## Triage Workflow and Mapping Diagrams

### Natural Language Space to Code Entity Space: Issue Triage Mapping
This diagram bridges natural language bug reports and feature requests to their corresponding YAML configuration files and codebase execution targets.

"IssueTriageMapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReport[""UserIssueOrFeatureRequest""]
        BugDescription[""SVGLayoutRenderingBug""]
        FeatureDescription[""NewChartTypeRequest""]
    end

    subgraph "Code Entity Space"
        BugTemplate[".github/ISSUE_TEMPLATE/bug_report.yml"]
        FeatureTemplate[".github/ISSUE_TEMPLATE/feature_request.yml"]
        ConfigYAML[".github/ISSUE_TEMPLATE/config.yml"]
        
        BugLabel["label:bug"]
        FeatureLabel["label:enhancement"]
        
        FinalizeScript["skills/ppt-master/scripts/finalize_svg.py"]
        ChartCatalog["templates/charts/charts_index.json"]
    end

    UserReport --> BugDescription
    UserReport --> FeatureDescription
    
    BugDescription --> BugTemplate
    FeatureDescription --> FeatureTemplate
    
    BugTemplate --> BugLabel
    FeatureTemplate --> FeatureLabel
    
    ConfigYAML -.->|"Directs Users"| UserReport
    BugLabel -.->|"Triggers Triage Area: SVG"| FinalizeScript
    FeatureLabel -.->|"Triggers Triage Area: Charts"| ChartCatalog
```
Sources: `[.github/ISSUE_TEMPLATE/bug_report.yml:1-24]`, `[.github/ISSUE_TEMPLATE/feature_request.yml:1-35]`, `[.github/ISSUE_TEMPLATE/config.yml:1-8]()`

### Natural Language Space to Code Entity Space: PR Gate Evaluation Flow
This diagram maps PR submissions and review claims against the maintainer playbook validation gates and governance code entities.

"PRGateEvaluationFlow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        PRSubmission[""PullRequestSubmission""]
        ContributorClaim[""HumanReviewedCodeDiff""]
    end

    subgraph "Code Entity Space"
        PRTemplate[".github/PULL_REQUEST_TEMPLATE.md"]
        PlaybookDoc[".github/MAINTAINER_PLAYBOOK.md"]
        
        GateFoundational["GateA:FoundationalNonNegotiables"]
        GateCapability["GateB:CapabilityBoundary"]
        GateRedundant["GateC:AlreadySolved"]
        GateLayer["GateD:RootCauseAndLayer"]
        GateProcess["GateE:EvidenceAndProcess"]
        
        CoreScript["skills/ppt-master/scripts/svg_to_pptx.py"]
    end

    PRSubmission --> PRTemplate
    ContributorClaim --> PRTemplate
    
    PRTemplate --> GateProcess
    PlaybookDoc --> GateFoundational
    PlaybookDoc --> GateCapability
    PlaybookDoc --> GateRedundant
    PlaybookDoc --> GateLayer
    
    GateFoundational --> GateCapability
    GateCapability --> GateRedundant
    GateRedundant --> GateLayer
    GateLayer --> GateProcess
    
    GateProcess -->|"Passed All Gates"| CoreScript
```
Sources: `[.github/MAINTAINER_PLAYBOOK.md:8-18]`, `[.github/PULL_REQUEST_TEMPLATE.md:12-20]()`

## AI-Assisted PR Review Policy

While AI coding assistants are widely used during development, the repository enforces strict boundaries regarding AI-generated contributions:
1.  **Mandatory Human Verification**: Purely AI-generated pull requests submitted without human code review and diff verification are closed on sight `[.github/MAINTAINER_PLAYBOOK.md:68]()`.
2.  **Confirmation Enforcement**: Contributors must explicitly check the confirmation box verifying that they have personally reviewed the code changes against the repository logic `[.github/PULL_REQUEST_TEMPLATE.md:19]()`.
3.  **Tool Attribution**: Bug reports require explicit identification of the AI tool and model utilized, assisting maintainers in identifying model-specific hallucinations or edge cases `[.github/ISSUE_TEMPLATE/bug_report.yml:53-68]()`.
4.  **Prompt Modification Controls**: Instruction files (`SKILL.md`, `references/*.md`, `workflows/*.md`) sit near strict token budgets and govern global agent behavior; modifying them requires a pre-approved GitHub issue to prevent conflicting agent directives `[.github/MAINTAINER_PLAYBOOK.md:71]`, `[.github/PULL_REQUEST_TEMPLATE.md:20]()`.

Sources: `[.github/MAINTAINER_PLAYBOOK.md:67-71]`, `[.github/PULL_REQUEST_TEMPLATE.md:18-20]`, `[.github/ISSUE_TEMPLATE/bug_report.yml:53-68]()`

---

# Page: Documentation Set and Roadmap

# Documentation Set and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/zh/README.md](docs/zh/README.md)
- [docs/zh/getting-started.md](docs/zh/getting-started.md)
- [docs/zh/project-positioning.md](docs/zh/project-positioning.md)
- [docs/zh/roadmap.md](docs/zh/roadmap.md)
- [docs/zh/technical-design.md](docs/zh/technical-design.md)
- [docs/zh/what-is-ppt.md](docs/zh/what-is-ppt.md)
- [docs/zh/why-ppt-master.md](docs/zh/why-ppt-master.md)

</details>



## Purpose and Scope

This document details the documentation architecture, file organization, bilingual parity expectations, and project roadmap for `ppt-master`. It maps out the complete user and technical documentation tree located under `docs/` (including English canonical sources and synchronized Chinese mirrors under `docs/zh/`), linking user-facing guides to their underlying script implementations, workflow runners, and architectural contracts [docs/README.md:1-46](), [docs/zh/README.md:1-46]().

---

## 1. Documentation Tree and Mirroring Structure

The user-facing and technical documentation set is partitioned into organized categories. The English documentation files serve as the canonical source of truth, while synchronized Chinese translations are maintained under the `docs/zh/` directory [docs/README.md:7](), [docs/zh/README.md:7](). 

The following diagram maps the documentation set tree structure and its synchronization mapping to codebase entities:

```mermaid
graph TD
    Root["docs/"] --> Eng["English Canonical Root"]
    Root --> Zh["Chinese Mirror Root docs/zh/"]
    
    Eng --> ReadmeEng["docs/README.md"]
    Eng --> GS[getting-started.md]
    Eng --> TD[technical-design.md]
    Eng --> Roadmap[roadmap.md]
    Eng --> Positioning[project-positioning.md]
    Eng --> Mapping[powerpoint-svg-mapping.md]
    
    Zh --> ReadmeZh["docs/zh/README.md"]
    Zh --> GSZh["getting-started.md"]
    Zh --> TDZh["technical-design.md"]
    Zh --> RoadmapZh["roadmap.md"]
    Zh --> PositioningZh["project-positioning.md"]
    Zh --> MappingZh["powerpoint-svg-mapping.md"]

    Roadmap --> CodeRoute["skills/ppt-master/workflows/routing.md"]
    TD --> CodeCompiler["skills/ppt-master/scripts/svg_to_pptx.py"]
    GS --> CodeManager["skills/ppt-master/scripts/project_manager.py"]

    style Root fill:#fff,stroke:#000,stroke-width:2px
    style Eng fill:#fff,stroke:#000,stroke-width:1px
    style Zh fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Documentation tree mapping English canonical sources and Chinese mirrors to core execution routes.*

Sources: [docs/README.md:1-46](), [docs/zh/README.md:1-46](), [docs/roadmap.md:1-15](), [docs/zh/getting-started.md:20-43]()

---

## 2. Core Documentation Categories and Technical References

The documentation is grouped into four distinct functional tiers: Getting Started, Capabilities in Depth, Architecture & Internals, and Project Direction [docs/README.md:9-41](), [docs/zh/README.md:9-41]().

### Getting Started & Installation Guides
* **`docs/getting-started.md` & `docs/zh/getting-started.md`**: Provides the first-deck quick-start guide, explaining the setup of skill installation directories, working directories, and active projects under `projects/` [docs/zh/getting-started.md:20-43]().
* **`docs/windows-installation.md`**: Details step-by-step installation instructions and platform-specific prerequisites for Windows environments [docs/README.md:14](), [docs/zh/README.md:14]().
* **`docs/faq.md`**: Collects troubleshooting steps, model selection advice, cost management rules, and custom template tips [docs/README.md:15](), [docs/zh/README.md:15]().

### Capabilities in Depth
* **`docs/audio-narration.md`**: Documents speaker note extraction, text-to-speech providers, voice cloning, timing offsets, and native PowerPoint audio embedding [docs/README.md:21](), [docs/zh/README.md:21]().
* **`docs/animations.md`**: Covers page transitions and per-element object animations (`entrance_*`, `emphasis_*`, `path_*`, `exit_*`) managed via OOXML packages [docs/README.md:22](), [docs/zh/README.md:22]().
* **`docs/templates-guide.md`**: Explains how to create, register, and apply brand, style, layout, and deck templates using `skills/ppt-master/templates/` [docs/README.md:23](), [docs/zh/README.md:23]().

### Architecture & Internals
* **`docs/technical-design.md` & `docs/zh/technical-design.md`**: Details the core design philosophy, establishing SVG as the canonical intermediate language and defining the division of labor across `project_manager.py`, `svg_quality_checker.py`, and `svg_to_pptx.py` [docs/README.md:29](), [docs/zh/technical-design.md:7-38]().
* **`docs/powerpoint-svg-mapping.md`**: Outlines feature-by-feature mappings between PowerPoint DrawingML constructs and pipeline SVG elements [docs/README.md:30](), [docs/zh/README.md:30]().
* **`docs/templates-architecture.md`**: Explains the inheritance hierarchies for Slide Master (`p:sldMaster`), Slide Layout (`p:sldLayout`), and placeholders within the template engine [docs/README.md:31](), [docs/zh/README.md:31]().

### Project Direction & Policy
* **`docs/project-positioning.md` & `docs/zh/project-positioning.md`**: Establishes the long-term product positioning, product promises, data privacy boundaries, and core capability models [docs/zh/project-positioning.md:13-81]().
* **`docs/roadmap.md` & `docs/zh/roadmap.md`**: Maps out delivered milestones, current priorities, signal-driven future directions, and explicitly deferred non-goals across four document layers [docs/roadmap.md:1-60](), [docs/zh/roadmap.md:1-60]().

Sources: [docs/README.md:9-41](), [docs/zh/README.md:9-41](), [docs/zh/getting-started.md:20-43](), [docs/zh/project-positioning.md:13-81](), [docs/zh/technical-design.md:7-38]()

---

## 3. Bilingual Parity Policy and Synchronization Governance

Maintenance of the documentation set follows strict bilingual synchronization rules to prevent drift between English and Chinese editions:
1. **Canonical Source Rule**: English files (`docs/*.md`) serve as the primary normative source for technical designs, architectural specs, and user guides [docs/README.md:7](), [docs/zh/README.md:7]().
2. **Atomic Translation Updates**: Any modification to positioning, architectural guarantees, technical limits, or user-facing workflows must be accompanied by synchronized updates to the corresponding Chinese mirror under `docs/zh/` within the exact same pull request [docs/zh/project-positioning.md:9]().
3. **Precedence in Ambiguity**: In the event of linguistic ambiguity between mirrors, the English canonical source takes precedence [docs/zh/project-positioning.md:9]().
4. **AI Instruction Isolation**: User-facing documentation resides exclusively in `docs/`, whereas operational instructions and workflow references consumed directly by AI agents reside under `skills/ppt-master/` [docs/README.md:7](), [docs/zh/README.md:7]().

The following diagram illustrates the interaction between documentation files, script toolchains, and execution routes:

```mermaid
graph TD
    DocSource["docs/*.md (English Canonical)"] --> DocSync["docs/zh/*.md (Synchronized Mirror)"]
    DocSource --> PolicyGate["project-positioning.md / roadmap.md"]
    
    SubEngine["skills/ppt-master/scripts/"] --> Script1["project_manager.py"]
    SubEngine --> Script2["svg_quality_checker.py"]
    SubEngine --> Script3["svg_to_pptx.py"]
    
    PolicyGate --> WorkflowRouting["skills/ppt-master/workflows/routing.md"]
    WorkflowRouting --> Script1
    WorkflowRouting --> Script2
    WorkflowRouting --> Script3

    style DocSource fill:#fff,stroke:#000,stroke-width:1px
    style DocSync fill:#fff,stroke:#000,stroke-width:1px
    style SubEngine fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 2: Execution and governance coupling between documentation policies and Python script execution mechanisms.*

Sources: [docs/README.md:7](), [docs/zh/README.md:7](), [docs/zh/project-positioning.md:9](), [docs/zh/technical-design.md:13-38]()

---

## 4. Roadmap Alignment and Coverage Map Architecture

The project roadmap (`docs/roadmap.md`) structures system evolution along a "native depth" axis, evaluated across four functional layers [docs/roadmap.md:13-21](), [docs/zh/roadmap.md:11-21]():

* **Layer 1: Visible Objects** — Systematizes text hierarchies, vector primitives, compound shapes, icons, images, data charts, tables, relationship diagrams, OMML formulas, and slide narration/audio tracks while explicitly bounding or excluding unsupported elements like native WordArt or arbitrary videos [docs/roadmap.md:34-54](), [docs/zh/roadmap.md:34-54]().
* **Layer 2: Composition System** — Governs page backgrounds, z-order layer separation, illustration composition plates, layout alignment grids, color semantic roles (`design_spec.md`), and typography ramps [docs/roadmap.md:57-70](), [docs/zh/roadmap.md:57-70]().
* **Layer 3: Behavior System** — Manages page transitions, per-object animations (`animations.json`), slide auto-timing, audio/video playback, and hyperlink/navigation actions [docs/roadmap.md:72-81](), [docs/zh/roadmap.md:72-81]().
* **Layer 4: Document Structure** — Enforces canvas format specs, theme derivations (`clrScheme`), Slide Master (`p:sldMaster`), Slide Layout (`p:sldLayout`), placeholder contracts, speaker notes (`notes/total.md`), and narration subtitles [docs/roadmap.md:83-100](), [docs/zh/roadmap.md:83-100]().

Progress tracking relies on priority-driven development rather than fixed timelines, aligning implementation features directly with the architectural rules maintained in `skills/ppt-master/workflows/routing.md` and verified by `skills/ppt-master/scripts/svg_quality_checker.py` [docs/roadmap.md:7](), [docs/zh/project-positioning.md:11](), [docs/zh/technical-design.md:27-36]().

Sources: [docs/roadmap.md:1-60](), [docs/zh/roadmap.md:1-100](), [docs/zh/project-positioning.md:11](), [docs/zh/technical-design.md:27-36]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/technical-design.md](docs/technical-design.md)
- [docs/templates-architecture.md](docs/templates-architecture.md)
- [skills/ppt-master/SKILL.md](skills/ppt-master/SKILL.md)

</details>



This glossary defines the technical terms, architectural concepts, and domain-specific jargon used within the PPT Master codebase. It is intended to assist onboarding engineers in navigating the multi-role AI collaboration pipeline, the SVG-to-DrawingML conversion engine, and project execution lifecycle.

Sources: [skills/ppt-master/SKILL.md:1-51](), [docs/technical-design.md:1-43]()

---

## Core Concepts & Architecture

### DrawingML
The underlying XML-based vector graphics and document structure language used by Microsoft PowerPoint. PPT Master's core technical differentiator is converting project-canonical SVG elements directly into native DrawingML shapes (`<a:custGeom>`, `<a:prstGeom>`, `<a:xfrm>`), making slides fully native and editable without third-party bitmap rendering [docs/technical-design.md:13-16]().

Sources: [docs/technical-design.md:13-25]()

### `design_spec.md`
The authoritative project configuration document produced by the Strategist role (or initialized during project setup). It defines canvas dimensions, color role allocations, typography ramps, and visual design parameters for the deck [docs/templates-architecture.md:29-54]().

Sources: [docs/templates-architecture.md:29-54]()

### Spec Lock (`spec_lock.md`)
A mandatory immutable confirmation artifact that locks down the design specifications (`design_spec.md`) and communication contract. Once locked, all downstream Executor roles must strictly adhere to its parameters to prevent visual drift [docs/technical-design.md:30-38]().

Sources: [docs/technical-design.md:30-38]()

### Page Rhythm
A structural design concept used by Executor roles to vary the visual density and cognitive pacing of slides across a deck. It encompasses categories such as `anchor` (high-impact, low-text visual slides like covers or conclusions), dense information modules, and breathing/transition slides [skills/ppt-master/SKILL.md:89-94]().

Sources: [skills/ppt-master/SKILL.md:89-94]()

### Template Kinds
The presentation system organizes reusable design rules into four distinct template kinds, each stored in `templates/<kind>/<id>/`:
*   **Brand**: Identity segment only (color palette, typography, logo, voice, icon style) [docs/templates-architecture.md:17-17]().
*   **Style**: Portable communication method, visual defaults, and prompt guidelines [docs/templates-architecture.md:18-18]().
*   **Layout**: Brand-neutral structure segment (canvas, page layouts, semantic slots, SVG roster) [docs/templates-architecture.md:19-19]().
*   **Deck**: Integrated family containing descriptive application context, identity, and structure [docs/templates-architecture.md:20-20]().

Sources: [docs/templates-architecture.md:13-21]()

### Canonical Authoring
The single recommended expression generated by prompts, templates, and examples. It uses project-canonical SVG syntax (such as unitless px values for typography) which compiles cleanly through registered DrawingML mappings without throwing alias warnings [docs/technical-design.md:17-26]().

Sources: [docs/technical-design.md:17-26]()

### Confirm UI
An interactive web-based confirmation server contract (`confirm_ui/server.py`) that presents the Strategist's communication contract, template choices, and design specs for human review and approval before execution proceeds [AGENTS.md:25-27]().

Sources: [AGENTS.md:25-27]()

---

## Technical Terms & Workflows

### Edit Native PPTX
A dedicated top-level route (`workflows/edit-native-pptx.md`) that imports an existing raw presentation into a source-preserving roundtrip workspace. It preserves unchanged slides byte-for-byte and reconstructs only targeted pages or overlays notes, timings, and transitions [AGENTS.md:26-32]().

Sources: [AGENTS.md:26-32]()

### Roundtrip Workspace
A temporary directory structure created by `pptx_to_svg.py --roundtrip` during native deck editing. It extracts slide contents into editable SVG representations while maintaining layout mapping maps for lossless re-compilation [AGENTS.md:26-26]().

Sources: [AGENTS.md:26-26]()

### Quick Generate
A streamlined, self-contained generation profile (`quick-generate.md`) that bypasses separate Strategist planning, interactive confirmation steps, and spec locks. It directly invokes execution and export for rapid prototyping [AGENTS.md:28-28]().

Sources: [AGENTS.md:28-28]()

### Beautify
A strict 1:1 Generate profile (`beautify-pptx.md`) that re-layouts an existing deck's contents through the SVG pipeline while maintaining its source content and applying a fresh visual design identity [AGENTS.md:30-30]().

Sources: [AGENTS.md:30-30]()

### Image-to-PPTX
A specialized Quick-only profile (`image-to-pptx.md`) that normalizes raster page frames into structured slide rosters, natively restores ordinary text, reconstructs vector graphics under strict identity locks, and compiles scene layers into editable slides [AGENTS.md:31-31]().

Sources: [AGENTS.md:31-31]()

### Visualization Recall
The mechanism by which generation roles query and select structured chart and table expression vocabularies from `visualization_recall.py` and `chart_recall.py` to render data graphics accurately [docs/technical-design.md:58-61]().

Sources: [docs/technical-design.md:58-61]()

### Motion Plan
A renderer-neutral execution blueprint produced by `video_motion_plan.py` that translates slide choreography, narration timing, and animation cues into video production assets [AGENTS.md:29-29]().

Sources: [AGENTS.md:29-29]()

### `conversion_profile.json`
A sidecar metadata file generated during source document conversion (`source_to_md.py`) that captures the source type, structural breakdown, and conversion parameters of input documents [docs/technical-design.md:68-68]().

Sources: [docs/technical-design.md:68-68]()

### Stages
Modular supporting workflows (found under `workflows/stages/`) such as `topic-research`, `visual-review`, `generate-audio`, and `verify-charts` that can be conditionally invoked during project execution [AGENTS.md:33-33]().

Sources: [AGENTS.md:33-33]()

### Profiles
Execution variants (such as `quick-generate`, `beautify-pptx`, and `image-to-pptx`) that modify how a top-level route behaves under specific user instructions or constraints [AGENTS.md:30-31]().

Sources: [AGENTS.md:30-31]()

### Icons Inventory
The extensive template icon collections stored under `templates/icons/` (including chunk-filled, tabler-filled, phosphor-duotone, and simple-icons) linked via `data-icon` attributes and synchronized using `icon_sync.py` [AGENTS.md:40-40]().

Sources: [AGENTS.md:40-40]()

### `exports/`
The designated output directory within project workspaces where final generated artifacts—such as finalized `.pptx` presentations, review previews, and compiled multi-master packages—are saved [docs/templates-architecture.md:84-98]().

Sources: [docs/templates-architecture.md:84-98]()

---

## Tooling & System Data Flow

The following diagrams bridge the natural language requirements space to concrete Python scripts and filesystem entities.

### Natural Language to Code Entity Space Mapping

Title: "Natural Language to Code Entity Space Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A["UserPromptOrSourceDoc"]
        B["DesignStyleRequirements"]
        C["SlideContentAndNotes"]
        D["ImageGenerationRequest"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        G["project_manager.py"]
        H["source_to_md.py"]
        I["StrategistRole"]
        J["image_gen.py"]
        L["ExecutorRole"]
        M["svg_quality_checker.py"]
        N["finalize_svg.py"]
        P["svg_to_pptx.py"]
    end

    subgraph "FileSystem" ["File System projects/"]
        Q["sources_dir"]
        R["design_spec.md"]
        S["spec_lock.md"]
        T["images_dir"]
        U["svg_output_dir"]
        V["svg_final_dir"]
        X["exports_pptx"]
    end

    A --> G
    A --> H
    H --> Q
    B --> I
    I --> R
    I --> S
    D --> J
    J --> T
    C --> L
    L --> U
    U --> M
    M --> N
    N --> V
    V --> P
    P --> X
```
Sources: [docs/technical-design.md:73-82](), [docs/templates-architecture.md:84-99]()

### Technical Pipeline Execution Flow

Title: "End-to-End Pipeline Data Flow"
```mermaid
sequenceDiagram
    participant U as "User"
    participant PM as "project_manager.py"
    participant S as "Strategist"
    participant IG as "image_gen.py"
    participant E as "Executor"
    participant FS as "finalize_svg.py"
    participant ST as "svg_to_pptx.py"

    U->>PM: "init project"
    PM->>U: "Project structure created"
    U->>S: "Input Markdown + Requirements"
    S->>S: "Generate design_spec.md"
    S->>U: "Request Confirmation (Stage 1 & 2)"
    U->>IG: "Generate/Search Assets"
    IG->>U: "Save to images/"
    U->>E: "Generate SVGs"
    E->>U: "Save to svg_output/"
    U->>FS: "Process SVGs (icons, crops)"
    FS->>U: "Save to svg_final/"
    U->>ST: "Convert to PPTX"
    ST->>U: "Final deck in exports/"
```
Sources: [docs/technical-design.md:73-95](), [docs/templates-architecture.md:84-100]()

---

## Key Script References

*   **Project Lifecycle**: `project_manager.py` manages project initialization, source importing, and validation [docs/technical-design.md:78-80]().
*   **Image Generation**: `image_gen.py` handles multi-provider AI image dispatch across backends [AGENTS.md:45-45]().
*   **SVG Quality Assurance**: `svg_quality_checker.py` scans SVGs for banned features and structural compliance [docs/technical-design.md:34-34]().
*   **SVG Finalization**: `finalize_svg.py` executes the 6-step transformation pipeline preparing vectors for DrawingML translation [docs/technical-design.md:35-35]().
*   **PPTX Export**: `svg_to_pptx.py` compiles finalized SVGs into native, editable PowerPoint presentations [docs/technical-design.md:35-35]().

Sources: [docs/technical-design.md:34-40](), [AGENTS.md:45-45]()