<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/papervizagent · page 2 Architecture · fetched 2026-11-24 -->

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

