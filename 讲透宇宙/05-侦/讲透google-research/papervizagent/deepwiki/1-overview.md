<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/papervizagent · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/method_diagram.png](assets/method_diagram.png)
- [assets/teaser_figure.jpg](assets/teaser_figure.jpg)
- [configs/model_config.template.yaml](configs/model_config.template.yaml)

</details>



This page introduces PaperVizAgent (formerly PaperBanana): what it is, the problem it solves, and how its components relate to each other at a high level. For detailed setup instructions, see [Getting Started](#1.1). For full configuration reference, see [Configuration](#1.2). For architecture internals, see [Architecture](#2).

---

## What PaperVizAgent Does

PaperVizAgent is a **reference-driven multi-agent framework** for automated generation of academic illustrations. Given raw scientific content (a methodology section, raw data, and a figure caption), it produces publication-quality diagrams and data plots by orchestrating a pipeline of specialized AI agents.

It addresses two distinct generation tasks:

| Task | Input | Output |
|---|---|---|
| `diagram` | Methodology section text + figure caption | Conceptual architecture / system diagram image |
| `plot` | Raw tabular data + visual intent description | Data plot image (via executable `matplotlib` code) |

The system is introduced in the paper *PaperBanana: Automating Academic Illustration for AI Scientists* ([arXiv:2601.23265](README.md:5-5)).

---

## The Multi-Agent Pipeline

PaperVizAgent decomposes illustration generation into five specialized roles. Each role maps to a concrete agent class in the `agents/` directory.

**Figure: Agent roles and their corresponding source files**

```mermaid
graph LR
    subgraph "agents/"
        RET["RetrieverAgent\nagents/retriever_agent.py"]
        PLAN["PlannerAgent\nagents/planner_agent.py"]
        STYL["StylistAgent\nagents/stylist_agent.py"]
        VIS["VisualizerAgent\nagents/visualizer_agent.py"]
        CRIT["CriticAgent\nagents/critic_agent.py"]
    end

    RET -->|"retrieved_examples"| PLAN
    PLAN -->|"target_{task}_desc0"| STYL
    STYL -->|"target_{task}_stylist_desc0"| VIS
    VIS <-->|"iterative rounds"| CRIT
```

Sources: [README.md:23-29](), [agents/retriever_agent.py](), [agents/planner_agent.py](), [agents/stylist_agent.py](), [agents/visualizer_agent.py](), [agents/critic_agent.py]()

| Agent | Class | Role |
|---|---|---|
| Retriever | `RetrieverAgent` | Finds the most relevant reference diagrams from `data/PaperBananaBench/` to guide downstream agents |
| Planner | `PlannerAgent` | Translates content + intent into a structured textual description using in-context learning from references |
| Stylist | `StylistAgent` | Refines the description to conform to academic aesthetic standards from a style guide |
| Visualizer | `VisualizerAgent` | Converts the description into an image (via direct image model call for diagrams, or `matplotlib` code execution for plots) |
| Critic | `CriticAgent` | Inspects the generated image and produces revision suggestions; loops with Visualizer for iterative refinement |

Two additional agents support specialized workflows:

| Agent | Class | Role |
|---|---|---|
| Vanilla | `VanillaAgent` | Baseline: single-step generation without planning or refinement |
| Polish | `PolishAgent` | Applies style-guide-driven improvements to an existing (e.g., ground-truth) image |

---

## System Components at a Glance

The following diagram maps top-level system concepts to their concrete code locations.

**Figure: Top-level code structure**

```mermaid
graph TD
    subgraph "Entry Points"
        MAIN["main.py\nCLI batch runner"]
        DEMO["demo.py\nStreamlit interactive UI"]
    end

    subgraph "utils/"
        EXPCFG["ExpConfig\nutils/config.py"]
        PROC["PaperVizProcessor\nutils/paperviz_processor.py"]
        GENUTIL["generation_utils.py\ncall_gemini_with_retry_async\ncall_openai_image_generation_with_retry_async"]
    end

    subgraph "configs/"
        YAML["model_config.yaml\n(from model_config.template.yaml)"]
    end

    subgraph "agents/"
        AGENTS["VanillaAgent, RetrieverAgent\nPlannerAgent, StylistAgent\nVisualizerAgent, CriticAgent\nPolishAgent"]
    end

    subgraph "External APIs"
        GEMINI["Google Gemini API"]
        OPENAI["OpenAI GPT-Image API"]
    end

    subgraph "Data and Resources"
        DATA["data/PaperBananaBench/"]
        GUIDES["style_guides/"]
        PROMPTS["prompts/"]
    end

    YAML --> EXPCFG
    MAIN --> EXPCFG
    DEMO --> EXPCFG
    EXPCFG --> PROC
    PROC --> AGENTS
    AGENTS --> GENUTIL
    GENUTIL --> GEMINI & OPENAI
    AGENTS --> DATA & GUIDES & PROMPTS
```

Sources: [README.md:137-187](), [utils/config.py](), [utils/paperviz_processor.py](), [utils/generation_utils.py](), [main.py](), [demo.py]()

---

## Experiment Modes

The pipeline is not monolithic. The `exp_mode` parameter selects which agents are active for a given run. This allows ablation studies and production vs. development configurations.

| `exp_mode` | Active Agents | Description |
|---|---|---|
| `vanilla` | `VanillaAgent` | Direct single-step generation |
| `dev_planner` | Planner → Visualizer | Planning only, no style refinement |
| `dev_planner_stylist` | Planner → Stylist → Visualizer | Adds style alignment |
| `dev_planner_critic` | Planner → Visualizer ↔ Critic | Adds iterative critic loop |
| `dev_full` | Retriever → Planner → Stylist → Visualizer ↔ Critic | Full pipeline with retrieval |
| `demo_planner_critic` | Planner → Visualizer ↔ Critic | Like `dev_planner_critic`, without evaluation |
| `demo_full` | Retriever → Planner → Stylist → Visualizer ↔ Critic | Like `dev_full`, without evaluation |

Sources: [README.md:117-124]()

---

## Task Type Differences

The `task_name` field (`diagram` or `plot`) controls branching throughout the entire pipeline — affecting system prompts, input context labels, and the image generation strategy used by `VisualizerAgent`.

**Figure: Plot vs. Diagram generation paths**

```mermaid
flowchart LR
    TN["task_name"]

    TN -->|"diagram"| D["Direct image generation\nvia Gemini or GPT-Image API\nVisualizerAgent calls\ncall_gemini_with_retry_async\nor call_openai_image_generation_with_retry_async"]

    TN -->|"plot"| P["Python code generation\nVisualizerAgent generates matplotlib code\nexecuted in ProcessPoolExecutor\nreturns JPEG base64"]
```

Sources: [agents/visualizer_agent.py](), [utils/generation_utils.py]()

---

## Entry Points

There are two ways to run PaperVizAgent:

| Entry Point | File | Interface |
|---|---|---|
| CLI | `main.py` | Command-line arguments; batch processing over a dataset split |
| Interactive Demo | `demo.py` | Streamlit web UI; parallel candidate generation and image refinement |

Both entry points construct an `ExpConfig` (from `utils/config.py`) and delegate to `PaperVizProcessor` (from `utils/paperviz_processor.py`). For detailed CLI usage, see [CLI (main.py)](#4.1). For the Streamlit demo, see [Interactive Demo (demo.py)](#4.2).

---

## Key Concepts Summary

| Concept | Code Location | Purpose |
|---|---|---|
| `ExpConfig` | `utils/config.py` | Holds all runtime configuration (model names, API keys, task, mode) |
| `PaperVizProcessor` | `utils/paperviz_processor.py` | Orchestrates agent instantiation and pipeline execution |
| `data` dict | Shared across all agents | Single mutable dictionary passed through the pipeline; agents read and write named keys |
| `model_config.yaml` | `configs/model_config.template.yaml` | Externalizes API keys and model names; copied to `configs/model_config.yaml` by the user |
| `PaperBananaBench` | `data/PaperBananaBench/` | Benchmark dataset; provides reference examples for the Retriever and Planner |
| Style guides | `style_guides/` | Consumed by `StylistAgent` and `PolishAgent` to enforce NeurIPS aesthetic standards |
| Eval prompts | `prompts/diagram_eval_prompts.py`, `prompts/plot_eval_prompts.py` | Used by visualization scripts to score generated outputs |

Sources: [README.md:189-208](), [configs/model_config.template.yaml]()

---

## Where to Go Next

| Topic | Page |
|---|---|
| Install dependencies, configure API keys, run first generation | [Getting Started](#1.1) |
| `model_config.yaml` field reference | [Configuration](#1.2) |
| `PaperVizProcessor`, `ExpConfig`, and the shared data dict | [Architecture](#2) |
| All experiment modes in detail | [Agent Pipeline and Experiment Modes](#2.1) |
| Plot vs. Diagram differences in depth | [Plot vs. Diagram Task Types](#2.2) |
| Individual agent documentation | [Agents](#3) |
| CLI argument reference | [CLI (main.py)](#4.1) |
| Streamlit demo walkthrough | [Interactive Demo (demo.py)](#4.2) |
| `PaperBananaBench` dataset schema | [PaperBananaBench Dataset](#5.1) |

---

