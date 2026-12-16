<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMontageInc/OpenMontage · page 6 Skills & Agent Knowledge Packs · fetched 2026-11-19 -->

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

