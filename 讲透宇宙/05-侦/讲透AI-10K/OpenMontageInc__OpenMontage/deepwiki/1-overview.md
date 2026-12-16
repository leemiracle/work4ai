<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMontageInc/OpenMontage · page 1 Overview · fetched 2026-11-19 -->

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

