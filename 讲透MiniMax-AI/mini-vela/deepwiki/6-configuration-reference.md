<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mini-vela · page 6 Configuration Reference · fetched 2026-12-14 -->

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