<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mini-vela · page 2 Getting Started · fetched 2026-12-14 -->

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

