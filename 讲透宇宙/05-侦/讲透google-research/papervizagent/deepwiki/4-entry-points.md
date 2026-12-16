<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/papervizagent · page 4 Entry Points · fetched 2026-11-24 -->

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

