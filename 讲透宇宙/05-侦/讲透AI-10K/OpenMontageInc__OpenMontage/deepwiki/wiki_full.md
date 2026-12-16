# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.python-version](.python-version)
- [AGENT_GUIDE.md](AGENT_GUIDE.md)
- [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)
- [README.md](README.md)
- [README_es.md](README_es.md)
- [README_pt-BR.md](README_pt-BR.md)
- [README_zh-CN.md](README_zh-CN.md)
- [assets/monty-dark.svg](assets/monty-dark.svg)
- [assets/monty-light.svg](assets/monty-light.svg)
- [assets/showcase.jpg](assets/showcase.jpg)
- [assets/social_preview.png](assets/social_preview.png)
- [assets/social_preview.source.html](assets/social_preview.source.html)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [skills/INDEX.md](skills/INDEX.md)
- [skills/creative/commercial-product-video.md](skills/creative/commercial-product-video.md)

</details>



OpenMontage is an open-source, agent-orchestrated video production platform designed to turn AI coding assistants into full-scale video production studios (`[README.md:12-14]`, `[PROJECT_CONTEXT.md:5-7]`). The primary architectural innovation is that the AI coding assistant (such as Claude Code, Cursor, or Copilot) acts as the active orchestrator, while Python provides deterministic execution tools, state persistence, and budget governance (`[docs/ARCHITECTURE.md:5-8]`, `[PROJECT_CONTEXT.md:9-12]`).

```mermaid
graph TD
    A["UserPrompt: 'Make a 60s explainer video'"] --> B["AgentReads: pipeline_defs/animated-explainer.yaml"]
    B --> C["StageDirector: skills/pipelines/animated-explainer/script-director.md"]
    C --> D["ToolRegistry: tools/tool_registry.py"]
    D --> E["BaseTool: tools/base_tool.py Subclasses"]
    E --> F["StatePersistence: lib/checkpoint.py"]
    F --> G["FinalRender: Render Outputs"]

    subgraph "Natural Language Space"
    A
    end

    subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    G
    end
```
**Figure 1:** Orchestration flow mapping natural language input to concrete pipeline manifests, stage director instructions, and Python tool execution entries.

Sources: `[docs/ARCHITECTURE.md:11-27]`, `[PROJECT_CONTEXT.md:13-17]`

---

## 1. Core Philosophy: Instruction-Driven Production

In OpenMontage, there is no monolithic Python control-loop orchestrator (`[docs/ARCHITECTURE.md:88-98]`, `[PROJECT_CONTEXT.md:19-20]`). Instead, the execution control plane is driven entirely by instructions (YAML manifests and Markdown stage-director skills) interpreted directly by the LLM agent (`[docs/ARCHITECTURE.md:92-98]`, `[PROJECT_CONTEXT.md:9-11]`). 

Python is strictly scoped to three responsibilities:
1. **Tools:** Providing concrete capabilities via `BaseTool` subclasses (`[tools/base_tool.py]`, `[docs/ARCHITECTURE.md:114-133]`).
2. **Persistence:** Managing run state, checkpoints, and schema-validated artifacts (`[lib/checkpoint.py]`, `[lib/config_model.py]`).
3. **Governance:** Managing budget estimation, cost tracking, and quality gates (`[tools/cost_tracker.py]`, `[docs/ARCHITECTURE.md:128-129]`).

Sources: `[docs/ARCHITECTURE.md:88-108]`, `[PROJECT_CONTEXT.md:9-20]`, `[tools/base_tool.py:1-50]`

---

## 2. Three-Layer Knowledge Architecture

OpenMontage separates tool capability, project convention, and technical API knowledge across a three-layer hierarchy (`[skills/INDEX.md:7-25]`, `[PROJECT_CONTEXT.md:33-41]`).

```mermaid
graph TD
    L1["Layer 1: tools/tool_registry.py"] -->|"Declares capabilities via agent_skills[]"| L3["Layer 3: .agents/skills/"]
    L2["Layer 2: skills/"] -->|"Provides OpenMontage conventions"| L1
    
    subgraph "Natural Language Space"
    N["Agent Reasoning & Skill Execution"]
    end

    subgraph "Code Entity Space"
    L1
    L2
    L3
    end
```
**Figure 2:** Three-layer knowledge architecture mapping runtime capabilities to agent instructions and external technology specs.

Sources: `[skills/INDEX.md:7-25]`, `[PROJECT_CONTEXT.md:33-41]`

- **Layer 1 (`tools/tool_registry.py`):** Authoritative registry defining available tools, runtime tiers, support status, and cost models (`[skills/INDEX.md:10-15]`, `[docs/ARCHITECTURE.md:135-136]`).
- **Layer 2 (`skills/`):** Project-specific instructions covering pipeline stages, review protocols, and composition conventions (`[skills/INDEX.md:16-20]`, `[docs/ARCHITECTURE.md:69-74]`).
- **Layer 3 (`.agents/skills/`):** Generic, technology-specific API rules and prompting packs (e.g., Remotion, HyperFrames, GSAP) referenced by individual tools (`[skills/INDEX.md:21-25]`, `[docs/ARCHITECTURE.md:75]`).

Sources: `[skills/INDEX.md:7-25]`, `[PROJECT_CONTEXT.md:33-41]`

---

## 3. High-Level Repository Layout

The repository is organized into distinct packages separating orchestration metadata, Python runtime utilities, tool implementations, and rendering frontends (`[docs/ARCHITECTURE.md:31-84]`):

- `lib/`: Core Python runtime infrastructure, configuration parsing, checkpoints, and corpus utilities (`[docs/ARCHITECTURE.md:35-44]`).
- `tools/`: Auto-discovered capability modules inheriting from `BaseTool` (`[docs/ARCHITECTURE.md:45-60]`).
- `pipeline_defs/`: Declarative YAML pipeline definitions (`[docs/ARCHITECTURE.md:61]`).
- `schemas/`: JSON schemas for artifacts, checkpoints, styles, and tools (`[docs/ARCHITECTURE.md:62-68]`).
- `skills/`: Layer 2 OpenMontage agent instruction guides (`[docs/ARCHITECTURE.md:69-74]`).
- `remotion-composer/`: Node.js/React rendering runtime (`[docs/ARCHITECTURE.md:77]`).
- `backlot/`: FastAPI living-storyboard monitoring server (`[docs/ARCHITECTURE.md:78]`).

Sources: `[docs/ARCHITECTURE.md:31-84]`, `[PROJECT_CONTEXT.md:59-88]`

---

## 4. Child Pages & Further Reading

For deep technical details on specific subsystems, consult the child pages:
- **Getting Started & Configuration:** For environment setup, installation scripts, `.env` keys, and Makefile targets, see [Getting Started & Configuration](#1.1).
- **Repository Layout & Agent Instruction Files:** For a detailed inventory of `tools/`, `lib/`, `skills/`, `.agents/skills/`, and vendor instruction parity, see [Repository Layout & Agent Instruction Files](#1.2).

Sources: `[README.md:20-29]`, `[docs/ARCHITECTURE.md:31-84]`

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.python-version](.python-version)
- [AGENT_GUIDE.md](AGENT_GUIDE.md)
- [Makefile](Makefile)
- [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)
- [README.md](README.md)
- [assets/showcase.jpg](assets/showcase.jpg)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [remotion-composer/public/demo-props/code-to-screen.json](remotion-composer/public/demo-props/code-to-screen.json)
- [remotion-composer/public/demo-props/focusflow-pitch.json](remotion-composer/public/demo-props/focusflow-pitch.json)
- [remotion-composer/public/demo-props/world-in-numbers.json](remotion-composer/public/demo-props/world-in-numbers.json)
- [render-demo.sh](render-demo.sh)
- [render_demo.py](render_demo.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [skills/INDEX.md](skills/INDEX.md)
- [skills/creative/commercial-product-video.md](skills/creative/commercial-product-video.md)
- [tests/tools/test_caption_burn_cache_identity.py](tests/tools/test_caption_burn_cache_identity.py)
- [tests/tools/test_makefile_run_python_quoting.py](tests/tools/test_makefile_run_python_quoting.py)
- [tests/tools/test_remotion_caption_burn.py](tests/tools/test_remotion_caption_burn.py)
- [tests/tools/test_sora_video.py](tests/tools/test_sora_video.py)
- [tools/video/remotion_caption_burn.py](tools/video/remotion_caption_burn.py)
- [tools/video/sora_video.py](tools/video/sora_video.py)

</details>



## Purpose & Scope

This page covers the technical setup and configuration required to initialize an OpenMontage development or execution environment. It details version locking mechanisms (`.python-version`), dependency specifications (`setup.py`, `requirements.txt`), Makefile automation workflows, environment variable management (`.env.example`), zero-key render verification (`render_demo.py`), and the agent onboarding meta-skill protocol (`AGENT_GUIDE.md`).

---

## 1. Version Pinning & Environment Prerequisites

OpenMontage enforces strict runtime compatibility requirements to ensure deterministic tool execution, package resolution, and media rendering across local Python and Node runtimes.

* **Python Runtime:** Requires Python `3.10+` as specified in `setup.py` `[setup.py:8-8]()`. Interpreter selection and validation are handled dynamically via Makefile shell routines `[Makefile:1-7]()`.
* **Trust Roots:** Network-bound verification relies on pinned certificate roots (`certifi>=2026.10.19`) to accommodate modern intermediate certificate updates `[requirements.txt:9-9]`.
* **Composition Runtimes:** Remotion and HyperFrames compositions require a localized Node.js runtime and package manager environment configured inside `remotion-composer/` `[Makefile:67-67]()`.

```
Sources: [setup.py:1-20](), [requirements.txt:1-20](), [Makefile:1-7]()
```

---

## 2. Installation & Makefile Automation

The project root `Makefile` exposes automated targets for virtual environment generation, tool bootstrapping, dependency synchronization, offline TTS installation, and diagnostic preflights.

### Natural Language to Code Entity Mapping: Setup Flow

```mermaid
graph TD
    UserCmd[""User Runs setup / bootstrap""] --> TargetBootstrap[""Makefile: bootstrap target [Makefile:59-60]""]
    TargetBootstrap --> FuncEnsureVenv[""Makefile: ensure-venv [Makefile:16-41]""]
    FuncEnsureVenv --> CheckPython[""Base Python & venv/uv Detection [Makefile:21-41]""]
    CheckPython --> TargetSetup[""Makefile: setup target [Makefile:62-85]""]
    TargetSetup --> PipInstall[""pip install -r requirements.txt [Makefile:64-64]""]
    TargetSetup --> NodeInstall[""cd remotion-composer && npm install [Makefile:67-67]""]
    TargetSetup --> LocalPiper[""pip install piper-tts (Offline TTS) [Makefile:70-70]""]
    TargetSetup --> EnvCopy[""Copy .env.example to .env [Makefile:78-78]""]
```

### Key Makefile Targets

| Target | Command / Execution Flow | Description |
| :--- | :--- | :--- |
| `make setup` | `bootstrap`, `requirements.txt`, `npm install`, `piper-tts`, `.env` | Complete end-to-end environment initialization `[Makefile:62-85]()`. |
| `ensure-venv` | Shell script detection `[Makefile:16-41]()` | Verifies active virtualenv or provisions a new one via `uv` or `python -m venv`. |
| `make test` | `pytest tests/ -v` `[Makefile:100-101]()` | Runs full test suite across contracts and tools. |
| `make preflight` | `registry.provider_menu()` `[Makefile:108-110]()` | Discovers and prints available provider capabilities via `tools/tool_registry.py`. |
| `make demo` | `render_demo.py` `[Makefile:121-125]()` | Renders zero-key Remotion validation clips without requiring cloud API keys. |

```
Sources: [Makefile:1-126](), [setup.py:1-20]()
```

---

## 3. Configuration & Provider Keys

Environment variables govern provider authentication, fallback routing, and local compute toggles. OpenMontage uses `.env.example` as the master template for user-supplied secrets and API endpoints `[.env.example:1-164]()`.

### Natural Language to Code Entity Mapping: Provider Routing

```mermaid
graph TD
    NLConcept[""User Wants AI Video / TTS / Images""] --> EnvFile[""Environment Variables [.env.example:1-164]""]
    EnvFile --> KeyFal[""FAL_KEY / FAL_AI_API_KEY [.env.example:7-9]""]
    EnvFile --> KeyGoogle[""GOOGLE_API_KEY [.env.example:44-44]""]
    EnvFile --> KeyOpenAI[""OPENAI_API_KEY [.env.example:59-59]""]
    
    KeyFal --> AdapterFal[""tools/video/ / tools/graphics/ Adapters""]
    KeyGoogle --> AdapterGoogle[""Google TTS, Imagen, Gemini Omni Adapters""]
    KeyOpenAI --> AdapterOpenAI[""OpenAI TTS & GPT Image 2/2.5""]
    
    AdapterFal --> ToolRegistry[""tools/tool_registry.py Auto-Discovery""]
    AdapterGoogle --> ToolRegistry
    AdapterOpenAI --> ToolRegistry
```

### Environment Variable Tiers

1. **Free / Local Tiers:** `PEXELS_API_KEY`, `PIXABAY_API_KEY`, and `UNSPLASH_ACCESS_KEY` unlock stock asset retrieval without incurring costs `[.env.example:120-125]()`. Local text-to-speech runs via `piper-tts` without environment keys `[.env.example:68-68]`.
2. **Multi-Model Gateways:** `FAL_KEY` grants access to FLUX, Recraft, Kling, Veo, and MiniMax video adapters `[.env.example:4-9]()`.
3. **Primary Cloud APIs:** `GOOGLE_API_KEY` unlocks Google Cloud TTS, Imagen generation, and Gemini Omni video routes `[.env.example:40-44]()`. `OPENAI_API_KEY` enables OpenAI speech synthesis and GPT Image generation `[.env.example:58-59]()`.

```
Sources: [.env.example:1-164](), [docs/PROVIDERS.md:68-117]()
```

---

## 4. Zero-Key Render Demos & Verification

To verify that the composition pipeline functions correctly prior to configuring paid cloud providers, OpenMontage supports zero-key rendering scripts `[Makefile:121-125]()`.

* **Execution:** Running `make demo` invokes `render_demo.py`, which targets bundled Remotion components (`remotion-composer/public/demo-props/`) to produce sample visualizations, animated charts, and text cards without external API dependencies.
* **Diagnostics:** HyperFrames and Remotion runtimes can be probed explicitly via diagnostic targets such as `make hyperframes-doctor` `[Makefile:111-113]()`, which validates Node.js, FFmpeg, and `npx` package caches.

```
Sources: [Makefile:111-125](), [tools/video/remotion_caption_burn.py:1-29]()
```

---

## 5. Agent Onboarding & Meta-Skills

When an orchestrating agent interacts with a new user or encounters an exploratory request ("help me create something"), execution flow is governed by onboarding instructions defined in meta-skills `[AGENT_GUIDE.md:7-13]()`.

* **Onboarding Protocol:** Agents read `skills/meta/onboarding.md` to run discovery, classify user environment setups, present available capabilities, and suggest tailored starter prompts `[AGENT_GUIDE.md:7-13]()`.
* **Rule Zero:** All production requests must traverse the declarative pipeline manifests located in `pipeline_defs/`, reading stage director skills before executing underlying Python `BaseTool` subclasses `[AGENT_GUIDE.md:49-80]`.

```
Sources: [AGENT_GUIDE.md:1-80](), [skills/INDEX.md:1-32]()
```

---

# Page: Repository Layout & Agent Instruction Files

# Repository Layout & Agent Instruction Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/gsap-core/SKILL.md](.agents/skills/gsap-core/SKILL.md)
- [.agents/skills/gsap-frameworks/SKILL.md](.agents/skills/gsap-frameworks/SKILL.md)
- [.agents/skills/gsap-performance/SKILL.md](.agents/skills/gsap-performance/SKILL.md)
- [.agents/skills/gsap-plugins/SKILL.md](.agents/skills/gsap-plugins/SKILL.md)
- [.agents/skills/gsap-react/SKILL.md](.agents/skills/gsap-react/SKILL.md)
- [.agents/skills/gsap-scrolltrigger/SKILL.md](.agents/skills/gsap-scrolltrigger/SKILL.md)
- [.agents/skills/gsap-timeline/SKILL.md](.agents/skills/gsap-timeline/SKILL.md)
- [.agents/skills/gsap-utils/SKILL.md](.agents/skills/gsap-utils/SKILL.md)
- [.agents/skills/gsap/README.md](.agents/skills/gsap/README.md)
- [.claude/commands/animated-drawing.md](.claude/commands/animated-drawing.md)
- [.claude/commands/ink-art.md](.claude/commands/ink-art.md)
- [.codex/prompts/README.md](.codex/prompts/README.md)
- [.codex/prompts/animated-drawing.md](.codex/prompts/animated-drawing.md)
- [.codex/prompts/ink-art.md](.codex/prompts/ink-art.md)
- [.cursor/commands/animated-drawing.md](.cursor/commands/animated-drawing.md)
- [.cursor/commands/ink-art.md](.cursor/commands/ink-art.md)
- [.env.example](.env.example)
- [.github/prompts/animated-drawing.prompt.md](.github/prompts/animated-drawing.prompt.md)
- [.github/prompts/ink-art.prompt.md](.github/prompts/ink-art.prompt.md)
- [.python-version](.python-version)
- [AGENT_GUIDE.md](AGENT_GUIDE.md)
- [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)
- [README.md](README.md)
- [assets/showcase.jpg](assets/showcase.jpg)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [skills/INDEX.md](skills/INDEX.md)
- [skills/creative/animated-drawing.md](skills/creative/animated-drawing.md)
- [skills/creative/commercial-product-video.md](skills/creative/commercial-product-video.md)
- [skills/pipelines/character-animation/character-design-director.md](skills/pipelines/character-animation/character-design-director.md)

</details>



## Purpose and Scope

This page maps the repository structure of OpenMontage and explains how agent instruction packs, core Python runtimes, rendering subsystems, and vendor-specific configuration directories coordinate. OpenMontage is organized into clear separation boundaries: Python handles deterministic persistence, environment setup, and tool execution (`lib/`, `tools/`), while Markdown files and YAML manifests provide the instruction space (`skills/`, `.agents/skills/`, `pipeline_defs/`, `schemas/`). 

Sources: `docs/ARCHITECTURE.md:31-84` [], `PROJECT_CONTEXT.md:1-32` []

---

## Core Directory Map

The OpenMontage codebase separates core runtime infrastructure, executable tools, pipeline definitions, and schemas into distinct root directories.

| Directory | Primary Responsibility | Key Files / Subdirectories |
| :--- | :--- | :--- |
| `lib/` | Core Python runtime infrastructure, configuration, state persistence, and retrieval helpers. | `lib/checkpoint.py`, `lib/pipeline_loader.py`, `lib/config_model.py`, `lib/scoring.py` [docs/ARCHITECTURE.md:35-42]() |
| `tools/` | 181 auto-discovered Python tool modules implementing the `BaseTool` contract. | `tools/base_tool.py`, `tools/tool_registry.py`, `tools/cost_tracker.py`, `tools/video/`, `tools/audio/` [docs/ARCHITECTURE.md:45-60]() |
| `pipeline_defs/` | Declarative YAML manifests defining the multi-stage production graphs. | `pipeline_defs/*.yaml` (e.g., `animated-explainer.yaml`, `cinematic.yaml`) [docs/ARCHITECTURE.md:61-61]() |
| `schemas/` | JSON Schema definitions validating pipeline manifests, checkpoints, styles, and artifacts. | `schemas/artifacts/`, `schemas/checkpoints/`, `schemas/pipelines/` [docs/ARCHITECTURE.md:62-68]() |
| `styles/` | Visual style playbooks in YAML and their loading/validation engine. | `styles/*.yaml`, `styles/playbook_loader.py` [docs/ARCHITECTURE.md:76-76]() |

Sources: `docs/ARCHITECTURE.md:31-84` [], `PROJECT_CONTEXT.md:59-88` []

### Diagram: Natural Language Space to Code Entity Space (Runtime & Tooling)

The following diagram bridges user intent (Natural Language Space) directly to concrete Python modules and classes (Code Entity Space) across `lib/` and `tools/`.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["User Video Production Request"] --> B["Agent Pipeline Selection"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        B --> C["lib/pipeline_loader.py"]
        C --> D["tools/tool_registry.py"]
        D --> E["tools/base_tool.py"]
        E --> F["tools/cost_tracker.py"]
        F --> G["lib/checkpoint.py"]
    end

    style Natural_Language_Space fill:none,stroke:none
    style Code_Entity_Space fill:none,stroke:none
```
Sources: `docs/ARCHITECTURE.md:35-48` [], `PROJECT_CONTEXT.md:64-71` []

---

## Agent Instruction Architecture & Vendor Mirroring

OpenMontage uses a strict three-layer knowledge architecture to guide coding assistants without embedding orchestration logic in Python [skills/INDEX.md:7-25]().

### The Three Layers

```
Layer 1: tools/tool_registry.py          → Tool metadata, capabilities, costs, and BaseTool contracts
         ↓ agent_skills[] points to ↓
Layer 2: skills/                          → Project-specific conventions, pipeline stage directors, meta guidance
         ↓ references underlying tech in ↓
Layer 3: .agents/skills/                  → Generic API knowledge, tech-agnostic rules, syntax patterns
```

Sources: `skills/INDEX.md:9-25` [], `PROJECT_CONTEXT.md:33-41` []

### Vendor Instruction Packs and Mirroring

To support multiple AI coding assistants (`Claude Code`, `Cursor`, `Codex`, `GitHub Copilot`), agent instruction commands and custom prompts are mirrored across vendor-specific configuration directories in the root of the repository:

*   `.claude/` — Contains Claude Code specific commands and prompt configurations (e.g., `.claude/commands/ink-art.md`, `.claude/commands/animated-drawing.md`).
*   `.codex/` — Houses Codex prompt definitions under `.codex/prompts/`.
*   `.cursor/` — Stores Cursor IDE command definitions under `.cursor/commands/`.
*   `.github/` — Contains GitHub Copilot prompt templates under `.github/prompts/`.

These files are kept synchronized to guarantee identical agent behavior regardless of which IDE assistant or CLI wrapper runs the OpenMontage session.

Sources: `skills/creative/animated-drawing.md:1-72` [], `.python-version:1-2` []

### Diagram: Natural Language Space to Code Entity Space (Instruction Routing)

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        U["User Prompt / Feature Request"] --> V["Vendor Assistant Entry (.claude / .cursor / .codex)"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        V --> W["skills/meta/onboarding.md"]
        V --> X["skills/pipelines/stage-directors"]
        W --> Y[".agents/skills/"]
        X --> Z["tools/tool_registry.py"]
    end

    style Natural_Language_Space fill:none,stroke:none
    style Code_Entity_Space fill:none,stroke:none
```
Sources: `AGENT_GUIDE.md:7-15` [], `skills/INDEX.md:27-32` []

---

## Rendering, Composition & Monitoring Subsystems

Beyond `lib/` and `tools/`, specialized subdirectories handle video composition runtimes, storyboards, and animation tooling.

| Directory / Subsystem | Technology & Purpose |
| :--- | :--- |
| `remotion-composer/` | Node.js and React project implementing the Remotion composition renderer, Root component, and scene library [docs/ARCHITECTURE.md:77-77](). |
| `backlot/` | FastAPI backend with Server-Sent Events (SSE) and a vanilla-JS SPA providing a local living storyboard UI [docs/ARCHITECTURE.md:78-78](). |
| `ink-theater/` | JavaScript hand-drawn ink animation engine and Ink Puppet motion capture toolkit [docs/ARCHITECTURE.md:79-79](). |
| `schemas/artifacts/` | 20 canonical JSON Schema definitions governing pipeline artifacts from `brief` to `publish_log` [docs/ARCHITECTURE.md:62-63](). |

Sources: `docs/ARCHITECTURE.md:62-79` [], `PROJECT_CONTEXT.md:73-82` []

Sources: `docs/ARCHITECTURE.md:31-84` []

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.python-version](.python-version)
- [AGENT_GUIDE.md](AGENT_GUIDE.md)
- [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)
- [README.md](README.md)
- [assets/showcase.jpg](assets/showcase.jpg)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [lib/pipeline_loader.py](lib/pipeline_loader.py)
- [schemas/artifacts/__init__.py](schemas/artifacts/__init__.py)
- [schemas/pipelines/pipeline_manifest.schema.json](schemas/pipelines/pipeline_manifest.schema.json)
- [skills/INDEX.md](skills/INDEX.md)
- [skills/creative/commercial-product-video.md](skills/creative/commercial-product-video.md)
- [tests/backlot/test_parallel_generation.py](tests/backlot/test_parallel_generation.py)
- [tests/contracts/test_pipeline_catalog.py](tests/contracts/test_pipeline_catalog.py)
- [tests/test_preflight_capability_coverage.py](tests/test_preflight_capability_coverage.py)
- [tests/tools/test_asset_cache_dry_run.py](tests/tools/test_asset_cache_dry_run.py)
- [tests/tools/test_asset_cache_output_references.py](tests/tools/test_asset_cache_output_references.py)
- [tests/tools/test_base_tool_cache_formats.py](tests/tools/test_base_tool_cache_formats.py)
- [tests/tools/test_base_tool_dependencies.py](tests/tools/test_base_tool_dependencies.py)
- [tests/tools/test_cost_tracker_governance.py](tests/tools/test_cost_tracker_governance.py)
- [tests/tools/test_diagram_gen.py](tests/tools/test_diagram_gen.py)
- [tests/tools/test_diagram_gen_cache_identity.py](tests/tools/test_diagram_gen_cache_identity.py)
- [tests/tools/test_diagram_gen_consolidation.py](tests/tools/test_diagram_gen_consolidation.py)
- [tests/tools/test_scene_detect_lavfi_escape.py](tests/tools/test_scene_detect_lavfi_escape.py)
- [tools/analysis/scene_detect.py](tools/analysis/scene_detect.py)
- [tools/base_tool.py](tools/base_tool.py)
- [tools/cost_tracker.py](tools/cost_tracker.py)
- [tools/graphics/diagram_gen.py](tools/graphics/diagram_gen.py)
- [tools/tool_registry.py](tools/tool_registry.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how an OpenMontage production run executes. In OpenMontage, there is no monolithic Python orchestrator runtime; the AI coding assistant acts as the control plane [docs/ARCHITECTURE.md:5-5](). The system relies on declarative pipeline manifests [lib/pipeline_loader.py:49-70](), an auto-discovering tool registry [tools/tool_registry.py:119-135](), strict artifact schemas [docs/ARCHITECTURE.md:62-68](), and budget governance [tools/cost_tracker.py:1-15]() to transform natural language prompts into fully rendered videos.

For deep technical dives into specific subsystems, refer to the child pages:
- [BaseTool Contract & ToolRegistry](#2.1)
- [Pipelines & Stage Directors](#2.2)
- [State, Artifacts & Schemas](#2.3)
- [Governance: Cost, Caching & Quality Gates](#2.4)

---

### Diagram: Production Run Orchestration Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["User production request"] --> B["Agent selects pipeline manifest"]
        B --> C["Agent reads stage director instructions"]
    end

    subgraph CodeEntity["Code Entity Space"]
        C --> D["lib/pipeline_loader.py:load_pipeline()"]
        D --> E["tools/tool_registry.py:ToolRegistry.discover()"]
        E --> F["tools/base_tool.py:BaseTool.execute()"]
        F --> G["lib/checkpoint.py:write_checkpoint()"]
    end

    G --> H["Rendered video output"]
```
Sources: [docs/ARCHITECTURE.md:9-27](), [AGENT_GUIDE.md:49-78](), [lib/pipeline_loader.py:49-70](), [tools/tool_registry.py:119-135]()

---

## 2.1 BaseTool Contract & ToolRegistry

All system capabilities are exposed through concrete Python classes inheriting from `BaseTool` [tools/base_tool.py:1-5](). Every tool declares execution parameters, resource requirements [tools/base_tool.py:114-122](), and status metadata via a standardized contract [tools/base_tool.py:1-5](). 

Tools are discovered dynamically at runtime by the `ToolRegistry`, which inspects the `tools/` package tree via `pkgutil` to build capability catalogs and check dependencies [tools/tool_registry.py:119-135]().

For detailed information on tool contracts, `ToolResult` structures, and auto-discovery, see [BaseTool Contract & ToolRegistry](#2.1).

Sources: [tools/base_tool.py:1-146](), [tools/tool_registry.py:119-136]()

---

### Diagram: Tool Discovery and Execution Lifecycle (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Agent requests capability (e.g. text-to-speech)"] --> B["Selector routes to best available provider"]
    end

    subgraph CodeEntity["Code Entity Space"]
        B --> C["tools/tool_registry.py:ToolRegistry.get_by_capability()"]
        C --> D["tools/base_tool.py:BaseTool.get_status()"]
        D --> E["tools/base_tool.py:BaseTool.execute()"]
        E --> F["lib/events.py:emit_event()"]
    end

    F --> G["ToolResult (success, artifacts, cost_usd)"]
```
Sources: [tools/tool_registry.py:154-156](), [tools/base_tool.py:134-212]()

---

## 2.2 Pipelines & Stage Directors

Production runs follow structured pipelines defined in YAML manifests located under `pipeline_defs/` [docs/ARCHITECTURE.md:61-61](). The standard execution path traverses a multi-stage state machine: `idea` $\rightarrow$ `script` $\rightarrow$ `scene_plan` $\rightarrow$ `assets` $\rightarrow$ `edit` $\rightarrow$ `compose` $\rightarrow$ `publish` [PROJECT_CONTEXT.md:45-45]().

Each stage is governed by a dedicated stage director markdown skill (`skills/pipelines/<pipeline>/<stage>-director.md`) that instructs the agent on operational policies, prompt construction, and quality evaluation [docs/ARCHITECTURE.md:73-74]().

For pipeline-specific stage variations, specialized animation pipelines, documentary workflows, and talking-head scaffolds, see [Pipelines & Stage Directors](#2.2).

Sources: [lib/pipeline_loader.py:49-70](), [docs/ARCHITECTURE.md:61-74]()

---

## 2.3 State, Artifacts & Schemas

Project continuity and state persistence are handled by JSON checkpoints and structured artifacts [docs/ARCHITECTURE.md:62-64](). The project initialization and transition logic reside in checkpoint controllers [docs/ARCHITECTURE.md:37-37](), while all generated artifacts are validated against explicit JSON schemas under `schemas/artifacts/` [docs/ARCHITECTURE.md:62-63]().

Real-time execution telemetry is streamed to `events.jsonl` [tools/base_tool.py:158-161](), powering project monitoring and the Backlot web interface [docs/ARCHITECTURE.md:78-78]().

For full schemas, path helpers, decision logging structures, and checkpoint specifications, see [State, Artifacts & Schemas](#2.3).

Sources: [docs/ARCHITECTURE.md:36-42](), [docs/ARCHITECTURE.md:62-68]()

---

## 2.4 Governance: Cost, Caching & Quality Gates

Production safety and budget oversight are enforced through dedicated governance layers. The cost tracker manages budget lifecycles (`estimate` $\rightarrow$ `reserve` $\rightarrow$ `reconcile`) [docs/ARCHITECTURE.md:48-48](), while the asset cache maintains clip identity and prevents redundant API invocations.

Additionally, quality gates enforce delivery promises, assess slideshow risks, run variation checks, and review source media before composition [docs/ARCHITECTURE.md:42-42]().

For detailed mechanics on budget allocation, clip hashing, and quality validation gates, see [Governance: Cost, Caching & Quality Gates](#2.4).

Sources: [docs/ARCHITECTURE.md:41-42](), [docs/ARCHITECTURE.md:48-48]()

---

# Page: BaseTool Contract & ToolRegistry

# BaseTool Contract & ToolRegistry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/pipeline_loader.py](lib/pipeline_loader.py)
- [schemas/artifacts/__init__.py](schemas/artifacts/__init__.py)
- [schemas/pipelines/pipeline_manifest.schema.json](schemas/pipelines/pipeline_manifest.schema.json)
- [tests/backlot/test_parallel_generation.py](tests/backlot/test_parallel_generation.py)
- [tests/contracts/test_pipeline_catalog.py](tests/contracts/test_pipeline_catalog.py)
- [tests/test_preflight_capability_coverage.py](tests/test_preflight_capability_coverage.py)
- [tests/tools/test_asset_cache_dry_run.py](tests/tools/test_asset_cache_dry_run.py)
- [tests/tools/test_asset_cache_output_references.py](tests/tools/test_asset_cache_output_references.py)
- [tests/tools/test_base_tool_cache_formats.py](tests/tools/test_base_tool_cache_formats.py)
- [tests/tools/test_base_tool_dependencies.py](tests/tools/test_base_tool_dependencies.py)
- [tests/tools/test_cost_tracker_governance.py](tests/tools/test_cost_tracker_governance.py)
- [tests/tools/test_diagram_gen.py](tests/tools/test_diagram_gen.py)
- [tests/tools/test_diagram_gen_cache_identity.py](tests/tools/test_diagram_gen_cache_identity.py)
- [tests/tools/test_diagram_gen_consolidation.py](tests/tools/test_diagram_gen_consolidation.py)
- [tests/tools/test_scene_detect_lavfi_escape.py](tests/tools/test_scene_detect_lavfi_escape.py)
- [tests/tools/test_schema_media_native_references.py](tests/tools/test_schema_media_native_references.py)
- [tools/analysis/scene_detect.py](tools/analysis/scene_detect.py)
- [tools/base_tool.py](tools/base_tool.py)
- [tools/cost_tracker.py](tools/cost_tracker.py)
- [tools/graphics/diagram_gen.py](tools/graphics/diagram_gen.py)
- [tools/schema_media.py](tools/schema_media.py)
- [tools/tool_registry.py](tools/tool_registry.py)

</details>



## Purpose and Scope
This page details the core execution contract and discovery engine for OpenMontage tools. Every capability available to agents and pipelines—whether local FFmpeg execution, cloud video generation, analysis, or graphic rendering—inherits from `BaseTool` and is managed by `ToolRegistry`. This layer enforces strict schema validation, thread-safe Backlot event instrumentation, resource profiling, dependency health checks, and dynamic package discovery.

---

## 1. BaseTool Contract & Metadata System

Every tool in OpenMontage inherits from `BaseTool` defined in `[tools/base_tool.py:1-25]`. The base contract enforces a uniform metadata schema so that orchestrators, agents, and preflight checks can query capabilities, inspect input schemas, estimate costs, and verify environment readiness without hardcoding tool-specific branches.

### Metadata Attributes and Enums
Concrete subclasses define class-level attributes that declare their operational boundaries:
- `name`: Unique string identifier (e.g., `"diagram_gen"`, `"scene_detect"`).
- `tier`: Categorization via `ToolTier` (`CORE`, `VOICE`, `ENHANCE`, `GENERATE`, `SOURCE`, `ANALYZE`, `PUBLISH`) `[tools/base_tool.py:65-73]`.
- `stability`: Lifecycle state via `ToolStability` (`EXPERIMENTAL`, `BETA`, `PRODUCTION`) `[tools/base_tool.py:75-79]`.
- `runtime`: Execution environment via `ToolRuntime` (`LOCAL`, `LOCAL_GPU`, `API`, `HYBRID`) `[tools/base_tool.py:87-95]`.
- `determinism`: Execution behavior via `Determinism` (`DETERMINISTIC`, `SEEDED`, `STOCHASTIC`) `[tools/base_tool.py:101-105]`.
- `dependencies`: List of required binaries or Python packages (`cmd:ffmpeg`, `binary:ffmpeg`, etc.).
- `input_schema`: JSON Schema dict defining expected `inputs` for validation.
- `resource_profile`: Hardware requirements wrapped in `ResourceProfile` (`cpu_cores`, `ram_mb`, `vram_mb`, `disk_mb`, `network_required`) `[tools/base_tool.py:114-122]`.

Sources: `[tools/base_tool.py:1-123]`, `[tools/graphics/diagram_gen.py:53-77]`, `[tools/analysis/scene_detect.py:26-48]()`.

---

## 2. ToolResult & Backlot Event Instrumentation

Tool execution returns a standardized `ToolResult` dataclass `[tools/base_tool.py:134-146]` capturing success flags, output data dictionaries, artifact paths, cost metrics, and execution metadata.

### The `_instrument_execute` Decorator
To power the Backlot live UI and per-scene generation states without agent intervention, `BaseTool.execute` calls are wrapped by `_instrument_execute` `[tools/base_tool.py:155-212]`. 

```mermaid
graph TD
    A["AgentOrchestrator"] -->|"Calls execute(inputs)"| B["_instrument_execute(wrapper)"]
    B -->|"infers project dir & depth"| C["lib.events.emit_event"]
    C -->|"appends start entry"| D["projects/PROJECT_ID/events.jsonl"]
    B -->|"Invokes BaseTool.execute()"| E["ConcreteToolImplementation"]
    E -->|"Returns ToolResult"| F["_instrument_execute(wrapper)"]
    F -->|"appends finish / error entry"| D
    F -->|"Returns ToolResult"| A

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef file fill:#f9f9f9,stroke:#333,stroke-dasharray: 5 5;
    class D file;
```
*Diagram 1: Tool Execution & Backlot Instrumentation Flow bridging caller space to event logging.*

This wrapper tracks execution nesting depth using thread-local storage (`_EXECUTE_DEPTH`) so that composite selector tools delegating to provider tools can emit events without double-counting costs or tickers. All instrumentation failures are swallowed to ensure the event logging layer remains strictly non-fatal.

Sources: `[tools/base_tool.py:134-212]()`.

---

## 3. Dependency Checks & Operation Statuses

Before execution or during preflight diagnostics, tools inspect their environment via `check_dependencies()` and `get_status()`. 

### Dependency Prefixes
The dependency checker recognizes prefixes such as `cmd:` or `binary:` to query system path availability using `shutil.which` `[tests/tools/test_base_tool_dependencies.py:21-36]()`. For example, `SceneDetect` declares binary and Python library requirements `[tools/analysis/scene_detect.py:36-41]()`, falling back from PySceneDetect to FFmpeg stream filtering if necessary.

### Granular Operation Statuses
Tools supporting multiple backends or sub-operations implement `operation_statuses()` and `get_status()` to report whether they are `AVAILABLE`, `DEGRADED`, or `UNAVAILABLE`. For instance, `DiagramGen` verifies both `@mermaid-js/mermaid-cli` (`mmdc`) and `Pillow` availability independently:

```python
    def get_status(self) -> ToolStatus:
        statuses = self.operation_statuses()
        if all(status == "available" for status in statuses.values()):
            return ToolStatus.AVAILABLE
        if any(status == "available" for status in statuses.values()):
            return ToolStatus.DEGRADED
        return ToolStatus.UNAVAILABLE
```
*(Source: `[tools/graphics/diagram_gen.py:139-146]()`)*

Sources: `[tools/base_tool.py]`, `[tools/graphics/diagram_gen.py:139-158]`, `[tools/analysis/scene_detect.py:36-41]`, `[tests/tools/test_base_tool_dependencies.py:21-36]()`.

---

## 4. ToolRegistry & Auto-Discovery via `pkgutil`

The `ToolRegistry` class (`[tools/tool_registry.py:56-539]`) serves as the central directory for all OpenMontage capabilities. 

### Auto-Discovery Mechanism
`ToolRegistry.discover()` loads environment variables via `_load_dotenv()` and uses Python's `pkgutil.walk_packages` to recursively scan the `tools/` package tree `[tools/tool_registry.py:119-135]()`. It inspects modules for concrete subclasses of `BaseTool` (ignoring abstract bases or internal helper modules) and registers their instances automatically:

```mermaid
graph TD
    A["ToolRegistry.discover(package_name='tools')"] -->|"pkgutil.walk_packages"| B["tools submodule iteration"]
    B -->|"importlib.import_module"| C["Module Inspection (inspect.getmembers)"]
    C -->|"Filter concrete BaseTool subclasses"| D["Instantiate Tool (cls())"]
    D -->|"registry.register(tool)"| E["_tools dict storage"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 2: Tool Registry Discovery Flow mapping package scanning to runtime tool instances.*

### Registry Query Methods
Once discovered, agents and pipelines query the registry via methods such as:
- `get(name)`: Retrieve a tool instance by its string name `[tools/tool_registry.py:142-144]`.
- `get_by_tier(tier)`: Filter tools belonging to a specific `ToolTier` `[tools/tool_registry.py:150-152]`.
- `get_by_capability(capability)`: Query tools supporting a top-level capability family `[tools/tool_registry.py:154-156]`.
- `capability_coverage(tool_names)`: Compute available concrete provider counts for required capabilities while ignoring selector wrappers `[tools/tool_registry.py:158-170]()`.

### Windows Unicode Normalization
To prevent `cp1252` encoding crashes on Windows console output during preflight summaries, the registry implements `_scrub_unicode_dashes()`, mapping em-dashes, en-dashes, and smart quotes to ASCII equivalents in summaries `[tools/tool_registry.py:19-53]()`.

Sources: `[tools/tool_registry.py:1-170]()`.

---

# Page: Pipelines & Stage Directors

# Pipelines & Stage Directors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/grok-media/SKILL.md](.agents/skills/grok-media/SKILL.md)
- [pipeline_defs/animated-explainer.yaml](pipeline_defs/animated-explainer.yaml)
- [pipeline_defs/animation.yaml](pipeline_defs/animation.yaml)
- [pipeline_defs/cinematic.yaml](pipeline_defs/cinematic.yaml)
- [schemas/artifacts/asset_manifest.schema.json](schemas/artifacts/asset_manifest.schema.json)
- [schemas/artifacts/script.schema.json](schemas/artifacts/script.schema.json)
- [skills/core/remotion.md](skills/core/remotion.md)
- [skills/creative/image-provider-usage.md](skills/creative/image-provider-usage.md)
- [skills/creative/prompting/grok-prompting.md](skills/creative/prompting/grok-prompting.md)
- [skills/meta/onboarding.md](skills/meta/onboarding.md)
- [skills/meta/video-reference-analyst.md](skills/meta/video-reference-analyst.md)
- [skills/pipelines/animation/asset-director.md](skills/pipelines/animation/asset-director.md)
- [skills/pipelines/animation/compose-director.md](skills/pipelines/animation/compose-director.md)
- [skills/pipelines/animation/idea-director.md](skills/pipelines/animation/idea-director.md)
- [skills/pipelines/animation/scene-director.md](skills/pipelines/animation/scene-director.md)
- [skills/pipelines/animation/script-director.md](skills/pipelines/animation/script-director.md)
- [skills/pipelines/avatar-spokesperson/idea-director.md](skills/pipelines/avatar-spokesperson/idea-director.md)
- [skills/pipelines/avatar-spokesperson/scene-director.md](skills/pipelines/avatar-spokesperson/scene-director.md)
- [skills/pipelines/avatar-spokesperson/script-director.md](skills/pipelines/avatar-spokesperson/script-director.md)
- [skills/pipelines/cinematic/asset-director.md](skills/pipelines/cinematic/asset-director.md)
- [skills/pipelines/cinematic/compose-director.md](skills/pipelines/cinematic/compose-director.md)
- [skills/pipelines/cinematic/idea-director.md](skills/pipelines/cinematic/idea-director.md)
- [skills/pipelines/cinematic/scene-director.md](skills/pipelines/cinematic/scene-director.md)
- [skills/pipelines/clip-factory/idea-director.md](skills/pipelines/clip-factory/idea-director.md)
- [skills/pipelines/explainer/asset-director.md](skills/pipelines/explainer/asset-director.md)
- [skills/pipelines/explainer/compose-director.md](skills/pipelines/explainer/compose-director.md)
- [skills/pipelines/explainer/publish-director.md](skills/pipelines/explainer/publish-director.md)
- [skills/pipelines/explainer/scene-director.md](skills/pipelines/explainer/scene-director.md)
- [skills/pipelines/explainer/script-director.md](skills/pipelines/explainer/script-director.md)
- [skills/pipelines/hybrid/idea-director.md](skills/pipelines/hybrid/idea-director.md)
- [skills/pipelines/localization-dub/idea-director.md](skills/pipelines/localization-dub/idea-director.md)
- [skills/pipelines/localization-dub/scene-director.md](skills/pipelines/localization-dub/scene-director.md)
- [skills/pipelines/localization-dub/script-director.md](skills/pipelines/localization-dub/script-director.md)
- [tests/tools/test_cinematic_remotion_adapter.py](tests/tools/test_cinematic_remotion_adapter.py)
- [tools/graphics/recraft_image.py](tools/graphics/recraft_image.py)

</details>



## Purpose and Scope

This page covers the core orchestration mechanics of OpenMontage: how declarative video production workflows are defined in `pipeline_defs/*.yaml` manifests [pipeline_defs/animation.yaml:1-62](), loaded via the pipeline loader, executed through a rigorous research-to-publish stage machine, and governed by specialized per-pipeline director skills. 

As a PARENT page, this section provides a high-level architectural overview of pipeline definitions, artifact handoffs, and executive producer routing. For deep technical implementations, asset schemas, and specialized runtime nuances, refer to the child pages:
- Explainer & Animation Pipelines [Explainer & Animation Pipelines](#2.2.1)
- Documentary Montage & Cinematic Pipelines [Documentary Montage & Cinematic Pipelines](#2.2.2)
- Talking-Head, Screen-Demo & Character Animation Pipelines [Talking-Head, Screen-Demo & Character Animation Pipelines](#2.2.3)

---

## 1. Pipeline Manifests & The Pipeline Loader

OpenMontage abstracts video production into modular, YAML-driven manifests located in `pipeline_defs/`. These files declare stability parameters, reference input support, required agent skills, allowed playbooks, and the sequential stage machine [pipeline_defs/animation.yaml:1-62](). 

The pipeline loader parses these manifests, validates them against configuration schemas, and instantiates the appropriate runtime orchestrator. Each pipeline defines its category (e.g., `animation`, `generated`, `cinematic`), default checkpoint policies, and strict governance limits such as maximum revisions, send-backs, and wall-time constraints [pipeline_defs/animated-explainer.yaml:1-52]().

```mermaid
graph TD
    NL["NaturalLanguagePrompt"] --> Loader["PipelineLoader"]
    Loader --> Manifest["pipeline_defs/animation.yaml"]
    Manifest --> Ep["ExecutiveProducer (orchestration/mode)"]
    Ep --> Reg["ToolRegistry & Required Skills"]
    
    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:none
```
> Diagram 1: Bridging Natural Language User Intent to Pipeline Manifests and Code Entities (`pipeline_loader`, `pipeline_defs/*.yaml`, and `ExecutiveProducer`).

**Sources:** `pipeline_defs/animation.yaml`, `pipeline_defs/animated-explainer.yaml`, `pipeline_defs/cinematic.yaml`

---

## 2. The Research → Publish Stage Machine

Production execution follows a strict multi-stage state machine managed by specialized director skills. Every pipeline traverses a predictable sequence from initial concept research to final distribution packaging, ensuring that intermediate artifacts (`research_brief`, `proposal_packet`, `script`, `scene_plan`, `asset_manifest`, `edit_decisions`, `render_report`, `publish_log`) are fully validated before downstream consumption.

```mermaid
graph TD
    Res["ResearchStage (research_brief)"] --> Prop["ProposalStage (proposal_packet)"]
    Prop --> Script["ScriptStage (script)"]
    Script --> Scene["ScenePlanStage (scene_plan)"]
    Scene --> Asset["AssetStage (asset_manifest)"]
    Asset --> Edit["EditStage (edit_decisions)"]
    Edit --> Comp["ComposeStage (render_report)"]
    Comp --> Pub["PublishStage (publish_log)"]
    
    subState["Stage Machine Flow"]
    style subState fill:none,stroke:none
```
> Diagram 2: Stage Machine Lifecycle and Artifact Flow (`research` → `proposal` → `script` → `scene_plan` → `assets` → `edit` → `compose` → `publish`).

Each stage enforces a binding human approval gate (`human_approval_default: true`) or guided checkpoint policy where intermediate deliverables are presented via the Backlot monitoring UI before the pipeline advances [pipeline_defs/animation.yaml:62-115]().

**Sources:** `pipeline_defs/animation.yaml`, `pipeline_defs/cinematic.yaml`, `pipeline_defs/animated-explainer.yaml`, `skills/pipelines/explainer/publish-director.md`

---

## 3. Per-Pipeline Director Skills & Executive Producer Mode

Pipelines do not run autonomously without role-based oversight. Orchestration is driven by an **Executive Producer** mode [pipeline_defs/animation.yaml:45-52]() that coordinates stage-specific directors:
- **Research & Proposal Directors**: Map content landscapes, evaluate source media, formulate alternative concepts, and generate itemized cost estimates [pipeline_defs/animation.yaml:65-110]().
- **Script & Scene Directors**: Translate proposals into timed beats, enforce duration targets ($\pm 10\%$), and establish 5-aspect visual plans [skills/meta/video-reference-analyst.md:95-108](), [skills/pipelines/animation/scene-director.md:85-96]().
- **Asset, Edit & Compose Directors**: Handle multimodal asset generation, tool path selection, runtime routing (Remotion, HyperFrames, or FFmpeg), and color/audio finishing [skills/pipelines/explainer/asset-director.md:1-35](), [skills/pipelines/cinematic/compose-director.md:1-14]().
- **Publish Director**: Packages exports into structured directories containing metadata, chapter markers, and SEO tags [skills/pipelines/explainer/publish-director.md:86-115]().

**Sources:** `pipeline_defs/animation.yaml`, `skills/pipelines/explainer/asset-director.md`, `skills/pipelines/cinematic/compose-director.md`, `skills/pipelines/explainer/publish-director.md`

---

## 4. Overview of Child Pipelines

OpenMontage categorizes pipelines into specific production verticals based on input modality and desired output style.

### Explainer & Animation Pipelines (`animation.yaml`, `animated-explainer.yaml`)
Focus on motion graphics, diagram-led explanations, kinetic typography, math visualizers, and generated illustrated sequences. Features pre-production sample previews and multi-image crossfade strategies. For full details, see [Explainer & Animation Pipelines](#2.2.1).

### Documentary Montage & Cinematic Pipelines (`cinematic.yaml`)
Mood-led workflows emphasizing emotional pacing, color consistency, audio dynamics, and stock-footage corpus building or reference-driven trailer edits. For full details, see [Documentary Montage & Cinematic Pipelines](#2.2.2).

### Talking-Head, Screen-Demo & Character Animation Pipelines
Specialized tooling for spokesperson avatars, screen-recording pacing, and character rigging/pose QA pipelines. For full details, see [Talking-Head, Screen-Demo & Character Animation Pipelines](#2.2.3).

**Sources:** `pipeline_defs/animation.yaml`, `pipeline_defs/cinematic.yaml`, `pipeline_defs/animated-explainer.yaml`

---

# Page: Explainer & Animation Pipelines

# Explainer & Animation Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/grok-media/SKILL.md](.agents/skills/grok-media/SKILL.md)
- [pipeline_defs/animated-explainer.yaml](pipeline_defs/animated-explainer.yaml)
- [pipeline_defs/animation.yaml](pipeline_defs/animation.yaml)
- [schemas/artifacts/asset_manifest.schema.json](schemas/artifacts/asset_manifest.schema.json)
- [schemas/artifacts/script.schema.json](schemas/artifacts/script.schema.json)
- [skills/core/remotion.md](skills/core/remotion.md)
- [skills/creative/image-provider-usage.md](skills/creative/image-provider-usage.md)
- [skills/creative/prompting/grok-prompting.md](skills/creative/prompting/grok-prompting.md)
- [skills/meta/onboarding.md](skills/meta/onboarding.md)
- [skills/meta/video-reference-analyst.md](skills/meta/video-reference-analyst.md)
- [skills/pipelines/animation/asset-director.md](skills/pipelines/animation/asset-director.md)
- [skills/pipelines/animation/compose-director.md](skills/pipelines/animation/compose-director.md)
- [skills/pipelines/animation/scene-director.md](skills/pipelines/animation/scene-director.md)
- [skills/pipelines/animation/script-director.md](skills/pipelines/animation/script-director.md)
- [skills/pipelines/cinematic/scene-director.md](skills/pipelines/cinematic/scene-director.md)
- [skills/pipelines/explainer/asset-director.md](skills/pipelines/explainer/asset-director.md)
- [skills/pipelines/explainer/compose-director.md](skills/pipelines/explainer/compose-director.md)
- [skills/pipelines/explainer/publish-director.md](skills/pipelines/explainer/publish-director.md)
- [skills/pipelines/explainer/scene-director.md](skills/pipelines/explainer/scene-director.md)
- [skills/pipelines/explainer/script-director.md](skills/pipelines/explainer/script-director.md)
- [tools/graphics/recraft_image.py](tools/graphics/recraft_image.py)

</details>



## Purpose & Scope

This leaf page details the implementation, state transitions, and director execution patterns for the two primary programmatic video generation pipelines in OpenMontage: the animation-first pipeline (`pipeline_defs/animation.yaml`) and the AI-generated explainer pipeline (`pipeline_defs/animated-explainer.yaml`). These pipelines orchestrate a structured, research-first pre-production and production workflow managed by autonomous agent skills, governed by explicit token/cost budgets, and rendered via deterministic runtimes like Remotion and HyperFrames.

Sources: `[pipeline_defs/animation.yaml:1-62]`, `[pipeline_defs/animated-explainer.yaml:1-61]`

---

## Pipeline Manifest Comparison

Both pipelines operate under an executive-producer orchestration mode (`orchestration.mode: "executive-producer"`) but target distinct aesthetic and technical capabilities.

| Feature | Animation Pipeline (`animation.yaml`) | Animated Explainer Pipeline (`animated-explainer.yaml`) |
| :--- | :--- | :--- |
| **Primary Category** | `animation` | `generated` |
| **Stability** | `production` | `production` |
| **Default Budget** | `$2.00` USD (`[pipeline_defs/animation.yaml:48]()`) | `$2.00` USD (`[pipeline_defs/animated-explainer.yaml:48]()`) |
| **Max Wall Time** | 15 minutes (`[pipeline_defs/animation.yaml:51]()`) | 20 minutes (`[pipeline_defs/animated-explainer.yaml:51]()`) |
| **Recommended Playbooks** | `flat-motion-graphics`, `anime-ghibli` (`[pipeline_defs/animation.yaml:53-56]`) | `clean-professional`, `flat-motion-graphics` (`[pipeline_defs/animated-explainer.yaml:53-56]`) |
| **Required Skills Prefix** | `pipelines/animation/*` (`[pipeline_defs/animation.yaml:30-44]`) | `pipelines/explainer/*` (`[pipeline_defs/animated-explainer.yaml:29-44]`) |

Sources: `[pipeline_defs/animation.yaml:1-61]`, `[pipeline_defs/animated-explainer.yaml:1-60]`

---

## Stage State Machine & Director Architecture

Both pipelines follow a strict sequential gate progression moving from raw idea or reference video to final packaged export.

```mermaid
graph TD
    subgraph "Pre-Production"
        A["Research Stage\n(research-director)"] --> B["Proposal Stage\n(proposal-director)"]
        B --> C["Sample Sub-Stage\n(optional preview)"]
    end
    subgraph "Production"
        C --> D["Script Stage\n(script-director)"]
        D --> E["Scene Plan Stage\n(scene-director)"]
        E --> F["Asset Generation\n(asset-director)"]
        F --> G["Compose Stage\n(compose-director)"]
    end
    subgraph "Post-Production"
        G --> H["Publish Stage\n(publish-director)"]
    end

    classDef stage fill:#f9f,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G,H stage;
```
Sources: `[pipeline_defs/animation.yaml:62-179]`, `[pipeline_defs/animated-explainer.yaml:61-195]`

### 1. Research Stage
* **Director Skill**: `pipelines/animation/research-director` or `pipelines/explainer/research-director`.
* **Artifact Produced**: `research_brief` containing sourced data points, audience questions, and competing content landscape (`[pipeline_defs/animation.yaml:65-82]`).
* **Execution**: Maps the topic landscape, cites at least 5 URLs, and discovers 3 distinct creative angles.

Sources: `[pipeline_defs/animation.yaml:65-82]`, `[pipeline_defs/animated-explainer.yaml:64-81]`

### 2. Proposal Stage & Sample Sub-Stage
* **Director Skill**: `proposal-director`.
* **Artifact Produced**: `proposal_packet` and `decision_log` (`[pipeline_defs/animation.yaml:83-110]`).
* **Human Gate**: Checkpoint required (`checkpoint_required: true`). Must receive `approved` status before assets are generated.
* **Sub-Stage**: A `sample` sub-stage runs a 10-15 second preview generation (`[pipeline_defs/animation.yaml:110-120]`) if reference video analysis briefs are detected.

Sources: `[pipeline_defs/animation.yaml:83-120]`, `[pipeline_defs/animated-explainer.yaml:82-115]`

### 3. Script Stage
* **Director Skill**: `script-director`.
* **Artifact Produced**: `script` artifact with timestamped sections and enhancement cues (`[pipeline_defs/animation.yaml:123-148]`).
* **Governance**: Total word count is constrained to $\pm 10\%$ of the target duration set in the selected concept (`[pipeline_defs/animation.yaml:142]`).

Sources: `[pipeline_defs/animation.yaml:123-148]`, `[pipeline_defs/animated-explainer.yaml:118-139]`

### 4. Scene Plan Stage
* **Director Skill**: `scene-director`.
* **Artifact Produced**: `scene_plan` containing visual moments, frame timing, transition logic, and tool bindings (`[pipeline_defs/animation.yaml:149-168]`).
* **Canonical Checklist**: Enforces the 5-aspect structured breakdown (**Subject**, **Subject Motion**, **Scene**, **Spatial Framing**, **Camera**), explicitly marking non-applicable dimensions (`[skills/pipelines/animation/scene-director.md:85-95]()`). Overlays (titles, lower-thirds, HUD elements) are cleanly separated under `overlays: []` (`[skills/pipelines/animation/scene-director.md:97]()`).

Sources: `[pipeline_defs/animation.yaml:149-168]`, `[skills/pipelines/animation/scene-director.md:1-122]`

### 5. Asset Generation Stage
* **Director Skill**: `asset-director`.
* **Artifact Produced**: `asset_manifest`.
* **Execution Contract**: Assets are generated using selector abstractions (`tts_selector`, `image_selector`, `video_selector`, `diagram_gen`, `code_snippet`, `music_gen`) (`[skills/pipelines/explainer/asset-director.md:34]`).
* **Sample Preview Guard**: Prevents wasted batch generation costs by producing isolated TTS, image, or music samples first and requiring confirmation (`[skills/pipelines/explainer/asset-director.md:69-82]`).

Sources: `[skills/pipelines/explainer/asset-director.md:1-120]`, `[skills/pipelines/animation/asset-director.md:1-131]`

### 6. Compose Stage
* **Director Skill**: `compose-director`.
* **Artifact Produced**: `render_report`.
* **Runtime Routing**: Reads `edit_decisions.render_runtime` locked during the proposal stage (`[skills/pipelines/animation/compose-director.md:7-18]()`). Defaults to `remotion`, which maps cuts to React components in `remotion-composer/` (`[skills/core/remotion.md:18-21]()`).
* **Staging Requirement**: Generated assets must be staged into `remotion-composer/public/<project-name>/` so they resolve via `staticFile()` (`[skills/pipelines/animation/compose-director.md:37-47]()`).

Sources: `[skills/core/remotion.md:1-109]`, `[skills/pipelines/animation/compose-director.md:1-141]`

### 7. Publish Stage
* **Director Skill**: `publish-director`.
* **Artifact Produced**: `publish_log`.
* **Execution**: Assembles platform-optimized SEO metadata, timestamps, thumbnail concepts, and calls the local `export_bundle` tool to structure final outputs under `exports/<project_name>/` (`[skills/pipelines/explainer/publish-director.md:88-110]()`).

Sources: `[skills/pipelines/explainer/publish-director.md:1-174]`

---

## Natural Language Space to Code Entity Space Bridge

The following diagrams map abstract stage director skills and agent instructions to their underlying concrete Python classes, tool selectors, and composition targets in the codebase.

### Diagram 1: Director to Tool Execution Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Research Stage\n(research-director)"]
        NL2["Asset Generation\n(asset-director)"]
        NL3["Composition\n(compose-director)"]
    end

    subgraph "CodeEntitySpace"
        CE1["tools/analysis/transcript_fetcher.py\n(TranscriptFetcher)"]
        CE2["tools/selectors/image_selector.py\n(ImageSelector)"]
        CE3["tools/selectors/tts_selector.py\n(TTSSelector)"]
        CE4["tools/composition/video_compose.py\n(VideoCompose)"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL2 --> CE3
    NL3 --> CE4

    classDef natural fill:#eee,stroke:#333,stroke-width:1px;
    classDef code fill:#f5f5f5,stroke:#333,stroke-dasharray: 5 5;
    class NL1,NL2,NL3 natural;
    class CE1,CE2,CE3,CE4 code;
```
Sources: `[skills/pipelines/animation/asset-director.md:34]`, `[skills/pipelines/explainer/compose-director.md:28]`

### Diagram 2: Asset Selector Routing Architecture

```mermaid
graph TD
    subgraph "AgentInstructionSpace"
        AS["asset-director.md\n(Prompt & Policy)"]
    end

    subgraph "SelectorRouterSpace"
        SR["tools/selectors/image_selector.py\n(ImageSelector)"]
    end

    subgraph "ConcreteProviderSpace"
        P1["tools/graphics/flux_image.py\n(FluxImage)"]
        P2["tools/graphics/recraft_image.py\n(RecraftImage)"]
        P3["tools/stock/pexels_image.py\n(PexelsImage)"]
    end

    AS --> SR
    SR --> P1
    SR --> P2
    SR --> P3

    classDef inst fill:#fff,stroke:#333;
    classDef sel fill:#eee,stroke:#333;
    classDef prov fill:#f9f9f9,stroke:#333;
    class AS inst;
    class SR sel;
    class P1,P2,P3 prov;
```
Sources: `[skills/creative/image-provider-usage.md:26-31]`, `[tools/graphics/recraft_image.py:1]`

---

# Page: Documentary Montage & Cinematic Pipelines

# Documentary Montage & Cinematic Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/clip_embedder.py](lib/clip_embedder.py)
- [lib/corpus.py](lib/corpus.py)
- [pipeline_defs/cinematic.yaml](pipeline_defs/cinematic.yaml)
- [pipeline_defs/documentary-montage.yaml](pipeline_defs/documentary-montage.yaml)
- [remotion-composer/src/components/EndTag.tsx](remotion-composer/src/components/EndTag.tsx)
- [skills/pipelines/cinematic/asset-director.md](skills/pipelines/cinematic/asset-director.md)
- [skills/pipelines/cinematic/compose-director.md](skills/pipelines/cinematic/compose-director.md)
- [skills/pipelines/documentary-montage/asset-director.md](skills/pipelines/documentary-montage/asset-director.md)
- [skills/pipelines/documentary-montage/compose-director.md](skills/pipelines/documentary-montage/compose-director.md)
- [skills/pipelines/documentary-montage/edit-director.md](skills/pipelines/documentary-montage/edit-director.md)
- [skills/pipelines/documentary-montage/executive-producer.md](skills/pipelines/documentary-montage/executive-producer.md)
- [skills/pipelines/documentary-montage/idea-director.md](skills/pipelines/documentary-montage/idea-director.md)
- [skills/pipelines/documentary-montage/scene-director.md](skills/pipelines/documentary-montage/scene-director.md)
- [tests/lib/test_corpus_diversify_scale.py](tests/lib/test_corpus_diversify_scale.py)
- [tests/tools/test_cinematic_remotion_adapter.py](tests/tools/test_cinematic_remotion_adapter.py)
- [tests/tools/test_corpus_builder_path_traversal.py](tests/tools/test_corpus_builder_path_traversal.py)
- [tests/tools/test_corpus_builder_total_failure.py](tests/tools/test_corpus_builder_total_failure.py)
- [tools/video/corpus_builder.py](tools/video/corpus_builder.py)
- [tools/video/direct_clip_search.py](tools/video/direct_clip_search.py)
- [tools/video/stock_sources/__init__.py](tools/video/stock_sources/__init__.py)
- [tools/video/stock_sources/pond5_pd.py](tools/video/stock_sources/pond5_pd.py)

</details>



This page details the technical implementation, architectural design, state machines, and operational guidelines for stock-footage-driven documentary montage directors (`pipeline_defs/documentary-montage.yaml`) and mood-led cinematic pipelines (`pipeline_defs/cinematic.yaml`). It covers local corpus building, CLIP vector retrieval, multi-source fanouts, prompt self-reviews, and runtime rendering governance across Remotion and FFmpeg.

---

## 1. Documentary Montage Pipeline Architecture

The documentary-montage pipeline is a retrieval-first thematic montage generator inspired by cinematic essayists (such as Adam Curtis, Chris Marker, and Errol Morris). Instead of hitting external stock APIs during final composition, it builds a project-scoped, offline vector search index (`lib/corpus.py`) and resolves slot descriptions into concrete video/image artifacts `[pipeline_defs/documentary-montage.yaml:1-9]()`.

### Stage State Machine & Data Flow

```mermaid
graph TD
    A["Idea Stage\n(idea-director.md)"] -->|"brief.schema.json"| B["Scene Plan Stage\n(scene-director.md)"]
    B -->|"scene_plan.schema.json"| C["Asset Stage\n(asset-director.md)"]
    C -->|"asset_manifest.schema.json"| D["Edit Stage\n(edit-director.md)"]
    D -->|"edit_decisions.schema.json"| E["Compose Stage\n(compose-director.md)"]
    E -->|"render_report.schema.json"| F(["Final Render mp4"])

    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
    style F fill:#none,stroke:#000,stroke-width:1px
```
*Sources: `pipeline_defs/documentary-montage.yaml:45-169`*

---

## 2. Corpus Building & CLIP Retrieval Engine

The core infrastructure for documentary montage is defined in `tools/video/corpus_builder.py` and `lib/corpus.py`. The corpus isolates raw stock source adapters from agent reasoning and selection layers.

### Corpus Storage Structure on Disk

```
<corpus_dir>/
  clips/                # Downloaded assets, named <clip_id>.<ext>
  thumbnails/
    <clip_id>/
      frame_00.jpg      # 5 evenly-spaced frames per video (or image as frame_00)
      ...
  embeddings.npy        # (N, 512) float32, L2-normalised visual vectors
  tag_embeddings.npy    # (N, 512) float32, L2-normalised text vectors
  index.jsonl           # One row per clip, metadata + provenance
```
*Sources: `lib/corpus.py:7-19`*

### Corpus Retrieval & Indexing Mechanics

| Class / File | Role / Responsibility |
| :--- | :--- |
| `tools/video/corpus_builder.py` | Fans queries out across stock source adapters, downloads candidates, extracts OpenCV thumbnails, computes motion scores, and embeds via CLIP `[tools/video/corpus_builder.py:1-53]()`. |
| `lib/corpus.py` | Owns `ClipRecord` schema, append-only JSONL indices, memory-mapped NumPy embedding stacks (`embeddings.npy`, `tag_embeddings.npy`), and k-NN or text-ranking query logic `[lib/corpus.py:44-88]()`. |
| `tools/video/stock_sources/pond5_pd.py` | Wraps Pond5's public domain historical/archival API (WWI/WWII, early cinema, space launches) behind the unified `StockSource` protocol `[tools/video/stock_sources/pond5_pd.py:1-19]()`. |

### Dual Acquisition Paths for Assets

1. **Standard Path (Corpus + CLIP Retrieval):**
   - Builds a dense project corpus (`corpus_builder`) fanning out across Pexels, Pixabay Video, Coverr, Mixkit, Archive.org, NARA, Library of Congress, Pond5 PD, Videvo, NASA, ESA, JAXA, NOAA, Wikimedia, and Unsplash `[skills/pipelines/documentary-montage/asset-director.md:8-14]`.
   - Runs CLIP semantic retrieval against the corpus index using slot descriptions (`clip_search`) to rank and assign winning clips per slot `[skills/pipelines/documentary-montage/asset-director.md:15-19]`.

2. **Fast Path (Direct Search):**
   - Bypasses embedding arrays and `.npy` generation via `direct_clip_search` to download 2–3 candidate clips per query directly into project subfolders `[skills/pipelines/documentary-montage/asset-director.md:21-25]`.
   - Used for act-by-act production under 30 slots per act where manual or sub-agent thumbnail inspection speeds up iteration `[skills/pipelines/documentary-montage/asset-director.md:31-37]`.

---

## 3. Cinematic Pipeline & Executive Producer Orchestration

The cinematic pipeline (`pipeline_defs/cinematic.yaml`) handles mood-led trailers, brand films, montages, and explicit 3D-world fly-throughs. It enforces rigorous emotional pacing, color consistency, and audio dynamics governed by an Executive Producer model `[pipeline_defs/cinematic.yaml:1-10]()`.

### Code Entity to System Architecture Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Executive Producer Orchestration"]
        B["Asset Director Generation Review"]
        C["Compose Director Runtime Selection"]
    end

    subgraph "Code Entity Space"
        D["pipeline_defs/cinematic.yaml\n(orchestration mode: executive-producer)"]
        E["skills/pipelines/cinematic/asset-director.md\n(3-step self-review, 5-aspect breakdown)"]
        F["skills/pipelines/cinematic/compose-director.md\n(Remotion vs HyperFrames vs FFmpeg routing)"]
        G["tools/tool_registry.py\n(registry.get('video_compose'))"]
    end

    A --> D
    B --> E
    C --> F
    F --> G

    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
    style F fill:#none,stroke:#000,stroke-width:1px
    style G fill:#none,stroke:#000,stroke-width:1px
```
*Sources: `pipeline_defs/cinematic.yaml:24-31`, `skills/pipelines/cinematic/asset-director.md:120-130`, `skills/pipelines/cinematic/compose-director.md:7-18`*

### Stage Breakdown in `cinematic.yaml`

| Stage Name | Responsible Skill | Required Artifacts In | Produces | Key Review Focus |
| :--- | :--- | :--- | :--- | :--- |
| **`research`** | `pipelines/cinematic/research-director` | none (Web search) | `research_brief` | At least 3 distinct cinematic directions; substantive sound/music direction `[pipeline_defs/cinematic.yaml:61-78]` |
| **`proposal`** | `pipelines/cinematic/proposal-director` | `research_brief` | `proposal_packet`, `decision_log` | Explicit delivery promise, motion-required flag, selected renderer family `[pipeline_defs/cinematic.yaml:79-103]` |
| **`script`** | `pipelines/cinematic/script-director` | `proposal_packet` | `script` | Beat map escalation; sparse and purposeful dialogue/title-card usage `[pipeline_defs/cinematic.yaml:115-136]` |
| **`scene_plan`** | `pipelines/cinematic/scene-director` | `script` | `scene_plan` | Hero frames and reveal moments defined; source-led scenes prioritized `[pipeline_defs/cinematic.yaml:137-160]` |
| **`assets`** | `pipelines/cinematic/asset-director` | `scene_plan` | `asset_manifest` | Motion-required beats use real video clips; music plan matches beat map `[pipeline_defs/cinematic.yaml:161-205]` |

---

## 4. Composition Runtimes & Governance Rules

Both documentary montage and cinematic pipelines rely on strict runtime routing and enforcement to prevent silent degradation of rendering quality.

### Runtime Routing & Governance Contracts

| Pipeline | Permitted Runtimes | Enforcement & Restrictions |
| :--- | :--- | :--- |
| **Documentary Montage** | `remotion` (Mandatory) | HyperFrames is deferred for this pipeline in Phase 1 because the ProRes 4444 alpha end-tag overlay stack depends directly on Remotion's `CinematicRenderer` components `[skills/pipelines/documentary-montage/compose-director.md:12-18]`. |
| **Cinematic** | `remotion`, `hyperframes`, `ffmpeg` | Routed via `edit_decisions.render_runtime`. `delivery_promise.motion_required=true` makes the locked runtime a binding commitment; silent fallback to FFmpeg still-image Ken Burns is a critical governance violation `[skills/pipelines/cinematic/compose-director.md:7-37]`. |

### Preflight Diagnostics and Remotion Validation

Before executing renders in compose stages, agents execute runtime verification to ensure composition engines are registered and active:

```python
from tools.tool_registry import registry
registry.discover()
info = registry.get('video_compose').get_info()
print('Render engines:', info.get('render_engines'))
print('Remotion note:', info.get('remotion_note'))
```
*Sources: `skills/pipelines/cinematic/compose-director.md:64-70`*

---

## 5. Asset Generation & Pre-Prompt Quality Control

When generating support clips, title assets, or hero frames, asset directors apply a strict pre/post self-review protocol modeled on the CHAI oversight framework (`skills/pipelines/cinematic/asset-director.md`).

### The 5-Aspect Breakdown Checklist

Before sending any prompt to image or video generation tools, agents evaluate prompts across five dimensions:
1. **Subject** — Core entities present in the frame.
2. **Subject Motion** — Dynamic movement or kinetic behavior of the subject.
3. **Scene** — Environmental context, background setting, and architecture.
4. **Spatial Framing** — Composition, lens perspective, angle, and depth of field.
5. **Camera** — Motion dynamics of the recording device (pan, tilt, track, static).

---

## 6. End-Tag Architecture & Overlay Compositing

Documentary montage films conclude with a philosophical end-tag rendered through Remotion components (`remotion-composer/src/components/EndTag.tsx`) `[skills/pipelines/documentary-montage/idea-director.md:104-108]`.

### End-Tag Modes

| Mode | Implementation Mechanism | Visual Behavior |
| :--- | :--- | :--- |
| **`overlay` (Default)** | ProRes 4444 with alpha channel rendered via Remotion, then composited onto final body footage using the FFmpeg overlay filter `[skills/pipelines/documentary-montage/idea-director.md:110-146]`. | Text fades in over the last several seconds of live body footage, aligning the video's exit fade with the typography fade. |
| **`concat`** | Opaque MP4 rendered independently and appended directly after the body timeline via FFmpeg concatenation `[skills/pipelines/documentary-montage/idea-director.md:147-148]`. | Standalone black card displayed after body video completes. Total output duration equals body plus tag duration. |

---

## Sources
- `skills/pipelines/documentary-montage/asset-director.md`
- `tools/video/corpus_builder.py`
- `skills/pipelines/documentary-montage/scene-director.md`
- `pipeline_defs/cinematic.yaml`
- `skills/pipelines/cinematic/compose-director.md`
- `pipeline_defs/documentary-montage.yaml`
- `skills/pipelines/cinematic/asset-director.md`
- `skills/pipelines/documentary-montage/idea-director.md`
- `tools/video/stock_sources/pond5_pd.py`
- `skills/pipelines/documentary-montage/edit-director.md`
- `skills/pipelines/documentary-montage/compose-director.md`
- `lib/corpus.py`

---

# Page: Talking-Head, Screen-Demo & Character Animation Pipelines

# Talking-Head, Screen-Demo & Character Animation Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [lib/verify_scene_pacing.py](lib/verify_scene_pacing.py)
- [pipeline_defs/character-animation.yaml](pipeline_defs/character-animation.yaml)
- [pipeline_defs/screen-demo.yaml](pipeline_defs/screen-demo.yaml)
- [pipeline_defs/talking-head.yaml](pipeline_defs/talking-head.yaml)
- [remotion-composer/src/components/ProviderChip.tsx](remotion-composer/src/components/ProviderChip.tsx)
- [remotion-composer/src/components/TerminalScene.tsx](remotion-composer/src/components/TerminalScene.tsx)
- [schemas/artifacts/decision_log.schema.json](schemas/artifacts/decision_log.schema.json)
- [schemas/artifacts/final_review.schema.json](schemas/artifacts/final_review.schema.json)
- [scripts/scaffold_atelier_project.py](scripts/scaffold_atelier_project.py)
- [skills/pipelines/character-animation/asset-director.md](skills/pipelines/character-animation/asset-director.md)
- [skills/pipelines/character-animation/proposal-director.md](skills/pipelines/character-animation/proposal-director.md)
- [skills/pipelines/character-animation/publish-director.md](skills/pipelines/character-animation/publish-director.md)
- [skills/pipelines/character-animation/scene-director.md](skills/pipelines/character-animation/scene-director.md)
- [skills/pipelines/character-animation/script-director.md](skills/pipelines/character-animation/script-director.md)
- [skills/pipelines/screen-demo/asset-director.md](skills/pipelines/screen-demo/asset-director.md)
- [skills/pipelines/talking-head/asset-director.md](skills/pipelines/talking-head/asset-director.md)
- [skills/pipelines/talking-head/compose-director.md](skills/pipelines/talking-head/compose-director.md)
- [skills/pipelines/talking-head/edit-director.md](skills/pipelines/talking-head/edit-director.md)
- [skills/pipelines/talking-head/scene-director.md](skills/pipelines/talking-head/scene-director.md)
- [tests/contracts/test_character_animation_pipeline.py](tests/contracts/test_character_animation_pipeline.py)
- [tests/contracts/test_skill_execute_examples.py](tests/contracts/test_skill_execute_examples.py)
- [tests/lib/test_decision_log_approval_policy.py](tests/lib/test_decision_log_approval_policy.py)
- [tests/lib/test_terminal_frame_pacing.py](tests/lib/test_terminal_frame_pacing.py)
- [tools/analysis/face_tracker.py](tools/analysis/face_tracker.py)
- [tools/analysis/video_analyzer.py](tools/analysis/video_analyzer.py)
- [tools/analysis/visual_qa.py](tools/analysis/visual_qa.py)
- [tools/character/character_animation.py](tools/character/character_animation.py)

</details>



This page details the implementation, data flow, and orchestration patterns for three specialized OpenMontage production pipelines: **Talking-Head**, **Screen-Demo**, and **Character Animation**. These pipelines bridge natural language agent skills with deterministic Python tool execution contracts, validation schemas, and Remotion/FFmpeg render runtimes.

---

## 1. Talking-Head Pipeline: Asset & Compose Directors

The talking-head pipeline transforms raw speaker footage into a polished video by applying enhancement chains, extracting transcripts, generating subtitles, and overlaying rich visual components (charts, stats, callouts) while respecting speaker safe zones.

### Asset and Compose Stage Orchestration

The asset director (`skills/pipelines/talking-head/asset-director.md`) and compose director (`skills/pipelines/talking-head/compose-director.md`) manage asset generation and final rendering. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        AD["AssetDirector Skill"] -->|produces| AM["Asset Manifest"]
        CD["ComposeDirector Skill"] -->|reads| AM
    end

    subgraph "Code Entity Space"
        AM -->|validated by| VAM["schemas/artifacts/asset_manifest.schema.json"]
        CD -->|invokes| VC["tools.video.video_compose:VideoCompose"]
        CD -->|invokes| AMX["tools.audio.audio_mixer:AudioMixer"]
        CD -->|invokes| SC["tools.audio.silence_cutter:SilenceCutter"]
        VC -->|renders via| RC["remotion-composer/src/Explainer.tsx"]
    end

    style AD fill:none,stroke:#000,stroke-width:1px
    style CD fill:none,stroke:#000,stroke-width:1px
    style VC fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Talking-Head Asset and Compose Pipeline Architecture bridging natural language skills to Python tools and Remotion render targets.*

**Sources:** `skills/pipelines/talking-head/asset-director.md:1-164]`, `skills/pipelines/talking-head/compose-director.md:1-158]`

### Enhancement Chain and Overlays
The compose director enforces a strict enhancement sequence:
1. **Silence Detection**: Runs `silence_cutter` in mark mode (`skills/pipelines/talking-head/compose-director.md:30-38`) to identify dead spots > 0.5s.
2. **Face & Eye Enhancement**: Applies standard enhancement presets and subtle eye brightening (`skills/pipelines/talking-head/compose-director.md:69-83`).
3. **Auto-Reframe**: Centers the speaker using `auto_reframe` for portrait/landscape targets (`skills/pipelines/talking-head/compose-director.md:111-121`).
4. **Remotion Captions**: Word-by-word karaoke captions (`skills/pipelines/talking-head/compose-director.md:156-158`) mapped via `remotion_caption_burn`.

Overlays (stat cards, comparisons, KPI grids) are planned by the scene director (`skills/pipelines/talking-head/scene-director.md:65-82`) and mapped to Remotion components with precise dimension checks (e.g., `comparison` requires 900px+ width, falling back to sequential `stat_card` elements in 720px portrait mode).

**Sources:** `skills/pipelines/talking-head/compose-director.md:1-158]`, `skills/pipelines/talking-head/scene-director.md:1-127]`

---

## 2. Screen-Demo Pipeline & Frame-Accurate Pacing

The screen-demo pipeline (`pipeline_defs/screen-demo.yaml`) supports two production modes: **Real Capture** (OS screen recordings via `screen_recorder`) and **Synthetic Terminal** (`TerminalScene` Remotion animations driven by text scripts).

### Frame-Accurate Pacing Verification

For synthetic terminal demos, OpenMontage ensures narration cues align precisely with visible keystrokes and outputs using `lib/verify_scene_pacing.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        SD["ScreenDemo Executive Producer"] -->|defines| TS["Terminal Steps List"]
        NC["Narration Cues"] -->|timestamps| AL["Alignment Validator"]
    end

    subgraph "Code Entity Space"
        TS -->|parsed by| SDUR["lib/verify_scene_pacing:step_duration"]
        SDUR -->|simulates frame math| TRACE["lib/verify_scene_pacing:trace"]
        TRACE -->|compares with| ALC["lib/verify_scene_pacing:assert_alignment"]
        ALC -->|raises error on mismatch| ERR["AssertionError"]
    end

    style SD fill:none,stroke:#000,stroke-width:1px
    style TRACE fill:none,stroke:#000,stroke-width:1px
    style ALC fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Screen-Demo Pacing Verification Architecture mapping script execution steps to frame-accurate timing.*

The core step duration and alignment calculation functions are defined in `lib/verify_scene_pacing.py`:
- `step_duration(step, fps)` computes frame-accurate durations for `cmd`, `out`, `pause`, and non-blocking `pill` overlays [lib/verify_scene_pacing.py:33-54] using UTF-16 code unit lengths for JavaScript text typing simulation.
- `assert_alignment(...)` validates that every narration cue has a visual landmark within a specified `tolerance` (default 1.0s) and checks for step overflow/underfill [lib/verify_scene_pacing.py:87-136].

**Sources:** `pipeline_defs/screen-demo.yaml:1-204]`, `lib/verify_scene_pacing.py:1-139]`

---

## 3. Character Animation Rigging, Pose & QA Pipeline

The local character animation pipeline (`pipeline_defs/character-animation.yaml`) utilizes deterministic Python contract tools in `tools/character/character_animation.py` to generate structured specs, SVG rigs, pose libraries, and action timelines.

### Character Animation Tooling Architecture

```mermaid
graph TD
    subgraph "Pipeline Manifest & Skills"
        MANIFEST["pipeline_defs/character-animation.yaml"] -->|orchestrates| PROPO["skills/pipelines/character-animation/proposal-director.md"]
    end

    subgraph "Character Contract Tools"
        CSG["tools.character.character_animation:CharacterSpecGenerator"] -->|produces| CD["character_design"]
        SRB["tools.character.character_animation:SvgRigBuilder"] -->|produces| RP["rig_plan"]
        PLB["tools.character.character_animation:PoseLibraryBuilder"] -->|produces| PL["pose_library"]
        ATC["tools.character.character_animation:ActionTimelineCompiler"] -->|produces| AT["action_timeline"]
        CRR["tools.character.character_animation:CharacterRigRenderer"] -->|renders preview| PREV["HTML/MP4 Preview"]
        CAR["tools.character.character_animation:CharacterAnimationReviewer"] -->|validates| QA["character_qa_report"]
    end

    CD --> SRB
    RP --> PLB
    PL --> ATC
    AT --> CRR
    CRR --> CAR

    style CSG fill:none,stroke:#000,stroke-width:1px
    style SRB fill:none,stroke:#000,stroke-width:1px
    style CAR fill:none,stroke:#000,stroke-width:1px
```
*Diagram 3: Character Animation tool execution pipeline from spec generation to QA reporting.*

### Key Classes and Artifacts
- `CharacterSpecGenerator`: Converts raw descriptions into structured `character_design` JSON artifacts [tools/character/character_animation.py:110-176].
- `SvgRigBuilder`: Constructs anatomical rig nodes (head, torso, limbs) in structured JSON [tools/character/character_animation.py:180-250].
- `PoseLibraryBuilder`: Compiles static emotional and action poses into a reuse library [tools/character/character_animation.py:255-320].
- `ActionTimelineCompiler`: Maps scene plan character actions to deterministic frame timelines [tools/character/character_animation.py:325-410].
- `CharacterAnimationReviewer`: Executes automated checks on output validity, returning a `character_qa_report` with status and issue logs [tests/contracts/test_character_animation_pipeline.py:174-198].

**Sources:** `tools/character/character_animation.py:1-410]`, `tests/contracts/test_character_animation_pipeline.py:1-198]`, `pipeline_defs/character-animation.yaml:1-60]`

---

## 4. Scaffolding Scripts & Atelier Bespoke Runtimes

When templated components are insufficient, agents scaffold project-local bespoke (atelier) Remotion compositions using `scripts/scaffold_atelier_project.py`.

### Scaffolding Layout and Engine Plumbing
The scaffolding script sets up project directories without injecting creative content, forcing agents to author scenes from scratch per `skills/meta/bespoke-composition.md`:
- `index.tsx`: Registers root component [scripts/scaffold_atelier_project.py:66-71].
- `Root.tsx`: Configures single composition and metadata calculation [scripts/scaffold_atelier_project.py:74-90].
- `Composition.tsx`: Provides a blank scene with strict isolation rules preventing imports from the global stock registry [scripts/scaffold_atelier_project.py:93-131].
- `art-direction.md`: Acts as a divergence engine enforcing a unique palette, type personality, motion character, and signature device before coding [scripts/scaffold_atelier_project.py:134-169].

**Sources:** `scripts/scaffold_atelier_project.py:1-180]`

---

# Page: State, Artifacts & Schemas

# State, Artifacts & Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/backlot/board-live.png](docs/images/backlot/board-live.png)
- [docs/images/backlot/library.png](docs/images/backlot/library.png)
- [docs/images/backlot/script-gate.png](docs/images/backlot/script-gate.png)
- [docs/images/backlot/storyboard.png](docs/images/backlot/storyboard.png)
- [lib/checkpoint.py](lib/checkpoint.py)
- [lib/paths.py](lib/paths.py)
- [remotion-composer/src/TalkingHead.tsx](remotion-composer/src/TalkingHead.tsx)
- [remotion-composer/src/cinematic/types.ts](remotion-composer/src/cinematic/types.ts)
- [remotion-composer/src/components/CaptionOverlay.tsx](remotion-composer/src/components/CaptionOverlay.tsx)
- [schemas/artifacts/edit_decisions.schema.json](schemas/artifacts/edit_decisions.schema.json)
- [scripts/atelier_snapshots.py](scripts/atelier_snapshots.py)
- [scripts/backlot_screenshot_stage.py](scripts/backlot_screenshot_stage.py)
- [skills/meta/checkpoint-protocol.md](skills/meta/checkpoint-protocol.md)
- [tests/contracts/test_backlot_contract.py](tests/contracts/test_backlot_contract.py)
- [tests/contracts/test_caption_rtl_direction_contract.py](tests/contracts/test_caption_rtl_direction_contract.py)
- [tests/contracts/test_phase0_contracts.py](tests/contracts/test_phase0_contracts.py)
- [tests/lib/test_checkpoint_decision_validation.py](tests/lib/test_checkpoint_decision_validation.py)
- [tests/lib/test_checkpoint_noncanonical_stage.py](tests/lib/test_checkpoint_noncanonical_stage.py)
- [tests/lib/test_checkpoint_resume_identity.py](tests/lib/test_checkpoint_resume_identity.py)

</details>



## Purpose and Scope
This page covers the persistence, validation, and state management core of OpenMontage. It details how pipeline runs are initialized via `lib/checkpoint.py` [lib/checkpoint.py:1-5](), how stage checkpoints are written, validated, and archived into history, how artifact JSON schemas under `schemas/artifacts/` [lib/checkpoint.py:17-17]() enforce structural compliance, how decisions are tracked via audit logs, and how telemetry and tool events are captured in `events.jsonl`.

---

## 1. Project Initialization & Path Management
OpenMontage projects are rooted in a deterministic directory structure coordinated by path helpers and project initialization functions. The canonical project directory is resolved via `lib/paths.py` through `PROJECTS_DIR` [lib/checkpoint.py:88-88](). 

When starting a new production run, `init_project()` creates the working directory, populates project metadata, and drops a `project.json` marker (`PROJECT_MARKER_FILENAME`) [lib/checkpoint.py:90-90]() which is monitored by the Backlot living storyboard interface.

```mermaid
graph TD
    A["NaturalLanguageStart"] --> B["init_project()"]
    B --> C["PROJECTS_DIR / project_id"]
    C --> D["project.json (PROJECT_MARKER_FILENAME)"]
    C --> E["history/ (HISTORY_DIRNAME)"]
    
    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Project Initialization Space bridging initialization triggers to file entities.*

**Sources:** `lib/checkpoint.py` [lib/checkpoint.py:84-93](), `lib/paths.py`

---

## 2. Checkpoint Engine & Stage State Machine
The checkpoint engine (`lib/checkpoint.py`) handles pipeline state persistence [lib/checkpoint.py:1-5](). Each execution stage progresses through states: `in_progress`, `awaiting_human`, and `completed`.

Key functions governing this lifecycle include:
- `write_checkpoint()`: Writes or updates checkpoint JSON files, runs artifact validation, enforces human-approval gates, and archives superseded checkpoints into the `history/` directory (`HISTORY_DIRNAME`) [lib/checkpoint.py:91-91]().
- `read_checkpoint()`: Retrieves the current checkpoint state for a given project and stage.
- `validate_checkpoint()`: Validates checkpoint structure and canonical artifact payloads against JSON schemas.
- `_validate_artifacts_for_stage()`: Ensures that canonical stage artifacts (e.g., `research_brief`, `proposal_packet`, `script`, `scene_plan`, `asset_manifest`, `edit_decisions`, `render_report`, `publish_log`) are present when a stage completes or awaits human review [lib/checkpoint.py:30-40, 124-143]().

```mermaid
graph TD
    Call["write_checkpoint()"] --> Val["validate_checkpoint()"]
    Val --> ArtVal["_validate_artifacts_for_stage()"]
    ArtVal --> CheckGate{"Status Completed / Gated?"}
    CheckGate -- Yes --> GateCheck["Verify human_approved=True"]
    GateCheck -- Fail --> Raise["Raise CheckpointValidationError"]
    CheckGate -- Pass --> Archive["Archive Superseded to history/"]
    Archive --> Write["Write checkpoint_<stage>.json"]
    
    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Checkpoint Validation and Persistence Flow.*

**Sources:** `lib/checkpoint.py` [lib/checkpoint.py:1-176](), `tests/contracts/test_backlot_contract.py` [tests/contracts/test_backlot_contract.py:1-128]()

---

## 3. Artifact JSON Schemas & Validation
Artifacts produced during pipeline stages are strictly validated against JSON schemas stored in `schemas/artifacts/`. 

The core mapping between pipeline stages and their canonical artifacts is defined in `CANONICAL_STAGE_ARTIFACTS`:
- `research` $\rightarrow$ `research_brief` [lib/checkpoint.py:31-31]()
- `proposal` $\rightarrow$ `proposal_packet` [lib/checkpoint.py:32-32]()
- `idea` $\rightarrow$ `brief` [lib/checkpoint.py:33-33]()
- `script` $\rightarrow$ `script` [lib/checkpoint.py:34-34]()
- `scene_plan` $\rightarrow$ `scene_plan` [lib/checkpoint.py:35-35]()
- `assets` $\rightarrow$ `asset_manifest` [lib/checkpoint.py:36-36]()
- `edit` $\rightarrow$ `edit_decisions` [lib/checkpoint.py:37-37]()
- `compose` $\rightarrow$ `render_report` [lib/checkpoint.py:38-38]()
- `publish` $\rightarrow$ `publish_log` [lib/checkpoint.py:39-39]()

For instance, the `edit_decisions` artifact schema (`schemas/artifacts/edit_decisions.schema.json`) enforces structural requirements on cuts, layer positioning, audio ducking, and subtitle configuration [schemas/artifacts/edit_decisions.schema.json:1-172](). During `write_checkpoint()`, `validate_artifact()` iterates over embedded artifacts and raises `CheckpointValidationError` if payloads violate schema constraints [lib/checkpoint.py:159-172]().

**Sources:** `lib/checkpoint.py` [lib/checkpoint.py:30-40, 159-172](), `schemas/artifacts/edit_decisions.schema.json` [schemas/artifacts/edit_decisions.schema.json:1-177]()

---

## 4. Decision Log & Audit Trails
To maintain transparent governance, major architectural and editorial choices (such as provider routing, parameter selection, and fallback behaviors) are recorded in a project-scoped `decision_log.json` file. 

The decision log mechanism guarantees transactional atomicity: if a stage write fails checkpoint validation, any uncommitted decisions are rejected and will not corrupt the accepted decision history [tests/lib/test_checkpoint_decision_validation.py:29-43]().

**Sources:** `tests/lib/test_checkpoint_decision_validation.py` [tests/lib/test_checkpoint_decision_validation.py:1-57]()

---

## 5. Event Stream (`events.jsonl`)
Project execution emits structured line-delimited JSON events into `events.jsonl`. Managed via `lib/events.py`, these logs capture telemetry, tool execution traces, and state transitions.

Key helper functions:
- `emit_event()`: Writes structured event payloads to the active project's event log.
- `read_events()`: Parses and retrieves event sequences for auditing and UI streaming.
- `infer_project_dir()`: Automatically resolves the target project path based on execution context.

**Sources:** `tests/contracts/test_backlot_contract.py` [tests/contracts/test_backlot_contract.py:19-20]()

---

# Page: Governance: Cost, Caching & Quality Gates

# Governance: Cost, Caching & Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/asset_cache.py](lib/asset_cache.py)
- [lib/delivery_promise.py](lib/delivery_promise.py)
- [lib/playbook_generator.py](lib/playbook_generator.py)
- [lib/scoring.py](lib/scoring.py)
- [lib/shot_prompt_builder.py](lib/shot_prompt_builder.py)
- [lib/slideshow_risk.py](lib/slideshow_risk.py)
- [lib/source_media_review.py](lib/source_media_review.py)
- [lib/variation_checker.py](lib/variation_checker.py)
- [skills/creative/video-gen-prompting.md](skills/creative/video-gen-prompting.md)
- [tests/backlot/test_parallel_generation.py](tests/backlot/test_parallel_generation.py)
- [tests/lib/test_asset_cache.py](tests/lib/test_asset_cache.py)
- [tests/lib/test_slideshow_risk_cinematic_movement.py](tests/lib/test_slideshow_risk_cinematic_movement.py)
- [tests/lib/test_source_media_review_real_media.py](tests/lib/test_source_media_review_real_media.py)
- [tests/lib/test_variation_checker_runs.py](tests/lib/test_variation_checker_runs.py)
- [tests/tools/test_asset_cache_dry_run.py](tests/tools/test_asset_cache_dry_run.py)
- [tests/tools/test_asset_cache_output_references.py](tests/tools/test_asset_cache_output_references.py)
- [tests/tools/test_base_tool_cache.py](tests/tools/test_base_tool_cache.py)
- [tests/tools/test_base_tool_cache_formats.py](tests/tools/test_base_tool_cache_formats.py)
- [tests/tools/test_base_tool_dependencies.py](tests/tools/test_base_tool_dependencies.py)
- [tests/tools/test_cost_tracker_governance.py](tests/tools/test_cost_tracker_governance.py)
- [tests/tools/test_delivery_promise.py](tests/tools/test_delivery_promise.py)
- [tests/tools/test_scene_detect_lavfi_escape.py](tests/tools/test_scene_detect_lavfi_escape.py)
- [tests/tools/test_scoring.py](tests/tools/test_scoring.py)
- [tests/tools/test_unicode_tokenizers.py](tests/tools/test_unicode_tokenizers.py)
- [tools/analysis/scene_detect.py](tools/analysis/scene_detect.py)
- [tools/base_tool.py](tools/base_tool.py)
- [tools/cost_tracker.py](tools/cost_tracker.py)

</details>



## Purpose and Scope
This page details OpenMontage's production governance systems. These subsystems protect execution runs from unexpected financial spend, eliminate duplicate paid generation via content-addressed caching, evaluate provider fitness through multi-dimensional scoring, and enforce quality barriers (slideshow risk, source media review, and variation checks) before rendering assets into final video streams.

---

## 1. Cost Governance & Budget Lifecycle

Financial governance is orchestrated by `CostTracker` in `tools/cost_tracker.py`, ensuring that every paid operation undergoes estimation, reservation, execution, and reconciliation. The tracker interacts with `BudgetMode` configurations (`warn`, `cap`, `observe`) defined in `lib/config_model.py`.

### Budget Lifecycle Operations
The budget lifecycle follows a strict state machine implemented across four primary methods in `tools/cost_tracker.py`:

1. **`estimate(tool, operation, estimated_usd)`**: Records an anticipated cost entry with status `estimated` and returns an entry `id` [tools/cost_tracker.py:101-115]().
2. **`reserve(entry_id)`**: Transitions an entry to `reserved` and holds back funds. This method enforces single-action approval thresholds (`single_action_approval_usd`) and new paid tool approvals (`require_approval_for_new_paid_tool`). In `CAP` mode, exceeding usable budget raises `BudgetExceededError`. In `WARN` mode, a warning flag is attached [tools/cost_tracker.py:117-158]().
3. **`reconcile(entry_id, actual_usd, success)`**: Finalizes a reserved entry into `completed` or `failed` based on actual spend reported by the tool execution [tools/cost_tracker.py:165-173]().
4. **`refund(entry_id)`**: Cancels a reserved entry without executing, returning funds to the pool [tools/cost_tracker.py:175-182]().

```mermaid
graph TD
    sub5["Code Entity Space: tools/cost_tracker.py"]
    sub5 --> A["CostTracker.estimate()"]
    A -->|"Status: estimated"| B["CostTracker.reserve()"]
    B -->|"Check: BudgetMode / Approval"| C{"Valid?"}
    C -->|Yes| D["Status: reserved"]
    C -->|No| E["BudgetExceededError / ApprovalRequiredError"]
    D --> F["Tool Execution"]
    F --> G["CostTracker.reconcile()"]
    G -->|"Status: completed / failed"| H["Cost Log Persisted"]
    D -->|"Abort"| I["CostTracker.refund()"]
    I -->|"Status: refunded"| H
```
*Figure 1: Cost Lifecycle State Machine mapping natural language execution phases to `tools/cost_tracker.py` code entities.*

Sources: `tools/cost_tracker.py:40-183`, `tests/tools/test_cost_tracker_governance.py:15-87`

---

## 2. Content-Addressed Asset Caching

OpenMontage avoids paying twice for identical generative calls using `AssetCache` in `lib/asset_cache.py`. Because paid generators (`flux_image`, `kling_video`, etc.) depend on specific input parameters, caching is keyed by *content hash* rather than output file path.

### Keying & Eligibility
* **Determinism**: Deterministic tools are always eligible; seeded tools are eligible only when an explicit seed is pinned in inputs (unpinned random seeds are treated as stochastic and are never cached) [lib/asset_cache.py:23-27]().
* **Idempotency Fields**: The cache key incorporates tool identity, tool version, model name, seed, and declared idempotency fields from `BaseTool`.
* **Manifest & Eviction**: Metadata is stored in a JSONL manifest (`AssetCacheEntry`) and rewritten atomically. LRU eviction triggers when the cache directory exceeds `OPENMONTAGE_ASSET_CACHE_MAX_GB` (default: 20 GB) [lib/asset_cache.py:29-50]().

```mermaid
graph TD
    sub6["Code Entity Space: lib/asset_cache.py & tools/base_tool.py"]
    sub6 --> A["BaseTool.cache_key()"]
    A --> B["AssetCache.try_restore()"]
    B --> C{"Cache Hit?"}
    C -->|Yes| D["Copy Cached Blob to Output Path"]
    D --> E["Return Cached ToolResult & Save Cost"]
    C -->|No| F["Execute Live Tool Call"]
    F --> G["AssetCache.store()"]
    G --> H["Write Immutable Blob & Append JSONL Entry"]
```
*Figure 2: Content-Addressed Asset Cache Resolution bridging execution checks to `lib/asset_cache.py` functions.*

Sources: `lib/asset_cache.py:1-171`, `tests/lib/test_asset_cache.py:1-190`

---

## 3. Multi-Dimensional Scoring Engine

To eliminate naive "first available provider" selection, `lib/scoring.py` evaluates providers and production paths across weighted criteria.

### Scoring Classes
* **`ProviderScore`**: Evaluates a single tool adapter across `task_fit` (30%), `output_quality` (20%), `control` (15%), `reliability` (15%), `cost_efficiency` (10%), `latency` (5%), and `continuity` (5%) [lib/scoring.py:23-46]().
* **`ProductionPathScore`**: Evaluates an entire pipeline path across `delivery_fit` (25%), `quality_fit` (20%), `capability_confidence` (15%), `fallback_integrity` (10%), `budget_fit` (10%), `speed_fit` (8%), `controllability` (7%), and `consistency_fit` (5%) [lib/scoring.py:80-104]().

Text matching utilizes tokenization (`_tokenize_text`) and synonym clustering (`_SYNONYM_CLUSTERS`) to match semantic intent (e.g., matching "cinematic" with "film" or "movie") [lib/scoring.py:117-151]().

Sources: `lib/scoring.py:1-203`

---

## 4. Quality Gates & Risk Evaluators

Before composition begins, plans pass through specialized quality and risk evaluators to guarantee output standard.

### Slideshow Risk Scorer (`lib/slideshow_risk.py`)
Analyzes scene plans across 6 dimensions on a 0–5 scale (lower is better):
1. **`repetition`**: Repeated layouts, types, or text descriptions.
2. **`decorative_visuals`**: Scenes lacking an explicit information or narrative role.
3. **`weak_motion`**: Camera movement applied without narrative intent.
4. **`weak_shot_intent`**: Missing explicit framing or reveal rhythm.
5. **`typography_overreliance`**: Excessive text-first framing.
6. **`unsupported_cinematic_claims`**: Cinematic labels assigned without structural backing.

Verdicts: `< 2.0` (`strong`), `< 3.0` (`acceptable`), `< 4.0` (`revise`), `>= 4.0` (`fail` — execution halts) [lib/slideshow_risk.py:26-82]().

### Source Media Review (`lib/source_media_review.py`)
When user-supplied media files are present, `lib/source_media_review.py` enforces a mandatory inspection stage before planning. It invokes `audio_probe`, `frame_sampler`, `scene_detect`, and direct `ffprobe` commands to extract technical metadata (resolution, fps, codecs, channels) and surface quality risks (low resolution, mono audio, short clip duration) [lib/source_media_review.py:1-136](). Scene boundary detection is handled by `tools/analysis/scene_detect.py`, which supports PySceneDetect with an FFmpeg fallback, including input escaping via `_escape_lavfi_movie_path` [tools/analysis/scene_detect.py:26-199]().

Sources: `lib/slideshow_risk.py:1-187`, `lib/source_media_review.py:1-155`, `tools/analysis/scene_detect.py:26-199`

---

# Page: Provider & Tool Inventory

# Provider & Tool Inventory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/tools/test_explicit_route_open_model.py](tests/tools/test_explicit_route_open_model.py)
- [tests/tools/test_image_selector_hooks.py](tests/tools/test_image_selector_hooks.py)
- [tests/tools/test_piper_routing_consolidation.py](tests/tools/test_piper_routing_consolidation.py)
- [tests/tools/test_piper_tts.py](tests/tools/test_piper_tts.py)
- [tests/tools/test_seedream_image.py](tests/tools/test_seedream_image.py)
- [tests/tools/test_video_selector_routing.py](tests/tools/test_video_selector_routing.py)
- [tools/audio/piper_tts.py](tools/audio/piper_tts.py)
- [tools/graphics/image_selector.py](tools/graphics/image_selector.py)
- [tools/graphics/seedream_image.py](tools/graphics/seedream_image.py)
- [tools/provider_routing.py](tools/provider_routing.py)
- [tools/video/video_selector.py](tools/video/video_selector.py)

</details>



## Purpose & Scope
This page provides a high-level overview of the `tools/` package within OpenMontage. The package houses capability selectors, provider adapters (cloud APIs and local backends), and distinct capability families (video, graphics, audio, stock media, editing, and enhancement). As a PARENT page, this document outlines the overarching architecture of provider routing and tool discovery; for deep implementation details, refer to the respective child pages linked throughout.

Sources: [tools/video/video_selector.py:1-6](), [tools/graphics/image_selector.py:1-5]()

---

## 3.1 Selectors & Provider Routing

Capability selectors (`VideoSelector`, `ImageSelector`, `tts_selector`, and `screen_capture_selector`) dynamically route production requests between generative cloud APIs, local runtimes, and stock corpora. Provider discovery is automatic via the tool registry (`BaseTool` subclass scanning), requiring no manual selector modifications when adding new providers [tools/video/video_selector.py:1-6](), [tools/graphics/image_selector.py:1-5](). 

Routing relies on explicit constraint filtering (`filter_explicit_route`), weighted scoring, and a preferred-provider score-gap gate (`PREFERRED_PROVIDER_GAP = 0.15`) that honors user preferences unless a preferred provider falls drastically below top-ranked alternatives [tools/video/video_selector.py:44-101](), [tools/provider_routing.py:6-89]().

```mermaid
graph TD
    sub0["Natural Language Space"]
    NL1["User Prompt & Preferences"] --> NL2["Operation & Constraints"]
    
    sub1["Code Entity Space"]
    NL2 --> TS["VideoSelector / ImageSelector"]
    TS --> FER["filter_explicit_route(inputs, candidates)"]
    FER --> SR["lib.scoring.rank_providers"]
    SR --> TR["ToolResult / Selected BaseTool"]
    
    style NL1 fill:none,stroke:#333,stroke-width:2px
    style TS fill:none,stroke:#333,stroke-width:2px
    style FER fill:none,stroke:#333,stroke-width:2px
    style SR fill:none,stroke:#333,stroke-width:2px
    style TR fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Routing flow from natural language parameters to concrete tool execution.*

For details, see [Selectors & Provider Routing](#3.1).

Sources: [tools/video/video_selector.py:1-101](), [tools/provider_routing.py:6-89](), [tests/tools/test_video_selector_routing.py:1-35]()

---

## 3.2 Video Generation Providers

The `tools/video/` directory contains adapters for leading cloud video generation models including Veo, Kling, MiniMax, Sora, Seedance, Jimeng, Hunyuan, Runway, Pika, Grok, and Gemini Omni. These adapters share common polling loops, asynchronous task queues, asset upload helpers, and reference-conditioned payload formatting.

For details, see [Video Generation Providers](#3.2).

Sources: [tools/video/video_selector.py:22-64]()

---

## 3.3 Image Generation & Graphics Tools

The `tools/graphics/` package provides adapters for high-fidelity image generation and layout design tools such as Imagen, OpenAI image, Seedream (`SeedreamImage`), Recraft, Minimax/Hunyuan image, and local diffusion backends. It also houses specialized tools for diagram generation (`diagram_gen`), mathematical animations (`math_animate`), code snippets, showcase cards, and Atlas cloud rendering integration.

```mermaid
graph TD
    sub2["Natural Language Space"]
    NL_IMG["Image Prompt & Dimensions"] --> SEL["ImageSelector"]
    
    sub3["Code Entity Space"]
    SEL --> FER_IMG["filter_explicit_route"]
    FER_IMG --> SDI["SeedreamImage.execute()"]
    FER_IMG --> LOC["LocalDiffusion.execute()"]
    SDI --> RES["ToolResult (Artifacts)"]
    LOC --> RES
    
    style NL_IMG fill:none,stroke:#333,stroke-width:2px
    style SEL fill:none,stroke:#333,stroke-width:2px
    style FER_IMG fill:none,stroke:#333,stroke-width:2px
    style SDI fill:none,stroke:#333,stroke-width:2px
    style LOC fill:none,stroke:#333,stroke-width:2px
    style RES fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Image generation tool selection and execution dispatch.*

For details, see [Image Generation & Graphics Tools](#3.3).

Sources: [tools/graphics/image_selector.py:34-62](), [tools/graphics/seedream_image.py:23-40]()

---

## 3.4 Audio: TTS, Music & Mixing

Audio tools manage text-to-speech (TTS), background music synthesis, and audio mixing/enhancement. TTS providers include Google, ElevenLabs, Azure, Piper (`PiperTTS`), Fish, Inworld, Dashscope, and OpenAI. Music generation adapters interface with Lyria, Pixabay, and Freesound. The suite also incorporates `AudioMixer`, `AudioEnhance`, and acoustic energy analyzers.

For details, see [Audio: TTS, Music & Mixing](#3.4).

Sources: [tools/audio/piper_tts.py:26-65]()

---

## 3.5 ComfyUI Local Backend

The `ComfyUIClient` manages local node-graph execution via a robust submit/poll and WebSocket protocol. It bundles pre-configured workflows for image, video, and music generation, interacts with partner custom nodes, provides setup diagnostics, and reports hardware/VRAM availability.

For details, see [ComfyUI Local Backend](#3.5).

Sources: [tools/base_tool.py:1-30]()

---

## 3.6 Stock Media Sources & Clip Cache

Stock media ingestion utilizes a unified stock source adapter protocol supporting numerous public-domain and commercial providers. Queries flow through a cascading search filter backed by the `ClipCache` LRU store, supported by corpus builders and embedders for semantic retrieval.

For details, see [Stock Media Sources & Clip Cache](#3.6).

Sources: [tools/video/video_selector.py:47-64]()

---

## 3.7 Editing, Enhancement & Analysis Tools

Post-processing utilities encompass a comprehensive media manipulation toolkit: silence cutters, trimmers, stitchers, auto-reframers, green screen keys, upscale/face restorers, color graders, subtitle renderers, scene detectors, frame samplers, video understanding pipelines, the MiniCut CLI, export bundle packagers, and screen capture tools.

For details, see [Editing, Enhancement & Analysis Tools](#3.7).

Sources: [tools/base_tool.py:1-40]()

---

# Page: Selectors & Provider Routing

# Selectors & Provider Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/azure-text-to-speech/SKILL.md](.agents/skills/azure-text-to-speech/SKILL.md)
- [.agents/skills/provider-model-refresh/SKILL.md](.agents/skills/provider-model-refresh/SKILL.md)
- [.claude/skills/azure-text-to-speech/SKILL.md](.claude/skills/azure-text-to-speech/SKILL.md)
- [scripts/refresh_kling_o3_fal_contracts.py](scripts/refresh_kling_o3_fal_contracts.py)
- [tests/contracts/test_kling_o3_fal_image.py](tests/contracts/test_kling_o3_fal_image.py)
- [tests/contracts/test_kling_o3_fal_video.py](tests/contracts/test_kling_o3_fal_video.py)
- [tests/tools/test_azure_tts.py](tests/tools/test_azure_tts.py)
- [tests/tools/test_explicit_route_open_model.py](tests/tools/test_explicit_route_open_model.py)
- [tests/tools/test_fal_resume_output_format.py](tests/tools/test_fal_resume_output_format.py)
- [tests/tools/test_image_selector_hooks.py](tests/tools/test_image_selector_hooks.py)
- [tests/tools/test_piper_routing_consolidation.py](tests/tools/test_piper_routing_consolidation.py)
- [tests/tools/test_piper_tts.py](tests/tools/test_piper_tts.py)
- [tests/tools/test_seedream_image.py](tests/tools/test_seedream_image.py)
- [tests/tools/test_video_selector_routing.py](tests/tools/test_video_selector_routing.py)
- [tools/audio/azure_tts.py](tools/audio/azure_tts.py)
- [tools/audio/piper_tts.py](tools/audio/piper_tts.py)
- [tools/audio/tts_selector.py](tools/audio/tts_selector.py)
- [tools/capture/__init__.py](tools/capture/__init__.py)
- [tools/capture/cap_recorder.py](tools/capture/cap_recorder.py)
- [tools/capture/screen_capture_selector.py](tools/capture/screen_capture_selector.py)
- [tools/capture/screen_recorder.py](tools/capture/screen_recorder.py)
- [tools/fal_media.py](tools/fal_media.py)
- [tools/graphics/image_selector.py](tools/graphics/image_selector.py)
- [tools/graphics/kling_o3_fal_image.py](tools/graphics/kling_o3_fal_image.py)
- [tools/graphics/seedream_image.py](tools/graphics/seedream_image.py)
- [tools/provider_contracts/fal_models.json](tools/provider_contracts/fal_models.json)
- [tools/provider_routing.py](tools/provider_routing.py)
- [tools/video/kling_o3_fal_video.py](tools/video/kling_o3_fal_video.py)
- [tools/video/video_selector.py](tools/video/video_selector.py)

</details>



## Purpose & Scope
This page details the selector pattern and provider routing architecture in OpenMontage. Selectors act as capability-level preflight routers (`VideoSelector`, `ImageSelector`, `TTSSelector`, and `screen_capture_selector`) that dynamically discover, filter, and score underlying provider tools (`BaseTool` instances) registered in the system [tools/video/video_selector.py:1-6](), [tools/graphics/image_selector.py:1-18](), [tools/audio/tts_selector.py:1-6](). It covers explicit constraint filtering (`filter_explicit_route`), the scoring/ranking mechanism, the preferred-provider score gap governance, and schema-backed provider contracts (`fal_models.json`).

---

## 1. Capability-Level Selectors & Auto-Discovery

OpenMontage uses capability selectors to decouple production pipeline stages from specific vendor APIs or local binaries. Discovery is automatic: any subclass of `BaseTool` exposing a matching capability (e.g., `capability = "video_generation"`, `"image_generation"`, or `"tts"`) is registered and made available to its corresponding selector [tools/video/video_selector.py:3-6](), [tools/graphics/image_selector.py:1-5](), [tools/audio/tts_selector.py:3-5]().

The core capability selectors include:
- `VideoSelector`: Manages text-to-video, image-to-video, reference-to-video, and stock video routing [tools/video/video_selector.py:22-58]().
- `ImageSelector`: Routes between image generation models (e.g., Flux, Seedream) and stock image corpora [tools/graphics/image_selector.py:34-51]().
- `TTSSelector`: Routes narration requests between cloud providers (ElevenLabs, Google, Azure, OpenAI) and local engines (Piper) [tools/audio/tts_selector.py:22-35](), [tools/audio/piper_tts.py:1-36]().
- `ScreenCaptureSelector`: Selects recording backends and capture mechanisms [tools/capture/screen_capture_selector.py]().

Sources: `tools/video/video_selector.py`, `tools/graphics/image_selector.py`, `tools/audio/tts_selector.py`, `tools/audio/piper_tts.py`

---

## 2. Explicit Routing & Constraint Filtering

When callers specify exact constraints—such as a `preferred_tool`, `hosting_provider`, or specific model identifier—the routing engine intercepts candidate lists via `filter_explicit_route` (`tools/provider_routing.py`) [tools/provider_routing.py:6-12]().

### Implementation Mechanics
`filter_explicit_route` inspects candidate tools against input criteria:
1. **Tool Name Matching**: Filters out any tool whose `.name` does not match `preferred_tool` [tools/provider_routing.py:16-17]().
2. **Hosting Provider Matching**: Enforces API host boundaries (e.g., `fal.ai`, `atlascloud`, `replicate`) [tools/provider_routing.py:18-19]().
3. **Model Validation**: Confirms model support using tool input schemas, model catalogs, or vendor-specific witness methods like `vouches_for_model(model)` (implemented in tools like `PiperTTS`) [tools/provider_routing.py:20-33](), [tools/audio/piper_tts.py:99-110]().
4. **Operation Route Validation**: Ensures the requested operation or generation mode is mapped in the tool's `routes` or `models` dictionary [tools/provider_routing.py:43-65]().

```mermaid
graph TD
    A["Caller Inputs"] --> B["filter_explicit_route()"]
    B --> C{{"preferred_tool set?"}}
    C -- Yes --> D["Filter by Tool Name"]
    C -- No --> E{{"hosting_provider set?"}}
    D --> E
    E -- Yes --> F["Filter by Host"]
    E -- No --> G{{"model specified?"}}
    F --> G
    G -- Yes --> H["Validate via Schema or vouches_for_model()"]
    G -- No --> I["Return Filtered Candidate List"]
    H --> I
```
Sources: `tools/provider_routing.py`, `tools/audio/piper_tts.py`

---

## 3. Scoring, Ranking & The Preferred-Provider Gap

When multiple tools satisfy an operation in `"auto"` mode, selectors invoke ranking subsystems to score candidates. To balance system optimization with explicit user preferences, selectors enforce a **preferred-provider gap** (`PREFERRED_PROVIDER_GAP`) [tools/video/video_selector.py:44-101]().

### The Preferred-Provider Gap Governance
- **Default Threshold**: Set to `0.15` (15% score gap) [tools/video/video_selector.py:45]().
- **Behavior**: If a caller specifies `preferred_provider` (e.g., `"kling"`), the selector checks if that provider's best-ranked candidate falls within `PREFERRED_PROVIDER_GAP` of the absolute top-ranked candidate [tools/video/video_selector.py:84-101]().
- **Fallback Rule**: If the preferred provider's score is lower than the top rank by *more* than the gap threshold, the preference is overridden, and the objectively superior top-ranked provider wins [tools/video/video_selector.py:96-100](). This prevents user preferences from dragging execution to drastically inferior or unstable providers [tools/video/video_selector.py:98-100]().

Sources: `tools/video/video_selector.py`, `tests/tools/test_video_selector_routing.py`

---

## 4. Provider Contracts & JSON Schema Integration

Cloud-hosted generation tools (such as those on `fal.ai`) manage shifting vendor parameter schemas using versioned provider contract files stored in `tools/provider_contracts/` [tools/fal_media.py:28-32]().

### `FalMedia` and `fal_models.json`
`FalMedia` serves as the base class for schema-backed fal media jobs [tools/fal_media.py:35](). 
- **Schema Compilation**: During initialization, `FalMedia` reads `tools/provider_contracts/fal_models.json`, extracts input property definitions for each endpoint route, and dynamically compiles a unified `input_schema` [tools/fal_media.py:28-97]().
- **Payload Building**: `build_request(inputs)` matches the requested model and operation to an exact API endpoint, validates parameters against the contract schema, and injects native `provider_params` or reference media URLs [tools/fal_media.py:131-190]().

```mermaid
graph TD
    A["fal_models.json"] --> B["FalMedia.__init__()"]
    B --> C["Dynamic input_schema Generation"]
    D["Pipeline / Agent Inputs"] --> E["build_request()"]
    C --> E
    E --> F["Payload Validation"]
    F --> G["Queue API Request (fal.ai)"]
```
Sources: `tools/fal_media.py`, `tools/provider_contracts/fal_models.json`

---

## 5. End-to-End Selector & Routing Architecture

The following diagram bridges natural language production intent from agent instructions down to concrete Python tool entities and execution runtimes.

```mermaid
graph TD
    subgraph "Natural Language Space"
    NL1["User Prompt & Preferences"]
    NL2["Target Operation: text_to_video"]
    end

    subgraph "Selector Routing Space"
    NL1 --> VS["VideoSelector tools/video/video_selector.py"]
    NL2 --> VS
    VS --> FER["filter_explicit_route() tools/provider_routing.py"]
    FER --> SC["lib.scoring.rank_providers"]
    SC --> GAP{{"Score within PREFERRED_PROVIDER_GAP?"}}
    end

    subgraph "Code Entity Space"
    GAP -- Yes --> TO["Selected BaseTool instance e.g. KlingO3FalVideo"]
    GAP -- No --> TO2["Top-Ranked BaseTool instance e.g. VeoVideo"]
    TO --> FM["FalMedia tools/fal_media.py"]
    TO2 --> FM
    FM --> CON["tools/provider_contracts/fal_models.json"]
    FM --> API["fal.ai Queue API"]
    end
```
Sources: `tools/video/video_selector.py`, `tools/provider_routing.py`, `tools/fal_media.py`, `tools/provider_contracts/fal_models.json`

---

# Page: Video Generation Providers

# Video Generation Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/ai-video-gen/SKILL.md](.agents/skills/ai-video-gen/SKILL.md)
- [.agents/skills/gemini-omni/SKILL.md](.agents/skills/gemini-omni/SKILL.md)
- [.agents/skills/minimax-h3/SKILL.md](.agents/skills/minimax-h3/SKILL.md)
- [.agents/skills/pika-h3-flex/SKILL.md](.agents/skills/pika-h3-flex/SKILL.md)
- [.agents/skills/provider-refresh-oct23/SKILL.md](.agents/skills/provider-refresh-oct23/SKILL.md)
- [.agents/skills/seedance-2-0/SKILL.md](.agents/skills/seedance-2-0/SKILL.md)
- [.agents/skills/seedance-2-5/SKILL.md](.agents/skills/seedance-2-5/SKILL.md)
- [.agents/skills/seedance-2-5/reference/techniques.md](.agents/skills/seedance-2-5/reference/techniques.md)
- [.claude/skills/ai-video-gen/SKILL.md](.claude/skills/ai-video-gen/SKILL.md)
- [docs/provider-refresh-2026-10-23.md](docs/provider-refresh-2026-10-23.md)
- [remotion-composer/SCENE_TYPES.md](remotion-composer/SCENE_TYPES.md)
- [remotion-composer/src/components/ProductReveal.tsx](remotion-composer/src/components/ProductReveal.tsx)
- [remotion-composer/src/components/index.ts](remotion-composer/src/components/index.ts)
- [tests/contracts/test_hunyuan_cloud_video.py](tests/contracts/test_hunyuan_cloud_video.py)
- [tests/contracts/test_jimeng_video.py](tests/contracts/test_jimeng_video.py)
- [tests/contracts/test_kling_official_core.py](tests/contracts/test_kling_official_core.py)
- [tests/contracts/test_kling_submission_transport.py](tests/contracts/test_kling_submission_transport.py)
- [tests/contracts/test_phase3_contracts.py](tests/contracts/test_phase3_contracts.py)
- [tests/contracts/test_pika_video.py](tests/contracts/test_pika_video.py)
- [tests/contracts/test_seedance_ark_video.py](tests/contracts/test_seedance_ark_video.py)
- [tests/tools/test_gemini_omni_video.py](tests/tools/test_gemini_omni_video.py)
- [tests/tools/test_google_imagen_gemini_backend.py](tests/tools/test_google_imagen_gemini_backend.py)
- [tests/tools/test_google_imagen_multi_output.py](tests/tools/test_google_imagen_multi_output.py)
- [tests/tools/test_google_vertex_backends.py](tests/tools/test_google_vertex_backends.py)
- [tests/tools/test_grok_video_quality_score.py](tests/tools/test_grok_video_quality_score.py)
- [tests/tools/test_minimax_video.py](tests/tools/test_minimax_video.py)
- [tests/tools/test_new_video_model_support.py](tests/tools/test_new_video_model_support.py)
- [tests/tools/test_provider_model_defaults.py](tests/tools/test_provider_model_defaults.py)
- [tools/_kling/client.py](tools/_kling/client.py)
- [tools/avatar/kling_avatar.py](tools/avatar/kling_avatar.py)
- [tools/avatar/kling_lip_sync.py](tools/avatar/kling_lip_sync.py)
- [tools/google_credentials.py](tools/google_credentials.py)
- [tools/graphics/google_imagen.py](tools/graphics/google_imagen.py)
- [tools/graphics/kling_official_image.py](tools/graphics/kling_official_image.py)
- [tools/provider_contracts/pika_h3_flex.json](tools/provider_contracts/pika_h3_flex.json)
- [tools/video/gemini_omni_video.py](tools/video/gemini_omni_video.py)
- [tools/video/grok_video.py](tools/video/grok_video.py)
- [tools/video/higgsfield_video.py](tools/video/higgsfield_video.py)
- [tools/video/hunyuan_cloud_video.py](tools/video/hunyuan_cloud_video.py)
- [tools/video/jimeng_video.py](tools/video/jimeng_video.py)
- [tools/video/kling_official_video.py](tools/video/kling_official_video.py)
- [tools/video/kling_video.py](tools/video/kling_video.py)
- [tools/video/minimax_video.py](tools/video/minimax_video.py)
- [tools/video/pika_video.py](tools/video/pika_video.py)
- [tools/video/runway_video.py](tools/video/runway_video.py)
- [tools/video/seedance_ark.py](tools/video/seedance_ark.py)
- [tools/video/seedance_replicate.py](tools/video/seedance_replicate.py)
- [tools/video/seedance_video.py](tools/video/seedance_video.py)
- [tools/video/veo_video.py](tools/video/veo_video.py)

</details>



### Purpose and Scope
This section covers the video generation provider adapters within the OpenMontage `tools/video/` package. These adapters orchestrate stateful, asynchronous text-to-video, image-to-video, reference-to-video, and conversational video editing operations across major AI video models (Veo, Kling, MiniMax, Sora, Seedance, Jimeng, Hunyuan, Runway, Pika, Grok, and Gemini Omni). It details their execution lifecycles, credential schemas, pricing models, and shared asynchronous polling and upload helpers.

Sources: `tools/video/jimeng_video.py:1-13`, `tools/video/seedance_video.py:1-5`, `tools/video/veo_video.py:1-6`, `tools/video/gemini_omni_video.py:1-14`

---

## Provider Architecture & Base Contract

All video generation tools inherit from `BaseTool` (`tools/base_tool.py`), operating under `ExecutionMode.ASYNC` with `ToolTier.GENERATE`. Because video generation requires off-thread compute and remote API polling, generation tasks decouple request submission from asset retrieval.

### Natural Language Space to Code Entity Space: Provider Routing

The following diagram maps high-level agent instructions (`ai-video-gen` [/.agents/skills/ai-video-gen/SKILL.md:1-15]()) and user prompts down to concrete provider adapter classes and gateway endpoints within the OpenMontage codebase.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Agent Skill: ai-video-gen"] --> B["Cinematic Shot Request"]
        A --> C["Conversational Edit Request"]
        A --> D["Direct Cloud API Request"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> E["tools/video/seedance_video.py::SeedanceVideo"]
        B --> F["tools/video/veo_video.py::VeoVideo"]
        C --> G["tools/video/gemini_omni_video.py::GeminiOmniVideo"]
        D --> H["tools/video/jimeng_video.py::JimengVideo"]
        D --> I["tools/video/hunyuan_cloud_video.py::HunyuanCloudVideo"]
        D --> J["tools/video/kling_official_video.py::KlingOfficialVideo"]
    end

    E --> K["fal.ai Gateway API"]
    F --> K
    G --> L["Google Generative Language API (/v1beta/interactions)"]
    H --> M["Volcengine Visual API (visual.volcengineapi.com)"]
    I --> N["Tencent TokenHub API (tokenhub.tencentmaas.com)"]
    J --> O["Kling Official Direct API"]

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```

Sources: [.agents/skills/ai-video-gen/SKILL.md:1-28](), `tools/video/seedance_video.py:28-45`, `tools/video/gemini_omni_video.py:56-74`, `tools/video/jimeng_video.py:49-67`

---

## Core Video Adapters

### Seedance & Seedance Ark (`seedance_video.py`, `seedance_ark.py`)
* **Role**: Preferred premium default video generator for cinematic trailers, multi-shot sequences, and native synchronized audio [tools/video/seedance_video.py:28-68]().
* **Supported Variants**: Seedance 2.0 and 2.5 (standard and fast modes) accessed via fal.ai, Volcengine Ark, or Runway gateways [.agents/skills/seedance-2-5/SKILL.md:1-21]().
* **Key Supports**: Text-to-video, image-to-video, multi-reference input (up to 30 images, 10 videos, 10 audio clips), director-level camera control, and lip-sync from quoted prompt dialogue [tools/video/seedance_video.py:46-60]().

Sources: `tools/video/seedance_video.py:28-185`, [.agents/skills/seedance-2-5/SKILL.md:1-43]()

### Google Veo (`veo_video.py`)
* **Role**: Cutting-edge photorealism, ambient sound, and dialogue generation from Google DeepMind [tools/video/veo_video.py:33-74]().
* **Backends**: Supports dual execution paths via Google Vertex AI / GenAI API or the fal.ai gateway [tools/video/veo_video.py:83-88]().
* **Capabilities**: First/last frame interpolation (`first_last_frame_to_video`), reference-to-video, and native audio synchronization [tools/video/veo_video.py:55-68]().

Sources: `tools/video/veo_video.py:33-156`, `tests/contracts/test_phase3_contracts.py:42-43`

### Volcengine Jimeng (`jimeng_video.py`)
* **Role**: Direct ByteDance API integration for Jimeng 3.0 Pro (`jimeng_ti2v_v30_pro`) using V4 request signing [tools/video/jimeng_video.py:1-47]().
* **Authentication**: Requires Volcengine IAM Access Key (`VOLC_ACCESSKEY`) and Secret Key (`VOLC_SECRETKEY`) using HMAC-SHA256 request signatures [tools/video/jimeng_video.py:10-13, 159-170]().
* **Flow**: `CVSync2AsyncSubmitTask` $\rightarrow$ poll `CVSync2AsyncGetResult` $\rightarrow$ download video URL [tools/video/jimeng_video.py:7-8]().

Sources: `tools/video/jimeng_video.py:1-158`, `tests/contracts/test_jimeng_video.py:27-128`

### Tencent Hunyuan Cloud (`hunyuan_cloud_video.py`)
* **Role**: Tencent cloud video generation via the OpenAI-compatible TokenHub API (`tokenhub.tencentmaas.com`) [tools/video/hunyuan_cloud_video.py:1-12]().
* **Authentication**: Simplified Bearer token auth via `TENCENT_TOKENHUB_API_KEY` [tools/video/hunyuan_cloud_video.py:3-5, 56-60]().
* **Models**: `hy-video-1.5` for text-to-video and `yt-video-2.0` for image-to-video [tools/video/hunyuan_cloud_video.py:38-40]().

Sources: `tools/video/hunyuan_cloud_video.py:1-186`, `tests/contracts/test_hunyuan_cloud_video.py:89-174`

### Google Gemini Omni Flash (`gemini_omni_video.py`)
* **Role**: Unique stateful conversational video editing and fast 720p clip generation [tools/video/gemini_omni_video.py:1-14]().
* **Key Feature**: Stateful multi-turn edits via `previous_interaction_id`, allowing agents to modify existing clips in place by describing deltas [tools/video/gemini_omni_video.py:6-9, 159-165]().
* **Prompt Contract**: Binds reference images via inline tags (`<FIRST_FRAME>`, `<IMAGE_REF_N>`) and schedules beats with timecode syntax (`[0-3s]`) [tools/video/gemini_omni_video.py:10-13]().

Sources: `tools/video/gemini_omni_video.py:1-168`, `tests/tools/test_gemini_omni_video.py:62-100`

---

## Asynchronous Execution & Polling Flow

Video generation operations follow a strict submit-poll-download asynchronous lifecycle. The following diagram illustrates the data flow and control sequence between the OpenMontage runtime, shared helpers, and remote provider endpoints.

```mermaid
graph TD
    subgraph OpenMontageCore ["OpenMontage Core Runtime"]
        A["BaseTool.execute()"] --> B["Prepare Input Payloads & Auth Headers"]
        B --> C["Submit Async Task (POST)"]
        C --> D["Poll Task Status Loop (GET)"]
        D --> E["Download Result Artifact"]
    end

    subgraph ProviderCloud ["Provider Cloud APIs"]
        C -->|Volcengine / TokenHub / fal.ai| F["Task Queue"]
        F -->|Processing| G["Check Status Endpoint"]
        D -->|Poll interval & Timeout| G
        G -->|Status: completed| H["Cloud Storage URL"]
        E --> H
    end

    style OpenMontageCore fill:none,stroke:#000,stroke-width:1px
    style ProviderCloud fill:none,stroke:#000,stroke-width:1px
```

Sources: `tools/video/jimeng_video.py:7-8`, `tools/video/hunyuan_cloud_video.py:7-8`, `tools/video/gemini_omni_video.py:52-53`

---

## Shared Polling, Upload & Credential Helpers

Video providers rely on common structural patterns encapsulated across base classes and helper modules:

* **Polling State Machines**: Adapters implement interval-based polling loops (defaulting to 5.0 seconds between checks, bounded by `timeout_seconds`) to handle long-running rendering queues [tools/video/jimeng_video.py:122-131, tools/video/hunyuan_cloud_video.py:146-157]().
* **Asset Upload & Staging**: Local reference images (`image_path`, `reference_image_paths`) are automatically base64-encoded or uploaded to temporary provider storage buckets prior to task submission [tools/video/seedance_video.py:151-168, tools/video/hunyuan_cloud_video.py:119-125]().
* **Credential Resolution**: Environment keys are validated dynamically via `get_status()`, returning `ToolStatus.AVAILABLE` or `ToolStatus.UNAVAILABLE` based on the presence of required tokens (`FAL_KEY`, `VOLC_ACCESSKEY`, `TENCENT_TOKENHUB_API_KEY`, `GEMINI_API_KEY`) [tools/video/jimeng_video.py:159-174, tools/video/seedance_video.py:40-43]().

Sources: `tools/video/jimeng_video.py:159-175`, `tools/video/hunyuan_cloud_video.py:188-197`, `tools/video/seedance_video.py:40-43`

---

# Page: Image Generation & Graphics Tools

# Image Generation & Graphics Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/atlas-cloud/SKILL.md](.agents/skills/atlas-cloud/SKILL.md)
- [.agents/skills/synthetic-screen-recording/SKILL.md](.agents/skills/synthetic-screen-recording/SKILL.md)
- [.agents/skills/video-toolkit/SKILL.md](.agents/skills/video-toolkit/SKILL.md)
- [.claude/skills/video_toolkit/SKILL.md](.claude/skills/video_toolkit/SKILL.md)
- [lib/pipeline_loader.py](lib/pipeline_loader.py)
- [schemas/artifacts/__init__.py](schemas/artifacts/__init__.py)
- [schemas/pipelines/pipeline_manifest.schema.json](schemas/pipelines/pipeline_manifest.schema.json)
- [scripts/atlas_media_smoke.py](scripts/atlas_media_smoke.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/contracts/test_atlas_tools.py](tests/contracts/test_atlas_tools.py)
- [tests/contracts/test_pipeline_catalog.py](tests/contracts/test_pipeline_catalog.py)
- [tests/test_network_guard.py](tests/test_network_guard.py)
- [tests/test_preflight_capability_coverage.py](tests/test_preflight_capability_coverage.py)
- [tests/tools/test_atlas_video.py](tests/tools/test_atlas_video.py)
- [tests/tools/test_code_snippet_cache_identity.py](tests/tools/test_code_snippet_cache_identity.py)
- [tests/tools/test_diagram_gen.py](tests/tools/test_diagram_gen.py)
- [tests/tools/test_diagram_gen_cache_identity.py](tests/tools/test_diagram_gen_cache_identity.py)
- [tests/tools/test_diagram_gen_consolidation.py](tests/tools/test_diagram_gen_consolidation.py)
- [tests/tools/test_hunyuan_image.py](tests/tools/test_hunyuan_image.py)
- [tests/tools/test_local_diffusion.py](tests/tools/test_local_diffusion.py)
- [tests/tools/test_local_diffusion_device.py](tests/tools/test_local_diffusion_device.py)
- [tests/tools/test_math_animate_safety.py](tests/tools/test_math_animate_safety.py)
- [tests/tools/test_minimax_image.py](tests/tools/test_minimax_image.py)
- [tests/tools/test_openai_image_multi_output.py](tests/tools/test_openai_image_multi_output.py)
- [tests/tools/test_showcase_card_security.py](tests/tools/test_showcase_card_security.py)
- [tools/atlas_client.py](tools/atlas_client.py)
- [tools/atlas_models.py](tools/atlas_models.py)
- [tools/graphics/atlas_image.py](tools/graphics/atlas_image.py)
- [tools/graphics/code_snippet.py](tools/graphics/code_snippet.py)
- [tools/graphics/diagram_gen.py](tools/graphics/diagram_gen.py)
- [tools/graphics/hunyuan_image.py](tools/graphics/hunyuan_image.py)
- [tools/graphics/image_gen.py](tools/graphics/image_gen.py)
- [tools/graphics/local_diffusion.py](tools/graphics/local_diffusion.py)
- [tools/graphics/math_animate.py](tools/graphics/math_animate.py)
- [tools/graphics/minimax_image.py](tools/graphics/minimax_image.py)
- [tools/graphics/openai_image.py](tools/graphics/openai_image.py)
- [tools/tool_registry.py](tools/tool_registry.py)
- [tools/video/showcase_card.py](tools/video/showcase_card.py)

</details>



This leaf page covers the technical architecture, tool specifications, implementation details, and security guardrails for image generation, diagramming, mathematical animation, code rendering, and showcase framing tools located under `tools/graphics/` and `tools/video/`.

---

## 1. Image Generation Providers & Architecture

OpenMontage supports multiple image generation backends via concrete `BaseTool` subclasses. These tools implement the `image_generation` capability family, integrating cloud API providers and local GPU pipelines under a unified execution interface.

### Cloud Providers: OpenAI & MiniMax
- **`OpenAIImage`**: Implements GPT Image generation (`gpt-image-2`, `gpt-image-2.5-flare`, etc.) via `tools/graphics/openai_image.py`. It handles multi-image output derivation via `_output_paths()`, cost estimation based on quality tiers, and local mask/image editing workflows `[tools/graphics/openai_image.py:28-160]()`.
- **`MiniMaxImage`**: Interfaces with the first-party MiniMax image API (`image-01`, `image-01-live`) via `tools/graphics/minimax_image.py`. It supports global and mainland China endpoint routing (`global`, `cn`), subject references, and base64/URL response decoding `[tools/graphics/minimax_image.py:37-150]()`.

```mermaid
graph TD
    sub5["User Request"] --> sub6["ImageSelector"]
    sub6 --> sub7["OpenAIImage"]
    sub6 --> sub8["MiniMaxImage"]
    sub6 --> sub9["LocalDiffusion"]
    sub7 --> sub10["OpenAI API"]
    sub8 --> sub11["MiniMax API"]
    sub9 --> sub12["Diffusers Pipeline"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for image generation routing.*

Sources: `tools/graphics/openai_image.py`, `tools/graphics/minimax_image.py`, `tools/graphics/image_gen.py`

### Local Diffusion Runtime
The **`LocalDiffusion`** tool (`tools/graphics/local_diffusion.py`) provides air-gapped, zero-cost image generation using Hugging Face `diffusers` `[tools/graphics/local_diffusion.py:1-82]()`. 
- **Device & Dtype Selection**: `select_device()` inspects PyTorch backends, prioritizing CUDA (with `float16` and `fp16` variants), Apple Silicon MPS, and falling back to CPU with `float32` `[tools/graphics/local_diffusion.py:28-40]()`.
- **Single-Model Pipeline Cache**: To prevent multi-gigabyte SDXL pipelines from exhausting system memory, `_PIPELINE_CACHE` maintains at most one resident model instance. Switching models invokes `_release_cached_pipelines()`, which strips CPU-offload hooks and invokes `torch.cuda.empty_cache()` `[tools/graphics/local_diffusion.py:51-70]()`.

Sources: `tools/graphics/local_diffusion.py`, `tests/tools/test_local_diffusion.py`, `tests/tools/test_local_diffusion_device.py`

---

## 2. Graphics & Diagram Generators

### Diagram Generation (`diagram_gen.py`)
The `DiagramGen` tool (`tools/graphics/diagram_gen.py`) converts textual descriptions and Mermaid syntax into rasterized technical diagrams `[tools/graphics/diagram_gen.py:1-54]`.
- **Backends**: Leverages Mermaid CLI (`mmdc`) for high-fidelity syntax rendering, falling back to Pillow-based box-and-arrow diagrams when `mmdc` is missing `[tools/graphics/diagram_gen.py:147-154]()`.
- **Version Compatibility**: Dynamically inspects `mmdc` major versions via `_mmdc_major_version()` to accommodate flag changes (such as Mermaid CLI 12 replacing `-w/--width` with `--size`) `[tools/graphics/diagram_gen.py:31-51]()`.

Sources: `tools/graphics/diagram_gen.py`, `tests/tools/test_diagram_gen.py`

### Mathematical Animation (`math_animate.py`)
The `MathAnimate` tool (`tools/graphics/math_animate.py`) renders mathematical, physical, and algorithmic animations using Manim Community Edition (`ManimCE`) `[tools/graphics/math_animate.py:1-85]()`.
- **Quality Presets**: Maps configurations like `low`, `medium`, `high`, and `4k` to Manim CLI quality flags (`-ql`, `-qm`, `-qh`, `-qk`) alongside preset resolutions and frame rates `[tools/graphics/math_animate.py:74-81]()`.

Sources: `tools/graphics/math_animate.py`, `tests/tools/test_math_animate_safety.py`

---

## 3. Video Post & Showcase Tools

### Showcase Cards (`showcase_card.py`)
`ShowcaseCard` (`tools/video/showcase_card.py`) wraps FFmpeg to construct professional 9:16 vertical presentation cards from source videos, integrating letterboxing, bold top titles, descriptions, and watermarks `[tools/video/showcase_card.py:1-114]()`.

Sources: `tools/video/showcase_card.py`, `tests/tools/test_showcase_card_security.py`

---

## 4. Security, Sandboxing & Validation Guardrails

Because graphics tools frequently ingest untrusted prompt payloads, execute caller-supplied Python, or assemble FFmpeg filtergraphs, OpenMontage implements strict static analysis and sanitization guardrails.

```mermaid
graph TD
    sub13["Caller Scene Code"] --> sub14["MathAnimate._scan_scene_code"]
    sub14 --> sub15["AST Visitor Checks"]
    sub15 --> sub16{"Blocked Imports/Names/Dunders?"}
    sub16 -- Yes --> sub17["Reject Execution & Raise Error"]
    sub16 -- No --> sub18["Run Manim Subprocess"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Natural Language Space to Code Entity Space mapping for `MathAnimate` security scanning.*

### Static Code Analysis in `MathAnimate`
Caller-supplied Python code executed via Manim represents a local code execution boundary. `MathAnimate._scan_scene_code()` performs AST-based defense-in-depth analysis prior to spawning any subprocess `[tools/graphics/math_animate.py:32-72]()`:
- **Blocked Imports**: Denylists modules capable of system interaction, process spawning, or networking (`os`, `sys`, `subprocess`, `socket`, `requests`, `ctypes`, etc.) `[tools/graphics/math_animate.py:42-47]()`.
- **Blocked Names**: Restricts builtins and reflection primitives (`eval`, `exec`, `open`, `__builtins__`, `getattr`, `setattr`) `[tools/graphics/math_animate.py:52-56]()`.
- **Dunder Access Restriction**: Blocks all dunder attribute access except an explicitly permitted whitelist (`__init__`, `__name__`), neutralizing reflection escapes like `print.__self__.open()` or `__class__.__bases__` `[tools/graphics/math_animate.py:57-71]()`.
- **Opt-Out**: Execution can bypass the scan only if `allow_unsafe_code=True` is explicitly passed in inputs `[tools/graphics/math_animate.py:129-137]()`.

Sources: `tools/graphics/math_animate.py`, `tests/tools/test_math_animate_safety.py`

### FFmpeg Filtergraph Protection in `ShowcaseCard`
To prevent injection vulnerabilities (such as crafted color strings appending secondary `drawtext` filters to read arbitrary local files), `ShowcaseCard` enforces rigorous input validators `[tools/video/showcase_card.py:28-100]`:
- **`_validate_color()`**: Ensures color arguments strictly match named color literals or hex codes with optional alpha specifiers (`_COLOR_RE`), rejecting colons, quotes, and commas `[tools/video/showcase_card.py:31-47]()`.
- **`_write_drawtext_textfile()`**: Writes subtitle and title text verbatim to temporary text files consumed via `textfile=` with `expansion=none`, bypassing inline filter escaping entirely while preserving literal punctuation `[tools/video/showcase_card.py:68-82]()`.

Sources: `tools/video/showcase_card.py`, `tests/tools/test_showcase_card_security.py`

---

# Page: Audio: TTS, Music & Mixing

# Audio: TTS, Music & Mixing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/elevenlabs/SKILL.md](.agents/skills/elevenlabs/SKILL.md)
- [.agents/skills/fish-audio-tts/SKILL.md](.agents/skills/fish-audio-tts/SKILL.md)
- [.agents/skills/lyria/SKILL.md](.agents/skills/lyria/SKILL.md)
- [.agents/skills/lyria/agents/openai.yaml](.agents/skills/lyria/agents/openai.yaml)
- [.agents/skills/lyria/references/api-and-prompting.md](.agents/skills/lyria/references/api-and-prompting.md)
- [tests/contracts/test_dashscope_tools.py](tests/contracts/test_dashscope_tools.py)
- [tests/contracts/test_freesound_music.py](tests/contracts/test_freesound_music.py)
- [tests/contracts/test_inworld_tts.py](tests/contracts/test_inworld_tts.py)
- [tests/tools/test_audio_energy_windows.py](tests/tools/test_audio_energy_windows.py)
- [tests/tools/test_audio_enhance_default_container.py](tests/tools/test_audio_enhance_default_container.py)
- [tests/tools/test_audio_mixer_amix_normalize.py](tests/tools/test_audio_mixer_amix_normalize.py)
- [tests/tools/test_audio_mixer_cache_inputs.py](tests/tools/test_audio_mixer_cache_inputs.py)
- [tests/tools/test_audio_mixer_ducking_timing.py](tests/tools/test_audio_mixer_ducking_timing.py)
- [tests/tools/test_audio_mixer_loudnorm_target.py](tests/tools/test_audio_mixer_loudnorm_target.py)
- [tests/tools/test_audio_mixer_multichannel_delay.py](tests/tools/test_audio_mixer_multichannel_delay.py)
- [tests/tools/test_audio_mixer_segmented_music.py](tests/tools/test_audio_mixer_segmented_music.py)
- [tests/tools/test_audio_mixer_track_fades.py](tests/tools/test_audio_mixer_track_fades.py)
- [tests/tools/test_elevenlabs_timestamps.py](tests/tools/test_elevenlabs_timestamps.py)
- [tests/tools/test_fal_elevenlabs_music.py](tests/tools/test_fal_elevenlabs_music.py)
- [tests/tools/test_fal_elevenlabs_tts.py](tests/tools/test_fal_elevenlabs_tts.py)
- [tests/tools/test_fish_audio_tts.py](tests/tools/test_fish_audio_tts.py)
- [tests/tools/test_google_tts_scoped_key.py](tests/tools/test_google_tts_scoped_key.py)
- [tests/tools/test_google_tts_voice_id_alias.py](tests/tools/test_google_tts_voice_id_alias.py)
- [tests/tools/test_music_gen_force_instrumental.py](tests/tools/test_music_gen_force_instrumental.py)
- [tests/tools/test_pixabay_music_retry.py](tests/tools/test_pixabay_music_retry.py)
- [tests/tools/test_pixabay_per_page_clamp.py](tests/tools/test_pixabay_per_page_clamp.py)
- [tests/tools/test_segmented_music_short_fades.py](tests/tools/test_segmented_music_short_fades.py)
- [tools/analysis/audio_energy.py](tools/analysis/audio_energy.py)
- [tools/analysis/dashscope_asr.py](tools/analysis/dashscope_asr.py)
- [tools/audio/audio_enhance.py](tools/audio/audio_enhance.py)
- [tools/audio/audio_mixer.py](tools/audio/audio_mixer.py)
- [tools/audio/dashscope_tts.py](tools/audio/dashscope_tts.py)
- [tools/audio/elevenlabs_tts.py](tools/audio/elevenlabs_tts.py)
- [tools/audio/fal_elevenlabs_music.py](tools/audio/fal_elevenlabs_music.py)
- [tools/audio/fal_elevenlabs_tts.py](tools/audio/fal_elevenlabs_tts.py)
- [tools/audio/fish_audio_tts.py](tools/audio/fish_audio_tts.py)
- [tools/audio/freesound_music.py](tools/audio/freesound_music.py)
- [tools/audio/google_music.py](tools/audio/google_music.py)
- [tools/audio/google_tts.py](tools/audio/google_tts.py)
- [tools/audio/inworld_tts.py](tools/audio/inworld_tts.py)
- [tools/audio/music_gen.py](tools/audio/music_gen.py)
- [tools/audio/pixabay_music.py](tools/audio/pixabay_music.py)
- [tools/graphics/dashscope_image.py](tools/graphics/dashscope_image.py)

</details>



This section covers the comprehensive audio pipeline within OpenMontage, spanning Text-to-Speech (TTS) providers (Google, ElevenLabs, Fish Audio, DashScope, Inworld, and OpenAI), AI and stock music generation (Lyria, Pixabay, Freesound, MusicGen), programmatic track mixing and ducking via `AudioMixer`, speech cleanup via `AudioEnhance`, and energy analysis.

---

## 3.4.1 TTS Provider Architecture & Adapters

OpenMontage implements a uniform provider interface (`BaseTool`) across multiple text-to-speech backends. Adapters handle provider-specific authentication, payload construction, aliasing (`voice_id`, `model_id`), and artifact generation.

Key TTS tools include:
- **Google Cloud TTS (`GoogleTTS`)**: Offers 700+ voices across 50+ languages using Neural2, WaveNet, Studio, and Chirp 3 HD tiers (`tools/audio/google_tts.py:1-191]`). Supports both scoped API keys (`GOOGLE_TTS_API_KEY`) and service accounts (`tools/audio/google_tts.py:46-52]`).
- **ElevenLabs (`ElevenLabsTTS`)**: High-fidelity neural voice synthesis and voice cloning with optional word-level timestamp output (`tools/audio/elevenlabs_tts.py:1-210]`).
- **Fish Audio (`FishAudioTTS`)**: S1/S2-generation models supporting playground `reference_id` voice cloning and inline emotion tags (`tools/audio/fish_audio_tts.py:1-193]`, [.agents/skills/fish-audio-tts/SKILL.md:1-107]()).

```mermaid
graph TD
    sub5["TTSSelector"] -->|"routes request"| g["GoogleTTS"]
    sub5 -->|"routes request"| e["ElevenLabsTTS"]
    sub5 -->|"routes request"| f["FishAudioTTS"]
    g -->|"google_tts.execute()"| api1["Google TTS API"]
    e -->|"elevenlabs_tts.execute()"| api2["ElevenLabs API"]
    f -->|"fish_audio_tts.execute()"| api3["Fish Audio API"]
```
*Sources: [tools/audio/google_tts.py:33-168](), [tools/audio/elevenlabs_tts.py:29-210](), [tools/audio/fish_audio_tts.py:31-193]()*

---

## 3.4.2 Music Generation & Stock Sources

Background music and custom sonic environments are synthesized or retrieved through dedicated adapters. A core mandate across all video pipelines is the **force-instrumental rule**: background music must be generated without competing vocals (`tests/tools/test_music_gen_force_instrumental.py:1-89]`).

- **MusicGen (`MusicGen`)**: ElevenLabs-backed music generation tool enforcing `force_instrumental=True` by default to prevent vocal collision with narration tracks (`tests/tools/test_music_gen_force_instrumental.py:85-89]`).
- **Lyria (`lyria`)**: Google-ecosystem creative music generation model accessed via agent skill packs (`.agents/skills/lyria/SKILL.md:1-50]`).
- **Pixabay Music & Freesound (`PixabayMusic`, `FreesoundMusic`)**: Stock audio source adapters supporting query filtering, attribution logging, and local cache retrieval.

```mermaid
graph TD
    md["MusicGen._generate()"] -->|"sets force_instrumental=true"| payload["JSON Payload"]
    payload -->|"POST request"| api["ElevenLabs Music API"]
    api -->|"returns audio"| out["output_path File"]
```
*Sources: [tests/tools/test_music_gen_force_instrumental.py:46-88](), [.agents/skills/lyria/SKILL.md:1-50]() (implicitly via skill definitions)*

---

## 3.4.3 Mixing, Ducking & Audio Enhancement (`AudioMixer` & `AudioEnhance`)

Once dialogue, SFX, and music tracks are produced, they are combined, ducked, and normalized using `AudioMixer` (`tools/audio/audio_mixer.py:1-166]`) and cleaned using `AudioEnhance` (`tools/audio/audio_enhance.py:1-192]`).

### `AudioMixer` Operations
`AudioMixer` supports several operational modes:
- `mix`: Layer multiple tracks with custom volumes, delays, and fade envelopes (`tools/audio/audio_mixer.py:50-54]`).
- `duck`: Automatically lower music or secondary track volume when speech/primary audio is present (`tools/audio/audio_mixer.py:55-55]`).
- `full_mix`: Combine narration tracks, music, ducking, and loudness normalization in a single FFmpeg invocation (`tools/audio/audio_mixer.py:56-58]`).
- `segmented_music`: Mix music into a video exclusively during specified temporal windows (e.g., music during talking-head segments, silence during product showcases) (`tools/audio/audio_mixer.py:59-62]`).

Loudness normalization respects the target Integrated Loudness (`loudnorm_target`), defaulting to `-16 LUFS` for podcasts or `-14 LUFS` for YouTube/TikTok platforms (`tools/audio/audio_mixer.py:135-148]`).

```mermaid
graph TD
    am["AudioMixer.execute()"] -->|"parses operation"| op{"Operation Type"}
    op -->|full_mix| graph["Build FFmpeg filter_complex"]
    op -->|duck| duckFilter["afade / sidechain compression"]
    graph -->|"run_command()"| ffmpeg["FFmpeg CLI Process"]
    duckFilter --> ffmpeg
    ffmpeg --> output["Mixed Output Audio/Video"]
```
*Sources: [tools/audio/audio_mixer.py:27-166](), [tests/tools/test_audio_mixer_track_fades.py:18-54]()*

### `AudioEnhance` Presets
`AudioEnhance` wraps FFmpeg audio filters (`-af`) to execute multi-stage speech cleanup. Available presets include:
- `clean_speech`: Highpass filter, noise gate, compression, and loudness normalization (`tools/audio/audio_enhance.py:25-35]`).
- `noise_reduce`: FFT-based noise suppression (`afftdn`) combined with highpass filtering (`tools/audio/audio_enhance.py:36-43]`).
- `podcast`: Podcast-optimized dynamics processing (`tools/audio/audio_enhance.py:48-55]`).
- `broadcast`: Broadcast-standard tight dynamics and limiter constraints (`tools/audio/audio_enhance.py:56-65]`).

---

## 3.4.4 Audio Energy Analysis

The analysis layer includes windowed energy extractors (`tools/analysis/audio_energy.py`) that evaluate audio amplitudes across temporal frames. This energy profile provides quantitative cues to stage directors for visual cut pacing, subtitle timing validation, and beat-synchronized montage editing.

```
Sources: [tools/audio/audio_mixer.py:1-166](), [tools/audio/google_tts.py:1-191](), [tools/audio/elevenlabs_tts.py:1-210](), [tools/audio/audio_enhance.py:1-192](), [tools/audio/fish_audio_tts.py:1-193](), [.agents/skills/fish-audio-tts/SKILL.md:1-107](), [tests/tools/test_music_gen_force_instrumental.py:1-88](), [tests/tools/test_pixabay_per_page_clamp.py:1-66](), [tests/contracts/test_dashscope_tools.py:1-190](), [tests/tools/test_google_tts_scoped_key.py:1-36](), [tests/tools/test_audio_mixer_track_fades.py:1-134]()
```

---

# Page: ComfyUI Local Backend

# ComfyUI Local Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/comfyui/SKILL.md](.agents/skills/comfyui/SKILL.md)
- [docs/comfyui-adapter-plan.md](docs/comfyui-adapter-plan.md)
- [tests/contracts/test_comfyui_tools.py](tests/contracts/test_comfyui_tools.py)
- [tools/_comfyui/__init__.py](tools/_comfyui/__init__.py)
- [tools/_comfyui/client.py](tools/_comfyui/client.py)
- [tools/_comfyui/metadata.py](tools/_comfyui/metadata.py)
- [tools/_comfyui/workflows/ace-step-1-t2a.json](tools/_comfyui/workflows/ace-step-1-t2a.json)
- [tools/_comfyui/workflows/flux2-txt2img.json](tools/_comfyui/workflows/flux2-txt2img.json)
- [tools/_comfyui/workflows/wan22-i2v-4step.json](tools/_comfyui/workflows/wan22-i2v-4step.json)
- [tools/_comfyui/workflows/wan22-t2v-4step.json](tools/_comfyui/workflows/wan22-t2v-4step.json)
- [tools/audio/comfyui_music.py](tools/audio/comfyui_music.py)
- [tools/graphics/comfyui_image.py](tools/graphics/comfyui_image.py)
- [tools/video/comfyui_video.py](tools/video/comfyui_video.py)

</details>



## Purpose and Scope

This page documents the ComfyUI local backend integration within OpenMontage (`tools/_comfyui/` [tools/_comfyui/__init__.py:1](), `tools/graphics/comfyui_image.py` [tools/graphics/comfyui_image.py:1-5](), `tools/video/comfyui_video.py` [tools/video/comfyui_video.py:1-6](), and `tools/audio/comfyui_music.py` [tools/audio/comfyui_music.py:1-9]()). 

OpenMontage uses ComfyUI as a robust local execution backend for image, video, and music generation. This backend bypasses limitations in standard PyTorch `diffusers` libraries—such as hardware incompatibility on newer architectures (e.g., NVIDIA Blackwell `sm_121` without stable wheel support) or lack of native quantized checkpoint loaders (`.safetensors`, NVFP4, FP8). 

---

## 1. Motivation & Architecture Overview

Standard HuggingFace `diffusers` pipelines break on newer consumer and enterprise hardware where PyTorch drivers or Flash Attention implementations lag behind hardware releases [docs/comfyui-adapter-plan.md:7-20](). ComfyUI natively resolves these issues through optimized custom execution graphs, native quantization support, and split-server capabilities [docs/comfyui-adapter-plan.md:21-28]().

The following diagram bridges natural language prompt orchestration to the physical code entities executing the ComfyUI workflows:

```mermaid
graph TD
            A["UserAgentOrchestrator"] -->|selects capability| B["VideoSelectorOrImageSelector"]
            B -->|invokes BaseTool| C["ComfyUIImageOrComfyUIVideoOrComfyUIMusic"]
            C -->|uses client| D["ComfyUIClient"]
            D -->|HTTP REST API| E["ComfyUIServerProcess"]
```

**Sources:** `docs/comfyui-adapter-plan.md:31-50` (), `tools/graphics/comfyui_image.py:45-55` (), `tools/video/comfyui_video.py:95-105` (), `tools/audio/comfyui_music.py:47-57` ()

---

## 2. `ComfyUIClient` & The Protocol

The core communication layer resides in `tools/_comfyui/client.py` [tools/_comfyui/client.py:1-111](). `ComfyUIClient` abstracts the REST API protocol into pythonic methods for job submission, polling, file downloading, and file staging [tools/_comfyui/client.py:103-132]().

### Key Methods & Endpoints

1. **`submit(workflow: dict)`**: Issues a `POST /prompt` containing the workflow in API format. Returns a `prompt_id` or raises `ComfyUIError` upon validation node errors [docs/comfyui-adapter-plan.md:117-118]().
2. **`poll(prompt_id: str, ...)`**: Periodically queries `GET /history/{prompt_id}` until terminal status is reached, extracting execution timing via `history_execution_seconds()` [tools/_comfyui/client.py:73-100, 120-121]() and formatting errors with `compact_execution_error()` [tools/_comfyui/client.py:35-58]().
3. **`download(...)`**: Calls `GET /view` using parameters (`filename`, `subfolder`, `type`) returned in the history node outputs [docs/comfyui-adapter-plan.md:94-96, 123-124]().
4. **`upload_image(...)`**: Calls `POST /upload/image` to stage local reference images into ComfyUI for image-to-video pipelines [docs/comfyui-adapter-plan.md:126-127]().

```mermaid
sequenceDiagram
            participant T as "BaseTool"
            participant C as "ComfyUIClient"
            participant S as "ComfyUIServer"
            T->>C: submit(workflow)
            C->>S: POST /prompt
            S-->>C: prompt_id
            loop Poll Until Complete
                C->>S: GET /history/{prompt_id}
                S-->>C: status & outputs
            end
            C->>S: GET /view?filename=...
            S-->>C: Binary Artifact Data
```

**Sources:** `tools/_comfyui/client.py:1-137` (), `docs/comfyui-adapter-plan.md:81-132` ()

---

## 3. Bundled Workflows & Tool Inventory

OpenMontage bundles pre-tested JSON workflow templates under `tools/_comfyui/workflows/` [tests/contracts/test_comfyui_tools.py:30-31](). Each tool wraps one or more of these templates:

| Tool Class | Capability | Default Workflow Template | Required Model Stack |
| :--- | :--- | :--- | :--- |
| `ComfyUIImage` [tools/graphics/comfyui_image.py:45-50]() | `image_generation` | `flux2-txt2img.json` [tests/contracts/test_comfyui_tools.py:139]() | FLUX.2 Dev NVFP4, Mistral text encoder, FLUX.2 VAE [tools/graphics/comfyui_image.py:38-42]() |
| `ComfyUIVideo` [tools/video/comfyui_video.py:95-100]() | `video_generation` | `wan22-t2v-4step.json` / `wan22-i2v-4step.json` [tests/contracts/test_comfyui_tools.py:140-141]() | WAN 2.2 14B FP8 high/low noise weights, UMT5 text encoder, LightX2V LoRAs [tools/video/comfyui_video.py:46-64]() |
| `ComfyUIMusic` [tools/audio/comfyui_music.py:47-52]() | `music_generation` | `ace-step-1-t2a.json` [tests/contracts/test_comfyui_tools.py:142]() | ACE-Step v1 (3.5B) checkpoint (`ace_step_v1_3.5b.safetensors`) [tools/audio/comfyui_music.py:44]() |

### Custom Workflows & Output Node Contract

All three tools allow callers to supply arbitrary custom workflows via `workflow_json` or `workflow_path` [tools/graphics/comfyui_image.py:98-105](), [tools/video/comfyui_video.py](), [tools/audio/comfyui_music.py:117-124](). Custom workflows **must** explicitly specify an `output_node` string ID (e.g., `"13"` for save image, `"16"` for save video, or `"108"` for VHS video composite) so the client knows which graph node output to download [tools/graphics/comfyui_image.py:161-169](), [.agents/skills/comfyui/SKILL.md:37-43]().

**Sources:** `tools/graphics/comfyui_image.py:37-127` (), `tools/video/comfyui_video.py:39-64` (), `tools/audio/comfyui_music.py:41-128` (), `.agents/skills/comfyui/SKILL.md:30-43` ()

---

## 4. Partner Nodes & Advanced Execution

`ComfyUIVideo` supports advanced model families beyond local open weights, including official **ComfyUI Partner Nodes** which interact with hosted provider APIs:

* **Partner Node Families (`gemini_omni_flash`, `seedance_2.5`, `minimax_h3_api`)**: Execute via ComfyUI graphs that call hosted services [tools/video/comfyui_video.py:171-176](), [.agents/skills/comfyui/SKILL.md:19-25](). These require network access, a logged-in Comfy account, and active account credits [tools/video/comfyui_video.py:108-114]().
* **Local Weights (`minimax_h3_local`, `wan2.2`)**: Execute entirely offline using local GPU VRAM with specific quantization wrappers and LoRA acceleration layers [tools/video/comfyui_video.py:137-146, 182-184]().

**Sources:** `tools/video/comfyui_video.py:108-147, 171-184` (), `.agents/skills/comfyui/SKILL.md:19-29` ()

---

## 5. Setup Offers, Model Diagnostics & Quality Gates

When a ComfyUI server is unreachable or models are missing from the local ComfyUI directory structure, the tools provide structured diagnostics:

1. **Setup Offers (`COMFYUI_SETUP_OFFER`)**: Declared in `tools/_comfyui/metadata.py` [tools/_comfyui/metadata.py:10-29](), guiding operators to configure `COMFYUI_SERVER_URL` or capability-specific overrides (`COMFYUI_IMAGE_SERVER_URL`, `COMFYUI_VIDEO_SERVER_URL`, `COMFYUI_MUSIC_SERVER_URL`) [tools/_comfyui/metadata.py:24-28]().
2. **Missing Model Payloads**: Checks required model files against server storage and returns structured error dictionaries indicating missing file names, roles, destination hints, and download links [tools/_comfyui/metadata.py:32-172](), [.agents/skills/comfyui/SKILL.md:70-72]().
3. **Temporal Latent Safeguards**: Contract tests enforce that video workflows use dedicated temporal latent nodes (e.g., `EmptyHunyuanLatentVideo` with a `length` parameter) rather than misconfigured image batch nodes (`EmptyLatentImage` with `batch_size`), preventing corrupt or strobe-like frame generation outputs [tests/contracts/test_comfyui_tools.py:181-188]().

**Sources:** `tools/_comfyui/metadata.py:1-29` (), `tests/contracts/test_comfyui_tools.py:108-132, 181-188` (), [.agents/skills/comfyui/SKILL.md:50-54, 70-74]()

---

# Page: Stock Media Sources & Clip Cache

# Stock Media Sources & Clip Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/clip_embedder.py](lib/clip_embedder.py)
- [lib/corpus.py](lib/corpus.py)
- [lib/env_loader.py](lib/env_loader.py)
- [tests/lib/test_corpus_diversify_scale.py](tests/lib/test_corpus_diversify_scale.py)
- [tests/tools/test_clip_cache.py](tests/tools/test_clip_cache.py)
- [tests/tools/test_corpus_builder_path_traversal.py](tests/tools/test_corpus_builder_path_traversal.py)
- [tests/tools/test_corpus_builder_total_failure.py](tests/tools/test_corpus_builder_total_failure.py)
- [tests/tools/test_stock_provider_detection.py](tests/tools/test_stock_provider_detection.py)
- [tests/tools/test_stock_source_adapters.py](tests/tools/test_stock_source_adapters.py)
- [tests/tools/test_stock_source_stable_id.py](tests/tools/test_stock_source_stable_id.py)
- [tools/graphics/pexels_image.py](tools/graphics/pexels_image.py)
- [tools/graphics/pixabay_image.py](tools/graphics/pixabay_image.py)
- [tools/video/clip_cache.py](tools/video/clip_cache.py)
- [tools/video/corpus_builder.py](tools/video/corpus_builder.py)
- [tools/video/pexels_video.py](tools/video/pexels_video.py)
- [tools/video/pixabay_video.py](tools/video/pixabay_video.py)
- [tools/video/stock_sources/archive_org.py](tools/video/stock_sources/archive_org.py)
- [tools/video/stock_sources/coverr.py](tools/video/stock_sources/coverr.py)
- [tools/video/stock_sources/dareful.py](tools/video/stock_sources/dareful.py)
- [tools/video/stock_sources/esa.py](tools/video/stock_sources/esa.py)
- [tools/video/stock_sources/jaxa.py](tools/video/stock_sources/jaxa.py)
- [tools/video/stock_sources/loc.py](tools/video/stock_sources/loc.py)
- [tools/video/stock_sources/mixkit.py](tools/video/stock_sources/mixkit.py)
- [tools/video/stock_sources/nara.py](tools/video/stock_sources/nara.py)
- [tools/video/stock_sources/noaa.py](tools/video/stock_sources/noaa.py)
- [tools/video/stock_sources/openverse.py](tools/video/stock_sources/openverse.py)
- [tools/video/stock_sources/pexels.py](tools/video/stock_sources/pexels.py)
- [tools/video/stock_sources/pixabay_video.py](tools/video/stock_sources/pixabay_video.py)
- [tools/video/stock_sources/videvo.py](tools/video/stock_sources/videvo.py)
- [tools/video/stock_sources/wikimedia.py](tools/video/stock_sources/wikimedia.py)

</details>



## Purpose and Scope
This section details OpenMontage's stock media acquisition layer, query resolution mechanics, caching architecture, and corpus indexing pipeline. The stock subsystem abstracts commercial APIs and public-domain archives into a uniform adapter protocol, ensuring robust B-roll collection for documentary-montage and cinematic pipelines.

---

## 1. The Stock Source Adapter Protocol & Candidate Contract
All media providers implement a stateless adapter interface that normalizes disparate search endpoints and licensing terms into unified data structures: `Candidate` and `SearchFilters` [tests/tools/test_stock_source_adapters.py:7-11](). 

- **`Candidate`**: Represents a single media asset with normalized attributes (`source`, `source_id`, `source_url`, `download_url`, `kind`, `width`, `height`, `duration`, `creator`, `license`, `source_tags`, and `thumbnail_url`).
- **`SearchFilters`**: Encapsulates pagination (`per_page`, `page`), duration boundaries (`min_duration`, `max_duration`), orientation (`landscape`, `portrait`, `square`), and resolution floors (`min_width`).
- **Stable ID Derivation**: When native identifiers are non-deterministic URLs or scraping targets, `stable_url_id(url)` generates a 64-bit cryptographic hash to guarantee cross-process identifier stability [tests/tools/test_stock_source_stable_id.py:1-22]().

```mermaid
graph TD
    A["AgentCall"] --> B["CorpusBuilder.execute"]
    B --> C["StockSource.search"]
    C --> D["CandidateNormalizer"]
    D --> E["CandidateDataclass"]
    
    subCode["Code Entity Space"]
    subCode --> F["tools/video/stock_sources/base.py"]
    subCode --> G["tools/video/corpus_builder.py"]
```
*Diagram 1: Stock media search protocol mapping agent requests to normalized candidate entities.*

Sources: `tests/tools/test_stock_source_adapters.py:7-11]`, `tests/tools/test_stock_source_stable_id.py:1-22]`, `tools/video/stock_sources/base.py`

---

## 2. Public-Domain and Commercial Adapters
OpenMontage integrates a wide array of stock sources, balancing high-curation commercial APIs with deep historical public-domain archives.

| Adapter Class | File Path | Scope | API / Mechanism |
| :--- | :--- | :--- | :--- |
| `PexelsSource` | `tools/video/stock_sources/pexels.py` | Video & Image | REST API (`/v1/videos/search`, `/v1/search`) [tools/video/stock_sources/pexels.py:25-26]() |
| `ArchiveOrgSource` | `tools/video/stock_sources/archive_org.py` | Video (Prelinger, Home Movies) | Solr Advanced Search + Metadata Fetch [tools/video/stock_sources/archive_org.py:44-46]() |
| `WikimediaSource` | `tools/video/stock_sources/wikimedia.py` | Video & Image | MediaWiki CirrusSearch API (`ns=6`) [tools/video/stock_sources/wikimedia.py:18-78]() |
| `MixkitSource` | `tools/video/stock_sources/mixkit.py` | Video | BeautifulSoup Scrape + Schema.org JSON-LD [tools/video/stock_sources/mixkit.py:32-48]() |
| `CoverrSource` | `tools/video/stock_sources/coverr.py` | Video | REST API (`api.coverr.co/videos`) [tools/video/stock_sources/coverr.py:27]() |
| `NARASource` | `tools/video/stock_sources/nara.py` | Video & Image | NARA Catalog API v2 (`/records/search`) [tools/video/stock_sources/nara.py:37]() |
| `NOAASource` | `tools/video/stock_sources/noaa.py` | Video & Image | Ocean Exploration Portal Scrape [tools/video/stock_sources/noaa.py:30]() |

Each adapter provides an `is_available()` probe and implements `search(query, filters)` and `download(candidate, out_path)` [tools/video/stock_sources/pexels.py:53-105]().

Sources: `tools/video/stock_sources/pexels.py:25-105]`, `tools/video/stock_sources/archive_org.py:44-46]`, `tools/video/stock_sources/wikimedia.py:18-78]`, `tools/video/stock_sources/mixkit.py:32-48]`, `tools/video/stock_sources/coverr.py:27]`, `tools/video/stock_sources/nara.py:37]`, `tools/video/stock_sources/noaa.py:30]`

---

## 3. Query Cascade & Text Normalization
Sparse historical catalogs (such as Wikimedia Commons and Archive.org) use strict AND-join query semantics by default, frequently causing complex multi-word documentary prompts to yield zero results. Adapters solve this via a **Query Cascade** (`_build_search_queries`) that steps down from specific to broad [tools/video/stock_sources/wikimedia.py:56-67]().

1. **Full Query**: Preserves the complete user query string with filetype filters (`filetype:video "1950s family watching television"`) [tests/tools/test_stock_source_adapters.py:39-42]()
2. **Top-2 OR / Distinctive Tokens**: Strips stop words (`the`, `and`, `for`), source hints (`prelinger`, `archive`), and year tokens. Picks the two longest non-year tokens for an optimized intersection [tests/tools/test_stock_source_adapters.py:65-79](), [tools/video/stock_sources/wikimedia.py:166-178]().
3. **Single Best Token**: Falls back to the single longest distinctive token as a last resort [tools/video/stock_sources/wikimedia.py:180-182]().

```mermaid
graph TD
    A["RawUserQuery"] --> B["StopWordAndHintStripper"]
    B --> C["TokenLengthSorter"]
    C --> D["CascadeStageFull"]
    C --> E["CascadeStageTop2Or"]
    C --> F["CascadeStageSingleBest"]
    
    D --> G["WikimediaSource.search"]
    E --> G
    F --> G
    
    subCode["Code Entity Space"]
    subCode --> H["tools/video/stock_sources/wikimedia.py:_build_search_queries"]
    subCode --> I["tools/video/stock_sources/archive_org.py:_build_queries"]
```
*Diagram 2: Query cascade execution flow breaking down natural language queries into prioritized search terms.*

Sources: `tests/tools/test_stock_source_adapters.py:39-79]`, `tools/video/stock_sources/wikimedia.py:56-182]`, `tools/video/stock_sources/archive_org.py:79-95]`

---

## 4. ClipCache LRU Store
To prevent redundant multi-gigabyte downloads across independent project runs, OpenMontage implements a process-safe, LRU-evicted local cache located at `~/.openmontage/clips_cache/` [tools/video/clip_cache.py:1-102]().

- **Configuration**: Overridable via `OPENMONTAGE_CACHE_DIR` and size-capped via `OPENMONTAGE_CACHE_MAX_GB` (default: 20 GB) [tools/video/clip_cache.py:92-120]().
- **Manifest Architecture**: Stored as an atomic JSONL file (`cache_manifest.jsonl`) tracking `CacheEntry` items [tools/video/clip_cache.py:21-36](). Mutations rewrite files atomically using `os.replace` [tools/video/clip_cache.py:21-26]().
- **File Locking**: Serializes concurrent multi-process writes using `filelock` with a fallback exclusive-create retry mechanism [tools/video/clip_cache.py:28-32]().
- **Hard-Linking Optimization**: When a cache hit occurs, `ClipCache.try_link()` creates a hard link on the same filesystem (falling back to `shutil.copy2` across partitions), making corpus staging virtually instantaneous [tools/video/clip_cache.py:33-37]().

Sources: `tools/video/clip_cache.py:1-170]`

---

## 5. Corpus Builder & CLIP Embedder
The `CorpusBuilder` tool (`tools/video/corpus_builder.py`) orchestrates the end-to-end ingestion pipeline for documentary-montage workflows [tools/video/corpus_builder.py:1-53]().

```mermaid
graph TD
    A["CorpusBuilder.execute"] --> B["FanOutStockSearch"]
    B --> C["ClipCache.try_link"]
    C -- "Miss" --> D["SourceAdapter.download"]
    D --> E["ClipCache.ingest"]
    C -- "Hit" --> F["StagedLocalFile"]
    E --> F
    F --> G["ThumbnailExtractor OpenCV"]
    G --> H["ClipEmbedder CLIP Vector Pool"]
    H --> I["Corpus.add & Corpus.save"]

    subCode["Code Entity Space"]
    subCode --> J["tools/video/corpus_builder.py:CorpusBuilder"]
    subCode --> K["tools/video/clip_cache.py:ClipCache"]
    subCode --> L["lib/corpus.py:Corpus"]
    subCode --> M["lib/clip_embedder.py"]
```
*Diagram 3: Corpus Builder and ClipCache data synchronization and embedding pipeline.*

### Pipeline Execution Steps
1. **Fan-Out Search**: Iterates over agent-provided `queries` across enabled stock adapters [tools/video/corpus_builder.py:11-14]().
2. **Cache Interception**: Checks `ClipCache` for existing bytes by `clip_id`, hard-linking cached files when available [tools/video/clip_cache.py:6-9]().
3. **Thumbnail & Motion Extraction**: Extracts evenly-spaced frames using OpenCV (`cv2`) and computes a lightweight motion score (mean absolute difference between frames) [tools/video/corpus_builder.py:16-19]().
4. **Dual-Channel Embedding**: Passes thumbnails and metadata tags through CLIP (`lib/clip_embedder.py`), generating 512-dimensional vector indices for downstream semantic retrieval [tools/video/corpus_builder.py:22-26]().
5. **Atomic Corpus Materialization**: Appends metadata records to project-local JSONL corpora and saves index buffers once per run [tools/video/corpus_builder.py:27-28]().

Sources: `tools/video/corpus_builder.py:1-53]`, `tools/video/clip_cache.py:1-59]`, `lib/corpus.py`, `lib/clip_embedder.py`

---

# Page: Editing, Enhancement & Analysis Tools

# Editing, Enhancement & Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diagram.png](diagram.png)
- [tests/contracts/test_video_stitch_workspaces.py](tests/contracts/test_video_stitch_workspaces.py)
- [tests/tools/test_auto_reframe_display_geometry.py](tests/tools/test_auto_reframe_display_geometry.py)
- [tests/tools/test_auto_reframe_explicit_size.py](tests/tools/test_auto_reframe_explicit_size.py)
- [tests/tools/test_caption_workspace_isolation.py](tests/tools/test_caption_workspace_isolation.py)
- [tests/tools/test_color_grade_filters.py](tests/tools/test_color_grade_filters.py)
- [tests/tools/test_enhancement_basicsr_compat.py](tests/tools/test_enhancement_basicsr_compat.py)
- [tests/tools/test_export_bundle.py](tests/tools/test_export_bundle.py)
- [tests/tools/test_frame_sampler_current_run.py](tests/tools/test_frame_sampler_current_run.py)
- [tests/tools/test_frame_sampler_short_scenes.py](tests/tools/test_frame_sampler_short_scenes.py)
- [tests/tools/test_green_screen_chromakey.py](tests/tools/test_green_screen_chromakey.py)
- [tests/tools/test_green_screen_workspace_isolation.py](tests/tools/test_green_screen_workspace_isolation.py)
- [tests/tools/test_local_concat_quoted_paths.py](tests/tools/test_local_concat_quoted_paths.py)
- [tests/tools/test_local_video_cache_inputs.py](tests/tools/test_local_video_cache_inputs.py)
- [tests/tools/test_minicut_media.py](tests/tools/test_minicut_media.py)
- [tests/tools/test_minicut_music_fit.py](tests/tools/test_minicut_music_fit.py)
- [tests/tools/test_minicut_sfx.py](tests/tools/test_minicut_sfx.py)
- [tests/tools/test_minicut_upscale.py](tests/tools/test_minicut_upscale.py)
- [tests/tools/test_silence_detection_failure.py](tests/tools/test_silence_detection_failure.py)
- [tests/tools/test_silence_speed_timeline.py](tests/tools/test_silence_speed_timeline.py)
- [tests/tools/test_subtitle_corrections.py](tests/tools/test_subtitle_corrections.py)
- [tests/tools/test_subtitle_escaping.py](tests/tools/test_subtitle_escaping.py)
- [tests/tools/test_subtitle_timestamps.py](tests/tools/test_subtitle_timestamps.py)
- [tests/tools/test_video_trimmer_workspaces.py](tests/tools/test_video_trimmer_workspaces.py)
- [tests/tools/test_video_understand_sampling.py](tests/tools/test_video_understand_sampling.py)
- [tools/analysis/frame_sampler.py](tools/analysis/frame_sampler.py)
- [tools/analysis/video_understand.py](tools/analysis/video_understand.py)
- [tools/audio/minicut_music.py](tools/audio/minicut_music.py)
- [tools/audio/minicut_music_fit.py](tools/audio/minicut_music_fit.py)
- [tools/audio/minicut_sfx.py](tools/audio/minicut_sfx.py)
- [tools/audio/minicut_tts.py](tools/audio/minicut_tts.py)
- [tools/avatar/lip_sync.py](tools/avatar/lip_sync.py)
- [tools/avatar/talking_head.py](tools/avatar/talking_head.py)
- [tools/enhancement/_basicsr_compat.py](tools/enhancement/_basicsr_compat.py)
- [tools/enhancement/color_grade.py](tools/enhancement/color_grade.py)
- [tools/enhancement/face_enhance.py](tools/enhancement/face_enhance.py)
- [tools/enhancement/face_restore.py](tools/enhancement/face_restore.py)
- [tools/enhancement/minicut_upscale.py](tools/enhancement/minicut_upscale.py)
- [tools/enhancement/upscale.py](tools/enhancement/upscale.py)
- [tools/graphics/minicut_image.py](tools/graphics/minicut_image.py)
- [tools/minicut_cli.py](tools/minicut_cli.py)
- [tools/minicut_tool.py](tools/minicut_tool.py)
- [tools/publishers/export_bundle.py](tools/publishers/export_bundle.py)
- [tools/subtitle/subtitle_gen.py](tools/subtitle/subtitle_gen.py)
- [tools/video/_shared.py](tools/video/_shared.py)
- [tools/video/auto_reframe.py](tools/video/auto_reframe.py)
- [tools/video/green_screen_composite.py](tools/video/green_screen_composite.py)
- [tools/video/green_screen_processor.py](tools/video/green_screen_processor.py)
- [tools/video/silence_cutter.py](tools/video/silence_cutter.py)
- [tools/video/video_stitch.py](tools/video/video_stitch.py)
- [tools/video/video_trimmer.py](tools/video/video_trimmer.py)

</details>



This page details the editing, enhancement, and analysis tools located in the `tools/` package of OpenMontage [tools/base_tool.py:1-40](). These tools act as deterministic Python and FFmpeg-backed operators that perform temporal cuts, spatial reframing, color grading, AI enhancement, caption generation, video understanding, and integration with the MiniCut local CLI.

---

## 1. Temporal Editing: Silence Cutter, Trimmer & Stitcher

Temporal manipulation tools execute cut, trim, speed adjustments, and multi-clip assembly via FFmpeg command wrappers inheriting from `BaseTool` [tools/base_tool.py:16-24]().

### Silence Cutter (`SilenceCutter`)
The `SilenceCutter` tool (`tools/video/silence_cutter.py`) detects silent segments in audio tracks and executes automated jump cuts, fast-forwards, or timeline analysis markers [tools/video/silence_cutter.py:1-12]().

- **Detection**: Uses FFmpeg's `silencedetect` audio filter based on `silence_threshold_db` and `min_silence_duration` [tools/video/silence_cutter.py:67-76]().
- **Modes**:
  - `remove`: Eliminates silent blocks entirely, adjusting presentation timestamps (PTS) to create tight jump cuts [tools/video/silence_cutter.py:8]().
  - `speed_up`: Compresses silence using `atempo` and `setpts` factors (`silence_speed_factor`) [tools/video/silence_cutter.py:9]().
  - `mark`: Emits a JSON artifact detailing timestamps without rendering video [tools/video/silence_cutter.py:10]().

```python
# Core silence detection and speech inversion flow in SilenceCutter
silences = self._detect_silence(input_path, threshold_db, min_dur)
speech_segments = self._compute_speech_segments(silences, total_duration, padding)
```
*Sources: [tools/video/silence_cutter.py:111-150]()*

### Video Trimmer (`VideoTrimmer`)
`VideoTrimmer` (`tools/video/video_trimmer.py`) handles point-to-point cuts, speed changes, and multi-segment concatenations [tools/video/video_trimmer.py:1-6]().
- **Codec Routing**: Under `codec="auto"`, cutting starting from `0` utilizes lossless stream copying (`-c copy`), whereas mid-stream cuts automatically engage re-encoding (`-c:v libx264`) to guarantee frame accuracy [tools/video/video_trimmer.py:74-82]().
- **Timestamp Correction**: Input-side seeking (`-ss` before `-i`) is paired with `-avoid_negative_ts make_zero` to preserve proper timebases for downstream subtitle renderers [tools/video/video_trimmer.py:135-150]().

### Video Stitcher (`VideoStitch`)
`VideoStitch` (`tools/video/video_stitch.py`) coordinates multi-clip composition, transitions (`crossfade`, `fade`), and spatial layouts (`side_by_side`, `vertical_stack`, `picture_in_picture`) [tools/video/video_stitch.py:1-7](). Preflight checks validate input resolution, codecs, and frame rates before constructing complex FFmpeg filter graphs (`-filter_complex`) [tools/video/video_stitch.py:155-180]().

```mermaid
graph TD
    A["InputClips"] --> B["VideoStitch.execute"]
    B --> C{Operation Type}
    C -->|validate| D["_validate"]
    C -->|stitch| E["_stitch (Concat / Crossfade)"]
    C -->|spatial| F["_spatial (PiP / Stack)"]
    E --> G["FFmpeg Filtergraph"]
    F --> G
    G --> H["Output Video"]
```
*Sources: [tools/video/video_stitch.py:155-180]()*

---

## 2. Spatial & Geometric Tools: Auto-Reframe & Green Screen

### Auto-Reframe (`AutoReframe`)
`AutoReframe` (`tools/video/auto_reframe.py`) converts video aspect ratios (e.g., landscape `16:9` to portrait `9:16`) while keeping subjects centered [tools/video/auto_reframe.py:1-10]().
- **Face Tracking**: Integrates MediaPipe/OpenCV landmark tracking data (`face_tracking_json`) to generate smoothed bounding box trajectories [tools/video/auto_reframe.py:10-12](). If tracking data is missing, it falls back gracefully to a static center crop [tools/video/auto_reframe.py:176-179]().
- **Smoothing**: Applies a moving average window (`smoothing_window`) over frame coordinates to prevent jittery camera pans [tools/video/auto_reframe.py:94-99]().

### Green Screen Processor (`GreenScreenProcessor`)
`GreenScreenProcessor` (`tools/video/green_screen_processor.py`) removes green/blue screen backgrounds via FFmpeg chromakey filters or AI segmentation (`rembg`) [tools/video/green_screen_processor.py:1-11]().
- **Method Selection**: Supports `auto`, `chromakey`, or `rembg` [tools/video/green_screen_processor.py:74-79]().
- **Scale Resolution Fix**: Background generation utilizes `scale2ref` filters rather than static `1x1` buffers to prevent output frame collapse during color keying composites [tools/video/green_screen_processor.py:168-175]().

```mermaid
graph TD
    subcode["Code Entity Space: tools/video/green_screen_processor.py"]
        A["GreenScreenProcessor.execute"] --> B{"Method Selection"}
        B -->|chromakey| C["_process_chromakey"]
        B -->|rembg| D["_process_rembg"]
        C --> E["scale2ref & chromakey Filtergraph"]
        D --> F["AI Segmentation (rembg)"]
        E --> G["_reconstruct_video"]
        F --> G
    end
```
*Sources: [tools/video/green_screen_processor.py:116-185](), [tests/tools/test_green_screen_chromakey.py:25-68]()*

---

## 3. Enhancement, Color Grading & Restoration Tools

### Color Grading (`ColorGrade`)
`ColorGrade` (`tools/enhancement/color_grade.py`) applies cinematic color adjustments using FFmpeg filterchains (`colorbalance`, `curves`, `eq`) or external `.cube` LUT files [tools/enhancement/color_grade.py:1-5]().
- **Profiles**: Built-in presets include `cinematic_warm`, `cinematic_cool`, `moody_dark`, `bright_clean`, `vintage_film`, `high_contrast`, and `neutral` [tools/enhancement/color_grade.py:25-81]().
- **Filter Assembly**: Validates color balance parameters to prevent invalid channel option errors (e.g., rejecting unsupported midtone options in legacy profiles) [tools/enhancement/color_grade.py:56-65]().

### Upscaling & Face Restoration
- **`Upscale` & `FaceRestore`**: Located in `tools/enhancement/upscale.py` and `tools/enhancement/face_restore.py`, these tools leverage neural upscalers (ESRGAN/Real-ESRGAN via BasicSR compatibility layers) and face enhancement models to restore artifact-heavy or low-resolution video frames.
- **MiniCut Upscale (`minicut_upscale.py`)**: Offloads heavy upscaling tasks to the local MiniCut CLI runtime while keeping tracking and job metadata synchronized.

---

## 4. Analysis, Subtitles & Understanding Tools

### Subtitle Generation (`SubtitleGen`)
`SubtitleGen` (`tools/subtitle/subtitle_gen.py`) converts word-level timestamps from transcribers into `.srt`, `.vtt`, or `.caption.json` files [tools/subtitle/subtitle_gen.py:1-6]().
- **Corrections Dictionary**: Applies case-insensitive word substitutions (`corrections`) to fix common ASR misrecognitions before chunking cues [tools/subtitle/subtitle_gen.py:64-72]().
- **Formatting**: Respects strict limits on characters per line (`max_chars_per_line`) and words per cue (`max_words_per_cue`) [tools/subtitle/subtitle_gen.py:57-58]().

```python
# Subtitle generation segment correction and cue building
if corrections:
    segments = self._apply_corrections(segments, corrections)
cues = self._build_cues(segments, max_words, max_chars)
```
*Sources: [tools/subtitle/subtitle_gen.py:94-100]()*

### Frame Sampler (`FrameSampler`)
`FrameSampler` (`tools/analysis/frame_sampler.py`) extracts representative frames for AI analysis or thumbnails using `interval`, `count`, `timestamps`, or `scene_guided` strategies [tools/analysis/frame_sampler.py:1-5](). Execution isolates frames inside temporary directories to prevent stale workspace pollution [tools/analysis/frame_sampler.py:117-120]().

### Video Understanding (`VideoUnderstand`)
`VideoUnderstand` (`tools/analysis/video_understand.py`) coordinates multimodal frame sampling and VLM inference to analyze narrative structure, detect visual anomalies, and summarize clip content.

---

## 5. MiniCut CLI & Auxiliary Runtimes

### MiniCut CLI Wrapper (`minicut_cli.py`)
`tools/minicut_cli.py` acts as a secure integration layer for the public `minicut` command-line utility [tools/minicut_cli.py:1-12]().
- **Pricing & Consent Gate**: The CLI prices requests for free (`NEEDS_YES` exit code `3`) without sending data until confirmed with an approval signature [tools/minicut_cli.py:31-36]().
- **Idempotency**: Carries the CLI's idempotency key and quote fingerprint to prevent double-charging on timeouts or retries [tools/minicut_cli.py:106-115]().

```mermaid
graph TD
    subcode["Code Entity Space: tools/minicut_cli.py"]
        A["minicut_cli.quote"] -->|run minicut gen| B{Exit Code?}
        B -->|NEEDS_YES (3)| C["minicut_cli.needs_yes"]
        C -->|User Approval| D["minicut_cli.send"]
        D -->|--yes & --key| E["minicut_cli.collect"]
        E --> F["Local Library Artifact"]
    end
```
*Sources: [tools/minicut_cli.py:31-174]()*

### Export Bundle (`ExportBundle`)
`tools/publishers/export_bundle.py` gathers project deliverables, subtitle files, metadata json manifests, and rendered video assets into structured release archives for distribution.

---

## Summary of Tool Capabilities

| Tool Class | Capability Family | Primary Provider | Key Options / Modes |
| :--- | :--- | :--- | :--- |
| `SilenceCutter` | `video_post` | `ffmpeg` | `remove`, `speed_up`, `mark` |
| `VideoTrimmer` | `video_post` | `ffmpeg` | `cut`, `speed`, `concat` |
| `VideoStitch` | `video_post` | `ffmpeg` | `stitch`, `crossfade`, `spatial` |
| `AutoReframe` | `video_post` | `ffmpeg` | `portrait`, `square`, `landscape` |
| `GreenScreenProcessor` | `video_post` | `ffmpeg` / `rembg` | `auto`, `chromakey`, `rembg` |
| `ColorGrade` | `enhancement` | `ffmpeg` | Presets (`cinematic_warm`), `.cube` |
| `SubtitleGen` | `subtitle` | `openmontage` | `srt`, `vtt`, `json`, `corrections` |
| `FrameSampler` | `analysis` | `ffmpeg` | `interval`, `count`, `timestamps`, `scene_guided` |
| `MiniCutMusicFit` | `music_generation` | `minicut` | Score-to-cuts, offline local WAV render |

*Sources: [tools/video/silence_cutter.py:34-54](), [tools/video/video_trimmer.py:29-49](), [tools/video/video_stitch.py:31-60](), [tools/video/auto_reframe.py:45-68](), [tools/video/green_screen_processor.py:38-60](), [tools/enhancement/color_grade.py:84-102](), [tools/subtitle/subtitle_gen.py:27-42](), [tools/analysis/frame_sampler.py:28-50](), [tools/audio/minicut_music_fit.py:122-140]()*

---

# Page: Composition & Rendering Runtimes

# Composition & Resolution Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [remotion-composer/src/Explainer.tsx](remotion-composer/src/Explainer.tsx)
- [remotion-composer/src/Root.tsx](remotion-composer/src/Root.tsx)
- [tests/tools/test_caption_props_passthrough.py](tests/tools/test_caption_props_passthrough.py)
- [tests/tools/test_documentary_governance.py](tests/tools/test_documentary_governance.py)
- [tests/tools/test_remotion_diagnostics.py](tests/tools/test_remotion_diagnostics.py)
- [tests/tools/test_video_compose_chart_palette.py](tests/tools/test_video_compose_chart_palette.py)
- [tests/tools/test_video_compose_profile_aspect.py](tests/tools/test_video_compose_profile_aspect.py)
- [tools/video/video_compose.py](tools/video/video_compose.py)

</details>



This page covers how edit decisions, asset manifests, and audio tracks are transformed into final rendered pixels across OpenMontage's three technical rendering engines: Remotion, HyperFrames, and FFmpeg. The core orchestration layer acts as a strict bridge between high-level agent instructions and low-level rendering pipelines, enforcing anti-silent-swap governance and deterministic execution.

For detailed explorations of specific subsystems, refer to the child pages:
- [VideoCompose Orchestration](#4.1)
- [Remotion Composer](#4.2)
- [Captions & Subtitles Rendering](#4.3)
- [HyperFrames & Ink Theater Runtimes](#4.4)
- [Style Playbooks & Theming](#4.5)

---

## Runtime Routing & Architecture Overview

When an agent finalizes production planning, the rendering path is locked into `edit_decisions.render_runtime`. OpenMontage supports three distinct execution backends managed via `VideoCompose` in `tools/video/video_compose.py`:

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Agent Edit Decisions"] --> B["Render Runtime Selection"]
    end

    subgraph CodeEntity["Code Entity Space"]
        B --> C["VideoCompose execution in tools/video/video_compose.py"]
        C --> D{"render_runtime"}
        D -->|"remotion"| E["Root in remotion-composer/src/Root.tsx"]
        D -->|"hyperframes"| F["HyperFrames CLI & HTML/GSAP Engine"]
        D -->|"ffmpeg"| G["FFmpeg Concat & Transcode Pipeline"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: [tools/video/video_compose.py:1-30](), [remotion-composer/src/Root.tsx:1-25]*

---

## 4.1 VideoCompose Orchestration

The `VideoCompose` class in `tools/video/video_compose.py` provides the central pipeline-facing orchestration surface [tools/video/video_compose.py:3-7]. It handles operations such as `compose`, `render`, `remotion_render`, `burn_subtitles`, `overlay`, and `encode` [tools/video/video_compose.py:84-95]. 

Runtime locking prevents silent fallbacks if a requested backend (such as HyperFrames or Remotion) is missing or unconfigured [tools/video/video_compose.py:26-28]. Preflight diagnostics check binary availability via `shutil.which` and validate metadata integrity before subprocess invocation.

For deep dives into runtime locking, atelier mode, and media staging, see [VideoCompose Orchestration](#4.1).

*Sources: [tools/video/video_compose.py:1-163](), [tests/tools/test_documentary_governance.py:113-140]()*

---

## 4.2 Remotion Composer

Remotion serves as the primary frame-accurate rendering engine for data-driven explainers, cinematic montages, and talking heads. The composition registry is defined in `remotion-composer/src/Root.tsx`, mounting components like `Explainer` [remotion-composer/src/Explainer.tsx:1-13], `CinematicRenderer`, and `TalkingHead` [remotion-composer/src/Root.tsx:136-194].

Themes, typography loaders (such as Space Grotesk), and chart generators provide rich motion graphics out-of-the-box while maintaining strict styling contracts.

For details on the component library, scene structures, and setup, see [Remotion Composer](#4.2).

*Sources: [remotion-composer/src/Explainer.tsx:1-38](), [remotion-composer/src/Root.tsx:1-122]*

---

## 4.3 Captions & Subtitles Rendering

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        H["Word-Level Transcript & Captions"] --> I["Subtitle Styling & Customization"]
    end

    subgraph CodeEntity["Code Entity Space"]
        I --> J["RemotionCaptionBurn in tools/video/remotion_caption_burn.py"]
        J --> K["CaptionOverlay Component in remotion-composer/src/components/CaptionOverlay.tsx"]
        K --> L["Subtitle Fallback via FFmpeg Burn-In"]
    end

    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
```
*Sources: [tests/tools/test_caption_props_passthrough.py:1-45](), [remotion-composer/src/Explainer.tsx:22-23]*

Word-level karaoke captions and Thai/RTL tokenization are managed via `RemotionCaptionBurn` and the React `CaptionOverlay` component [tests/tools/test_caption_props_passthrough.py:1-20]. Subtitle properties (`captionProps`) are seamlessly passed through edit decision artifacts down into Remotion renders [tests/tools/test_caption_props_passthrough.py:52-63]. When Remotion is bypassed or unavailable, an FFmpeg subtitle fallback burns ASS/SRT files directly into the stream.

For implementation details on tokenization, RTL contracts, and karaoke effects, see [Captions & Subtitles Rendering](#4.3).

*Sources: [tests/tools/test_caption_props_passthrough.py:1-127]*

---

## 4.4 HyperFrames & Ink Theater Runtimes

HyperFrames provides an HTML/CSS/GSAP-based composition path for kinetic typography, web-to-video promos, and rapid interactive blocks. Alongside HyperFrames, the `ink-theater` JS puppet and motion capture animation toolkit allows complex character setups and creative scripting within web tech stacks.

For details on HyperFrames tools, skill integrations, and puppet runtimes, see [HyperFrames & Ink Theater Runtimes](#4.4).

*Sources: [tools/video/video_compose.py:12-14]*

---

## 4.5 Style Playbooks & Theming

Visual identity is governed by `styles/*.yaml` playbooks which define color palettes, typography contracts, and chart styling [tests/tools/test_video_compose_chart_palette.py:1-6]. `VideoCompose` translates playbook definitions into Remotion `ThemeConfig` objects, ensuring top-level and nested `chart_palette` fields take precedence over default theme mappings [tests/tools/test_video_compose_chart_palette.py:23-45].

For playbook schemas, contrast rules, and taste governance, see [Style Playbooks & Theming](#4.5).

*Sources: [remotion-composer/src/Root.tsx:24-40](), [tests/tools/test_video_compose_chart_palette.py:1-45]*

---

# Page: VideoCompose Orchestration

# VideoCompose Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [remotion-composer/src/Explainer.tsx](remotion-composer/src/Explainer.tsx)
- [remotion-composer/src/Root.tsx](remotion-composer/src/Root.tsx)
- [skills/meta/animation-runtime-selector.md](skills/meta/animation-runtime-selector.md)
- [skills/meta/bespoke-composition.md](skills/meta/bespoke-composition.md)
- [skills/meta/reviewer.md](skills/meta/reviewer.md)
- [skills/pipelines/animation/proposal-director.md](skills/pipelines/animation/proposal-director.md)
- [skills/pipelines/explainer/proposal-director.md](skills/pipelines/explainer/proposal-director.md)
- [tests/tools/test_caption_props_passthrough.py](tests/tools/test_caption_props_passthrough.py)
- [tests/tools/test_documentary_governance.py](tests/tools/test_documentary_governance.py)
- [tests/tools/test_remotion_diagnostics.py](tests/tools/test_remotion_diagnostics.py)
- [tests/tools/test_video_compose_chart_palette.py](tests/tools/test_video_compose_chart_palette.py)
- [tests/tools/test_video_compose_profile_aspect.py](tests/tools/test_video_compose_profile_aspect.py)
- [tools/video/video_compose.py](tools/video/video_compose.py)

</details>



## Purpose and Scope
`VideoCompose` (`tools/video/video_compose.py`) is the primary pipeline-facing orchestration surface for video composition and rendering within OpenMontage. It takes high-level artifacts such as `edit_decisions`, `asset_manifest`, and audio streams, enforcing budget and runtime locks established during the proposal stage. It delegates execution to underlying technical runtimes (`remotion`, `hyperframes`, or `ffmpeg`) without permitting silent fallback or runtime swapping.

Sources: `[tools/video/video_compose.py:1-29]()`

---

## 1. Core Operations and Input Schema
The `VideoCompose` tool exposes an input schema supporting multiple distinct operations: `compose`, `render`, `remotion_render`, `burn_subtitles`, `overlay`, and `encode`.

```
+-----------------------------------------------------------------+
|                        VideoCompose.execute                     |
|                                                                 |
|  operation == "render" --------> _render()                      |
|  operation == "compose" -------> _compose()                     |
|  operation == "remotion_render"> _remotion_render()             |
|  operation == "burn_subtitles"-> _burn_subtitles()              |
|  operation == "overlay" -------> _overlay()                     |
|  operation == "encode" --------> _encode()                      |
+-----------------------------------------------------------------+
```

- **`compose`**: Low-level concatenation of raw cuts, audio tracks, and burned subtitles via FFmpeg.
- **`render`**: High-level composition handler. Resolves asset IDs from `asset_manifest`, validates preflight conditions, and auto-routes based on `edit_decisions.render_runtime`.
- **`remotion_render`**: Invokes the Node.js Remotion renderer directly using a generated JSON props payload.
- **`burn_subtitles`**: Injects subtitle files (or ASS styles) directly into video tracks.
- **`overlay`**: Composites graphic or visual overlays onto a base video stream.
- **`encode`**: Re-encodes media to target codecs and profiles (e.g., YouTube Shorts format preserving SAR/DAR aspects).

Sources: `[tools/video/video_compose.py:80-96]()`, `[tests/tools/test_video_compose_profile_aspect.py:16-37]()`

---

## 2. Runtime Routing & Engine Governance
Routing is strictly governed by `edit_decisions.render_runtime`, which is locked during the proposal stage. Three core engines are supported:

1. **`remotion`**: React-based frame-accurate rendering via `npx remotion render`. Manages scene component libraries, word-level karaoke captions, and specialized renderers like `CinematicRenderer` and `Explainer`.
2. **`hyperframes`**: HTML/CSS/GSAP composition via `hyperframes_compose`. Handles kinetic typography, product promos, and registry blocks.
3. **`ffmpeg`**: Low-level video cutting and stitching via FFmpeg concat filters, used when explicit video-only operations are requested.

### Runtime Governance Rules
- **No Silent Swaps**: If a locked runtime (e.g., `render_runtime: "hyperframes"`) is unavailable on the host machine, `VideoCompose` surfaces a structured blocker rather than silently substituting Remotion or FFmpeg.
- **Preflight Diagnostics**: Tool metadata and preflight checks inspect system binaries (`ffmpeg`, `npx`) and environment capabilities to establish valid execution envelopes.

```mermaid
graph TD
    A["edit_decisions.render_runtime"] --> B{"Runtime Type"}
    B -->|"remotion"| C["Remotion Engine / Root.tsx"]
    B -->|"hyperframes"| D["HyperFrames HTML/GSAP"]
    B -->|"ffmpeg"| E["FFmpeg Concat/Trim"]
    C --> F["_remotion_render()"]
    D --> G["hyperframes_compose"]
    E --> H["_compose()"]
```

Sources: `[tools/video/video_compose.py:7-29]()`, `[tests/tools/test_documentary_governance.py:113-140]()`

---

## 3. Renderer Family Mapping & Atelier Mode
Authoring modes are orthogonal to technical runtimes. OpenMontage separates configuration into three dimensions locked at the proposal stage:
- **`renderer_family`**: The creative grammar (e.g., `explainer-data`, `documentary-montage`, `animation-first`).
- **`render_runtime`**: The technical execution engine (`remotion`, `hyperframes`, `ffmpeg`).
- **`composition_mode`**: Either `templated` (assembling stock `cut.type` scene blocks) or `atelier` (hand-authoring bespoke code).

```mermaid
graph TD
    subgraph "Orchestration Layer"
        ED["edit_decisions"] --> RF["renderer_family"]
        ED --> RR["render_runtime"]
        ED --> CM["composition_mode"]
    end
    subgraph "Remotion Integration"
        RF -->|"explainer-data"| RT1["Explainer (Root.tsx)"]
        RF -->|"documentary-montage"| RT2["CinematicRenderer (Root.tsx)"]
        CM -->|"templated"| REG["Stock Scene Registry"]
        CM -->|"atelier"| ATL["_render_via_atelier / projects/"]
    end
```

### Remotion Composition Registry
The Remotion root configuration (`remotion-composer/src/Root.tsx`) registers compositions and theme configurations (`THEMES`), mapping families to components such as `Explainer`, `CinematicRenderer`, and `TalkingHead`.

Sources: `[skills/meta/bespoke-composition.md:15-38]()`, `[remotion-composer/src/Root.tsx:1-121]()`, `[tests/tools/test_documentary_governance.py:109-111]()`

---

## 4. Media Staging, Diagnostics & Robustness
To ensure reliability during complex rendering jobs, `VideoCompose` implements comprehensive diagnostic captures and timeout controls.

- **Remotion Stderr Tail Capture**: Failed `npx remotion render` executions capture process stderr and surface the root error cause instead of returning an opaque exit status.
- **Timeout and Concurrency Control**: Supports configurable parameters such as `remotion_timeout_ms` (passed as `--timeout=...` to Remotion with scaled subprocess guard rails) and `--concurrency`.
- **Browser Executable Passthrough**: Allows agents or test harnesses to provide custom Chromium/Chrome binaries via `remotion_browser_executable`.
- **Subtitle & Caption Props Forwarding**: Subtitle styles (`caption_props`) from `edit_decisions.subtitles` are forwarded cleanly into Remotion component inputs like `CaptionOverlay`.

```mermaid
graph TD
    REQ["VideoCompose._remotion_render()"] --> SUB["subprocess.run(npx remotion render)"]
    SUB -->|"TimeoutExpired"| ERR1["Raise Actionable Timeout Message"]
    SUB -->|"CalledProcessError"| ERR2["Capture Stderr Tail & Diagnostics"]
    SUB -->|"Success"| OUT["Rendered MP4 Artifact"]
```

Sources: `[tests/tools/test_remotion_diagnostics.py:28-190]`, `[tests/tools/test_caption_props_passthrough.py:92-126]()`

---

# Page: Remotion Composer

# Remotion Composer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/seedance-2-0/SKILL.md](.agents/skills/seedance-2-0/SKILL.md)
- [.node-version](.node-version)
- [remotion-composer/SCENE_TYPES.md](remotion-composer/SCENE_TYPES.md)
- [remotion-composer/package-lock.json](remotion-composer/package-lock.json)
- [remotion-composer/package.json](remotion-composer/package.json)
- [remotion-composer/public/demo-props/animated-reel-20s.json](remotion-composer/public/demo-props/animated-reel-20s.json)
- [remotion-composer/public/demo-props/stop-procrastinating-with-this-1-hack.json](remotion-composer/public/demo-props/stop-procrastinating-with-this-1-hack.json)
- [remotion-composer/src/CinematicRenderer.tsx](remotion-composer/src/CinematicRenderer.tsx)
- [remotion-composer/src/CollageBurst.tsx](remotion-composer/src/CollageBurst.tsx)
- [remotion-composer/src/LyricOverlay.tsx](remotion-composer/src/LyricOverlay.tsx)
- [remotion-composer/src/TitledVideo.tsx](remotion-composer/src/TitledVideo.tsx)
- [remotion-composer/src/components/CalloutBox.tsx](remotion-composer/src/components/CalloutBox.tsx)
- [remotion-composer/src/components/ComparisonCard.tsx](remotion-composer/src/components/ComparisonCard.tsx)
- [remotion-composer/src/components/HeroTitle.tsx](remotion-composer/src/components/HeroTitle.tsx)
- [remotion-composer/src/components/ProgressBar.tsx](remotion-composer/src/components/ProgressBar.tsx)
- [remotion-composer/src/components/ScreenshotScene.tsx](remotion-composer/src/components/ScreenshotScene.tsx)
- [remotion-composer/src/components/SectionTitle.tsx](remotion-composer/src/components/SectionTitle.tsx)
- [remotion-composer/src/components/StatCard.tsx](remotion-composer/src/components/StatCard.tsx)
- [remotion-composer/src/components/StatReveal.tsx](remotion-composer/src/components/StatReveal.tsx)
- [remotion-composer/src/components/TextCard.tsx](remotion-composer/src/components/TextCard.tsx)
- [remotion-composer/src/components/charts/BarChart.tsx](remotion-composer/src/components/charts/BarChart.tsx)
- [remotion-composer/src/components/charts/KPIGrid.tsx](remotion-composer/src/components/charts/KPIGrid.tsx)
- [remotion-composer/src/components/index.ts](remotion-composer/src/components/index.ts)
- [remotion-composer/src/fonts/PlayfairDisplay-Italic-latin.woff2](remotion-composer/src/fonts/PlayfairDisplay-Italic-latin.woff2)
- [remotion-composer/src/fonts/PlayfairDisplay-OFL.txt](remotion-composer/src/fonts/PlayfairDisplay-OFL.txt)
- [remotion-composer/src/fonts/PlayfairDisplay-latin.woff2](remotion-composer/src/fonts/PlayfairDisplay-latin.woff2)
- [remotion-composer/src/fonts/SpaceGrotesk-OFL.txt](remotion-composer/src/fonts/SpaceGrotesk-OFL.txt)
- [remotion-composer/src/fonts/SpaceGrotesk-latin.woff2](remotion-composer/src/fonts/SpaceGrotesk-latin.woff2)
- [remotion-composer/src/fonts/fonts.d.ts](remotion-composer/src/fonts/fonts.d.ts)
- [tests/contracts/test_bar_chart_format_contract.py](tests/contracts/test_bar_chart_format_contract.py)
- [tests/contracts/test_theme_text_contrast_contract.py](tests/contracts/test_theme_text_contrast_contract.py)
- [tests/contracts/test_tls_trust.py](tests/contracts/test_tls_trust.py)
- [tests/tools/test_new_video_model_support.py](tests/tools/test_new_video_model_support.py)
- [tools/video/seedance_video.py](tools/video/seedance_video.py)

</details>



## Purpose and Scope
The `remotion-composer` package (`openmontage-remotion-composer`) provides the React-based programmatic video composition and rendering runtime for OpenMontage [remotion-composer/package.json:1-4](). It translates structured JSON and YAML edit decisions, scenes, scripts, and asset references into deterministic pixel streams using Remotion v4 [remotion-composer/package.json:13-27](). This document details the composition architecture, core renderers (`Explainer`, `CinematicRenderer`, `TalkingHead`), the scene component library, font management, and package tooling.

Sources: [remotion-composer/package.json:1-35]()

---

## Package Setup & Composition Registry
The composer runs on Node.js engines specified in package configuration [remotion-composer/package.json:5-7]() and relies on core Remotion modules (`remotion`, `@remotion/player`, `@remotion/cli`, `@remotion/captions`, `@remotion/transitions`) [remotion-composer/package.json:13-27](). 

```mermaid
graph TD
  A["NodeCLIOrchestrator"] -->|invokes| B["RemotionCliExecution"]
  B -->|loads| C["RootCompositionRegistry"]
  C -->|registers| D["ExplainerComposition"]
  C -->|registers| E["CinematicRenderer"]
  C -->|registers| F["LyricOverlay"]
  D -->|renders| G["SceneDispatcher"]
  E -->|renders| H["CinematicVideoScene"]
  
  classDef default stroke:#000,fill:#fff;
```
*Figure 1: Composition registry execution flow from CLI entrypoint to registered renderers.*

Sources: [remotion-composer/package.json:1-35]()

---

## Core Renderers & Cinematic Runtimes
The package implements specialized root renderers optimized for distinct video styles:
- **`CinematicRenderer`**: Renders multi-scene cinematic timelines with tone gradients, dynamic scene scaling, crossfading, and signal texturing [remotion-composer/src/CinematicRenderer.tsx:1-112]().
- **`LyricOverlay`**: Manages rhythm-synchronized text overlays, font scaling across varied aspect ratios, and soundtrack blending [remotion-composer/src/LyricOverlay.tsx:1-50]().
- **`CollageBurst`**: Handles multi-clip collage bursts, opening serif transition cards, and synchronized flash overlays [remotion-composer/src/CollageBurst.tsx:1-50]().
- **`TitledVideo`**: Renders full-bleed background video overlaid with letter-by-letter spring-animated editorial taglines and glowing underscores [remotion-composer/src/TitledVideo.tsx:1-33]().

```mermaid
graph TD
  subgraph "CinematicPipeline"
    CC["CinematicRenderer"] -->|evaluates| ST["CinematicVideoScene"]
    ST -->|applies| TG["toneGradient"]
    ST -->|applies| STEX["SignalTexture"]
  end
  subgraph "EditorialPipeline"
    TV["TitledVideo"] -->|parses| CH["charsMap"]
    CH -->|spring| SP["EditorialTagline"]
  end

  classDef default stroke:#000,fill:#fff;
```
*Figure 2: Data structures and sub-renderers inside CinematicRenderer and TitledVideo.*

Sources: [remotion-composer/src/CinematicRenderer.tsx:1-112](), [remotion-composer/src/LyricOverlay.tsx:1-50](), [remotion-composer/src/CollageBurst.tsx:1-50](), [remotion-composer/src/TitledVideo.tsx:1-33]()

---

## Scene Component Library & Cheat Sheet
The `Explainer` composition dispatches cut and overlay primitives based on declarative scene types defined in `SCENE_TYPES.md` and exported via `src/components/index.ts` [remotion-composer/SCENE_TYPES.md:1-28](), [remotion-composer/src/components/index.ts:1-19]().

| Cut/Overlay Type | Component | Required Fields | Purpose |
|---|---|---|---|
| `text_card` | `TextCard` | `text` | Large-typography beat [remotion-composer/SCENE_TYPES.md:15](), [remotion-composer/src/components/TextCard.tsx:3-8]() |
| `stat_card` | `StatCard` | `stat` | Single big number display [remotion-composer/SCENE_TYPES.md:17]() |
| `callout` | `CalloutBox` | `text` | Boxed message with optional title [remotion-composer/SCENE_TYPES.md:18]() |
| `comparison` | `ComparisonCard` | `leftLabel`, `leftValue`, `rightLabel`, `rightValue` | Side-by-side metric compare [remotion-composer/SCENE_TYPES.md:19]() |
| `terminal_scene` | `TerminalScene` | `steps` | Synthetic terminal command-line animation [remotion-composer/SCENE_TYPES.md:26]() |
| `screenshot_scene` | `ScreenshotScene` | `backgroundImage`, `screenshotSteps` | Synthetic UI annotation over static screenshots [remotion-composer/SCENE_TYPES.md:27]() |

```mermaid
graph TD
  SR["SceneRendererDispatcher"] -->|matches cut.type| TC["TextCard"]
  SR -->|matches cut.type| SC["StatCard"]
  SR -->|matches cut.type| TS["TerminalScene"]
  SR -->|matches cut.type| SSC["ScreenshotScene"]
  TC -->|renders| AF["AbsoluteFill"]
  TS -->|steps| PR["StepEvaluator"]

  classDef default stroke:#000,fill:#fff;
```
*Figure 3: Scene component dispatch hierarchy governed by `SceneRenderer`.*

Sources: [remotion-composer/SCENE_TYPES.md:1-65](), [remotion-composer/src/components/index.ts:1-19](), [remotion-composer/src/components/TextCard.tsx:1-15]()

---

## Fonts, Theming & Demo Props
The composer bundles local font faces including `SpaceGrotesk` and `PlayfairDisplay` (normal and italic variants) to ensure consistent typography during offthread rendering without relying on external network calls [remotion-composer/src/CinematicRenderer.tsx:21](), [remotion-composer/src/LyricOverlay.tsx:15](), [remotion-composer/src/TitledVideo.tsx:17](). Demo configurations and test props reside in `public/demo-props/` for sandbox execution via `npm start`.

Sources: [remotion-composer/src/CinematicRenderer.tsx:1-35](), [remotion-composer/src/LyricOverlay.tsx:10-16](), [remotion-composer/src/TitledVideo.tsx:11-18]()

---

# Page: Captions & Subtitles Rendering

# Captions & Subtitles Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diagram.png](diagram.png)
- [remotion-composer/src/TalkingHead.tsx](remotion-composer/src/TalkingHead.tsx)
- [remotion-composer/src/cinematic/types.ts](remotion-composer/src/cinematic/types.ts)
- [remotion-composer/src/components/CaptionOverlay.tsx](remotion-composer/src/components/CaptionOverlay.tsx)
- [requirements.txt](requirements.txt)
- [schemas/artifacts/edit_decisions.schema.json](schemas/artifacts/edit_decisions.schema.json)
- [setup.py](setup.py)
- [tests/contracts/test_caption_rtl_direction_contract.py](tests/contracts/test_caption_rtl_direction_contract.py)
- [tests/contracts/test_phase0_contracts.py](tests/contracts/test_phase0_contracts.py)
- [tests/tools/test_caption_burn_cache_identity.py](tests/tools/test_caption_burn_cache_identity.py)
- [tests/tools/test_remotion_caption_burn.py](tests/tools/test_remotion_caption_burn.py)
- [tests/tools/test_sora_video.py](tests/tools/test_sora_video.py)
- [tests/tools/test_subtitle_corrections.py](tests/tools/test_subtitle_corrections.py)
- [tests/tools/test_subtitle_escaping.py](tests/tools/test_subtitle_escaping.py)
- [tests/tools/test_subtitle_timestamps.py](tests/tools/test_subtitle_timestamps.py)
- [tools/subtitle/subtitle_gen.py](tools/subtitle/subtitle_gen.py)
- [tools/video/remotion_caption_burn.py](tools/video/remotion_caption_burn.py)
- [tools/video/sora_video.py](tools/video/sora_video.py)

</details>



## Purpose and Scope

This page covers the captions and subtitles rendering subsystem within OpenMontage (`tools/video/remotion_caption_burn.py`, `tools/subtitle/subtitle_gen.py`, and `remotion-composer/src/components/CaptionOverlay.tsx`). 

The subsystem is responsible for:
- Word-level karaoke and TikTok-style highlight rendering via the Remotion runtime (`RemotionCaptionBurn`).
- Advanced multi-language tokenization, specifically handling *scriptio continua* languages such as Thai (`pythainlp` integration).
- Bi-directional layout contracts (RTL/LTR automatic detection and rendering for Arabic, Hebrew, Persian, and Urdu).
- Pure Python subtitle generation (`SubtitleGen`) supporting SRT, VTT, and JSON caption formats.
- Deterministic FFmpeg subtitle burning fallback when the Remotion rendering environment is unavailable.

---

## 1. Caption Subsystem Architecture & Data Flow

The caption pipeline bridges upstream ASR transcripts (with word-level timestamps) down to rendered video frames. The architecture separates timing calculations and normalization (executed in Python tools) from layout, spring animations, and DOM rendering (executed inside the Remotion React runtime).

```mermaid
graph TD
    A["ASR Transcript JSON"] --> B["SubtitleGen (tools/subtitle/subtitle_gen.py)"]
    A --> C["RemotionCaptionBurn (tools/video/remotion_caption_burn.py)"]
    B --> D["Raw Subtitles (SRT / VTT / JSON)"]
    C --> E["Thai Tokenizer (pythainlp)"]
    E --> F["WordCaption JSON Props"]
    F --> G["Remotion Composer (remotion-composer/src/TalkingHead.tsx)"]
    G --> H["CaptionOverlay (remotion-composer/src/components/CaptionOverlay.tsx)"]
    H --> I["Headless Chromium Render"]
    C -.->|"Remotion Unavailable"| J["FFmpeg Subtitles Filter Fallback"]

    subgraph "Python Tool Layer"
    B
    C
    E
    J
    end

    subgraph "React / Remotion Runtime Layer"
    G
    H
    I
    end
```

**Sources:**
- `tools/video/remotion_caption_burn.py:1-29`
- `tools/subtitle/subtitle_gen.py:1-25`
- `remotion-composer/src/components/CaptionOverlay.tsx:1-46`

---

## 2. RemotionCaptionBurn & CaptionOverlay Component

The `RemotionCaptionBurn` class inherits from `BaseTool` and acts as the primary orchestrator for burned captions in Remotion compositions (`tools/video/remotion_caption_burn.py`).

### Key Implementation Details
- **Tool Metadata**: Configured as a core capability family (`capability = "subtitle"`, `provider = "remotion"`) operating in synchronous mode (`tools/video/remotion_caption_burn.py:156-165`).
- **Prop Serialization**: Converts word-level transcript segments into structured JSON prop files read by the Remotion `TalkingHead` composition (`tests/tools/test_remotion_caption_burn.py:53-56`).
- **CaptionOverlay Component**: Manages active word detection, spring entrance physics, and paging (`remotion-composer/src/components/CaptionOverlay.tsx:70-88`). Each word is wrapped in an inline-block container with `whiteSpace: "nowrap"` to prevent illegal mid-word wrapping during layout (`remotion-composer/src/components/CaptionOverlay.tsx:153-171`).

```mermaid
graph TD
    subgraph "Code Entity Space"
    BT["BaseTool"] --> RCB["RemotionCaptionBurn (tools/video/remotion_caption_burn.py)"]
    RCB --> WP["_segments_to_word_captions"]
    WP --> JSON["demo-props/caption-burn.json"]
    JSON --> TH["TalkingHead (remotion-composer/src/TalkingHead.tsx)"]
    TH --> CO["CaptionOverlay (remotion-composer/src/components/CaptionOverlay.tsx)"]
    CO --> BP["buildPages"]
    CO --> PR["PageRenderer"]
    end
```

**Sources:**
- `tools/video/remotion_caption_burn.py:156-185`
- `remotion-composer/src/components/CaptionOverlay.tsx:70-112`
- `tests/tools/test_remotion_caption_burn.py:14-60`

---

## 3. Thai Scriptio Continua & Tokenization Pipeline

Thai is written without inter-word spaces (*scriptio continua*). Whisper's word timestamps for Thai frequently produce byte-level BPE fragments (such as single consonants or detached tone marks like `"้"`, `"ี่"`, or `"ู"`), which would otherwise break karaoke highlighting and render fractured syllables (`tools/video/remotion_caption_burn.py:59-66`).

### Tokenization Algorithm
1. **Detection**: `_is_thai()` checks Unicode character frequency against Thai ranges (`[฀-๿]`) (`tools/video/remotion_caption_burn.py:74-76`).
2. **Segmentation**: `_thai_tokenize()` utilizes `pythainlp.tokenize.word_tokenize` with the `newmm` dictionary engine when installed, falling back to whitespace splitting if unavailable (`tools/video/remotion_caption_burn.py:79-86`).
3. **Timeline Mapping**: `_thai_timeline_to_captions()` merges BPE fragments back into complete words while preserving exact millisecond start and end boundaries (`tools/video/remotion_caption_burn.py:121-145`).
4. **Separator Suppression**: When Thai captions are active, `wordSeparator` is explicitly set to an empty string `""` to prevent space insertion between segmented words (`tests/tools/test_remotion_caption_burn.py:109-138`).

**Sources:**
- `tools/video/remotion_caption_burn.py:56-147`
- `tests/tools/test_remotion_caption_burn.py:62-158`

---

## 4. Right-to-Left (RTL) & Bi-Directional Language Contracts

Bi-directional languages (Arabic, Hebrew, Persian, Urdu) require explicit text direction directives in the DOM because individual caption words are rendered as inline-block elements (which the browser bidi algorithm treats as neutral inline objects) (`remotion-composer/src/components/CaptionOverlay.tsx:33-38`).

### RTL Detection & Layout Contract
- **Automatic Detection**: `detectDirection()` counts RTL versus LTR characters across the entire word array rather than relying solely on the first character, ensuring brand names or leading Latin tokens in Arabic sentences do not force incorrect left-to-right alignment (`remotion-composer/src/components/CaptionOverlay.tsx:52-62`).
- **DOM Direction**: The wrapper element applies `dir={direction}` and `style={{ direction }}` to enforce correct visual reading order (`remotion-composer/src/components/CaptionOverlay.tsx:123-125`).

```mermaid
graph TD
    subgraph "Bi-Directional Contract Flow"
    WC["WordCaption Array"] --> DD["detectDirection (remotion-composer/src/components/CaptionOverlay.tsx)"]
    DD -->|RTL Count > LTR Count| R["Set dir='rtl'"]
    DD -->|Default / LTR| L["Set dir='ltr'"]
    R --> DOM["AbsoluteFill / Inline-Block Elements"]
    L --> DOM
    end
```

**Sources:**
- `remotion-composer/src/components/CaptionOverlay.tsx:33-62`
- `remotion-composer/src/components/CaptionOverlay.tsx:123-125`

---

## 5. FFmpeg Subtitle Fallback & Pure Python SubtitleGen

When the Remotion composition environment is missing or node dependencies are uninstalled, `RemotionCaptionBurn` falls back to burning subtitles using FFmpeg's built-in `subtitles` video filter (`tools/video/remotion_caption_burn.py:1-15`).

### Subtitle Generation (`SubtitleGen`)
- Pure Python implementation (`tools/subtitle/subtitle_gen.py:1-6`).
- Converts timestamped segments into SRT, VTT, or JSON caption objects (`tools/subtitle/subtitle_gen.py:41-74`).
- Sanitizes transcript inputs while allowing styled markup for generated karaoke highlights, ensuring safety against script injection while maintaining full FFmpeg parser compatibility (`tests/tools/test_subtitle_escaping.py:11-59`).

```mermaid
graph TD
    subgraph "Fallback Code Execution Space"
    EX["RemotionCaptionBurn.execute"] --> CHK["Check Remotion Availability"]
    CHK -->|Available| REM["npx remotion render"]
    CHK -->|Unavailable| SG["SubtitleGen.execute"]
    SG --> SRT["Generate .srt Subtitle File"]
    SRT --> FFMPEG["FFmpeg subtitles Filter Execution"]
    FFMPEG --> OUT["Burned Output Video"]
    end
```

**Sources:**
- `tools/video/remotion_caption_burn.py:1-29`
- `tools/subtitle/subtitle_gen.py:27-131`
- `tests/tools/test_subtitle_escaping.py:1-59`

---

# Page: HyperFrames & Ink Theater Runtimes

# HyperFrames & Ink Theater Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/gsap-core/SKILL.md](.agents/skills/gsap-core/SKILL.md)
- [.agents/skills/gsap-frameworks/SKILL.md](.agents/skills/gsap-frameworks/SKILL.md)
- [.agents/skills/gsap-performance/SKILL.md](.agents/skills/gsap-performance/SKILL.md)
- [.agents/skills/gsap-plugins/SKILL.md](.agents/skills/gsap-plugins/SKILL.md)
- [.agents/skills/gsap-react/SKILL.md](.agents/skills/gsap-react/SKILL.md)
- [.agents/skills/gsap-scrolltrigger/SKILL.md](.agents/skills/gsap-scrolltrigger/SKILL.md)
- [.agents/skills/gsap-timeline/SKILL.md](.agents/skills/gsap-timeline/SKILL.md)
- [.agents/skills/gsap-utils/SKILL.md](.agents/skills/gsap-utils/SKILL.md)
- [.agents/skills/gsap/README.md](.agents/skills/gsap/README.md)
- [.claude/commands/animated-drawing.md](.claude/commands/animated-drawing.md)
- [.claude/commands/ink-art.md](.claude/commands/ink-art.md)
- [.codex/prompts/README.md](.codex/prompts/README.md)
- [.codex/prompts/animated-drawing.md](.codex/prompts/animated-drawing.md)
- [.codex/prompts/ink-art.md](.codex/prompts/ink-art.md)
- [.cursor/commands/animated-drawing.md](.cursor/commands/animated-drawing.md)
- [.cursor/commands/ink-art.md](.cursor/commands/ink-art.md)
- [.github/prompts/animated-drawing.prompt.md](.github/prompts/animated-drawing.prompt.md)
- [.github/prompts/ink-art.prompt.md](.github/prompts/ink-art.prompt.md)
- [ink-theater/README.md](ink-theater/README.md)
- [ink-theater/assets/patrickhand.ttf](ink-theater/assets/patrickhand.ttf)
- [ink-theater/examples/mocap-figure/assets/patrickhand.ttf](ink-theater/examples/mocap-figure/assets/patrickhand.ttf)
- [ink-theater/examples/mocap-figure/clips.js](ink-theater/examples/mocap-figure/clips.js)
- [ink-theater/examples/mocap-figure/ink-puppet.js](ink-theater/examples/mocap-figure/ink-puppet.js)
- [ink-theater/ink-puppet.js](ink-theater/ink-puppet.js)
- [ink-theater/ink-theater.js](ink-theater/ink-theater.js)
- [ink-theater/mocap/NOTE.md](ink-theater/mocap/NOTE.md)
- [ink-theater/mocap/add-motion.mjs](ink-theater/mocap/add-motion.mjs)
- [ink-theater/mocap/clips.js](ink-theater/mocap/clips.js)
- [schemas/artifacts/proposal_packet.schema.json](schemas/artifacts/proposal_packet.schema.json)
- [skills/core/hyperframes.md](skills/core/hyperframes.md)
- [skills/creative/animated-drawing.md](skills/creative/animated-drawing.md)
- [skills/creative/ink-theater.md](skills/creative/ink-theater.md)
- [skills/pipelines/character-animation/character-design-director.md](skills/pipelines/character-animation/character-design-director.md)
- [tests/contracts/test_agent_skill_pointers.py](tests/contracts/test_agent_skill_pointers.py)
- [tests/tools/test_hyperframes_compose.py](tests/tools/test_hyperframes_compose.py)
- [tools/audio/openai_tts.py](tools/audio/openai_tts.py)
- [tools/video/hyperframes_compose.py](tools/video/hyperframes_compose.py)

</details>



This page details the technical architecture, execution contracts, and runtime implementation of **HyperFrames** (`tools/video/hyperframes_compose.py`) and **Ink Theater** (`ink-theater/`). These components provide an HTML/CSS/GSAP-based composition and motion-graphics alternative to Remotion, enabling deterministic, hand-drawn "moving art" and advanced vector/kinetic typography pipelines within OpenMontage.

---

## 1. Overview & Scope

OpenMontage separates creative grammar (`renderer_family`) from the technical execution engine (`render_runtime`) `[skills/core/hyperframes.md:31-41]()`. When `render_runtime` is set to `hyperframes`, the production pipeline routes composition and rendering requests through the `HyperFramesCompose` tool rather than the default Remotion composer `[tools/video/hyperframes_compose.py:1-14]()`.

The subsystem comprises:
- **HyperFrames Runtime**: A Node.js-based composition tool (`npx hyperframes`) that materializes HTML/CSS/JS workspaces, applies style bridges, validates layouts, and renders frames via headless browsers and FFmpeg `[tools/video/hyperframes_compose.py:51-135]()`.
- **Ink Theater Toolkit**: A deterministic, seek-safe JavaScript engine (`ink-theater/ink-theater.js`) powering minimalist black-ink-on-white animations, vector strokes, filter-based boil effects, closed-form spring physics, and 2D IK rigs `[ink-theater/README.md:1-20]`.
- **Ink Puppet & Mocap**: Real motion-capture retargeting (`ink-theater/ink-puppet.js`) that drives hand-drawn stick figures using CMU mocap clips (`ink-theater/mocap/catalog.json`) `[ink-theater/README.md:53-80]()`.

Sources: `tools/video/hyperframes_compose.py:1-14()`, `skills/core/hyperframes.md:31-41()`, `ink-theater/README.md:1-20()`

---

## 2. HyperFrames Compose Tool (`HyperFramesCompose`)

The `HyperFramesCompose` class manages the end-to-end HyperFrames execution cycle. It inherits from `BaseTool` and acts as the primary integration bridge between Python pipeline stages and the Node.js CLI runtime `[tools/video/hyperframes_compose.py:28-61]()`.

### Tool Contract & Capabilities

```mermaid
graph TD
    A["VideoCompose"] -->|"render_runtime == hyperframes"| B["HyperFramesCompose.execute()"]
    B --> C["scaffold_workspace()"]
    B --> D["hyperframes lint / validate"]
    B --> E["hyperframes check"]
    B --> F["hyperframes render"]
    F --> G["ToolResult (MP4 artifact)"]

    subgraph "Code Entity Space"
        B["tools/video/hyperframes_compose.py:HyperFramesCompose"]
        C["tools/video/hyperframes_compose.py:scaffold_workspace"]
        F["tools/video/hyperframes_compose.py:render"]
    end
```
*Diagram 1: HyperFrames Execution Flow from Python to CLI Render*

`HyperFramesCompose` declares capabilities for rendering, linting, validation, inspection, and workspace scaffolding `[tools/video/hyperframes_compose.py:51-91]`:
- **`name`**: `hyperframes_compose` `[tools/video/hyperframes_compose.py:52]()`
- **`capability`**: `video_post` `[tools/video/hyperframes_compose.py:55]()`
- **`provider`**: `hyperframes` `[tools/video/hyperframes_compose.py:56]()`
- **`runtime`**: `ToolRuntime.LOCAL` via `npx hyperframes` and `ffmpeg` `[tools/video/hyperframes_compose.py:60-70]()`

Sources: `tools/video/hyperframes_compose.py:28-91()`

---

## 3. Workspace Materialization & Operations

HyperFrames projects operate inside isolated project workspaces (`projects/<name>/hyperframes/`), avoiding cross-project staging collisions with Remotion `[skills/core/hyperframes.md:102-126]()`.

### Supported Operations

The input schema accepts an `operation` parameter routing to specific CLI or workspace actions `[tools/video/hyperframes_compose.py:107-135]()`:
1. **`render`**: Materializes workspace artifacts, runs lint/validate checks, and invokes `hyperframes render` to produce an MP4 file `[tools/video/hyperframes_compose.py:114-125]()`.
2. **`render_existing`**: Preserves user-authored `index.html` files inside an atelier workspace, runs diagnostic checks, and renders `[tools/video/hyperframes_compose.py:115-126]()`.
3. **`scaffold_workspace`**: Translates OpenMontage `edit_decisions`, `asset_manifest`, and `playbook` artifacts into HTML/CSS/JS source files without triggering a full render `[tools/video/hyperframes_compose.py:121-163]()`.
4. **`add_block`**: Installs registry blocks or components (e.g., `data-chart`, `grain-overlay`, `shimmer-sweep`) into an existing workspace using `hyperframes add <block_name>` `[tools/video/hyperframes_compose.py:122-134]()`.

Sources: `tools/video/hyperframes_compose.py:107-163()`, `skills/core/hyperframes.md:102-126()`

---

## 4. Ink Theater Engine (`ink-theater.js`)

The Ink Theater engine (`ink-theater/ink-theater.js`) implements a deterministic, seek-safe runtime for minimalist black-ink-on-white motion graphics designed for atelier mode `[ink-theater/README.md:1-20]()`.

### The Five Core Modules

```mermaid
graph TD
    A["InkTheater Global Engine"] --> B["ink strokes"]
    A --> C["boil"]
    A --> D["spring physics"]
    A --> E["rig / IK"]
    A --> F["contraption grammar"]

    subgraph "Code Entity Space"
        A["ink-theater/ink-theater.js:InkTheater"]
        B["ink-theater/ink-theater.js:inkPath / inkRibbon"]
        C["ink-theater/ink-theater.js:boil"]
        D["ink-theater/ink-theater.js:springEase"]
        E["ink-theater/ink-theater.js:fabrik / mascot"]
        F["ink-theater/ink-theater.js:parts"]
    end
```
*Diagram 2: Ink Theater Module Architecture and API Mapping*

1. **Ink Strokes**: Variable-width brush ribbons (`inkRibbon`) and wobbled centerlines (`inkPath`) producing confident hand-drawn vector lines `[ink-theater/README.md:15]()`.
2. **Boil**: Seek-safe hand-drawn line jitter implemented by stepping an SVG `feTurbulence` seed off the GSAP timeline (~9fps) rather than using real-time SMIL clocks `[ink-theater/README.md:16]()`.
3. **Spring Physics**: Closed-form damped-spring response functions (`springEase`) providing analytic anticipation, overshoot, and settle without numerical integration `[ink-theater/README.md:17]()`.
4. **Rig / IK**: 2D FABRIK inverse kinematics (`fabrik`, `mascot`) enabling rigged character limbs to reach dynamic targets `[ink-theater/README.md:18]()`.
5. **Contraption Grammar**: Parametric, composable machine components (`parts.crank`, `parts.gauge`, `parts.hopper`, `parts.slot`, `parts.lever`, `parts.box`) `[ink-theater/README.md:19]()`.

Sources: `ink-theater/README.md:1-20()`, `ink-theater/ink-theater.js:1-100()`

---

## 5. Ink Puppet & Mocap Integration (`ink-puppet.js`)

To animate doodle characters without hand-tuned keyframes, OpenMontage pairs `InkPuppet` with real CMU motion-capture clips `[ink-theater/README.md:53-70]()`.

### Choreography Data Flow

- **Offline Conversion (`mocap/bvh2clip.mjs`)**: Converts 3D BVH mocap files into compact 2D joint tracks (`hips`-relative pose, root motion, scaled height) bundled in `clips.js` `[ink-theater/README.md:57-59]()`.
- **Runtime Choreography (`ink-puppet.js`)**: Instantiates stick figures, sequences draw-on reveals (`p.drawIn`), and executes declarative choreography arrays (`InkPuppet.choreograph`) `[ink-theater/README.md:58-65]()`.
- **Action Catalog (`mocap/catalog.json`)**: Provides 12 CMU-sourced motion primitives (`walk`, `run`, `climb`, `march`, `shuffle`, `jump`, `kick`, `sit`, `wave`, `twist`, `dance_spin`, `dance_glide`) `[ink-theater/README.md:73]()`.

Sources: `ink-theater/README.md:53-80()`, `ink-theater/ink-puppet.js:1-50()`

---

## 6. Determinism & Rendering Constraints

Both HyperFrames and Ink Theater enforce strict rendering contracts to ensure frame-accurate determinism across headless browser renders `[ink-theater/README.md:21-44]()`:
- **Paused Timelines**: GSAP timelines must be instantiated with `{paused:true}` and explicitly registered on `window.__timelines["<id>"]` `[ink-theater/README.md:47]()`.
- **Pure Functions of Time**: Position, springs, and IK updates derive progress solely from timeline progression (`tl.progress()` or `tl.seek()`) rather than system clocks `[ink-theater/README.md:21-30]()`.
- **The Font Embed Gotcha**: Google Fonts subset APIs (`css2` `woff2`) frequently strip basic-latin ASCII coverage, causing silent fallback to serif fonts during headless rendering `[ink-theater/README.md:31-41]()`. HyperFrames projects must embed the full local TrueType font file (`ink-theater/assets/patrickhand.ttf`) via `@font-face` rules for HTML overlay text elements `[ink-theater/README.md:35-43]()`.

Sources: `ink-theater/README.md:21-44()`, `.agents/skills/gsap/README.md:38-48()`

---

# Page: Style Playbooks & Theming

# Style Playbooks & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/delivery_promise.py](lib/delivery_promise.py)
- [lib/playbook_generator.py](lib/playbook_generator.py)
- [lib/shot_prompt_builder.py](lib/shot_prompt_builder.py)
- [lib/slideshow_risk.py](lib/slideshow_risk.py)
- [lib/source_media_review.py](lib/source_media_review.py)
- [lib/variation_checker.py](lib/variation_checker.py)
- [schemas/styles/playbook.schema.json](schemas/styles/playbook.schema.json)
- [skills/meta/taste-direction.md](skills/meta/taste-direction.md)
- [styles/anime-ghibli.yaml](styles/anime-ghibli.yaml)
- [styles/custom/sky-spectrum.yaml](styles/custom/sky-spectrum.yaml)
- [styles/premium-minimalist.yaml](styles/premium-minimalist.yaml)
- [tests/contracts/test_remotion_theme_playbook_keys.py](tests/contracts/test_remotion_theme_playbook_keys.py)
- [tests/contracts/test_taste_governance_contracts.py](tests/contracts/test_taste_governance_contracts.py)
- [tests/lib/test_slideshow_risk_cinematic_movement.py](tests/lib/test_slideshow_risk_cinematic_movement.py)
- [tests/lib/test_source_media_review_real_media.py](tests/lib/test_source_media_review_real_media.py)
- [tests/lib/test_variation_checker_runs.py](tests/lib/test_variation_checker_runs.py)
- [tests/styles/test_playbook_catalog.py](tests/styles/test_playbook_catalog.py)
- [tests/tools/test_delivery_promise.py](tests/tools/test_delivery_promise.py)

</details>



## Purpose and Scope
This page details the style playbook system in OpenMontage (`styles/*.yaml`), the underlying JSON schema validation (`schemas/styles/playbook.schema.json`), theme key mapping contracts utilized by composition runtimes, and taste/contrast governance guardrails (`lib/slideshow_risk.py`, `lib/variation_checker.py`) that prevent automated video generations from degrading into static slideshows.

---

## 1. Playbook Anatomy & YAML Structure

OpenMontage style playbooks define the visual, typographic, motion, and auditory identity of generated video pipelines. Shipped playbooks reside in `styles/`, while user or custom generated variations are stored under `styles/custom/` [tests/contracts/test_remotion_theme_playbook_keys.py:34-41]().

A playbook is divided into structured blocks:
- **`identity`**: Metadata including `name`, `category` (`motion-graphics`, `whiteboard`, `cinematic`, `minimalist`, `retro`, `custom`), `mood`, `pace`, and `best_for` guidelines [schemas/styles/playbook.schema.json:9-26]().
- **`visual_language`**: Color palettes (`primary`, `accent`, `background`, `text`, `muted`), composition rules, and texture guidelines [styles/anime-ghibli.yaml:8-19]().
- **`typography`**: Font families, weights, trackings, modular scale systems (`scale_system`), and weight matrices for headings, body, code, and stat cards [styles/anime-ghibli.yaml:20-42]().
- **`motion`**: Shipped transitions (`transitions`), animation styles, pacing rules (`min_scene_hold_seconds`, `transition_duration_seconds`), and entrance/exit definitions [styles/anime-ghibli.yaml:43-54]().
- **`audio`**: Voice styles (`voice_style`), music moods (`music_mood`), music volumes, ducking thresholds (`ducking_threshold_db`), and hero-moment voice shifts [schemas/styles/playbook.schema.json:109-132]().
- **`asset_generation`**: Image prompt prefixes, negative prompts, consistency anchors, and multi-image per scene instructions [styles/anime-ghibli.yaml:62-85]().
- **`overlays`**: UI card styling configurations (borders, background opacities, corner radius) for components like `stat_card`, `key_term`, and `section_title` [styles/anime-ghibli.yaml:86-100]().

```mermaid
graph TD
    A["Natural Language Brief"] --> B["styles/anime-ghibli.yaml"]
    A2["Custom Brief"] --> C["styles/custom/sky-spectrum.yaml"]
    B --> D["identity & visual_language"]
    C --> D
    D --> E["typography & motion"]
    E --> F["audio & asset_generation"]
    F --> G["overlays & quality_rules"]

    subcode1["Sources: styles/anime-ghibli.yaml:1-123, styles/custom/sky-spectrum.yaml:1-107"]
```
*Sources: styles/anime-ghibli.yaml:1-123, styles/custom/sky-spectrum.yaml:1-107*

---

## 2. Playbook JSON Schema Validation

To guarantee structural integrity across pipeline initialization and run checkpoints, all playbooks are validated against `schemas/styles/playbook.schema.json` using strict JSON Schema draft 2020-12 rules with `additionalProperties: false` enforcement [schemas/styles/playbook.schema.json:1-81]().

```mermaid
graph TD
    subgraph "Schema & Validation Space"
    PS["schemas/styles/playbook.schema.json"] -->|Validates| LP["load_playbook()"]
    LP -->|Enforces| IP["init_project() in lib/checkpoint.py"]
    TC["tests/styles/test_playbook_catalog.py"] -->|Parametric Test| LP
    end

    subcode2["Sources: schemas/styles/playbook.schema.json:1-171, tests/styles/test_playbook_catalog.py:37-60"]
```
*Sources: schemas/styles/playbook.schema.json:1-171, tests/styles/test_playbook_catalog.py:37-60*

Catalog validation tests iterate over all available playbooks via `list_playbooks()` to ensure that schema updates (such as adding renderer overlay types like `section_title` or `stat_reveal`) do not silently break existing project initializations [tests/styles/test_playbook_catalog.py:33-80]().

---

## 3. Theme Key Contracts & Translation

During the composition phase, `VideoCompose._build_theme_from_playbook` translates playbook YAML attributes into runtime theme props consumed by Remotion (`remotion-composer/`) [tests/contracts/test_remotion_theme_playbook_keys.py:1-47](). 

Key contract mappings tested by regression suites include:
- Typography heading fonts derived from `typography.headings.font` [tests/contracts/test_remotion_theme_playbook_keys.py:51-55]().
- Muted text colors derived from `visual_language.color_palette.muted` [tests/contracts/test_remotion_theme_playbook_keys.py:58-64]().
- Motion spring configs and transition speeds driven by `identity.pace` ("fast", "moderate", "slow") [tests/contracts/test_remotion_theme_playbook_keys.py:66-80]().
- Primary and accent palette arrays properly unwrapped for CSS injection [tests/contracts/test_remotion_theme_playbook_keys.py:83-93]().

```mermaid
graph TD
    YAML["styles/*.yaml Playbook"] -->|Loaded by| LPL["styles.playbook_loader.load_playbook()"]
    LPL -->|Passed to| VC["tools.video.video_compose.VideoCompose._build_theme_from_playbook"]
    VC -->|Maps keys| RC["Remotion Runtime Props (headingFont, mutedTextColor, springConfig)"]

    subcode3["Sources: tests/contracts/test_remotion_theme_playbook_keys.py:34-48, tools/video/video_compose.py"]
```
*Sources: tests/contracts/test_remotion_theme_playbook_keys.py:34-48*

---

## 4. Taste Direction, Contrast Governance & Risk Scoring

OpenMontage enforces strict quality gates on scene plans before asset generation or rendering occurs. These prevent low-effort "slideshow risk" and ensure visual accessibility.

### Governance Modules
- **`lib/slideshow_risk.py`**: Scores video plans across 6 dimensions (repetition, decorative visuals, weak motion, weak shot intent, typography overreliance, unsupported cinematic claims) on a 0-5 scale [lib/slideshow_risk.py:1-31](). Verdicts range from `strong` (<2.0) to `fail` (>=4.0) [lib/slideshow_risk.py:14-18]().
- **`lib/variation_checker.py`**: Evaluates scene plans for repetitive shot sizes, consecutive identical camera angles, static shot overuse, and generic language patterns [lib/variation_checker.py:26-157]().
- **`lib/delivery_promise.py`**: Classifies production intent (`motion_led`, `source_led`, `data_explainer`, etc.) and validates edit cuts against minimum real motion ratios [lib/delivery_promise.py:18-36, 113-165]().
- **`skills/meta/taste-direction.md`**: Agent skill instructions guiding the orchestration layer on maintaining cinematic cohesion, color harmony, and avoiding visual monotony.

```mermaid
graph TD
    SP["Scene Plan Artifact"] --> VCK["lib.variation_checker.check_scene_variation()"]
    SP --> SSR["lib.slideshow_risk.score_slideshow_risk()"]
    SP --> DP["lib.delivery_promise.DeliveryPromise.validate_cuts()"]
    
    VCK -->|Violations & Suggestions| Gate["Quality Gate Controller"]
    SSR -->|Verdict: strong/acceptable/revise/fail| Gate
    DP -->|Motion Ratio & Promise Rules| Gate

    subcode4["Sources: lib/slideshow_risk.py:26-87, lib/variation_checker.py:26-36, lib/delivery_promise.py:113-176"]
```
*Sources: lib/slideshow_risk.py:26-87, lib/variation_checker.py:26-36, lib/delivery_promise.py:113-176*

---

# Page: Backlot Living Storyboard

# Backlot Living Storyboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/launch.json](.claude/launch.json)
- [backlot/README.md](backlot/README.md)
- [backlot/server.py](backlot/server.py)
- [backlot/state.py](backlot/state.py)
- [backlot/ui/board.css](backlot/ui/board.css)
- [backlot/ui/board.html](backlot/ui/board.html)
- [backlot/ui/board.js](backlot/ui/board.js)
- [backlot/ui/index.html](backlot/ui/index.html)
- [backlot/ui/lib.js](backlot/ui/lib.js)
- [backlot/ui/library.js](backlot/ui/library.js)
- [tests/backlot/test_state.py](tests/backlot/test_state.py)
- [tests/backlot/test_ui_bug_bash.py](tests/backlot/test_ui_bug_bash.py)

</details>



The Backlot Living Storyboard provides a read-only local monitoring UI for OpenMontage production runs. It surfaces pipeline progress, stage rails, gates, checkpoints, live tool events, screenplay cards, and media artifacts by reading directly from local project directories without ever modifying project state or blocking agent execution.

For detailed breakdown, refer to the child pages:
- [Board State Derivation](#5.1) — load_board_state, checkpoints/artifacts parsing, stage rail, gates, stall detection, storyboard join, project library summaries.
- [Server, SSE & Web UI](#5.2) — FastAPI endpoints, ChangeHub SSE fan-out, watchfiles, thumbnails/media serving, and the vanilla-JS board/library SPA.
- [Backlot Tooling & Simulation Scripts](#5.3) — scripts/backlot_simulate_run.py, screenshot/visual-eval/watch-capture harnesses and their tests.

Sources: `backlot/README.md:1-64`

## Core Architecture & Data Flow

Backlot operates entirely on a read-only disk inspection model. The server observes `projects/` directory modifications using file watching and pushes lightweight update notifications to the browser SPA via Server-Sent Events (SSE), which then triggers dynamic board state re-derivation.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      UserRequest["Production Run Monitor"]
      LivingStoryboard["Living Storyboard UI"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
      ProjectsDir["projects/ Directory"]
      LoadBoardState["backlot/state.py:load_board_state()"]
      FastAPIApp["backlot/server.py:create_app()"]
      WatchFiles["backlot/server.py:_watch_projects()"]
      ChangeHub["backlot/server.py:ChangeHub"]
      ClientJS["backlot/ui/board.js"]
    end
    UserRequest --> LivingStoryboard
    LivingStoryboard --> FastAPIApp
    FastAPIApp --> LoadBoardState
    ProjectsDir --> WatchFiles
    WatchFiles --> ChangeHub
    ChangeHub --> FastAPIApp
    FastAPIApp --> ClientJS
    LoadBoardState --> ClientJS
```
Sources: `backlot/server.py:1-176`, `backlot/state.py:1-50`

## 5.1 Board State Derivation

The board state derivation engine translates raw directory contents, stage checkpoints, and event logs into a coherent, renderable data structure. It operates defensively under the principle of "never block, never break," ensuring that malformed files or missing assets degrade gracefully.

For complete details on checkpoint parsing, stage rails, gate detection, stall timeouts, storyboard joins, and project library aggregation, see [Board State Derivation](#5.1).

Sources: `backlot/state.py:1-40`, `tests/backlot/test_state.py:1-54`

## 5.2 Server, SSE & Web UI

The server layer is built on FastAPI and exposes REST endpoints for project summaries and state payloads alongside an SSE change feed powered by `watchfiles`. The single-page application (SPA) client uses modern vanilla JavaScript components to render slate headers, stage rails, audio waveforms, and interactive media players with dark/light themes.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      ClientBrowser["Browser SPA Client"]
      LiveFeed["Live Event Stream"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
      FastAPIApp["backlot/server.py:create_app()"]
      ChangeHubClass["backlot/server.py:ChangeHub"]
      BoardJS["backlot/ui/board.js"]
      LibraryJS["backlot/ui/library.js"]
    end
    ClientBrowser --> FastAPIApp
    FastAPIApp --> ChangeHubClass
    ChangeHubClass --> LiveFeed
    LiveFeed --> BoardJS
    LiveFeed --> LibraryJS
```
Sources: `backlot/server.py:51-82`, `backlot/ui/board.js:1-22`, `backlot/ui/library.js:1-15`

For complete details on FastAPI endpoints, SSE fan-out architecture, thumbnail generation, and SPA routing, see [Server, SSE & Web UI](#5.2).

Sources: `backlot/server.py:1-194`, `backlot/ui/board.js:1-108`

## 5.3 Backlot Tooling & Simulation Scripts

Tooling scripts such as `scripts/backlot_simulate_run.py` generate synthetic production runs to test board responsiveness, simulate live progress, and drive visual evaluation suites. Automated browser test harnesses validate mobile/tablet responsiveness and approval UI interactions.

For full documentation on simulation scripts, screenshot capture utilities, and UI bug bash tests, see [Backlot Tooling & Simulation Scripts](#5.3).

Sources: `backlot/README.md:39-44`, `tests/backlot/test_ui_bug_bash.py:1-135`

---

# Page: Board State Derivation

# Board State Derivation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/launch.json](.claude/launch.json)
- [backlot/README.md](backlot/README.md)
- [backlot/server.py](backlot/server.py)
- [backlot/state.py](backlot/state.py)
- [backlot/ui/board.css](backlot/ui/board.css)
- [backlot/ui/board.html](backlot/ui/board.html)
- [backlot/ui/board.js](backlot/ui/board.js)
- [backlot/ui/index.html](backlot/ui/index.html)
- [backlot/ui/lib.js](backlot/ui/lib.js)
- [backlot/ui/library.js](backlot/ui/library.js)
- [lib/checkpoint.py](lib/checkpoint.py)
- [tests/backlot/test_state.py](tests/backlot/test_state.py)
- [tests/backlot/test_ui_bug_bash.py](tests/backlot/test_ui_bug_bash.py)
- [tests/contracts/test_backlot_contract.py](tests/contracts/test_backlot_contract.py)
- [tests/lib/test_checkpoint_decision_validation.py](tests/lib/test_checkpoint_decision_validation.py)
- [tests/lib/test_checkpoint_noncanonical_stage.py](tests/lib/test_checkpoint_noncanonical_stage.py)
- [tests/lib/test_checkpoint_resume_identity.py](tests/lib/test_checkpoint_resume_identity.py)

</details>



## Purpose and Scope

The Backlot board state derivation engine (`backlot/state.py`) transforms a raw project directory on disk into a rich, structured, renderable state (`BoardState`) consumed by the Backlot web interface and API endpoints. The engine operates under a strict defensive design principle: **"never block, never break."** Malformed JSON, missing artifacts, half-written checkpoints, or unexpected filesystem anomalies degrade the board gracefully rather than crashing the server or blocking tool execution.

```
Sources: [backlot/state.py:1-6]()
```

---

## Board State Derivation Architecture

The following diagram illustrates how raw files on disk (`project.json`, `checkpoint_*.json`, `artifacts/`, `events.jsonl`, and `renders/`) flow through `load_board_state` to produce the complete board payload.

```mermaid
graph TD
    sub51["Disk Files"] -->|_collect_checkpoints| parse51[("checkpoint_*.json")]
    sub51 -->|_collect_history| history51[("history/checkpoint_*.json")]
    sub51 -->|_read_json| artifacts51[("artifacts/*.json")]
    sub51 -->|read_events| events51[("events.jsonl")]
    sub51 -->|glob| renders51[("renders/*.mp4")]

    parse51 --> load51["load_board_state(project_dir)"]
    history51 --> load51
    artifacts51 --> load51
    events51 --> load51
    renders51 --> load51

    load51 --> rail51["_build_stage_rail()"]
    load51 --> board51["_build_storyboard()"]
    load51 --> media51["Media / Render Discovery"]
    
    rail51 --> out51["BoardState JSON Payload"]
    board51 --> out51
    media51 --> out51
```

```
Sources: [backlot/state.py:41-175](), [lib/events.py:1-20]()
```

---

## Checkpoints, Artifacts, and History Parsing

Projects maintain their pipeline lifecycle via checkpoint files (`checkpoint_<stage>.json`) and an archived history folder (`history/`). The state derivation engine discovers and parses these files using robust error-handling wrappers.

### Key Parsing Functions

*   `_read_json(path: Path) -> Optional[dict]`: Safely loads a JSON file with UTF-8 encoding and error replacement, returning `None` on any `OSError`, `json.JSONDecodeError`, or `UnicodeError` [backlot/state.py:41-48]().
*   `_resolve_artifact(project_dir: Path, value: Any) -> Optional[dict]`: Resolves inline artifact dictionaries or path strings [backlot/state.py:97-115](). To prevent path traversal vulnerabilities, relative paths are restricted strictly within `project_dir` [backlot/state.py:100-113]().
*   `_collect_checkpoints(project_dir: Path) -> dict[str, dict]`: Scans `project_dir` for `checkpoint_*.json` files, extracts the stage name from the filename stem, and injects the filesystem modification time (`_mtime`) [backlot/state.py:118-127]().
*   `_collect_history(project_dir: Path) -> dict[str, list[dict]]`: Gathers archived checkpoint versions from the `history/` directory, sorted chronologically to power replay functionality [backlot/state.py:130-142]().

```
Sources: [backlot/state.py:41-142]()
```

---

## Stage Rail, Pipeline Metadata, and Gate Audit

The stage rail represents the execution progress across a pipeline. Stages are defined either by the pipeline's YAML manifest (via `lib.pipeline_loader`) or fall back to a canonical default stage list [backlot/state.py:27-30, 63-94]().

### Stage Rail Construction (`_build_stage_rail`)

`_build_stage_rail` iterates over manifest stages, marrying current checkpoint states with historical versions [backlot/state.py:145-175](). Each stage entry contains:

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | Stage identifier (e.g., `script`, `scene_plan`, `assets`) |
| `gated` | `bool` | Whether the stage requires human approval (`human_approval_default`) |
| `produces` | `list[str]` | List of artifact types produced by this stage |
| `status` | `str` | Current status (`pending`, `in_progress`, `completed`, `awaiting_human`, `failed`) |
| `timestamp` | `str` | ISO timestamp of the latest checkpoint update |
| `review` | `dict` | Review payload/critique summary if present |
| `gate_skipped` | `bool` | Flagged `true` if a gated stage completed without passing through `awaiting_human` or receiving explicit `human_approved` evidence |

```
Sources: [backlot/state.py:63-176](), [tests/backlot/test_state.py:98-118]()
```

---

## Stall Detection and Live Window

Backlot monitors filesystem activity and agent heartbeats to determine if a run is actively executing or has stalled.

### Thresholds & Logic
*   `LIVE_WINDOW_SECONDS` (`5 * 60`): Time without filesystem activity before a board drops from `LIVE` to `IDLE` [backlot/state.py:32-33]().
*   `STALL_WINDOW_SECONDS` (`10 * 60`): An `in_progress` stage with zero filesystem activity or heartbeat updates exceeding this duration is flagged as `stalled` (`F-05`) [backlot/state.py:35-38](). Tool events from `events.jsonl` and checkpoint writes reset this inactivity clock.

```
Sources: [backlot/state.py:32-38]()
```

---

## Storyboard Join & Media Assets

The storyboard visualization is built by joining three core artifacts: `script.json`, `scene_plan.json`, and `asset_manifest.json` [backlot/README.md:27-28]().

### Storyboard Join Flow

```mermaid
graph TD
    script["script.json (Narration & Sections)"] --> join["_build_storyboard()"]
    scene["scene_plan.json (Scenes & Timing)"] --> join
    assets["asset_manifest.json (Generated Assets)"] --> join
    events["events.jsonl (Active Tool Execution)"] --> join

    join --> cards["Scene Cards (Hero Moments & Visual Status)"]
```

```
Sources: [backlot/README.md:25-32](), [tests/backlot/test_state.py:34-97]()
```

`_build_storyboard` matches scenes to script sections via `script_section_id` or temporal overlap, annotates missing visual files as errors (`visual.exists = false`), and computes active generation flags using `events.jsonl` [backlot/README.md:25-32](), [tests/backlot/test_state.py:84-134]().

---

## Project Library Summaries and Series

The Backlot server caches and aggregates project summaries for the library index view (`backlot/server.py`) [backlot/server.py:84-117]().

### Library Summary Aggregation (`_cached_summaries`)

*   `_cached_summaries()` iterates through `PROJECTS_DIR`, verifying subdirectories and checking `_summary_cache` [backlot/server.py:93-117]().
*   If a project state is unreadable or malformed, it degrades gracefully with default metadata (`pipeline_type: "unknown"`, `has_pipeline_state: false`) [backlot/server.py:104-113]().
*   Projects can optionally declare a `series` key in `project.json` [backlot/README.md:46-54](). The library and `library.js` group episodes by series, displaying series-level aggregate cards alongside loose projects [backlot/ui/library.js:94-137]().

```
Sources: [backlot/server.py:84-117](), [backlot/README.md:46-63]()
```

---

## Verification & Contract Tests

Board state derivation is validated by rigorous unit tests in `tests/backlot/test_state.py` covering:
1.  Full project derivation (`test_full_project`) [tests/backlot/test_state.py:55-97]().
2.  Gate skip detection (`test_gate_skip_detection`) [tests/backlot/test_state.py:98-118]().
3.  Generating state inference from event streams (`test_generating_state_from_events`) [tests/backlot/test_state.py:119-134]().
4.  Defensive degradation on corrupt artifacts (`test_degraded_project_never_crashes`) [tests/backlot/test_state.py:135-146]().

```
Sources: [tests/backlot/test_state.py:1-158]()
```

---

# Page: Server, SSE & Web UI

# Server, SSE & Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/launch.json](.claude/launch.json)
- [backlot/README.md](backlot/README.md)
- [backlot/server.py](backlot/server.py)
- [backlot/state.py](backlot/state.py)
- [backlot/ui/board.css](backlot/ui/board.css)
- [backlot/ui/board.html](backlot/ui/board.html)
- [backlot/ui/board.js](backlot/ui/board.js)
- [backlot/ui/index.html](backlot/ui/index.html)
- [backlot/ui/lib.js](backlot/ui/lib.js)
- [backlot/ui/library.js](backlot/ui/library.js)
- [scripts/backlot_visual_eval.py](scripts/backlot_visual_eval.py)
- [scripts/backlot_watch_captures.py](scripts/backlot_watch_captures.py)
- [tests/backlot/test_gate_scenarios.py](tests/backlot/test_gate_scenarios.py)
- [tests/backlot/test_server.py](tests/backlot/test_server.py)
- [tests/backlot/test_state.py](tests/backlot/test_state.py)
- [tests/backlot/test_ui_bug_bash.py](tests/backlot/test_ui_bug_bash.py)
- [tests/backlot/test_visual_eval.py](tests/backlot/test_visual_eval.py)
- [tests/backlot/test_watch_captures.py](tests/backlot/test_watch_captures.py)

</details>



The server, Server-Sent Events (SSE) change fan-out, and web UI components of OpenMontage form the Backlot living storyboard [backlot/README.md:1-6](). This subsystem runs locally as a read-only monitoring interface that observes project directories (`projects/`), parses checkpoints and artifacts without writing to them, and streams real-time updates to a vanilla-JavaScript single-page application (SPA).

---

## 1. FastAPI Application Architecture & Endpoints

The Backlot HTTP server is built using FastAPI [backlot/server.py:1-6](). It initializes via `create_app()` [backlot/server.py:174-175]() which registers routes for health checks, project summaries, project states, SSE event streams, media streaming, and downscaled thumbnails. 

To protect local project directories from DNS rebinding and cross-site request forgery, the application restricts accepted `Host` headers to local loopback addresses (`127.0.0.1` and `localhost`) [backlot/README.md:14-16](). Requests from unauthorized hosts receive an HTTP 400 error [backlot/README.md:15-16]().

```mermaid
graph TD
    Client["Browser SPA client"] -->|HTTP GET /api/projects| GetProjects["app.get /api/projects<br/>backlot/server.py:183"]
    Client -->|HTTP GET /api/project/{id}/state| GetState["app.get /api/project/{id}/state<br/>backlot/server.py:187"]
    Client -->|HTTP GET /api/project/{id}/events| GetEvents["app.get /api/project/{id}/events<br/>backlot/server.py:192"]
    
    GetProjects --> CachedSummaries["_cached_summaries<br/>backlot/server.py:93"]
    GetState --> LoadState["load_board_state<br/>backlot/state.py"]
    GetEvents --> SSEStream["StreamingResponse<br/>backlot/server.py:193"]

    subgraph "Code Entity Space: FastAPI Application"
        GetProjects
        GetState
        GetEvents
        CachedSummaries
        LoadState
        SSEStream
    end

    classDef default stroke:#333,fill:#fff;
```
*Diagram 1: Mapping natural language API requests to FastAPI route handlers and data retrieval functions.*

Sources: [backlot/server.py:1-194](), [backlot/README.md:1-17]()

---

## 2. ChangeHub SSE Fan-Out & Filesystem Watching

Real-time updates are driven by a background file watcher utilizing the `watchfiles` library [backlot/server.py:141-158](). The asynchronous task `_watch_projects()` monitors the root projects directory recursively [backlot/server.py:141-149](). When file changes occur, the change paths are mapped to project IDs using `_project_of_change()` [backlot/server.py:127-138](), which filters out noise directories like `node_modules`, `.git`, and `.cache` [backlot/server.py:35-36]().

The `ChangeHub` class manages SSE subscription queues [backlot/server.py:51-80](). Subscriptions can be filtered by `project_id`, preventing unrelated project activity from flooding a client queue [backlot/server.py:52-56](). When a project directory changes, `hub.publish(pid)` pushes a notification to relevant queues [backlot/server.py:70-80]().

```mermaid
graph TD
    Watcher["awatch PROJECTS_DIR<br/>backlot/server.py:149"] -->|File Changes| ProjectMap["_project_of_change<br/>backlot/server.py:127"]
    ProjectMap -->|Project ID| Invalidate["_invalidate_summary<br/>backlot/server.py:89"]
    ProjectMap -->|Project ID| HubPublish["ChangeHub.publish<br/>backlot/server.py:70"]
    HubPublish -->|Queue Push| SubscriberQueue["asyncio.Queue<br/>backlot/server.py:63"]
    SubscriberQueue -->|SSE Stream| BrowserClient["EventSource /ui/lib.js:68"]

    subgraph "Code Entity Space: Change Pipeline"
        Watcher
        ProjectMap
        Invalidate
        HubPublish
        SubscriberQueue
    end

    classDef default stroke:#333,fill:#fff;
```
*Diagram 2: Tracing filesystem watcher events through the `ChangeHub` fan-out mechanism to browser event sources.*

Sources: [backlot/server.py:50-158](), [backlot/ui/lib.js:65-81]()

---

## 3. Media & Thumbnail Serving

The server provides secure access to project assets, generated videos, and images through dedicated endpoints:
- **Media Endpoint**: Serves full-resolution media files from `projects/{project_id}/` with support for HTTP `Range` requests (crucial for video scrubbing and playback) [backlot/server.py](). Path traversal protections ensure that requested paths cannot escape the project directory [backlot/server.py]().
- **Thumbnail Endpoint**: Downscales source images into cached JPEGs (`THUMB_CACHE_DIR`) to optimize grid rendering performance in the library and board views [backlot/server.py:31-33]() [backlot/ui/lib.js:61-63](). Non-image artifacts are passed through unmodified [tests/backlot/test_server.py:140-154]().

Sources: [backlot/server.py](), [tests/backlot/test_server.py:124-155]()

---

## 4. Vanilla-JavaScript Single Page Application (SPA)

The Backlot user interface consists of static HTML templates and modular vanilla-JavaScript components located in `backlot/ui/` [backlot/server.py:31]() [backlot/ui/index.html](). It requires no heavy frontend frameworks, relying instead on lightweight DOM manipulation helpers in `lib.js` [backlot/ui/lib.js:1-103]().

### Core UI Modules
- **`lib.js`**: Provides core utilities including `getJSON()`, `el()` (a declarative DOM builder), formatting functions (`fmtDuration`, `fmtMoney`, `fmtAgo`, `fmtClock`), URL generators (`mediaURL`, `thumbURL`), SSE subscription wrappers (`subscribe`), and pseudo-waveform generators (`waveBars`) [backlot/ui/lib.js:1-103]().
- **`library.js`**: Powers the main library view (`/`), supporting project card grids, live status badges, miniature stage rails (`miniRail`), and series grouping (`group`) [backlot/ui/library.js:1-207]().
- **`board.js`**: Renders individual project boards (`/p/{project_id}`), featuring a header slate, stage timeline rail, script cards, scene filmstrips, and interactive stage drawers [backlot/ui/board.js:1-1146]().

Sources: [backlot/ui/lib.js:1-103](), [backlot/ui/library.js:1-74](), [backlot/ui/board.js:1-162]()

---

# Page: Backlot Tooling & Simulation Scripts

# Backlot Tooling & Simulation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/backlot/board-live.png](docs/images/backlot/board-live.png)
- [docs/images/backlot/library.png](docs/images/backlot/library.png)
- [docs/images/backlot/script-gate.png](docs/images/backlot/script-gate.png)
- [docs/images/backlot/storyboard.png](docs/images/backlot/storyboard.png)
- [lib/paths.py](lib/paths.py)
- [scripts/backlot_screenshot_stage.py](scripts/backlot_screenshot_stage.py)
- [scripts/backlot_simulate_run.py](scripts/backlot_simulate_run.py)
- [scripts/backlot_visual_eval.py](scripts/backlot_visual_eval.py)
- [scripts/backlot_watch_captures.py](scripts/backlot_watch_captures.py)
- [tests/backlot/test_gate_scenarios.py](tests/backlot/test_gate_scenarios.py)
- [tests/backlot/test_server.py](tests/backlot/test_server.py)
- [tests/backlot/test_simulate_run.py](tests/backlot/test_simulate_run.py)
- [tests/backlot/test_visual_eval.py](tests/backlot/test_visual_eval.py)
- [tests/backlot/test_watch_captures.py](tests/backlot/test_watch_captures.py)

</details>



## Purpose and Scope
This section covers the auxiliary simulation drivers, screenshot harnesses, visual regression test scripts, and watch-capture tools designed to exercise, stage, and evaluate the Backlot monitoring interface. These scripts interact directly with the core checkpoint persistence contracts (`lib/checkpoint.py`), event emitters (`lib/events.py`), and FastAPI server endpoints (`backlot/server.py`) to simulate full production runs and maintain deterministic visual coverage.

Sources: `scripts/backlot_simulate_run.py`, `scripts/backlot_screenshot_stage.py`, `scripts/backlot_visual_eval.py`, `scripts/backlot_watch_captures.py`, `lib/paths.py` [scripts/backlot_simulate_run.py:1-13](), [lib/paths.py:1-17]()

---

## Simulation Driver (`scripts/backlot_simulate_run.py`)
The simulation driver script executes a deterministic mock pipeline run on disk to test the Backlot live board without needing real AI provider API keys or external inference. It invokes core functions such as `init_project()` and `write_checkpoint()` from checkpoint libraries to step through project creation, in-progress updates, human review gates (`awaiting_human`), tool invocation events, and progressive artifact writes.

### Key Implementation Details
- **Command-Line Interface**: Parses arguments `--project` (default `backlot-demo-run`), `--fast` (compresses sleep intervals to ~0.3s for CI/automated validation), and `--cleanup` (removes the project directory upon completion) [scripts/backlot_simulate_run.py:62-67]().
- **Stage Progression**: Simulates production phases (`research`, `proposal`, `script`, `scene_plan`, `assets`) by creating schema-valid artifacts and cycling through checkpoint statuses [scripts/backlot_simulate_run.py:84-159]().
- **Event Emission**: Emits per-scene tool events using `emit_event()` to populate the event log and simulate live asset generation (e.g., `flux_image`) [scripts/backlot_simulate_run.py:133-143]().

### Smoke Testing
The smoke test `tests/backlot/test_simulate_run.py` invokes `scripts/backlot_simulate_run.py` inside a isolated temporary directory using the `OPENMONTAGE_PROJECTS_DIR` environment variable, verifying that the proposal and assets checkpoints reach `completed` status with proper history archives [tests/backlot/test_simulate_run.py:15-41]().

```mermaid
Title: "SimulationDriverExecution"

subgraph "CodeSpace"
  CLI["main()"] --> Init["init_project()"]
  Init --> StageLoop["cp(stage, status, artifacts)"]
  StageLoop --> WriteCP["write_checkpoint()"]
  StageLoop --> EmitEvt["emit_event()"]
end

subgraph "DiskSpace"
  WriteCP --> ProjJson["project.json"]
  WriteCP --> CheckpointFile["checkpoint_{stage}.json"]
  EmitEvt --> EventsLog["events.jsonl"]
end

    classDef default stroke:#333,fill:#fff;
```
*Sources: `scripts/backlot_simulate_run.py`, `tests/backlot/test_simulate_run.py`, `lib/paths.py` [scripts/backlot_simulate_run.py:62-159](), [tests/backlot/test_simulate_run.py:15-41](), [lib/paths.py:1-17]()*

---

## Staging & Screenshot Capture (`scripts/backlot_screenshot_stage.py`)
To capture documentation assets and maintain clean visual goldens without relying on external assets, `scripts/backlot_screenshot_stage.py` programmatically generates mock cinematic placeholder art, structures project directories under `.backlot/screenshot-stage`, configures the `OPENMONTAGE_PROJECTS_DIR` environment variable, and drives Playwright screenshot routines [scripts/backlot_screenshot_stage.py:1-38]().

### Generated Assets & Decision Logs
- **Procedural Plates**: `cinematic_frame()` builds moody gradient plates with procedural horizon glow, vignette filters, and noise grain using PIL (`Image`, `ImageDraw`, `ImageFilter`, `ImageChops`) [scripts/backlot_screenshot_stage.py:44-98]().
- **Decision Logs**: `decision_log()` constructs structured decision records (`decisions` list) containing category metadata, provider scoring, and user-visible rationales to populate the Backlot UI drawers [scripts/backlot_screenshot_stage.py:141-163]().

Sources: `scripts/backlot_screenshot_stage.py` [scripts/backlot_screenshot_stage.py:1-163]()

---

## Visual Evaluation & Regression Testing (`scripts/backlot_visual_eval.py`)
The visual evaluation script (`scripts/backlot_visual_eval.py`) validates Backlot UI stability by launching a local FastAPI server instance, capturing viewport screenshots via Playwright, and comparing them against stored goldens [scripts/backlot_visual_eval.py:1-117]().

### Core Functions & Pixel Comparison
- **`compare_images()`**: Compares expected and actual image buffers by computing changed-pixel ratios against a threshold (default `0.015`), supports region masking via bounding boxes, and generates an annotated red-highlighted diff image on drift detection [scripts/backlot_visual_eval.py:49-87]().
- **`run_interactions()`**: Executes a synchronization test using Playwright (`sync_playwright()`) to verify browser interactions such as clicking stage cards, opening side drawers, triggering modal dialogs, and verifying take inspectors [scripts/backlot_visual_eval.py:166-189]().
- **Unit Tests**: `tests/backlot/test_visual_eval.py` validates `compare_images()` behavior under large drift scenarios and masked regional constraints [tests/backlot/test_visual_eval.py:1-43]().

```mermaid
Title: "VisualEvalAndDiffPipeline"

subgraph "CodeSpace"
  EvalMain["run_interactions()"] --> Playwright["sync_playwright()"]
  Playwright --> CompImg["compare_images()"]
  CompImg --> PILDiff["ImageChops.difference()"]
end

subgraph "StorageSpace"
  PILDiff --> GoldenDir["internal/evals/goldens/"]
  PILDiff --> DiffOutput["internal/evals/captures/diffs/"]
end

    classDef default stroke:#333,fill:#fff;
```
*Sources: `scripts/backlot_visual_eval.py`, `tests/backlot/test_visual_eval.py` [scripts/backlot_visual_eval.py:49-87](), [scripts/backlot_visual_eval.py:166-189](), [tests/backlot/test_visual_eval.py:1-43]()*

---

## Dogfood Watcher (`scripts/backlot_watch_captures.py`)
The dogfood watcher script (`scripts/backlot_watch_captures.py`) monitors active production runs by polling the Backlot state API, detecting board-relevant mutations, and automatically capturing snapshots [scripts/backlot_watch_captures.py:1-24]().

### Fingerprinting & Slugs
- **`capture_slug()`**: Sanitizes project identifiers, stage names, and statuses to create filesystem-safe screenshot name stems [scripts/backlot_watch_captures.py:31-38]().
- **`state_fingerprint()`**: Serializes a hashable representation of board-visible state while intentionally ignoring volatile metadata such as `last_activity` timestamps. It monitors stage statuses, gate skip flags, storyboard scene visuals, take lists, cost counters, and event tails [scripts/backlot_watch_captures.py:40-84]().
- **Unit Tests**: `tests/backlot/test_watch_captures.py` confirms that filesystem sanitization handles path traversal attempts gracefully and that `state_fingerprint()` correctly isolates board-relevant state changes from noise [tests/backlot/test_watch_captures.py:1-47]().

Sources: `scripts/backlot_watch_captures.py`, `tests/backlot/test_watch_captures.py` [scripts/backlot_watch_captures.py:31-84](), [tests/backlot/test_watch_captures.py:1-47]()

---

# Page: Skills & Agent Knowledge Packs

# Skills & Agent Knowledge Packs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/grok-media/SKILL.md](.agents/skills/grok-media/SKILL.md)
- [.env.example](.env.example)
- [.python-version](.python-version)
- [AGENT_GUIDE.md](AGENT_GUIDE.md)
- [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)
- [README.md](README.md)
- [assets/showcase.jpg](assets/showcase.jpg)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [pipeline_defs/animation.yaml](pipeline_defs/animation.yaml)
- [skills/INDEX.md](skills/INDEX.md)
- [skills/core/remotion.md](skills/core/remotion.md)
- [skills/creative/commercial-product-video.md](skills/creative/commercial-product-video.md)
- [skills/creative/image-provider-usage.md](skills/creative/image-provider-usage.md)
- [skills/creative/prompting/grok-prompting.md](skills/creative/prompting/grok-prompting.md)
- [skills/meta/onboarding.md](skills/meta/onboarding.md)
- [skills/meta/video-reference-analyst.md](skills/meta/video-reference-analyst.md)
- [skills/pipelines/animation/asset-director.md](skills/pipelines/animation/asset-director.md)
- [skills/pipelines/animation/compose-director.md](skills/pipelines/animation/compose-director.md)
- [skills/pipelines/animation/scene-director.md](skills/pipelines/animation/scene-director.md)
- [skills/pipelines/cinematic/scene-director.md](skills/pipelines/cinematic/scene-director.md)
- [skills/pipelines/explainer/asset-director.md](skills/pipelines/explainer/asset-director.md)
- [skills/pipelines/explainer/compose-director.md](skills/pipelines/explainer/compose-director.md)
- [skills/pipelines/explainer/scene-director.md](skills/pipelines/explainer/scene-director.md)
- [tools/graphics/recraft_image.py](tools/graphics/recraft_image.py)

</details>



OpenMontage implements a three-layer knowledge architecture that bridges natural language intent with concrete code execution and external API specifications. The orchestrating AI agent relies on this structure to discover tools, execute stage director workflows, and ingest vendor-specific technical constraints.

This is a parent page providing a high-level overview of the skill system. For detailed specifications, see child pages [Meta Skills & Creative Guides](#6.1) and [Vendor Skill Packs (.agents / .claude)](#6.2).

---

## Three-Layer Knowledge Architecture

The system decouples tool declarations, project workflows, and external technology documentation into three distinct abstraction layers. The orchestrator queries the runtime registry (`tools/tool_registry.py`) to determine available capabilities, inspects project-specific instructions (`skills/`), and loads technical knowledge packs (`.agents/skills/`) on-demand.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL["User Production Request"] --> Agent["AI Agent Orchestrator"]
    end
    subgraph "Code_Entity_Space"
        Agent --> L1["Layer 1: tools/tool_registry.py"]
        L1 --> Base["tools/base_tool.py:BaseTool"]
        Base --> Reg["ToolRegistry Singleton"]
        
        Agent --> L2["Layer 2: skills/ (Project Instructions)"]
        L2 --> Meta["skills/meta/"]
        L2 --> Pipelines["skills/pipelines/"]
        
        L1 -.->|"agent_skills[] references"| L3["Layer 3: .agents/skills/"]
        L3 --> Vendor["Vendor API & Tech Knowledge Packs"]
    end
```

**Sources:** [skills/INDEX.md:7-32](), [PROJECT_CONTEXT.md:33-42]()

### Layer 1: Tool Registry & Metadata Contracts
Layer 1 defines runtime capabilities through Python tool definitions. Every tool subclasses `BaseTool` (`[tools/base_tool.py]()`) and declares metadata including capability families, execution tiers, stability flags, and explicit references to Layer 3 knowledge via `agent_skills[]` (`[skills/INDEX.md:10-14]`). The singleton `ToolRegistry` (`[tools/tool_registry.py]()`) auto-discovers these modules at startup.

### Layer 2: Project-Specific Instructions
Layer 2 houses OpenMontage-specific conventions under `skills/` (`[skills/INDEX.md:16-18]`). This includes core subsystem guides (`core/`), creative directives (`creative/`), execution protocols (`meta/`), and pipeline-specific stage director scripts (`pipelines/`).

### Layer 3: Vendor Skill Packs & Technical Knowledge
Layer 3 (`.agents/skills/`) stores third-party technology rules, SDK contracts, and API prompting guides (such as Remotion best practices, GSAP animation rules, and provider integrations) (`[skills/INDEX.md:22-25]`).

---

## Execution Flow and Knowledge Retrieval

When processing a user request, the agent traverses the knowledge architecture to resolve tool selection, parameter formatting, and execution constraints without hardcoded orchestrator logic.

```mermaid
graph LR
    subgraph "Natural_Language"
        REQ["User Instruction"] --> DIR["skills/pipelines/*/stage-director.md"]
    end
    subgraph "Code_Entity_Space"
        DIR --> REG["tools/tool_registry.py:registry.discover()"]
        REG --> TOOL["tools/base_tool.py:BaseTool.execute()"]
        TOOL --> L3K["Layer 3: .agents/skills/*"]
        L3K --> EXEC["External API / Local Runtime"]
    end
```

**Sources:** [AGENT_GUIDE.md:49-80](), [docs/ARCHITECTURE.md:90-108]()

---

## Child Page Links

Detailed documentation for the skill system is split across two child pages:

* **[Meta Skills & Creative Guides](#6.1)** — Covers project-level instructions in `skills/meta/` (onboarding protocols, review systems, checkpoint handlers, taste direction, video reference analysis) and creative guides for prompt engineering, editorial rhythm, and composition styles.
* **[Vendor Skill Packs (.agents / .claude)](#6.2)** — Covers Layer-3 technology packs stored in `.agents/skills/` and `.claude/` (Remotion patterns, HyperFrames authoring contracts, Manim, Three.js, GSAP plugins, D3 data visualization, and provider-specific prompt schemas).

**Sources:** [PROJECT_CONTEXT.md:23-31](), [skills/INDEX.md:83-105]()

---

# Page: Meta Skills & Creative Guides

# Meta Skills & Clear Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/grok-media/SKILL.md](.agents/skills/grok-media/SKILL.md)
- [pipeline_defs/animation.yaml](pipeline_defs/animation.yaml)
- [scripts/atelier_snapshots.py](scripts/atelier_snapshots.py)
- [skills/core/remotion.md](skills/core/remotion.md)
- [skills/creative/broll-planning.md](skills/creative/broll-planning.md)
- [skills/creative/cinematic.md](skills/creative/cinematic.md)
- [skills/creative/image-provider-usage.md](skills/creative/image-provider-usage.md)
- [skills/creative/prompting/grok-prompting.md](skills/creative/prompting/grok-prompting.md)
- [skills/creative/prompting/hunyuan-prompting.md](skills/creative/prompting/hunyuan-prompting.md)
- [skills/creative/prompting/ltx-prompting.md](skills/creative/prompting/ltx-prompting.md)
- [skills/creative/prompting/seedance-prompting.md](skills/creative/prompting/seedance-prompting.md)
- [skills/creative/prompting/sora-prompting.md](skills/creative/prompting/sora-prompting.md)
- [skills/creative/prompting/veo-prompting.md](skills/creative/prompting/veo-prompting.md)
- [skills/creative/storytelling.md](skills/creative/storytelling.md)
- [skills/meta/animation-runtime-selector.md](skills/meta/animation-runtime-selector.md)
- [skills/meta/bespoke-composition.md](skills/meta/bespoke-composition.md)
- [skills/meta/checkpoint-protocol.md](skills/meta/checkpoint-protocol.md)
- [skills/meta/onboarding.md](skills/meta/onboarding.md)
- [skills/meta/reviewer.md](skills/meta/reviewer.md)
- [skills/meta/video-reference-analyst.md](skills/meta/video-reference-analyst.md)
- [skills/pipelines/animation/asset-director.md](skills/pipelines/animation/asset-director.md)
- [skills/pipelines/animation/compose-director.md](skills/pipelines/animation/compose-director.md)
- [skills/pipelines/animation/proposal-director.md](skills/pipelines/animation/proposal-director.md)
- [skills/pipelines/animation/scene-director.md](skills/pipelines/animation/scene-director.md)
- [skills/pipelines/cinematic/scene-director.md](skills/pipelines/cinematic/scene-director.md)
- [skills/pipelines/explainer/asset-director.md](skills/pipelines/explainer/asset-director.md)
- [skills/pipelines/explainer/compose-director.md](skills/pipelines/explainer/compose-director.md)
- [skills/pipelines/explainer/proposal-director.md](skills/pipelines/explainer/proposal-director.md)
- [skills/pipelines/explainer/scene-director.md](skills/pipelines/explainer/scene-director.md)
- [tools/graphics/recraft_image.py](tools/graphics/recraft_image.py)

</details>



## Purpose and Scope
This page details the **Meta Skills** (`skills/meta/`) and **Creative Guides** (`skills/creative/`) of OpenMontage. Meta skills provide instruction-driven protocols that govern agent behavior, quality review, persistence gating, reference analysis, and bespoke composition modes across production pipelines. Creative guides establish prompt engineering vocabularies and visual design primitives (such as the CMU/Harvard CHAI 5-aspect breakdown) consumed by pipeline directors and asset generation tools.

Sources: `skills/meta/video-reference-analyst.md:1-25`, `skills/meta/bespoke-composition.md:1-14`, `skills/meta/reviewer.md:1-10`, `skills/meta/checkpoint-protocol.md:1-10`

---

## 1. Reviewer & Checkpoint Protocols

The OpenMontage execution model replaces rigid Python validation classes with instruction-driven meta skills: `skills/meta/reviewer.md` and `skills/meta/checkpoint-protocol.md`. 

### The Reviewer Contract (CHAI Rules)
The reviewer acts as a strict quality gate between completed stage work and persistence checkpoints. Grounded in the CMU/Harvard CHAI study (*"Building a Precise Video Language with Human-AI Oversight"*), every review pass enforces three properties:
1. **Accurate**: Findings must reference a concrete artifact field, line number, or asset frame (`[skills/meta/reviewer.md:13-13]()`).
2. **Complete**: Scans for pattern matches of discovered errors across the entire artifact (`[skills/meta/reviewer.md:15-15]()`).
3. **Constructive**: Critical findings *must* carry a concrete `proposed_fix` (`[skills/meta/reviewer.md:17-17]()`). Findings without fixes are downgraded to `investigation`.

### Checkpoint Protocol and Gate Enforcement
Checkpoints save pipeline state to enable resume-from-failure and human oversight. Stage gating is strictly controlled by the pipeline manifest (`pipeline_defs/*.yaml`). When `human_approval_default: true`, the agent must write a checkpoint with `status="awaiting_human"`, present an artifact summary, and **end its turn** (`[skills/meta/checkpoint-protocol.md:110-136]()`).

```
Title: Pipeline Stage Gating and Checkpointing Workflow
mermaid
graph TD
    A["StageExecution"] --> B["skills/meta/reviewer.md"]
    B --> C{"Schema Valid & Zero Criticals?"}
    C -->|No| D["Revise Artifact (Max 2 Rounds)"]
    D --> B
    C -->|Yes| E["lib.checkpoint.write_checkpoint()"]
    E --> F{"Manifest: human_approval_default?"}
    F -->|True| G["Status: awaiting_human"]
    G --> H["End Agent Turn & Wait For User"]
    H --> I{"User Response"}
    I -->|Approved| J["lib.checkpoint.write_checkpoint(status='completed')"]
    I -->|Revision Requested| K["Return to Stage Director"]
    F -->|False| L["Status: completed (Auto-Proceed)"]
```

Sources: `skills/meta/reviewer.md:1-134`, `skills/meta/checkpoint-protocol.md:1-157`

---

## 2. Video Reference Analyst & 5-Aspect Structure

When users supply a video URL or file as a *reference* (`"make me something like this"`), the agent invokes `skills/meta/video-reference-analyst.md` alongside `VideoAnalyzer` tools (`[skills/meta/video-reference-analyst.md:5-11]()`).

### Motion Classification & The 5-Aspect Breakdown
The analyst executes `video_analyzer.execute()` and categorizes scenes by `motion_type` (`motion_clip`, `animated_still`, `static_image`) to route downstream generators (`[skills/meta/video-reference-analyst.md:30-79]()`). The resulting `VideoAnalysisBrief` enforces a mandatory **5-aspect structured output** that downstream stages (`proposal-director`, `script-director`, `scene-director`) ingest directly (`[skills/meta/video-reference-analyst.md:95-98]()`):

```
Title: Video Reference Analysis Data Flow
mermaid
graph TD
    A["User Reference Input (URL/File)"] --> B["VideoAnalyzer.execute()"]
    B --> C["VideoAnalysisBrief (5-Aspects)"]
    C --> D["Subject: Attributes & Transitions"]
    C --> E["Subject Motion: Temporal Order"]
    C --> F["Scene: Overlays, POV & Setting"]
    C --> G["Spatial Framing: Shot Size & Depth"]
    C --> H["Camera: Speed, Lens & Movement"]
    D --> I["proposal-director / script-director"]
    E --> I
    F --> I
    G --> I
    H --> I
```

Sources: `skills/meta/video-reference-analyst.md:1-125`

---

## 3. Bespoke Composition & Atelier Mode

By default, OpenMontage utilizes templated scene composition (`composition_mode: "templated"`), assembling stock `cut.type` blocks. For hero pieces and custom brand work, the agent invokes `skills/meta/bespoke-composition.md` to enter **Atelier Mode** (`composition_mode: "atelier"`) (`[skills/meta/bespoke-composition.md:1-27]()`).

### Architecture of Atelier Runtimes
Atelier mode bypasses standard template registries, allowing the agent to hand-author compositions under `projects/<slug>/` (`[skills/meta/bespoke-composition.md:33-36]()`):

* **Remotion Runtime**: `composition_mode: "atelier"` routes rendering to `_render_via_atelier`, bypassing the stock `Explainer` `cut.type` registry (`[skills/meta/bespoke-composition.md:33-33]()`).
* **HyperFrames Runtime**: Inherently atelier-style. Every composition is a hand-authored HTML file with `data-*` timing attributes and GSAP timelines. The `render_runtime: "hyperframes"` configuration executes via `hyperframes_compose` (`[skills/meta/bespoke-composition.md:34-36]()`).

Sources: `skills/meta/bespoke-composition.md:1-96`

---

## 4. Animation Runtimes and Creative Prompting

Animation pipelines (`pipeline_defs/animation.yaml`) coordinate specialized directors (`executive-producer`, `research-director`, `proposal-director`, `script-director`, `scene-director`, `asset-director`, `compose-director`) (`[pipeline_defs/animation.yaml:30-44]()`).

### Asset Director & Multi-Image Animation Workflow
For `animation_mode == "image_animation"`, the `asset-director` generates 2-3 images per scene using nearby seed values (e.g., seed `100` and `101`) to create crossfade motion (`[skills/pipelines/animation/asset-director.md:63-88]()`). Generated assets *must* be copied to the Remotion public directory (`remotion-composer/public/<project-name>/`) so that `staticFile()` can resolve them during render (`[skills/pipelines/animation/asset-director.md:90-95]()`).

```
Title: Animation Asset Generation & Remotion Staging
mermaid
graph TD
    A["scene_plan artifact"] --> B["asset-director (Animation Pipeline)"]
    B --> C["image_selector (Nearby Seeds A/B)"]
    C --> D["Generated Image Assets"]
    D --> E["Copy to remotion-composer/public/<project-slug>/"]
    E --> F["Remotion staticFile() resolution"]
    F --> G["_render_via_remotion()"]
```

Sources: `pipeline_defs/animation.yaml:30-44`, `skills/pipelines/animation/asset-director.md:1-131`, `skills/core/remotion.md:1-109`

---

# Page: Vendor Skill Packs (.agents / .claude)

# Vendor Skill Packs (.agents / .claude)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/d3-viz/SKILL.md](.agents/skills/d3-viz/SKILL.md)
- [.agents/skills/flux-best-practices/SKILL.md](.agents/skills/flux-best-practices/SKILL.md)
- [.agents/skills/gsap-core/SKILL.md](.agents/skills/gsap-core/SKILL.md)
- [.agents/skills/gsap-frameworks/SKILL.md](.agents/skills/gsap-frameworks/SKILL.md)
- [.agents/skills/gsap-performance/SKILL.md](.agents/skills/gsap-performance/SKILL.md)
- [.agents/skills/gsap-plugins/SKILL.md](.agents/skills/gsap-plugins/SKILL.md)
- [.agents/skills/gsap-react/SKILL.md](.agents/skills/gsap-react/SKILL.md)
- [.agents/skills/gsap-scrolltrigger/SKILL.md](.agents/skills/gsap-scrolltrigger/SKILL.md)
- [.agents/skills/gsap-timeline/SKILL.md](.agents/skills/gsap-timeline/SKILL.md)
- [.agents/skills/gsap-utils/SKILL.md](.agents/skills/gsap-utils/SKILL.md)
- [.agents/skills/gsap/README.md](.agents/skills/gsap/README.md)
- [.agents/skills/kling-official/SKILL.md](.agents/skills/kling-official/SKILL.md)
- [.agents/skills/motion-graphics/agents/builder.md](.agents/skills/motion-graphics/agents/builder.md)
- [.agents/skills/motion-graphics/agents/director.md](.agents/skills/motion-graphics/agents/director.md)
- [.agents/skills/remotion-best-practices/SKILL.md](.agents/skills/remotion-best-practices/SKILL.md)
- [.agents/skills/vercel-composition-patterns/SKILL.md](.agents/skills/vercel-composition-patterns/SKILL.md)
- [.agents/skills/vercel-react-best-practices/SKILL.md](.agents/skills/vercel-react-best-practices/SKILL.md)
- [.agents/skills/website-to-video/SKILL.md](.agents/skills/website-to-video/SKILL.md)
- [.claude/skills/flux-best-practices/SKILL.md](.claude/skills/flux-best-practices/SKILL.md)
- [.claude/skills/vercel-composition-patterns/SKILL.md](.claude/skills/vercel-composition-patterns/SKILL.md)
- [.claude/skills/vercel-react-best-practices/SKILL.md](.claude/skills/vercel-react-best-practices/SKILL.md)
- [scripts/kling_official_animated_explainer_e2e.py](scripts/kling_official_animated_explainer_e2e.py)
- [tests/contracts/conftest.py](tests/contracts/conftest.py)
- [tests/contracts/test_kling_official_avatar.py](tests/contracts/test_kling_official_avatar.py)
- [tests/contracts/test_kling_official_e2e_script.py](tests/contracts/test_kling_official_e2e_script.py)
- [tests/contracts/test_kling_official_image.py](tests/contracts/test_kling_official_image.py)
- [tests/contracts/test_kling_official_video.py](tests/contracts/test_kling_official_video.py)
- [tests/contracts/test_kling_tts.py](tests/contracts/test_kling_tts.py)
- [tests/fixtures/kling_official/schema_snapshot.json](tests/fixtures/kling_official/schema_snapshot.json)

</details>



## Purpose and Scope

This wiki page documents Layer-3 generic API and technology knowledge packs in OpenMontage, residing under `.agents/` and `.claude/`. These skill packs provide domain-specific instructions, prompt formulas, API protocol guidelines, and optimization best practices for third-party tools, rendering runtimes, and external vendor APIs (such as GSAP, D3.js, Kling, FLUX, Remotion, and Vercel React patterns). They bridge general agent instructions with precise technical contracts required by OpenMontage execution tools and composition runtimes.

---

## 1. Directory Structure and Mirroring Architecture

Vendor skill packs are mirrored across multiple agent vendor directories (`.agents/skills/`, `.claude/skills/`) to ensure uniform availability regardless of which orchestration agent or LLM runner hosts the active session. Each skill pack uses standard frontmatter configuration (`name`, `description`, `metadata`) and references modular sub-rules under subdirectories.

```
.agents/
  skills/
    gsap/
      README.md
    gsap-core/
      SKILL.md
    kling-official/
      SKILL.md
    d3-viz/
      SKILL.md
.claude/
  skills/
    flux-best-practices/
      SKILL.md
    vercel-react-best-practices/
      SKILL.md
```

Tools declare their required skill dependencies via the `agent_skills` attribute on tool classes, allowing the orchestration layer to pre-load relevant knowledge packs before invoking tool execution or code generation.

### Diagram 1: Natural Language Space to Code Entity Space — Skill-to-Tool Binding

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User requests Kling avatar sync"]
        NL2["Agent loads skill pack: kling-official"]
    end

    subgraph "Code Entity Space"
        SKILL["".agents/skills/kling-official/SKILL.md""] -->|Metadata Binding| TOOL["KlingAvatar (tools/avatar/kling_avatar.py)"]
        TEST["tests/contracts/test_kling_official_avatar.py"] -->|Validates| TOOL
        TOOL -->|Executes via| CLIENT["KlingClient"]
    end

    NL1 --> NL2 --> SKILL
```

Sources: 
- `.agents/skills/kling-official/SKILL.md:1-24`
- `tests/contracts/test_kling_official_avatar.py:21-40`

---

## 2. Animation & Motion Graphics Knowledge Packs (GSAP & D3)

OpenMontage supports advanced rendering targets like HyperFrames and Remotion compositions. When primitive interpolation is insufficient, agents rely on specialized animation and visualization skill packs.

### GSAP Knowledge Family
The GreenSock Animation Platform (GSAP) skill family is organized into modular directories (`gsap-core`, `gsap-timeline`, `gsap-plugins`, `gsap-react`, `gsap-utils`) mapped by `.agents/skills/gsap/README.md` [.agents/skills/gsap/README.md:1-29](). 

Since standard GSAP relies on `requestAnimationFrame` (which is non-deterministic for video rendering), OpenMontage integrates GSAP deterministically within HyperFrames and Remotion via frame-seeking adapters:
- Pause timelines on creation: `const tl = gsap.timeline({ paused: true })` [.agents/skills/gsap/README.md:42]()
- Drive progress explicitly from frame counts or time: `tl.progress(frame / durationInFrames)` or `tl.seek(frame / fps)` [.agents/skills/gsap/README.md:43-44]()
- Register timelines on `window.__timelines` for external renderer control [.agents/skills/gsap/README.md:12]().

### D3.js Visualization (`d3-viz`)
The `.agents/skills/d3-viz/SKILL.md` pack instructs agents on binding data to DOM elements, setting up reactive scales, and constructing publication-quality charts, force-directed graphs, and geographic visualizations [.agents/skills/d3-viz/SKILL.md:6-22](). It supports two integration patterns:
1. **Direct DOM manipulation**: Imperative updates on `#chart` SVG elements [.agents/skills/d3-viz/SKILL.md:46-69]()
2. **Declarative rendering**: Using D3 for data layout calculation (`d3.scaleLinear`, layout generators) while delegating DOM rendering to React, Vue, or Svelte components [.agents/skills/d3-viz/SKILL.md:72-91]().

Sources:
- `.agents/skills/gsap/README.md:1-54`
- `.agents/skills/d3-viz/SKILL.md:1-212`

---

## 3. Provider-Specific Official API Packs

Official provider skill packs define precise request payload structures, task protocols, authentication headers, and capability boundaries.

### Kling Official Direct API (`kling-official`)
The `kling-official` skill distinguishes official Kling API endpoints (`KLING_API_KEY`, `https://api-singapore.klingai.com`) from fallback third-party wrappers like fal.ai [.agents/skills/kling-official/SKILL.md:11-37](). It governs task protocol parsing:
- **Classic APIs**: Task ID at `data.task_id`, statuses (`submitted`, `processing`, `succeed`, `failed`), result path `data.task_result` [.agents/skills/kling-official/SKILL.md:41-45]()
- **Turbo APIs**: Task ID at `data.id`, poll path `/tasks?task_ids=<id>`, statuses (`submitted`, `processing`, `succeeded`, `failed`), result path `data[0].outputs[]` [.agents/skills/kling-official/SKILL.md:47-52]()

### Diagram 2: Natural Language Space to Code Entity Space — Kling Avatar & Payload Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q["Prompt: 'Generate pro avatar video with audio'" ]
    end

    subgraph "Code Entity Space"
        SKILL["".agents/skills/kling-official/SKILL.md""] -->|References| TOOL["KlingAvatar (tools/avatar/kling_avatar.py)"]
        TOOL -->|Calls _build_request()| REQ["Payload Dict (image, sound_file, mode)"]
        REQ -->|Tested by| TEST["test_avatar_payload_uses_image_and_audio_paths()"]
        TEST -->|Verifies| EXEC["KlingAvatar.execute()"]
    end

    Q --> SKILL
```

Sources:
- `.agents/skills/kling-official/SKILL.md:1-150`
- `tests/contracts/test_kling_official_avatar.py:41-64`

### FLUX Image Generation (`flux-best-practices`)
Maintained by Black Forest Labs, `.claude/skills/flux-best-practices/SKILL.md` defines prompt structuring formulas `[Subject] + [Action/Pose] + [Style/Medium] + [Context/Setting] + [Lighting] + [Camera/Technical]` [.claude/skills/flux-best-practices/SKILL.md:28-32](), model selection tiers (`flux.2 [klein]`, `flux.2 [max]`, `flux.2 [pro]`, `flux.2 [flex]`) [.claude/skills/flux-best-practices/SKILL.md:34-45](), and strict rules (e.g., no negative prompts, use of quoted text for typography, and hex color specifications) [.claude/skills/flux-best-practices/SKILL.md:47-55]().

Sources:
- `.agents/skills/kling-official/SKILL.md:1-150`
- `.claude/skills/flux-best-practices/SKILL.md:1-85`
- `tests/contracts/test_kling_official_avatar.py:1-185`

---

## 4. Frontend, React & Rendering Framework Packs

Engineering best practices from Vercel and Remotion are vendored into `.claude/` and `.agents/` to guide code generation for UI compositions, component trees, and performance tuning.

### Vercel React Best Practices
The `vercel-react-best-practices` pack provides 65 prioritized rules across 8 categories [.claude/skills/vercel-react-best-practices/SKILL.md:10-12]():
1. **Eliminating Waterfalls** (CRITICAL): `async-defer-await`, `async-parallel`, `async-api-routes` [.claude/skills/vercel-react-best-practices/SKILL.md:40-46]()
2. **Bundle Size Optimization** (CRITICAL): `bundle-barrel-imports`, `bundle-dynamic-imports` [.claude/skills/vercel-react-best-practices/SKILL.md:48-55]()
3. **Server-Side & Client Performance**: `server-cache-react`, `client-swr-dedup`, `rerender-memo` [.claude/skills/vercel-react-best-practices/SKILL.md:56-92]()

### Vercel Composition Patterns
The `vercel-composition-patterns` pack guides component architecture to prevent boolean prop proliferation [.claude/skills/vercel-react-best-practices/SKILL.md:1-15, .claude/skills/vercel-composition-patterns/SKILL.md:15-20]():
- **Component Architecture**: `architecture-avoid-boolean-props`, `architecture-compound-components` [.claude/skills/vercel-composition-patterns/SKILL.md:45-51]()
- **State Management**: `state-decouple-implementation`, `state-context-interface`, `state-lift-state` [.claude/skills/vercel-composition-patterns/SKILL.md:52-59]()
- **Implementation Patterns**: `patterns-explicit-variants`, `patterns-children-over-render-props` [.claude/skills/vercel-composition-patterns/SKILL.md:60-66]()

### Remotion Best Practices
The `remotion-best-practices` skill indexes domain-specific rules for Remotion video creation, covering 3D content (Three.js/R3F), typography animations, captions, audio visualization, calculate-metadata, and parameter schemas [.agents/skills/remotion-best-practices/SKILL.md:1-61]().

Sources:
- `.agents/skills/remotion-best-practices/SKILL.md:1-62`
- `.claude/skills/vercel-react-best-practices/SKILL.md:1-140`
- `.claude/skills/vercel-composition-patterns/SKILL.md:1-92`

---

# Page: Testing, CI & Contributing

# Testing, CI & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/provider-refresh-oct23/SKILL.md](.agents/skills/provider-refresh-oct23/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [docs/provider-refresh-2026-10-23.md](docs/provider-refresh-2026-10-23.md)
- [tests/contracts/test_phase3_contracts.py](tests/contracts/test_phase3_contracts.py)
- [tests/tools/test_google_imagen_gemini_backend.py](tests/tools/test_google_imagen_gemini_backend.py)
- [tests/tools/test_google_imagen_multi_output.py](tests/tools/test_google_imagen_multi_output.py)
- [tests/tools/test_google_vertex_backends.py](tests/tools/test_google_vertex_backends.py)
- [tools/google_credentials.py](tools/google_credentials.py)
- [tools/graphics/google_imagen.py](tools/graphics/google_imagen.py)
- [tools/video/kling_video.py](tools/video/kling_video.py)
- [tools/video/minimax_video.py](tools/video/minimax_video.py)
- [tools/video/veo_video.py](tools/video/veo_video.py)

</details>



This page provides a high-level overview of the test suites, continuous integration (CI) pipelines, and contribution workflows that maintain software quality and reliability across OpenMontage components, provider integrations, and execution runtimes. 

As a parent page, it introduces the core testing paradigms and development workflows while deferring granular implementation details to its designated child pages:
- [Contract & Tool Test Suites](#7.1)
- [CI, Scripts & Review Process](#7.2)

---

## Testing Architecture Overview

OpenMontage tests span multiple tiers, ranging from lightweight unit tests and isolated tool contract verifications to end-to-end replay simulations. Contract test suites such as `tests/contracts/test_phase3_contracts.py` validate instruction-driven architectures, tool tiers (`ToolTier.GENERATE`), and pipeline manifests [tests/contracts/test_phase3_contracts.py:1-5](). Provider-specific tools (such as `GoogleImagen` in `tools/graphics/google_imagen.py` or `VeoVideo` in `tools/video/veo_video.py`) undergo strict input/output, credential resolution, and multi-output regression verifications [tests/tools/test_google_imagen_multi_output.py:1-12]().

```mermaid
graph TD
    A["Test Runner"] --> B["Contract Suites <br/> tests/contracts/test_phase3_contracts.py"]
    A --> C["Tool Unit Tests <br/> tests/tools/test_google_imagen_multi_output.py"]
    A --> D["Credential & Auth Mocks <br/> tools/google_credentials.py"]
    
    B --> E["Pipeline & Stage Validation"]
    C --> F["Provider Multi-Output Check"]
    D --> G["OAuth & Service Account Checks"]

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:1px
    style C fill:none,stroke:#333,stroke-width:1px
    style D fill:none,stroke:#333,stroke-width:1px
    style E fill:none,stroke:#333,stroke-width:1px
    style F fill:none,stroke:#333,stroke-width:1px
    style G fill:none,stroke:#333,stroke-width:1px
```
*Sources: `tests/contracts/test_phase3_contracts.py`, `tests/tools/test_google_imagen_multi_output.py`, `tools/google_credentials.py`*

---

## 7.1 Contract & Tool Test Suites

The contract and tool test harness ensures that individual provider adapters, asset generators, and pipeline stage loaders adhere strictly to defined interfaces. Phase contracts enforce schema compliance, valid error handling on network timeouts, and precise output payload counts (e.g., verifying that multi-image generations via `GoogleImagen` correctly write all requested files to disk) [tests/tools/test_google_imagen_multi_output.py:67-86](). Network guard fixtures and mock clients simulate third-party API responses without incurring live infrastructure charges.

For comprehensive details on phase contracts, conftest fixtures, and replay harnesses, see [Contract & Tool Test Suites](#7.1).

*Sources: `tests/contracts/test_phase3_contracts.py`, `tests/tools/test_google_imagen_multi_output.py`, `tools/graphics/google_imagen.py`*

---

## 7.2 CI, Scripts & Review Process

Continuous integration workflows and contribution scripts automate code validation, linting, and test execution prior to merge. Developers and agents utilize standardized issue templates (`.github/ISSUE_TEMPLATE/bug_report.yml`, `.github/ISSUE_TEMPLATE/feature_request.yml`) and pull request guidelines (`.github/PULL_REQUEST_TEMPLATE.md`) to maintain clear scope and traceability [.github/PULL_REQUEST_TEMPLATE.md:1-30]() [.github/ISSUE_TEMPLATE/bug_report.yml:1-10](). Makefile targets and maintenance scripts coordinate provider contract updates and local developer environments.

```mermaid
graph TD
    H["Contributor PR"] --> I["Pull Request Template <br/> .github/PULL_REQUEST_TEMPLATE.md"]
    I --> J["GitHub Actions CI Workflow"]
    J --> K["Contract Tests <br/> tests/contracts/test_phase3_contracts.py"]
    J --> L["Tool Regressions <br/> tests/tools/test_google_imagen_multi_output.py"]
    
    style H fill:none,stroke:#333,stroke-width:2px
    style I fill:none,stroke:#333,stroke-width:1px
    style J fill:none,stroke:#333,stroke-width:1px
    style K fill:none,stroke:#333,stroke-width:1px
    style L fill:none,stroke:#333,stroke-width:1px
```
*Sources: `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/bug_report.yml`, `tests/contracts/test_phase3_contracts.py`*

For complete documentation on workflow definitions, review processes, and provider refresh scripts, see [CI, Scripts & Review Process](#7.2).

*Sources: `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/bug_report.yml`, `.github/ISSUE_TEMPLATE/feature_request.yml`*

---

# Page: Contract & Tool Test Suites

# Contract & Tool Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/atlas-cloud/SKILL.md](.agents/skills/atlas-cloud/SKILL.md)
- [.agents/skills/provider-refresh-oct23/SKILL.md](.agents/skills/provider-refresh-oct23/SKILL.md)
- [docs/provider-refresh-2026-10-23.md](docs/provider-refresh-2026-10-23.md)
- [scripts/atlas_media_smoke.py](scripts/atlas_media_smoke.py)
- [tests/backlot/test_parallel_generation.py](tests/backlot/test_parallel_generation.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/contracts/test_atlas_tools.py](tests/contracts/test_atlas_tools.py)
- [tests/contracts/test_phase3_contracts.py](tests/contracts/test_phase3_contracts.py)
- [tests/test_network_guard.py](tests/test_network_guard.py)
- [tests/tools/test_asset_cache_dry_run.py](tests/tools/test_asset_cache_dry_run.py)
- [tests/tools/test_asset_cache_output_references.py](tests/tools/test_asset_cache_output_references.py)
- [tests/tools/test_atlas_video.py](tests/tools/test_atlas_video.py)
- [tests/tools/test_base_tool_cache_formats.py](tests/tools/test_base_tool_cache_formats.py)
- [tests/tools/test_base_tool_dependencies.py](tests/tools/test_base_tool_dependencies.py)
- [tests/tools/test_cost_tracker_governance.py](tests/tools/test_cost_tracker_governance.py)
- [tests/tools/test_google_imagen_gemini_backend.py](tests/tools/test_google_imagen_gemini_backend.py)
- [tests/tools/test_google_imagen_multi_output.py](tests/tools/test_google_imagen_multi_output.py)
- [tests/tools/test_google_vertex_backends.py](tests/tools/test_google_vertex_backends.py)
- [tests/tools/test_provider_refresh.py](tests/tools/test_provider_refresh.py)
- [tests/tools/test_scene_detect_lavfi_escape.py](tests/tools/test_scene_detect_lavfi_escape.py)
- [tools/analysis/scene_detect.py](tools/analysis/scene_detect.py)
- [tools/atlas_client.py](tools/atlas_client.py)
- [tools/atlas_models.py](tools/atlas_models.py)
- [tools/audio/gemini_tts.py](tools/audio/gemini_tts.py)
- [tools/base_tool.py](tools/base_tool.py)
- [tools/cost_tracker.py](tools/cost_tracker.py)
- [tools/google_credentials.py](tools/google_credentials.py)
- [tools/graphics/atlas_image.py](tools/graphics/atlas_image.py)
- [tools/graphics/gemini_fal_image.py](tools/graphics/gemini_fal_image.py)
- [tools/graphics/gemini_replicate_image.py](tools/graphics/gemini_replicate_image.py)
- [tools/graphics/google_imagen.py](tools/graphics/google_imagen.py)
- [tools/video/kling_video.py](tools/video/kling_video.py)
- [tools/video/minimax_video.py](tools/video/minimax_video.py)
- [tools/video/veo_video.py](tools/video/veo_video.py)

</details>



The test suite architecture in OpenMontage verifies compliance with the `BaseTool` contract, validates phase contracts (`tests/contracts/`), enforces isolation via network guards and `conftest.py` fixtures, and exercises downstream generation tools across providers (TTS, music, video, image, and analysis). This page details the implementation, data flow, and key test harnesses governing these suites.

---

## 1. Phase Contracts & Instruction-Driven Testing

Phase contracts (such as Phase 3 contracts tested in `tests/contracts/test_phase3_contracts.py`) validate the instruction-driven architecture, including tool metadata, cost estimations, pipeline manifests, style playbooks, and stage director skills [tests/contracts/test_phase3_contracts.py:1-45]().

The contract tests ensure that every registered provider adheres to uniform identity constraints (`name`, `tier`, `capability`, `provider`), supports expected input schemas, and correctly computes costs based on runtime parameters or duration [tests/contracts/test_phase3_contracts.py:83-195]().

```mermaid
graph TD
    sub5[""Natural Language Space: Phase 3 Contract Suite""]
    sub5 -->|Loads Manifests| sub6[""Code Space: lib/pipeline_loader.py""]
    sub6 -->|Validates Playbooks| sub7[""Code Space: styles/playbook_loader.py""]
    sub5 -->|Verifies Providers| sub8[""Code Space: tools/base_tool.py:BaseTool""]
    sub8 -->|Subclass Validation| sub9[""Code Space: tools/audio/elevenlabs_tts.py:ElevenLabsTTS""]
    sub8 -->|Subclass Validation| sub10[""Code Space: tools/graphics/google_imagen.py:GoogleImagen""]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Bridging natural-language phase requirements to concrete `BaseTool` and loader code entities.*

Sources: `tests/contracts/test_phase3_contracts.py:1-200`, `tools/base_tool.py:1-100`

---

## 2. Per-Tool Unit & Integration Tests

Individual tools implement rigorous unit tests verifying dependency checking, escaping rules, cost scaling, and fallback handling. 

### BaseTool Contract & Dependencies
Tools inherit from `BaseTool` [tools/base_tool.py:1-24]() and define a `dependencies` array. Tests in `tests/tools/test_base_tool_dependencies.py` verify that missing command-line binaries or environment variables correctly raise `DependencyError` or return `ToolStatus.UNAVAILABLE`, while preserving subprocess exception types [tests/tools/test_base_tool_dependencies.py:15-52]().

### Security and Escaping Suites
Analysis tools like `SceneDetect` incorporate shell and filtergraph escaping logic [tools/analysis/scene_detect.py:167-180](). Unit tests in `tests/tools/test_scene_detect_lavfi_escape.py` ensure that metadata metacharacters (commas, brackets, semicolons) are escaped for FFmpeg `lavfi` graphs, and that single quotes fail closed to prevent filter injection [tests/tools/test_scene_detect_lavfi_escape.py:13-32]().

### Budget Governance & Cost Tracker Tests
Cost tracking and governance rules (warn mode, cap mode, single-action approvals, and tool pre-approvals) are tested under `tests/tools/test_cost_tracker_governance.py` [tests/tools/test_cost_tracker_governance.py:1-89](). The `CostTracker` class [tools/cost_tracker.py:40-63]() manages the budget lifecycle:

```mermaid
graph TD
    sub1[""Natural Language Space: Budget Reservation & Warn/Cap Policy""] --> sub2[""Code Space: tools/cost_tracker.py:CostTracker.estimate()""]
    sub2 --> sub3[""Code Space: tools/cost_tracker.py:CostTracker.reserve()""]
    sub3 -->|Exceeds usable budget| sub4[""Code Space: tools/cost_tracker.py:BudgetExceededError""]
    sub3 -->|Exceeds single-action limit| sub5[""Code Space: tools/cost_tracker.py:ApprovalRequiredError""]
    sub3 -->|Normal flow| sub6[""Code Space: tools/cost_tracker.py:CostTracker.reconcile()""]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Data flow for budget governance state transitions.*

Sources: `tools/base_tool.py:1-120`, `tools/analysis/scene_detect.py:167-180`, `tools/cost_tracker.py:40-185`, `tests/tools/test_base_tool_dependencies.py:1-53`, `tests/tools/test_scene_detect_lavfi_escape.py:1-33`, `tests/tools/test_cost_tracker_governance.py:1-90`

---

## 3. Network Guard & Conftest Fixtures

To prevent unit tests from making unmocked external network requests to paid provider APIs (such as Fal.ai, Google GenAI, or ElevenLabs), OpenMontage employs pytest conftest fixtures and a network guard module.

- **Conftest Fixtures (`tests/conftest.py`)**: Automatically inject mocked credentials, temporary project directories, and event-log emitters into test execution scopes.
- **Network Guard (`tests/test_network_guard.py`)**: Intercepts socket connections and HTTP client dispatches during test runs, asserting that tests lacking explicit network markers fail immediately.

Sources: `tests/conftest.py:1-50`, `tests/test_network_guard.py:1-60`

---

## 4. Evaluation Golden Scenarios & Replay Harness

The test suites incorporate golden evaluation scenarios and replay harnesses that simulate end-to-end production runs without hitting live rendering services or generative APIs.

- **Mock Client Responses**: Tests like `tests/tools/test_google_imagen_gemini_backend.py` mock `genai.Client` responses [tests/tools/test_google_imagen_gemini_backend.py:44-67]() to test Gemini-based image generation routing, aspect-ratio configuration [tests/tools/test_google_imagen_gemini_backend.py:69-90](), and text-only error handling [tests/tools/test_google_imagen_gemini_backend.py:126-156]().
- **Replay & Parallel Simulation**: Backlot simulation scripts and parallel generation tests (`tests/backlot/test_parallel_generation.py`) replay event logs (`events.jsonl`) to verify real-time UI state derivation and thread-local depth tracking in `_instrument_execute` [tools/base_tool.py:150-188]().

Sources: `tests/tools/test_google_imagen_gemini_backend.py:1-157`, `tools/base_tool.py:148-212`, `tests/backlot/test_parallel_generation.py:1-50`

---

# Page: CI, Scripts & Review Process

# CI, Scripts & Review Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/provider-model-refresh/SKILL.md](.agents/skills/provider-model-refresh/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [Makefile](Makefile)
- [docs/PR_REVIEW_GUIDE.md](docs/PR_REVIEW_GUIDE.md)
- [remotion-composer/public/demo-props/code-to-screen.json](remotion-composer/public/demo-props/code-to-screen.json)
- [remotion-composer/public/demo-props/focusflow-pitch.json](remotion-composer/public/demo-props/focusflow-pitch.json)
- [remotion-composer/public/demo-props/world-in-numbers.json](remotion-composer/public/demo-props/world-in-numbers.json)
- [render-demo.sh](render-demo.sh)
- [render_demo.py](render_demo.py)
- [requirements-dev.txt](requirements-dev.txt)
- [scripts/refresh_kling_o3_fal_contracts.py](scripts/refresh_kling_o3_fal_contracts.py)
- [tests/contracts/test_kling_o3_fal_image.py](tests/contracts/test_kling_o3_fal_image.py)
- [tests/contracts/test_kling_o3_fal_video.py](tests/contracts/test_kling_o3_fal_video.py)
- [tests/tools/test_fal_resume_output_format.py](tests/tools/test_fal_resume_output_format.py)
- [tests/tools/test_makefile_run_python_quoting.py](tests/tools/test_makefile_run_python_quoting.py)
- [tools/fal_media.py](tools/fal_media.py)
- [tools/graphics/kling_o3_fal_image.py](tools/graphics/kling_o3_fal_image.py)
- [tools/provider_contracts/fal_models.json](tools/provider_contracts/fal_models.json)
- [tools/video/kling_o3_fal_video.py](tools/video/kling_o3_fal_video.py)

</details>



## Purpose & Scope

This page documents the continuous integration workflows, build and development automation (`Makefile`), code review frameworks (`docs/PR_REVIEW_GUIDE.md`), provider contract synchronization scripts, and demo rendering harnesses [Makefile:1-126](), [docs/PR_REVIEW_GUIDE.md:1-174](), [render_demo.py:1-146](). These components ensure that agent-orchestrated video pipelines, tool contracts, and schema-backed API integrations maintain structural integrity across releases.

---

## 1. GitHub Workflow, Issue & PR Templates

OpenMontage maintains strict hygiene for community contributions and automated validation using standard GitHub metadata structures and templates under `.github/`.

- **Issue Templates**: Structured YAML forms for bug reports (`.github/ISSUE_TEMPLATE/bug_report.yml`) and feature requests (`.github/ISSUE_TEMPLATE/feature_request.yml`) enforce environment details, provider versions, and reproduction steps.
- **PR Template**: `.github/PULL_REQUEST_TEMPLATE.md` mandates checklist verification for contract updates, schema validation, test coverage, and documentation parity.
- **Workflow Automation**: CI jobs check python syntax, run unit/contract test suites (`pytest tests/ -v`), and validate provider schema contracts against upstream OpenAPI definitions.

```mermaid
graph TD
    A["GitHub Issue/PR Submission"] --> B["YAML Issue Form Validation"]
    B --> C["Pull Request Template Checklist"]
    C --> D["GitHub Actions CI Workflow"]
    D --> E["make test (pytest tests/)"]
    D --> F["make test-contracts (pytest tests/contracts/)"]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```

*Sources: [Makefile:100-105](), [.github/ISSUE_TEMPLATE/bug_report.yml](), [.github/PULL_REQUEST_TEMPLATE.md]()*

---

## 2. Pull Request Review Guide (`PR_REVIEW_GUIDE.md`)

The pull request review framework [docs/PR_REVIEW_GUIDE.md:1-174]() establishes core evaluation criteria for maintainers and AI assistants. It treats code contributions not merely as isolated edits, but as changes to an agent-orchestrated runtime where provider contracts, tools, and persistence layers interact.

### Core Review Dimensions

- **Project Direction**: Verifies that contributions solve concrete video production problems without speculative features or redundant execution paths [docs/PR_REVIEW_GUIDE.md:45-54]().
- **Scope Hygiene**: Restricts noise by checking that lockfiles, generated assets, and unrelated modules remain untouched [docs/PR_REVIEW_GUIDE.md:55-67]().
- **Regression Risk**: Protects default provider selection, fallback behaviors, pipeline stage transitions, and output file paths [docs/PR_REVIEW_GUIDE.md:68-77]().
- **Security & Supply Chain**: Audits network calls, subprocess execution, dynamic imports, secret handling, and dependency range changes [docs/PR_REVIEW_GUIDE.md:78-108]().
- **Performance**: Prevents redundant model loads, unoptimized video compositions, or excessive memory/VRAM consumption [docs/PR_REVIEW_GUIDE.md:109-120]().

### Architectural Invariants

- **Agent-First Architecture**: OpenMontage control planes remain in markdown skills and YAML manifests [docs/PR_REVIEW_GUIDE.md:123-138](). Python code must provide tools and persistence rather than hidden orchestration logic.
- **Tool Contract Compliance**: New or modified tools must inherit from `BaseTool` ([tools/base_tool.py]()) and supply complete metadata schemas (`name`, `version`, `tier`, `capability`, `provider`, `dependencies`, `input_schema`, `output_schema`) [docs/PR_REVIEW_GUIDE.md:139-164]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent-First Control Plane"] --> B["Pipeline YAML Manifests"]
        B --> C["Markdown Skill Instructions"]
    end
    
    subgraph "Code Entity Space"
        C --> D["tools/base_tool.py : BaseTool"]
        D --> E["tools/tool_registry.py : ToolRegistry"]
        E --> F["tools/video/video_selector.py : VideoSelector"]
        F --> G["tools/fal_media.py : FalMedia"]
    end
    
    style A fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```

*Sources: [docs/PR_REVIEW_GUIDE.md:1-174](), [tools/base_tool.py](), [tools/tool_registry.py](), [tools/video/video_selector.py](), [tools/fal_media.py:35-124]()*

---

## 3. Makefile Development Targets & Environment Management

The project root `Makefile` [Makefile:1-126]() automates virtual environment setup, package installations, contract checks, test execution, and demo rendering.

### Key Makefile Targets

| Target | Description | Code Reference |
| :--- | :--- | :--- |
| `ensure-venv` | Validates or creates a virtual environment using `uv` or Python `venv`. | [Makefile:16-48]() |
| `setup` | Full bootstrap: installs requirements, Remotion composer, Piper TTS, and warms HyperFrames cache. | [Makefile:62-85]() |
| `test` | Executes the complete test suite via pytest. | [Makefile:100-101]() |
| `test-contracts` | Runs isolated provider contract validation tests. | [Makefile:103-104]() |
| `preflight` | Discovers available tools and dumps the provider menu JSON. | [Makefile:108-109]() |
| `hyperframes-doctor` | Probing HyperFrames runtime dependencies (`node`, `ffmpeg`, `npx`). | [Makefile:111-113]() |
| `demo` | Renders zero-key Remotion showcase videos. | [Makefile:121-125]() |

### Robust Path Handling in `RUN_PYTHON`

To support checkout paths containing spaces (such as Windows `Program Files` directories or external volumes), `RUN_PYTHON` is explicitly quoted at every command position [Makefile:7-7](), [tests/tools/test_makefile_run_python_quoting.py:1-46](). Unquoted shell expansions would otherwise cause `sh` word-splitting and false-positive environment initialization failures [tests/tools/test_makefile_run_python_quoting.py:1-14]().

```mermaid
graph TD
    A["make setup / make test"] --> B["Makefile : ensure-venv"]
    B --> C["Makefile : RUN_PYTHON"]
    C --> D["tests/tools/test_makefile_run_python_quoting.py"]
    C --> E["Makefile : PIP install requirements.txt"]
    C --> F["Makefile : pytest tests/"]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
```

*Sources: [Makefile:1-126](), [tests/tools/test_makefile_run_python_quoting.py:1-77]()*

---

## 4. Provider Contract Refresh & End-to-End Scripts

OpenMontage tools that interact with external model APIs (such as `fal.ai`) rely on schema contracts stored under `tools/provider_contracts/` [tools/provider_contracts/fal_models.json:1-135](), [tools/fal_media.py:28-32]().

### Contract Synchronization & Schema Validation

- **Contract JSONs**: Files like `tools/provider_contracts/fal_models.json` record endpoint schemas, parameter rules, and verification dates (`verified_on`) [tools/provider_contracts/fal_models.json:1-135]().
- **Refresh Scripts**: Dedicated scripts (e.g., `scripts/refresh_kling_o3_fal_contracts.py`) query upstream OpenAPI definitions to update local JSON snapshots.
- **Base Integration**: `FalMedia` (`tools/fal_media.py`) dynamically reads these contracts during tool initialization to construct strict JSON input schemas and validate parameters prior to queue submission [tools/fal_media.py:35-102]().

### Demo Rendering Harness (`render_demo.py`)

The `render_demo.py` script [render_demo.py:1-146]() orchestrates zero-key Remotion demo video rendering [render_demo.py:1-4](). It verifies Node.js and npm environments, installs Remotion dependencies under `remotion-composer/`, validates JSON props (`remotion-composer/public/demo-props/*.json`), and invokes the Remotion CLI render pipeline [render_demo.py:51-104]().

```mermaid
graph TD
    A["render_demo.py : main()"] --> B["render_demo.py : discover_demos()"]
    B --> C["remotion-composer/public/demo-props/*.json"]
    A --> D["render_demo.py : ensure_demo_environment()"]
    D --> E["remotion-composer/ (npm install)"]
    A --> F["render_demo.py : render_demo()"]
    F --> G["remotion render (npx remotion render src/index.tsx Explainer)"]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```

*Sources: [render_demo.py:1-146](), [tools/fal_media.py:35-124](), [tools/provider_contracts/fal_models.json:1-135]()`

---

## 5. Testing Infrastructure & Regression Harnesses

The test suite located under `tests/` verifies contract alignment, command-line safety, and job persistence [tests/contracts/test_kling_o3_fal_video.py:1-35](), [tests/tools/test_fal_resume_output_format.py:1-43](), [tests/tools/test_makefile_run_python_quoting.py:1-46]().

- **Contract Tests**: `tests/contracts/` ensures that tools such as `KlingO3FalVideo` (`tools/video/kling_o3_fal_video.py`) correctly map model routes, preserve reference parameters, and integrate with `ToolRegistry` and `VideoSelector` [tests/contracts/test_kling_o3_fal_video.py:22-48]().
- **Queue and Resume Regressions**: Tests such as `tests/tools/test_fal_resume_output_format.py` validate that checkpoint-only resumes preserve media formats (`jpeg`, `webp`, `png`), output paths, and client configurations without redundant paid API submissions [tests/tools/test_fal_resume_output_format.py:45-64]().

```mermaid
graph TD
    A["pytest tests/"] --> B["tests/contracts/test_kling_o3_fal_video.py"]
    A --> C["tests/tools/test_fal_resume_output_format.py"]
    A --> D["tests/tools/test_makefile_run_python_quoting.py"]
    
    B --> E["tools/video/kling_o3_fal_video.py : KlingO3FalVideo"]
    C --> F["tools/fal_media.py : FalMedia"]
    D --> G["Makefile : ensure-venv"]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
```

*Sources: [tests/contracts/test_kling_o3_fal_video.py:1-48](), [tests/tools/test_fal_resume_output_format.py:1-64](), [tests/tools/test_makefile_run_python_quoting.py:1-46](), [tools/video/kling_o3_fal_video.py:10-31]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/launch.json](.claude/launch.json)
- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [AGENT_GUIDE.md](AGENT_GUIDE.md)
- [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)
- [README.md](README.md)
- [assets/showcase.jpg](assets/showcase.jpg)
- [backlot/README.md](backlot/README.md)
- [backlot/server.py](backlot/server.py)
- [backlot/state.py](backlot/state.py)
- [backlot/ui/board.css](backlot/ui/board.css)
- [backlot/ui/board.html](backlot/ui/board.html)
- [backlot/ui/board.js](backlot/ui/board.js)
- [backlot/ui/index.html](backlot/ui/index.html)
- [backlot/ui/lib.js](backlot/ui/lib.js)
- [backlot/ui/library.js](backlot/ui/library.js)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [lib/delivery_promise.py](lib/delivery_promise.py)
- [lib/playbook_generator.py](lib/playbook_generator.py)
- [lib/shot_prompt_builder.py](lib/shot_prompt_builder.py)
- [lib/slideshow_risk.py](lib/slideshow_risk.py)
- [lib/source_media_review.py](lib/source_media_review.py)
- [lib/variation_checker.py](lib/variation_checker.py)
- [remotion-composer/src/Explainer.tsx](remotion-composer/src/Explainer.tsx)
- [remotion-composer/src/Root.tsx](remotion-composer/src/Root.tsx)
- [skills/INDEX.md](skills/INDEX.md)
- [skills/creative/commercial-product-video.md](skills/creative/commercial-product-video.md)
- [tests/backlot/test_state.py](tests/backlot/test_state.py)
- [tests/backlot/test_ui_bug_bash.py](tests/backlot/test_ui_bug_bash.py)
- [tests/lib/test_slideshow_risk_cinematic_movement.py](tests/lib/test_slideshow_risk_cinematic_movement.py)
- [tests/lib/test_source_media_review_real_media.py](tests/lib/test_source_media_review_real_media.py)
- [tests/lib/test_variation_checker_runs.py](tests/lib/test_variation_checker_runs.py)
- [tests/tools/test_caption_props_passthrough.py](tests/tools/test_caption_props_passthrough.py)
- [tests/tools/test_delivery_promise.py](tests/tools/test_delivery_promise.py)
- [tests/tools/test_documentary_governance.py](tests/tools/test_documentary_governance.py)
- [tests/tools/test_image_selector_hooks.py](tests/tools/test_image_selector_hooks.py)
- [tests/tools/test_remotion_diagnostics.py](tests/tools/test_remotion_diagnostics.py)
- [tests/tools/test_seedream_image.py](tests/tools/test_seedream_image.py)
- [tests/tools/test_video_compose_chart_palette.py](tests/tools/test_video_compose_chart_palette.py)
- [tests/tools/test_video_compose_profile_aspect.py](tests/tools/test_video_compose_profile_aspect.py)
- [tests/tools/test_video_selector_routing.py](tests/tools/test_video_selector_routing.py)
- [tools/graphics/image_selector.py](tools/graphics/image_selector.py)
- [tools/graphics/seedream_image.py](tools/graphics/seedream_image.py)
- [tools/video/video_compose.py](tools/video/video_compose.py)
- [tools/video/video_selector.py](tools/video/video_selector.py)

</details>



## Purpose and Scope

This document serves as the canonical technical reference for OpenMontage-specific domain terminology, architectural concepts, data structures, and operational primitives. Each term is formally defined and mapped directly to the underlying Python classes, functions, files, and state schemas within the codebase.

---

## 1. Production State & Monitoring

### Backlot
The read-only local monitoring dashboard and web UI server package that inspects active project runs in real time. Implemented as a FastAPI application that serves derived project states, logs, and media assets via Server-Sent Events (SSE).
- Sources: `backlot/server.py` [backlot/server.py:1-50](), `backlot/state.py` [backlot/state.py:1-40]()

### BoardState
The unified, derived data object constructed by parsing local checkpoint files, asset manifests, and event streams. It abstracts the raw filesystem state into a structured JSON representation consumed by the Backlot web interface.
- Sources: `backlot/state.py` [backlot/state.py:1-50]()

### Stage Rail
The linear or branching progression of pipeline stages (e.g., research, proposal, idea, script, asset, edit, compose, publish) tracked for a given production run. Derived dynamically from pipeline YAML manifests or fallback defaults.
- Sources: `backlot/state.py` [backlot/state.py:26-95]()

### Gate / Gate-Skipped
An explicit workflow barrier requiring human review and approval before execution can proceed past a designated stage. A stage is `gated` when `human_approval_default` is set to true in the pipeline manifest. If bypassed or automatically cleared under specific governance policies, it is marked as `gate-skipped`.
- Sources: `backlot/state.py` [backlot/state.py:145-176](), `lib/pipeline_loader.py` []()

### Checkpoint
A stage-specific JSON persistence record (`checkpoint_<stage>.json`) containing the status, timestamp, review packet, cost snapshot, and artifact references for a completed or in-progress pipeline stage. Managed through checkpoint utilities.
- Sources: `backlot/state.py` [backlot/state.py:118-127](), `lib/checkpoint.py` []()

```mermaid
graph TD
    ProjectDir["Project Directory"] -->|Reads JSON| Checkpoints["checkpoint_*.json"]
    ProjectDir -->|Scans Files| Artifacts["Artifact Manifests"]
    Checkpoints -->|Parsed by| StatePy["backlot/state.py"]
    Artifacts -->|Parsed by| StatePy
    StatePy -->|Derives| BoardState["BoardState JSON"]
    BoardState -->|Served via SSE| BacklotUI["backlot/ui/board.js"]

    subsources
    Sources: backlot/state.py:118-127, backlot/server.py:1-50
```
Sources: `backlot/state.py` [backlot/state.py:118-127](), `backlot/server.py` [backlot/server.py:1-50]()

---

## 2. Composition & Rendering Runtimes

### Atelier vs. Templated
The dual authoring modes for video composition. **Templated** mode assembles pre-built scene components from a shared registry (e.g., standard charts, text cards, and stock clips). **Atelier** mode uses a hand-authored, project-local composition entrypoint that bypasses standard cut schemas and component libraries for bespoke artistic control.
- Sources: `tools/video/video_compose.py` [tools/video/video_compose.py:18-29]()

### Render Runtime
The technical execution engine chosen at the proposal stage (`edit_decisions.render_runtime`) that dictates how edit decisions and assets are compiled into pixels. Supported runtimes include `remotion`, `hyperframes`, and `ffmpeg`.
- Sources: `tools/video/video_compose.py` [tools/video/video_compose.py:7-17]()

### Renderer Family
The taxonomic classification of rendering approaches and target visual schemas (e.g., bespoke atelier runs vs. standardized component renderers).
- Sources: `tools/video/video_compose.py` [tools/video/video_compose.py:18-29]()

### HyperFrames
An HTML/CSS/GSAP-based composition runtime and tool ecosystem used for kinetic typography, web page capture to video, and music-driven motion graphics.
- Sources: `skills/INDEX.md` [skills/INDEX.md:89-95](), `tools/video/video_compose.py` [tools/video/video_compose.py:12-14]()

### MiniCut
A lightweight command-line interface and unified wrapper enabling single-credential sign-in across select downstream commercial models (`minicut_image`, `minicut_tts`, `minicut_music`), with integrated price quoting and interactive execution gating.
- Sources: `docs/PROVIDERS.md` [docs/PROVIDERS.md:89-90]()

```mermaid
graph TD
    ProposalStage["Proposal Stage Plan"] -->|Sets render_runtime| RuntimeChoice{Choose Runtime}
    RuntimeChoice -->|remotion| RemotionEngine["tools/video/video_compose.py (Remotion)"]
    RuntimeChoice -->|hyperframes| HyperFramesEngine["tools/video/video_compose.py (HyperFrames)"]
    RuntimeChoice -->|ffmpeg| FFmpegEngine["tools/video/video_compose.py (FFmpeg)"]
    
    RemotionEngine --> ModeCheck{Composition Mode}
    ModeCheck -->|templated| StandardRegistry["remotion-composer/src/Root.tsx"]
    ModeCheck -->|atelier| LocalAtelier["remotion-composer/projects/ (Bespoke)"]

    subsources
    Sources: tools/video/video_compose.py:7-29, remotion-composer/src/Root.tsx:1-121
```
Sources: `tools/video/video_compose.py` [tools/video/video_compose.py:7-29](), `remotion-composer/src/Root.tsx` [remotion-composer/src/Root.tsx:1-121]()

---

## 3. Selectors, Routing & Governance

### Selector Pattern
An architectural pattern implemented across capability families (e.g., `VideoSelector`, `ImageSelector`) that automatically discovers registered tool providers and routes execution based on capability match, availability, cost, and user preference.
- Sources: `tools/video/video_selector.py` [tools/video/video_selector.py:1-6](), `tools/graphics/image_selector.py` [tools/graphics/image_selector.py:1-18](), `skills/INDEX.md` [skills/INDEX.md:37-42]()

### Support Envelope
The dynamic set of active, configured, and accessible tool providers exposed by the tool registry at runtime, determining what operations a pipeline can execute.
- Sources: `tools/tool_registry.py` [], `skills/INDEX.md` [skills/INDEX.md:27-32]()

### Preferred-Provider Gap
The numerical threshold (`PREFERRED_PROVIDER_GAP`, default `0.15`) within which an explicit user-preferred provider overrides the system's top-ranked algorithm choice. If the preferred provider's score falls beyond this gap, the preference is overridden by the optimal technical provider.
- Sources: `tools/video/video_selector.py` [tools/video/video_selector.py:44-46,89-101]()

### Playbook
A style configuration manifest (`styles/*.yaml`) defining theme colors, font families, spring physics configurations, transition durations, and contrast rules that govern composition rendering.
- Sources: `remotion-composer/src/Root.tsx` [remotion-composer/src/Root.tsx:24-39]()

### Delivery Promise
A governance validation module ensuring that the final assembled media satisfies runtime duration constraints, content schemas, and structural specifications before project delivery.
- Sources: `lib/delivery_promise.py` []()

### Slideshow Risk
An automated analysis heuristic that evaluates generated or assembled visual sequences to detect static image slideshow patterns disguised as motion video.
- Sources: `lib/slideshow_risk.py` []()

### Provider Contract
The exact published API schema, parameter set, and payload expectations required by a downstream hosting provider (e.g., fal.ai, Volcengine, OpenAI) as implemented within a tool adapter.
- Sources: `docs/PROVIDERS.md` [docs/PROVIDERS.md:10-15]()

```mermaid
graph TD
    UserRequest["Agent Tool Request"] --> Selector["VideoSelector / ImageSelector"]
    Selector --> RegistryQuery["tools/tool_registry.py (Support Envelope)"]
    RegistryQuery --> Scoring["Score Providers (Capability + Cost + Key)"]
    Scoring --> GapCheck{"Preferred Provider Gap <= 0.15?"}
    GapCheck -->|Yes| Preferred["Use User Preferred Provider"]
    GapCheck -->|No| TopRanked["Use Top-Ranked Optimal Provider"]
    TopRanked --> Execution["Execute Provider Adapter Tool"]

    subsources
    Sources: tools/video/video_selector.py:44-101, tools/graphics/image_selector.py:1-18
```
Sources: `tools/video/video_selector.py` [tools/video/video_selector.py:44-101](), `tools/graphics/image_selector.py` [tools/graphics/image_selector.py:1-18]()

---

## 4. Media, Corpus & Prompting

### Clip Cache
A local Least-Recently-Used (LRU) storage directory used to cache downloaded stock footage clips, thumbnails, and generated media assets across runs, preventing redundant remote downloads.
- Sources: `.gitignore` [.gitignore:98-100](), `tools/video/video_compose.py` []()

### Corpus
An assembled collection of raw media files, downloaded stock clips, intermediate candidates, and associated embeddings compiled during documentary or montage pipeline construction.
- Sources: `README.md` [README.md:62-63](), `.gitignore` [.gitignore:31-36]()

### Candidate
An individual generated or retrieved media asset evaluated during selection stages before being approved and integrated into the final asset manifest or cut list.
- Sources: `tools/video/video_selector.py` []()

### Sample-First
An execution policy and governance rule requiring low-cost dry-runs, rapid preview generations, or low-resolution samples before committing budget to high-fidelity batch renders.
- Sources: `docs/PROVIDERS.md` [docs/PROVIDERS.md:20-25]()

### 5-Aspect Breakdown
The canonical prompt specification framework for AI video generation comprising five distinct components: Subject, Motion, Scene, Spatial, and Camera.
- Sources: `skills/creative/video-gen-prompting.md` [skills/creative/video-gen-prompting.md:104-105]()

### Ducking
An audio engineering technique that automatically attenuates (lowers) background music volume levels during speech narration segments to preserve vocal clarity.
- Sources: `tools/audio/` []()

### Loudnorm
The FFmpeg loudness normalization filter (`loudnorm`) applied during final audio mastering to ensure broadcast-compliant integrated loudness standards.
- Sources: `tools/audio/` []()

### Partner Nodes
External commercial or proprietary extension nodes within a ComfyUI local backend that require explicit authentication, partner credentials, and platform service credits.
- Sources: `docs/PROVIDERS.md` [docs/PROVIDERS.md:114-118]()

### Setup Offer
An onboarding and diagnostic pathway that automatically inspects environment variables, missing API keys, and local binaries to present structured setup suggestions.
- Sources: `README.md` [README.md:68-90](), `AGENT_GUIDE.md` [AGENT_GUIDE.md:7-13]()

### Cut Types
The defined edit decision classifications specifying transition behavior, in/out timestamps, and spatial positioning of visual segments within an edit decision list.
- Sources: `tools/video/video_compose.py` [tools/video/video_compose.py:73-95](), `remotion-composer/src/Explainer.tsx` [remotion-composer/src/Explainer.tsx:126-134]()

---
Sources: `README.md` [README.md:62-90](), `docs/PROVIDERS.md` [docs/PROVIDERS.md:10-118](), `tools/video/video_compose.py` [tools/video/video_compose.py:7-95](), `skills/creative/video-gen-prompting.md` [skills/creative/video-gen-prompting.md:104-105]()