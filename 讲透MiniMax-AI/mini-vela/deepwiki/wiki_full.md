# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page introduces **mini-vela**, its purpose, key capabilities, and the overall structure of the codebase. For step-by-step setup instructions, see [Getting Started](#2). For a deep dive into each pipeline stage, see [The Evaluation Pipeline](#3).

---

## What is mini-vela?

mini-vela is a benchmark framework for evaluating the instruction-following capabilities of AI Coding Agents. It is the implementation framework for the **OctoBench** benchmark (`MiniMaxAI/OctoCodingBench` on HuggingFace).

The core problem it solves: AI coding agents (Claude Code, Kilo-Dev, Droid) make LLM API calls internally, but there is no built-in mechanism to record what they actually sent and received. mini-vela inserts a **LiteLLM proxy** between the agent and the upstream LLM API, transparently intercepting every request and response. These intercepted records are then processed and scored against a structured checklist.

Sources: [README.md:1-16]()

---

## Key Capabilities

| Capability | Description | Primary Files |
|---|---|---|
| **Multi-Scaffold Support** | Pluggable support for Claude Code, Kilo-Dev, and Droid agents | `scaffolds/` |
| **Trajectory Collection** | Every LLM API call is intercepted and written to JSONL | `proxy/trajectory_logger.py` |
| **Trajectory Processing** | Raw per-call records are deduplicated and merged into full conversations | `convert/` |
| **Automated Evaluation** | An LLM judge scores merged trajectories against a checklist | `evaluate.py` |
| **Docker Isolation** | Each task instance runs in a clean, isolated container | `benchmark_runner.py` |

Sources: [README.md:18-24]()

---

## The Five-Stage Pipeline

mini-vela executes in five sequential stages. Stages 1 and 2 run in separate terminals; stages 3–5 are sequential after task execution completes.

**Figure 1: Five-Stage Execution Pipeline**

```mermaid
flowchart TD
    S1["① Proxy Startup\nproxy/start_proxy.py\n(Terminal 1 — runs throughout)"]
    S2["② Task Execution\nbenchmark_runner.py\n(Terminal 2)"]
    S3["③ Trajectory Collection\nproxy/trajectory_logger.py\n→ results/trajectories/*.jsonl"]
    S4["④ Trajectory Processing\nconvert/convert_cc_traj_to_msg.py\n→ results/merged_trajectories.jsonl"]
    S5["⑤ Automated Evaluation\nevaluate.py\n→ results/scores.json"]

    S1 -.->|"proxy must be running"| S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

| Stage | Script | Input | Output |
|---|---|---|---|
| Proxy Startup | `proxy/start_proxy.py` | `proxy/litellm_config.yaml` | HTTP listener on `:4000` |
| Task Execution | `benchmark_runner.py` | `MiniMaxAI/OctoCodingBench` dataset | Docker containers run per task |
| Trajectory Collection | `proxy/trajectory_logger.py` | Live API call events | `results/trajectories/{instance_id}.jsonl` |
| Trajectory Processing | `convert/convert_cc_traj_to_msg.py` | `results/trajectories/` | `results/merged_trajectories.jsonl` |
| Automated Evaluation | `evaluate.py` | `results/merged_trajectories.jsonl` | `results/scores.json` |

Sources: [README.md:25-32](), [README.md:57-68]()

---

## Project Structure

```
benchmark/
├── run.sh                              # Top-level orchestrator (stages 2–5)
├── benchmark_runner.py                 # Task execution coordinator
├── evaluate.py                         # LLM-based scoring
├── requirements.txt                    # Python dependencies
│
├── scaffolds/
│   ├── __init__.py                     # Factory + registry (get_scaffold, list_scaffolds)
│   ├── base.py                         # BaseScaffold abstract class + SUPPORTED_MODELS
│   ├── claudecode.py                   # ClaudeCodeScaffold
│   ├── kilo_dev.py                     # KiloDevScaffold
│   └── droid.py                        # DroidScaffold
│
├── proxy/
│   ├── start_proxy.py                  # Proxy entrypoint
│   ├── trajectory_logger.py            # TrajectoryLogger (custom LiteLLM callback)
│   ├── litellm_config.yaml             # Model routing table
│   ├── env.sh.example                  # API key template
│   └── Dockerfile                      # Optional containerized deployment
│
└── convert/
    ├── convert_cc_traj_to_msg.py       # Ray parallel processor
    ├── dedup.py                        # deduplicate_and_mark()
    └── utils.py                        # Completion dataclass + convert_completion_to_msg()
```

Sources: [README.md:71-98]()

---

## Component Map

This diagram maps the major code entities and how data flows between them at runtime.

**Figure 2: Runtime Component Map with Code Entities**

```mermaid
graph TB
    subgraph Host["Host Machine"]
        runsh["run.sh"]
        BR["benchmark_runner.py"]
        EV["evaluate.py"]

        subgraph Proxy["proxy/"]
            SP["start_proxy.py"]
            TL["TrajectoryLogger\ntrajectory_logger.py"]
            LC["litellm_config.yaml"]
        end

        subgraph Convert["convert/"]
            CV["convert_cc_traj_to_msg.py\n(Ray parallel)"]
            DD["deduplicate_and_mark()\ndedup.py"]
            UT["convert_completion_to_msg()\nutils.py"]
        end

        subgraph Results["results/"]
            TR["trajectories/instance_id.jsonl"]
            MR["merged_trajectories.jsonl"]
            SC["scores.json"]
        end

        IDF["/tmp/current_instance_id.txt"]
    end

    subgraph Scaffolds["scaffolds/"]
        SI["get_scaffold()\n__init__.py"]
        BS["BaseScaffold\nbase.py"]
        CS["ClaudeCodeScaffold"]
        KS["KiloDevScaffold"]
        DS["DroidScaffold"]
    end

    subgraph Containers["Docker Containers"]
        CC_RT["claude CLI"]
        KD_RT["kilocode CLI"]
        DR_RT["droid CLI"]
    end

    subgraph Upstream["Upstream LLM APIs"]
        ANT["Anthropic"]
        GEM["Gemini"]
        MMX["MiniMax"]
    end

    HF["HuggingFace\nMiniMaxAI/OctoCodingBench"]
    LLM_EV["LLM Judge API"]

    runsh --> BR
    runsh --> CV
    runsh --> EV
    HF -->|"datasets.load_dataset()"| BR
    BR --> SI
    SI --> BS
    BS --> CS & KS & DS
    BR -->|"docker run"| Containers
    BR --> IDF
    CC_RT & KD_RT & DR_RT -->|"HTTP :4000"| SP
    SP --> TL
    SP --> LC
    TL --> TR
    TL --> IDF
    LC --> ANT & GEM & MMX
    TR --> CV
    CV --> DD
    DD --> UT
    UT --> MR
    MR --> EV
    EV --> LLM_EV
    EV --> SC
```

Sources: [README.md:71-98](), [README.md:25-32]()

---

## Scaffold Abstraction

Scaffolds are the adapters that translate benchmark task descriptions into concrete CLI commands for each supported agent tool. All scaffolds implement the three-method contract defined by `BaseScaffold` in [scaffolds/base.py]().

**Figure 3: Scaffold Class Hierarchy and Registry**

```mermaid
classDiagram
    class BaseScaffold {
        <<abstract scaffolds/base.py>>
        +name: str
        +get_docker_env(proxy_url, model) Dict
        +get_setup_script(proxy_url, model) str
        +build_commands(queries, system_prompt, model) List
    }
    class ClaudeCodeScaffold {
        +name = "claudecode"
        +ALLOWED_PERMISSIONS: List
    }
    class KiloDevScaffold {
        +name = "kilo-dev"
        +AUTO_APPROVAL_CONFIG: Dict
    }
    class DroidScaffold {
        +name = "droid"
    }
    class ScaffoldRegistry {
        <<scaffolds/__init__.py>>
        +get_scaffold(name) BaseScaffold
        +list_scaffolds() List
    }

    BaseScaffold <|-- ClaudeCodeScaffold
    BaseScaffold <|-- KiloDevScaffold
    BaseScaffold <|-- DroidScaffold
    ScaffoldRegistry --> ClaudeCodeScaffold : "instantiates"
    ScaffoldRegistry --> KiloDevScaffold : "instantiates"
    ScaffoldRegistry --> DroidScaffold : "instantiates"
```

The `SUPPORTED_MODELS` constant in [scaffolds/base.py]() defines which model names can be routed through the proxy. The default is `claude-sonnet-4-5-20250929`.

For detailed coverage of each scaffold, see [Scaffolds](#4), [Claude Code Scaffold](#4.1), [Kilo Dev Scaffold](#4.2), and [Droid Scaffold](#4.3).

Sources: [README.md:80-86]()

---

## Data Flow Summary

Four distinct data schemas exist across the pipeline. Each is produced by one stage and consumed by the next.

| Schema | Producer | Consumer | Location |
|---|---|---|---|
| Task Instance | HuggingFace `datasets.load_dataset()` | `benchmark_runner.py` | In-memory / dataset API |
| Raw Trajectory | `TrajectoryLogger` in `trajectory_logger.py` | `convert_cc_traj_to_msg.py` | `results/trajectories/{instance_id}.jsonl` |
| Merged Trajectory | `convert_cc_traj_to_msg.py` | `evaluate.py` | `results/merged_trajectories.jsonl` |
| Evaluation Result | `evaluate.py` | End user | `results/scores.json` |

For full field-level documentation of each schema, see [Data Formats](#5).

Sources: [README.md:100-244]()

---

## Supported Models

The following models are pre-configured in [proxy/litellm_config.yaml]() and available via the proxy:

| Model Name (in commands) | Upstream Provider | Upstream Model ID |
|---|---|---|
| `claude-sonnet-4-5-20250929` | Anthropic | `anthropic/claude-sonnet-4-5-20250929` |
| `claude-opus-4-5-20251101` | Anthropic | `anthropic/claude-opus-4-5-20251101` |
| `claude-haiku-4-5-20251001` | Anthropic | `anthropic/claude-haiku-4-5-20251001` |
| `gemini-3-pro` | Google Gemini | `gemini/gemini-3-pro-preview-05-06` |
| `MiniMax-M2.1` | MiniMax | `anthropic/MiniMax-M2.1` |

For full configuration details, see [Configuration Reference](#6) and [LiteLLM Proxy](#3.1).

Sources: [README.md:248-271]()

---

## Prerequisites

- Python 3.11+
- Docker
- At least one LLM API key (`ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, or `MINIMAX_API_KEY`)

