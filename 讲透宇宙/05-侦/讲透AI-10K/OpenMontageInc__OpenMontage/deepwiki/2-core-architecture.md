<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMontageInc/OpenMontage · page 2 Core Architecture · fetched 2026-11-19 -->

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

