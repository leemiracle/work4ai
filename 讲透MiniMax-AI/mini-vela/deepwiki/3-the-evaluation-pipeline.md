<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mini-vela · page 3 The Evaluation Pipeline · fetched 2026-12-14 -->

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

