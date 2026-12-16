<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/papervizagent · page 5 Resources and Data · fetched 2026-11-24 -->

# Resources and Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agents/retriever_agent.py](agents/retriever_agent.py)

</details>



This page describes the three categories of supporting resources that the PaperVizAgent pipeline depends on at runtime: the **PaperBananaBench dataset**, the **NeurIPS 2025 style guides**, and the **evaluation prompts**. These resources are static inputs consumed by specific agents and utilities; they are not produced by the pipeline itself.

- For runtime agent behavior that *reads* these resources, see the individual agent pages (e.g., [RetrieverAgent](#3.1), [StylistAgent](#3.3), [PolishAgent](#3.7)).
- For the evaluation scripts that use the evaluation prompts, see [Entry Points](#4).

---

## Resource Overview

The three resource categories map to distinct directories in the repository and are consumed by different parts of the pipeline.

| Directory | Resource Type | Consumed By |
|---|---|---|
| `data/PaperBananaBench/` | Benchmark dataset (JSON + images) | `RetrieverAgent`, `PlannerAgent` |
| `style_guides/` | NeurIPS 2025 aesthetic guidelines (Markdown) | `StylistAgent`, `PolishAgent` |
| `prompts/` | LLM evaluation prompt strings (Python modules) | `visualize/show_referenced_eval.py`, `utils/eval_toolkits.py` |

Sources: [README.md:138-187]()

---

## How Resources Connect to the Pipeline

**Diagram: Resource Files and Their Consuming Code Entities**

```mermaid
graph TD
    subgraph "data/PaperBananaBench/"
        ref_diag["diagram/ref.json"]
        ref_plot["plot/ref.json"]
        manual_diag["diagram/agent_selected_12.json"]
        test_diag["diagram/test.json"]
        images_diag["diagram/images/"]
    end

    subgraph "style_guides/"
        sg_diag["neurips2025_diagram_style_guide.md"]
        sg_plot["neurips2025_plot_style_guide.md"]
    end

    subgraph "prompts/"
        ep_diag["diagram_eval_prompts.py"]
        ep_plot["plot_eval_prompts.py"]
    end

    subgraph "agents/"
        RA["RetrieverAgent\nagents/retriever_agent.py"]
        PA["PlannerAgent\nagents/planner_agent.py"]
        SA["StylistAgent\nagents/stylist_agent.py"]
        POA["PolishAgent\nagents/polish_agent.py"]
    end

    subgraph "utils/ and visualize/"
        ET["eval_toolkits.py"]
        SPE["show_referenced_eval.py"]
    end

    subgraph "main.py"
        MAIN["main.py\nCLI entry point"]
    end

    ref_diag -->|"retrieval_setting: auto, random"| RA
    ref_plot -->|"retrieval_setting: auto, random"| RA
    manual_diag -->|"retrieval_setting: manual"| RA
    test_diag -->|"dataset split input"| MAIN
    ref_diag -->|"reference image lookup"| PA
    images_diag -->|"base64 image encoding"| PA
    sg_diag --> SA
    sg_plot --> SA
    sg_diag --> POA
    sg_plot --> POA
    ep_diag --> ET
    ep_plot --> ET
    ET --> SPE
```

Sources: [agents/retriever_agent.py:76-88](), [README.md:138-187]()

---

## Dataset: `data/PaperBananaBench/`

The dataset is organized into two task subdirectories — `diagram/` and `plot/` — each containing a reference pool and, for diagrams, a manually curated selection file.

```
data/
└── PaperBananaBench/
    ├── diagram/
    │   ├── ref.json               # Full reference pool (~200+ entries)
    │   ├── agent_selected_12.json # Curated 12 examples for manual retrieval
    │   ├── test.json              # Test split used by main.py
    │   ├── images/                # Reference diagram images (PNG/JPG)
    │   └── pdfs/                  # Source PDF files
    └── plot/
        └── ref.json               # Full reference pool for plots
```

The `RetrieverAgent` checks for the existence of `ref.json` before attempting `auto` or `random` retrieval and falls back to `retrieval_setting='none'` if the file is absent [agents/retriever_agent.py:78-88](). This means the pipeline can operate without the dataset by skipping retrieval-based few-shot learning.

For detailed schema documentation and how agents read from these files at runtime, see [PaperBananaBench Dataset](#5.1).

Sources: [README.md:43-45](), [agents/retriever_agent.py:76-113]()

---

## Style Guides: `style_guides/`

Two Markdown-format style guides encode NeurIPS 2025 aesthetic rules for academic figures:

| File | Task | Consumed By |
|---|---|---|
| `style_guides/neurips2025_diagram_style_guide.md` | `diagram` | `StylistAgent`, `PolishAgent` |
| `style_guides/neurips2025_plot_style_guide.md` | `plot` | `StylistAgent`, `PolishAgent` |

Both files are read from disk at agent call time (not at `__init__`). The `StylistAgent` appends the full guide content into its user prompt before calling the Gemini LLM. The `PolishAgent` uses the guide in a two-step process: first to generate improvement suggestions, then to apply them.

The guides were produced by `style_guides/generate_category_style_guide.py`, a script that synthesizes aesthetic rules from a corpus of conference paper images.

For the specific rules these guides encode and how `generate_category_style_guide.py` works, see [Style Guides](#5.2).

Sources: [README.md:160-166]()

---

## Evaluation Prompts: `prompts/`

The `prompts/` directory contains Python modules that define LLM prompt strings used during evaluation — not during generation.

| File | Task | Contents |
|---|---|---|
| `prompts/diagram_eval_prompts.py` | `diagram` | Prompt templates for Faithfulness, Conciseness, Readability, Aesthetics criteria |
| `prompts/plot_eval_prompts.py` | `plot` | Prompt templates for the same four criteria, adapted for data plots |

These prompts are imported by `utils/eval_toolkits.py` and invoked by the `visualize/show_referenced_eval.py` script to compare model-generated outputs against human-drawn ground truth. They are not used by any agent during the generation pipeline.

**Diagram: Evaluation Prompt Flow**

```mermaid
flowchart LR
    subgraph "prompts/"
        DEP["diagram_eval_prompts.py"]
        PEP["plot_eval_prompts.py"]
    end

    subgraph "utils/"
        ET["eval_toolkits.py"]
    end

    subgraph "visualize/"
        SRE["show_referenced_eval.py"]
    end

    subgraph "External"
        GEMINI["Google Gemini API\n(text generation)"]
    end

    DEP -->|"imported prompt strings"| ET
    PEP -->|"imported prompt strings"| ET
    ET -->|"calls LLM with eval prompt"| GEMINI
    ET --> SRE
    SRE -->|"displays winner / reasoning"| USER["Streamlit UI"]
```

For the four evaluation criteria, veto rules, JSON output schema, and example prompt structures, see [Evaluation Prompts](#5.3).

Sources: [README.md:159-163]()

---

## Runtime Availability Requirements

The table below summarizes which resources are strictly required for each pipeline mode and what happens when they are absent.

| Resource | Required For | Fallback Behavior |
|---|---|---|
| `data/PaperBananaBench/{task}/ref.json` | `retrieval_setting: auto`, `random` | Agent prints a warning and falls back to `retrieval_setting='none'` [agents/retriever_agent.py:80-82]() |
| `data/PaperBananaBench/diagram/agent_selected_12.json` | `retrieval_setting: manual` | Agent prints a warning and falls back to `retrieval_setting='none'` [agents/retriever_agent.py:84-88]() |
| `style_guides/neurips2025_{task}_style_guide.md` | `StylistAgent`, `PolishAgent` | File read will raise `FileNotFoundError` (no fallback) |
| `prompts/diagram_eval_prompts.py`, `prompts/plot_eval_prompts.py` | `show_referenced_eval.py`, `eval_toolkits.py` | Import error at evaluation time (not during generation) |

The generation pipeline (Planner → Stylist → Visualizer → Critic) can run without the dataset if `retrieval_setting` is `none`. The style guide files are always required when `StylistAgent` or `PolishAgent` are active.

Sources: [agents/retriever_agent.py:76-113]()

---