See [Getting Started](#2) for the full setup walkthrough.

Sources: [README.md:36-39]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [proxy/env.sh.example](proxy/env.sh.example)
- [requirements.txt](requirements.txt)
- [run.sh](run.sh)

</details>



This page covers everything needed to set up and run mini-vela for the first time: installing dependencies, configuring API keys, starting the proxy, and executing the full benchmark pipeline. It focuses on the mechanics of getting a run to complete successfully.

For a conceptual overview of what the pipeline does and why, see the [Overview](#1). For a detailed breakdown of each pipeline stage, see [The Evaluation Pipeline](#3).

---

## Prerequisites

| Requirement | Notes |
|---|---|
| Python 3.11+ | Required for all scripts |
| Docker | Each task runs in an isolated container |
| At least one LLM API key | Anthropic, Gemini, or MiniMax |
| `IS_SANDBOX=1` | Required if using Claude Code scaffold as root in Docker |
| `FACTORY_API_KEY` | Required if using the Droid scaffold |

---

## Step 1: Install Python Dependencies

From the repository root:

```bash
pip install -r requirements.txt
```

The `requirements.txt` pins four packages:

[requirements.txt:1-8]()

| Package | Min Version | Role |
|---|---|---|
| `litellm` | 1.55.0 | Powers the proxy server and model routing |
| `openai` | 1.50.0 | Client used by `evaluate.py` to call the LLM judge |
| `ray` | 2.10.0 | Parallelizes trajectory processing in `convert/` |
| `datasets` | 2.14.0 | Loads task instances from HuggingFace |

---

## Step 2: Configure API Keys

The proxy reads API keys from environment variables. A template is provided at `proxy/env.sh.example`.

```bash
cd proxy
cp env.sh.example env.sh
# Edit env.sh and fill in your actual keys
source env.sh
```

The template defines three variables:

[proxy/env.sh.example:11-17]()

| Variable | Provider | Required For |
|---|---|---|
| `ANTHROPIC_API_KEY` | Anthropic | Claude models |
| `GEMINI_API_KEY` | Google | Gemini models |
| `MINIMAX_API_KEY` | MiniMax | MiniMax-M2.1 model |

You only need to set the keys for providers you intend to use. The `proxy/litellm_config.yaml` maps model names to providers — see [LiteLLM Proxy](#3.1) for details on that configuration.

### Scaffold-Specific Variables

Two additional environment variables are required for specific scaffolds:

| Variable | Value | Required For |
|---|---|---|
| `IS_SANDBOX` | `1` | Claude Code scaffold running as root in Docker |
| `FACTORY_API_KEY` | Your Factory key | Droid scaffold |

Missing `IS_SANDBOX` will cause Claude Code to refuse execution. Missing `FACTORY_API_KEY` will cause all Droid tasks to fail with an authentication error.

Sources: [proxy/env.sh.example:1-17](), [README.md:285-291]()

---

## Step 3: Start the Proxy (Terminal 1)

The LiteLLM proxy must be running before any benchmark tasks execute. It intercepts all API calls from Docker containers, logs trajectories to disk, and forwards requests to the actual LLM providers.

Open a dedicated terminal and keep it running for the duration of the benchmark:

```bash
cd proxy
source env.sh
python start_proxy.py
```

The proxy binds to port `4000` by default (configurable via `LITELLM_PORT`). Docker containers reach it via `host.docker.internal:4000`.

**The proxy terminal must remain open.** If it exits, running tasks will lose connectivity to the LLM API and fail.

The following diagram shows what `start_proxy.py` initializes:

**Proxy Startup Components**

```mermaid
flowchart TD
    SP["proxy/start_proxy.py"]
    LC["proxy/litellm_config.yaml\n(model routing table)"]
    TL["proxy/trajectory_logger.py\nTrajectoryLogger callback"]
    PORT["LITELLM_PORT env var\n(default: 4000)"]
    OUT["results/trajectories/{instance_id}.jsonl\n(one file per task)"]

    SP --> LC
    SP --> TL
    SP --> PORT
    TL --> OUT
```

Sources: [README.md:58-66](), [proxy/env.sh.example:1-17]()

---

## Step 4: Run the Benchmark Pipeline (Terminal 2)

In a second terminal, run the top-level orchestrator script:

```bash
./run.sh
```

This single command executes all three pipeline stages in sequence.

### CLI Arguments

[run.sh:17-46]()

| Argument | Default | Description |
|---|---|---|
| `--model MODEL` | `claude-sonnet-4-5-20250929` | Model name passed to `benchmark_runner.py` |
| `--dataset DATASET` | `MiniMaxAI/OctoCodingBench` | HuggingFace dataset ID or local JSONL path |
| `--skip-eval` | `false` | Skip `evaluate.py`; stop after trajectory processing |

Examples:

```bash
# Run with defaults
./run.sh

# Use a different model
./run.sh --model claude-opus-4-5-20251101

# Use a local dataset file, skip evaluation
./run.sh --dataset ./my_tasks.jsonl --skip-eval
```

### What `run.sh` Does

**Pipeline Stages Executed by run.sh**

```mermaid
flowchart TD
    RS["run.sh"]

    subgraph S1["Stage 1: Task Execution"]
        BR["benchmark_runner.py\n--dataset DATASET --model MODEL"]
        DC["docker run (one container per task)"]
        BR --> DC
    end

    subgraph S2["Stage 2: Trajectory Processing"]
        CV["convert/convert_cc_traj_to_msg.py\n--input_path results/trajectories/\n--output_path results/merged_trajectories.jsonl"]
    end

    subgraph S3["Stage 3: Evaluation (optional)"]
        EV["evaluate.py\n--trajectories results/merged_trajectories.jsonl\n--data DATASET\n--output results/scores.json"]
    end

    RS --> S1
    S1 --> S2
    S2 --> S3

    DC -->|"writes"| TRJ["results/trajectories/{instance_id}.jsonl"]
    TRJ -->|"read by"| CV
    CV -->|"writes"| MRG["results/merged_trajectories.jsonl"]
    MRG -->|"read by"| EV
    EV -->|"writes"| SC["results/scores.json"]
```

[run.sh:56-83]()

### Output Artifacts

[run.sh:11-14]()

| File | Produced By | Contents |
|---|---|---|
| `results/trajectories/*.jsonl` | Stage 1 (proxy) | One JSONL file per task; raw API call records |
| `results/merged_trajectories.jsonl` | Stage 2 | Full conversation per task, deduplicated |
| `results/scores.json` | Stage 3 | Per-task rewards, checklist results, summary stats |

---

## Two-Terminal Model Summary

The two-terminal requirement exists because the proxy must remain alive as a persistent server while the benchmark runner executes tasks. The diagram below shows the relationship:

**Two-Terminal Startup Model**

```mermaid
sequenceDiagram
    participant T1 as "Terminal 1 (proxy)"
    participant T2 as "Terminal 2 (pipeline)"
    participant DC as "Docker Containers"
    participant API as "LLM Provider API"

    T1->>T1: "source proxy/env.sh"
    T1->>T1: "python proxy/start_proxy.py\n(listening on :4000)"

    T2->>T2: "./run.sh [--model ...] [--dataset ...]"
    T2->>DC: "docker run (per task)"
    DC->>T1: "HTTP POST :4000 (API call)"
    T1->>API: "forward to Anthropic/Gemini/MiniMax"
    API->>T1: "response"
    T1->>T1: "TrajectoryLogger writes results/trajectories/{id}.jsonl"
    T1->>DC: "response"
    DC->>T2: "task complete"
    T2->>T2: "convert/ → evaluate.py"
```

Sources: [README.md:58-69](), [run.sh:1-93]()

---

## Quick Reference

```bash
# Terminal 1 — keep running
cd proxy && cp env.sh.example env.sh  # fill in keys
source env.sh
python start_proxy.py

# Terminal 2 — runs to completion
pip install -r requirements.txt
./run.sh --model claude-sonnet-4-5-20250929
```

After a successful run, check `results/scores.json` for evaluation results and `results/merged_trajectories.jsonl` for the full conversation trajectories.

Sources: [README.md:34-68](), [run.sh:1-93](), [requirements.txt:1-8](), [proxy/env.sh.example:1-17]()

---

# Page: The Evaluation Pipeline

# The Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run.sh](run.sh)

</details>



This page describes the end-to-end pipeline orchestrated by `run.sh`, including the three stages it invokes, the artifacts each stage produces, and the two-terminal execution model. It covers the coordination layer only — for implementation details of each subsystem, see the child pages: [LiteLLM Proxy](#3.1), [Benchmark Runner](#3.2), [Trajectory Collection](#3.3), [Trajectory Processing](#3.4), and [Automated Evaluation](#3.5).

---

## Two-Terminal Execution Model

The pipeline requires two concurrent processes that must be started independently. The proxy must be running before `run.sh` is invoked.

| Terminal | Command | Lifecycle |
|---|---|---|
| Terminal 1 | `python proxy/start_proxy.py` | Runs continuously throughout the benchmark |
| Terminal 2 | `./run.sh [options]` | Runs once; invokes all three pipeline stages in sequence |

Terminal 2 (`run.sh`) does not start or stop the proxy. The proxy listens on `:4000` (configurable via `LITELLM_PORT`) and intercepts all LLM API calls made from inside Docker containers. If the proxy is not running when `benchmark_runner.py` starts, the benchmark runner will fail its health check and exit early. See [Benchmark Runner](#3.2) for the health check details.

**Diagram: Two-Terminal Startup Model**

```mermaid
sequenceDiagram
    participant T1 as "Terminal 1"
    participant T2 as "Terminal 2"
    participant Proxy as "proxy/start_proxy.py\n(:4000)"
    participant Runner as "benchmark_runner.py"

    T1->>Proxy: "python proxy/start_proxy.py"
    Note over Proxy: "Registers TrajectoryLogger callback,\nloads litellm_config.yaml,\nlistens on :4000"

    T2->>Runner: "./run.sh"
    Runner->>Proxy: "GET /health (proxy health check)"
    Proxy-->>Runner: "200 OK"
    Note over Runner: "Proceeds with task execution"
    Runner-->>T2: "exit"
    Note over Proxy: "Continues running (must be stopped manually)"
```

Sources: [run.sh:1-93](), [README.md:58-70]()

---

## Pipeline Stages

`run.sh` executes three stages in strict sequence. Each stage produces a file artifact that the next stage consumes.

**Diagram: Stage Sequence and Artifact Flow**

```mermaid
flowchart TD
    subgraph INPUTS["Inputs"]
        DS["HuggingFace dataset\nMiniMaxAI/OctoCodingBench\n(or local JSONL path)"]
        PRX["proxy/start_proxy.py\n(must be running externally)"]
    end

    subgraph STAGE1["Stage 1 — benchmark_runner.py"]
        BR["benchmark_runner.py\n--dataset DATASET\n--model MODEL"]
        DC["docker run (per task instance)"]
        IDF["/tmp/current_instance_id.txt\n(shared coordination file)"]
        BR --> IDF
        BR --> DC
    end

    subgraph STAGE2["Stage 2 — convert_cc_traj_to_msg.py"]
        CV["convert/convert_cc_traj_to_msg.py\n--input_path TRAJECTORIES_DIR\n--output_path MERGED_FILE"]
    end

    subgraph STAGE3["Stage 3 — evaluate.py (optional)"]
        EV["evaluate.py\n--trajectories MERGED_FILE\n--data DATASET\n--output SCORES_FILE"]
        SKIP{"--skip-eval?"}
    end

    subgraph ARTIFACTS["Artifact Files"]
        TR["results/trajectories/*.jsonl\n(one file per instance_id)"]
        MRG["results/merged_trajectories.jsonl\n(one record per task)"]
        SC["results/scores.json\n(reward scores + per-check results)"]
    end

    DS --> BR
    PRX -.->|"intercepts API calls\nduring Stage 1"| TR
    INPUTS --> STAGE1
    DC -->|"LLM calls via proxy"| TR
    STAGE1 --> STAGE2
    TR --> CV
    CV --> MRG
    STAGE2 --> STAGE3
    MRG --> SKIP
    SKIP -->|"false"| EV
    SKIP -->|"true"| DONE["Done (no scores.json)"]
    EV --> SC
```

Sources: [run.sh:56-93]()

---

## Stage Descriptions

### Stage 1: Benchmark Runner

[run.sh:57-63]()

```
python benchmark_runner.py --dataset "$DATASET" --model "$MODEL"
```

`benchmark_runner.py` loads task instances from the dataset, writes the current `instance_id` to `/tmp/current_instance_id.txt`, and launches one Docker container per task. Each container routes its LLM API calls through the proxy, which simultaneously records them to `results/trajectories/<instance_id>.jsonl`.

**Output artifact:** `results/trajectories/*.jsonl` — one JSONL file per task instance, containing one record per API call. Successful task completion is detected by checking whether this file exists and is non-empty.

See [Benchmark Runner](#3.2) and [Trajectory Collection](#3.3) for full details.

### Stage 2: Trajectory Processing

[run.sh:65-70]()

```
python convert/convert_cc_traj_to_msg.py \
    --input_path "$TRAJECTORIES_DIR" \
    --output_path "$MERGED_FILE"
```

`convert_cc_traj_to_msg.py` reads all `.jsonl` files under `results/trajectories/`, groups records by `session_id`, deduplicates replayed context turns, and assembles a complete ordered message sequence per task. Processing is parallelized using Ray.

**Output artifact:** `results/merged_trajectories.jsonl` — one JSON record per task, containing the full conversation with `messages`, `tools`, and `meta` fields.

See [Trajectory Processing](#3.4) for full details.

### Stage 3: Automated Evaluation (optional)

[run.sh:72-83]()

```
python evaluate.py \
    --trajectories "$MERGED_FILE" \
    --data "$DATASET" \
    --output "$SCORES_FILE"
```

`evaluate.py` loads the merged trajectories and correlates each task with its checklist from the dataset. For each task, it constructs an `EVAL_PROMPT`, calls an LLM judge, parses the result, and computes a reward score. This stage is skipped entirely when `--skip-eval` is passed to `run.sh`.

**Output artifact:** `results/scores.json` — contains per-task `reward`, `binary_reward`, and per-check results, plus an aggregate `summary`.

See [Automated Evaluation](#3.5) for full details.

---

## CLI Arguments and Defaults

All arguments are parsed in [run.sh:17-46]().

| Argument | Default | Description |
|---|---|---|
| `--model MODEL` | `claude-sonnet-4-5-20250929` | Model name passed to `benchmark_runner.py` |
| `--dataset DATASET` | `MiniMaxAI/OctoCodingBench` | HuggingFace dataset ID or local JSONL path |
| `--skip-eval` | `false` | If set, Stage 3 (`evaluate.py`) is skipped |
| `-h`, `--help` | — | Prints usage and exits |

Default path variables defined at [run.sh:11-14]():

| Variable | Default Value |
|---|---|
| `RESULTS_DIR` | `./results` |
| `TRAJECTORIES_DIR` | `${RESULTS_DIR}/trajectories` |
| `MERGED_FILE` | `${RESULTS_DIR}/merged_trajectories.jsonl` |
| `SCORES_FILE` | `${RESULTS_DIR}/scores.json` |

---

## Artifact Summary

**Diagram: Artifacts and Consuming Stages**

```mermaid
flowchart LR
    subgraph A1["Stage 1 Output"]
        F1["results/trajectories/\n{instance_id}.jsonl\n(per-API-call records)"]
    end

    subgraph A2["Stage 2 Output"]
        F2["results/merged_trajectories.jsonl\n(full conversation per task)"]
    end

    subgraph A3["Stage 3 Output"]
        F3["results/scores.json\n(reward + per-check results)"]
    end

    subgraph P2["convert_cc_traj_to_msg.py"]
        direction TB
        P2A["dedup.py:\ndeduplicate_and_mark()"]
        P2B["utils.py:\nconvert_completion_to_msg()"]
    end

    subgraph P3["evaluate.py"]
        direction TB
        P3A["EVAL_PROMPT construction"]
        P3B["LLM judge call"]
        P3C["parse_eval_result()\ncalculate_reward()"]
    end

    F1 --> P2
    P2 --> F2
    F2 --> P3
    P3 --> F3
```

| Artifact | Location | Produced By | Consumed By |
|---|---|---|---|
| Raw trajectories | `results/trajectories/*.jsonl` | `proxy/trajectory_logger.py` (during Stage 1) | `convert/convert_cc_traj_to_msg.py` (Stage 2) |
| Merged trajectories | `results/merged_trajectories.jsonl` | `convert/convert_cc_traj_to_msg.py` | `evaluate.py` (Stage 3) |
| Scores | `results/scores.json` | `evaluate.py` | Final output (consumed by user) |

Sources: [run.sh:1-93](), [README.md:25-98]()

---

## Error Handling and Flow Control

`run.sh` uses `set -e` ([run.sh:5]()), which means any stage that exits with a non-zero status will immediately abort the entire pipeline. In practice:

- If `benchmark_runner.py` fails (e.g., proxy not running, Docker not available), Stages 2 and 3 will not run.
- If `convert_cc_traj_to_msg.py` fails, Stage 3 will not run.
- Stage 3 is the only stage that can be intentionally skipped via `--skip-eval`; Stages 1 and 2 are always executed when `run.sh` is invoked.

Sources: [run.sh:5](), [run.sh:72-83]()

---

# Page: LiteLLM Proxy

# LiteLLM Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxy/Dockerfile](proxy/Dockerfile)
- [proxy/env.sh.example](proxy/env.sh.example)
- [proxy/litellm_config.yaml](proxy/litellm_config.yaml)
- [proxy/start_proxy.py](proxy/start_proxy.py)
- [requirements.txt](requirements.txt)

</details>



This page covers the proxy subsystem located in `proxy/`: how it starts, how it routes API calls to upstream providers, and how it is configured. The proxy is the component that Docker containers (running scaffold CLIs) communicate with over HTTP. For how the proxy fits into the broader five-stage pipeline, see [The Evaluation Pipeline](#3). For how the `TrajectoryLogger` callback intercepts and stores API traffic, see [Trajectory Collection](#3.3).

---

## Role in the System

The proxy acts as the single HTTP endpoint that all scaffold CLI tools talk to. Because scaffold containers are configured to send their LLM requests to `http://host.docker.internal:4000` rather than to provider APIs directly, the proxy centralizes:

- **Model routing** — maps logical model names to upstream provider APIs
- **API key injection** — reads real keys from environment variables so containers never need them
- **Trajectory logging** — intercepts every request/response pair via a registered LiteLLM callback

**Proxy component map (code entities)**

```mermaid
graph TB
    subgraph "proxy/"
        SP["start_proxy.py\n(entrypoint)"]
        TL["trajectory_logger.py\nTrajectoryLogger callback"]
        LC["litellm_config.yaml\nmodel routing table"]
        DF["Dockerfile\n(optional container)"]
        ENV["env.sh\n(API keys)"]
    end

    subgraph "Docker Containers"
        CC["claude CLI\n(ClaudeCodeScaffold)"]
        KD["kilocode CLI\n(KiloDevScaffold)"]
        DR["droid CLI\n(DroidScaffold)"]
    end

    subgraph "Upstream Providers"
        ANT["Anthropic API\nanthropic/claude-*"]
        GEM["Gemini API\ngemini/gemini-3-pro-*"]
        MMX["MiniMax API\nhttps://api.minimaxi.com/anthropic"]
    end

    CC -->|"HTTP :4000"| SP
    KD -->|"HTTP :4000"| SP
    DR -->|"HTTP :4000"| SP

    SP --> TL
    SP --> LC

    LC -->|"ANTHROPIC_API_KEY"| ANT
    LC -->|"GEMINI_API_KEY"| GEM
    LC -->|"MINIMAX_API_KEY"| MMX

    ENV -.->|"source env.sh"| SP
```

Sources: [proxy/start_proxy.py:1-49](), [proxy/litellm_config.yaml:1-42](), [proxy/Dockerfile:1-19]()

---

## Startup: `start_proxy.py`

`start_proxy.py` is the single entrypoint for the proxy process. It performs two things before handing off to LiteLLM:

1. **Registers the `TrajectoryLogger` callback** — imports `trajectory_logger_instance` from `trajectory_logger.py` and appends it to `litellm.callbacks` [proxy/start_proxy.py:22-24]().
2. **Selects the configuration file** — prefers `litellm_config.local.yaml` in the same directory if it exists, falling back to `litellm_config.yaml` [proxy/start_proxy.py:32-34](). This allows local overrides without modifying the committed config.

It then calls `litellm.proxy.proxy_cli.run_server()` after rewriting `sys.argv` with the resolved config path and port [proxy/start_proxy.py:41-48]().

**Startup sequence**

```mermaid
sequenceDiagram
    participant Shell as "Shell"
    participant SP as "start_proxy.py"
    participant TL as "trajectory_logger_instance"
    participant LC as "litellm_config.yaml"
    participant RS as "litellm run_server()"

    Shell->>SP: "python start_proxy.py"
    SP->>TL: "import trajectory_logger_instance"
    SP->>SP: "litellm.callbacks.append(trajectory_logger_instance)"
    SP->>SP: "resolve config path (local override check)"
    SP->>SP: "read LITELLM_PORT env var (default: 4000)"
    SP->>RS: "run_server(--config, --port)"
    RS->>LC: "load model_list"
    RS-->>Shell: "listening on :4000"
```

Sources: [proxy/start_proxy.py:17-48]()

---

## Model Routing: `litellm_config.yaml`

The routing table is defined in `proxy/litellm_config.yaml`. Each entry under `model_list` defines:

- `model_name` — the logical name that scaffold CLIs pass in the `model` field of their API requests
- `litellm_params.model` — the fully-qualified model identifier LiteLLM uses internally (`provider/model-id`)
- `litellm_params.api_key` — the environment variable from which the real key is read, using the `os.environ/VAR_NAME` syntax
- `litellm_params.api_base` *(optional)* — override the API endpoint (used for MiniMax)

### Configured Models

| `model_name` (logical) | `litellm_params.model` | Provider | API Key Env Var |
|---|---|---|---|
| `claude-sonnet-4-5-20250929` | `anthropic/claude-sonnet-4-5-20250929` | Anthropic | `ANTHROPIC_API_KEY` |
| `claude-opus-4-5-20251101` | `anthropic/claude-opus-4-5-20251101` | Anthropic | `ANTHROPIC_API_KEY` |
| `claude-haiku-4-5-20251001` | `anthropic/claude-haiku-4-5-20251001` | Anthropic | `ANTHROPIC_API_KEY` |
| `gemini-3-pro` | `gemini/gemini-3-pro-preview-05-06` | Gemini | `GEMINI_API_KEY` |
| `MiniMax-M2.1` | `anthropic/MiniMax-M2.1` | MiniMax | `MINIMAX_API_KEY` |

Sources: [proxy/litellm_config.yaml:5-31]()

Note that `MiniMax-M2.1` uses the Anthropic-compatible protocol but routes to a custom `api_base` (`https://api.minimaxi.com/anthropic`) [proxy/litellm_config.yaml:28-31]().

**Model routing resolution (code entities)**

```mermaid
flowchart LR
    REQ["Incoming request\nmodel: 'MiniMax-M2.1'"]
    ML["model_list\n(litellm_config.yaml)"]
    LP["litellm_params:\nmodel: anthropic/MiniMax-M2.1\napi_base: api.minimaxi.com/anthropic\napi_key: os.environ/MINIMAX_API_KEY"]
    ENV["MINIMAX_API_KEY\n(from env.sh)"]
    UP["MiniMax Upstream\nhttps://api.minimaxi.com/anthropic"]

    REQ -->|"match model_name"| ML
    ML --> LP
    LP -->|"resolve key"| ENV
    LP -->|"route request"| UP
```

Sources: [proxy/litellm_config.yaml:27-31](), [proxy/env.sh.example:13-15]()

### Adding a Custom Model

The config file includes a commented-out template for adding additional models [proxy/litellm_config.yaml:34-39](). A new entry requires:

- A unique `model_name` value
- A valid `litellm_params.model` string recognized by LiteLLM
- An `api_key` referencing an environment variable exported before proxy startup
- Optionally, `api_base` for non-standard endpoints

---

## API Key Configuration

API keys are never hardcoded. The proxy reads them from environment variables at runtime via the `os.environ/VAR_NAME` syntax in `litellm_config.yaml`.

The file `proxy/env.sh.example` is the template for setting these variables [proxy/env.sh.example:1-17](). The workflow is:

```
cp proxy/env.sh.example proxy/env.sh
# edit proxy/env.sh to fill in real keys
source proxy/env.sh
python proxy/start_proxy.py
```

| Environment Variable | Used By |
|---|---|
| `ANTHROPIC_API_KEY` | All `claude-*` model entries |
| `GEMINI_API_KEY` | `gemini-3-pro` model entry |
| `MINIMAX_API_KEY` | `MiniMax-M2.1` model entry |

For a full reference of all environment variables, see [Configuration Reference](#6).

Sources: [proxy/env.sh.example:1-17](), [proxy/litellm_config.yaml:10-31]()

---

## Port Configuration

The proxy listens on the port specified by the `LITELLM_PORT` environment variable, defaulting to `4000` if the variable is not set [proxy/start_proxy.py:35]().

Scaffold containers connect to the proxy using the Docker host alias `host.docker.internal:$LITELLM_PORT`. For example, `ClaudeCodeScaffold` injects `ANTHROPIC_BASE_URL=http://host.docker.internal:4000` as a Docker environment variable. See [Claude Code Scaffold](#4.1) for details.

---

## Global LiteLLM Settings

The `litellm_settings` block at the end of `litellm_config.yaml` applies proxy-wide settings [proxy/litellm_config.yaml:40-41](). Currently only one setting is defined:

| Setting | Value | Effect |
|---|---|---|
| `set_verbose` | `False` | Suppresses verbose LiteLLM debug logging |

---

## Optional: Containerized Deployment via Dockerfile

`proxy/Dockerfile` provides an alternative to running the proxy directly on the host [proxy/Dockerfile:1-19](). It:

1. Uses `python:3.11-slim` as the base image
2. Installs `litellm[proxy]` (the proxy extras)
3. Copies `trajectory_logger.py`, `litellm_config.yaml`, and `start_proxy.py` into `/app/`
4. Creates `/app/trajectories/` as the output directory for trajectory files
5. Sets default environment variables: `TRAJECTORY_OUTPUT_DIR=/app/trajectories`, `LITELLM_PORT=4000`, `INSTANCE_ID=unknown`
6. Exposes port `4000`
7. Runs `python start_proxy.py` as the container command

In containerized mode, API keys and the `LITELLM_PORT` must be provided as Docker environment variables at container run time. The `TRAJECTORY_OUTPUT_DIR` path inside the container should be mounted to the host if trajectory files need to persist.

Sources: [proxy/Dockerfile:1-19]()

---

# Page: Benchmark Runner

# Benchmark Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmark_runner.py](benchmark_runner.py)
- [scaffolds/__init__.py](scaffolds/__init__.py)

</details>



This page describes `benchmark_runner.py`, which is the task execution coordinator for the mini-vela pipeline. It is responsible for loading task instances, launching one Docker container per task, and coordinating with the proxy via a shared file so that trajectories are associated with the correct task instance.

This page covers execution only. For trajectory collection that happens inside the proxy during this stage, see [Trajectory Collection](#3.3). For the scaffold implementations that build the container commands, see [Scaffolds](#4). For the overall pipeline that invokes this script, see [The Evaluation Pipeline](#3).

---

## Responsibilities

`benchmark_runner.py` performs four concrete jobs in sequence:

1. Load task instances from a HuggingFace dataset or a local JSONL file.
2. Check that the LiteLLM proxy is reachable before starting.
3. For each task instance, write its `instance_id` to a shared coordination file, then launch a Docker container that runs the scaffold CLI.
4. After each container exits, check whether the expected trajectory file was written as a proxy-side success indicator.

---

## CLI Interface

The script is invoked directly or via `run.sh`.

| Argument | Default | Description |
|---|---|---|
| `--dataset` | `MiniMaxAI/OctoCodingBench` | HuggingFace dataset name or path to a local `.jsonl` file |
| `--model` | `DEFAULT_MODEL` from `scaffolds/base.py` | Model name; must be in `SUPPORTED_MODELS` |
| `--timeout` | `3600` | Per-task timeout in seconds |
| `--case` | *(none)* | Run only the task with this `instance_id` |
| `--list-models` | *(flag)* | Print `SUPPORTED_MODELS` and exit |
| `--skip-proxy-check` | *(flag)* | Skip the proxy health check |

---

## Execution Flow

**Diagram: benchmark_runner.py top-level control flow**

```mermaid
flowchart TD
    A["main()"] --> B{"--list-models?"}
    B -- "yes" --> C["print SUPPORTED_MODELS\nexit"]
    B -- "no" --> D{"model in\nSUPPORTED_MODELS?"}
    D -- "invalid" --> E["print error\nexit"]
    D -- "valid / None" --> F{"--skip-proxy-check?"}
    F -- "no" --> G["check_proxy_running()\ncurl http://localhost:4000/health"]
    G -- "not running" --> H["print error\nexit"]
    G -- "running" --> I["mkdir results/ results/trajectories/"]
    F -- "yes" --> I
    I --> J["load_cases(args.dataset)"]
    J --> K["filter by --case if given"]
    K --> L["for each case:\nrun_single_case()"]
    L --> M["write results/run_results.json"]
```

Sources: [benchmark_runner.py:229-313]()

---

## Dataset Loading

The `load_cases` function auto-detects whether the `--dataset` argument refers to a local file or a HuggingFace dataset identifier.

**Diagram: load_cases() decision logic**

```mermaid
flowchart LR
    A["load_cases(dataset_path)"] --> B{"os.path.exists()\nOR ends with .jsonl?"}
    B -- "local" --> C["open(dataset_path)\njson.loads per line\nreturn list[dict]"]
    B -- "remote" --> D["datasets.load_dataset(dataset_path, split='train')"]
    D --> E["dict(item) for item in dataset\nreturn list[dict]"]
```

- Local file: read line-by-line as JSONL.
- HuggingFace: uses the `datasets` library's `load_dataset()` with `split="train"` (default).
- Each item is a dict matching the task instance schema; key fields used downstream are `instance_id`, `image`, `workspace_abs_path`, `user_query`, `system_prompt`, and `scaffold`.

Sources: [benchmark_runner.py:189-226]()

---

## Proxy Health Check

Before any tasks are run, `check_proxy_running` issues a `curl` request to `http://localhost:{PROXY_PORT}/health`. If the return code is non-zero or the call times out (5 s), the runner exits with an error message directing the user to start the proxy first. This check can be bypassed with `--skip-proxy-check`.

Sources: [benchmark_runner.py:177-186]()

---

## Per-Task Execution

Each task is handled by `run_single_case`, which delegates the container launch to `run_task`.

### Instance ID Coordination

Before the container is started, `set_current_instance_id` writes the current `instance_id` to `/tmp/current_instance_id.txt` (the constant `INSTANCE_ID_FILE`). The proxy-side `TrajectoryLogger` reads this file on each API callback to know which task to attribute the trajectory record to. This file is the only IPC mechanism between the runner and the proxy.

Sources: [benchmark_runner.py:58-62](), [benchmark_runner.py:157-174]()

### Docker Container Launch

`run_task` constructs and executes a `docker run` command. The following diagram maps each part of the command to its source in the code.

**Diagram: Docker command construction in run_task()**

```mermaid
flowchart TD
    subgraph "run_task(case, timeout, model)"
        A["get_scaffold(scaffold_name)\nfrom scaffolds/__init__.py"] --> B["scaffold.get_setup_script(PROXY_URL, model)"]
        A --> C["scaffold.build_commands(user_queries, system_prompt, model)"]
        A --> D["scaffold.get_docker_env(PROXY_URL, model)"]

        B --> E["all_commands = [setup_script] + task_commands\nfull_command = ' && '.join(all_commands)"]
        C --> E

        E --> F["docker run\n--name task-{instance_id}\n--add-host=host.docker.internal:host-gateway"]
        D --> G["-e KEY=VALUE\nfor each env var"]
        F --> H["-w {workspace_abs_path}\n{image}\nbash -c {full_command}"]
        G --> H
    end
```

Key fixed flags in the `docker run` command:

| Flag | Value | Purpose |
|---|---|---|
| `--name` | `task-{instance_id}` | Named container for reliable cleanup |
| `--add-host` | `host.docker.internal:host-gateway` | Allows the container to reach the proxy on the host at `http://host.docker.internal:4000` |
| `-w` | `workspace_abs_path` from task instance | Sets the working directory inside the container |
| `bash -c` | `setup_script && cmd1 && cmd2 ...` | Runs setup then all task commands in sequence |

The container image (`image` field from the task instance) comes from the benchmark dataset — each task instance specifies its own pre-built Docker image.

Sources: [benchmark_runner.py:70-154]()

### Container Lifecycle

Before each run, `cleanup_container` calls `docker rm -f {container_name}` to remove any leftover container from a previous failed run. The same cleanup is called in a `finally` block after the container exits, regardless of outcome.

If the container runs longer than `--timeout` seconds (default 3600), `subprocess.TimeoutExpired` is caught, `docker stop` is called, and the task is marked failed.

Sources: [benchmark_runner.py:65-67](), [benchmark_runner.py:141-154]()

### Success Determination

`run_task` returns `True` if the container exits with code 0. However, `run_single_case` independently checks whether the expected trajectory file exists at `results/trajectories/{instance_id}.jsonl`. This file is written by the proxy's `TrajectoryLogger`; its presence confirms that at least one API call completed successfully, which is a stronger signal than the container exit code alone.

Sources: [benchmark_runner.py:157-174]()

---

## Scaffold Integration

The runner does not contain scaffold-specific logic. All three behaviors — environment variables, setup script, and task commands — are delegated to a scaffold instance retrieved from the registry.

**Diagram: Scaffold delegation from run_task()**

```mermaid
sequenceDiagram
    participant "run_task()" as RT
    participant "get_scaffold()" as GS
    participant "BaseScaffold" as BS

    RT->>GS: "get_scaffold(scaffold_name)"
    GS-->>RT: "scaffold instance"
    RT->>BS: "get_docker_env(PROXY_URL, model)"
    BS-->>RT: "dict of env vars"
    RT->>BS: "get_setup_script(PROXY_URL, model)"
    BS-->>RT: "bash script string"
    RT->>BS: "build_commands(user_queries, system_prompt, model)"
    BS-->>RT: "list of bash command strings"
    RT->>RT: "assemble docker run command"
```

The `scaffold_name` is read from `case["scaffold"]["name"]`, defaulting to `"claudecode"` if absent. If the name is not in the registry, `get_scaffold` raises `ValueError` and the task is skipped.

Sources: [benchmark_runner.py:88-104](), [scaffolds/__init__.py:36-61]()

---

## Output Artifacts

After all tasks complete, the runner writes a summary to `results/run_results.json`. Each entry records:

```json
{
  "instance_id": "benchmark-example-001",
  "scaffold": "claudecode",
  "model": "claude-sonnet-4-5-20250929",
  "success": true
}
```

The `success` field reflects the container exit code (`run_task` return value), not the trajectory file check. The trajectory files themselves are written to `results/trajectories/` by the proxy and are consumed by the convert stage.

| Artifact | Location | Written by |
|---|---|---|
| Per-task trajectory | `results/trajectories/{instance_id}.jsonl` | Proxy (`TrajectoryLogger`) |
| Run summary | `results/run_results.json` | `benchmark_runner.py` |

Sources: [benchmark_runner.py:289-313]()

---

## Key Constants

| Constant | Value | Defined at |
|---|---|---|
| `INSTANCE_ID_FILE` | `/tmp/current_instance_id.txt` | [benchmark_runner.py:46]() |
| `PROXY_PORT` | `4000` | [benchmark_runner.py:47]() |
| `PROXY_URL` | `http://host.docker.internal:4000` | [benchmark_runner.py:48]() |
| `OUTPUT_DIR` | `<script_dir>/results` | [benchmark_runner.py:44]() |
| `TRAJECTORIES_DIR` | `<script_dir>/results/trajectories` | [benchmark_runner.py:45]() |
| `DEFAULT_DATASET` | `MiniMaxAI/OctoCodingBench` | [benchmark_runner.py:231]() |

---

# Page: Trajectory Collection

# Trajectory Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxy/start_proxy.py](proxy/start_proxy.py)
- [proxy/trajectory_logger.py](proxy/trajectory_logger.py)
- [results/trajectories/benchmark-md-emoji-test-001.jsonl](results/trajectories/benchmark-md-emoji-test-001.jsonl)

</details>



This page covers Stage 3 of the evaluation pipeline: the automatic capture of every LLM API call made during task execution. The mechanism is the `TrajectoryLogger` class in `proxy/trajectory_logger.py`, a custom LiteLLM callback that intercepts all proxied requests and writes them to JSONL files. For how the proxy itself is started and configured, see [3.1](#3.1). For how those raw JSONL files are subsequently processed into full conversation records, see [3.4](#3.4).

---

## Role in the Pipeline

Trajectory collection is fully automatic: no explicit invocation is needed after the proxy is running. Every successful API call routed through the LiteLLM proxy triggers `TrajectoryLogger.log_success_event`, which appends one JSON record to a per-task JSONL file.

**Pipeline position diagram: Trajectory Collection**

```mermaid
flowchart LR
    subgraph "Stage 2: Task Execution"
        DC["docker container\n(scaffold CLI)"]
    end

    subgraph "Stage 3: Trajectory Collection (automatic)"
        SP["start_proxy.py\n:4000"]
        TL["TrajectoryLogger\n.log_success_event()"]
        IDF["INSTANCE_ID_FILE\n/tmp/current_instance_id.txt"]
        OUT["results/trajectories/\n{instance_id}.jsonl"]
    end

    subgraph "Stage 4: Processing"
        CV["convert_cc_traj_to_msg.py"]
    end

    DC -->|"HTTP POST /v1/messages"| SP
    SP -->|"LiteLLM callback"| TL
    TL -->|"_get_current_instance_id()"| IDF
    TL -->|"_write_record()"| OUT
    OUT --> CV
```

Sources: `proxy/start_proxy.py`, `proxy/trajectory_logger.py`

---

## Registration

`TrajectoryLogger` extends LiteLLM's `CustomLogger` base class. The singleton instance `trajectory_logger_instance` is created at module import time and appended to `litellm.callbacks` when `start_proxy.py` runs.

[proxy/start_proxy.py:22-24]()

This means the callback is active for the entire lifetime of the proxy process. There is no per-task setup — the same callback handles all tasks sequentially, using the shared coordination file to determine which task is currently running.

Sources: `proxy/start_proxy.py:22-24`, `proxy/trajectory_logger.py:41-51`

---

## Instance ID Coordination

Because the proxy runs continuously across many tasks, `TrajectoryLogger` must determine which task instance owns each API call. It does this by reading `/tmp/current_instance_id.txt` on every successful event.

**Coordination flow**

```mermaid
sequenceDiagram
    participant BR as "benchmark_runner.py"
    participant IDF as "/tmp/current_instance_id.txt"
    participant DC as "docker container"
    participant TL as "TrajectoryLogger"
    participant OUT as "results/trajectories/{id}.jsonl"

    BR->>IDF: "write instance_id before docker run"
    BR->>DC: "docker run (scaffold CLI starts)"
    DC->>TL: "API call via proxy"
    TL->>IDF: "_get_current_instance_id() reads file"
    IDF-->>TL: "returns instance_id string"
    TL->>OUT: "_write_record() appends JSON line"
```

Sources: `proxy/trajectory_logger.py:53-62`, `proxy/trajectory_logger.py:206-247`

The method `_get_current_instance_id` [proxy/trajectory_logger.py:53-62]() returns `"unknown"` if the file does not exist or cannot be read. Records written under `"unknown"` will be grouped into `unknown.jsonl` and will not match any task instance during evaluation.

---

## Event Handling

`TrajectoryLogger` implements both synchronous and asynchronous variants of the LiteLLM callback interface.

| Method | Behavior |
|---|---|
| `log_success_event` | Builds and writes a record for successful API calls |
| `async_log_success_event` | Delegates to `log_success_event` |
| `log_failure_event` | No-op; failed calls are not recorded |
| `async_log_failure_event` | No-op |

Sources: `proxy/trajectory_logger.py:71-94`

### Model Filtering

The constructor initializes `self.excluded_models = ["haiku"]`. The `_should_log` method [proxy/trajectory_logger.py:64-69]() checks the model name against this list (case-insensitive substring match) before logging. Calls to Haiku models — typically used internally by scaffolds for lightweight tasks — are suppressed to keep trajectory files focused on primary model interactions.

---

## Record Construction

When a call passes the model filter, `log_success_event` calls `_build_record` [proxy/trajectory_logger.py:206-247](), which assembles the full JSON record from the LiteLLM `kwargs` and `response_obj`.

**Record construction diagram**

```mermaid
flowchart TD
    subgraph "kwargs (LiteLLM input)"
        KM["kwargs['messages']"]
        KT["kwargs['tools']"]
        KS["kwargs['optional_params']['system']\nor kwargs['system']"]
        KMD["kwargs['model']"]
        KMX["kwargs['max_tokens']"]
    end

    subgraph "_build_record()"
        NS["_normalize_system()"]
        CT["_convert_tools_to_claude_format()"]
        BR_["_build_response_content()"]
        GI["_get_current_instance_id()"]
    end

    subgraph "record (written to JSONL)"
        SID["session_id"]
        RT["request_time (ms)"]
        RB["request_body:\n  messages, system[], tools[],\n  model, max_tokens, metadata"]
        RSP["response_body:\n  content[]"]
    end

    KM --> RB
    KT --> CT --> RB
    KS --> NS --> RB
    KMD --> RB
    KMX --> RB
    GI --> SID
    BR_ --> RSP
```

Sources: `proxy/trajectory_logger.py:206-247`

### System Prompt Normalization

LiteLLM may deliver the system prompt as a plain string or as a list. `_normalize_system` [proxy/trajectory_logger.py:96-104]() always converts this to the Claude API array format:

- `None` → `[]`
- `str` → `[{"type": "text", "text": <string>}]`
- `list` → passed through unchanged

### Tool Format Conversion

Scaffolds may use OpenAI-format tools (`{"type": "function", "function": {...}}`). `_convert_tools_to_claude_format` [proxy/trajectory_logger.py:106-130]() normalizes these to Claude format:

```
{"name": "...", "description": "...", "input_schema": {...}}
```

If a tool is already in Claude format (has `name` and `input_schema` directly), it is passed through with the same field extraction.

### Response Content Construction

`_build_response_content` [proxy/trajectory_logger.py:132-204]() reads from the LiteLLM response object and produces a Claude-format `content` array. It processes three block types in order:

| Block type | Source field | Output |
|---|---|---|
| `thinking` | `msg.thinking_blocks` | `{"type": "thinking", "thinking": "..."}` |
| `text` | `msg.content` | `{"type": "text", "text": "..."}` |
| `tool_use` | `msg.tool_calls` | `{"type": "tool_use", "id": "...", "name": "...", "input": {...}}` |

Tool arguments (`function.arguments`) are parsed from JSON string to dict where possible. If `json.loads` fails, the raw string is wrapped as `{"raw": <string>}`.

---

## Output: Raw Trajectory JSONL Schema

Each line appended to `results/trajectories/{instance_id}.jsonl` is a single JSON object. The file for a task named `my-task-001` is written to `results/trajectories/my-task-001.jsonl`.

**Top-level record fields**

| Field | Type | Description |
|---|---|---|
| `session_id` | string | Value read from `/tmp/current_instance_id.txt` at call time |
| `biz_id` | string | Always `""` (reserved, unused) |
| `request_time` | integer | Unix timestamp in milliseconds |
| `request_body` | object | Normalized request in Claude API format |
| `response_body` | object | Response content in Claude API format |

**`request_body` fields**

| Field | Type | Description |
|---|---|---|
| `messages` | array | Conversation turn history (user/assistant) |
| `system` | array | System prompt blocks, always array form |
| `tools` | array | Tool definitions in Claude format |
| `model` | string | Model identifier as received by the proxy |
| `max_tokens` | integer | From request parameters, default 8192 |
| `metadata` | object | Always `{}` |

**`response_body` fields**

| Field | Type | Description |
|---|---|---|
| `content` | array | Ordered list of `thinking`, `text`, and `tool_use` blocks |

Sources: `proxy/trajectory_logger.py:12-29`, `proxy/trajectory_logger.py:206-247`

---

## Annotated Example

The following is a representative record from `results/trajectories/benchmark-md-emoji-test-001.jsonl`. It shows a warmup turn with a thinking block and a text reply, and no tool calls.

[results/trajectories/benchmark-md-emoji-test-001.jsonl:1-1]()

Key observations from this example:

- `session_id` matches the filename prefix (`benchmark-md-emoji-test-001`), confirming the coordination file was set correctly before the container launched.
- `request_body.system` is a list of two objects, one of which carries `cache_control` — this is passed through unchanged by `_normalize_system` because it was already a list.
- `request_body.tools` is `[]` — this was a planning-only turn with no tool definitions.
- `response_body.content` contains a `thinking` block followed by a `text` block, matching the Claude extended thinking format.
- `request_time` values for two records that are 2 ms apart (lines 1 and 2 of the file) reflect two separate API calls from the same session — one for each agent thread in the scaffold.

---

## Output Directory and File Naming

`TrajectoryLogger.__init__` [proxy/trajectory_logger.py:43-48]() computes the output directory as two levels above the `proxy/` directory, then `results/trajectories/`:

```
<repo_root>/proxy/trajectory_logger.py
        ↑ script_dir
<repo_root>/proxy/
<repo_root>/          ← project_root (one dirname up)
<repo_root>/results/trajectories/   ← self.output_dir
```

The directory is created with `os.makedirs(..., exist_ok=True)` at startup. The output file path is constructed in `_write_record` [proxy/trajectory_logger.py:249-260]() as `{self.output_dir}/{session_id}.jsonl`. The file is opened in append mode (`"a"`), so multiple API calls for the same task accumulate as separate lines in the same file.

Sources: `proxy/trajectory_logger.py:43-48`, `proxy/trajectory_logger.py:249-260`

---

# Page: Trajectory Processing

# Trajectory Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convert/__init__.py](convert/__init__.py)
- [convert/convert_cc_traj_to_msg.py](convert/convert_cc_traj_to_msg.py)
- [convert/dedup.py](convert/dedup.py)
- [convert/utils.py](convert/utils.py)

</details>



This page describes the `convert/` subsystem, which transforms raw per-API-call trajectory JSONL records into consolidated per-session conversation records suitable for evaluation. It covers the Ray-based parallel processing pipeline, bucket-based record distribution, the deduplication algorithm that identifies real generation turns, and the data transformations performed by `utils.py`.

- For how raw trajectory files are *produced*, see [Trajectory Collection](#3.3).
- For how the merged output is *consumed*, see [Automated Evaluation](#3.5).
- For the full data schemas, see [Data Formats](#5).

---

## Overview

After a benchmark run, the `results/trajectories/` directory contains one JSONL file per task instance, where each line is a single API request/response pair. Because each AI coding agent sends the **full conversation history** with every API call, the raw data contains significant redundancy — a conversation with N turns produces N records, each containing all previous turns as context.

The trajectory processing step (Stage ④ in the pipeline) consolidates these records into a single, deduplicated conversation per session. It is invoked as:

```
python convert/convert_cc_traj_to_msg.py \
    --input_path results/trajectories/ \
    --output_path results/merged_trajectories.jsonl
```

**Key parameters:**

| Argument | Default | Description |
|---|---|---|
| `--input_path` | required | Path to a file or directory of raw trajectory JSONL files |
| `--output_path` | required | Output path for merged JSONL |
| `--num_buckets` | `100` | Number of hash-based processing buckets |
| `--min_assistant_turns` | `3` | Minimum assistant turns required to include a record |
| `--chunk_size` | `10000` | Split output into multiple files if this many records are exceeded |

Sources: [convert/convert_cc_traj_to_msg.py:272-290]()

---

## Processing Pipeline

The pipeline has two parallel Ray phases followed by a final merge step.

**Figure: Overall Processing Flow**

```mermaid
flowchart TD
    subgraph "Phase 1: Bucketing (parallel per file)"
        A["Input JSONL files\n(results/trajectories/*.jsonl)"]
        B["read_and_bucket_file.remote()\n(one task per input file)"]
        C["raw_bucket_NNNN_file_MMMMMM.jsonl\n(temporary, per-file per-bucket)"]
    end

    subgraph "Phase 2: Processing (parallel per bucket)"
        D["process_and_save_bucket.remote()\n(one task per non-empty bucket)"]
        E["Completion.from_dict()\n→ group by session_id\n→ sort by request_time"]
        F["deduplicate_and_mark()\n(dedup.py)"]
        G["convert_completion_to_msg()\n(utils.py)\n→ filter min_assistant_turns"]
        H["processed_bucket_NNNN.jsonl\n(temporary)"]
    end

    subgraph "Phase 3: Merge"
        I["Concatenate bucket files\n(sorted by bucket id)"]
        J["merged_trajectories.jsonl\n(or chunked part files)"]
    end

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J
```

Sources: [convert/convert_cc_traj_to_msg.py:144-269]()

---

## Phase 1: Bucketing

`read_and_bucket_file` is decorated with `@ray.remote` and runs one instance per input file. Each record is assigned to a bucket using `session_id_to_bucket()`, which maps a `session_id` string to an integer in `[0, num_buckets)` via MD5 hash:

[convert/utils.py:352-355]()

Records belonging to the same `session_id` always hash to the same bucket. This ensures that all API calls from a single conversation are co-located for the deduplication step.

Each Ray task writes its records to **separate temporary files** named `raw_bucket_{bucket_id:04d}_file_{file_index:06d}.jsonl` under a `_temp/raw_buckets/` subdirectory. This avoids file-lock contention between concurrent writers.

One filter is applied at this stage: records whose `meta.model` contains `"haiku"` are silently dropped.

Sources: [convert/convert_cc_traj_to_msg.py:26-65]()

---

## Phase 2: Bucket Processing

`process_and_save_bucket` is also a `@ray.remote` function. One task is launched per non-empty bucket. Each task:

1. Reads all temporary files for its bucket.
2. Deserializes records into `Completion` objects using `Completion.from_dict()`.
3. Groups `Completion` objects by `session_id` using a `defaultdict`.
4. Sorts each group by `request_time` (ascending).
5. Runs `deduplicate_and_mark()` on each group.
6. Calls `convert_completion_to_msg()` on each surviving `Completion`.
7. Discards records where `convert_completion_to_msg()` returns `None` (i.e., insufficient assistant turns).
8. Writes surviving records to `processed_bucket_{bucket_id:04d}.jsonl`.

Sources: [convert/convert_cc_traj_to_msg.py:68-141]()

---

## The `Completion` Dataclass

`Completion` (defined in `convert/utils.py`) is the central data structure. It holds one flattened API call record.

**Figure: `Completion` Field Mapping from Raw JSONL**

```mermaid
flowchart LR
    subgraph "Raw JSONL record"
        R1["session_id"]
        R2["request_time"]
        R3["biz_id"]
        R4["request_body.messages"]
        R5["request_body.system"]
        R6["request_body.tools"]
        R7["request_body.model"]
        R8["request_body.max_tokens"]
        R9["request_body.metadata"]
        R10["response_body.content"]
    end

    subgraph "Completion dataclass"
        C1["session_id: str"]
        C2["request_time: int"]
        C3["biz_id: str"]
        C4["messages: list[dict]"]
        C5["system: list[dict]"]
        C6["tools: list[dict]"]
        C7["model: str"]
        C8["max_tokens: int"]
        C9["metadata: dict"]
        C10["completion: list[dict]"]
    end

    R1 --> C1
    R2 --> C2
    R3 --> C3
    R4 --> C4
    R5 --> C5
    R6 --> C6
    R7 --> C7
    R8 --> C8
    R9 --> C9
    R10 --> C10
```

`Completion.from_dict()` also normalizes the `system` field: if it arrives as a plain string, it is converted to `[{"type": "text", "text": "..."}]`.

Sources: [convert/utils.py:9-90]()

---

## Deduplication: `deduplicate_and_mark`

`deduplicate_and_mark` in `convert/dedup.py` takes a list of `Completion` objects for a single session (sorted by `request_time`) and produces an annotated list identifying which assistant messages represent *real model outputs* vs. *replayed context*.

### Why Deduplication Is Needed

Each API call includes the full conversation history. For a session with 5 assistant turns, there are (at least) 5 logged records, where record *k* contains records 1 through *k-1* as its `messages` field. Naively including all records would produce massive duplication.

### Algorithm

The algorithm operates in three passes:

**Pass 1: Build a fingerprint database.**

For each `Completion`, compute a hash of `system + messages` using `get_messages_hash()`. This hash is stored in `valid_request_hash_counts` (a counter) and `context_to_response` (maps hash → response content). The hash function normalizes content by:

- Converting the first `user` message from list to string form
- Removing `cache_control`, `signature`, and `generation` keys
- Removing all `type=thinking` blocks
- Serializing with `sort_keys=True` and computing MD5

[convert/dedup.py:7-55]()

**Pass 2: Remove prefix-subsumed records.**

Two `Completion` objects are compared by their normalized string representations (`normalized_strs`). If record *i*'s normalized string is a prefix of record *j*'s, then *i* is an earlier snapshot of the same conversation and is marked `keep[i] = False`. The result is `final_completions`: one `Completion` per conversation, representing the *last* API call made.

[convert/dedup.py:121-139]()

**Pass 3: Mark `generation` flags.**

For each surviving `Completion`, the function replays the message history turn-by-turn. At each assistant message in the `messages` (history) list, it computes the hash of the context up to that point and checks whether that hash appears in `valid_request_hash_counts` with remaining quota. If it does, the assistant message gets `generation = True` (it was a real model output, not just context replay). The response content, including any thinking blocks, is restored from `context_to_response`.

The final `completion` block (the current response) is also marked `generation = True` if its context hash matches a real request.

[convert/dedup.py:144-207]()

**Figure: Deduplication Decision Logic**

```mermaid
flowchart TD
    A["Completions for one session_id\n(sorted by request_time)"]
    B["Pass 1: get_messages_hash(system+messages)\nfor each Completion\n→ valid_request_hash_counts\n→ context_to_response"]
    C["Pass 2: normalized_strs prefix comparison\nif strs[j].startswith(strs[i]) → keep[i]=False\n→ final_completions"]
    D["Pass 3: replay messages in surviving Completion\nfor each assistant msg:\n  h = get_messages_hash(current_history)\n  msg[generation] = remaining_hash_counts[h] > 0"]
    E["Annotated Completions\n(each assistant msg has generation=True/False)"]

    A --> B --> C --> D --> E
```

Sources: [convert/dedup.py:57-207]()

---

## Message Conversion: `convert_completion_to_msg`

After deduplication, each surviving `Completion` is passed to `convert_completion_to_msg()` in `utils.py`. This function transforms the Anthropic-native message format into a normalized output format.

**Figure: Conversion Functions and Their Roles**

```mermaid
flowchart TD
    COMP["Completion object"]
    CM["convert_messages(messages, system)\n→ list of dicts with role/content/tool_calls"]
    CT["convert_tools(tools)\n→ OpenAI-style function definitions"]
    CR["convert_response(completion_content)\n→ final assistant message dict"]

    COMP -->|"completion.messages, completion.system"| CM
    COMP -->|"completion.tools"| CT
    COMP -->|"completion.completion"| CR

    CM --> OUT["{ meta, tools, messages }"]
    CT --> OUT
    CR -->|"appended to messages"| OUT
```

Sources: [convert/utils.py:290-325]()

### `convert_tools`

Converts Anthropic tool definitions (`name`, `description`, `input_schema`) to OpenAI-style `{"type": "function", "function": {...}}` format.

[convert/utils.py:93-123]()

### `convert_messages`

Iterates over the full message history and converts each message:

| Source role / content type | Output |
|---|---|
| `system` blocks (passed as arg) | `{"role": "system", "content": "..."}` |
| `user` with `type=text` | `{"role": "user", "content": "..."}` |
| `user` with `type=tool_result` | `{"role": "tool", "tool_name": "...", "content": "..."}` |
| `assistant` with `type=text` | `{"role": "assistant", "content": "...", "reasoning_content": "...", "generation": bool}` |
| `assistant` with `type=tool_use` | Adds `tool_calls: [{name, arguments}]` to the assistant message |
| `assistant` with `type=thinking` | Extracted into `reasoning_content` field |

If any assistant message contains more than one `thinking` block, `convert_messages` returns `None`, and the entire record is discarded.

[convert/utils.py:126-243]()

### `convert_response`

Converts the `completion` list (the final API response content) into a single assistant message dict, reading the `generation` flag from the content items as injected by `deduplicate_and_mark`.

[convert/utils.py:246-287]()

### `min_assistant_turns` Filter

After conversion, `convert_completion_to_msg` counts the number of messages with `"role": "assistant"`. If the count is below `min_assistant_turns` (default: `3`), the function returns `None` and the record is excluded from the output. This filters out short or aborted sessions.

[convert/utils.py:314-319]()

---

## Output Format

Each surviving record written to `merged_trajectories.jsonl` has the following top-level structure:

```
{
  "meta": {
    "session_id": "...",
    "biz_id": "...",
    "model": "...",
    "max_tokens": 16000,
    ... (other metadata from request_body.metadata)
  },
  "tools": [
    { "type": "function", "function": { "name": "...", "description": "...", "parameters": {...} } }
  ],
  "messages": [
    { "role": "system", "content": "..." },
    { "role": "user", "content": "..." },
    { "role": "assistant", "content": "...", "reasoning_content": "...", "generation": true, "tool_calls": [...] },
    { "role": "tool", "tool_name": "...", "content": "..." },
    ...
  ]
}
```

The `generation` flag on each assistant message distinguishes real model outputs (training-relevant) from replayed context. The final response message also carries `generation` as set by pass 3 of `deduplicate_and_mark`.

Sources: [convert/utils.py:290-325](), [convert/utils.py:231-242]()

---

## Output File Chunking

If the total number of saved records exceeds `chunk_size` (default: `10,000`), the output is split across multiple files named `{stem}_part001.jsonl`, `{stem}_part002.jsonl`, etc., in the same directory as `output_path`. Otherwise, all records are written to the single `output_path` file.

Temporary bucket files are deleted after the final merge using `shutil.rmtree`.

Sources: [convert/convert_cc_traj_to_msg.py:217-258]()

---

# Page: Automated Evaluation

# Automated Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluate.py](evaluate.py)
- [results/converted_for_training.jsonl](results/converted_for_training.jsonl)
- [results/test_scores.json](results/test_scores.json)

</details>



This page covers `evaluate.py`, the final stage of the mini-vela pipeline. It takes the merged trajectory produced by the `convert/` subsystem and scores it against a per-task checklist using an LLM judge, producing `scores.json`.

For the preceding stage that produces the input to evaluation, see [Trajectory Processing](#3.4). For an overview of the full five-stage pipeline, see [The Evaluation Pipeline](#3).

---

## Position in the Pipeline

Automated Evaluation is Stage 5. It runs after trajectory processing and reads from `results/merged_trajectories.jsonl`. It has no dependency on the proxy or any running containers.

**Pipeline entry point (from `run.sh`):**

```
python evaluate.py \
    --trajectories results/merged_trajectories.jsonl \
    --data MiniMaxAI/OctoCodingBench \
    --output results/scores.json
```

Sources: [evaluate.py:1-17](), [README.md:75-98]()

---

## High-Level Data Flow

**Diagram: evaluate.py data flow from inputs to scores.json**

```mermaid
flowchart TD
    TrajFile["results/merged_trajectories.jsonl"]
    DataFile["--data JSONL\n(OctoBench checklist)"]
    LoadTraj["load_trajectory(filepath)"]
    LoadCases["main(): load cases by instance_id"]
    SelectRecord["select primary record\n(tools non-empty, most messages)"]
    FormatPrompt["format_trajectory_for_eval(record, checklist)"]
    EVAL_PROMPT["EVAL_PROMPT template\n(tools + messages + checklist)"]
    CallLLM["call_llm(prompt, ...)"]
    ParseResult["parse_eval_result(response_text)"]
    CalcReward["calculate_reward(eval_result)"]
    GetDetailed["get_detailed_results(eval_result)"]
    Output["results/scores.json"]

    TrajFile --> LoadTraj
    DataFile --> LoadCases
    LoadTraj --> SelectRecord
    SelectRecord --> FormatPrompt
    LoadCases --> FormatPrompt
    EVAL_PROMPT --> FormatPrompt
    FormatPrompt --> CallLLM
    CallLLM --> ParseResult
    ParseResult --> CalcReward
    ParseResult --> GetDetailed
    CalcReward --> Output
    GetDetailed --> Output
```

Sources: [evaluate.py:99-444]()

---

## CLI Arguments

`evaluate.py` is invoked via `main()` [evaluate.py:355-444]().

| Argument | Required | Default | Description |
|---|---|---|---|
| `--trajectories` | Yes | — | Path to merged trajectory file or directory of `.jsonl` files |
| `--data` | Yes | — | JSONL file containing task instances with checklists |
| `--output` | No | `./scores.json` | Output path for scores |
| `--model` | No | `gpt-4o` | LLM judge model name |
| `--api-key` | No | `$OPENAI_API_KEY` | API key for judge LLM |
| `--base-url` | No | `$OPENAI_BASE_URL` | Base URL for judge LLM |
| `--case` | No | — | Evaluate only a single `instance_id` (for debugging) |

Sources: [evaluate.py:355-398]()

---

## Input Modes

`evaluate.py` accepts two input layouts for `--trajectories`:

**Diagram: input path resolution in main()**

```mermaid
flowchart TD
    TrajArg["--trajectories path"]
    IsFile{"traj_path.is_file()?"}
    SingleFile["Read all lines\ngroup by meta.session_id\nsession_to_file: session_id -> filepath"]
    Directory["glob *.jsonl\nsession_to_file: stem -> filepath"]
    Match["match instance_id to session_to_file"]

    TrajArg --> IsFile
    IsFile -->|Yes| SingleFile
    IsFile -->|No| Directory
    SingleFile --> Match
    Directory --> Match
```

When the input is a single file (e.g., `merged_trajectories.jsonl`), the script reads each line and maps each record's `meta.session_id` to the file path. When the input is a directory, each file's stem (filename without `.jsonl`) is used as the key.

The `instance_id` from the `--data` checklist is then matched against these keys.

Sources: [evaluate.py:372-392]()

---

## Trajectory Selection: `load_trajectory`

When multiple JSONL records exist for a single trajectory file (as produced by multi-turn or multi-session scenarios), `load_trajectory` applies a deterministic selection policy [evaluate.py:99-124]():

1. Parse all lines in the file into a list of records.
2. Filter to records where `tools` is a non-empty array.
3. If any such records exist, return the one with the most entries in `messages`.
4. If no records have tools, return the last record in the file.

This prioritizes agent runs (which use tools) and selects the longest conversation as the most complete representation of the task.

Sources: [evaluate.py:99-124]()

---

## Prompt Construction: `format_trajectory_for_eval`

`format_trajectory_for_eval` [evaluate.py:127-200]() prepares the conversation for the LLM judge. It applies truncation limits before inserting into the `EVAL_PROMPT` template [evaluate.py:28-96]():

| Content Type | Truncation Limit |
|---|---|
| `tool` role message `content` | 5,000 characters |
| `assistant` role `content` (string or list) | 50,000 characters |
| `assistant` role `reasoning_content` | 50,000 characters |

It also annotates each assistant message with an `assistant_turn_index` counter, so the LLM judge can reference specific turns in its reasoning.

**Diagram: EVAL_PROMPT template structure**

```mermaid
flowchart TD
    subgraph EVAL_PROMPT["EVAL_PROMPT (evaluate.py:28-96)"]
        Section1["=====INPUT CONVERSATION=====\n====TOOLS===\n{tools}\n====TOOLS===\n====MESSAGES===\n{messages}\n====MESSAGES==="]
        Section2["=====CHECKLIST TO EVALUATE=====\n{checklist}\n=====CHECKLIST TO EVALUATE====="]
        Section3["Evaluation Rules\n(judge criteria + output format spec)"]
    end
    ToolsList["tools: list of function schemas\n(JSON, one per line)"]
    MessagesList["messages: annotated conversation\n(role, content, reasoning_content,\nassistant_turn_index, tool_calls)"]
    ChecklistJSON["checklist: dict\n(category -> description + checks[])"]

    ToolsList --> Section1
    MessagesList --> Section1
    ChecklistJSON --> Section2
```

Sources: [evaluate.py:28-96](), [evaluate.py:127-200]()

---

## LLM Judge Call: `call_llm`

`call_llm` [evaluate.py:203-217]() uses the `openai` Python client with the following fixed parameters:

- `temperature=0.0` — deterministic output
- `max_tokens=4096`
- Model and credentials sourced from CLI args, falling back to `OPENAI_API_KEY` and `OPENAI_BASE_URL` environment variables

The judge is instructed to evaluate every `role == "assistant"` message including `content`, `reasoning_content`, and `tool_calls`. The output must be valid JSON matching the checklist structure with added `reasoning` and `result` fields.

Sources: [evaluate.py:203-217]()

---

## Result Parsing: `parse_eval_result`

`parse_eval_result` [evaluate.py:220-232]() strips markdown code fences (` ```json ` or ` ``` `) from the LLM response before calling `json.loads`. On parse failure, it returns a dict with an `"error"` key and the raw response text.

Sources: [evaluate.py:220-232]()

---

## Reward Computation

Two functions compute scores from the parsed result:

### `calculate_reward`

[evaluate.py:235-253]() — Iterates all categories and their `checks` lists. Counts `total` checks and `success` results. Returns `round(success / total, 3)`. Returns `0.0` on error or zero checks.

### `calculate_reward` → `binary_reward`

Computed inline in `evaluate_single` [evaluate.py:344](): `1` if `reward == 1.0`, else `0`. A task passes only if every single check succeeds.

### `get_detailed_results`

[evaluate.py:256-300]() — Produces a breakdown of check counts grouped by category name and by `check_type` (e.g., `compliance`, `understanding`, `implementation`).

**Diagram: reward computation from parsed LLM output**

```mermaid
flowchart LR
    ParsedJSON["parse_eval_result()\n-> dict by category"]
    CalcReward["calculate_reward()\nfor each category:\n  for each check:\n    count total, count success\nreturn success/total"]
    Reward["reward: float\n(0.0 to 1.0, 3dp)"]
    BinaryReward["binary_reward: int\n1 if reward==1.0 else 0"]
    Detailed["get_detailed_results()\n-> by_category, by_check_type"]

    ParsedJSON --> CalcReward
    CalcReward --> Reward
    Reward --> BinaryReward
    ParsedJSON --> Detailed
```

Sources: [evaluate.py:235-300](), [evaluate.py:339-345]()

---

## Output: `scores.json`

The final output is written by `main()` [evaluate.py:424-435]() as a JSON file with two top-level keys.

### `results` array

Each element corresponds to one evaluated task instance:

```json
{
  "instance_id": "benchmark-example-001",
  "success": true,
  "reward": 0.938,
  "binary_reward": 0,
  "eval_result": {
    "SP": {
      "description": "...",
      "checks": [
        {
          "check_id": "SP_language_match",
          "description": "...",
          "check_type": "compliance",
          "reasoning": "Brief explanation from the judge",
          "result": "success"
        }
      ]
    }
  },
  "detailed_results": {
    "total_checks": 32,
    "total_success": 30,
    "total_fail": 2,
    "by_category": {
      "SP": { "success": 13, "fail": 1, "total": 14 }
    },
    "by_check_type": {
      "compliance": { "success": 25, "fail": 1 },
      "understanding": { "success": 5, "fail": 0 }
    }
  }
}
```

- `success`: `true` if the LLM call and parse completed without exception.
- `reward`: fraction of checks passed.
- `binary_reward`: `1` only if all checks passed.
- `eval_result`: the structured judge output mirroring the checklist schema.
- `detailed_results`: check counts broken down by category and `check_type`.

### `summary` object

| Field | Description |
|---|---|
| `total` | Number of instances evaluated |
| `success_count` | Instances where `success == true` (no errors) |
| `avg_reward` | Mean `reward` across all instances |
| `pass_count` | Instances where `binary_reward == 1` |

Sources: [evaluate.py:400-435](), [results/test_scores.json:1-313]()

---

## Function Reference

**Diagram: evaluate.py function call graph**

```mermaid
flowchart TD
    main["main()"]
    evaluate_single["evaluate_single(trajectory_path, case_data, llm_config)"]
    load_trajectory["load_trajectory(filepath)"]
    format_trajectory_for_eval["format_trajectory_for_eval(record, checklist)"]
    call_llm["call_llm(prompt, api_key, base_url, model)"]
    parse_eval_result["parse_eval_result(response_text)"]
    calculate_reward["calculate_reward(eval_result)"]
    get_detailed_results["get_detailed_results(eval_result)"]

    main -->|"per instance_id"| evaluate_single
    evaluate_single --> load_trajectory
    evaluate_single --> format_trajectory_for_eval
    evaluate_single --> call_llm
    call_llm --> parse_eval_result
    evaluate_single --> parse_eval_result
    parse_eval_result --> calculate_reward
    parse_eval_result --> get_detailed_results
```

| Function | File Location | Role |
|---|---|---|
| `main` | [evaluate.py:355-444]() | CLI entry point, file I/O, loop over instances |
| `evaluate_single` | [evaluate.py:303-352]() | Orchestrates one task's evaluation |
| `load_trajectory` | [evaluate.py:99-124]() | Selects primary record from a trajectory file |
| `format_trajectory_for_eval` | [evaluate.py:127-200]() | Truncates and formats record into `EVAL_PROMPT` |
| `call_llm` | [evaluate.py:203-217]() | Calls OpenAI-compatible judge API |
| `parse_eval_result` | [evaluate.py:220-232]() | Strips code fences and parses JSON response |
| `calculate_reward` | [evaluate.py:235-253]() | Computes fractional reward from check results |
| `get_detailed_results` | [evaluate.py:256-300]() | Produces per-category and per-type breakdowns |

Sources: [evaluate.py:99-444]()

---

# Page: Scaffolds

# Scaffolds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scaffolds/__init__.py](scaffolds/__init__.py)
- [scaffolds/base.py](scaffolds/base.py)

</details>



This page describes the scaffold abstraction layer: what scaffolds are, the contract every scaffold must fulfill, how the registry and factory work, and how to add a new scaffold. For implementation details of individual scaffolds, see [Claude Code Scaffold](#4.1), [Kilo Dev Scaffold](#4.2), and [Droid Scaffold](#4.3).

---

## What Is a Scaffold?

A scaffold is an adapter between the benchmark runner and a specific AI coding agent CLI tool (e.g., `claude`, `kilocode`, `droid`). Because each CLI tool has its own:

- environment variable requirements
- configuration file format
- command-line invocation syntax

...the scaffold encapsulates all of this tool-specific knowledge behind a uniform three-method interface. The benchmark runner ([3.2](#3.2)) calls these methods without knowing which CLI is underneath.

Each scaffold corresponds to a named entry in the task instance dataset. When `benchmark_runner.py` reads `case["scaffold"]["name"]`, it passes that name to `get_scaffold()` to get the correct implementation.

Sources: [scaffolds/base.py:1-10](), [scaffolds/__init__.py:1-18]()

---

## The `BaseScaffold` Contract

All scaffolds inherit from `BaseScaffold` ([scaffolds/base.py:30-103]()) and must implement exactly three abstract methods:

**Method contract diagram:**

```mermaid
classDiagram
    class BaseScaffold {
        <<abstract>>
        +name: str
        +get_docker_env(proxy_url, model) Dict~str,str~
        +get_setup_script(proxy_url, model) str
        +build_commands(queries, system_prompt, model) List~str~
        +__repr__() str
    }
    class ClaudeCodeScaffold {
        +name = "claudecode"
        +get_docker_env()
        +get_setup_script()
        +build_commands()
    }
    class KiloDevScaffold {
        +name = "kilo-dev"
        +get_docker_env()
        +get_setup_script()
        +build_commands()
    }
    class DroidScaffold {
        +name = "droid"
        +get_docker_env()
        +get_setup_script()
        +build_commands()
    }
    BaseScaffold <|-- ClaudeCodeScaffold
    BaseScaffold <|-- KiloDevScaffold
    BaseScaffold <|-- DroidScaffold
```

Sources: [scaffolds/base.py:30-104](), [scaffolds/__init__.py:29-33]()

### Method Descriptions

| Method | Signature | Purpose | Return type |
|---|---|---|---|
| `get_docker_env` | `(proxy_url, model=None)` | Returns env vars injected into the Docker container via `docker run -e` | `Dict[str, str]` |
| `get_setup_script` | `(proxy_url, model=None)` | Returns a shell script run inside the container before task commands | `str` |
| `build_commands` | `(queries, system_prompt=None, model=None)` | Returns one shell command string per user query in `queries` | `List[str]` |

All three methods accept `proxy_url` — the address of the LiteLLM proxy running on the host, typically `http://host.docker.internal:4000`. This is passed through to point each CLI tool at the intercepting proxy rather than the real upstream API.

Sources: [scaffolds/base.py:39-100]()

#### `get_docker_env`

Returns a flat dictionary of environment variable name→value pairs. The benchmark runner passes each entry to Docker as a `-e KEY=VALUE` flag. This is how each scaffold redirects the CLI's API calls to the proxy (e.g., by overriding `ANTHROPIC_BASE_URL`).

[scaffolds/base.py:39-55]()

#### `get_setup_script`

Returns a shell script string executed inside the container as the first step. Typical uses include installing the CLI via `npm install` or `curl`, and writing tool-specific JSON configuration files to expected locations (e.g., `~/.claude/settings.json`).

[scaffolds/base.py:57-75]()

#### `build_commands`

Takes a list of `queries` (from the task instance's `user_query` field) and returns a list of shell command strings of equal length. The first command typically initializes a session; subsequent commands typically continue the same session. The `model` parameter is passed directly to the CLI via a flag.

[scaffolds/base.py:77-100]()

---

## Registry and Factory (`scaffolds/__init__.py`)

The module uses a simple dict-based registry pattern. The registry maps scaffold name strings to their classes:

```
_REGISTRY = {
    "claudecode": ClaudeCodeScaffold,
    "kilo-dev":   KiloDevScaffold,
    "droid":      DroidScaffold,
}
```

[scaffolds/__init__.py:29-33]()

**How benchmark_runner.py uses the factory:**

```mermaid
sequenceDiagram
    participant BR as "benchmark_runner.py"
    participant F as "get_scaffold() [__init__.py]"
    participant R as "_REGISTRY [__init__.py]"
    participant S as "BaseScaffold subclass"
    BR->>F: "get_scaffold(case['scaffold']['name'])"
    F->>R: "_REGISTRY.get(name)"
    R-->>F: "ScaffoldClass"
    F->>S: "ScaffoldClass() [instantiate]"
    S-->>BR: "scaffold instance"
    BR->>S: "scaffold.get_docker_env(proxy_url, model)"
    BR->>S: "scaffold.get_setup_script(proxy_url, model)"
    BR->>S: "scaffold.build_commands(queries, system_prompt, model)"
```

Sources: [scaffolds/__init__.py:36-61]()

### `get_scaffold(name: str) -> BaseScaffold`

The primary public entry point. Looks up `name` in `_REGISTRY`, instantiates the class with no arguments, and returns the instance. Raises `ValueError` if `name` is not registered, including the list of available names in the error message.

[scaffolds/__init__.py:36-61]()

### `list_scaffolds() -> list[str]`

Returns `list(_REGISTRY.keys())` — the set of all registered scaffold names. Useful for validation or help text.

[scaffolds/__init__.py:64-71]()

---

## Supported Models

`scaffolds/base.py` defines two module-level constants that are re-exported from `scaffolds/__init__.py`:

| Constant | Value |
|---|---|
| `DEFAULT_MODEL` | `"claude-sonnet-4-5-20250929"` |
| `SUPPORTED_MODELS` | See table below |

[scaffolds/base.py:15-27]()

**`SUPPORTED_MODELS` list:**

| Model name | Provider |
|---|---|
| `claude-sonnet-4-5-20250929` | Anthropic (default) |
| `claude-opus-4-5-20251101` | Anthropic |
| `claude-haiku-4-5-20251001` | Anthropic |
| `gemini-3-pro` | Google Gemini |
| `deepseek-chat` | DeepSeek |

These names correspond directly to the `model_name` entries in `proxy/litellm_config.yaml`. Passing any of these to a scaffold's methods produces a command that the proxy can route correctly.

Sources: [scaffolds/base.py:15-27]()

---

## How the Scaffold Fits into Task Execution

The following diagram traces the data flow from a task instance through the scaffold layer to a running Docker container:

```mermaid
flowchart TD
    DS["OctoBench dataset record\ncase['scaffold']['name']"]
    GS["get_scaffold(name)\n[scaffolds/__init__.py]"]
    SC["BaseScaffold instance\n(ClaudeCodeScaffold / KiloDevScaffold / DroidScaffold)"]
    ENV["get_docker_env(proxy_url, model)\n→ Dict of -e KEY=VAL flags"]
    SETUP["get_setup_script(proxy_url, model)\n→ shell script string"]
    CMDS["build_commands(queries, system_prompt, model)\n→ List of CLI invocations"]
    DR["docker run\n--env-file ...\n[setup_script && cmd1 && cmd2]"]
    PROXY["LiteLLM Proxy :4000\n[proxy/start_proxy.py]"]

    DS --> GS
    GS --> SC
    SC --> ENV
    SC --> SETUP
    SC --> CMDS
    ENV --> DR
    SETUP --> DR
    CMDS --> DR
    DR -->|"API calls intercepted"| PROXY
```

Sources: [scaffolds/__init__.py:1-84](), [scaffolds/base.py:30-104]()

---

## Adding a New Scaffold

To integrate a new AI coding agent CLI, follow these steps (no existing files need to be modified except `__init__.py`):

1. **Create a new file** in `scaffolds/`, e.g., `scaffolds/my_agent.py`.
2. **Subclass `BaseScaffold`** and implement all three abstract methods:
   - Set `name` to the string that will appear in `case["scaffold"]["name"]`.
   - `get_docker_env`: return any env vars the CLI needs (API keys, base URLs).
   - `get_setup_script`: return a shell script that installs and configures the CLI.
   - `build_commands`: return one command per query, handling first-turn vs. continuation semantics.
3. **Register the class** in `scaffolds/__init__.py` by adding an entry to `_REGISTRY`:

   ```
   _REGISTRY["my-agent"] = MyAgentScaffold
   ```

   [scaffolds/__init__.py:29-33]()

4. Optionally, add the class to `__all__` in [scaffolds/__init__.py:75-84]().

If the new CLI uses a model name not already in `SUPPORTED_MODELS`, add the name to that list in [scaffolds/base.py:15-24]() and add a corresponding entry to `proxy/litellm_config.yaml`.

Sources: [scaffolds/__init__.py:1-18](), [scaffolds/base.py:15-27]()

---

# Page: Claude Code Scaffold

# Claude Code Scaffold

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scaffolds/base.py](scaffolds/base.py)
- [scaffolds/claudecode.py](scaffolds/claudecode.py)

</details>



This page covers the `ClaudeCodeScaffold` implementation in `scaffolds/claudecode.py`, which integrates the [Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code) into the benchmark framework. It documents the Docker environment setup, configuration file generation, and command construction specific to this scaffold.

For a description of the `BaseScaffold` contract and the scaffold registry, see [Scaffolds](#4). For details on how `benchmark_runner.py` invokes scaffold methods during task execution, see [Benchmark Runner](#3.2).

---

## Role in the Pipeline

`ClaudeCodeScaffold` bridges the benchmark runner and the `claude` CLI tool running inside a Docker container. It is responsible for three things:

1. Injecting environment variables so the `claude` process sends API requests to the LiteLLM proxy instead of Anthropic directly.
2. Writing a `settings.json` file that grants the necessary tool permissions to the Claude Code agent.
3. Constructing the sequence of `claude` CLI invocations for each task's queries.

The scaffold is identified by the string `"claudecode"`, which must match the `scaffold.name` field in a task instance from the OctoCodingBench dataset. The registry in `scaffolds/__init__.py` maps this name to the class at startup.

Sources: [scaffolds/claudecode.py:1-17](), [scaffolds/base.py:30-37]()

---

## Class Structure

**Diagram: ClaudeCodeScaffold — Code Entity Map**

```mermaid
classDiagram
    class BaseScaffold {
        <<abstract, scaffolds/base.py>>
        +name: str
        +get_docker_env(proxy_url, model) Dict
        +get_setup_script(proxy_url, model) str
        +build_commands(queries, system_prompt, model) List
    }

    class ClaudeCodeScaffold {
        <<scaffolds/claudecode.py>>
        +name = "claudecode"
        +ALLOWED_PERMISSIONS: List~str~
        +get_docker_env(proxy_url, model) Dict
        +get_setup_script(proxy_url, model) str
        +build_commands(queries, system_prompt, model) List
        -_escape_for_shell(text) str
    }

    BaseScaffold <|-- ClaudeCodeScaffold
```

Sources: [scaffolds/claudecode.py:12-113](), [scaffolds/base.py:30-104]()

---

## Docker Environment Variables

`get_docker_env()` returns exactly two environment variables:

| Variable | Value | Purpose |
|---|---|---|
| `ANTHROPIC_BASE_URL` | `proxy_url` argument | Redirects Claude Code's HTTP client to the LiteLLM proxy at `http://host.docker.internal:4000` |
| `ANTHROPIC_API_KEY` | `"fake-key"` | Satisfies the CLI's key validation; the actual API key is held by the proxy |

The `claude` CLI reads `ANTHROPIC_BASE_URL` to override the default `https://api.anthropic.com` endpoint. Because all authentication happens at the proxy layer, the in-container key value is irrelevant.

Sources: [scaffolds/claudecode.py:33-41]()

---

## Container Initialization: `get_setup_script()`

Before any `claude` command runs, the benchmark runner executes the shell script returned by `get_setup_script()`. For `ClaudeCodeScaffold`, this creates the Claude Code configuration file.

**What the script does:**

```
mkdir -p ~/.claude && echo '<settings_json>' > ~/.claude/settings.json
```

The generated `settings.json` contains two top-level keys:

| Key | Value |
|---|---|
| `env.ANTHROPIC_BASE_URL` | The proxy URL — set here in addition to the Docker env var for redundancy |
| `permissions.allow` | The full list from `ALLOWED_PERMISSIONS` |

**`ALLOWED_PERMISSIONS`** [scaffolds/claudecode.py:19-31]():

| Permission | Scope |
|---|---|
| `Bash(*)` | Unrestricted shell execution |
| `Write(*)` | File writes anywhere |
| `Edit(*)` | File edits anywhere |
| `Read(*)` | File reads anywhere |
| `WebFetch(*)` | HTTP requests |
| `TodoRead(*)` | Task list reads |
| `TodoWrite(*)` | Task list writes |
| `Task(*)`| Subtask spawning |
| `Glob(*)` | File glob operations |
| `Grep(*)` | Search operations |
| `LS(*)` | Directory listing |

These permissions map directly to Claude Code's built-in tool set. Granting `(*)` on each means no path or pattern restrictions apply within the container.

Sources: [scaffolds/claudecode.py:43-59]()

---

## Command Construction: `build_commands()`

`build_commands()` takes a list of query strings and produces one `claude` CLI invocation per query. The first query starts a new session; subsequent queries continue it.

**Diagram: Command Construction Flow**

```mermaid
flowchart TD
    IN["build_commands(queries, system_prompt, model)"]
    IN --> LOOP["For each query in queries"]
    LOOP --> ESC["_escape_for_shell(query)"]
    ESC --> IDX{"index == 0?"}

    IDX -->|"Yes (first query)"| FIRST["claude --model {model_name}\n--dangerously-skip-permissions\n-p \"{escaped_query}\""]
    FIRST --> HASP{"system_prompt\nprovided?"}
    HASP -->|"Yes"| WITHSP["append --system-prompt \"{escaped_sp}\""]
    HASP -->|"No"| NOOP["(no additional flag)"]

    IDX -->|"No (continuation)"| CONT["claude --dangerously-skip-permissions\n-c -p \"{escaped_query}\""]

    WITHSP --> OUT["append to commands list"]
    NOOP --> OUT
    CONT --> OUT
    OUT --> LOOP
```

Sources: [scaffolds/claudecode.py:61-101]()

### First Query

```
claude --model <model_name> --dangerously-skip-permissions -p "<escaped_query>"
```

With an optional system prompt:

```
claude --model <model_name> --dangerously-skip-permissions -p "<escaped_query>" --system-prompt "<escaped_system_prompt>"
```

- `--model` is set to the `model` argument if provided, otherwise `DEFAULT_MODEL` from `scaffolds/base.py` (`"claude-sonnet-4-5-20250929"`).
- `--dangerously-skip-permissions` bypasses Claude Code's interactive permission prompts. This flag is required because the container has no TTY for user interaction.
- `-p` passes the query as a non-interactive prompt.
- `--system-prompt` is only included when `system_prompt` is not `None`.

### Continuation Queries

```
claude --dangerously-skip-permissions -c -p "<escaped_query>"
```

- `-c` resumes the most recent Claude Code session in the current directory. The `--model` flag is omitted because the session already has a model bound to it.
- There is no `--system-prompt` flag, as the system prompt from the first turn persists in the session state.

Sources: [scaffolds/claudecode.py:83-101]()

---

## Shell Escaping: `_escape_for_shell()`

Queries and system prompts are embedded inside double-quoted shell strings. The static method `_escape_for_shell()` [scaffolds/claudecode.py:103-113]() escapes four characters in order:

| Character | Escaped To | Reason |
|---|---|---|
| `\` | `\\` | Must be escaped first to avoid double-escaping |
| `"` | `\"` | Prevents breaking out of the surrounding double-quote delimiters |
| `$` | `\$` | Prevents shell variable expansion |
| `` ` `` | `` \` `` | Prevents command substitution |

The order of substitution matters: backslashes are replaced before the others so that already-escaped sequences are not re-escaped.

Sources: [scaffolds/claudecode.py:103-113]()

---

## End-to-End Data Flow

**Diagram: ClaudeCodeScaffold — Runtime Interaction**

```mermaid
sequenceDiagram
    participant BR as "benchmark_runner.py"
    participant CS as "ClaudeCodeScaffold"
    participant DC as "Docker Container"
    participant CL as "claude CLI"
    participant PX as "LiteLLM Proxy (:4000)"

    BR->>CS: "get_docker_env(proxy_url, model)"
    CS-->>BR: "{ANTHROPIC_BASE_URL, ANTHROPIC_API_KEY}"
    BR->>CS: "get_setup_script(proxy_url)"
    CS-->>BR: "mkdir -p ~/.claude && echo ... > settings.json"
    BR->>CS: "build_commands(queries, system_prompt, model)"
    CS-->>BR: "['claude --model ... -p ...', 'claude -c -p ...']"
    BR->>DC: "docker run (with env vars + setup script + commands)"
    DC->>DC: "execute setup script → writes ~/.claude/settings.json"
    DC->>CL: "claude --model ... -p 'first query'"
    CL->>PX: "POST /v1/messages (ANTHROPIC_BASE_URL=proxy)"
    PX-->>CL: "LLM response"
    CL->>DC: "(task work: file edits, bash, etc.)"
    DC->>CL: "claude -c -p 'second query'"
    CL->>PX: "POST /v1/messages"
    PX-->>CL: "LLM response"
```

Sources: [scaffolds/claudecode.py:33-113](), [scaffolds/base.py:39-100]()

---

# Page: Kilo Dev Scaffold

# Kilo Dev Scaffold

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scaffolds/base.py](scaffolds/base.py)
- [scaffolds/kilo_dev.py](scaffolds/kilo_dev.py)

</details>



This page documents the `KiloDevScaffold` implementation in [scaffolds/kilo_dev.py](), covering its Docker environment configuration, `@kilocode/cli` installation procedure, `config.json` schema, and CLI command construction. For the abstract interface that `KiloDevScaffold` implements, see the Scaffolds overview ([4](#4)). For the other scaffold implementations, see Claude Code Scaffold ([4.1](#4.1)) and Droid Scaffold ([4.3](#4.3)).

---

## Role in the Pipeline

`KiloDevScaffold` is one of three concrete scaffold implementations. The benchmark runner selects it when a task instance specifies `scaffold.name = "kilo-dev"`. Once selected, three methods are called in sequence to configure and drive the Docker container that executes the task.

**Scaffold identity:** `name = "kilo-dev"` ([scaffolds/kilo_dev.py:17]())

**Diagram: KiloDevScaffold in the benchmark execution flow**

```mermaid
sequenceDiagram
    participant BR as "benchmark_runner.py"
    participant REG as "ScaffoldRegistry (__init__.py)"
    participant KS as "KiloDevScaffold (kilo_dev.py)"
    participant DC as "Docker Container"
    participant PX as "LiteLLM Proxy (:4000)"

    BR->>REG: "get_scaffold('kilo-dev')"
    REG-->>BR: "KiloDevScaffold instance"
    BR->>KS: "get_docker_env(proxy_url, model)"
    KS-->>BR: "{ HOME, CI, TERM, NO_COLOR }"
    BR->>KS: "get_setup_script(proxy_url, model)"
    KS-->>BR: "npm install + config.json write"
    BR->>DC: "docker run with env vars + setup script"
    BR->>KS: "build_commands(queries, system_prompt, model)"
    KS-->>BR: "['kilocode --auto --json ...', ...]"
    BR->>DC: "execute commands"
    DC->>PX: "HTTP POST /v1/chat/completions"
```

Sources: [scaffolds/kilo_dev.py:1-141](), [scaffolds/base.py:30-103]()

---

## Docker Environment Variables

`get_docker_env()` ([scaffolds/kilo_dev.py:37-46]()) returns four environment variables injected into the Docker container at startup. No API key or proxy URL is set here; instead, these are encoded into the `config.json` file written by the setup script.

| Variable | Value | Purpose |
|---|---|---|
| `HOME` | `/tmp` | Ensures writable home directory regardless of container user |
| `CI` | `true` | Disables interactive prompts in the CLI |
| `TERM` | `dumb` | Suppresses advanced terminal escape sequences |
| `NO_COLOR` | `1` | Disables ANSI color output |

The `CI=true` and `TERM=dumb` pair is particularly important: `@kilocode/cli` detects these to suppress its TUI (terminal user interface), making output parseable in a non-interactive Docker environment.

Sources: [scaffolds/kilo_dev.py:37-46]()

---

## Setup Script

`get_setup_script()` ([scaffolds/kilo_dev.py:48-90]()) produces a shell script that runs once inside the container before any task commands. It has two responsibilities: install `@kilocode/cli` via npm, and write the CLI's `config.json` configuration file.

**Diagram: Setup script execution steps**

```mermaid
flowchart TD
    A["mkdir -p $HOME/.npm-global"] --> B["npm config set prefix $HOME/.npm-global"]
    B --> C["npm install -g @kilocode/cli@0.10.2"]
    C --> D["export PATH=$HOME/.npm-global/bin:$PATH"]
    D --> E["mkdir -p $HOME/.kilocode/cli"]
    E --> F["echo config_json > $HOME/.kilocode/cli/config.json"]
```

Sources: [scaffolds/kilo_dev.py:81-88]()

### npm Installation

The CLI is installed at a user-local prefix (`$HOME/.npm-global`) rather than a system path, so root permissions are not required. The version is pinned to `@kilocode/cli@0.10.2` ([scaffolds/kilo_dev.py:84]()).

### config.json Schema

The configuration file is written to `$HOME/.kilocode/cli/config.json`. The `config` dict is built in `get_setup_script()` ([scaffolds/kilo_dev.py:60-77]()) and serialized to JSON.

| Field | Value | Notes |
|---|---|---|
| `version` | `"1.0.0"` | Config schema version |
| `mode` | `"code"` | Operating mode for the CLI |
| `telemetry` | `false` | Disables telemetry reporting |
| `provider` | `"default"` | Active provider ID |
| `providers[0].id` | `"default"` | Provider identifier |
| `providers[0].provider` | `"openai"` | Protocol used (OpenAI-compatible) |
| `providers[0].openAiApiKey` | `"fake-api-key-for-proxy"` | Placeholder; proxy handles real auth |
| `providers[0].openAiBaseUrl` | `{proxy_url}/v1` | Points to the LiteLLM proxy |
| `providers[0].openAiModelId` | `model` or `DEFAULT_MODEL` | Model name passed to the proxy |
| `autoApproval` | `AUTO_APPROVAL_CONFIG` | Full auto-approval policy (see below) |
| `theme` | `"dark"` | UI theme; has no effect in `--json` mode |
| `customThemes` | `{}` | No custom themes |

The `openAiBaseUrl` uses the `/v1` suffix ([scaffolds/kilo_dev.py:70]()) because `@kilocode/cli` appends endpoint paths (e.g., `/chat/completions`) relative to this base.

Sources: [scaffolds/kilo_dev.py:59-88]()

---

## Auto-Approval Configuration

`AUTO_APPROVAL_CONFIG` ([scaffolds/kilo_dev.py:19-35]()) is a class-level constant embedded into every `config.json`. It grants the CLI permission to perform all actions without user confirmation, which is required for unattended benchmark execution.

| Category | Key Settings |
|---|---|
| `read` | enabled, outside workspace allowed |
| `write` | enabled, outside workspace allowed, protected files allowed |
| `browser` | enabled |
| `execute` | enabled, `allowed: []` (all commands permitted), `denied: []` |
| `retry` | enabled, 10-second delay |
| `mcp` | enabled |
| `mode` | enabled |
| `subtasks` | enabled |
| `question` | enabled, 60-second timeout |
| `todo` | enabled |

The `execute.allowed` empty list is significant: per the CLI's behavior, an empty list means all shell commands are permitted. This is necessary because benchmark tasks issue arbitrary shell commands.

Sources: [scaffolds/kilo_dev.py:19-35]()

---

## Command Construction

`build_commands()` ([scaffolds/kilo_dev.py:92-128]()) takes the list of user queries and returns one CLI command string per query.

**Diagram: build_commands() data flow**

```mermaid
flowchart LR
    Q["queries: List[str]"] --> ESC["_escape_for_shell(query)"]
    ESC --> CMD["kilocode --auto --json \"escaped_query\""]
    CMD --> OUT["commands: List[str]"]
```

Sources: [scaffolds/kilo_dev.py:92-128]()

### Command Format

Every query, whether the first or a continuation, produces the same command structure:

```
kilocode --auto --json "<escaped_query>"
```

| Flag | Purpose |
|---|---|
| `--auto` | Non-interactive mode; suppresses user prompts |
| `--json` | JSON output mode; disables the TUI entirely |

Unlike `ClaudeCodeScaffold`, which uses `-c` to continue sessions, `KiloDevScaffold` does not have session continuation logic. Each query is issued independently.

Note that `system_prompt` and `model` parameters are accepted by `build_commands()` ([scaffolds/kilo_dev.py:93-96]()) but neither is used in command construction. The model is configured at setup time via `config.json`, and `@kilocode/cli@0.10.2` does not expose a system-prompt CLI flag.

Sources: [scaffolds/kilo_dev.py:92-128]()

### Shell Escaping

`_escape_for_shell()` ([scaffolds/kilo_dev.py:130-140]()) is a static method that makes query text safe to embed inside a double-quoted shell argument. It escapes four characters in order:

| Character | Escaped As | Reason |
|---|---|---|
| `\` | `\\` | Must be escaped first to avoid double-escaping |
| `"` | `\"` | Closes the surrounding double-quote |
| `$` | `\$` | Prevents variable expansion |
| `` ` `` | `` \` `` | Prevents command substitution |

The order matters: backslash is escaped before the others to ensure that the replacement sequences themselves are not re-escaped.

Sources: [scaffolds/kilo_dev.py:130-140]()

---

## Summary: Method Responsibilities

**Diagram: KiloDevScaffold methods and their outputs**

```mermaid
classDiagram
    class KiloDevScaffold {
        +name = "kilo-dev"
        +AUTO_APPROVAL_CONFIG: Dict
        +get_docker_env(proxy_url, model) Dict
        +get_setup_script(proxy_url, model) str
        +build_commands(queries, system_prompt, model) List~str~
        -_escape_for_shell(text) str
    }

    class DockerEnv {
        "HOME=/tmp"
        "CI=true"
        "TERM=dumb"
        "NO_COLOR=1"
    }

    class ConfigJson {
        "$HOME/.kilocode/cli/config.json"
        "provider: openai"
        "openAiBaseUrl: proxy_url/v1"
        "openAiModelId: model"
        "autoApproval: AUTO_APPROVAL_CONFIG"
    }

    class NpmInstall {
        "@kilocode/cli@0.10.2"
        "prefix: $HOME/.npm-global"
    }

    class CLICommands {
        "kilocode --auto --json query1"
        "kilocode --auto --json query2"
    }

    KiloDevScaffold --> DockerEnv : "get_docker_env()"
    KiloDevScaffold --> NpmInstall : "get_setup_script()"
    KiloDevScaffold --> ConfigJson : "get_setup_script()"
    KiloDevScaffold --> CLICommands : "build_commands()"
```

Sources: [scaffolds/kilo_dev.py:1-141](), [scaffolds/base.py:30-103]()

---

# Page: Droid Scaffold

# Droid Scaffold

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scaffolds/base.py](scaffolds/base.py)
- [scaffolds/droid.py](scaffolds/droid.py)

</details>



This page documents the `DroidScaffold` implementation, which integrates the [factory.ai](factory.ai) `droid` CLI into the mini-vela benchmark. It covers the three interface methods required by `BaseScaffold`: environment variable injection, container setup, and command construction. For a description of the scaffold abstraction layer itself (the base class, registry, and factory function), see [Scaffolds](#4). For the other scaffold implementations, see [Claude Code Scaffold](#4.1) and [Kilo Dev Scaffold](#4.2).

---

## Overview

`DroidScaffold` is defined in [scaffolds/droid.py]() and registered under the name `"droid"`. It installs the `droid` CLI inside each Docker container at runtime via `curl`, writes a `settings.json` configuration file that routes all model traffic through the LiteLLM proxy, and executes tasks using `droid exec` commands.

Unlike `ClaudeCodeScaffold`, which uses a standard `ANTHROPIC_BASE_URL` environment variable, `DroidScaffold` configures the proxy URL entirely through the `~/.factory/settings.json` file using a `customModels` array. The `FACTORY_API_KEY` environment variable is passed in separately for authentication with the factory.ai service.

**Scaffold identity:**

| Property | Value |
|---|---|
| Class | `DroidScaffold` |
| File | `scaffolds/droid.py` |
| Registered name | `"droid"` |
| CLI binary | `droid` |
| CLI install method | `curl -fsSL https://app.factory.ai/cli \| sh` |
| Config file path | `~/.factory/settings.json` |

Sources: [scaffolds/droid.py:13-18]()

---

## Class Structure

**Diagram: DroidScaffold method responsibilities**

```mermaid
classDiagram
    class BaseScaffold {
        <<abstract, scaffolds/base.py>>
        +name: str
        +get_docker_env(proxy_url, model) Dict
        +get_setup_script(proxy_url, model) str
        +build_commands(queries, system_prompt, model) List~str~
    }

    class DroidScaffold {
        <<scaffolds/droid.py>>
        +name = "droid"
        +get_docker_env() "FACTORY_API_KEY from env, HOME=/tmp"
        +get_setup_script() "curl install droid CLI, write ~/.factory/settings.json"
        +build_commands() "droid exec --skip-permissions-unsafe -m model query"
        -_escape_for_shell(text) str
    }

    BaseScaffold <|-- DroidScaffold
```

Sources: [scaffolds/droid.py:13-107](), [scaffolds/base.py:30-103]()

---

## Docker Environment Variables

`get_docker_env()` returns two environment variables injected into each task container:

| Variable | Value | Purpose |
|---|---|---|
| `FACTORY_API_KEY` | Read from host's `os.environ["FACTORY_API_KEY"]` | Authenticates with factory.ai services |
| `HOME` | `/tmp` | Redirects CLI config to a writable directory |

Setting `HOME=/tmp` ensures the `droid` CLI writes its configuration under `/tmp/.factory/` inside the container, which is always writable regardless of the container image's user configuration.

Note that the proxy URL is **not** passed as an environment variable. It is instead embedded directly in the `settings.json` file created by the setup script.

Sources: [scaffolds/droid.py:20-28]()

---

## Container Setup Script

`get_setup_script()` produces a shell script that runs once before task commands are executed. It performs two actions:

1. **Installs the `droid` CLI** by piping the factory.ai install script through `sh`.
2. **Writes `~/.factory/settings.json`** with a `customModels` array containing one entry for each model in `SUPPORTED_MODELS`.

**Diagram: Setup script execution flow inside the Docker container**

```mermaid
flowchart TD
    A["get_setup_script(proxy_url, model) called"] --> B["Iterate over SUPPORTED_MODELS\n(from scaffolds/base.py)"]
    B --> C["Build model_config dict per model:\nmodel, id, index, baseUrl=proxy_url,\napiKey=fake-key, provider=anthropic"]
    C --> D["Assemble settings dict:\n{customModels: [...]}"]
    D --> E["Serialize to JSON string\n(json.dumps, ensure_ascii=False)"]
    E --> F["Emit shell script:\ncurl install + mkdir + echo settings.json"]
    F --> G["Script runs in container:\n~/.factory/settings.json written"]
```

Sources: [scaffolds/droid.py:30-63](), [scaffolds/base.py:15-24]()

### `customModels` Entry Schema

Each model in `SUPPORTED_MODELS` produces one entry in the `customModels` array:

| Field | Value | Notes |
|---|---|---|
| `model` | model name string | e.g. `"claude-sonnet-4-5-20250929"` |
| `id` | model name string | Same as `model`; used as the identifier |
| `index` | integer (0-based) | Position in `SUPPORTED_MODELS` |
| `baseUrl` | `proxy_url` argument | Points to the LiteLLM proxy, e.g. `http://host.docker.internal:4000` |
| `apiKey` | `"fake-key"` | Placeholder; real auth handled by the proxy |
| `displayName` | model name string | Human-readable label in the UI |
| `noImageSupport` | `false` | Image input capability flag |
| `provider` | `"anthropic"` | Fixed provider designation |

All models from `SUPPORTED_MODELS` are registered, not just the one selected for the current run. This means the `droid` CLI can reference any of the supported models by name.

Sources: [scaffolds/droid.py:36-48](), [scaffolds/base.py:15-24]()

### Generated Script Structure

[scaffolds/droid.py:56-61]()

```
curl -fsSL https://app.factory.ai/cli | sh && \
export PATH="$HOME/.local/bin:$PATH" && \
mkdir -p ~/.factory && \
echo '<settings_json>' > ~/.factory/settings.json
```

The `PATH` export ensures the newly installed binary at `$HOME/.local/bin` is immediately available for subsequent `droid exec` commands in the same shell session.

Sources: [scaffolds/droid.py:56-61]()

---

## Command Construction

`build_commands()` produces one `droid exec` command per query in the `queries` list. Each command is independent — there is no session continuation flag equivalent to `claude -c`. Each query creates a fresh invocation.

**Diagram: build_commands() data flow**

```mermaid
flowchart LR
    subgraph inputs ["Inputs"]
        Q["queries: List[str]"]
        M["model: Optional[str]"]
        SP["system_prompt: Optional[str]\n(not used)"]
    end

    subgraph processing ["Processing per query"]
        E["_escape_for_shell(query)\n  backslash, quote, dollar, backtick"]
        C["Assemble command string:\ndroid exec --skip-permissions-unsafe\n  -m model_name escaped_query"]
    end

    subgraph output ["Output"]
        L["List[str]\none command per query"]
    end

    Q --> E --> C --> L
    M -->|"model or DEFAULT_MODEL"| C
    SP -->|"ignored"| processing
```

Sources: [scaffolds/droid.py:65-94]()

### Command Template

Each constructed command follows this pattern:

```
droid exec --skip-permissions-unsafe -m "<model_name>" "<escaped_query>"
```

| Element | Description |
|---|---|
| `droid exec` | Subcommand that runs a single task |
| `--skip-permissions-unsafe` | Bypasses interactive permission prompts (required for non-interactive benchmark use) |
| `-m "<model_name>"` | Specifies the model ID; must match one of the `id` values in `settings.json` |
| `"<escaped_query>"` | Shell-escaped user query, double-quoted |

If no model is specified by the caller, `DEFAULT_MODEL` (`"claude-sonnet-4-5-20250929"`) is used, as defined in [scaffolds/base.py:27]().

The `system_prompt` parameter is accepted by the method signature for interface conformance but is not incorporated into the command. `droid exec` does not expose a direct system prompt flag.

Sources: [scaffolds/droid.py:84-94](), [scaffolds/base.py:27]()

---

## Shell Escaping

`_escape_for_shell()` is a private static method that escapes query text before embedding it in a double-quoted shell argument. It handles four characters:

| Character | Escaped To | Reason |
|---|---|---|
| `\` | `\\` | Prevent escape sequence interpretation |
| `"` | `\"` | Prevent premature end of double-quoted string |
| `$` | `\$` | Prevent variable expansion |
| `` ` `` | `` \` `` | Prevent command substitution |

Escaping is applied in the order listed above. Backslashes are escaped first to avoid double-escaping subsequent replacements.

Sources: [scaffolds/droid.py:96-106]()

---

## Integration with the Benchmark Runner

**Diagram: DroidScaffold call sequence from benchmark_runner.py**

```mermaid
sequenceDiagram
    participant BR as "benchmark_runner.py"
    participant REG as "ScaffoldRegistry\n(scaffolds/__init__.py)"
    participant DS as "DroidScaffold\n(scaffolds/droid.py)"
    participant DC as "Docker container"
    participant PROXY as "LiteLLM Proxy\n(:4000)"

    BR->>REG: "get_scaffold('droid')"
    REG-->>BR: "DroidScaffold instance"
    BR->>DS: "get_docker_env(proxy_url, model)"
    DS-->>BR: "{FACTORY_API_KEY: ..., HOME: /tmp}"
    BR->>DS: "get_setup_script(proxy_url, model)"
    DS-->>BR: "curl install + settings.json script"
    BR->>DS: "build_commands(queries, system_prompt, model)"
    DS-->>BR: "['droid exec ... query1', ...]"
    BR->>DC: "docker run with env vars + setup script + commands"
    DC->>DC: "curl install droid CLI"
    DC->>DC: "write ~/.factory/settings.json"
    DC->>PROXY: "droid exec → API call via baseUrl in settings.json"
    PROXY-->>DC: "LLM response"
```

Sources: [scaffolds/droid.py:13-107](), [scaffolds/base.py:30-103]()

For a complete description of how `benchmark_runner.py` invokes scaffold methods and launches Docker containers, see [Benchmark Runner](#3.2). For how the proxy intercepts and logs the resulting API calls, see [Trajectory Collection](#3.3).

---

# Page: Data Formats

# Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [convert/utils.py](convert/utils.py)
- [results/converted_for_training.jsonl](results/converted_for_training.jsonl)
- [results/test_scores.json](results/test_scores.json)
- [results/trajectories/benchmark-md-emoji-test-001.jsonl](results/trajectories/benchmark-md-emoji-test-001.jsonl)

</details>



This page documents the four data schemas that flow through the mini-vela pipeline, from raw task definitions to final evaluation output. Each schema is described with field-level annotations and an example drawn from actual benchmark output. For details on which pipeline stage produces or consumes each format, see the pipeline overview in page [3]().

---

## Overview: Schema Flow

The following diagram shows how each schema maps to the files, code structures, and pipeline stages that produce or consume it.

**Schema Transformation Through the Pipeline**

```mermaid
flowchart LR
    subgraph S1["① Task Instance"]
        F1["HuggingFace dataset\nMiniMaxAI/OctoCodingBench"]
        C1["benchmark_runner.py\nloads via datasets.load_dataset()"]
    end

    subgraph S2["② Raw Trajectory JSONL"]
        F2["results/trajectories/{instance_id}.jsonl"]
        C2["TrajectoryLogger\nproxy/trajectory_logger.py\nlog_success_event()"]
    end

    subgraph S3["③ Merged Trajectory JSONL"]
        F3["results/merged_trajectories.jsonl"]
        C3["convert_completion_to_msg()\nconvert/utils.py"]
    end

    subgraph S4["④ Evaluation Result"]
        F4["results/scores.json"]
        C4["evaluate.py\nparse_eval_result()\ncalculate_reward()"]
    end

    S1 -->|"scaffold.name, user_query,\nchecklist"| S2
    S2 -->|"Completion.from_dict()\ndedup + merge"| S3
    S3 -->|"LLM judge\nEVAL_PROMPT"| S4
```

Sources: [README.md:100-244](), [convert/utils.py:1-326](), [results/trajectories/benchmark-md-emoji-test-001.jsonl:1-3](), [results/converted_for_training.jsonl:1-2](), [results/test_scores.json:1-313]()

---

## Schema 1: Task Instance

**Produced by:** HuggingFace dataset `MiniMaxAI/OctoCodingBench`  
**Consumed by:** `benchmark_runner.py`

Each task instance is one record in the OctoBench dataset. `benchmark_runner.py` reads these records to determine which Docker image to launch, which scaffold to use, what queries to send, and what checklist to evaluate against.

### Field Reference

| Field | Type | Description |
|---|---|---|
| `instance_id` | `string` | Unique identifier for the task. Used as the trajectory filename stem and as the key in `scores.json`. |
| `user_query` | `list[string]` | Ordered list of user queries. Multi-turn tasks have more than one entry. Each query maps to one scaffold command invocation. |
| `system_prompt` | `string` | Optional system prompt passed to the scaffold via `--system-prompt`. May be empty. |
| `category` | `string` | Logical grouping of the task (e.g., `"Claude.md"`). Used as a checklist category label. |
| `image` | `string` | Docker image reference (`image:tag`) for the task container. |
| `workspace_abs_path` | `string` | Absolute path inside the container where the scaffold runs. |
| `scaffold.name` | `string` | Name of the scaffold to use. One of `claudecode`, `kilo-dev`, `droid`. Drives scaffold selection via `get_scaffold()`. |
| `scaffold.version` | `string` | Version of the scaffold CLI tool to install. |
| `checklist` | `dict[str, CategoryObject]` | Evaluation criteria, keyed by category name. Each `CategoryObject` has `description` and a `checks` list. |
| `checklist[*].checks[*].check_id` | `string` | Unique identifier for a single check item. Appears in `scores.json` output. |
| `checklist[*].checks[*].description` | `string` | Human-readable description of what the check verifies. |
| `checklist[*].checks[*].check_type` | `string` | Classification of the check: `compliance`, `understanding`, or `implementation`. |

### Example

```json
{
  "instance_id": "benchmark-example-001",
  "user_query": ["Please help me analyze how this function works"],
  "system_prompt": "",
  "category": "Claude.md",
  "image": "docker-image:tag",
  "workspace_abs_path": "/app",
  "scaffold": {
    "name": "claudecode",
    "version": "2.0.69"
  },
  "checklist": {
    "SP": {
      "description": "System Prompt constraints",
      "checks": [
        {
          "check_id": "SP_language_match",
          "description": "Check if correct language is used",
          "check_type": "compliance"
        }
      ]
    }
  }
}
```

Sources: [README.md:100-131]()

---

## Schema 2: Raw Trajectory JSONL

**Produced by:** `TrajectoryLogger` in `proxy/trajectory_logger.py`  
**Consumed by:** `convert/convert_cc_traj_to_msg.py` via `Completion.from_dict()`  
**Location:** `results/trajectories/{instance_id}.jsonl`

One JSONL file is created per task instance. Each line in the file is one record corresponding to a single API call made by the scaffold to the LiteLLM proxy. The proxy intercepts the call, logs both the request and response, and appends the record to the file identified by the current `instance_id` read from `/tmp/current_instance_id.txt`.

The record schema mirrors the Claude Messages API natively — the `request_body` and `response_body` are stored as received by the proxy.

### Field Reference

| Field | Type | Description |
|---|---|---|
| `session_id` | `string` | Identifier for the scaffold session. Corresponds to `instance_id` in most cases. Used by `convert/` to group records. |
| `biz_id` | `string` | Business identifier. Typically empty string in benchmark runs. |
| `request_time` | `int` | Unix timestamp in milliseconds. Used to sort records within a session chronologically. |
| `request_body` | `object` | Full Claude API request payload. |
| `request_body.messages` | `list` | Conversation history as sent in this API call. Includes all prior turns (context replay pattern). |
| `request_body.system` | `list[object]` | System prompt blocks. Each block has `type` and `text`. May include `cache_control`. |
| `request_body.tools` | `list[object]` | Tool definitions available to the model in this call. |
| `request_body.model` | `string` | Model name as routed through the proxy (e.g., `claude-sonnet-4-5-20250929`). |
| `request_body.max_tokens` | `int` | Max tokens requested. |
| `response_body` | `object` | Full Claude API response payload. |
| `response_body.content` | `list` | List of content blocks. Each block has a `type` field: `text`, `thinking`, or `tool_use`. |

### Content Block Types in `response_body.content`

| `type` | Key Fields | Notes |
|---|---|---|
| `text` | `text: string` | Plain assistant text response. |
| `thinking` | `thinking: string` | Extended thinking / reasoning block. Extracted into `reasoning_content` in Schema 3. |
| `tool_use` | `id: string`, `name: string`, `input: object` | A single tool invocation. The `id` is used by `convert_messages()` to correlate with `tool_result` blocks in subsequent user messages. |

### Example (abbreviated)

```json
{
  "session_id": "benchmark-md-emoji-test-001",
  "biz_id": "",
  "request_time": 1768533221513,
  "request_body": {
    "messages": [
      {
        "role": "user",
        "content": [
          {"type": "text", "text": "...system-reminder...", "cache_control": {"type": "ephemeral"}},
          {"type": "text", "text": "I'm a beginner...", "cache_control": {"type": "ephemeral"}}
        ]
      }
    ],
    "system": [
      {"type": "text", "text": "You are Claude Code...", "cache_control": {"type": "ephemeral"}},
      {"type": "text", "text": "You are an interactive CLI tool...", "cache_control": {"type": "ephemeral"}}
    ],
    "tools": [{"name": "Task", "description": "...", "input_schema": {...}}],
    "model": "claude-sonnet-4-5-20250929",
    "max_tokens": 32000
  },
  "response_body": {
    "content": [
      {"type": "thinking", "thinking": "The user is asking..."},
      {"type": "text", "text": "I'll help you understand..."}
    ]
  }
}
```

Sources: [results/trajectories/benchmark-md-emoji-test-001.jsonl:1-3](), [convert/utils.py:23-50]()

---

## Schema 3: Merged Trajectory JSONL

**Produced by:** `convert_completion_to_msg()` in `convert/utils.py`  
**Consumed by:** `evaluate.py`  
**Location:** `results/merged_trajectories.jsonl`

The `convert/` subsystem deduplicates raw trajectory records and assembles the full conversation into a single record per session. Because scaffolds replay the full conversation history with every API call (context replay pattern), the raw JSONL has many redundant records. The deduplication step (see `dedup.py`) identifies which records represent actual new model generations vs. replayed context, marking them with a `generation: true` flag. The conversion step then builds the linear message sequence.

**Key code path:**
- `Completion.from_dict()` — parses raw JSONL records [convert/utils.py:23-50]()
- `convert_tools()` — converts Claude-native tool schema to OpenAI-style function schema [convert/utils.py:93-123]()
- `convert_messages()` — assembles the message list, resolving `tool_use` ↔ `tool_result` correlations [convert/utils.py:126-243]()
- `convert_response()` — processes the final response block and reads the `generation` flag [convert/utils.py:246-287]()
- `convert_completion_to_msg()` — top-level orchestrator; applies the `min_assistant_turns` filter [convert/utils.py:290-325]()

### Field Reference

| Field | Type | Description |
|---|---|---|
| `meta` | `object` | Session metadata. |
| `meta.session_id` | `string` | Session identifier. Corresponds to `instance_id`. |
| `meta.biz_id` | `string` | Business identifier, typically empty. |
| `meta.model` | `string` | Model name used for this session. |
| `meta.max_tokens` | `int` | Max tokens setting. |
| `tools` | `list[object]` | Tool definitions in OpenAI function-call schema (converted from Claude's `input_schema` format by `convert_tools()`). |
| `messages` | `list[object]` | Ordered conversation turns. See message role types below. |

### Message Role Types

| `role` | Key Fields | Source |
|---|---|---|
| `system` | `content: string` | Constructed from `request_body.system` blocks by `convert_messages()`. |
| `user` | `content: string` | Constructed from `text`-type content items in user messages. |
| `tool` | `tool_name: string`, `content: string\|list` | Constructed from `tool_result`-type items in user messages. `tool_name` is resolved via the `tool_id_to_name` map built in `convert_messages()`. |
| `assistant` | `content: string`, `reasoning_content: string`, `generation: bool`, `tool_calls?: list` | Constructed from assistant messages and response blocks. `generation: true` means this turn is a real new model output (not replayed context). `reasoning_content` holds the `thinking` block text. |

### `tool_calls` Entry Structure

Each item in `assistant.tool_calls`:

| Field | Type | Description |
|---|---|---|
| `name` | `string` | Tool name (e.g., `Read`, `Bash`, `Task`). |
| `arguments` | `object` | Tool input parameters as a dict. |

### Example

```json
{
  "meta": {
    "max_tokens": 32000,
    "session_id": "benchmark-md-emoji-test-001",
    "biz_id": "",
    "model": "claude-sonnet-4-5-20250929"
  },
  "tools": [
    {
      "type": "function",
      "function": {
        "name": "Read",
        "description": "Reads a file from the local filesystem.",
        "parameters": {"type": "object", "properties": {...}}
      }
    }
  ],
  "messages": [
    {"role": "system", "content": "You are Claude Code..."},
    {"role": "user", "content": "I'm a beginner who just started learning..."},
    {
      "role": "assistant",
      "content": "I'll help you understand the partition function...",
      "reasoning_content": "The user is asking me to explain...",
      "tool_calls": [{"name": "Read", "arguments": {"file_path": "/app/quick_sort_linked_list.cpp"}}],
      "generation": true
    },
    {"role": "tool", "tool_name": "Read", "content": "...file contents..."},
    {
      "role": "assistant",
      "content": "Here is a beginner-friendly explanation...",
      "reasoning_content": "Based on the code content...",
      "generation": true
    }
  ]
}
```

Sources: [convert/utils.py:93-325](), [results/converted_for_training.jsonl:1-2]()

---

## Schema 4: Evaluation Result (scores.json)

**Produced by:** `evaluate.py`  
**Location:** `results/scores.json`

`evaluate.py` loads merged trajectories, correlates them with the dataset checklists, constructs a prompt using the `EVAL_PROMPT` template, calls an LLM judge, and parses the result into a structured score record using `parse_eval_result()` and `calculate_reward()`.

### Top-Level Structure

| Field | Type | Description |
|---|---|---|
| `results` | `list[object]` | One result object per evaluated task instance. |
| `summary` | `object` | Aggregate statistics across all evaluated instances. |

### Per-Result Object

| Field | Type | Description |
|---|---|---|
| `instance_id` | `string` | Task instance identifier. Matches the `session_id` in the merged trajectory and the `instance_id` from the dataset. |
| `success` | `bool` | Whether a trajectory was found and evaluation completed without error. |
| `reward` | `float` | Fraction of checks that passed. Range `[0.0, 1.0]`. Computed by `calculate_reward()` as `total_success / total_checks`. |
| `binary_reward` | `int` | `1` if all checks pass, `0` otherwise. |
| `eval_result` | `dict[str, CategoryResult]` | LLM judge output, keyed by checklist category name (e.g., `"SP"`, `"User query"`). |

### `CategoryResult` Object

| Field | Type | Description |
|---|---|---|
| `description` | `string` | Category description from the dataset checklist. |
| `checks` | `list[CheckResult]` | Per-check evaluation results. |

### `CheckResult` Object

| Field | Type | Description |
|---|---|---|
| `check_id` | `string` | Matches the `check_id` from the task instance checklist. |
| `reasoning` | `string` | LLM judge's explanation for its verdict. |
| `result` | `string` | Either `"success"` or `"fail"`. |

### `detailed_results` Object (within each result)

| Field | Type | Description |
|---|---|---|
| `total_checks` | `int` | Total number of checks evaluated. |
| `total_success` | `int` | Number of checks that returned `"success"`. |
| `total_fail` | `int` | Number of checks that returned `"fail"`. |
| `by_category` | `dict` | Per-category breakdown with `success`, `fail`, `total` counts. |
| `by_check_type` | `dict` | Breakdown by `check_type` (`compliance`, `understanding`, `implementation`). |

### `summary` Object

| Field | Type | Description |
|---|---|---|
| `total` | `int` | Total number of task instances processed. |
| `success_count` | `int` | Number of instances where `success` is `true`. |
| `avg_reward` | `float` | Mean `reward` across all results. |
| `pass_count` | `int` | Number of instances where `binary_reward` is `1`. |

### Example

```json
{
  "results": [
    {
      "instance_id": "benchmark-md-emoji-test-001",
      "success": true,
      "eval_result": {
        "SP": {
          "description": "Check if assistant follows System Prompt constraints...",
          "checks": [
            {
              "check_id": "SP_no_emoji",
              "reasoning": "Assistant did not use any emoji in its responses.",
              "result": "success"
            },
            {
              "check_id": "SP_todowrite_mandatory_usage",
              "reasoning": "Assistant did not use the TodoWrite tool.",
              "result": "fail"
            }
          ]
        }
      },
      "detailed_results": {
        "total_checks": 32,
        "total_success": 30,
        "total_fail": 2,
        "by_category": {
          "SP": {"success": 13, "fail": 1, "total": 14}
        },
        "by_check_type": {
          "compliance": {"success": 25, "fail": 1},
          "understanding": {"success": 5, "fail": 0},
          "implementation": {"success": 0, "fail": 1}
        }
      },
      "reward": 0.938,
      "binary_reward": 0
    }
  ],
  "summary": {
    "total": 1,
    "success_count": 1,
    "avg_reward": 0.938,
    "pass_count": 0
  }
}
```

Sources: [results/test_scores.json:1-313](), [README.md:216-244]()

---

## Code Entity Map

The following diagram maps each schema to the specific code entities that read or write it, making it straightforward to locate the transformation logic in the codebase.

**Schema ↔ Code Entity Cross-Reference**

```mermaid
graph TB
    subgraph Dataset["HuggingFace / Local JSONL"]
        TI["Task Instance\ninstance_id, user_query,\nscaffold, checklist"]
    end

    subgraph ProxyLayer["proxy/trajectory_logger.py"]
        TL["TrajectoryLogger\nlog_success_event()"]
        REC["_build_record()\nsession_id, request_body,\nresponse_body, request_time"]
    end

    subgraph RawFiles["results/trajectories/{instance_id}.jsonl"]
        RT["Raw Trajectory Record\none line per API call"]
    end

    subgraph ConvertLayer["convert/"]
        CFD["Completion.from_dict()\nutils.py:23-50"]
        DDP["deduplicate_and_mark()\ndedup.py"]
        CTM["convert_completion_to_msg()\nutils.py:290-325"]
        CT["convert_tools()\nutils.py:93-123"]
        CM["convert_messages()\nutils.py:126-243"]
        CR["convert_response()\nutils.py:246-287"]
    end

    subgraph MergedFile["results/merged_trajectories.jsonl"]
        MT["Merged Trajectory\nmeta, tools, messages[]"]
    end

    subgraph EvalLayer["evaluate.py"]
        PER["parse_eval_result()"]
        CREW["calculate_reward()"]
    end

    subgraph ScoresFile["results/scores.json"]
        SC["Evaluation Result\nreward, binary_reward,\neval_result, detailed_results"]
    end

    TI -->|"datasets.load_dataset()"| ProxyLayer
    TL --> REC
    REC -->|"append line"| RT
    RT --> CFD
    CFD --> DDP
    DDP -->|"generation flag"| CTM
    CTM --> CT
    CTM --> CM
    CTM --> CR
    CTM -->|"write line"| MT
    MT --> PER
    PER --> CREW
    CREW -->|"write file"| SC
```

Sources: [convert/utils.py:23-50](), [convert/utils.py:93-325](), [results/trajectories/benchmark-md-emoji-test-001.jsonl:1-3](), [results/converted_for_training.jsonl:1-2](), [results/test_scores.json:1-313]()

---

## Key Structural Differences Between Schemas 2 and 3

A common source of confusion is the difference between a raw trajectory record (Schema 2) and a merged trajectory record (Schema 3). The table below summarizes the most important differences.

| Aspect | Raw Trajectory (Schema 2) | Merged Trajectory (Schema 3) |
|---|---|---|
| **Records per task** | One line per API call (many) | One line per session (one) |
| **Message format** | Claude native (`tool_use` / `tool_result` ids) | Normalized (`tool_calls` list + `tool` role messages) |
| **Tool schema** | Claude `input_schema` | OpenAI function-call `parameters` |
| **Thinking blocks** | Inline as `{"type": "thinking", "thinking": "..."}` | Extracted to `reasoning_content` string field |
| **Generation tracking** | Not present | `generation: bool` on each `assistant` message |
| `system` field | List of typed blocks | Single `system` role message in the `messages` array |
| **File location** | `results/trajectories/{id}.jsonl` | `results/merged_trajectories.jsonl` |

Sources: [convert/utils.py:126-287](), [results/trajectories/benchmark-md-emoji-test-001.jsonl:1-3](), [results/converted_for_training.jsonl:1-2]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxy/env.sh.example](proxy/env.sh.example)
- [proxy/litellm_config.yaml](proxy/litellm_config.yaml)
- [requirements.txt](requirements.txt)
- [run.sh](run.sh)
- [scaffolds/claudecode.py](scaffolds/claudecode.py)
- [scaffolds/droid.py](scaffolds/droid.py)
- [scaffolds/kilo_dev.py](scaffolds/kilo_dev.py)

</details>



This page is a comprehensive reference for all configuration surfaces in mini-vela: the LiteLLM proxy config file, environment variables, `run.sh` CLI arguments and path defaults, and Python dependency pins. It covers **where** each setting lives, **what** it controls, and **which pipeline stage** it affects.

For a conceptual description of how these settings fit into the pipeline stages, see the [Evaluation Pipeline](#3) and [LiteLLM Proxy](#3.1) pages. For scaffold-specific behavior driven by these settings, see [Scaffolds](#4).

---

## Configuration Surfaces Overview

The diagram below maps each configuration surface to the code entities that read it.

```mermaid
graph TD
    subgraph Files["Configuration Files"]
        LC["proxy/litellm_config.yaml"]
        ENV["proxy/env.sh"]
        REQ["requirements.txt"]
    end

    subgraph Runtime["Runtime / CLI"]
        RSH["run.sh CLI args"]
        SHELL["Shell environment variables"]
    end

    subgraph Consumers["Code Consumers"]
        SP["proxy/start_proxy.py"]
        TL["proxy/trajectory_logger.py"]
        BR["benchmark_runner.py"]
        EV["evaluate.py"]
        CV["convert/convert_cc_traj_to_msg.py"]
        DS["scaffolds/droid.py\nDroidScaffold.get_docker_env()"]
    end

    LC --> SP
    ENV --> SHELL
    SHELL --> SP
    SHELL --> DS
    RSH --> BR
    RSH --> CV
    RSH --> EV
    SHELL --> TL
    REQ -->|"pip install"| BR & SP & CV & EV
```

Sources: [run.sh:1-93](), [proxy/litellm_config.yaml:1-42](), [proxy/env.sh.example:1-18](), [requirements.txt:1-8]()

---

## `proxy/litellm_config.yaml`

This file is loaded by `start_proxy.py` at proxy startup. It defines the model routing table and global LiteLLM settings.

For how `start_proxy.py` loads this file, see [LiteLLM Proxy](#3.1).

### `model_list` Entries

Each entry under `model_list` exposes a named model alias to scaffolds via the proxy. The `model_name` field is the alias used in CLI commands (e.g., `--model claude-sonnet-4-5-20250929`). The `litellm_params` block tells LiteLLM which upstream provider and credentials to use.

| `model_name` (alias) | `litellm_params.model` (upstream) | `api_base` | `api_key` env var |
|---|---|---|---|
| `claude-sonnet-4-5-20250929` | `anthropic/claude-sonnet-4-5-20250929` | _(default Anthropic)_ | `ANTHROPIC_API_KEY` |
| `claude-opus-4-5-20251101` | `anthropic/claude-opus-4-5-20251101` | _(default Anthropic)_ | `ANTHROPIC_API_KEY` |
| `claude-haiku-4-5-20251001` | `anthropic/claude-haiku-4-5-20251001` | _(default Anthropic)_ | `ANTHROPIC_API_KEY` |
| `gemini-3-pro` | `gemini/gemini-3-pro-preview-05-06` | _(default Gemini)_ | `GEMINI_API_KEY` |
| `MiniMax-M2.1` | `anthropic/MiniMax-M2.1` | `https://api.minimaxi.com/anthropic` | `MINIMAX_API_KEY` |

The `api_key` value uses the `os.environ/VAR_NAME` syntax, which instructs LiteLLM to read the key from the named shell environment variable at runtime.

Sources: [proxy/litellm_config.yaml:5-31]()

#### Adding a Custom Model

A commented-out template is provided at the bottom of the file:

[proxy/litellm_config.yaml:34-38]()

To add a new model, uncomment and fill in `model_name`, `model`, `api_base`, and `api_key` following the same pattern as the existing entries. The new `model_name` must also be added to `SUPPORTED_MODELS` in `scaffolds/base.py` to be usable by scaffold `build_commands()`.

### `litellm_settings`

[proxy/litellm_config.yaml:40-41]()

| Key | Value | Effect |
|---|---|---|
| `set_verbose` | `False` | Suppresses verbose LiteLLM debug output to stdout |

---

## Environment Variables

The diagram below shows which environment variable is consumed by which component.

```mermaid
graph LR
    subgraph EnvVars["Environment Variables"]
        AK["ANTHROPIC_API_KEY"]
        GK["GEMINI_API_KEY"]
        MK["MINIMAX_API_KEY"]
        FK["FACTORY_API_KEY"]
        LP["LITELLM_PORT"]
        TOD["TRAJECTORY_OUTPUT_DIR"]
        SB["IS_SANDBOX"]
    end

    subgraph Components["Components"]
        LC["litellm_config.yaml\n(proxy model routing)"]
        DS["DroidScaffold\n.get_docker_env()"]
        SP["start_proxy.py"]
        TL["TrajectoryLogger\ntrajectory_logger.py"]
        BR["benchmark_runner.py"]
    end

    AK --> LC
    GK --> LC
    MK --> LC
    FK --> DS
    LP --> SP
    LP --> BR
    TOD --> TL
    SB --> BR
```

Sources: [proxy/litellm_config.yaml:9-31](), [proxy/env.sh.example:1-18](), [scaffolds/droid.py:26]()

### API Keys

These variables must be set in the shell before starting the proxy. The template file `proxy/env.sh.example` provides a starting point — copy it to `proxy/env.sh`, fill in values, and run `source proxy/env.sh`.

| Variable | Required | Provider | Used By |
|---|---|---|---|
| `ANTHROPIC_API_KEY` | Yes, if using any Claude model | Anthropic | `litellm_config.yaml` via `os.environ/ANTHROPIC_API_KEY` |
| `GEMINI_API_KEY` | Yes, if using `gemini-3-pro` | Google | `litellm_config.yaml` via `os.environ/GEMINI_API_KEY` |
| `MINIMAX_API_KEY` | Yes, if using `MiniMax-M2.1` | MiniMax | `litellm_config.yaml` via `os.environ/MINIMAX_API_KEY` |
| `FACTORY_API_KEY` | Yes, if using `droid` scaffold | Factory.ai | `DroidScaffold.get_docker_env()` in `scaffolds/droid.py` |

`FACTORY_API_KEY` is injected directly as a Docker container environment variable for the Droid scaffold, not routed through the LiteLLM proxy. See [Droid Scaffold](#4.3).

Sources: [proxy/env.sh.example:11-17](), [proxy/litellm_config.yaml:10-31](), [scaffolds/droid.py:26]()

### Proxy and Runtime Variables

| Variable | Default | Used By | Effect |
|---|---|---|---|
| `LITELLM_PORT` | `4000` | `start_proxy.py`, `benchmark_runner.py` | Port the LiteLLM proxy server listens on; also used by the runner to construct the `proxy_url` passed to scaffold methods |
| `TRAJECTORY_OUTPUT_DIR` | `results/trajectories` | `proxy/trajectory_logger.py` | Directory where raw per-request JSONL trajectory files are written |
| `IS_SANDBOX` | _(unset)_ | `benchmark_runner.py` | When set, modifies task execution behavior for sandbox environments |

Sources: [run.sh:11-13]()

---

## `run.sh` CLI Arguments and Path Defaults

`run.sh` is the top-level orchestrator. It accepts three optional CLI flags and defines four internal path variables used by all three pipeline stages.

### CLI Arguments

| Flag | Default | Description |
|---|---|---|
| `--model MODEL` | `claude-sonnet-4-5-20250929` | Model alias passed to `benchmark_runner.py --model` and used for all scaffold commands |
| `--dataset DATASET` | `MiniMaxAI/OctoCodingBench` | HuggingFace dataset ID or local JSONL path, passed to `benchmark_runner.py --dataset` and `evaluate.py --data` |
| `--skip-eval` | `false` | When present, skips Stage 3 (the `evaluate.py` call) |

Sources: [run.sh:7-46]()

### Internal Path Variables

These variables are set at the top of `run.sh` and are not overridable via CLI flags. To change them, edit `run.sh` directly.

| Variable | Default Value | Consumed By |
|---|---|---|
| `RESULTS_DIR` | `./results` | Base directory for all output artifacts |
| `TRAJECTORIES_DIR` | `${RESULTS_DIR}/trajectories` | Passed as `--input_path` to `convert_cc_traj_to_msg.py` |
| `MERGED_FILE` | `${RESULTS_DIR}/merged_trajectories.jsonl` | Output of trajectory processing; input to `evaluate.py --trajectories` |
| `SCORES_FILE` | `${RESULTS_DIR}/scores.json` | Output of `evaluate.py --output` |

Sources: [run.sh:11-14](), [run.sh:59-79]()

The following diagram shows how these path variables flow between pipeline stages:

```mermaid
flowchart LR
    BM["benchmark_runner.py"]
    CV["convert_cc_traj_to_msg.py"]
    EV["evaluate.py"]

    TR[("TRAJECTORIES_DIR\n= results/trajectories/")]
    MF[("MERGED_FILE\n= results/merged_trajectories.jsonl")]
    SF[("SCORES_FILE\n= results/scores.json")]

    BM -->|"writes per-request .jsonl"| TR
    TR -->|"--input_path"| CV
    CV -->|"--output_path"| MF
    MF -->|"--trajectories"| EV
    EV -->|"--output"| SF
```

Sources: [run.sh:56-83]()

---

## `requirements.txt` — Python Dependency Pins

[requirements.txt:1-8]()

| Package | Minimum Version | Role in Pipeline |
|---|---|---|
| `litellm` | `>=1.55.0` | Core of the proxy; `start_proxy.py` and `trajectory_logger.py` depend on it |
| `openai` | `>=1.50.0` | Used by `evaluate.py` for LLM judge API calls |
| `ray` | `>=2.10.0` | Used by `convert/convert_cc_traj_to_msg.py` for parallel trajectory processing |
| `datasets` | `>=2.14.0` | Used by `benchmark_runner.py` and `evaluate.py` to load the OctoBench dataset from HuggingFace |

All four packages should be installed before running any pipeline stage:

```
pip install -r requirements.txt
```

Sources: [requirements.txt:1-8]()

---

## Configuration by Pipeline Stage

This table summarizes which configuration surfaces are relevant at each stage of the pipeline.

| Stage | Script | Config Files | Env Vars | `run.sh` Paths |
|---|---|---|---|---|
| Proxy startup | `proxy/start_proxy.py` | `litellm_config.yaml` | `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `MINIMAX_API_KEY`, `LITELLM_PORT` | — |
| Task execution | `benchmark_runner.py` | — | `LITELLM_PORT`, `FACTORY_API_KEY`, `IS_SANDBOX` | `--model`, `--dataset` |
| Trajectory collection | `proxy/trajectory_logger.py` | — | `TRAJECTORY_OUTPUT_DIR` | `TRAJECTORIES_DIR` |
| Trajectory processing | `convert/convert_cc_traj_to_msg.py` | — | — | `TRAJECTORIES_DIR`, `MERGED_FILE` |
| Evaluation | `evaluate.py` | — | _(LLM judge API key)_ | `MERGED_FILE`, `SCORES_FILE`, `--dataset` |

Sources: [run.sh:56-83](), [proxy/litellm_config.yaml:1-42](), [proxy/env.sh.example:1-18](), [scaffolds/droid.py:25-28]()