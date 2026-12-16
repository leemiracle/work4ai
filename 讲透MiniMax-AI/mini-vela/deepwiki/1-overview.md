<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mini-vela · page 1 Overview · fetched 2026-12-14 -->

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

