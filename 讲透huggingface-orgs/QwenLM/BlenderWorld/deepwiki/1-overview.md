<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/BlenderWorld · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [blenderworld/__init__.py](blenderworld/__init__.py)
- [docs/BlenderWorld__Benchmarking_Visual_Agents_for_3D_Creation_from_Real_World_References.pdf](docs/BlenderWorld__Benchmarking_Visual_Agents_for_3D_Creation_from_Real_World_References.pdf)

</details>



BlenderWorld is an open-source benchmarking framework designed to evaluate visual coding agents on realistic 3D-creation tasks inside Blender. The benchmark comprises **223 tasks** spanning diverse application scenarios (products, architecture, environments, characters, animation, and scientific visualization) governed by **2,651 binary criteria** [README.md:28-30](). 

This wiki page provides a high-level parent overview of the BlenderWorld system architecture, the end-to-end task lifecycle, and core benchmark metrics. For specific installation walkthroughs, see [Getting Started](#1.1). For deep-dive specifications on task categories, weighting, and scoring formulas, see [Benchmark Design and Scoring](#1.2).

---

## End-to-End Lifecycle

The BlenderWorld workflow follows a strict pipeline: downloading the dataset, preparing isolated workspaces for agents, generating 3D assets via coding agents or automated harnesses, packaging submissions, and executing the multi-view evaluation pipeline.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dataset Acquisition"]
        B["Workspace Preparation"]
        C["Model Generation"]
        D["Submission Packaging"]
        E["Automated Evaluation"]
    end

    subgraph "Code Entity Space"
        A --> F["bw download (cli/main.py)"]
        B --> G["bw prepare (cli/main.py)"]
        C --> H["model-output/final.blend"]
        D --> I["bw pack-submission (cli/main.py)"]
        E --> J["bw evaluate (cli/main.py)"]
    end
```
Sources: [README.md:56-104]()

1. **Download & Verify**: Retrieve benchmark definitions and resources using the CLI [README.md:63-67]().
2. **Prepare**: Stage task directories containing prompt text (`query.txt`), parameter definitions (`input.json`), and visual references [README.md:75-81]().
3. **Generate**: Provide the prepared workspace to an agent or generation harness to construct the `final.blend` project file [README.md:81]().
4. **Pack**: Bundle the project files and associated assets into a standard submission archive [README.md:83-88]().
5. **Evaluate**: Run the automated rendering and judging orchestration to produce comprehensive JSON and CSV scorecards [README.md:97-104]().

Sources: [README.md:56-104](), [blenderworld/__init__.py:2]()

---

## Benchmark Structure and Scoring Architecture

Tasks within BlenderWorld accept varying input modalities: text-only prompts, image-and-text references, or video-and-text inputs [README.md:32-38](). Selected tasks include specialized specification attachments [README.md:39]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        TC["Task Categories & Modalities"]
        BC["Binary Rubric Criteria"]
        HQ["Holistic Quality Ratings"]
        FS["Final Fused Score"]
    end

    subgraph "Code Entity Space"
        TC --> TData["dataset.jsonl"]
        BC --> RubricJSON["rubrics.json"]
        HQ --> EvalAgent["evaluators/ scene_summary & VLM"]
        RubricJSON --> RubricFormula["Rubric Score Calc"]
        EvalAgent --> DimFormula["Dimension Score Calc"]
        RubricFormula --> FS
        DimFormula --> FS
    end
```
Sources: [README.md:28-44](), [README.md:112-120]()

The evaluation system combines structural checks via binary criteria with holistic quality assessments [README.md:107-120](). Scoring is split evenly between rubric performance and multi-dimensional quality ratings [README.md:109]().

Sources: [README.md:28-44](), [README.md:105-121]()

---

## Child Pages

For detailed instructions and technical specifications, navigate to the child pages:
- [Getting Started](#1.1) — Installation via `pyproject.toml`, the `python -m blenderworld` entrypoint, dataset downloading commands, and running a first end-to-end lifecycle pass.
- [Benchmark Design and Scoring](#1.2) — Detailed breakdown of task categories, input modalities, binary criteria weighting models, rubric/dimension/final scoring mathematical formulas, and the adaptive 8-view render protocol.

Sources: [README.md:10-14](), [README.md:105-122]()

---

