# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [scripts/run_demo.sh](scripts/run_demo.sh)
- [scripts/run_main.sh](scripts/run_main.sh)

</details>



This page covers everything needed to go from a fresh clone to a running PaperVizAgent instance: environment setup, dependency installation, configuration, and launching either the CLI or the Streamlit demo. It does not cover the internals of the agent pipeline or configuration field semantics in depth — for those, see [Architecture](#2) and [Configuration](#1.2) respectively.

---

## Prerequisites

| Requirement | Notes |
|---|---|
| Python 3.12 | Installed via `uv` (see below) |
| `uv` package manager | [Installation guide](https://docs.astral.sh/uv/getting-started/installation/) |
| At minimum one API key | Google API key is the most commonly used path |
| Git | For cloning the repository |

---

## 1. Clone the Repository

```bash
git clone <your-repo-url>
cd PaperVizAgent
```

Sources: [README.md:34-37]()

---

## 2. Create and Activate the Virtual Environment

```bash
uv venv                             # creates .venv/ in the project root
source .venv/bin/activate           # Linux / macOS
# .venv\Scripts\activate            # Windows
```

The `.venv/` directory is listed in `.gitignore` and will not be committed.

Sources: [README.md:50-54](), [.gitignore:6]()

---

## 3. Install Python 3.12 and Dependencies

```bash
uv python install 3.12
uv pip install -r requirements.txt
```

The full dependency set is declared in [requirements.txt:1-13](). Key packages include:

| Package | Role |
|---|---|
| `google-genai` | Gemini text and image generation |
| `openai` | GPT-Image generation backend |
| `anthropic` | Anthropic Claude backend |
| `streamlit` | Interactive demo UI |
| `matplotlib` | Plot code execution in VisualizerAgent |
| `json_repair` | Robust JSON parsing in RetrieverAgent |
| `python-dotenv` | `.env` file support in demo.py |
| `pyyaml` | Parsing `configs/model_config.yaml` |
| `google-auth` | Application Default Credentials for Vertex AI |

Sources: [requirements.txt:1-13](), [README.md:56-64]()

---

## 4. Configure API Keys

PaperVizAgent supports two complementary methods for providing credentials. Both can be used simultaneously; the YAML file is loaded first and environment variables can supplement or override.

### Method A — Environment Variables (quickest)

```bash
export GOOGLE_API_KEY="your_google_api_key"
export OPENAI_API_KEY="your_openai_api_key"
export ANTHROPIC_API_KEY="your_anthropic_api_key"
```

### Method B — YAML Configuration File (recommended for persistent setups)

Copy the template to the active config path (the live file is gitignored):

```bash
cp configs/model_config.template.yaml configs/model_config.yaml
```

Then edit `configs/model_config.yaml`. The file has four sections:

```
defaults:        # model_name, image_model_name
google_cloud:    # project_id, location (for Vertex AI)
api_keys:        # google_api_key, openai_api_key, anthropic_api_key
anthropic:       # region, project_id
```

Full documentation of every field is in [Configuration](#1.2).

The diagram below shows how these two configuration paths converge into `ExpConfig` and then into the generation utilities:

**Configuration Resolution Flow**

```mermaid
flowchart TD
    ENV["Environment Variables\n(GOOGLE_API_KEY, OPENAI_API_KEY, etc.)"]
    YAML["configs/model_config.yaml\n(api_keys, defaults, google_cloud, anthropic)"]
    EXPCFG["utils/config.py\nExpConfig"]
    GENUTIL["utils/generation_utils.py\ncall_gemini_with_retry_async\ncall_openai_image_generation_with_retry_async"]
    GEMINI["Google Gemini API"]
    OPENAI_API["OpenAI GPT-Image API"]

    ENV -->|"read at runtime by demo.py"| EXPCFG
    YAML -->|"loaded by ExpConfig.__init__"| EXPCFG
    EXPCFG -->|"model_name, image_model_name, api keys"| GENUTIL
    GENUTIL --> GEMINI
    GENUTIL --> OPENAI_API
```

Sources: [README.md:39-70](), [scripts/run_demo.sh:1-48]()

---

## 5. (Optional) Download the Dataset

The PaperBananaBench dataset enables the RetrieverAgent's few-shot learning capability. Place it under the `data/` directory as follows:

```
data/
└── PaperBananaBench/
    ├── diagram/
    │   ├── ref.json
    │   └── agent_selected_12.json
    └── plot/
        └── ref.json
```

The framework runs without the dataset by falling back to `retrieval_setting: none`. The shell scripts automatically create empty placeholder files if the dataset is absent:

```bash
mkdir -p data/PaperBananaBench/diagram
mkdir -p data/PaperBananaBench/plot
echo "[]" > data/PaperBananaBench/diagram/ref.json
echo "[]" > data/PaperBananaBench/plot/ref.json
```

See [PaperBananaBench Dataset](#5.1) for full schema documentation.

Sources: [README.md:43-45](), [scripts/run_demo.sh:37-44](), [scripts/run_main.sh:31-38]()

---

## 6. Launch PaperVizAgent

There are two entry points. The diagram below maps the surface-level launch commands to the underlying code components they activate:

**Entry Point to Component Map**

```mermaid
flowchart LR
    subgraph "Terminal / Shell"
        CMD1["streamlit run demo.py"]
        CMD2["python main.py --args"]
        CMD3["bash scripts/run_demo.sh"]
        CMD4["bash scripts/run_main.sh"]
    end

    subgraph "Entry Point Files"
        DEMOPY["demo.py\n(Streamlit UI)"]
        MAINPY["main.py\n(CLI)"]
    end

    subgraph "Core"
        EXPCFG2["utils/config.py\nExpConfig"]
        PROC["utils/paperviz_processor.py\nPaperVizProcessor"]
    end

    CMD1 --> DEMOPY
    CMD3 --> DEMOPY
    CMD2 --> MAINPY
    CMD4 --> MAINPY

    DEMOPY --> EXPCFG2
    MAINPY --> EXPCFG2
    EXPCFG2 --> PROC
```

Sources: [README.md:73-108](), [scripts/run_demo.sh:47-48](), [scripts/run_main.sh:41-42]()

### 6a. Interactive Demo (Streamlit)

```bash
streamlit run demo.py
# or use the convenience script:
bash scripts/run_demo.sh
```

The demo binds to `http://localhost:8501` by default. It provides two tabs:

| Tab | Purpose |
|---|---|
| **Generate Candidates** | Paste method content, configure pipeline mode and retrieval, generate parallel candidates |
| **Refine Image** | Upload an image, apply edits, upscale to 2K/4K |

Full documentation: [Interactive Demo (demo.py)](#4.2)

### 6b. Command-Line Interface

```bash
python main.py \
  --dataset_name "PaperBananaBench" \
  --task_name "diagram" \
  --split_name "test" \
  --exp_mode "dev_full" \
  --retrieval_setting "auto"
```

| Argument | Default | Options |
|---|---|---|
| `--dataset_name` | `PaperBananaBench` | Any dataset directory name under `data/` |
| `--task_name` | `diagram` | `diagram`, `plot` |
| `--split_name` | `test` | Any split file present in the dataset |
| `--exp_mode` | — | See table below |
| `--retrieval_setting` | `auto` | `auto`, `manual`, `random`, `none` |

**Experiment modes** (which agents are active):

| `exp_mode` | Active Agents |
|---|---|
| `vanilla` | VanillaAgent only |
| `dev_planner` | PlannerAgent → VisualizerAgent |
| `dev_planner_stylist` | PlannerAgent → StylistAgent → VisualizerAgent |
| `dev_planner_critic` | PlannerAgent → VisualizerAgent ↔ CriticAgent |
| `dev_full` | RetrieverAgent → PlannerAgent → StylistAgent → VisualizerAgent ↔ CriticAgent |
| `demo_planner_critic` | Same as `dev_planner_critic`, no evaluation step |
| `demo_full` | Same as `dev_full`, no evaluation step |

Full documentation: [CLI (main.py)](#4.1) and [Agent Pipeline and Experiment Modes](#2.1)

Sources: [README.md:95-135](), [scripts/run_main.sh:41-42]()

---

## 7. Verify the Installation

Run the quickest possible pipeline (no retrieval, no critic rounds, single diagram item):

```bash
python main.py \
  --exp_mode "dev_planner" \
  --task_name "diagram" \
  --retrieval_setting "none"
```

A successful run writes output files under `results/PaperBananaBench_diagram/`. If you see an API authentication error, re-check your credentials in `configs/model_config.yaml` or the corresponding environment variables.

Sources: [README.md:96-108](), [.gitignore:8]()

---

## Project Layout Reference

The directory structure below shows where configuration, agent code, data, and outputs live:

```
PaperVizAgent/
├── agents/               ← All agent implementations (BaseAgent subclasses)
├── configs/
│   ├── model_config.template.yaml   ← Copy this
│   └── model_config.yaml            ← Your live config (gitignored)
├── data/
│   └── PaperBananaBench/            ← Dataset (gitignored)
├── prompts/              ← Evaluation prompt strings
├── results/              ← Pipeline output (gitignored)
├── scripts/
│   ├── run_demo.sh
│   └── run_main.sh
├── style_guides/         ← NeurIPS aesthetic guidelines
├── utils/
│   ├── config.py         ← ExpConfig
│   ├── generation_utils.py
│   ├── image_utils.py
│   └── paperviz_processor.py  ← PaperVizProcessor (core orchestrator)
├── visualize/            ← Streamlit result viewers
├── demo.py               ← Streamlit entry point
├── main.py               ← CLI entry point
└── requirements.txt
```

Sources: [README.md:138-186](), [.gitignore:1-9]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/model_config.template.yaml](configs/model_config.template.yaml)
- [demo.py](demo.py)

</details>



This page documents `configs/model_config.yaml` in full: its structure, every field, fallback rules, and how environment variables interact with it at runtime. It also describes how `ExpConfig` in `utils/config.py` consumes these values and passes them to the rest of the system.

For how `ExpConfig` is used to drive the agent pipeline, see [Architecture](#2). For CLI arguments that complement configuration, see [CLI (main.py)](#4.1).

---

## Overview

PaperVizAgent separates runtime experiment parameters (task, mode, split) from infrastructure credentials and model identifiers. Infrastructure configuration lives in a YAML file; `ExpConfig` in `utils/config.py` is the single object that carries both kinds of settings into the pipeline.

**Configuration file:** `configs/model_config.yaml`
**Template:** `configs/model_config.template.yaml`
**Runtime object:** `utils/config.py` → `ExpConfig`

The file is excluded from version control. To create it, copy the template:

```bash
cp configs/model_config.template.yaml configs/model_config.yaml
```

---

## YAML File Structure

The file has four top-level sections.

**File structure diagram**

```mermaid
graph TD
    YAML["configs/model_config.yaml"]

    YAML --> DEF["defaults"]
    YAML --> GC["google_cloud"]
    YAML --> AK["api_keys"]
    YAML --> ANT["anthropic"]

    DEF --> D1["model_name"]
    DEF --> D2["image_model_name"]

    GC --> G1["project_id"]
    GC --> G2["location"]

    AK --> A1["google_api_key"]
    AK --> A2["openai_api_key"]
    AK --> A3["anthropic_api_key"]

    ANT --> N1["region"]
    ANT --> N2["project_id\n(empty = use google_cloud.project_id)"]
```

Sources: [configs/model_config.template.yaml:1-38]()

---

## Field Reference

### `defaults`

Controls which AI models the pipeline uses for text and image generation.

| Field | Type | Example | Description |
|---|---|---|---|
| `model_name` | string | `"gemini-3-pro-preview"` | The text/multimodal model used by all agents (Planner, Critic, Retriever, Stylist, etc.). Passed as `model_name` into `ExpConfig`. |
| `image_model_name` | string | `"gemini-3-pro-image-preview"` | The image generation model used by `VisualizerAgent` (diagram mode) and the Refine Image tab in `demo.py`. |

Both values propagate from `ExpConfig` into `generation_utils` functions (`call_gemini_with_retry_async`, `call_openai_image_generation_with_retry_async`).

Sources: [configs/model_config.template.yaml:19-22]()

---

### `google_cloud`

Required when using Vertex AI for authentication (Application Default Credentials) rather than a direct API key.

| Field | Type | Default | Description |
|---|---|---|---|
| `project_id` | string | `""` | Google Cloud project used for Vertex AI calls. Also used as the fallback for `anthropic.project_id` when that field is empty. |
| `location` | string | `"global"` | Vertex AI region. Accepts standard region strings (e.g., `"us-central1"`) or `"global"`. |

Sources: [configs/model_config.template.yaml:24-27]()

---

### `api_keys`

Direct API keys. These are alternatives to Application Default Credentials. Prefer environment variables over storing keys in this file to reduce accidental exposure.

| Field | Type | Description |
|---|---|---|
| `google_api_key` | string | Key for direct Google AI (non-Vertex) access. Used by `generation_utils` when a Vertex AI project is not configured. |
| `openai_api_key` | string | Key for OpenAI GPT-Image API. Required if `image_model_name` resolves to an OpenAI model. |
| `anthropic_api_key` | string | Key for Anthropic Claude access. |

Sources: [configs/model_config.template.yaml:29-33]()

---

### `anthropic`

Settings for accessing Anthropic models through Vertex AI (as opposed to the direct Anthropic API).

| Field | Type | Default | Fallback |
|---|---|---|---|
| `region` | string | `"us-central1"` | None — uses this value directly. |
| `project_id` | string | `""` | If empty, the system uses `google_cloud.project_id`. |

The `project_id` fallback is documented inline in the template:

> "Leave empty to use google_cloud.project_id"

Sources: [configs/model_config.template.yaml:35-38]()

---

## Environment Variable Interaction

`demo.py` defines a helper, `get_config_val`, that implements a two-level resolution strategy: **environment variable first, then YAML file**.

**Resolution order diagram**

```mermaid
flowchart LR
    subgraph "Resolution Order (get_config_val)"
        ENV["os.getenv(env_var)"]
        YAML_LOOKUP["model_config_data[section][key]"]
        DEFAULT["default value"]
    end

    ENV -->|"set"| RESOLVED["Resolved Value"]
    ENV -->|"not set"| YAML_LOOKUP
    YAML_LOOKUP -->|"key present"| RESOLVED
    YAML_LOOKUP -->|"key absent"| DEFAULT
    DEFAULT --> RESOLVED
```

Sources: [demo.py:57-61]()

The mapping between YAML fields and their corresponding environment variable names is:

| YAML Path | Environment Variable | Used In |
|---|---|---|
| `defaults.model_name` | `MODEL_NAME` | [demo.py:429]() |
| `defaults.image_model_name` | `IMAGE_MODEL_NAME` | [demo.py:203]() |
| `google_cloud.project_id` | `GOOGLE_CLOUD_PROJECT` | [demo.py:177]() |
| `google_cloud.location` | `GOOGLE_CLOUD_LOCATION` | [demo.py:178]() |

`main.py` does not use `get_config_val`; it loads configuration through `ExpConfig` directly, which reads `model_config.yaml` on construction.

> **Note:** Environment variables listed in `README.md` (`GOOGLE_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) are read by the underlying API client libraries, not by `get_config_val`. They supplement but do not replace the `api_keys` section.

Sources: [demo.py:51-61](), [demo.py:177-178](), [demo.py:203](), [demo.py:429](), [README.md:66-70]()

---

## How `ExpConfig` Consumes Configuration

`ExpConfig` (defined in `utils/config.py`) is the runtime object that carries all configuration — both YAML-sourced infrastructure settings and CLI/programmatic experiment parameters — into `PaperVizProcessor` and from there into every agent.

**Config-to-runtime flow diagram**

```mermaid
graph LR
    YAML["configs/model_config.yaml"]
    ENV_VARS["Environment Variables\n(GOOGLE_API_KEY, etc.)"]

    YAML --> ExpConfig["ExpConfig\n(utils/config.py)"]
    ENV_VARS --> ExpConfig

    ExpConfig -->|"model_name\nimage_model_name"| PaperVizProcessor["PaperVizProcessor\n(utils/paperviz_processor.py)"]

    PaperVizProcessor --> VA["VanillaAgent"]
    PaperVizProcessor --> RA["RetrieverAgent"]
    PaperVizProcessor --> PA["PlannerAgent"]
    PaperVizProcessor --> SA["StylistAgent"]
    PaperVizProcessor --> VISA["VisualizerAgent"]
    PaperVizProcessor --> CA["CriticAgent"]
    PaperVizProcessor --> POA["PolishAgent"]

    VA & RA & PA & SA & VISA & CA & POA --> GenUtils["generation_utils\ncall_gemini_with_retry_async\ncall_openai_image_generation_with_retry_async"]

    GenUtils -->|"google_api_key or ADC"| GeminiText["Google Gemini (text)"]
    GenUtils -->|"project_id + location"| GeminiImg["Google Gemini (image, Vertex AI)"]
    GenUtils -->|"openai_api_key"| OpenAI["OpenAI GPT-Image"]
```

Sources: [demo.py:127-134](), [configs/model_config.template.yaml:1-38]()

`ExpConfig` is constructed in two places:

- **`main.py`**: Built from CLI arguments plus `model_config.yaml`.
- **`demo.py`**: Built at [demo.py:127-134]() inside `process_parallel_candidates`, using values resolved by `get_config_val` from the YAML or environment.

In both cases, `model_name` is forwarded from `ExpConfig` into each agent's constructor as `exp_config`, making it available throughout the pipeline without additional lookups.

---

## Complete Example File

The annotated template (at `configs/model_config.template.yaml`) serves as the definitive reference. A filled-in example for Vertex AI usage:

```yaml
defaults:
  model_name: "gemini-2.5-pro-preview-06-05"
  image_model_name: "gemini-3-0-flash-exp"

google_cloud:
  project_id: "my-gcp-project-123"
  location: "us-central1"

api_keys:
  google_api_key: ""          # leave empty to use ADC
  openai_api_key: "sk-..."    # needed only for OpenAI image generation
  anthropic_api_key: ""

anthropic:
  region: "us-central1"
  project_id: ""              # inherits google_cloud.project_id
```

Sources: [configs/model_config.template.yaml:1-38]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agents/base_agent.py](agents/base_agent.py)
- [demo.py](demo.py)
- [main.py](main.py)

</details>



This page describes the structural design of PaperVizAgent: how the two entry points bootstrap the system, the role of `ExpConfig` and `PaperVizProcessor`, and the shared data-dictionary contract that connects all agents. For information about specific experiment modes and which agents are active in each, see [Agent Pipeline and Experiment Modes](#2.1). For the differences between plot and diagram tasks, see [Plot vs. Diagram Task Types](#2.2). For individual agent documentation, see [Agents](#3).

---

## System Overview

PaperVizAgent has two entry points—a CLI (`main.py`) and a Streamlit demo (`demo.py`)—that converge on an identical initialization path: constructing an `ExpConfig` object, instantiating all agents, and handing them to a `PaperVizProcessor`. The processor orchestrates agent invocations according to the selected experiment mode and streams results back to the caller.

**Top-Level Initialization Diagram**

```mermaid
flowchart TD
    CLI["main.py\n(CLI entry point)"]
    DEMO["demo.py\n(Streamlit entry point)"]

    YAML["configs/model_config.yaml"]
    ENV["Environment Variables\n(GOOGLE_API_KEY, OPENAI_API_KEY, ...)"]

    EXPCFG["ExpConfig\n(utils/config.py)"]

    subgraph AGENTS["Agent instances"]
        VA["VanillaAgent"]
        RA["RetrieverAgent"]
        PA["PlannerAgent"]
        SA["StylistAgent"]
        VISA["VisualizerAgent"]
        CA["CriticAgent"]
        POA["PolishAgent"]
    end

    PROC["PaperVizProcessor\n(utils/paperviz_processor.py)"]

    CLI -->|"argparse → ExpConfig(...)"| EXPCFG
    DEMO -->|"get_config_val() + ExpConfig(...)"| EXPCFG
    YAML --> DEMO
    ENV --> DEMO
    EXPCFG --> VA & RA & PA & SA & VISA & CA & POA
    VA & RA & PA & SA & VISA & CA & POA --> PROC
    EXPCFG --> PROC
```

Sources: [main.py:87-116](), [demo.py:127-156]()

---

## Configuration: `ExpConfig`

`ExpConfig` (defined in `utils/config.py`) is the single configuration object passed to every agent and to `PaperVizProcessor`. It is constructed once per run and carries all runtime parameters.

Both entry points populate it from the same set of fields:

| Field | CLI source | Demo source | Description |
|---|---|---|---|
| `dataset_name` | `--dataset_name` | hardcoded `"Demo"` | Dataset identifier |
| `task_name` | `--task_name` | N/A (demo is diagram-only) | `"diagram"` or `"plot"` |
| `split_name` | `--split_name` | hardcoded `"demo"` | Dataset split |
| `exp_mode` | `--exp_mode` | `st.selectbox` | Active agent pipeline (e.g. `dev_full`) |
| `retrieval_setting` | `--retrieval_setting` | `st.selectbox` | `auto`, `manual`, `random`, or `none` |
| `max_critic_rounds` | `--max_critic_rounds` | `st.number_input` | Visualizer–Critic loop bound |
| `model_name` | `--model_name` | `st.selectbox` | LLM to use for text generation |
| `work_dir` | `Path(__file__).parent` | `Path(__file__).parent` | Root of the project |

In `demo.py`, configuration values are resolved by `get_config_val()` [demo.py:57-61](), which first checks an environment variable, then falls back to the parsed `model_config.yaml`. This means `demo.py` and `main.py` can be driven entirely by environment variables without a YAML file. For full configuration documentation, see [Configuration](#1.2).

Sources: [main.py:87-96](), [demo.py:57-61](), [demo.py:127-134]()

---

## Core Orchestration: `PaperVizProcessor`

`PaperVizProcessor` (defined in `utils/paperviz_processor.py`) is the central dispatcher. It receives all agent instances at construction time and, based on `exp_config.exp_mode`, decides which agents to call and in what order for each input item.

**Constructor signature (from both entry points):**

```
PaperVizProcessor(
    exp_config=exp_config,
    vanilla_agent=VanillaAgent(exp_config=exp_config),
    planner_agent=PlannerAgent(exp_config=exp_config),
    visualizer_agent=VisualizerAgent(exp_config=exp_config),
    stylist_agent=StylistAgent(exp_config=exp_config),
    critic_agent=CriticAgent(exp_config=exp_config),
    retriever_agent=RetrieverAgent(exp_config=exp_config),
    polish_agent=PolishAgent(exp_config=exp_config),
)
```

`PaperVizProcessor` exposes an async generator `process_queries_batch(data_list, max_concurrent, do_eval=True)` that processes input items with bounded concurrency (`max_concurrent=10` in both entry points) and yields each completed result dictionary.

**Batch Processing Flow**

```mermaid
sequenceDiagram
    participant EP as "Entry Point\n(main.py / demo.py)"
    participant PROC as "PaperVizProcessor"
    participant AGENT as "Agent chain\n(mode-dependent)"

    EP->>PROC: "process_queries_batch(data_list, max_concurrent=10)"
    loop "for each item in data_list"
        PROC->>AGENT: "await agent.process(data)"
        AGENT-->>PROC: "mutated data dict"
    end
    PROC-->>EP: "async yield result_data"
    EP->>EP: "append to all_result_list"
    EP->>EP: "incremental save every 10 items (main.py only)"
```

Sources: [main.py:107-143](), [demo.py:137-157]()

---

## Shared Data Dictionary

All agents share a single mutable `data: Dict[str, Any]` object. Each agent reads from keys written by earlier agents and writes its own output keys. This pattern avoids any direct coupling between agents—they communicate only through the dictionary.

**Key schema written by each pipeline stage:**

| Stage | Written key(s) | Value type |
|---|---|---|
| Input | `content`, `visual_intent`, `caption`, `filename` | `str` |
| Input | `additional_info.rounded_ratio`, `max_critic_rounds` | `str`, `int` |
| `RetrieverAgent` | `top10_references`, `retrieved_examples` | `list` |
| `PlannerAgent` | `target_{task}_desc0` | `str` |
| `StylistAgent` | `target_{task}_stylist_desc0` | `str` |
| `VisualizerAgent` | `target_{task}_{desc_key}_base64_jpg` | `str` (base64) |
| `CriticAgent` (round N) | `target_{task}_critic_desc{N}`, `critic_suggestions{N}` | `str` |

The `{task}` placeholder is either `diagram` or `plot`, set by `exp_config.task_name`. The `VisualizerAgent` scans all existing description keys (from planner, stylist, and all critic rounds) and generates an image for each one that does not yet have a corresponding `_base64_jpg` key.

**Data dictionary mutation diagram:**

```mermaid
flowchart LR
    INPUT["data dict\n{content, visual_intent,\ncaption, filename}"]

    RA["RetrieverAgent.process(data)"]
    PA["PlannerAgent.process(data)"]
    SA["StylistAgent.process(data)"]
    VISA["VisualizerAgent.process(data)"]
    CA["CriticAgent.process(data)"]

    INPUT --> RA
    RA -->|"data['top10_references']\ndata['retrieved_examples']"| PA
    PA -->|"data['target_{task}_desc0']"| SA
    SA -->|"data['target_{task}_stylist_desc0']"| VISA
    VISA -->|"data['target_{task}_stylist_desc0_base64_jpg']"| CA
    CA -->|"data['target_{task}_critic_desc0']\ndata['critic_suggestions0']"| VISA
    VISA -->|"data['target_{task}_critic_desc0_base64_jpg']"| CA
```

Sources: [agents/base_agent.py:42-52](), [demo.py:228-271]()

---

## Agent Abstraction: `BaseAgent`

All agents extend `BaseAgent` [agents/base_agent.py:28-52](). The abstract class enforces a uniform constructor and async interface:

- **Constructor**: `__init__(self, model_name, system_prompt, exp_config)` — stores the three parameters as instance attributes.
- **Contract**: `async def process(self, data: Dict[str, Any], **kwargs) -> Dict[str, Any]` — every subclass must implement this. It receives the shared data dictionary, mutates it in place, and returns it.

```mermaid
classDiagram
    class BaseAgent {
        +model_name: str
        +system_prompt: str
        +exp_config: ExpConfig
        +process(data, **kwargs)*
    }

    class VanillaAgent
    class RetrieverAgent
    class PlannerAgent
    class StylistAgent
    class VisualizerAgent
    class CriticAgent
    class PolishAgent

    BaseAgent <|-- VanillaAgent
    BaseAgent <|-- RetrieverAgent
    BaseAgent <|-- PlannerAgent
    BaseAgent <|-- StylistAgent
    BaseAgent <|-- VisualizerAgent
    BaseAgent <|-- CriticAgent
    BaseAgent <|-- PolishAgent
```

Sources: [agents/base_agent.py:28-52]()

---

## Entry Point Comparison

While both entry points share the same initialization pattern, they differ in how they handle input and output:

| Concern | `main.py` | `demo.py` |
|---|---|---|
| Input source | JSON file at `data/{dataset}/{task}/{split}.json` | User text input via Streamlit widgets |
| Output destination | JSON file at `results/…/{exp_name}.json` | Streamlit session state + optional JSON to `results/demo/` |
| Incremental save | Yes — every 10 results via `aiofiles` | No — all results returned at once |
| `do_eval` flag | `True` (default) | `False` (explicitly passed) |
| Concurrency | `max_concurrent=10` | `max_concurrent=10` |
| Task types | `diagram` or `plot` | `diagram` only |
| Available modes | All modes | `demo_planner_critic`, `demo_full` |

Sources: [main.py:98-143](), [demo.py:101-157]()

---

## Module Dependency Map

The diagram below maps file-level dependencies using the actual module names referenced in imports across the entry points and agents:

```mermaid
graph TD
    subgraph "Entry Points"
        MAIN["main.py"]
        DEMO["demo.py"]
    end

    subgraph "utils/"
        CFG["config.py\nExpConfig"]
        PROC["paperviz_processor.py\nPaperVizProcessor"]
        GEN["generation_utils.py\ncall_gemini_with_retry_async\ncall_openai_image_generation_with_retry_async"]
        IMG["image_utils.py\nconvert_png_b64_to_jpg_b64"]
        EVAL["eval_toolkits.py"]
    end

    subgraph "agents/"
        BA["base_agent.py\nBaseAgent"]
        VA["vanilla_agent.py\nVanillaAgent"]
        RA["retriever_agent.py\nRetrieverAgent"]
        PA["planner_agent.py\nPlannerAgent"]
        SA["stylist_agent.py\nStylistAgent"]
        VISA["visualizer_agent.py\nVisualizerAgent"]
        CA["critic_agent.py\nCriticAgent"]
        POA["polish_agent.py\nPolishAgent"]
    end

    subgraph "External"
        GEMINI["Google Gemini API"]
        OPENAI["OpenAI GPT-Image API"]
    end

    MAIN --> CFG
    MAIN --> PROC
    DEMO --> CFG
    DEMO --> PROC
    PROC --> BA
    VA & RA & PA & SA & VISA & CA & POA --> BA
    VA & PA & SA & VISA & CA & POA & RA --> GEN
    VISA --> IMG
    POA --> IMG
    GEN --> GEMINI & OPENAI
    PROC --> EVAL
    CFG --> BA
```

Sources: [main.py:1-49](), [demo.py:1-73](), [agents/base_agent.py:1-52]()

---

# Page: Agent Pipeline and Experiment Modes

# Agent Pipeline and Experiment Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agents/critic_agent.py](agents/critic_agent.py)
- [agents/visualizer_agent.py](agents/visualizer_agent.py)
- [demo.py](demo.py)
- [main.py](main.py)

</details>



This page describes the seven named `exp_mode` values that control which agents are active, in what order, and for how many iterations. It covers the `PaperVizProcessor` orchestration logic, the iterative `VisualizerAgent`↔`CriticAgent` loop, and how `max_critic_rounds` terminates refinement.

For details on individual agent implementations, see [Agents (§3)](#3). For how `ExpConfig` is constructed and how CLI arguments map to config fields, see [CLI (§4.1)](#4.1). For the distinction between `plot` and `diagram` task types within these modes, see [Plot vs. Diagram Task Types (§2.2)](#2.2).

---

## Experiment Modes at a Glance

Each mode selects a specific subset and ordering of agents. The `dev_*` modes are used with the benchmark dataset and include evaluation; the `demo_*` modes skip evaluation and are used by the Streamlit interface.

| `exp_mode` | Agents Invoked (in order) | Critic Loop | Evaluation |
|---|---|---|---|
| `vanilla` | `VanillaAgent` | No | Yes |
| `dev_planner` | `PlannerAgent` → `VisualizerAgent` | No | Yes |
| `dev_planner_stylist` | `PlannerAgent` → `StylistAgent` → `VisualizerAgent` | No | Yes |
| `dev_planner_critic` | `PlannerAgent` → `VisualizerAgent` ↔ `CriticAgent` | Yes | Yes |
| `dev_full` | `RetrieverAgent` → `PlannerAgent` → `StylistAgent` → `VisualizerAgent` ↔ `CriticAgent` | Yes | Yes |
| `demo_planner_critic` | `PlannerAgent` → `VisualizerAgent` ↔ `CriticAgent` | Yes | No |
| `demo_full` | `RetrieverAgent` → `PlannerAgent` → `StylistAgent` → `VisualizerAgent` ↔ `CriticAgent` | Yes | No |

Sources: [README.md:117-124](), [demo.py:382-394](), [main.py:37-85]()

---

## Pipeline Topology by Mode

The following diagram maps each mode to its concrete agent class sequence and the data dictionary keys each agent produces.

**Diagram: Agent class chains per `exp_mode`, with output data keys**

```mermaid
flowchart TD
    subgraph "vanilla"
        VA["VanillaAgent"]
        VA --> VA_OUT["vanilla_{task}_base64_jpg"]
    end

    subgraph "dev_planner"
        PA1["PlannerAgent"] --> VISA1["VisualizerAgent"]
        PA1 --> PA1_OUT["target_{task}_desc0"]
        VISA1 --> VISA1_OUT["target_{task}_desc0_base64_jpg"]
    end

    subgraph "dev_planner_stylist"
        PA2["PlannerAgent"] --> SA2["StylistAgent"] --> VISA2["VisualizerAgent"]
        SA2 --> SA2_OUT["target_{task}_stylist_desc0"]
        VISA2 --> VISA2_OUT["target_{task}_stylist_desc0_base64_jpg"]
    end

    subgraph "dev_full / demo_full"
        RA3["RetrieverAgent"] --> PA3["PlannerAgent"] --> SA3["StylistAgent"] --> VISA3["VisualizerAgent"]
        VISA3 -->|"round 0..N-1"| CA3["CriticAgent"]
        CA3 -->|"target_{task}_critic_desc{round}"| VISA3
        CA3 --> CA3_OUT["target_{task}_critic_desc{round}_base64_jpg"]
    end

    subgraph "dev_planner_critic / demo_planner_critic"
        PA4["PlannerAgent"] --> VISA4["VisualizerAgent"]
        VISA4 -->|"round 0..N-1"| CA4["CriticAgent"]
        CA4 -->|"target_{task}_critic_desc{round}"| VISA4
        CA4 --> CA4_OUT2["target_{task}_critic_desc{round}_base64_jpg"]
    end
```

Sources: [README.md:117-124](), [demo.py:244-270](), [agents/critic_agent.py:53-88](), [agents/visualizer_agent.py:106-136]()

---

## The Visualizer–Critic Loop

Modes that include `CriticAgent` execute a closed refinement loop between `VisualizerAgent` and `CriticAgent`. The loop runs for up to `max_critic_rounds` iterations and can exit early if the critic determines no further changes are needed.

### Loop Control State

`max_critic_rounds` is stored in two places:

- `ExpConfig.max_critic_rounds` — set from `--max_critic_rounds` CLI arg (default: `3`), see [main.py:76-78]()
- `data["max_critic_rounds"]` — per-item override, set in the input data dict; the demo sets this via the sidebar slider, see [demo.py:101-121]()

`current_critic_round` is tracked inside `data` and incremented by `PaperVizProcessor` between each Critic call.

### Round-by-Round Key Selection

`CriticAgent.process()` selects its input description and image differently based on `current_critic_round` and the `source` parameter:

| `current_critic_round` | `source` | Description key read | Image key read |
|---|---|---|---|
| `0` | `"stylist"` | `target_{task}_stylist_desc0` | `target_{task}_stylist_desc0_base64_jpg` |
| `0` | `"planner"` | `target_{task}_desc0` | `target_{task}_desc0_base64_jpg` |
| `> 0` | (any) | `target_{task}_critic_desc{round-1}` | `target_{task}_critic_desc{round-1}_base64_jpg` |

`source` is set to `"stylist"` in `dev_full`/`demo_full` (since `StylistAgent` ran), and to `"planner"` in `dev_planner_critic`/`demo_planner_critic`.

Sources: [agents/critic_agent.py:53-88]()

### Termination Conditions

**Diagram: Visualizer-Critic loop control flow with termination**

```mermaid
sequenceDiagram
    participant PROC as "PaperVizProcessor"
    participant VISA as "VisualizerAgent.process(data)"
    participant CA as "CriticAgent.process(data, source)"

    PROC->>VISA: "call (generates initial image)"
    VISA-->>PROC: "data[target_{task}_desc0_base64_jpg]"

    loop "round_idx = 0 to max_critic_rounds - 1"
        PROC->>CA: "data[current_critic_round] = round_idx"
        CA-->>PROC: "data[target_{task}_critic_desc{round_idx}]"
        note over CA: "critic_suggestions = 'No changes needed.' → early exit"

        alt "critic_suggestions == 'No changes needed.' and round_idx > 0"
            VISA-->>PROC: "reuse data[target_{task}_critic_desc{round_idx-1}_base64_jpg]"
        else "otherwise"
            PROC->>VISA: "call (regenerates from critic desc)"
            VISA-->>PROC: "data[target_{task}_critic_desc{round_idx}_base64_jpg]"
        end
    end

    PROC-->>PROC: "final image = last completed round"
```

Sources: [agents/critic_agent.py:128-148](), [agents/visualizer_agent.py:122-136](), [demo.py:101-121](), [main.py:76-78]()

### `VisualizerAgent` Short-Circuit Logic

`VisualizerAgent.process()` scans all unprocessed description keys and applies this logic for critic-round keys [agents/visualizer_agent.py:122-136]():

- If `critic_suggestions{round_idx}` equals `"No changes needed."` **and** `round_idx > 0`, the previous round's `base64_jpg` is copied into the current round's key — no API call is made.
- Otherwise, a new image is generated from the updated description.

For `round_idx == 0`, even if the critic says "No changes needed", the image is still generated (because there is no prior critic image to reuse).

---

## Data Dictionary Keys Written Per Stage

All agents share and mutate a single `data: Dict[str, Any]`. The table below summarizes what each stage writes, using `diagram` as the example task name.

| Stage | Agent | Key Written | Value Type |
|---|---|---|---|
| Planner | `PlannerAgent` | `target_diagram_desc0` | `str` (text description) |
| Stylist | `StylistAgent` | `target_diagram_stylist_desc0` | `str` (refined description) |
| Visualizer (planner) | `VisualizerAgent` | `target_diagram_desc0_base64_jpg` | `str` (JPEG base64) |
| Visualizer (stylist) | `VisualizerAgent` | `target_diagram_stylist_desc0_base64_jpg` | `str` (JPEG base64) |
| Critic round N | `CriticAgent` | `target_diagram_critic_desc{N}` | `str` (revised description) |
| Critic round N | `CriticAgent` | `target_diagram_critic_suggestions{N}` | `str` (critique text) |
| Visualizer (critic N) | `VisualizerAgent` | `target_diagram_critic_desc{N}_base64_jpg` | `str` (JPEG base64) |

For `plot` tasks, `diagram` is replaced with `plot` throughout, and the visualizer writes an additional `_code` key containing the generated matplotlib Python source.

Sources: [agents/critic_agent.py:140-147](), [agents/visualizer_agent.py:106-218]()

---

## `PaperVizProcessor` and Mode Dispatch

`PaperVizProcessor` (in `utils/paperviz_processor.py`) reads `ExpConfig.exp_mode` to decide which agents to call and in what order. Both entry points (`main.py` and `demo.py`) instantiate all agents unconditionally and pass them to `PaperVizProcessor`; the processor selects the active subset based on the mode.

**Diagram: Entry points, ExpConfig, and PaperVizProcessor relationships**

```mermaid
flowchart LR
    subgraph "main.py"
        CLI_ARGS["--exp_mode\n--max_critic_rounds\n--retrieval_setting"]
        CLI_ARGS --> EXPCFG1["ExpConfig"]
    end

    subgraph "demo.py"
        SIDEBAR["st.selectbox exp_mode\nst.number_input max_critic_rounds"]
        SIDEBAR --> EXPCFG2["ExpConfig"]
        DATA_DICT["data max_critic_rounds\n(per-item override)"]
    end

    subgraph "utils/paperviz_processor.py"
        PROC["PaperVizProcessor\n.process_queries_batch()"]
    end

    subgraph "Agent Instances (all created regardless of mode)"
        VA["VanillaAgent"]
        RA["RetrieverAgent"]
        PA["PlannerAgent"]
        SA["StylistAgent"]
        VISA["VisualizerAgent"]
        CA["CriticAgent"]
        POA["PolishAgent"]
    end

    EXPCFG1 --> PROC
    EXPCFG2 --> PROC
    DATA_DICT --> PROC
    PROC -->|"mode dispatch"| VA & RA & PA & SA & VISA & CA & POA
```

Sources: [main.py:87-116](), [demo.py:124-157]()

### `process_queries_batch` Concurrency

Both entry points use `process_queries_batch()` with `max_concurrent=10`. In `demo.py` this enables generating multiple diagram candidates in parallel [demo.py:148-156](). In `main.py` it enables parallel processing of benchmark dataset items [main.py:119-140]().

---

## Selecting a Mode in Practice

The following summarizes when to use each mode:

| Goal | Recommended `exp_mode` |
|---|---|
| Fastest baseline, no agents | `vanilla` |
| Planning only, no style, no critic | `dev_planner` |
| Planning + style, no critic | `dev_planner_stylist` |
| Planning + critic loop, no style | `dev_planner_critic` / `demo_planner_critic` |
| Full pipeline including retrieval | `dev_full` / `demo_full` |
| Interactive demo use | `demo_planner_critic` or `demo_full` |
| Benchmark evaluation | any `dev_*` mode |

The `demo_*` variants of `dev_planner_critic` and `dev_full` are functionally identical in agent selection; they differ only in whether the processor runs the evaluation step (`do_eval=False` is passed in `demo.py` [demo.py:152-154]()).

Sources: [README.md:117-124](), [demo.py:382-394](), [demo.py:152-154](), [main.py:134-136]()

---

# Page: Plot vs. Diagram Task Types

# Plot vs. Diagram Task Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/critic_agent.py](agents/critic_agent.py)
- [agents/planner_agent.py](agents/planner_agent.py)
- [agents/stylist_agent.py](agents/stylist_agent.py)
- [agents/vanilla_agent.py](agents/vanilla_agent.py)
- [agents/visualizer_agent.py](agents/visualizer_agent.py)

</details>



This page explains the two visualization tasks that PaperVizAgent supports — **plot** and **diagram** — covering how `task_name` propagates through agent initialization, how inputs differ, and how the generation strategy diverges at the `VisualizerAgent`. For details on which agents are active in which pipeline modes, see [Agent Pipeline and Experiment Modes](#2.1). For a full description of each individual agent, see [Agents](#3).

---

## Overview

`exp_config.task_name` is the single configuration value that controls task-specific behavior. Every agent reads it at `__init__` time and selects its system prompt, context labels, data keys, and generation backend accordingly. No runtime branching occurs inside `process()` beyond what was set up during initialization.

The two values are:

| `task_name` | Use case | Primary input |
|---|---|---|
| `"plot"` | Statistical figures from tabular/JSON data | Raw data + visual intent |
| `"diagram"` | Methodology architecture figures from paper text | Methodology section + figure caption |

---

## Input Data Differences

The input fields stored in the shared `data` dictionary are the same keys (`content`, `visual_intent`) for both task types, but their semantic meaning and origin differ.

| Field | `plot` | `diagram` |
|---|---|---|
| `data["content"]` | Raw numerical/tabular data (JSON or tabular text) | Methodology section text from a paper |
| `data["visual_intent"]` | Description of the desired plot | Figure caption from the paper |

This shared key structure means the pipeline code stays uniform; task-specific handling is encoded in the **context labels** each agent uses when constructing prompts.

**Context label mapping across agents:**

| Agent | Plot labels | Diagram labels |
|---|---|---|
| `PlannerAgent` | `"Plot Raw Data"`, `"Visual Intent of the Desired Plot"` | `"Methodology Section"`, `"Diagram Caption"` |
| `StylistAgent` | `"Raw Data"`, `"Visual Intent of the Desired Plot"` | `"Methodology Section"`, `"Diagram Caption"` |
| `CriticAgent` | `"Raw Data"`, `"Visual Intent"` | `"Methodology Section"`, `"Figure Caption"` |
| `VanillaAgent` | `"Plot Raw Data"`, `"Visual Intent of the Desired Plot"` | `"Method Section"`, `"Diagram Caption"` |

Sources: [agents/planner_agent.py:36-50](), [agents/stylist_agent.py:39-50](), [agents/critic_agent.py:38-51](), [agents/vanilla_agent.py:76-95]()

---

## Agent Initialization Branching

The diagram below maps `task_name` values to the specific code-level configuration each agent selects at init time.

**Agent Initialization by task_name**

```mermaid
flowchart TD
    TC["exp_config.task_name"]

    TC -->|"plot"| PA_PLOT
    TC -->|"diagram"| PA_DIAG

    subgraph PlannerAgent["PlannerAgent.__init__"]
        PA_PLOT["system_prompt = PLOT_PLANNER_AGENT_SYSTEM_PROMPT\ncontent_label = 'Plot Raw Data'\nvisual_intent_label = 'Visual Intent of the Desired Plot'\ntask_name = 'plot'"]
        PA_DIAG["system_prompt = DIAGRAM_PLANNER_AGENT_SYSTEM_PROMPT\ncontent_label = 'Methodology Section'\nvisual_intent_label = 'Diagram Caption'\ntask_name = 'diagram'"]
    end

    TC -->|"plot"| SA_PLOT
    TC -->|"diagram"| SA_DIAG

    subgraph StylistAgent["StylistAgent.__init__"]
        SA_PLOT["system_prompt = PLOT_STYLIST_AGENT_SYSTEM_PROMPT\nstyle_guide = neurips2025_plot_style_guide.md"]
        SA_DIAG["system_prompt = DIAGRAM_STYLIST_AGENT_SYSTEM_PROMPT\nstyle_guide = neurips2025_diagram_style_guide.md"]
    end

    TC -->|"plot"| VA_PLOT
    TC -->|"diagram"| VA_DIAG

    subgraph VisualizerAgent["VisualizerAgent.__init__"]
        VA_PLOT["model = exp_config.model_name\nuse_image_generation = False\nProcessPoolExecutor initialized\nsystem_prompt = PLOT_VISUALIZER_AGENT_SYSTEM_PROMPT"]
        VA_DIAG["model = exp_config.image_model_name\nuse_image_generation = True\nprocess_executor = None\nsystem_prompt = DIAGRAM_VISUALIZER_AGENT_SYSTEM_PROMPT"]
    end

    TC -->|"plot"| CA_PLOT
    TC -->|"diagram"| CA_DIAG

    subgraph CriticAgent["CriticAgent.__init__"]
        CA_PLOT["system_prompt = PLOT_CRITIC_AGENT_SYSTEM_PROMPT\ncritique_target = 'Target Plot for Critique:'"]
        CA_DIAG["system_prompt = DIAGRAM_CRITIC_AGENT_SYSTEM_PROMPT\ncritique_target = 'Target Diagram for Critique:'"]
    end
```

Sources: [agents/planner_agent.py:33-50](), [agents/stylist_agent.py:34-50](), [agents/visualizer_agent.py:66-100](), [agents/critic_agent.py:33-51]()

---

## Generation Strategy

The most significant behavioral difference between task types is **how the final image is produced**. The `VisualizerAgent` uses two completely different pipelines depending on `task_name`.

**VisualizerAgent Generation Paths**

```mermaid
flowchart LR
    DESC["data key:\ntarget_{task}_*_desc"]

    DESC -->|"task_name = plot"| CODEGEN
    DESC -->|"task_name = diagram"| IMGGEN

    subgraph CODEGEN["Plot Path (use_image_generation = False)"]
        CG1["call_gemini_with_retry_async\nmodel = exp_config.model_name\nreturns Python matplotlib code"]
        CG2["_execute_plot_code_worker\nruns in ProcessPoolExecutor\nexec() the code\nplt.savefig to BytesIO\nreturns JPEG base64"]
        CG3["data[desc_key + '_code'] = raw_code\ndata[desc_key + '_base64_jpg'] = base64_jpg"]
        CG1 --> CG2 --> CG3
    end

    subgraph IMGGEN["Diagram Path (use_image_generation = True)"]
        IG1["call_gemini_with_retry_async\nmodel = exp_config.image_model_name\nresponse_modalities = IMAGE\nOR\ncall_openai_image_generation_with_retry_async"]
        IG2["image_utils.convert_png_b64_to_jpg_b64\nruns in asyncio.to_thread"]
        IG3["data[desc_key + '_base64_jpg'] = converted_jpg"]
        IG1 --> IG2 --> IG3
    end
```

Sources: [agents/visualizer_agent.py:63-218]()

### Plot Generation Detail

For `task_name = "plot"`:

1. The text model (`exp_config.model_name`) receives a prompt containing the description and instruction to write matplotlib code.
2. The raw Python code string is passed to `_execute_plot_code_worker` via a `ProcessPoolExecutor`.
3. The worker calls `exec()` on the code in an isolated global namespace, captures the matplotlib figure output, and saves it as JPEG at 300 DPI.
4. Both the raw code and the JPEG base64 are stored: `{desc_key}_code` and `{desc_key}_base64_jpg`.

The `ProcessPoolExecutor` is initialized at agent creation with `max_workers=32` to allow parallel rendering of multiple candidates.

Sources: [agents/visualizer_agent.py:30-60](), [agents/visualizer_agent.py:70-79]()

### Diagram Generation Detail

For `task_name = "diagram"`:

1. The image model (`exp_config.image_model_name`) receives a prompt from the description, with `response_modalities=["IMAGE"]` and an `ImageConfig` specifying aspect ratio.
2. If `image_model_name` contains `"gemini"`, `call_gemini_with_retry_async` is used.
3. If it contains `"gpt-image"`, `call_openai_image_generation_with_retry_async` is used instead.
4. The returned PNG base64 is converted to JPEG via `image_utils.convert_png_b64_to_jpg_b64` and stored as `{desc_key}_base64_jpg`.
5. No code artifact is stored.

Sources: [agents/visualizer_agent.py:91-101](), [agents/visualizer_agent.py:152-200]()

---

## Data Key Schema

All agents write to and read from task-prefixed keys in the shared `data` dict. The prefix is derived directly from `task_name`:

| Stage | Plot key | Diagram key |
|---|---|---|
| Planner output | `target_plot_desc0` | `target_diagram_desc0` |
| Stylist output | `target_plot_stylist_desc0` | `target_diagram_stylist_desc0` |
| Visualizer image (planner) | `target_plot_desc0_base64_jpg` | `target_diagram_desc0_base64_jpg` |
| Visualizer image (stylist) | `target_plot_stylist_desc0_base64_jpg` | `target_diagram_stylist_desc0_base64_jpg` |
| Visualizer matplotlib code (plot only) | `target_plot_stylist_desc0_code` | *(not applicable)* |
| Critic description (round N) | `target_plot_critic_descN` | `target_diagram_critic_descN` |
| Critic image (round N) | `target_plot_critic_descN_base64_jpg` | `target_diagram_critic_descN_base64_jpg` |
| Critic suggestions (round N) | `target_plot_critic_suggestionsN` | `target_diagram_critic_suggestionsN` |
| Vanilla output | `vanilla_plot_base64_jpg` | `vanilla_diagram_base64_jpg` |

Sources: [agents/planner_agent.py:116-118](), [agents/stylist_agent.py:60-63](), [agents/visualizer_agent.py:114-136](), [agents/critic_agent.py:143-147](), [agents/vanilla_agent.py:162-173]()

---

## System Prompt Differences

Each agent has a separate system prompt per task type. The prompts encode different quality criteria reflecting the nature of each task.

| Agent | Plot prompt focus | Diagram prompt focus |
|---|---|---|
| `PlannerAgent` | Precise variable-to-channel mappings, explicit data point coordinates, HEX colors, font sizes | Semantic element layout, connections, colors, icon styles, background |
| `StylistAgent` | NeurIPS style: color palettes, font, line style — no content changes | NeurIPS style: shapes, colors, background — preserve semantic content |
| `CriticAgent` | Data fidelity, axis accuracy, no hallucinated values, handling invalid/failed code | Faithfulness to methodology section, text QA, no hallucinated content, legend removal |
| `VanillaAgent` | Write matplotlib code only, no explanations | Generate a single high-resolution image, no caption text in image |
| `VisualizerAgent` | Write code to generate statistical plots | Generate scientific diagrams from description |

Sources: [agents/planner_agent.py:124-140](), [agents/stylist_agent.py:96-144](), [agents/critic_agent.py:152-235](), [agents/vanilla_agent.py:178-208](), [agents/visualizer_agent.py:221-223]()

---

## Style Guide Files

The `StylistAgent` reads a style guide from disk at call time. The file path is constructed using `task_name`:

```
style_guides/neurips2025_{task_name}_style_guide.md
```

This resolves to:
- `style_guides/neurips2025_plot_style_guide.md` for plot tasks
- `style_guides/neurips2025_diagram_style_guide.md` for diagram tasks

Sources: [agents/stylist_agent.py:65-66]()

For full documentation of these style guide files, see [Style Guides](#5.2).

---

## VanillaAgent Task Differences

`VanillaAgent` follows the same plot/diagram split as `VisualizerAgent` but does so without a prior planning stage. It receives `content` and `visual_intent` directly from `data` rather than a pre-built description.

| Property | Plot | Diagram |
|---|---|---|
| `model_name` used | `exp_config.model_name` (text model) | `exp_config.image_model_name` (image model) |
| `use_image_generation` | `False` | `True` |
| Generation method | Gemini text → code → `_execute_plot_code_worker` | Gemini image or GPT-Image direct generation |
| `ProcessPoolExecutor` | Yes, `max_workers=32` | No (`None`) |
| Output key | `vanilla_plot_base64_jpg` | `vanilla_diagram_base64_jpg` |

Sources: [agents/vanilla_agent.py:73-95](), [agents/vanilla_agent.py:162-174]()

---

# Page: Agents

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agents/__init__.py](agents/__init__.py)
- [agents/base_agent.py](agents/base_agent.py)

</details>



This page covers the shared abstractions that all agents in PaperVizAgent inherit from: the `BaseAgent` class, its constructor contract, and the `process(data)` interface. It also serves as the navigation hub for each agent's dedicated documentation.

For information on how agents are assembled into pipelines by experiment mode, see [Agent Pipeline and Experiment Modes](#2.1). For details on how `PaperVizProcessor` instantiates and sequences these agents, see [Architecture](#2).

---

## The `BaseAgent` Abstraction

All agents in `agents/` inherit from `BaseAgent`, defined in [agents/base_agent.py](). This class establishes the shared interface every agent must implement.

**Class:** `BaseAgent` ([agents/base_agent.py:28-52]())

### Constructor

```
BaseAgent(model_name, system_prompt, exp_config)
```

Every subclass calls this constructor with the same three arguments:

| Parameter | Type | Description |
|---|---|---|
| `model_name` | `str` | The text or image model identifier string (e.g., `"gemini-2.0-flash"`). Passed down from `ExpConfig`. |
| `system_prompt` | `str` | A task-specific system prompt string. Each subclass supplies its own prompt at instantiation time. |
| `exp_config` | `ExpConfig` | The shared experiment configuration object (see [Configuration](#1.2)). Carries API keys, task name, mode, and model settings. |

These three values are stored as instance attributes `self.model_name`, `self.system_prompt`, and `self.exp_config` ([agents/base_agent.py:38-39]()).

### The `process(data)` Contract

```
async def process(data: Dict[str, Any], **kwargs) -> Dict[str, Any]
```

`process` is declared as an `@abstractmethod` ([agents/base_agent.py:41-52]()). All agents must implement it. The contract is:

- **Input:** A shared `data` dictionary (`Dict[str, Any]`) that flows through the entire pipeline.
- **Output:** The same `data` dictionary, mutated in place with new keys written by this agent.
- **Async:** All `process` implementations are `async`, allowing the orchestrator to `await` them and to run multiple pipeline instances concurrently.

The dictionary-passing pattern means agents communicate exclusively through `data`. No agent calls another agent directly — the pipeline sequencing is handled by `PaperVizProcessor`.

**Agent interaction with the shared data dict:**

```mermaid
flowchart LR
    D0["data dict (input)"]
    subgraph "BaseAgent.process(data)"
        READ["reads existing keys\n(e.g. top10_references)"]
        WRITE["writes new keys\n(e.g. target_diagram_desc0)"]
    end
    D1["data dict (output)"]
    D0 --> READ --> WRITE --> D1
```

Sources: [agents/base_agent.py]()

---

## Agent Inventory

The `agents/` directory contains eight modules. Seven implement active pipeline roles; one defines the shared base.

```mermaid
classDiagram
    class BaseAgent {
        +model_name: str
        +system_prompt: str
        +exp_config: ExpConfig
        +process(data, **kwargs)*
    }
    class RetrieverAgent
    class PlannerAgent
    class StylistAgent
    class VisualizerAgent
    class CriticAgent
    class VanillaAgent
    class PolishAgent

    BaseAgent <|-- RetrieverAgent
    BaseAgent <|-- PlannerAgent
    BaseAgent <|-- StylistAgent
    BaseAgent <|-- VisualizerAgent
    BaseAgent <|-- CriticAgent
    BaseAgent <|-- VanillaAgent
    BaseAgent <|-- PolishAgent
```

Sources: [agents/base_agent.py](), [agents/retriever_agent.py](), [agents/planner_agent.py](), [agents/stylist_agent.py](), [agents/visualizer_agent.py](), [agents/critic_agent.py](), [agents/vanilla_agent.py](), [agents/polish_agent.py]()

---

## Agent Roles at a Glance

The table below maps each agent to its file, its primary role, the keys it **reads** from `data`, and the keys it **writes** to `data`.

| Agent Class | File | Role | Key Inputs from `data` | Key Outputs to `data` |
|---|---|---|---|---|
| `RetrieverAgent` | `agents/retriever_agent.py` | Selects reference examples from the benchmark dataset | `content`, `visual_intent` | `top10_references`, `retrieved_examples` |
| `PlannerAgent` | `agents/planner_agent.py` | Generates a textual description of the target figure using retrieved references | `retrieved_examples` or `top10_references` | `target_{task}_desc0` |
| `StylistAgent` | `agents/stylist_agent.py` | Refines the planner's description to conform to NeurIPS style guidelines | `target_{task}_desc0` | `target_{task}_stylist_desc0` |
| `VisualizerAgent` | `agents/visualizer_agent.py` | Produces images from descriptions (matplotlib code for plots; direct image generation for diagrams) | `target_{task}_stylist_desc0` or critic output keys | `target_{task}_..._base64_jpg` |
| `CriticAgent` | `agents/critic_agent.py` | Reviews the current image against the description and proposes revisions | Current description + image keys | `critic_suggestions{round}`, `target_{task}_critic_desc{round}` |
| `VanillaAgent` | `agents/vanilla_agent.py` | Baseline: generates output directly without planning or refinement | `content`, `visual_intent` | `target_{task}_base64_jpg` |
| `PolishAgent` | `agents/polish_agent.py` | Applies style-guide-driven improvements to a ground-truth image | Ground truth image + style guide | `polished_{task}_base64_jpg` |

Sources: [agents/base_agent.py](), [README.md:23-30]()

---

## Pipeline Placement

The diagram below maps each agent class to its position in the full pipeline and shows the file where it is defined.

```mermaid
flowchart TD
    subgraph "agents/retriever_agent.py"
        RA["RetrieverAgent\n.process(data)"]
    end
    subgraph "agents/planner_agent.py"
        PA["PlannerAgent\n.process(data)"]
    end
    subgraph "agents/stylist_agent.py"
        SA["StylistAgent\n.process(data)"]
    end
    subgraph "agents/visualizer_agent.py"
        VA["VisualizerAgent\n.process(data)"]
    end
    subgraph "agents/critic_agent.py"
        CA["CriticAgent\n.process(data)"]
    end

    RA -->|"data[top10_references]"| PA
    PA -->|"data[target_{task}_desc0]"| SA
    SA -->|"data[target_{task}_stylist_desc0]"| VA
    VA <-->|"iterative rounds"| CA
```

`VanillaAgent` and `PolishAgent` are used in separate, non-standard flows and do not appear in this pipeline sequence.

Sources: [agents/base_agent.py](), [utils/paperviz_processor.py](), [README.md:119-124]()

---

## Detailed Agent Pages

| Page | Agent | Summary |
|---|---|---|
| [Retriever Agent](#3.1) | `RetrieverAgent` | Four retrieval modes (`auto`, `manual`, `random`, `none`), JSON parsing via `json_repair`, candidate pool from `ref.json`. |
| [Planner Agent](#3.2) | `PlannerAgent` | Multi-modal prompt construction, base64 reference image encoding, writes `target_{task}_desc0`. |
| [Stylist Agent](#3.3) | `StylistAgent` | Reads NeurIPS style guide from disk, writes `target_{task}_stylist_desc0`. |
| [Visualizer Agent](#3.4) | `VisualizerAgent` | Two generation backends (matplotlib execution vs. direct image API), scans all description keys, short-circuits on `"No changes needed."` |
| [Critic Agent](#3.5) | `CriticAgent` | Multi-modal review loop, round-indexed key schema, terminates or feeds back to `VisualizerAgent`. |
| [Vanilla Agent](#3.6) | `VanillaAgent` | Baseline single-step generation, bypasses all planning and refinement. |
| [Polish Agent](#3.7) | `PolishAgent` | Two-step style-guide-driven enhancement of ground-truth images, separate `text_model_name` and `image_model_name`. |

---

# Page: Retriever Agent

# Retriever Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/base_agent.py](agents/base_agent.py)
- [agents/retriever_agent.py](agents/retriever_agent.py)

</details>



This page documents `RetrieverAgent` — the first agent to run in the `dev_full` and `demo_full` pipeline modes. It is responsible for selecting a set of reference examples from a candidate pool to be consumed by the downstream `PlannerAgent`. For a description of how the Retriever fits into the broader pipeline and which experiment modes activate it, see [Agent Pipeline and Experiment Modes](#2.1). For details on how PlannerAgent uses the retrieved references, see [Planner Agent](#3.2).

---

## Role in the Pipeline

`RetrieverAgent` populates two keys in the shared `data` dictionary:

| Key | Type | Description |
|---|---|---|
| `top10_references` | `List[str]` | Ordered list of up to 10 reference IDs (e.g. `"ref_25"`) |
| `retrieved_examples` | `List[dict]` | Full example objects; only populated in `manual` mode |

The `PlannerAgent` reads these keys. If `retrieved_examples` is non-empty, it uses those objects directly. Otherwise it performs a lookup in `ref.json` using the IDs in `top10_references`.

---

## Class Overview

**File:** [agents/retriever_agent.py]()  
**Class:** `RetrieverAgent` extends `BaseAgent` ([agents/base_agent.py]())

**Figure: RetrieverAgent class structure**

```mermaid
classDiagram
    class BaseAgent {
        +model_name: str
        +system_prompt: str
        +exp_config: ExpConfig
        +process(data, **kwargs)*
    }

    class RetrieverAgent {
        +model_name: str
        +system_prompt: str
        +task_config: dict
        +process(data, retrieval_setting) 
        -_load_manual_references(cfg)
        -_load_random_references(cfg)
        -_retrieve_and_parse(data, cfg)
        -_parse_retrieval_result(raw_response, task_name)
    }

    BaseAgent <|-- RetrieverAgent
```

Sources: [agents/retriever_agent.py:30-60](), [agents/base_agent.py:28-52]()

---

## Initialization

At construction time, `RetrieverAgent.__init__` selects a task-specific configuration based on `exp_config.task_name`. The `model_name` is always sourced from `exp_config.model_name`.

[agents/retriever_agent.py:33-59]()

**Figure: Task-specific initialization branching**

```mermaid
flowchart TD
    INIT["RetrieverAgent.__init__"]
    TASK{{"exp_config.task_name"}}
    PLOT["system_prompt = PLOT_RETRIEVER_AGENT_SYSTEM_PROMPT\ntask_config:\n  ref_limit = None\n  target_labels = [Visual Intent, Raw Data]\n  candidate_labels = [Plot ID, Visual Intent, Raw Data]\n  candidate_type = Plot\n  output_key = top10_references\n  instruction_suffix = select Top 10 plots ..."]
    DIAG["system_prompt = DIAGRAM_RETRIEVER_AGENT_SYSTEM_PROMPT\ntask_config:\n  ref_limit = 200\n  target_labels = [Caption, Methodology section]\n  candidate_labels = [Diagram ID, Caption, Methodology section]\n  candidate_type = Diagram\n  output_key = top10_references\n  instruction_suffix = select Top 10 diagrams ..."]

    INIT --> TASK
    TASK -->|"plot"| PLOT
    TASK -->|"diagram"| DIAG
```

Sources: [agents/retriever_agent.py:33-59]()

---

## Retrieval Settings

`process(data, retrieval_setting)` accepts four `retrieval_setting` values. This is the primary control surface for the retrieval behavior.

| Setting | Description | `top10_references` | `retrieved_examples` |
|---|---|---|---|
| `none` | No retrieval; skip entirely | `[]` | `[]` |
| `manual` | Load from `agent_selected_12.json` | list of IDs | list of full example dicts |
| `random` | Uniform random sample from `ref.json` | list of IDs | `[]` |
| `auto` | Model-driven retrieval via Gemini | list of IDs | `[]` |

### Graceful Fallback

Before branching on the setting, `process` checks whether the required data files are present on disk. If they are missing, the setting silently downgrades to `"none"`:

- `auto` or `random` → falls back to `none` if `data/PaperBananaBench/{task_name}/ref.json` is not found.
- `manual` → falls back to `none` if `data/PaperBananaBench/{task_name}/agent_selected_12.json` is not found.

[agents/retriever_agent.py:76-92]()

---

## Retrieval Setting Details

### `none`

Sets both output keys to empty lists and returns immediately. No file I/O or model calls occur.

[agents/retriever_agent.py:90-93]()

---

### `manual`

Calls `_load_manual_references(cfg)`, which reads `data/PaperBananaBench/diagram/agent_selected_12.json` and takes the first 10 entries.

[agents/retriever_agent.py:115-128]()

- Returns a `(ids, examples)` tuple.
- Both `top10_references` (the IDs) and `retrieved_examples` (the full dicts) are written to `data`.
- This is the only mode where `retrieved_examples` is non-empty, enabling the `PlannerAgent` to bypass a secondary `ref.json` lookup.
- Plot manual mode is not yet implemented and returns `([], [])`.

---

### `random`

Calls `_load_random_references(cfg)`, which reads `ref.json`, extracts all IDs, and returns `random.sample(id_list, min(10, len(id_list)))`.

[agents/retriever_agent.py:131-139]()

- Only `top10_references` is populated; `retrieved_examples` remains `[]`.
- The `PlannerAgent` will look up the selected IDs in `ref.json`.

---

### `auto`

The model-driven path. Calls `_retrieve_and_parse(data, cfg)`, which:

1. Reads `ref.json` (capped at `cfg["ref_limit"]` entries — 200 for diagrams, unlimited for plots).
2. Constructs a user prompt containing the target input fields and the full candidate pool in a structured text format.
3. Calls `generation_utils.call_gemini_with_retry_async` with `max_attempts=5` and `retry_delay=30`.
4. Passes the raw text response to `_parse_retrieval_result`.

[agents/retriever_agent.py:141-177]()

**Figure: `auto` retrieval data flow**

```mermaid
sequenceDiagram
    participant P as "process()"
    participant R as "_retrieve_and_parse()"
    participant FS as "ref.json"
    participant G as "call_gemini_with_retry_async"
    participant PR as "_parse_retrieval_result()"

    P->>R: "data, cfg"
    R->>FS: "open data/PaperBananaBench/{task}/ref.json"
    FS-->>R: "candidate_pool (capped at ref_limit)"
    R->>R: "build user_prompt:\nTarget Input + Candidate Pool text"
    R->>G: "model_name, contents=[{type:text, text:user_prompt}],\nsystem_instruction=system_prompt"
    G-->>R: "response_list[0] (raw JSON string)"
    R->>PR: "raw_response, task_name"
    PR->>PR: "json_repair.loads(raw_response)"
    PR-->>R: "parsed.get('top10_diagrams') or parsed.get('top10_plots')"
    R-->>P: "list of reference ID strings"
```

Sources: [agents/retriever_agent.py:141-199]()

#### Prompt Construction

The user prompt follows this structure:

```
**Target Input**
- {target_labels[0]}: {visual_intent}
- {target_labels[1]}: {content}

**Candidate Pool**
Candidate {candidate_type} 1:
- {candidate_labels[0]}: {item['id']}
- {candidate_labels[1]}: {item['visual_intent']}
- {candidate_labels[2]}: {str(item['content'])}

Candidate {candidate_type} 2:
...

Now, based on the Target Input and the Candidate Pool, {instruction_suffix}
```

For diagrams: `target_labels = ["Caption", "Methodology section"]`, `candidate_type = "Diagram"`.  
For plots: `target_labels = ["Visual Intent", "Raw Data"]`, `candidate_type = "Plot"`.

[agents/retriever_agent.py:143-160]()

#### JSON Parsing

`_parse_retrieval_result` uses `json_repair.loads()` (not the standard `json.loads`) to handle potentially malformed model output. It then extracts the appropriate key:

| `task_name` | JSON key extracted |
|---|---|
| `diagram` | `top10_diagrams` |
| `plot` | `top10_plots` |

On any parse failure, it returns `[]` and prints a warning with the first 200 characters of the raw response.

[agents/retriever_agent.py:179-199]()

---

## System Prompts

Two system prompts are defined as module-level constants in `agents/retriever_agent.py`. They are selected at init time by the task-specific branch.

| Constant | Task | Selection Criteria Described |
|---|---|---|
| `DIAGRAM_RETRIEVER_AGENT_SYSTEM_PROMPT` | `diagram` | Match research domain + visual structure (framework, pipeline, etc.) |
| `PLOT_RETRIEVER_AGENT_SYSTEM_PROMPT` | `plot` | Match data type + plot type (bar, scatter, line, etc.) |

Both prompts instruct the model to return a strictly valid JSON object. The diagram prompt expects `{"top10_diagrams": [...]}` and the plot prompt expects `{"top10_plots": [...]}`.

[agents/retriever_agent.py:203-338]()

---

## Data Files

| File | Used By Setting | Contents |
|---|---|---|
| `data/PaperBananaBench/diagram/ref.json` | `auto`, `random` | Full candidate pool; each entry has `id`, `visual_intent`, `content` |
| `data/PaperBananaBench/plot/ref.json` | `auto`, `random` | Same schema for plots |
| `data/PaperBananaBench/diagram/agent_selected_12.json` | `manual` | Pre-curated 12 examples; first 10 are used |

For the schema of these files and more detail on the dataset, see [PaperBananaBench Dataset](#5.1).

---

## Output to Downstream Agents

**Figure: Output key routing from RetrieverAgent to PlannerAgent**

```mermaid
flowchart LR
    subgraph "RetrieverAgent.process()"
        RA_NONE["retrieval_setting=none\ntop10_references=[]\nretrieved_examples=[]"]
        RA_AUTO["retrieval_setting=auto or random\ntop10_references=[ref_1,...]\nretrieved_examples=[]"]
        RA_MANUAL["retrieval_setting=manual\ntop10_references=[ref_1,...]\nretrieved_examples=[{id,visual_intent,content}...]"]
    end

    subgraph "data dict"
        K1["data[top10_references]"]
        K2["data[retrieved_examples]"]
    end

    subgraph "PlannerAgent.process()"
        PA_FAST["Fast path:\nuse retrieved_examples directly\n(no ref.json lookup)"]
        PA_SLOW["Slow path:\nlookup top10_references in ref.json"]
    end

    RA_NONE --> K1 & K2
    RA_AUTO --> K1 & K2
    RA_MANUAL --> K1 & K2

    K2 -->|"non-empty"| PA_FAST
    K1 -->|"retrieved_examples is empty"| PA_SLOW
```

Sources: [agents/retriever_agent.py:90-113]()

The key distinction:

- **`retrieved_examples` non-empty** (only in `manual` mode): `PlannerAgent` skips a secondary file read and uses these objects directly as few-shot examples.
- **`retrieved_examples` empty** (all other modes): `PlannerAgent` re-opens `ref.json` and filters to the IDs in `top10_references`.

---

# Page: Planner Agent

# Planner Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/base_agent.py](agents/base_agent.py)
- [agents/planner_agent.py](agents/planner_agent.py)
- [agents/retriever_agent.py](agents/retriever_agent.py)

</details>



This page documents the `PlannerAgent` class defined in [agents/planner_agent.py](): its role in the pipeline, how it resolves reference examples from upstream retrieval, how it constructs a multi-modal prompt, and what it writes to the shared data dictionary.

For information about how the upstream `RetrieverAgent` selects and formats those references, see [Retriever Agent](#3.1). For how the downstream `StylistAgent` consumes the planner's output, see [Stylist Agent](#3.3). For pipeline modes that include or exclude the planner, see [Agent Pipeline and Experiment Modes](#2.1).

---

## Role in the Pipeline

`PlannerAgent` translates raw input (methodology text or tabular data) into a detailed natural-language figure description. It does this by constructing a few-shot multi-modal prompt: reference examples (text + image pairs) are prepended to the target input before the model is queried. The resulting description becomes the primary specification consumed by subsequent agents.

**Pipeline position:**

**Planner Agent – Pipeline Position**

```mermaid
flowchart LR
    RA["RetrieverAgent"] -->|"data[top10_references]\nor data[retrieved_examples]"| PA["PlannerAgent"]
    PA -->|"data[target_{task}_desc0]"| SA["StylistAgent"]
    PA -->|"data[target_{task}_desc0]"| VA["VisualizerAgent"]
```

Sources: [agents/planner_agent.py:52-119]()

---

## Initialization and Task Configuration

`PlannerAgent.__init__` branches on `exp_config.task_name` to set a task-specific `system_prompt` and a `task_config` dictionary that controls how the prompt is labelled and formatted downstream.

[agents/planner_agent.py:32-50]()

| Field in `task_config` | Diagram value | Plot value |
|---|---|---|
| `task_name` | `"diagram"` | `"plot"` |
| `content_label` | `"Methodology Section"` | `"Plot Raw Data"` |
| `visual_intent_label` | `"Diagram Caption"` | `"Visual Intent of the Desired Plot"` |
| `system_prompt` | `DIAGRAM_PLANNER_AGENT_SYSTEM_PROMPT` | `PLOT_PLANNER_AGENT_SYSTEM_PROMPT` |

The `model_name` is always taken directly from `exp_config.model_name`, overriding any value passed in `**kwargs`.

Sources: [agents/planner_agent.py:32-50]()

---

## Reference Resolution

Before building the prompt, `process()` resolves which reference examples to use. Two paths exist:

**Reference Resolution Flow**

```mermaid
flowchart TD
    START["process() called"]
    CHECK["data.get('retrieved_examples', [])"]
    FAST["Use retrieved_examples directly\n(manual retrieval fast path)"]
    SLOW["Read data['top10_references']\n(list of IDs)"]
    LOAD["Open ref.json\nBuild id_to_item lookup"]
    FILTER["Filter to matching IDs"]
    BUILD["Build content_list\n(few-shot prompt)"]

    START --> CHECK
    CHECK -->|"non-empty"| FAST
    CHECK -->|"empty"| SLOW
    FAST --> BUILD
    SLOW --> LOAD --> FILTER --> BUILD
```

- **Fast path** (`retrieved_examples` is populated): The `RetrieverAgent` already loaded full example objects into `data["retrieved_examples"]`. This happens when `retrieval_setting="manual"`.
- **Slow path** (`retrieved_examples` is empty): `process()` opens `data/PaperBananaBench/{task_name}/ref.json`, builds an `id_to_item` dictionary keyed by `item["id"]`, and filters it against the IDs in `data["top10_references"]`.

[agents/planner_agent.py:67-73]()

The ref.json file structure and the `agent_selected_12.json` manual reference file are described in [PaperBananaBench Dataset](#5.1).

Sources: [agents/planner_agent.py:67-73](), [agents/retriever_agent.py:95-109]()

---

## Prompt Construction

After resolving examples, `process()` builds a `content_list` — a list of `dict` objects alternating text and image entries — which is passed to the Gemini API.

**Few-Shot Prompt Structure**

```mermaid
sequenceDiagram
    participant P as "PlannerAgent.process()"
    participant CL as "content_list"
    participant API as "call_gemini_with_retry_async"

    loop "for each reference example"
        P->>CL: "append {type: text} — Example N header,\ncontent_label, visual_intent_label"
        P->>CL: "append {type: image, image_base64: ...} — reference image bytes\nread from work_dir/data/PaperBananaBench/{task}/{path_to_gt_image}"
    end

    P->>CL: "append {type: text} — target content and visual_intent\n+ final instruction"
    P->>API: "model_name, content_list, GenerateContentConfig"
    API-->>P: "response_list"
    P->>P: "write data['target_{task}_desc0'] = response_list[0]"
```

Reference images are loaded by opening the file at `exp_config.work_dir / "data/PaperBananaBench/{task_name}" / item["path_to_gt_image"]` and encoding with `base64.b64encode`. [agents/planner_agent.py:87-91]()

The final text block appended to `content_list` has the form:

```
Now, based on the following {content_label.lower()} and {visual_intent_label.lower()},
provide a detailed description for the figure to be generated.
{content_label}: {content}
{visual_intent_label}: {description}
Detailed description of the target figure to be generated[:
```

For diagram tasks, the string `(do not include figure titles)` is appended before the trailing colon. [agents/planner_agent.py:94-99]()

Sources: [agents/planner_agent.py:75-101]()

---

## LLM Call Parameters

`process()` calls `generation_utils.call_gemini_with_retry_async` with the following configuration:

| Parameter | Value |
|---|---|
| `model_name` | `exp_config.model_name` |
| `system_instruction` | Task-specific system prompt |
| `temperature` | `exp_config.temperature` |
| `candidate_count` | `1` |
| `max_output_tokens` | `50000` |
| `max_attempts` | `5` |
| `retry_delay` | `5` seconds |

[agents/planner_agent.py:103-114]()

The response list is iterated with `enumerate`, so if `candidate_count` were ever increased, multiple description keys (`desc0`, `desc1`, ...) would be written. In the current configuration only `desc0` is produced.

Sources: [agents/planner_agent.py:103-117]()

---

## Output: Data Dictionary Key

`process()` writes the model response to:

```
data[f"target_{cfg['task_name']}_desc{idx}"]
```

In practice this resolves to `data["target_diagram_desc0"]` or `data["target_plot_desc0"]`. The `StylistAgent` reads this key to produce `target_{task}_stylist_desc0`, and in modes without a stylist the `VisualizerAgent` reads it directly.

[agents/planner_agent.py:116-117]()

Sources: [agents/planner_agent.py:116-117]()

---

## System Prompts

Two system prompts are defined at module level in [agents/planner_agent.py:124-140]().

### `DIAGRAM_PLANNER_AGENT_SYSTEM_PROMPT`

[agents/planner_agent.py:124-131]()

Instructs the model to produce a detailed description covering:
- Semantic elements: each component, its connections, and layout
- Formal elements: background style (white or light pastel), colors, line thickness, icon styles

### `PLOT_PLANNER_AGENT_SYSTEM_PROMPT`

[agents/planner_agent.py:133-140]()

Instructs the model to produce a description covering:
- Content fidelity: exact variable-to-channel mappings (x, y, hue), every data point enumerated explicitly
- Aesthetic detail: HEX color codes, font sizes for all labels, line widths, marker dimensions, legend placement, grid styles

The emphasis on explicit data enumeration in the plot prompt is intentional: it reduces the chance of data hallucination when the `VisualizerAgent` generates matplotlib code.

Sources: [agents/planner_agent.py:124-140]()

---

## Code Entity Map

The diagram below maps the principal data-flow variables and code symbols in `PlannerAgent` to their roles.

**PlannerAgent – Code Entity Map**

```mermaid
flowchart TD
    subgraph "agents/planner_agent.py"
        PA["PlannerAgent"]
        INIT["__init__\nsets model_name, system_prompt, task_config"]
        PROC["process(data)"]
        CL["content_list\nList[Dict]"]
        RESP["response_list\nList[str]"]

        PA --> INIT
        PA --> PROC
        PROC --> CL
        CL --> RESP
    end

    subgraph "Data Dict Keys (input)"
        RE["data['retrieved_examples']\nList[Dict] — manual fast path"]
        T10["data['top10_references']\nList[str] — IDs"]
        CO["data['content']\nstr or dict"]
        VI["data['visual_intent']\nstr"]
    end

    subgraph "Data Dict Keys (output)"
        OUT["data['target_{task}_desc0']\nstr — figure description"]
    end

    subgraph "External Resources"
        REFJSON["data/PaperBananaBench/{task}/ref.json"]
        IMGS["data/PaperBananaBench/{task}/{path_to_gt_image}"]
        GENUTIL["generation_utils.call_gemini_with_retry_async"]
    end

    subgraph "Config"
        EXPCFG["ExpConfig\n.model_name\n.temperature\n.work_dir"]
        TASKCFG["task_config\ntask_name, content_label, visual_intent_label"]
    end

    RE --> PROC
    T10 --> PROC
    CO --> PROC
    VI --> PROC
    PROC --> OUT
    PROC --> GENUTIL
    REFJSON --> PROC
    IMGS --> PROC
    EXPCFG --> INIT
    INIT --> TASKCFG
    TASKCFG --> PROC
```

Sources: [agents/planner_agent.py:29-119](), [agents/base_agent.py:28-52]()

---

# Page: Stylist Agent

# Stylist Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/base_agent.py](agents/base_agent.py)
- [agents/stylist_agent.py](agents/stylist_agent.py)
- [style_guides/neurips2025_diagram_style_guide.md](style_guides/neurips2025_diagram_style_guide.md)
- [style_guides/neurips2025_plot_style_guide.md](style_guides/neurips2025_plot_style_guide.md)

</details>



The Stylist Agent is the third stage in the multi-agent pipeline. It receives the preliminary visual description produced by the Planner Agent and enriches it with specific aesthetic details drawn from a task-appropriate NeurIPS 2025 style guide. The result is a more detailed, publication-ready description that is then handed off to the Visualizer Agent for rendering.

This page covers the `StylistAgent` class, its initialization-time task branching, the prompt it constructs, the style guides it reads, and the data key it writes. For background on how PlannerAgent produces the input this agent consumes, see [3.2](#3.2). For how the Visualizer Agent uses the output, see [3.4](#3.4). For the style guides themselves, see [5.2](#5.2).

---

## Role in the Pipeline

The Stylist Agent is active in three experiment modes: `dev_planner_stylist`, `dev_full`, and `demo_full`. It sits between the Planner Agent and the Visualizer Agent.

**Pipeline position diagram:**

```mermaid
flowchart LR
    PA["PlannerAgent\nwrites target_{task}_desc0"]
    SA["StylistAgent\nreads target_{task}_desc0\nwrites target_{task}_stylist_desc0"]
    VA["VisualizerAgent\nreads target_{task}_stylist_desc0"]

    PA --> SA --> VA
```

Sources: [agents/stylist_agent.py:52-93]()

---

## Class Overview

`StylistAgent` extends `BaseAgent` from [agents/base_agent.py]() and follows the standard constructor signature `(model_name, system_prompt, exp_config)`. All task-specific branching is resolved at initialization time.

**Class and method structure:**

```mermaid
classDiagram
    class BaseAgent {
        +model_name: str
        +system_prompt: str
        +exp_config: ExpConfig
        +process(data)* Dict
    }

    class StylistAgent {
        +model_name: str
        +system_prompt: str
        +task_config: dict
        +__init__(**kwargs)
        +process(data) Dict
    }

    BaseAgent <|-- StylistAgent
```

Sources: [agents/base_agent.py:28-52](), [agents/stylist_agent.py:31-93]()

---

## Initialization: Task-Mode Branching

The constructor performs a one-time branch on `exp_config.task_name`. Based on the task, it sets two properties: the `system_prompt` (a module-level constant string) and the `task_config` dictionary, which carries context label names used in prompt construction.

[agents/stylist_agent.py:34-50]()

| `task_name` | `system_prompt` constant | `context_labels[0]` | `context_labels[1]` |
|---|---|---|---|
| `"plot"` | `PLOT_STYLIST_AGENT_SYSTEM_PROMPT` | `"Raw Data"` | `"Visual Intent of the Desired Plot"` |
| `"diagram"` (default) | `DIAGRAM_STYLIST_AGENT_SYSTEM_PROMPT` | `"Methodology Section"` | `"Diagram Caption"` |

The `model_name` is always taken from `exp_config.model_name`, overriding any value passed via `**kwargs`.

Sources: [agents/stylist_agent.py:34-50]()

---

## `process(data)` Method

**Data dictionary keys consumed and produced:**

```mermaid
flowchart TD
    subgraph "data dict (inputs)"
        IN1["data[\"target_{task}_desc0\"]\n(from PlannerAgent)"]
        IN2["data[\"content\"]\n(raw paper content or plot data)"]
        IN3["data[\"visual_intent\"]\n(user-defined intent)"]
    end

    subgraph "StylistAgent.process(data)"
        DISK["style_guides/neurips2025_{task}_style_guide.md\n(read from disk at call time)"]
        PROMPT["user_prompt assembly"]
        LLM["call_gemini_with_retry_async()"]
    end

    subgraph "data dict (outputs)"
        OUT["data[\"target_{task}_stylist_desc0\"]"]
    end

    IN1 --> PROMPT
    IN2 --> PROMPT
    IN3 --> PROMPT
    DISK --> PROMPT
    PROMPT --> LLM --> OUT
```

Sources: [agents/stylist_agent.py:52-93]()

### Step-by-Step Execution

1. **Resolve keys.** The input key `target_{task}_desc0` and output key `target_{task}_stylist_desc0` are derived from `task_config["task_name"]` at runtime.

2. **Read the style guide from disk.** The file is opened fresh on every call from `self.exp_config.work_dir / f"style_guides/neurips2025_{task_name}_style_guide.md"`. This is not cached; it is always read at invocation time. [agents/stylist_agent.py:65-67]()

3. **Assemble the user prompt.** The prompt is built as a concatenation of four components: [agents/stylist_agent.py:68-73]()

    | Prompt segment | Source |
    |---|---|
    | `Detailed Description: ...` | `data["target_{task}_desc0"]` |
    | `Style Guidelines: ...` | Content of `neurips2025_{task}_style_guide.md` |
    | `{context_labels[0]}: ...` | `data["content"]` (serialized to JSON if dict/list) |
    | `{context_labels[1]}: ...` | `data["visual_intent"]` |

4. **Call the LLM.** `generation_utils.call_gemini_with_retry_async` is called with `candidate_count=1`, `max_output_tokens=50000`, `max_attempts=5`, and `retry_delay=5`. [agents/stylist_agent.py:77-89]()

5. **Write output.** The first element of the response list is stored at `data[output_desc_key]`. [agents/stylist_agent.py:91]()

---

## System Prompts

Both system prompts are defined as module-level string constants in [agents/stylist_agent.py]().

### `DIAGRAM_STYLIST_AGENT_SYSTEM_PROMPT`

[agents/stylist_agent.py:96-120]()

The agent's declared role is **Lead Visual Designer for top-tier AI conferences**. Its core mandate is **aesthetic refinement only** — it must not change the semantic content or logical structure produced by the Planner Agent. The five key behavioral rules are:

| Rule | Description |
|---|---|
| Preserve Semantic Content | Do not alter logic, structure, or wording beyond simplification. |
| Preserve High-Quality Aesthetics | If the input description already implies high-quality visuals, keep it; only intervene where necessary. |
| Respect Diversity | Domain-specific styles (e.g., illustrative agent diagrams) should be kept if appropriate. |
| Enrich Details | Add specific visual attributes (colors, fonts, shapes) from the style guide when the input is plain. |
| Handle Icons with Care | Icons with technical semantic meaning (e.g., snowflake = frozen, flame = trainable) should not be changed without verifying intent in the methodology section. |

### `PLOT_STYLIST_AGENT_SYSTEM_PROMPT`

[agents/stylist_agent.py:122-144]()

The plot variant has a narrower set of rules, focused on three points:

| Rule | Description |
|---|---|
| Enrich Details | Specify visual attributes (colors, fonts, line styles) from NeurIPS plot guidelines. |
| Preserve Content | Do not alter quantitative results or chart logic. |
| Context Awareness | Use `Raw Data` and `Visual Intent` to ensure the chosen style supports the data emphasis. |

Both prompts instruct the model to **output only the refined description** — no conversational text or explanations.

---

## Style Guide Files

The style guides consumed by this agent reside in the `style_guides/` directory. The exact file path is constructed dynamically at call time:

```
{exp_config.work_dir}/style_guides/neurips2025_{task_name}_style_guide.md
```

| File | Used when `task_name` is |
|---|---|
| `style_guides/neurips2025_diagram_style_guide.md` | `"diagram"` |
| `style_guides/neurips2025_plot_style_guide.md` | `"plot"` |

**Summary of what each style guide prescribes:**

**Diagram style guide** ([style_guides/neurips2025_diagram_style_guide.md]()) covers:
- Background fills: light pastels (`#F5F5DC`, `#E6F3FF`, `#E0F2F1`, `#F3E5F5`) or white with dashed borders
- Shape conventions: rounded rectangles for processes, 3D cuboids for tensors, cylinders for databases
- Line semantics: solid for data flow, dashed for auxiliary/gradient flow
- Typography: sans-serif for labels, serif/italic for math variables
- Domain-specific styles for agent, computer vision, and theoretical papers

**Plot style guide** ([style_guides/neurips2025_plot_style_guide.md]()) covers:
- Color palettes: soft pastels or muted earth tones; Viridis/Magma for heatmaps; avoid Jet/Rainbow
- Axes: light dashed grid lines, optional open-spine look
- Type-specific rules for bar charts, line charts, scatter plots, heatmaps, and radar charts
- Accessibility: combine color with patterns/shapes for colorblind readers

For full details on these files and how they were generated, see [5.2](#5.2).

---

## Output Key Schema

The single key written to the `data` dict follows this naming convention:

```
target_{task_name}_stylist_desc0
```

| `task_name` | Output key |
|---|---|
| `"diagram"` | `target_diagram_stylist_desc0` |
| `"plot"` | `target_plot_stylist_desc0` |

The `0` suffix is consistent with the index-0 convention used throughout the pipeline (Planner produces `desc0`, Stylist produces `stylist_desc0`, and subsequent Critic rounds produce `critic_desc{round_idx}`). The Visualizer Agent scans for all unprocessed description keys, including `stylist_desc0`, to decide which images to render.

Sources: [agents/stylist_agent.py:60-61](), [agents/stylist_agent.py:91]()

---

# Page: Visualizer Agent

# Visualizer Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/base_agent.py](agents/base_agent.py)
- [agents/visualizer_agent.py](agents/visualizer_agent.py)

</details>



The Visualizer Agent is the image-production step in the PaperVizAgent pipeline. It reads textual descriptions produced by earlier agents (Planner, Stylist, or Critic) and converts them into JPEG images stored as base64 strings in the shared data dictionary. For **plot** tasks it generates Python/matplotlib code and executes it; for **diagram** tasks it calls an image-generation model directly.

For background on how descriptions are produced before reaching this agent, see the Planner Agent ([3.2](#3.2)) and Stylist Agent ([3.3](#3.3)). For the iterative feedback loop that drives the Critic-Visualizer cycle, see the Agent Pipeline and Experiment Modes page ([2.1](#2.1)).

---

## Source Location

All logic lives in [agents/visualizer_agent.py]().

| Symbol | Kind | Role |
|---|---|---|
| `VisualizerAgent` | class | Main agent; extends `BaseAgent` |
| `_execute_plot_code_worker` | module-level function | Runs generated matplotlib code inside a worker process |
| `DIAGRAM_VISUALIZER_AGENT_SYSTEM_PROMPT` | constant | System prompt for diagram image generation |
| `PLOT_VISUALIZER_AGENT_SYSTEM_PROMPT` | constant | System prompt for plot code generation |

Sources: [agents/visualizer_agent.py:1-229]()

---

## Task-Mode Branching at Initialization

`VisualizerAgent.__init__` inspects `exp_config.task_name` and sets three internal attributes based on the task type. This determines everything that happens later in `process()`.

**Diagram: Constructor Flow**

```mermaid
flowchart TD
    INIT["VisualizerAgent.__init__"]
    CHECK{"\"plot\" in\nexp_config.task_name?"}
    
    subgraph PLOT["Plot mode"]
        PM["model_name = exp_config.model_name\n(text model)"]
        PP["system_prompt =\nPLOT_VISUALIZER_AGENT_SYSTEM_PROMPT"]
        PE["process_executor =\nProcessPoolExecutor(max_workers=32)"]
        PC["task_config:\n  use_image_generation=False\n  prompt_template: matplotlib code request"]
    end
    
    subgraph DIAGRAM["Diagram mode"]
        DM["model_name = exp_config.image_model_name\n(image model)"]
        DP["system_prompt =\nDIAGRAM_VISUALIZER_AGENT_SYSTEM_PROMPT"]
        DE["process_executor = None"]
        DC["task_config:\n  use_image_generation=True\n  prompt_template: render image request"]
    end
    
    INIT --> CHECK
    CHECK -->|"yes"| PLOT
    CHECK -->|"no"| DIAGRAM
```

Sources: [agents/visualizer_agent.py:66-101]()

The two `task_config` dictionaries (one per mode) summarize the runtime behavior:

| Field | Plot task | Diagram task |
|---|---|---|
| `task_name` | `"plot"` | `"diagram"` |
| `use_image_generation` | `False` | `True` |
| `model_name` | `exp_config.model_name` | `exp_config.image_model_name` |
| `process_executor` | `ProcessPoolExecutor(max_workers=32)` | `None` |
| `prompt_template` | matplotlib code generation request | image render request |
| `max_output_tokens` | 50 000 | 50 000 |

Sources: [agents/visualizer_agent.py:70-100]()

---

## The `process()` Method

`VisualizerAgent.process(data)` is the single entry point. It performs two logical phases:

1. **Key discovery** – find every description key in `data` that lacks a corresponding `_base64_jpg` output.
2. **Image production** – for each discovered key, call the appropriate backend and write the result back into `data`.

**Diagram: `process()` control flow**

```mermaid
flowchart TD
    START["process(data)"]
    
    SCAN1["Scan planner/stylist keys:\ntarget_{task}_desc0\ntarget_{task}_stylist_desc0"]
    SCAN2["Scan critic rounds 0–2:\ntarget_{task}_critic_desc{round_idx}"]
    
    NOCRIT{"critic_suggestions ==\n'No changes needed.'\nAND round_idx > 0?"}
    REUSE["Reuse base64 from\nprev round:\ndata[key_base64_jpg] = data[prev_key_base64_jpg]"]
    
    QUEUE["desc_keys_to_process list"]
    
    LOOP["For each desc_key in list"]
    BUILD["Build prompt_text\nfrom prompt_template"]
    
    IMGGEN{"cfg[use_image_generation]?"}
    
    subgraph DIAGPATH["Diagram path"]
        GEMINI{"'gemini' in\nmodel_name?"}
        CGEM["call_gemini_with_retry_async\n(response_modalities=IMAGE)"]
        CGPT["call_openai_image_generation_with_retry_async"]
        CONV["image_utils.convert_png_b64_to_jpg_b64"]
        WJPG["data[desc_key_base64_jpg] = jpg"]
    end
    
    subgraph PLOTPATH["Plot path"]
        CCODE["call_gemini_with_retry_async\n(text model, code output)"]
        EXEC["loop.run_in_executor\n(_execute_plot_code_worker)"]
        WCODE["data[desc_key_code] = raw_code"]
        WJPG2["data[desc_key_base64_jpg] = jpg"]
    end
    
    START --> SCAN1 --> SCAN2
    SCAN2 --> NOCRIT
    NOCRIT -->|"yes"| REUSE
    NOCRIT -->|"no"| QUEUE
    SCAN1 --> QUEUE
    REUSE -.->|"continue"| SCAN2
    
    QUEUE --> LOOP --> BUILD --> IMGGEN
    IMGGEN -->|"True"| DIAGPATH
    IMGGEN -->|"False"| PLOTPATH
    
    GEMINI -->|"yes"| CGEM --> CONV --> WJPG
    GEMINI -->|"no (gpt-image)"| CGPT --> CONV --> WJPG
    
    CCODE --> EXEC --> WCODE --> WJPG2
```

Sources: [agents/visualizer_agent.py:106-218]()

---

## Key Discovery and Scanning Logic

The agent scans a fixed set of data-dictionary key patterns. For a given `task_name` the keys checked (in order) are:

| Priority | Key pattern | Written by |
|---|---|---|
| 1 | `target_{task}_desc0` | `PlannerAgent` |
| 2 | `target_{task}_stylist_desc0` | `StylistAgent` |
| 3 | `target_{task}_critic_desc0` | `CriticAgent` round 0 |
| 4 | `target_{task}_critic_desc1` | `CriticAgent` round 1 |
| 5 | `target_{task}_critic_desc2` | `CriticAgent` round 2 |

A key is added to `desc_keys_to_process` only when:
- The description key **exists** in `data`, **and**
- The corresponding `{key}_base64_jpg` key does **not yet** exist in `data`.

This makes `process()` safe to call multiple times across the Visualizer-Critic loop; each invocation produces only the images that are still missing.

Sources: [agents/visualizer_agent.py:114-136]()

---

## Short-Circuit Logic for "No Changes Needed"

When the Critic determines no further changes are required, it writes `"No changes needed."` into `data["target_{task}_critic_suggestions{round_idx}"]`. The Visualizer detects this condition and **reuses the previous round's base64** instead of calling the generation API again.

The short-circuit fires when **both** conditions hold:
- `critic_suggestions.strip() == "No changes needed."`
- `round_idx > 0` (round 0 always generates a fresh image)

```
prev_base64_key = f"target_{task}_critic_desc{round_idx - 1}_base64_jpg"
data[f"{key}_base64_jpg"] = data[prev_base64_key]
```

Sources: [agents/visualizer_agent.py:125-134]()

---

## Image Generation: Diagram Path

For diagrams, `use_image_generation=True`. The agent selects the backend based on `model_name`:

| `model_name` contains | Backend called |
|---|---|
| `"gemini"` | `generation_utils.call_gemini_with_retry_async` with `response_modalities=["IMAGE"]` and an `ImageConfig` (aspect ratio from `data["additional_info"]["rounded_ratio"]`, size `"1k"`) |
| `"gpt-image"` | `generation_utils.call_openai_image_generation_with_retry_async` with fixed `size="1536x1024"`, `quality="high"`, `output_format="png"` |

The PNG response is converted to JPEG via `image_utils.convert_png_b64_to_jpg_b64` (called inside `asyncio.to_thread` to avoid blocking the event loop), then stored as `data[f"{desc_key}_base64_jpg"]`.

Sources: [agents/visualizer_agent.py:152-201]()

---

## Code Execution: Plot Path

For plots, `use_image_generation=False`. The agent uses the configured text model to produce Python/matplotlib code, then executes that code in an isolated worker process.

**Diagram: Plot generation pipeline**

```mermaid
sequenceDiagram
    participant VA as "VisualizerAgent.process()"
    participant GEMINI as "call_gemini_with_retry_async\n(text model)"
    participant EXEC as "ProcessPoolExecutor\n(_execute_plot_code_worker)"
    participant DATA as "data dict"

    VA->>GEMINI: "prompt: matplotlib code request + desc"
    GEMINI-->>VA: "raw_code (Python string)"
    VA->>DATA: "data[desc_key_code] = raw_code"
    VA->>EXEC: "loop.run_in_executor(executor, worker, raw_code)"
    EXEC->>EXEC: "regex-extract ```python block"
    EXEC->>EXEC: "plt.switch_backend('Agg')"
    EXEC->>EXEC: "exec(code_clean, {})"
    EXEC->>EXEC: "plt.savefig(buf, format='jpeg', dpi=300)"
    EXEC-->>VA: "base64-encoded JPEG string"
    VA->>DATA: "data[desc_key_base64_jpg] = base64_jpg"
```

Sources: [agents/visualizer_agent.py:30-60](), [agents/visualizer_agent.py:138-217]()

### `_execute_plot_code_worker` Details

This is a **module-level** (non-method) function so that `ProcessPoolExecutor` can pickle it. It:

1. Extracts a fenced ` ```python ``` ` block from the code string, or uses the raw string if no fence is found.
2. Resets the matplotlib state (`plt.switch_backend("Agg")`, `plt.close("all")`, `plt.rcdefaults()`).
3. Calls `exec(code_clean, {})` in an isolated namespace.
4. Saves the resulting figure to a `BytesIO` buffer as JPEG at 300 DPI.
5. Returns the base64-encoded bytes, or `None` on any exception.

Sources: [agents/visualizer_agent.py:30-60]()

---

## Output Key Schema

After `process()` completes, the following keys are written into `data` for each successfully processed description:

| Key | Content | Both tasks? |
|---|---|---|
| `target_{task}_desc0_base64_jpg` | JPEG of planner description | Yes |
| `target_{task}_stylist_desc0_base64_jpg` | JPEG of stylist-refined description | Yes (if Stylist ran) |
| `target_{task}_critic_desc{n}_base64_jpg` | JPEG of critic-revised description at round `n` | Yes (if Critic ran) |
| `target_{task}_desc0_code` | Raw matplotlib code string | Plot only |
| `target_{task}_stylist_desc0_code` | Raw matplotlib code string | Plot only |
| `target_{task}_critic_desc{n}_code` | Raw matplotlib code string | Plot only |

---

## Resource Management

The `ProcessPoolExecutor` is created once in `__init__` (32 workers) and shut down in `__del__`. If `process_executor` is somehow `None` when executing plot code, the agent creates a temporary 4-worker executor as a fallback with a warning.

For diagram tasks `process_executor` is `None` and no cleanup is needed.

Sources: [agents/visualizer_agent.py:102-104](), [agents/visualizer_agent.py:206-208]()

---

# Page: Critic Agent

# Critic Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/base_agent.py](agents/base_agent.py)
- [agents/critic_agent.py](agents/critic_agent.py)

</details>



This page documents the `CriticAgent` class in `agents/critic_agent.py`. It covers how the agent selects its input description and image per round, how it assembles the multi-modal prompt, how it parses the model response, and what keys it writes back to the shared `data` dictionary.

For the surrounding loop that invokes `CriticAgent` repeatedly and decides when to stop, see the Agent Pipeline documentation at [2.1](#2.1). For how `VisualizerAgent` reads the critic output and regenerates an image, see [3.4](#3.4).

---

## Role in the Pipeline

`CriticAgent` performs iterative quality review of a generated figure. On each call it receives the current image and its associated description, evaluates them against the original source material, and writes back a critique plus a revised description. `VisualizerAgent` then uses the revised description to regenerate the image. This loop repeats up to `max_critic_rounds` times.

**Pipeline modes that include `CriticAgent`:**

| `exp_mode` | Agents active before critic |
|---|---|
| `dev_planner_critic` | PlannerAgent → VisualizerAgent |
| `demo_planner_critic` | PlannerAgent → VisualizerAgent |
| `dev_full` | RetrieverAgent → PlannerAgent → StylistAgent → VisualizerAgent |
| `demo_full` | RetrieverAgent → PlannerAgent → StylistAgent → VisualizerAgent |

Sources: `agents/critic_agent.py:30-149`

---

## Initialization and Task Branching

`CriticAgent.__init__` reads `exp_config.task_name` and sets two task-specific attributes:

| Attribute | `task_name == "plot"` | `task_name == "diagram"` |
|---|---|---|
| `self.system_prompt` | `PLOT_CRITIC_AGENT_SYSTEM_PROMPT` | `DIAGRAM_CRITIC_AGENT_SYSTEM_PROMPT` |
| `task_config["task_name"]` | `"plot"` | `"diagram"` |
| `task_config["critique_target"]` | `"Target Plot for Critique:"` | `"Target Diagram for Critique:"` |
| `task_config["context_labels"]` | `["Raw Data", "Visual Intent"]` | `["Methodology Section", "Figure Caption"]` |

The model name is always taken from `exp_config.model_name`, overriding any value passed via `kwargs`.

Sources: `agents/critic_agent.py:33-51`

---

## Input Key Selection by Round

The `process()` method signature is:

```python
async def process(self, data: Dict[str, Any], source: str = "stylist") -> Dict[str, Any]
```

The `source` parameter controls which pipeline stage feeds round 0. For all subsequent rounds the source is always the previous critic output.

**Round 0 input key selection diagram:**

```mermaid
flowchart TD
    R0["round_idx == 0?"]
    R0 -->|"Yes"| SRC["source parameter"]
    SRC -->|"'stylist'"| SK["desc_key = target_{task}_stylist_desc0\nbase64_key = target_{task}_stylist_desc0_base64_jpg"]
    SRC -->|"'planner'"| PK["desc_key = target_{task}_desc0\nbase64_key = target_{task}_desc0_base64_jpg"]
    SRC -->|"other"| ERR["ValueError"]
    R0 -->|"No (round_idx > 0)"| PREV["desc_key = target_{task}_critic_desc{round_idx-1}\nbase64_key = target_{task}_critic_desc{round_idx-1}_base64_jpg"]
```

Sources: `agents/critic_agent.py:67-87`

The `current_critic_round` key in `data` is set by `PaperVizProcessor` before each call and increments with each iteration.

---

## Multi-Modal Content Assembly

After resolving the description and image keys, the agent builds `content_list`, a sequence of typed content blocks sent to the Gemini API.

**Content list construction diagram:**

```mermaid
flowchart TD
    START["content_list = []"]
    START --> T1["Append text block:\ncritique_target label"]
    T1 --> IMGCHK{"image_base64 valid?\n(len > 100)"}
    IMGCHK -->|"Yes"| IMGBLK["Append image block:\ntype=image, media_type=image/jpeg,\nsource.type=base64"]
    IMGCHK -->|"No"| TXTNOTICE["Append text block:\nSYSTEM NOTICE about invalid code"]
    IMGBLK --> T2["Append text block:\nDetailed Description + context_labels[0] + context_labels[1]"]
    TXTNOTICE --> T2
```

The final text block concatenates:
- `Detailed Description: {detailed_description}` — the resolved description
- `{context_labels[0]}: {content}` — raw paper content (serialized to JSON string if dict/list)
- `{context_labels[1]}: {visual_intent}` — the visual intent string

Sources: `agents/critic_agent.py:89-114`

---

## LLM Call and Response Parsing

The assembled `content_list` is sent to `generation_utils.call_gemini_with_retry_async` with up to 5 attempts and a 5-second retry delay.

```python
response_list = await generation_utils.call_gemini_with_retry_async(
    model_name=self.model_name,
    contents=content_list,
    config=types.GenerateContentConfig(
        system_instruction=self.system_prompt,
        temperature=self.exp_config.temperature,
        candidate_count=1,
        max_output_tokens=50000,
    ),
    max_attempts=5,
    retry_delay=5,
)
```

The model is instructed to respond in JSON with exactly two keys. The response is cleaned of markdown fences and parsed via `json_repair.loads`:

| JSON key | Fallback if missing |
|---|---|
| `critic_suggestions` | `"No changes needed."` |
| `revised_description` | `"No changes needed."` |

Sources: `agents/critic_agent.py:116-148`

---

## Data Dictionary Writes

After parsing, two keys are written per round:

| Key written | Value |
|---|---|
| `target_{task}_critic_suggestions{round_idx}` | `critic_suggestions` string |
| `target_{task}_critic_desc{round_idx}` | `revised_description` string |

**Early-exit behavior:** If `revised_description.strip() == "No changes needed."`, the agent overwrites `target_{task}_critic_desc{round_idx}` with the *input* `detailed_description` (i.e., the value from the current round's source key). This ensures `VisualizerAgent` has a valid, unchanged description to work from rather than the sentinel string.

Sources: `agents/critic_agent.py:140-148`

---

## Full Round Data Flow

**Diagram: data dict keys across critic rounds (diagram task shown)**

```mermaid
sequenceDiagram
    participant V as "VisualizerAgent"
    participant C as "CriticAgent"
    participant D as "data dict"

    Note over D: "After StylistAgent:\ntarget_diagram_stylist_desc0\ntarget_diagram_stylist_desc0_base64_jpg"

    V->>D: "writes target_diagram_stylist_desc0_base64_jpg"
    Note over C: "round_idx=0, source='stylist'"
    C->>D: "reads target_diagram_stylist_desc0 + _base64_jpg"
    C->>D: "writes target_diagram_critic_suggestions0\ntarget_diagram_critic_desc0"

    V->>D: "reads target_diagram_critic_desc0\nwrites target_diagram_critic_desc0_base64_jpg"
    Note over C: "round_idx=1"
    C->>D: "reads target_diagram_critic_desc0 + _base64_jpg"
    C->>D: "writes target_diagram_critic_suggestions1\ntarget_diagram_critic_desc1"

    Note over C,D: "Loop continues up to max_critic_rounds"
```

Sources: `agents/critic_agent.py:67-149`

---

## System Prompts

Both prompts share a common output schema but differ in their critique rules.

### Diagram Critic (`DIAGRAM_CRITIC_AGENT_SYSTEM_PROMPT`)

Role: *Lead Visual Designer for top-tier AI conferences.*

Critique dimensions:

| Dimension | Details |
|---|---|
| **Fidelity & Alignment** | Must match Methodology Section and Figure Caption; no hallucinated content |
| **Text QA** | Typos, nonsensical labels, unclear text |
| **Validation of Examples** | Factual correctness of molecular formulas, math expressions, attention maps |
| **Caption Exclusion** | Caption text must not appear inside the image |
| **Clarity & Readability** | Flow, layout, clutter |
| **Legend Management** | Remove redundant text-based legends |

Sources: `agents/critic_agent.py:152-191`

### Plot Critic (`PLOT_CRITIC_AGENT_SYSTEM_PROMPT`)

Same role; different critique rules:

| Dimension | Details |
|---|---|
| **Data Fidelity & Alignment** | All data points from Raw Data must be exact; no hallucinated values |
| **Text QA** | Axis labels, legend entries, annotations |
| **Validation of Values** | Numerical correctness, axis scales |
| **Caption Exclusion** | Same as diagram rule |
| **Clarity & Readability** | Plot type, axis labeling, legend |
| **Overlap & Layout** | Text obscured by hatching, grid lines, pie slice labels |
| **Legend Management** | Remove redundant text-based legends |
| **Invalid Plot Handling** | If image is a SYSTEM NOTICE, simplify the description to fix code generation failures |

The plot prompt includes a third critique category ("Handling Generation Failures") not present in the diagram prompt. This handles the case where `VisualizerAgent` failed to execute the generated matplotlib code.

Sources: `agents/critic_agent.py:193-235`

---

## Expected JSON Output Schema

Both system prompts instruct the model to produce:

```json
{
    "critic_suggestions": "...",
    "revised_description": "..."
}
```

If the figure is acceptable, both fields should contain exactly `"No changes needed."`. The `CriticAgent` checks only `revised_description` for this sentinel; `critic_suggestions` is written to `data` as-is regardless.

Sources: `agents/critic_agent.py:140-148`, `agents/critic_agent.py:183-191`, `agents/critic_agent.py:227-235`

---

## Class and Key Reference

**Class hierarchy:**

```mermaid
classDiagram
    class BaseAgent {
        +model_name: str
        +system_prompt: str
        +exp_config: ExpConfig
        +process(data, **kwargs)*
    }
    class CriticAgent {
        +task_config: dict
        +process(data, source='stylist')
    }
    BaseAgent <|-- CriticAgent
```

**Key data dictionary keys read and written:**

```mermaid
flowchart LR
    subgraph "Reads (round 0, source=stylist)"
        R1["target_{task}_stylist_desc0"]
        R2["target_{task}_stylist_desc0_base64_jpg"]
    end
    subgraph "Reads (round 0, source=planner)"
        R3["target_{task}_desc0"]
        R4["target_{task}_desc0_base64_jpg"]
    end
    subgraph "Reads (round N>0)"
        R5["target_{task}_critic_desc{N-1}"]
        R6["target_{task}_critic_desc{N-1}_base64_jpg"]
    end
    subgraph "Writes"
        W1["target_{task}_critic_suggestions{N}"]
        W2["target_{task}_critic_desc{N}"]
    end
    R1 & R2 & R3 & R4 & R5 & R6 --> CA["CriticAgent.process()"]
    CA --> W1 & W2
```

Sources: `agents/critic_agent.py:30-149`, `agents/base_agent.py:28-52`

---

# Page: Vanilla Agent

# Vanilla Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/base_agent.py](agents/base_agent.py)
- [agents/vanilla_agent.py](agents/vanilla_agent.py)

</details>



This page documents `VanillaAgent`, the baseline agent used in `exp_mode: vanilla`. It bypasses the multi-agent planning, styling, and critique pipeline to produce output in a single LLM call directly from the raw inputs. For details on the full pipeline agents (Planner, Stylist, Visualizer, Critic), see the [Agents overview](#3) and [Agent Pipeline and Experiment Modes](#2.1).

---

## Purpose

`VanillaAgent` is a single-step baseline that takes the same input data as the full pipeline but skips intermediate planning and refinement stages. Its outputs are stored under the key `vanilla_{task}_base64_jpg` in the shared `data` dict, rather than the multi-stage keys produced by `VisualizerAgent`.

**It is used exclusively when `exp_mode` is set to `vanilla`.**

Sources: [agents/vanilla_agent.py:70-175]()

---

## Class Overview

**File:** `agents/vanilla_agent.py`  
**Class:** `VanillaAgent`  
**Inherits:** `BaseAgent` ([agents/base_agent.py:28-52]())

| Attribute | Plot Mode | Diagram Mode |
|---|---|---|
| `model_name` | `exp_config.model_name` (text model) | `exp_config.image_model_name` (image model) |
| `system_prompt` | `PLOT_VANILLA_AGENT_SYSTEM_PROMPT` | `DIAGRAM_VANILLA_AGENT_SYSTEM_PROMPT` |
| `use_image_generation` | `False` | `True` |
| `content_label` | `"Plot Raw Data"` | `"Method Section"` |
| `visual_intent_label` | `"Visual Intent of the Desired Plot"` | `"Diagram Caption"` |
| `process_executor` | `ProcessPoolExecutor(max_workers=32)` | `None` |

The branching is determined at `__init__` time by inspecting `exp_config.task_name`:

[agents/vanilla_agent.py:73-95]()

Sources: [agents/vanilla_agent.py:70-99]()

---

## Initialization and Task Branching

**Diagram: VanillaAgent Initialization Flow**

```mermaid
flowchart TD
    init["VanillaAgent.__init__(**kwargs)"]
    check{"\"plot\" in\nexp_config.task_name?"}

    subgraph plotmode["Plot Mode"]
        pm_model["model_name = exp_config.model_name"]
        pm_prompt["system_prompt = PLOT_VANILLA_AGENT_SYSTEM_PROMPT"]
        pm_exec["process_executor = ProcessPoolExecutor(max_workers=32)"]
        pm_cfg["task_config:\n  use_image_generation=False\n  content_label='Plot Raw Data'\n  visual_intent_label='Visual Intent of the Desired Plot'"]
    end

    subgraph diagmode["Diagram Mode"]
        dm_model["model_name = exp_config.image_model_name"]
        dm_prompt["system_prompt = DIAGRAM_VANILLA_AGENT_SYSTEM_PROMPT"]
        dm_exec["process_executor = None"]
        dm_cfg["task_config:\n  use_image_generation=True\n  content_label='Method Section'\n  visual_intent_label='Diagram Caption'"]
    end

    init --> check
    check -->|"Yes"| pm_model & pm_prompt & pm_exec & pm_cfg
    check -->|"No"| dm_model & dm_prompt & dm_exec & dm_cfg
```

Sources: [agents/vanilla_agent.py:73-95]()

---

## `process()` Method

`VanillaAgent.process(data)` is the single async entry point. It:

1. Reads `data["content"]` and `data["visual_intent"]` from the shared data dict.
2. Constructs a text prompt using the task-specific labels from `task_config`.
3. Dispatches to the appropriate generation backend.
4. Writes the result as a JPEG base64 string to `data["vanilla_{task}_base64_jpg"]`.

[agents/vanilla_agent.py:101-175]()

### Prompt Construction

The prompt format is fixed and does not involve any intermediate planning or style descriptions:

```
**{content_label}**: {content}
**{visual_intent_label}**: {visual_intent}
```

For diagram tasks, a note is appended instructing the model not to include figure titles in the image. For plot tasks, an instruction to write matplotlib code is appended.

[agents/vanilla_agent.py:112-119]()

---

## Generation Backends

**Diagram: VanillaAgent.process() Dispatch Logic**

```mermaid
flowchart TD
    process["VanillaAgent.process(data)"]
    build["Build prompt_text from\ncontent + visual_intent"]
    check_gen{"use_image_generation?"}

    subgraph diagram_path["Diagram Path"]
        check_model{"model_name contains?"}
        gemini_img["call_gemini_with_retry_async\nresponse_modalities=[IMAGE]\nImageConfig(aspect_ratio, image_size=1k)"]
        openai_img["call_openai_image_generation_with_retry_async\nsize=1536x1024, quality=high"]
        convert["image_utils.convert_png_b64_to_jpg_b64(response_list[0])"]
        write_diag["data['vanilla_diagram_base64_jpg'] = jpg_b64"]
    end

    subgraph plot_path["Plot Path"]
        gemini_code["call_gemini_with_retry_async\ntext model, returns Python code"]
        executor["loop.run_in_executor(\n  process_executor,\n  _execute_plot_code_worker,\n  raw_code\n)"]
        write_plot["data['vanilla_plot_base64_jpg'] = base64_jpg"]
    end

    process --> build --> check_gen
    check_gen -->|"True"| check_model
    check_model -->|"gemini"| gemini_img --> convert --> write_diag
    check_model -->|"gpt-image"| openai_img --> convert --> write_diag
    check_gen -->|"False"| gemini_code --> executor --> write_plot
```

Sources: [agents/vanilla_agent.py:116-174]()

### Diagram Generation (Image Model)

When `use_image_generation` is `True`, the agent calls an image generation model directly:

- **Gemini:** Uses `call_gemini_with_retry_async` with `response_modalities=["IMAGE"]` and an `ImageConfig` specifying `aspect_ratio` (sourced from `data["additional_info"]["rounded_ratio"]`) and `image_size="1k"`.
- **GPT-Image:** Uses `call_openai_image_generation_with_retry_async` with a fixed `size="1536x1024"`, `quality="high"` config. The prompt is truncated to 30,000 characters to stay within the OpenAI API limit.

In both cases, the raw PNG base64 response is converted to JPEG base64 via `image_utils.convert_png_b64_to_jpg_b64`.

[agents/vanilla_agent.py:130-164]()

### Plot Generation (Code Model + Subprocess Execution)

When `use_image_generation` is `False`, the agent:

1. Calls `call_gemini_with_retry_async` with a **text model** to generate Python matplotlib code.
2. Runs `_execute_plot_code_worker` in a `ProcessPoolExecutor` via `asyncio`'s `loop.run_in_executor`.

The `_execute_plot_code_worker` function is a module-level standalone function (required for pickling across process boundaries). It:

- Extracts code from a fenced code block using a regex (```` ```python ... ``` ````).
- Executes the code with `exec()` in an isolated namespace.
- Captures the matplotlib figure to a `BytesIO` buffer and returns it as a JPEG base64 string.
- Returns `None` on any execution error.

[agents/vanilla_agent.py:31-67](), [agents/vanilla_agent.py:165-173]()

---

## Output Key Schema

| Task | Output Key | Type |
|---|---|---|
| `plot` | `vanilla_plot_base64_jpg` | `str` (JPEG base64) or absent on failure |
| `diagram` | `vanilla_diagram_base64_jpg` | `str` (JPEG base64) |

The output key is constructed at runtime as `f"vanilla_{cfg['task_name']}_base64_jpg"`.

[agents/vanilla_agent.py:162-173]()

---

## System Prompts

Two system prompts are defined as module-level constants:

| Constant | Used For | Role Assigned |
|---|---|---|
| `DIAGRAM_VANILLA_AGENT_SYSTEM_PROMPT` | Diagram tasks | "Lead Visual Designer for top-tier AI conferences" |
| `PLOT_VANILLA_AGENT_SYSTEM_PROMPT` | Plot tasks | "Expert statistical plot illustrator for top-tier AI conferences" |

Both prompts specify the input/output format matching the labels in `task_config` and instruct the model to produce output without captions/explanations.

[agents/vanilla_agent.py:178-208]()

---

## Comparison: VanillaAgent vs. VisualizerAgent

Both agents ultimately produce a JPEG base64 image, but they differ significantly in inputs and context:

| Property | `VanillaAgent` | `VisualizerAgent` |
|---|---|---|
| **Input** | Raw `content` + `visual_intent` from data dict | Structured description from PlannerAgent, StylistAgent, or CriticAgent |
| **Input keys read** | `data["content"]`, `data["visual_intent"]` | `data["target_{task}_stylist_desc0"]` (and variants) |
| **Output key** | `vanilla_{task}_base64_jpg` | `target_{task}_stylist_desc0_base64_jpg` (and variants) |
| **Prompt construction** | Single fixed template | Multi-stage description accumulated from prior agents |
| **Pipeline stages before it** | None | Retriever → Planner → Stylist (depending on mode) |
| **Critic integration** | Not supported | Iterative loop with CriticAgent |
| **Executor** | `ProcessPoolExecutor` (plots) | `ProcessPoolExecutor` (plots) |

For a full description of `VisualizerAgent`, see [Visualizer Agent](#3.4).

Sources: [agents/vanilla_agent.py:70-175]()

---

## Resource Lifecycle

`VanillaAgent` owns a `ProcessPoolExecutor` (for plot mode) and explicitly shuts it down in `__del__`:

[agents/vanilla_agent.py:97-99]()

This is the same pattern used by `VisualizerAgent`. In diagram mode, `process_executor` is `None` and no cleanup is needed.

Sources: [agents/vanilla_agent.py:97-99]()

---

# Page: Polish Agent

# Polish Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/base_agent.py](agents/base_agent.py)
- [agents/polish_agent.py](agents/polish_agent.py)
- [style_guides/neurips2025_diagram_style_guide.md](style_guides/neurips2025_diagram_style_guide.md)
- [style_guides/neurips2025_plot_style_guide.md](style_guides/neurips2025_plot_style_guide.md)

</details>



This page documents the `PolishAgent` class defined in [agents/polish_agent.py](), covering its purpose, two-step execution model, input/output schema, model assignments, and system prompts. The Polish Agent is **not part of the standard generation pipeline** (vanilla, dev_planner, dev_full, etc.); it operates independently on ground truth images to produce aesthetically improved variants. For documentation on the agents used in the generation pipeline, see the [Agents](#3) landing page.

---

## Purpose

`PolishAgent` takes a ground truth (GT) image from the `PaperBananaBench` dataset and applies NeurIPS 2025 style guide rules to it, producing a visually improved version. This is useful for creating an "oracle polished" baseline—what the GT image would look like after applying the same aesthetic standards the pipeline targets.

The agent does **not** plan or describe a visualization from scratch. It reads an existing image, critiques it against a style guide, and re-renders it with those improvements applied.

---

## Class and File Structure

**File:** [agents/polish_agent.py]()

| Symbol | Type | Role |
|---|---|---|
| `PolishAgent` | class | Main agent class, extends `BaseAgent` |
| `_load_image_as_base64` | module-level function | Reads an image file from disk and returns base64 string |
| `DIAGRAM_SUGGESTION_SYSTEM_PROMPT` | module-level constant | System prompt for diagram critique step |
| `PLOT_SUGGESTION_SYSTEM_PROMPT` | module-level constant | System prompt for plot critique step |
| `DIAGRAM_POLISH_AGENT_SYSTEM_PROMPT` | module-level constant | System prompt for diagram image generation step |
| `PLOT_POLISH_AGENT_SYSTEM_PROMPT` | module-level constant | System prompt for plot image generation step |

Sources: [agents/polish_agent.py:1-50]()

---

## Initialization

`PolishAgent.__init__` reads two model names from `exp_config`:

| Attribute | Source field | Typical value | Used in |
|---|---|---|---|
| `self.text_model_name` | `exp_config.model_name` | `gemini-3-pro-preview` | Step 1: suggestion generation |
| `self.image_model_name` | `exp_config.image_model_name` | `gemini-3-pro-image-preview` | Step 2: image generation |

At initialization, it also branches on `exp_config.task_name` to select the correct style guide file and system prompts:

| `task_name` | `style_guide_filename` | `suggestion_system_prompt` |
|---|---|---|
| `"plot"` | `neurips2025_plot_style_guide.md` | `PLOT_SUGGESTION_SYSTEM_PROMPT` |
| `"diagram"` | `neurips2025_diagram_style_guide.md` | `DIAGRAM_SUGGESTION_SYSTEM_PROMPT` |

The `system_prompt` passed at construction time is used in Step 2 as the image generation system instruction (i.e., `DIAGRAM_POLISH_AGENT_SYSTEM_PROMPT` or `PLOT_POLISH_AGENT_SYSTEM_PROMPT` should be supplied by the caller).

Sources: [agents/polish_agent.py:44-61]()

---

## Two-Step Execution Model

**Diagram: PolishAgent.process() Control Flow**

```mermaid
flowchart TD
    A["process(data)"] --> B["Read data['path_to_gt_image']"]
    B --> C["Resolve full path:\nwork_dir / data/PaperBananaBench/{task_name} / rel_path"]
    C --> D["_load_image_as_base64(gt_image_path)"]
    D --> E["Read style_guides/{style_guide_filename}"]
    E --> F["Step 1: _generate_suggestions(gt_image_b64, style_guide)"]
    F --> G{"suggestions == empty\nor 'No changes needed'?"}
    G -->|"No changes"| H["Log, write data['suggestions_{task}'], skip generation"]
    G -->|"Has suggestions"| I["write data['suggestions_{task}']"]
    I --> J["Step 2: call_gemini_with_retry_async\nmodel=image_model_name\nresponse_modalities=['IMAGE']"]
    J --> K["convert_png_b64_to_jpg_b64(response)"]
    K --> L["data['polished_{task}_base64_jpg'] = converted_jpg"]
    L --> M["return data"]
    H --> M
```

Sources: [agents/polish_agent.py:97-198]()

### Step 1: Suggestion Generation

`_generate_suggestions` builds a multi-modal content list containing:
1. A text prompt asking the model to compare the image against the style guide and list up to 10 actionable improvements.
2. The GT image as a base64 JPEG inline attachment.

This call uses `text_model_name` (a text+vision model, not an image generation model), configured with `temperature=1` and `max_output_tokens=50000`.

If the model returns `"No changes needed"`, the agent skips image generation entirely to save API cost.

Sources: [agents/polish_agent.py:63-95]()

### Step 2: Image Generation

The polished image is generated by calling `call_gemini_with_retry_async` with `image_model_name`, passing:
- The text suggestions from Step 1 as the user prompt.
- The GT image (base64 JPEG) as inline image content.
- `response_modalities=["IMAGE"]` to request an image output.
- Aspect ratio read from `data["additional_info"]["rounded_ratio"]`, defaulting to `"16:9"`.
- `image_size="1k"`.

The PNG response is converted to JPEG via `image_utils.convert_png_b64_to_jpg_b64`.

Sources: [agents/polish_agent.py:147-196]()

---

## Input/Output Data Dictionary Keys

**Diagram: Data Dictionary Contract**

```mermaid
flowchart LR
    subgraph "Inputs (reads from data)"
        IN1["data['path_to_gt_image']"]
        IN2["data['additional_info']['rounded_ratio']"]
    end

    subgraph "External Files (reads from disk)"
        F1["style_guides/neurips2025_{task}_style_guide.md"]
        F2["data/PaperBananaBench/{task}/{rel_path}"]
    end

    POA["PolishAgent.process()"]

    subgraph "Outputs (writes to data)"
        OUT1["data['suggestions_{task_name}']"]
        OUT2["data['polished_{task_name}_base64_jpg']"]
    end

    IN1 --> POA
    IN2 --> POA
    F1 --> POA
    F2 --> POA
    POA --> OUT1
    POA --> OUT2
```

| Key | Direction | Type | Description |
|---|---|---|---|
| `data["path_to_gt_image"]` | Input | `str` | Relative path to GT image inside `PaperBananaBench/{task}/` |
| `data["additional_info"]["rounded_ratio"]` | Input | `str` | Image aspect ratio string (e.g. `"16:9"`) |
| `data["suggestions_{task_name}"]` | Output | `str` | Raw text of style improvement suggestions from Step 1 |
| `data["polished_{task_name}_base64_jpg"]` | Output | `str` | Base64-encoded JPEG of the polished image from Step 2 |

Note that `task_name` is either `"plot"` or `"diagram"`, so the output key is either `polished_plot_base64_jpg` or `polished_diagram_base64_jpg`.

Sources: [agents/polish_agent.py:97-198]()

---

## System Prompts

There are four module-level prompt constants. Two are used for critique (Step 1) and two for image generation (Step 2).

**Diagram: Prompt Assignment by Task and Step**

```mermaid
flowchart TD
    subgraph "task_name = diagram"
        DS["DIAGRAM_SUGGESTION_SYSTEM_PROMPT\n(Step 1 critique)"]
        DP["DIAGRAM_POLISH_AGENT_SYSTEM_PROMPT\n(Step 2 generation)"]
    end

    subgraph "task_name = plot"
        PS["PLOT_SUGGESTION_SYSTEM_PROMPT\n(Step 1 critique)"]
        PP["PLOT_POLISH_AGENT_SYSTEM_PROMPT\n(Step 2 generation)"]
    end

    INIT["PolishAgent.__init__\nassigns self.suggestion_system_prompt"]
    PROCESS["_generate_suggestions()\nuses self.suggestion_system_prompt"]
    GENIMG["process() Step 2\nuses self.system_prompt (BaseAgent)"]

    DS --> INIT
    PS --> INIT
    INIT --> PROCESS
    DP --> GENIMG
    PP --> GENIMG
```

| Constant | Task | Step | Persona | Key constraint |
|---|---|---|---|---|
| `DIAGRAM_SUGGESTION_SYSTEM_PROMPT` | diagram | 1 | Senior art director | Focus on aesthetics: color, layout, fonts, icons |
| `PLOT_SUGGESTION_SYSTEM_PROMPT` | plot | 1 | Senior data viz expert | Focus on aesthetics: color, layout, fonts |
| `DIAGRAM_POLISH_AGENT_SYSTEM_PROMPT` | diagram | 2 | Diagram polishing expert | Preserve semantic logic and structure |
| `PLOT_POLISH_AGENT_SYSTEM_PROMPT` | plot | 2 | Plot polishing expert | **Preserve all data and quantitative values** |

The plot polish prompt includes an explicit "Do NOT alter any data points" constraint, distinguishing it from the diagram variant where data preservation is not applicable.

Sources: [agents/polish_agent.py:201-241]()

---

## Style Guide Consumption

The agent reads style guide files at call time (inside `process()`), not at init time. The path is constructed as:

```
{exp_config.work_dir} / "style_guides" / {style_guide_filename}
```

For plot tasks the file is `neurips2025_plot_style_guide.md`; for diagram tasks it is `neurips2025_diagram_style_guide.md`. The full content of the style guide is passed as part of the critique prompt in Step 1. For details on the style guide content and how it was generated, see the [Style Guides](#5.2) page.

Sources: [agents/polish_agent.py:122-131]()

---

## Relationship to Other Agents

`PolishAgent` shares the `BaseAgent` abstract interface (`model_name`, `system_prompt`, `exp_config`, async `process(data)`) but differs from pipeline agents in a fundamental way: it operates on **existing images from disk**, not on model-generated images passed through the `data` dict.

| Agent | Input image source | Output key |
|---|---|---|
| `VisualizerAgent` | LLM-generated from a description | `target_{task}_{desc_key}_base64_jpg` |
| `CriticAgent` | Prior visualizer output in `data` | `target_{task}_critic_desc{round}_base64_jpg` |
| `PolishAgent` | GT image loaded from `PaperBananaBench/` on disk | `polished_{task_name}_base64_jpg` |

`PolishAgent` also shares the `image_utils.convert_png_b64_to_jpg_b64` utility with `VisualizerAgent` for the final PNG→JPEG conversion step.

For the `BaseAgent` interface contract, see the [Agents](#3) landing page.

Sources: [agents/polish_agent.py:41-198](), [agents/base_agent.py:28-52]()

---

# Page: Entry Points

# Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.py](demo.py)
- [main.py](main.py)

</details>



This page covers the four runnable entry points in the PaperVizAgent repository: the CLI (`main.py`), the interactive Streamlit demo (`demo.py`), and two visualization scripts under `visualize/`. It describes what each entry point does, how they differ, and which one to use for a given purpose.

For a full description of the CLI arguments and batch-processing logic, see the CLI sub-page [4.1](#4.1). For a detailed breakdown of the Streamlit demo's tabs and features, see [4.2](#4.2). For the shared pipeline that both entry points invoke, see Architecture [2](#2).

---

## Summary of Entry Points

| Entry Point | Command | Purpose |
|---|---|---|
| `main.py` | `python main.py [args]` | Batch CLI: processes a dataset split, saves JSON results, runs evaluation |
| `demo.py` | `streamlit run demo.py` | Interactive UI: parallel candidate generation, image refinement |
| `visualize/show_pipeline_evolution.py` | `streamlit run visualize/show_pipeline_evolution.py` | Browse intermediate pipeline outputs for completed runs |
| `visualize/show_referenced_eval.py` | `streamlit run visualize/show_referenced_eval.py` | Browse pairwise evaluation results for completed runs |

The CLI and demo share the same underlying `PaperVizProcessor` and agent classes. The visualization scripts are read-only tools that render previously saved JSON result files.

Sources: [README.md:73-135](), [main.py:1-149](), [demo.py:1-50]()

---

## How Entry Points Connect to the Core System

**Diagram: Entry point bootstrap flow to shared pipeline**

```mermaid
flowchart TD
    CLI["main.py\n(argparse CLI)"]
    DEMO["demo.py\n(Streamlit)"]
    VIZ1["visualize/show_pipeline_evolution.py"]
    VIZ2["visualize/show_referenced_eval.py"]

    EXPCFG["config.ExpConfig\n(utils/config.py)"]
    PROC["paperviz_processor.PaperVizProcessor\n(utils/paperviz_processor.py)"]

    AGENTS["Agent instances\n(VanillaAgent, PlannerAgent,\nStylistAgent, VisualizerAgent,\nCriticAgent, RetrieverAgent, PolishAgent)"]

    RESULTS["results/\nJSON output files"]
    DATASET["data/PaperBananaBench/\n{task}/{split}.json"]

    CLI -->|"args -> ExpConfig fields"| EXPCFG
    DEMO -->|"UI widgets -> ExpConfig fields"| EXPCFG
    EXPCFG --> PROC
    EXPCFG --> AGENTS
    AGENTS --> PROC
    CLI --> DATASET
    PROC -->|"process_queries_batch()"| RESULTS
    DEMO -->|"process_parallel_candidates()"| RESULTS
    VIZ1 --> RESULTS
    VIZ2 --> RESULTS
```

Sources: [main.py:87-148](), [demo.py:124-157]()

---

## `main.py` — CLI

`main.py` is the primary entry point for batch evaluation runs. It uses Python's `argparse` to accept configuration arguments, constructs an `ExpConfig`, initializes all agents, and streams results through `PaperVizProcessor.process_queries_batch()`.

**Key behaviors:**
- Reads input from `data/{dataset_name}/{task_name}/{split_name}.json`
- Writes output to `results/{exp_name}.json` (path derived from `ExpConfig.result_dir`)
- Saves results incrementally every 10 processed items via `aiofiles`
- Runs with `asyncio.run(main())` using a concurrency cap of 10
- Evaluation (`do_eval=True`) is enabled by default in the batch path

**CLI arguments:**

| Argument | Default | Choices / Notes |
|---|---|---|
| `--dataset_name` | `PaperBananaBench` | Name of the dataset directory under `data/` |
| `--task_name` | `diagram` | `diagram` or `plot` |
| `--split_name` | `test` | Maps to `{split_name}.json` input file |
| `--exp_mode` | `dev` | Pipeline mode; see [2.1](#2.1) for all modes |
| `--retrieval_setting` | `auto` | `auto`, `manual`, `random`, or `none` |
| `--max_critic_rounds` | `3` | Max iterations of the Critic–Visualizer loop |
| `--model_name` | `""` | Overrides the model from `model_config.yaml` |

**Example invocations:**

```bash
# Default diagram run
python main.py

# Full pipeline on diagram task with auto retrieval
python main.py \
  --dataset_name "PaperBananaBench" \
  --task_name "diagram" \
  --split_name "test" \
  --exp_mode "dev_full" \
  --retrieval_setting "auto"

# Plot task, planner+critic only
python main.py \
  --task_name "plot" \
  --exp_mode "dev_planner_critic"
```

Sources: [main.py:37-148]()

---

## `demo.py` — Interactive Streamlit Demo

`demo.py` is a Streamlit application that provides two interactive workflows. It constructs `ExpConfig` and `PaperVizProcessor` dynamically based on sidebar widget values, then calls `processor.process_queries_batch()` with `do_eval=False`.

**Key behaviors:**
- Reads API keys and model config from `configs/model_config.yaml` or environment variables via `get_config_val()` [demo.py:57-61]()
- Generates multiple candidates in parallel by creating `num_candidates` copies of the same input via `create_sample_inputs()` [demo.py:101-122]()
- Saves results to `results/demo/{timestamp}.json`
- The Refine Image tab calls the Gemini image-generation API directly (not through the agent pipeline) via `refine_image_with_nanoviz()` [demo.py:159-225]()

**Two tabs:**

| Tab | Key inputs | What it does |
|---|---|---|
| **Generate Candidates** | Method section, figure caption, pipeline mode, retrieval setting, num candidates, aspect ratio, critic rounds | Runs up to 20 parallel pipeline executions, displays results in a 3-column grid with evolution timelines |
| **Refine Image** | Uploaded image, edit prompt, resolution (2K/4K), aspect ratio | Sends image + prompt to `image_model` via Vertex AI for high-res editing |

**Sidebar settings (Generate Candidates tab):**

| Widget | Session key | Effect |
|---|---|---|
| Pipeline Mode | `tab1_exp_mode` | Sets `exp_mode` in `ExpConfig`; options: `demo_planner_critic`, `demo_full` |
| Retrieval Setting | `tab1_retrieval_setting` | Sets `retrieval_setting` in `ExpConfig` |
| Number of Candidates | `tab1_num_candidates` | Controls how many copies of the input are processed in parallel (1–20) |
| Aspect Ratio | `tab1_aspect_ratio` | Stored in `data["additional_info"]["rounded_ratio"]` per candidate |
| Max Critic Rounds | `tab1_max_critic_rounds` | Stored in `data["max_critic_rounds"]` per candidate |
| Model Name | `tab1_model_name` | Passed to `ExpConfig.model_name` |

Sources: [demo.py:367-440](), [demo.py:101-157]()

---

## Visualization Scripts

These two scripts are not part of the generation pipeline. They are read-only Streamlit dashboards that load saved JSON result files.

| Script | Purpose |
|---|---|
| `visualize/show_pipeline_evolution.py` | Renders intermediate outputs (planner, stylist, each critic round) for each result entry as a visual timeline |
| `visualize/show_referenced_eval.py` | Displays pairwise evaluation scores and comparison reasoning from evaluation runs |

Launch them with:

```bash
streamlit run visualize/show_pipeline_evolution.py
streamlit run visualize/show_referenced_eval.py
```

Sources: [README.md:127-135]()

---

## Shared Bootstrap Pattern

Both `main.py` and `demo.py` follow the same construction sequence before dispatching to the processor.

**Diagram: Shared construction sequence with code symbols**

```mermaid
sequenceDiagram
    participant EP as "main.py / demo.py"
    participant EC as "config.ExpConfig"
    participant AG as "Agent constructors"
    participant PP as "paperviz_processor.PaperVizProcessor"
    participant PB as "process_queries_batch()"

    EP->>EC: "ExpConfig(dataset_name, task_name,\nexp_mode, retrieval_setting,\nmax_critic_rounds, model_name, work_dir)"
    EC-->>EP: "exp_config instance"
    EP->>AG: "VanillaAgent(exp_config=exp_config)"
    EP->>AG: "PlannerAgent(exp_config=exp_config)"
    EP->>AG: "StylistAgent(exp_config=exp_config)"
    EP->>AG: "VisualizerAgent(exp_config=exp_config)"
    EP->>AG: "CriticAgent(exp_config=exp_config)"
    EP->>AG: "RetrieverAgent(exp_config=exp_config)"
    EP->>AG: "PolishAgent(exp_config=exp_config)"
    AG-->>PP: "PaperVizProcessor(exp_config, *agents)"
    PP->>PB: "process_queries_batch(data_list, max_concurrent=10)"
    PB-->>EP: "async generator of result dicts"
```

Sources: [main.py:87-148](), [demo.py:124-157]()

The only meaningful difference between the two callers at this stage is:
- `main.py` sets `do_eval=True` (default) to run evaluation scoring after generation.
- `demo.py` explicitly passes `do_eval=False` to skip evaluation [demo.py:152-154]().

---

# Page: CLI (main.py)

# CLI (main.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [scripts/run_main.sh](scripts/run_main.sh)

</details>



`main.py` is the batch-processing command-line entry point for PaperVizAgent. It reads a dataset split from disk, runs the full agent pipeline over each item, and writes results incrementally to a JSON output file.

This page covers CLI arguments, how the script bootstraps the pipeline, and how concurrency and incremental saving work. For the interactive browser-based interface, see [Interactive Demo (demo.py)](#4.2). For the configuration fields that `ExpConfig` reads, see [Configuration](#1.2). For the agent pipeline modes themselves, see [Agent Pipeline and Experiment Modes](#2.1).

---

## Command-Line Arguments

All arguments are parsed using Python's `argparse` module inside the `main` async function [main.py:40-85]().

| Argument | Type | Default | Choices | Description |
|---|---|---|---|---|
| `--dataset_name` | `str` | `PaperBananaBench` | — | Name of the dataset folder under `data/` |
| `--task_name` | `str` | `diagram` | `diagram`, `plot` | Controls task mode throughout the entire pipeline |
| `--split_name` | `str` | `test` | — | Filename (without `.json`) of the input split |
| `--exp_mode` | `str` | `dev` | — | Selects which agents are active (see table below) |
| `--retrieval_setting` | `str` | `auto` | `auto`, `manual`, `random`, `none` | Controls how `RetrieverAgent` selects reference examples |
| `--max_critic_rounds` | `int` | `3` | — | Maximum Critic–Visualizer loop iterations |
| `--model_name` | `str` | `""` | — | Overrides the default model from `model_config.yaml`; empty string means use the config default |

### Experiment Modes

The `--exp_mode` argument is passed directly into `ExpConfig` and then consumed by `PaperVizProcessor` to decide the agent execution sequence.

| `--exp_mode` | Agents Active |
|---|---|
| `vanilla` | `VanillaAgent` only |
| `dev_planner` | `PlannerAgent` → `VisualizerAgent` |
| `dev_planner_stylist` | `PlannerAgent` → `StylistAgent` → `VisualizerAgent` |
| `dev_planner_critic` | `PlannerAgent` → `VisualizerAgent` ↔ `CriticAgent` |
| `dev_full` | `RetrieverAgent` → `PlannerAgent` → `StylistAgent` → `VisualizerAgent` ↔ `CriticAgent` |
| `demo_planner_critic` | Same as `dev_planner_critic`, no evaluation scoring |
| `demo_full` | Same as `dev_full`, no evaluation scoring |

Sources: [main.py:40-85](), [README.md:117-124]()

---

## Bootstrap Sequence

**Diagram: CLI Bootstrap Flow**

```mermaid
flowchart TD
    A["argparse.parse_args()"]
    B["config.ExpConfig(dataset_name, task_name,\nsplit_name, exp_mode,\nretrieval_setting, max_critic_rounds,\nmodel_name, work_dir)"]
    C["Resolve input_filename\ndata/{dataset_name}/{task_name}/{split_name}.json"]
    D["Resolve output_filename\n{exp_config.result_dir}/{exp_config.exp_name}.json"]
    E["json.load(input_filename)"]
    F["paperviz_processor.PaperVizProcessor(\nexp_config,\nVanillaAgent, PlannerAgent,\nVisualizerAgent, StylistAgent,\nCriticAgent, RetrieverAgent,\nPolishAgent)"]
    G["processor.process_queries_batch(\ndata_list, max_concurrent=10)"]

    A --> B --> C --> D --> E --> F --> G
```

Sources: [main.py:87-116]()

### File Path Resolution

After constructing `ExpConfig`, the script derives both the input and output paths [main.py:98-100]():

- **Input:** `data/{dataset_name}/{task_name}/{split_name}.json`  
  Example: `data/PaperBananaBench/diagram/test.json`

- **Output:** `{exp_config.result_dir}/{exp_config.exp_name}.json`  
  The exact `result_dir` and `exp_name` values are computed inside `ExpConfig` (see [Configuration](#1.2)).

### Agent Construction

All eight agent classes are instantiated unconditionally, each receiving only the `exp_config` object. `PaperVizProcessor` decides at runtime which agents to call based on `exp_config.exp_mode` [main.py:107-116]().

```
PaperVizProcessor(
    exp_config       = exp_config,
    vanilla_agent    = VanillaAgent(exp_config),
    planner_agent    = PlannerAgent(exp_config),
    visualizer_agent = VisualizerAgent(exp_config),
    stylist_agent    = StylistAgent(exp_config),
    critic_agent     = CriticAgent(exp_config),
    retriever_agent  = RetrieverAgent(exp_config),
    polish_agent     = PolishAgent(exp_config),
)
```

Sources: [main.py:107-116]()

---

## Batch Processing and Incremental Saving

**Diagram: Batch Processing Loop**

```mermaid
sequenceDiagram
    participant M as "main() coroutine"
    participant P as "PaperVizProcessor\n.process_queries_batch()"
    participant F as "aiofiles (output .json)"

    M->>P: "process_queries_batch(data_list, max_concurrent=10)"
    loop "for each result_data yielded"
        P-->>M: "result_data (completed item)"
        M->>M: "all_result_list.append(result_data)"
        alt "idx % 10 == 0"
            M->>F: "save_results_and_scores(all_result_list)"
        end
    end
    M->>F: "final save_results_and_scores(all_result_list)"
    M->>M: "print('Processing completed.')"
```

Sources: [main.py:119-144]()

### Concurrency

Concurrency is hard-coded to `10` simultaneous items [main.py:119]() via the `max_concurrent` parameter passed to `processor.process_queries_batch`. This means up to 10 pipeline executions run in parallel using Python's `asyncio` event loop.

### Incremental Saving

The inner `save_results_and_scores` coroutine [main.py:123-130]() uses `aiofiles` for non-blocking disk writes. It serializes the entire `all_result_list` to JSON on every call. Two save triggers exist:

1. **Every 10 completions** — `if idx % 10 == 0` [main.py:139-140]()
2. **After all items complete** — final unconditional call [main.py:143]()

The JSON is written with `ensure_ascii=False` and `indent=4`, then re-encoded through UTF-8 with `errors="ignore"` to strip invalid surrogate characters before writing [main.py:128-130]().

---

## Async Entry Point

The entire `main` function is an `async def` coroutine [main.py:37]() and is launched via `asyncio.run(main())` at the module's `__main__` guard [main.py:147-148](). This allows all I/O operations (LLM API calls, disk writes) to be non-blocking across the concurrent batch.

---

## Example Invocations

**Minimal — use all defaults:**
```bash
python main.py
```

**Full pipeline on the diagram task:**
```bash
python main.py \
  --dataset_name "PaperBananaBench" \
  --task_name "diagram" \
  --split_name "test" \
  --exp_mode "dev_full" \
  --retrieval_setting "auto" \
  --max_critic_rounds 3
```

**Plot task with planner and critic only:**
```bash
python main.py \
  --task_name "plot" \
  --split_name "test" \
  --exp_mode "dev_planner_critic" \
  --retrieval_setting "none" \
  --max_critic_rounds 2
```

**Small subset with a single critic round (as used in `run_main.sh`):**
```bash
python main.py \
  --exp_mode "dev_full" \
  --split_name "test-xs" \
  --task_name "diagram" \
  --retrieval_setting "auto" \
  --max_critic_rounds 1
```

Sources: [main.py:98-148](), [scripts/run_main.sh:42](), [README.md:96-108]()

---

## Code Entity Map

**Diagram: main.py Symbols and Their Roles**

```mermaid
graph LR
    subgraph "main.py"
        MAIN["main() async coroutine"]
        PARSER["argparse.ArgumentParser"]
        SAVE["save_results_and_scores()\ninner coroutine"]
    end

    subgraph "utils/"
        EXPCFG["config.ExpConfig"]
        PROC["paperviz_processor.PaperVizProcessor\n.process_queries_batch()"]
    end

    subgraph "agents/"
        VA["VanillaAgent"]
        PA["PlannerAgent"]
        VIA["VisualizerAgent"]
        SA["StylistAgent"]
        CA["CriticAgent"]
        RA["RetrieverAgent"]
        POA["PolishAgent"]
    end

    subgraph "I/O"
        INPUT["data/{dataset}/{task}/{split}.json"]
        OUTPUT["{result_dir}/{exp_name}.json"]
        AIOFILES["aiofiles async writer"]
    end

    PARSER --> MAIN
    MAIN --> EXPCFG
    EXPCFG --> PROC
    MAIN --> VA & PA & VIA & SA & CA & RA & POA
    VA & PA & VIA & SA & CA & RA & POA --> PROC
    INPUT --> MAIN
    MAIN --> SAVE
    SAVE --> AIOFILES
    AIOFILES --> OUTPUT
```

Sources: [main.py:1-148]()

---

# Page: Interactive Demo (demo.py)

# Interactive Demo (demo.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [demo.py](demo.py)
- [scripts/run_demo.sh](scripts/run_demo.sh)

</details>



`demo.py` is the Streamlit-based interactive front-end for PaperVizAgent. It exposes the same underlying agent pipeline as `main.py` (see page [4.1](#4.1)) but wraps it in a browser UI with two distinct workflows: parallel candidate generation and high-resolution image refinement. This page covers the UI structure, configuration resolution, parallel execution model, and result display logic. For the CLI entry point, see [CLI (main.py)](#4.1). For the pipeline modes themselves, see [Agent Pipeline and Experiment Modes](#2.1).

---

## Overview

`demo.py` runs as a Streamlit application and is started with:

```bash
streamlit run demo.py
```

or via the helper script `scripts/run_demo.sh`, which also provisions the virtual environment and stub data directories.

The app consists of two tabs:

| Tab | Name | Purpose |
|-----|------|---------|
| Tab 1 | 📊 Generate Candidates | Submit method content + caption, configure pipeline, generate N diagram candidates in parallel |
| Tab 2 | ✨ Refine Image | Upload any image, provide an edit prompt, upscale to 2K or 4K via Gemini image editing |

The `main()` function [demo.py:367-808]() is the Streamlit entry point. All UI state is managed through `st.session_state`.

Sources: [demo.py:1-78](), [scripts/run_demo.sh:1-48](), [README.md:76-93]()

---

## Configuration Resolution

At import time, `demo.py` reads `configs/model_config.yaml` if it exists, and exposes a helper `get_config_val` [demo.py:57-61]() that implements a two-layer priority:

1. **Environment variable** (checked first)
2. **`model_config.yaml` section/key** (fallback)

This means API keys and model names can be provided either way without code changes. For a full description of the YAML schema, see [Configuration](#1.2).

The function is used in two places in the demo:

| Call site | Section | Key | Env var |
|-----------|---------|-----|---------|
| Sidebar model selector | `defaults` | `model_name` | `MODEL_NAME` |
| Image refinement | `defaults` | `image_model_name` | `IMAGE_MODEL_NAME` |
| Image refinement (Vertex) | `google_cloud` | `project_id` | `GOOGLE_CLOUD_PROJECT` |
| Image refinement (Vertex) | `google_cloud` | `location` | `GOOGLE_CLOUD_LOCATION` |

Sources: [demo.py:50-61](), [demo.py:177-180](), [demo.py:203](), [demo.py:429-430]()

---

## Tab 1: Generate Candidates

### Input Fields

Two text areas accept the primary inputs [demo.py:498-542]():

| Field | Variable | Format |
|-------|----------|--------|
| Method Section Content | `method_content` | Markdown recommended |
| Figure Caption | `caption` | Markdown recommended |

Both fields support loading a built-in example (the PaperVizAgent framework description) via a `st.selectbox` example selector.

### Sidebar Settings

All generation parameters are collected in the sidebar [demo.py:379-438]():

| Setting | Widget | Options | Default |
|---------|--------|---------|---------|
| Pipeline Mode | `selectbox` | `demo_planner_critic`, `demo_full` | `demo_planner_critic` |
| Retrieval Setting | `selectbox` | `auto`, `manual`, `random`, `none` | `auto` |
| Number of Candidates | `number_input` | 1–20 | 10 |
| Aspect Ratio | `selectbox` | `21:9`, `16:9`, `3:2` | `21:9` |
| Max Critic Rounds | `number_input` | 1–5 | 3 |
| Model Name | `selectbox` | `""`, `<default_model>` | `""` |

The two selectable pipeline modes map to:

| Mode | Pipeline |
|------|----------|
| `demo_planner_critic` | Planner → Visualizer → Critic → Visualizer |
| `demo_full` | Retriever → Planner → Stylist → Visualizer → Critic → Visualizer |

### Parallel Candidate Generation

**Generation flow diagram:**

```mermaid
sequenceDiagram
    participant UI as "main() [demo.py]"
    participant CSI as "create_sample_inputs()"
    participant PPC as "process_parallel_candidates()"
    participant EC as "ExpConfig [utils/config.py]"
    participant PVP as "PaperVizProcessor [utils/paperviz_processor.py]"
    participant SS as "st.session_state"

    UI->>CSI: "method_content, caption, aspect_ratio, num_candidates, max_critic_rounds"
    CSI-->>UI: "data_list (N dicts, each with unique candidate_id)"
    UI->>PPC: "data_list, exp_mode, retrieval_setting, model_name"
    PPC->>EC: "ExpConfig(dataset_name='Demo', exp_mode, retrieval_setting, model_name)"
    PPC->>PVP: "PaperVizProcessor(exp_config, all agents)"
    PVP-->>PPC: "async generator via process_queries_batch(max_concurrent=10, do_eval=False)"
    PPC-->>UI: "results list"
    UI->>SS: "results, exp_mode, timestamp, json_file"
```

**`create_sample_inputs`** [demo.py:101-122]() creates `num_copies` shallow copies of a base input dict. Each copy receives a unique `filename` (`demo_input_candidate_{i}`) and `candidate_id`. The `max_critic_rounds` value is embedded directly in each data dict and is later read by `PaperVizProcessor` to override the default.

**`process_parallel_candidates`** [demo.py:124-157]() instantiates `ExpConfig` with `dataset_name="Demo"` and `split_name="demo"` (bypassing any on-disk dataset lookup), then creates a fully-initialized `PaperVizProcessor` with all agents. It calls `processor.process_queries_batch()` with `max_concurrent=10` and `do_eval=False`.

Results are saved as JSON to `results/demo/<timestamp>.json` [demo.py:577-596]() with UTF-8 surrogate-safe encoding.

Sources: [demo.py:101-157](), [demo.py:544-600]()

---

## Tab 2: Refine Image

**Refine Image flow diagram:**

```mermaid
flowchart TD
    UPLOAD["st.file_uploader\n(png/jpg/jpeg)"]
    PROMPT["edit_prompt\nst.text_area"]
    BTN["st.button: Refine Image"]
    CONV["Convert PIL → JPEG bytes"]
    REFINE["refine_image_with_nanoviz()\n[demo.py:159-225]"]
    VERTEX["google.genai.Client\n(vertexai=True, project, location)"]
    IMG_MODEL["image_model_name\n(from get_config_val)"]
    OUT["refined_image bytes\nst.session_state"]
    DOWNLOAD["st.download_button\n.png"]

    UPLOAD --> BTN
    PROMPT --> BTN
    BTN --> CONV
    CONV --> REFINE
    REFINE --> VERTEX
    VERTEX --> IMG_MODEL
    IMG_MODEL --> REFINE
    REFINE --> OUT
    OUT --> DOWNLOAD
```

**Sidebar settings (Tab 2):**

| Setting | Widget | Options | Default |
|---------|--------|---------|---------|
| Target Resolution | `selectbox` | `2K`, `4K` | `2K` |
| Aspect Ratio | `selectbox` | `21:9`, `16:9`, `3:2` | `21:9` |

**`refine_image_with_nanoviz`** [demo.py:159-225]() uses the `google.genai` SDK in Vertex AI mode. It constructs a `types.GenerateContentConfig` with `response_modalities=["IMAGE"]` and an `ImageConfig` specifying the target `aspect_ratio` and `image_size`. The image is passed as `types.Part.from_bytes` alongside the text edit prompt.

The call is run in a thread via `asyncio.to_thread` to avoid blocking the Streamlit event loop. On success, raw image bytes are stored in `st.session_state["refined_image"]` and rendered with a Before/After comparison layout.

Sources: [demo.py:159-225](), [demo.py:694-805]()

---

## Result Display and Evolution Timeline

After generation completes, results are displayed in a 3-column grid [demo.py:630-640](). Each cell calls `display_candidate_result` [demo.py:273-365]().

### Final Image Selection Logic

`display_candidate_result` determines which image to display by scanning backwards through critic rounds [demo.py:283-299]():

```
for round_idx in [3, 2, 1, 0]:
    if f"target_diagram_critic_desc{round_idx}_base64_jpg" in result:
        use this as final_image_key
        break

if not found:
    if exp_mode == "demo_full":
        use "target_diagram_stylist_desc0_base64_jpg"
    else:
        use "target_diagram_desc0_base64_jpg"
```

This ensures the most-refined available image is always displayed, regardless of how many critic rounds completed.

### Evolution Timeline

**`get_evolution_stages`** [demo.py:228-271]() maps data dict keys to named pipeline stages:

| Stage name | Image key | Condition |
|------------|-----------|-----------|
| 📋 Planner | `target_diagram_desc0_base64_jpg` | Always included if present |
| ✨ Stylist | `target_diagram_stylist_desc0_base64_jpg` | Only if `exp_mode == "demo_full"` |
| 🔍 Critic Round 0 | `target_diagram_critic_desc0_base64_jpg` | If present in result |
| 🔍 Critic Round 1 | `target_diagram_critic_desc1_base64_jpg` | If present in result |
| 🔍 Critic Round 2 | `target_diagram_critic_desc2_base64_jpg` | If present in result |
| 🔍 Critic Round 3 | `target_diagram_critic_desc3_base64_jpg` | If present in result |

When more than one stage exists, they are shown inside an `st.expander` labeled "🔄 View Evolution Timeline (N stages)". Each stage expander shows:
- The stage image
- The text description (in a nested expander)
- Critic suggestions, if applicable — with a special `st.success` callout when the critic returned `"No changes needed."` [demo.py:349-352]()

Sources: [demo.py:228-365]()

---

## Data Dictionary Keys Used by the Demo

The demo reads from the same shared data dict that agents write to. For context on how these keys are produced, see [Agent Pipeline and Experiment Modes](#2.1) and individual agent pages.

| Key pattern | Written by | Read by demo |
|-------------|-----------|--------------|
| `target_diagram_desc0` | PlannerAgent | Evolution timeline, fallback final image |
| `target_diagram_desc0_base64_jpg` | VisualizerAgent | Evolution timeline, fallback final image |
| `target_diagram_stylist_desc0` | StylistAgent | Evolution timeline (demo_full only) |
| `target_diagram_stylist_desc0_base64_jpg` | VisualizerAgent | Evolution timeline, fallback for demo_full |
| `target_diagram_critic_desc{N}` | CriticAgent | Evolution timeline |
| `target_diagram_critic_desc{N}_base64_jpg` | VisualizerAgent | Evolution timeline, final image |
| `target_diagram_critic_suggestions{N}` (stored as `target_diagram_critic_suggestions{N}`) | CriticAgent | Critic suggestions display |

> **Note:** The key for critic suggestions uses the pattern `f"target_{task_name}_critic_suggestions{round_idx}"` [demo.py:262]().

Sources: [demo.py:233-270](), [demo.py:279-299]()

---

## Session State Keys

`st.session_state` persists data across Streamlit reruns within a session:

| Key | Type | Set when |
|-----|------|----------|
| `results` | `list[dict]` | After successful generation |
| `exp_mode` | `str` | After successful generation |
| `timestamp` | `str` | After successful generation |
| `json_file` | `str` | After JSON saved to disk |
| `method_content` | `str` | On "Generate Candidates" click |
| `caption` | `str` | On "Generate Candidates" click |
| `refined_image` | `bytes` | After successful image refinement |
| `refine_timestamp` | `str` | After successful image refinement |

Sources: [demo.py:549-594](), [demo.py:769-773]()

---

## Batch ZIP Download

After generation, a ZIP download button is rendered [demo.py:646-691](). It:

1. Iterates over all results
2. Applies the same final-image-selection logic as `display_candidate_result`
3. Converts each base64 image to PNG bytes via PIL
4. Packages them as `candidate_{id}.png` entries in a ZIP archive
5. Provides the archive via `st.download_button` with a timestamped filename

Sources: [demo.py:643-691]()

---

## Utility Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `clean_text(text)` | [demo.py:80-87]() | Strips UTF-8 surrogate characters from strings before display |
| `base64_to_image(b64_str)` | [demo.py:89-99]() | Decodes a base64 string (with optional data-URI prefix) to a PIL `Image` |
| `create_sample_inputs(...)` | [demo.py:101-122]() | Builds the list of input dicts for parallel processing |
| `process_parallel_candidates(...)` | [demo.py:124-157]() | Bootstraps `ExpConfig` + `PaperVizProcessor` and runs batch async processing |
| `refine_image_with_nanoviz(...)` | [demo.py:159-225]() | Calls Gemini image editing via Vertex AI |
| `get_evolution_stages(result, exp_mode)` | [demo.py:228-271]() | Extracts ordered list of pipeline stage dicts from a result |
| `display_candidate_result(result, candidate_id, exp_mode)` | [demo.py:273-365]() | Renders a single candidate card with image, download, and evolution timeline |

Sources: [demo.py:80-365]()

---

## Deployment Notes

When running via Docker, `demo.py` is the CMD entrypoint on port 8080 [Dockerfile:21](). The `scripts/run_demo.sh` helper serves on port 8501 [scripts/run_demo.sh:48]() and also creates empty stub `ref.json` files if the dataset directory is missing, allowing the demo to run without the PaperBananaBench dataset (retrieval will gracefully degrade).

For Docker and shell script deployment details, see [Deployment](#6).

Sources: [Dockerfile:21](), [scripts/run_demo.sh:36-48]()

---

# Page: Resources and Data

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

# Page: PaperBananaBench Dataset

# PaperBananaBench Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agents/planner_agent.py](agents/planner_agent.py)
- [agents/retriever_agent.py](agents/retriever_agent.py)

</details>



This page describes the structure, schema, and runtime access patterns of the **PaperBananaBench** dataset that lives under `data/PaperBananaBench/`. It covers what each file contains, how the JSON records are shaped, and which agents read from the dataset at runtime.

For documentation on *how agents use retrieved examples during generation* (including retrieval modes such as `auto`, `manual`, and `random`), see the Retriever Agent page ([3.1](#3.1)) and the Planner Agent page ([3.2](#3.2)). For evaluation prompts that are run against this dataset's ground-truth images, see [5.3](#5.3).

---

## Directory Layout

The dataset is placed under the repository root at `data/PaperBananaBench/` and is split by task type.

```
data/
└── PaperBananaBench/
    ├── diagram/
    │   ├── images/          ← ground-truth diagram images (PNG/JPG)
    │   ├── pdfs/            ← source academic paper PDFs
    │   ├── test.json        ← evaluation split
    │   ├── ref.json         ← candidate reference pool (auto/random retrieval)
    │   └── agent_selected_12.json  ← curated few-shot pool (manual retrieval)
    └── plot/
        ├── images/          ← ground-truth plot images
        ├── test.json        ← evaluation split
        └── ref.json         ← candidate reference pool
```

Sources: [README.md:137-186](), [agents/retriever_agent.py:78-135](), [agents/planner_agent.py:70-91]()

---

## File Schemas

### `ref.json` — Reference Candidate Pool

`ref.json` is a JSON array. Each element is a reference record. The fields differ slightly by task type, but share a common structure.

**Diagram record:**

| Field | Type | Description |
|---|---|---|
| `id` | `string` | Unique identifier, e.g. `"ref_1"`, `"ref_25"` |
| `content` | `string` | Methodology section text of the source paper |
| `visual_intent` | `string` | Figure caption of the diagram |
| `path_to_gt_image` | `string` | Relative path from the task directory to the ground-truth image file |

**Plot record:**

| Field | Type | Description |
|---|---|---|
| `id` | `string` | Unique identifier, e.g. `"ref_0"`, `"ref_42"` |
| `content` | `string` or JSON | Raw tabular or JSON data to be plotted |
| `visual_intent` | `string` | Desired plot description / visual intent |
| `path_to_gt_image` | `string` | Relative path from the task directory to the ground-truth image |

The diagram `ref.json` pool is capped at the first 200 records when building the retrieval prompt ([agents/retriever_agent.py:149-151]()). The plot pool has no such cap ([agents/retriever_agent.py:43-44]()).

Sources: [agents/retriever_agent.py:141-199](), [agents/planner_agent.py:68-91]()

---

### `agent_selected_12.json` — Manual Retrieval Pool

`agent_selected_12.json` is a JSON array of pre-curated reference examples. It uses the **same record schema** as `ref.json`. When `retrieval_setting = "manual"` is used, `RetrieverAgent._load_manual_references` reads this file and returns the first 10 items ([agents/retriever_agent.py:119-129]()).

| Detail | Value |
|---|---|
| Task support | Diagram only (plot manual mode not yet prepared) |
| Record schema | Same as `ref.json` |
| Default item count used | First 10 entries |
| Primary consumer | `RetrieverAgent._load_manual_references` |

Unlike `ref.json`, where the `PlannerAgent` later does a secondary disk lookup by `id`, records from `agent_selected_12.json` are passed in full as `data["retrieved_examples"]`, which lets `PlannerAgent` skip the secondary `ref.json` lookup ([agents/planner_agent.py:66-73]()).

Sources: [agents/retriever_agent.py:84-88](), [agents/retriever_agent.py:115-129](), [agents/planner_agent.py:66-73]()

---

### `test.json` — Evaluation Split

`test.json` contains the benchmark evaluation records. These are the inputs processed by `main.py` in batch mode. Each record follows the same `content` / `visual_intent` / `id` pattern, and may include an `path_to_gt_image` field that evaluation scripts use to compare generated images against human-drawn ground truth.

Sources: [README.md:137-186]()

---

## Record Schema Summary

The following diagram maps field names to the code locations that read them.

**Diagram: `ref.json` and `agent_selected_12.json` record schema vs. consumers**

```mermaid
graph TD
    subgraph "ref.json / agent_selected_12.json record"
        F_id["\"id\"\n(e.g. ref_1, ref_25)"]
        F_content["\"content\"\n(methodology section text)"]
        F_vi["\"visual_intent\"\n(figure caption)"]
        F_path["\"path_to_gt_image\"\n(relative image path)"]
    end

    subgraph "RetrieverAgent  (agents/retriever_agent.py)"
        R_auto["_retrieve_and_parse()\nbuilds candidate prompt\nusing id, visual_intent, content"]
        R_manual["_load_manual_references()\nreturns full records as retrieved_examples"]
        R_random["_load_random_references()\nextracts id list only"]
    end

    subgraph "PlannerAgent  (agents/planner_agent.py)"
        P_lookup["process()\nlooks up id in id_to_item dict\nreads content, visual_intent, path_to_gt_image"]
        P_image["process()\nopens image file at\nwork_dir/data/PaperBananaBench/{task}/{path_to_gt_image}"]
    end

    F_id --> R_auto
    F_vi --> R_auto
    F_content --> R_auto
    F_id --> R_manual
    F_id --> R_random
    F_id --> P_lookup
    F_content --> P_lookup
    F_vi --> P_lookup
    F_path --> P_image
```

Sources: [agents/retriever_agent.py:115-199](), [agents/planner_agent.py:66-119]()

---

## Runtime Access Patterns

The dataset is accessed at two distinct points in every pipeline run.

**Stage 1 — `RetrieverAgent.process()`**

`RetrieverAgent` reads `ref.json` to build the retrieval prompt (or `agent_selected_12.json` for manual mode). It resolves the path at [agents/retriever_agent.py:78]() using:

```
{exp_config.work_dir}/data/PaperBananaBench/{task_name}/ref.json
{exp_config.work_dir}/data/PaperBananaBench/{task_name}/agent_selected_12.json
```

If either file is absent, the agent degrades gracefully to `retrieval_setting = "none"` and returns empty lists ([agents/retriever_agent.py:80-88]()).

**Stage 2 — `PlannerAgent.process()`**

`PlannerAgent` performs a secondary `ref.json` lookup when `data["retrieved_examples"]` is empty (i.e., for `auto` and `random` retrieval settings). It opens the file, builds an `id_to_item` dictionary, and resolves the image path for each selected reference to load it as base64 ([agents/planner_agent.py:70-91]()).

The full runtime data flow through the dataset files is shown below.

**Diagram: Dataset file access during a full pipeline run**

```mermaid
sequenceDiagram
    participant CLI as "main.py / demo.py"
    participant RA as "RetrieverAgent\n(agents/retriever_agent.py)"
    participant PA as "PlannerAgent\n(agents/planner_agent.py)"
    participant FS as "data/PaperBananaBench/{task}/"

    CLI->>RA: "process(data, retrieval_setting)"
    alt "retrieval_setting == auto or random"
        RA->>FS: "open ref.json"
        FS-->>RA: "candidate_pool: List[record]"
        RA-->>CLI: "data[top10_references] = [id, ...]"
        RA-->>CLI: "data[retrieved_examples] = []"
    else "retrieval_setting == manual"
        RA->>FS: "open agent_selected_12.json"
        FS-->>RA: "examples[:10]: List[record]"
        RA-->>CLI: "data[top10_references] = [id, ...]"
        RA-->>CLI: "data[retrieved_examples] = [record, ...]"
    else "retrieval_setting == none"
        RA-->>CLI: "data[top10_references] = []"
        RA-->>CLI: "data[retrieved_examples] = []"
    end

    CLI->>PA: "process(data)"
    alt "data[retrieved_examples] is empty"
        PA->>FS: "open ref.json"
        FS-->>PA: "candidate_pool"
        PA->>PA: "id_to_item = {item[id]: item ...}"
        PA->>FS: "open each image at path_to_gt_image"
        FS-->>PA: "raw image bytes -> base64"
    else "data[retrieved_examples] populated"
        PA->>FS: "open each image at path_to_gt_image"
        FS-->>PA: "raw image bytes -> base64"
    end
    PA-->>CLI: "data[target_{task}_desc0]"
```

Sources: [agents/retriever_agent.py:61-113](), [agents/planner_agent.py:52-119]()

---

## Retrieval Setting vs. Dataset File Used

The `retrieval_setting` parameter (passed to `RetrieverAgent.process`) controls which dataset files are accessed.

| `retrieval_setting` | Files read by `RetrieverAgent` | Files read by `PlannerAgent` | `retrieved_examples` populated? |
|---|---|---|---|
| `auto` | `ref.json` | `ref.json` + images | No (PlannerAgent re-opens `ref.json`) |
| `random` | `ref.json` | `ref.json` + images | No |
| `manual` | `agent_selected_12.json` | images only | Yes (skips `ref.json` in Planner) |
| `none` | *(none)* | *(none)* | No |

Sources: [agents/retriever_agent.py:90-113](), [agents/planner_agent.py:66-73]()

---

## Obtaining the Dataset

The PaperBananaBench dataset is published on HuggingFace at `dwzhu/PaperBananaBench`. Once downloaded, place it under `data/PaperBananaBench/` relative to the repository root so that paths constructed using `exp_config.work_dir` resolve correctly.

The system is designed to function without the dataset. When `ref.json` or `agent_selected_12.json` are absent, `RetrieverAgent` falls back to `retrieval_setting = "none"` and the pipeline continues without few-shot reference examples ([agents/retriever_agent.py:80-88]()).

Sources: [README.md:43-46](), [agents/retriever_agent.py:76-88]()

---

# Page: Style Guides

# Style Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [style_guides/generate_category_style_guide.py](style_guides/generate_category_style_guide.py)
- [style_guides/neurips2025_diagram_style_guide.md](style_guides/neurips2025_diagram_style_guide.md)
- [style_guides/neurips2025_plot_style_guide.md](style_guides/neurips2025_plot_style_guide.md)

</details>



This page documents the two NeurIPS 2025 style guide files shipped with PaperVizAgent and the script used to generate them. These guides are consumed at runtime by `StylistAgent` and `PolishAgent` to apply aesthetic conventions to generated visuals.

For information about how `StylistAgent` incorporates a style guide into its prompt, see [Stylist Agent](#3.3). For how `PolishAgent` uses the style guide in a two-step refinement pass, see [Polish Agent](#3.7).

---

## Style Guide Files

Two Markdown files are located in `style_guides/`:

| File | Task Type | Consumed By |
|------|-----------|-------------|
| `style_guides/neurips2025_diagram_style_guide.md` | `diagram` | `StylistAgent`, `PolishAgent` |
| `style_guides/neurips2025_plot_style_guide.md` | `plot` | `StylistAgent`, `PolishAgent` |

Both files are read from disk at agent call time rather than embedded in the source code. This means the guides can be updated independently of the agent logic.

**Diagram showing the style guide files and their consumers in code:**

```mermaid
graph TD
    subgraph "style_guides/"
        SG_DIAG["neurips2025_diagram_style_guide.md"]
        SG_PLOT["neurips2025_plot_style_guide.md"]
    end

    subgraph "agents/"
        SA["StylistAgent\nagents/stylist_agent.py"]
        PA["PolishAgent\nagents/polish_agent.py"]
    end

    SG_DIAG -->|"task_name == diagram"| SA
    SG_PLOT -->|"task_name == plot"| SA
    SG_DIAG -->|"task_name == diagram"| PA
    SG_PLOT -->|"task_name == plot"| PA
```

Sources: [style_guides/neurips2025_diagram_style_guide.md:1-105](), [style_guides/neurips2025_plot_style_guide.md:1-90]()

---

## Diagram Style Guide: Content Summary

File: `style_guides/neurips2025_diagram_style_guide.md`

The guide is organized into four sections:

**1. The "NeurIPS Look"** — Describes the overarching aesthetic as "Soft Tech & Scientific Pastels": light pastel zone backgrounds, reserved saturation for key active elements, clean modularity, and left-to-right narrative flow.

**2. Detailed Style Options**

| Dimension | Key Observations |
|-----------|-----------------|
| **Color Palettes** | Very light pastels (~10–15% opacity) for background zones. Medium saturation for active modules (Blue/Orange, Teal/Pink). High saturation reserved for errors/loss/ground truth. |
| **Shapes & Containers** | Rounded rectangles (5–10px radius) dominate (~80%) for process nodes. 3D cuboids for tensors. Cylinders strictly for databases/buffers. Dashed borders for logical scopes. |
| **Lines & Arrows** | Orthogonal/elbow connectors for network architectures. Curved/Bezier for system logic and feedback loops. Dashed lines universally for auxiliary flow (gradients, skip connections). |
| **Typography & Icons** | Sans-Serif (Bold) for module labels. Serif/Italic for math variables. Icons for state: 🔥/⚡ for trainable, ❄️/🔒 for frozen. |

**3. Common Pitfalls** — Includes: "PowerPoint Default" blue/orange with heavy black outlines, font mixing (Times New Roman for labels), mixing 2D and 3D without reason, saturated primary backgrounds, and ambiguous arrow styles.

**4. Domain-Specific Styles** — Three profiles:

| Domain | Vibe | Key Visual Elements |
|--------|------|---------------------|
| Agent / LLM | Illustrative, narrative, "cartoony" | Chat bubbles, document icons, robot/human avatars |
| Computer Vision / 3D | Spatial, dense, geometric | Frustums, ray lines, point clouds, Viridis heatmaps |
| Theoretical / Optimization | Minimalist, abstract, "textbook" | Graph nodes (circles), manifolds, grayscale + one highlight color |

Sources: [style_guides/neurips2025_diagram_style_guide.md:1-105]()

---

## Plot Style Guide: Content Summary

File: `style_guides/neurips2025_plot_style_guide.md`

**1. The "NeurIPS Look"** — Precision, accessibility, and high contrast. White backgrounds preferred. Strong emphasis on distinguishing data via texture (patterns) and shape (markers) in addition to color, for colorblind accessibility.

**2. Detailed Style Options**

| Dimension | Key Observations |
|-----------|-----------------|
| **Color Palettes** | Soft pastels or muted earth tones for categorical data. Viridis/Magma/Plasma for sequential heatmaps. Coolwarm for diverging. Jet/Rainbow explicitly avoided. |
| **Axes & Grids** | Dashed (`--`) or dotted (`:`) light gray grid lines, rendered behind data. Full "boxed" or minimalist "open" (no top/right spines) spine styles accepted. |
| **Typography** | Exclusively Sans-Serif. X-axis label rotation at 45° only when needed to prevent overlap. |
| **Legends** | Internal (top-left/top-right) or single-row horizontal above the plot. Direct labeling on bars/lines preferred over forcing legend lookups. |

**3. Type-Specific Guidelines**

| Chart Type | Key Rules |
|------------|-----------|
| Bar Chart | Black outlines (high-definition) or borderless. Black flat-cap error bars. |
| Line Chart | Geometric markers at each data point required. Shaded bands for uncertainty. Dashed lines for baselines/theoretical limits. |
| Pie / Donut | Donut preferred over pie. Thick white separators. Slice explosion for emphasis. |
| Scatter Plot | Different marker shapes for categorical encoding. Solid, fully opaque markers. |
| Heatmap | Square aspect ratio. Exact value annotated inside each cell. Borderless or thin white cell separators. |
| Radar Chart | Translucent polygon fill (alpha ~0.2). Solid darker outer boundary. |
| Dot / Lollipop | Dots connected to axis by thin line, as modern alternative to bar charts. |

**4. Common Pitfalls** — 3D bar effects, Jet/Rainbow colormap, lines without markers on sparse data, over-reliance on color alone, solid black grid lines.

Sources: [style_guides/neurips2025_plot_style_guide.md:1-90]()

---

## Generating Style Guides: `generate_category_style_guide.py`

The file `style_guides/generate_category_style_guide.py` is a standalone offline script used to produce the two Markdown style guides from a corpus of reference images in the PaperBananaBench dataset. It is not executed during normal agent pipeline runs.

### Configuration Constants

[style_guides/generate_category_style_guide.py:23-48]()

| Constant | Purpose |
|----------|---------|
| `MODE` | Either `"plot"` or `"diagram"`. Controls which prompts and output file are used. |
| `INPUT_JSON_PATH` | Path to `data/PaperBananaBench/{MODE}/ref.json` — the source of ground-truth image paths. |
| `OUTPUT_REPORT_PATH` | Output path: `style_guides/neurips2025_{MODE}_style_guide.md`. |
| `BATCH_OUTPUT_DIR` | Intermediate per-batch analysis files saved under `tmp/style_analysis_all/`. |
| `NUM_SAMPLES` | Integer cap on how many images to process (`50` by default, `None` for all). |
| `BATCH_SIZE` | Number of images per API call (default: `20`). |
| `CONCURRENCY_LIMIT` | Max simultaneous Gemini API requests (default: `5`), enforced by an `asyncio.Semaphore`. |

### Prompts

Four prompts are defined and selected based on `MODE`:

| Prompt Variable | Used When | Role |
|----------------|-----------|------|
| `DIAGRAM_BATCH_ANALYSIS_PROMPT` | `MODE == "diagram"` | Per-batch: asks model to describe visual style across 5 dimensions (color, shapes, lines, layout, typography). |
| `PLOT_BATCH_ANALYSIS_PROMPT` | `MODE == "plot"` | Per-batch: asks model to describe plot aesthetics across 5 dimensions (color, axes, data types, layout, typography). |
| `DIAGRAM_FINAL_SUMMARY_PROMPT` | `MODE == "diagram"` | Final synthesis: instructs model to produce a structured aesthetics guide from all batch reports. Explicitly instructs the model **not** to create rigid semantic color-to-component bindings. |
| `PLOT_FINAL_SUMMARY_PROMPT` | `MODE == "plot"` | Final synthesis: structured guide with "NeurIPS Look" overview, type-specific rules, and common pitfalls. |

Sources: [style_guides/generate_category_style_guide.py:53-176]()

### Generation Pipeline

**Diagram showing the generation pipeline function calls and data flow:**

```mermaid
flowchart TD
    CFG["MODE = plot OR diagram\nINPUT_JSON_PATH = ref.json\nOUTPUT_REPORT_PATH = .md"]

    subgraph "main_task()"
        LOAD["Load ref.json\nextract path_to_gt_image\nresolve via DATA_DIR"]
        SAMPLE["Apply NUM_SAMPLES limit\nsplit into BATCH_SIZE chunks"]
        SEM["asyncio.Semaphore(CONCURRENCY_LIMIT)"]

        subgraph "analyze_batch(sem, batch_index, image_paths)"
            READ["Read image bytes\ncreate types.Part.from_bytes()"]
            CALL["client.aio.models.generate_content()\nmodel=MODEL_NAME\nBATCH_ANALYSIS_PROMPT"]
            SAVE["Write to\nBATCH_OUTPUT_DIR/batch_N.txt"]
        end

        GATHER["tqdm.gather() all analyze_batch tasks"]
        SYNTH["client.aio.models.generate_content()\nFINAL_SUMMARY_PROMPT.format(all_reports=...)"]
        OUT["Write to OUTPUT_REPORT_PATH\nneurips2025_{MODE}_style_guide.md"]
    end

    CFG --> LOAD --> SAMPLE --> SEM --> READ --> CALL --> SAVE --> GATHER --> SYNTH --> OUT
```

Sources: [style_guides/generate_category_style_guide.py:181-307]()

### Two-Phase Processing

The script operates in two distinct phases:

1. **Batch Analysis Phase**: `analyze_batch()` sends groups of images to the Gemini API alongside `BATCH_ANALYSIS_PROMPT`. Each batch produces a bullet-point visual design summary for that group of images. Results are saved to `BATCH_OUTPUT_DIR` as `batch_0.txt`, `batch_1.txt`, etc.

2. **Synthesis Phase**: All batch reports are concatenated and sent to Gemini with `FINAL_SUMMARY_PROMPT`. This produces the final human-readable Markdown style guide saved to `OUTPUT_REPORT_PATH`.

The synthesis prompts contain explicit anti-pattern instructions — for example, `DIAGRAM_FINAL_SUMMARY_PROMPT` instructs the model to avoid creating rigid semantic bindings like "Light Blue is standard for encoders" and to present color as aesthetic options, not functional rules.

[style_guides/generate_category_style_guide.py:130-164]()

Sources: [style_guides/generate_category_style_guide.py:181-307]()

---

## Runtime Integration

The style guide files are plain Markdown files read from disk at agent call time. The agents do not parse them structurally — the full text is injected into the LLM prompt as context.

```mermaid
sequenceDiagram
    participant SA as "StylistAgent\n(agents/stylist_agent.py)"
    participant FS as "File System\nstyle_guides/"
    participant GM as "Gemini LLM"

    SA->>FS: "open(neurips2025_{task}_style_guide.md)"
    FS-->>SA: "style_guide_text (full Markdown)"
    SA->>SA: "build user_prompt with\nstyle_guide_text + planner description"
    SA->>GM: "call_gemini_with_retry_async(system_prompt, user_prompt)"
    GM-->>SA: "target_{task}_stylist_desc0"
```

Sources: [style_guides/neurips2025_diagram_style_guide.md:1-1](), [style_guides/neurips2025_plot_style_guide.md:1-1]()

---

# Page: Evaluation Prompts

# Evaluation Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompts/diagram_eval_prompts.py](prompts/diagram_eval_prompts.py)
- [prompts/plot_eval_prompts.py](prompts/plot_eval_prompts.py)

</details>



This page documents the LLM-based evaluation prompts used to compare model-generated visualizations against human-drawn ground truth. These prompts are defined in `prompts/diagram_eval_prompts.py` and `prompts/plot_eval_prompts.py`, and are consumed by the `visualize/show_referenced_eval.py` script to produce win/loss/tie judgments across four quality dimensions.

This page covers prompt structure, criteria definitions, veto rules, and output schema. For information about the benchmark dataset that supplies the ground truth images, see [PaperBananaBench Dataset](#5.1). For the style guides used during generation (not evaluation), see [Style Guides](#5.2).

---

## Evaluation Framework Overview

The system uses a **referenced comparison** paradigm: a language model acts as a judge that receives both a human-drawn visualization and a model-generated visualization, then picks a winner along each dimension. This is a pairwise evaluation — it does not assign absolute scores.

Two task types are supported, each with four evaluation criteria:

| Task | Prompt Module |
|---|---|
| `diagram` | `prompts/diagram_eval_prompts.py` |
| `plot` | `prompts/plot_eval_prompts.py` |

| Criterion | Diagram Prompt Constant | Plot Prompt Constant |
|---|---|---|
| Faithfulness | `DIAGRAM_REFERENCED_COMPARISON_FAITHFULNESS_SYSTEM_PROMPT` | `PLOT_REFERENCED_COMPARISON_FAITHFULNESS_SYSTEM_PROMPT` |
| Conciseness | `DIAGRAM_REFERENCED_COMPARISON_CONCISENESS_SYSTEM_PROMPT` | `PLOT_REFERENCED_COMPARISON_CONCISENESS_SYSTEM_PROMPT` |
| Readability | `DIAGRAM_REFERENCED_COMPARISON_READABILITY_SYSTEM_PROMPT` | `PLOT_REFERENCED_COMPARISON_READABILITY_SYSTEM_PROMPT` |
| Aesthetics | `DIAGRAM_REFERENCED_COMPARISON_AESTHETICS_SYSTEM_PROMPT` | `PLOT_REFERENCED_COMPARISON_AESTHETICS_SYSTEM_PROMPT` |

Sources: [prompts/diagram_eval_prompts.py:1-209](), [prompts/plot_eval_prompts.py:1-247]()

---

## Prompt Structure

Each prompt is a system prompt sent to an LLM judge. Every prompt follows a fixed five-section template:

**Diagram mapping to code — prompt architecture:**

```mermaid
graph TD
    subgraph "prompts/diagram_eval_prompts.py"
        DF["DIAGRAM_REFERENCED_COMPARISON_FAITHFULNESS_SYSTEM_PROMPT"]
        DC["DIAGRAM_REFERENCED_COMPARISON_CONCISENESS_SYSTEM_PROMPT"]
        DR["DIAGRAM_REFERENCED_COMPARISON_READABILITY_SYSTEM_PROMPT"]
        DA["DIAGRAM_REFERENCED_COMPARISON_AESTHETICS_SYSTEM_PROMPT"]
    end

    subgraph "prompts/plot_eval_prompts.py"
        PF["PLOT_REFERENCED_COMPARISON_FAITHFULNESS_SYSTEM_PROMPT"]
        PC["PLOT_REFERENCED_COMPARISON_CONCISENESS_SYSTEM_PROMPT"]
        PR["PLOT_REFERENCED_COMPARISON_READABILITY_SYSTEM_PROMPT"]
        PA["PLOT_REFERENCED_COMPARISON_AESTHETICS_SYSTEM_PROMPT"]
    end

    subgraph "Prompt Sections"
        R["Role"]
        I["Inputs"]
        CD["Core Definition"]
        VR["Veto Rules"]
        OUT["Output Format (JSON)"]
    end

    DF & DC & DR & DA & PF & PC & PR & PA --> R
    DF & DC & DR & DA & PF & PC & PR & PA --> I
    DF & DC & DR & DA & PF & PC & PR & PA --> CD
    DF & DC & DR & DA & PF & PC & PR & PA --> VR
    DF & DC & DR & DA & PF & PC & PR & PA --> OUT
```

Sources: [prompts/diagram_eval_prompts.py:15-208](), [prompts/plot_eval_prompts.py:15-243]()

---

## Input Requirements by Criterion and Task

Each criterion receives a different subset of inputs. Text fields are populated at call time; image fields contain base64-encoded images of both the human and model visualizations.

**Input matrix — diagram task:**

| Criterion | Method Section | Diagram Caption | Human Image | Model Image |
|---|:---:|:---:|:---:|:---:|
| Faithfulness | ✓ | ✓ | ✓ | ✓ |
| Conciseness | ✓ | ✓ | ✓ | ✓ |
| Readability | — | ✓ | ✓ | ✓ |
| Aesthetics | — | ✓ | ✓ | ✓ |

**Input matrix — plot task:**

| Criterion | Raw Data | Plot Brief Description | Human Image | Model Image |
|---|:---:|:---:|:---:|:---:|
| Faithfulness | ✓ | ✓ | ✓ | ✓ |
| Conciseness | ✓ | ✓ | ✓ | ✓ |
| Readability | — | ✓ | ✓ | ✓ |
| Aesthetics | — | ✓ | ✓ | ✓ |

Readability and Aesthetics do not require raw data or method text because they assess visual properties only.

Sources: [prompts/diagram_eval_prompts.py:19-23](), [prompts/diagram_eval_prompts.py:66-70](), [prompts/diagram_eval_prompts.py:113-116](), [prompts/diagram_eval_prompts.py:170-173](), [prompts/plot_eval_prompts.py:19-23](), [prompts/plot_eval_prompts.py:69-73](), [prompts/plot_eval_prompts.py:131-134](), [prompts/plot_eval_prompts.py:186-189]()

---

## Criteria Definitions

### Faithfulness

**Diagram:** Technical alignment between the diagram and the paper's content. A faithful diagram preserves the core logic flow and module interactions from the Method Section, adheres to the figure scope in the Caption, and introduces no fabrication. Smart simplification (e.g., a single block for a standard module) is explicitly allowed and does not reduce faithfulness.

**Plot:** Accuracy with which the plot represents the underlying raw data. The human-drawn plot is treated as the ground truth by definition, since the raw data itself was extracted from it. The model plot is evaluated against that baseline.

Sources: [prompts/diagram_eval_prompts.py:26-29](), [prompts/plot_eval_prompts.py:26-31]()

---

### Conciseness

**Diagram:** Visual signal-to-noise ratio. A concise diagram acts as a high-level visual abstraction, using structural shorthand (arrows, grouping, keywords) rather than dense text or raw equations.

**Plot:** Presence of only the necessary information. Standard decorative elements (grid lines, tick marks, error bars, plot spines) are explicitly *not* conciseness issues. The criterion targets genuinely redundant content.

Sources: [prompts/diagram_eval_prompts.py:73-78](), [prompts/plot_eval_prompts.py:76-90]()

---

### Readability

**Diagram:** Ease of extracting and navigating information. Readability is described in the prompts as a "baseline requirement, not a differentiator." The prompt instructs the judge to default to "Both are good" unless a clear veto-level violation exists.

**Plot:** Ease of extracting and interpreting data and key findings. Same "baseline requirement" framing applies. The prompt warns the judge not to pick a winner based on minor stylistic preferences.

Sources: [prompts/diagram_eval_prompts.py:119-122](), [prompts/plot_eval_prompts.py:138-141]()

---

### Aesthetics

**Diagram:** Visual polish, professional maturity, and design harmony meeting top-tier AI conference standards (NeurIPS, CVPR). Focuses on visual hierarchy, white space, typography consistency, and color harmony.

**Plot:** Visual appeal including color schemes, font choices, line styles, layout harmony, and rendering quality. The prompt explicitly allows diverse aesthetic styles and warns against penalizing standard practices like legends, full-box borders, hatching, serif fonts, or visible grid lines.

Sources: [prompts/diagram_eval_prompts.py:175-178](), [prompts/plot_eval_prompts.py:193-210]()

---

## Veto Rules

Each criterion defines a set of "red lines." A violation of any veto rule immediately fails that criterion for that diagram, regardless of other qualities.

**Diagram veto rules by criterion:**

```mermaid
graph TD
    subgraph "Faithfulness Vetos (diagram)"
        DF1["Major Hallucination\n(invented modules/connections)"]
        DF2["Logical Contradiction\n(reversed flow, missing connections)"]
        DF3["Scope Violation\n(content inconsistent with Caption)"]
        DF4["Gibberish Content\n(nonsensical labels, broken LaTeX)"]
    end

    subgraph "Conciseness Vetos (diagram)"
        DC1["Textual Overload\n(boxes with >15-word text)"]
        DC2["Literal Copying\n(box-ified Method text)"]
        DC3["Math Dump\n(raw equations instead of blocks)"]
    end

    subgraph "Readability Vetos (diagram)"
        DR1["Visual Noise\n(figure title in pixels, watermarks)"]
        DR2["Occlusion and Overlap"]
        DR3["Chaotic Routing\n(spaghetti arrows)"]
        DR4["Illegible Font Size"]
        DR5["Low Contrast"]
        DR6["Inefficient Layout\n(protruding elements, dead zones)"]
        DR7["Black Background"]
    end

    subgraph "Aesthetics Vetos (diagram)"
        DA1["Low Quality Artifacts\n(grid backgrounds, pixelation)"]
        DA2["Jarring Color Violations\n(neon colors, inconsistent schemes)"]
        DA3["Amateurish Styling\n(bubbly, clip-art)"]
        DA4["Inconsistent Typography"]
        DA5["Black Background"]
    end
```

Sources: [prompts/diagram_eval_prompts.py:30-36](), [prompts/diagram_eval_prompts.py:77-82](), [prompts/diagram_eval_prompts.py:123-139](), [prompts/diagram_eval_prompts.py:179-185]()

---

**Plot veto rules by criterion:**

```mermaid
graph TD
    subgraph "Faithfulness Vetos (plot)"
        PF1["Data Distortion\n(wrong values, misleading scales)"]
        PF2["Label Fabrication\n(wrong metric names)"]
        PF3["Missing Critical Information\n(absent axes, legends, series)"]
        PF4["Wrong Chart Type"]
        PF5["Gibberish Content"]
        PF6["Fabricated Statistical Indicators\n(unsupported error bars)"]
    end

    subgraph "Conciseness Vetos (plot)"
        PC1["Redundant Labeling\n(bar values + many bars)"]
        PC2["Unnecessary Subplots"]
        PC3["Text Overload\n(verbose labels, long annotations)"]
    end

    subgraph "Readability Vetos (plot)"
        PR1["Visual Noise\n(figure title in pixels, watermarks)"]
        PR2["Missing or Unlabeled Axes"]
        PR3["Illegible Text\n(overlap, insufficient contrast)"]
        PR4["Poor Color Discrimination"]
        PR5["No Legend when needed"]
        PR6["Low Contrast"]
        PR7["Invisible Data Elements"]
        PR8["Legend Blocking Data"]
    end

    subgraph "Aesthetics Vetos (plot)"
        PA1["Low Quality Artifacts\n(pixelation, blurry elements)"]
        PA2["Unprofessional Color Schemes\n(default Excel/matplotlib)"]
        PA3["Inconsistent Styling"]
        PA4["Default Software Appearance"]
        PA5["Black Background"]
        PA6["Excessive 3D Effects"]
        PA7["Aspect Ratio Distortion"]
    end
```

Sources: [prompts/plot_eval_prompts.py:33-42](), [prompts/plot_eval_prompts.py:91-103](), [prompts/plot_eval_prompts.py:144-155](), [prompts/plot_eval_prompts.py:212-221]()

---

## Valid Winner Values by Criterion

The set of valid `winner` values differs between criteria and task types. Plot Faithfulness has a restricted set because the human-drawn plot is treated as the ground truth.

| Task | Criterion | Valid `winner` Values |
|---|---|---|
| diagram | Faithfulness | `"Model"` \| `"Human"` \| `"Both are good"` \| `"Both are bad"` |
| diagram | Conciseness | `"Model"` \| `"Human"` \| `"Both are good"` \| `"Both are bad"` |
| diagram | Readability | `"Model"` \| `"Human"` \| `"Both are good"` \| `"Both are bad"` |
| diagram | Aesthetics | `"Model"` \| `"Human"` \| `"Both are good"` \| `"Both are bad"` |
| plot | Faithfulness | `"Human"` \| `"Both are good"` (**only**) |
| plot | Conciseness | `"Model"` \| `"Human"` \| `"Both are good"` \| `"Both are bad"` |
| plot | Readability | `"Model"` \| `"Human"` \| `"Both are good"` \| `"Both are bad"` |
| plot | Aesthetics | `"Model"` \| `"Human"` \| `"Both are good"` \| `"Both are bad"` |

The plot Faithfulness restriction is because the raw data is extracted *from* the human-drawn plot, making the human plot definitionally correct. A model plot can only match or fail to match that baseline — it cannot be rated better.

Sources: [prompts/diagram_eval_prompts.py:54-59](), [prompts/plot_eval_prompts.py:44-51](), [prompts/plot_eval_prompts.py:57-63]()

---

## JSON Output Schema

All eight prompts require the LLM judge to respond in a strict JSON format. The schema is identical across all criteria:

```json
{
    "comparison_reasoning": "<structured reasoning string>",
    "winner": "<winner value>"
}
```

The `comparison_reasoning` field must follow a fixed internal structure: one section evaluating the human visualization, one section evaluating the model visualization, and a conclusion. The exact template varies by criterion:

| Criterion | `comparison_reasoning` Structure |
|---|---|
| Faithfulness | `"Faithfulness of Human: ...; Faithfulness of Model: ...; Conclusion: ..."` |
| Conciseness | `"Conciseness of Human: ...; Conciseness of Model: ...; Conclusion: ..."` |
| Readability | `"Readability of Human: ...; Readability of Model: ...; Conclusion: ..."` |
| Aesthetics | `"Aesthetics of Human: ...; Aesthetics of Model: ...; Conclusion: ..."` |

Sources: [prompts/diagram_eval_prompts.py:49-59](), [prompts/diagram_eval_prompts.py:93-104](), [prompts/diagram_eval_prompts.py:153-164](), [prompts/diagram_eval_prompts.py:196-207]()

---

## Relationship to the Visualize Scripts

The evaluation prompts are not called during generation. They are consumed by the evaluation/visualization tooling after generation has completed.

```mermaid
flowchart LR
    subgraph "Generation (main.py / demo.py)"
        GEN["PaperVizProcessor\n(utils/paperviz_processor.py)"]
        OUT["results/ directory\n(data dicts with base64_jpg keys)"]
        GEN --> OUT
    end

    subgraph "Evaluation"
        EVAL["utils/eval_toolkits.py"]
        DP["prompts/diagram_eval_prompts.py\nDIAGRAM_REFERENCED_COMPARISON_*"]
        PP["prompts/plot_eval_prompts.py\nPLOT_REFERENCED_COMPARISON_*"]
        EVAL --> DP
        EVAL --> PP
    end

    subgraph "Visualization"
        VIZ["visualize/show_referenced_eval.py"]
        VIZ --> EVAL
    end

    OUT --> VIZ
    DATA["data/PaperBananaBench/\n(ground truth human images)"] --> VIZ
```

The `show_referenced_eval.py` script loads saved generation results, pairs each model output with the corresponding human-drawn ground truth from the PaperBananaBench dataset, then calls the LLM judge using the prompts in `prompts/` via `utils/eval_toolkits.py`. Results are displayed as pairwise win/loss/tie counts per criterion.

Sources: [README.md:127-135](), [prompts/diagram_eval_prompts.py:1-14](), [prompts/plot_eval_prompts.py:1-14]()

---

## Default Behavior for Readability and Conciseness

Both Readability and Conciseness prompts include an explicit instruction to the LLM judge: if neither visualization violates a veto rule, the judge **must** default to `"Both are good"`. This design choice prevents the judge from picking a winner based on minor stylistic preferences, reserving `"Model"` or `"Human"` outcomes for cases with clear, substantive differences.

This is stated explicitly in both task variants of those two prompts:

- Diagram Readability: `"If neither diagram violates any Veto Rules, you MUST default to 'Both are good'."`
- Plot Readability: same instruction
- Diagram Conciseness: `"Do not force a winner if both diagrams fail the Core Definition."`
- Plot Conciseness: `"Conciseness is a strict pass/fail criterion based ONLY on Veto Rules. If neither plot violates any Veto Rules, you MUST default to 'Both are good'."`

Sources: [prompts/diagram_eval_prompts.py:143-151](), [prompts/plot_eval_prompts.py:103-111](), [prompts/plot_eval_prompts.py:156-166]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [scripts/run_demo.sh](scripts/run_demo.sh)
- [scripts/run_main.sh](scripts/run_main.sh)

</details>



This page covers the two mechanisms for deploying and running PaperVizAgent: a **Docker container** for reproducible, portable deployment, and **shell scripts** (`run_demo.sh`, `run_main.sh`) for lightweight local use. Both ultimately run the same underlying application described in pages [4.1](#4.1) and [4.2](#4.2); deployment only concerns environment setup and process launch.

For information about configuring API keys and model settings consumed by the running application, see [Configuration](#1.2). For information about the CLI arguments accepted by `main.py`, see [CLI](#4.1). For the Streamlit interface, see [Interactive Demo](#4.2).

---

## Deployment Options

There are two ways to launch PaperVizAgent:

| Method | Entry Point | Port | Suitable For |
|---|---|---|---|
| Docker container | `Dockerfile` → `demo.py` | 8080 | Cloud / reproducible deployment |
| Shell script: demo | `scripts/run_demo.sh` | 8501 | Local interactive use |
| Shell script: CLI | `scripts/run_main.sh` | N/A | Local batch evaluation |

---

## Docker Deployment

The `Dockerfile` packages PaperVizAgent as a self-contained image running the Streamlit demo on port **8080**.

**Dockerfile: Build Steps**

```mermaid
flowchart TD
    BASE["FROM python:3.12-slim"]
    WORKDIR["WORKDIR /app\nENV PYTHONUNBUFFERED=1"]
    COPY_REQ["COPY requirements.txt ."]
    INSTALL["RUN pip install --no-cache-dir -r requirements.txt"]
    COPY_APP["COPY . ."]
    MKDIR["RUN mkdir -p data/PaperBananaBench/diagram\ndata/PaperBananaBench/plot\nchmod -R 777 data"]
    EXPOSE["EXPOSE 8080"]
    CMD["CMD streamlit run demo.py\n--server.port 8080\n--server.address 0.0.0.0"]

    BASE --> WORKDIR --> COPY_REQ --> INSTALL --> COPY_APP --> MKDIR --> EXPOSE --> CMD
```

Sources: [Dockerfile:1-22]()

### Build and Run

```bash
# Build the image
docker build -t papervizagent .

# Run the container, passing API keys as environment variables
docker run -p 8080:8080 \
  -e GOOGLE_API_KEY="..." \
  -e OPENAI_API_KEY="..." \
  -e ANTHROPIC_API_KEY="..." \
  papervizagent
```

The Streamlit interface is then available at `http://localhost:8080`.

### Data Directory Provisioning

The `Dockerfile` creates the dataset directory tree at image build time [Dockerfile:15]():

```
data/
└── PaperBananaBench/
    ├── diagram/
    └── plot/
```

This ensures the application starts without errors even when the PaperBananaBench dataset is not mounted. Agents that require dataset files (`RetrieverAgent`, `PlannerAgent`) will operate in a degraded mode without reference examples. To provide the full dataset, mount it at runtime:

```bash
docker run -p 8080:8080 \
  -v /path/to/PaperBananaBench:/app/data/PaperBananaBench \
  -e GOOGLE_API_KEY="..." \
  papervizagent
```

### Environment Variables in the Container

API keys are not baked into the image. They must be supplied at runtime via environment variables. The application reads them in `demo.py` and `utils/config.py`. See [Configuration](#1.2) for the full list of recognized variables.

---

## Shell Scripts

The `scripts/` directory provides two bash scripts that automate environment setup and process launch for local use. Both scripts share a common setup sequence before diverging at the final command.

**Shell Script Execution Flow**

```mermaid
flowchart TD
    subgraph "scripts/run_demo.sh"
        D1["Resolve PROJECT_ROOT\nfrom BASH_SOURCE"]
        D2["Check for .venv\n(create with uv venv if missing)"]
        D3["source .venv/bin/activate"]
        D4["uv pip install -r requirements.txt"]
        D5["mkdir -p data/PaperBananaBench/diagram\nmkdir -p data/PaperBananaBench/plot"]
        D6["Initialize empty ref.json files\nif missing"]
        D7["streamlit run demo.py\n--server.port 8501\n--server.address 0.0.0.0"]
        D1 --> D2 --> D3 --> D4 --> D5 --> D6 --> D7
    end

    subgraph "scripts/run_main.sh"
        M1["Check for .venv\n(create with uv venv if missing)"]
        M2["source .venv/bin/activate"]
        M3["uv pip install -r requirements.txt"]
        M4["mkdir -p data/PaperBananaBench/diagram\nmkdir -p data/PaperBananaBench/plot"]
        M5["Initialize empty ref.json files\nif missing"]
        M6["python main.py\n--exp_mode dev_full\n--split_name test-xs\n--task_name diagram\n--retrieval_setting auto\n--max_critic_rounds 1"]
        M1 --> M2 --> M3 --> M4 --> M5 --> M6
    end
```

Sources: [scripts/run_demo.sh:1-48](), [scripts/run_main.sh:1-43]()

### `run_demo.sh` — Interactive Demo

[scripts/run_demo.sh:1-48]()

Launches the Streamlit interface locally on port **8501**. Key behaviors:

- Resolves the project root relative to the script's own location, so it can be invoked from any working directory.
- Creates `.venv` using `uv` if absent.
- Idempotently installs `requirements.txt` on every run.
- Creates `data/PaperBananaBench/diagram/` and `data/PaperBananaBench/plot/` with empty `ref.json` stubs if those files do not exist, preventing startup errors in the retriever.

### `run_main.sh` — Batch CLI

[scripts/run_main.sh:1-43]()

Activates the environment and invokes `main.py` with a pre-configured set of arguments. The hardcoded defaults are:

| Argument | Value |
|---|---|
| `--exp_mode` | `dev_full` |
| `--split_name` | `test-xs` |
| `--task_name` | `diagram` |
| `--retrieval_setting` | `auto` |
| `--max_critic_rounds` | `1` |

These defaults are a starting point. Edit [scripts/run_main.sh:42]() to change the arguments before running. For the full argument reference, see [CLI](#4.1).

---

## Port Summary

| Deployment Method | Bound Address | Port |
|---|---|---|
| `Dockerfile` / `docker run` | `0.0.0.0` | **8080** |
| `scripts/run_demo.sh` | `0.0.0.0` | **8501** |
| `streamlit run demo.py` (manual) | Streamlit default | **8501** |
| `python main.py` | N/A (no HTTP server) | — |

---

## Deployment Entry-Point Map

The diagram below maps deployment mechanisms to the code they ultimately invoke.

```mermaid
flowchart LR
    subgraph "Deployment Mechanisms"
        DOCKER["Dockerfile\nCMD: streamlit run demo.py\nport 8080"]
        SH_DEMO["scripts/run_demo.sh\nstreamlit run demo.py\nport 8501"]
        SH_MAIN["scripts/run_main.sh\npython main.py"]
    end

    subgraph "Application Entry Points"
        DEMO_PY["demo.py\n(Streamlit UI)"]
        MAIN_PY["main.py\n(CLI)"]
    end

    subgraph "Core"
        EXPCFG["ExpConfig\nutils/config.py"]
        PROC["PaperVizProcessor\nutils/paperviz_processor.py"]
    end

    DOCKER --> DEMO_PY
    SH_DEMO --> DEMO_PY
    SH_MAIN --> MAIN_PY

    DEMO_PY --> EXPCFG
    MAIN_PY --> EXPCFG
    EXPCFG --> PROC
```

Sources: [Dockerfile:21-22](), [scripts/run_demo.sh:47-48](), [scripts/run_main.sh:42]()