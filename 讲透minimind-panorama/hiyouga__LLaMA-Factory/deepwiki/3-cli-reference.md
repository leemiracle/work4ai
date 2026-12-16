<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LLaMA-Factory · page 3 CLI Reference · fetched 2026-11-26 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)

</details>



This page describes the `llamafactory-cli` command-line tool: its sub-commands, argument-passing conventions, and the dispatch logic in `launcher.py`. For configuration system details (argument classes, YAML schema, precedence rules) see [Configuration System](#4). For sub-command internals, see:

- [Train Command](#3.1)
- [Chat and API Commands](#3.2)
- [Export and Utility Commands](#3.3)

---

## Entry Point

The `llamafactory-cli` console script is the primary interface for the framework. An alias `lmf` is also registered and is interchangeable with `llamafactory-cli` [src/llamafactory/launcher.py:33]().

The entry point in `src/llamafactory/cli.py` checks the `USE_V1` environment variable. When unset (the default), it calls `llamafactory.launcher.launch()`. When `USE_V1=1`, it delegates to the experimental v1 launcher [src/llamafactory/cli.py:16-24]().

**Command dispatch diagram:**

```mermaid
flowchart TD
    entry["llamafactory-cli / lmf"]
    cli["cli.py :: main()"]
    chk{"USE_V1 set?"}
    v1["v1/launcher.py :: launch()"]
    launcher["launcher.py :: launch()"]

    entry --> cli
    cli --> chk
    chk -- "yes" --> v1
    chk -- "no (default)" --> launcher
```

Sources: [src/llamafactory/cli.py:16-31]()

---

## Sub-Commands

All sub-commands are dispatched inside `launch()` in `src/llamafactory/launcher.py`.

| Sub-command | Function called | Detail page |
|---|---|---|
| `train` | `run_exp()` (or `torchrun`) | [Train Command](#3.1) |
| `chat` | `run_chat()` | [Chat and API Commands](#3.2) |
| `api` | `run_api()` | [Chat and API Commands](#3.2) |
| `webchat` | `run_web_demo()` | [Export and Utility Commands](#3.3) |
| `webui` | `run_web_ui()` | [Export and Utility Commands](#3.3) |
| `export` | `export_model()` | [Export and Utility Commands](#3.3) |
| `env` | `print_env()` | [Export and Utility Commands](#3.3) |
| `version` | prints `WELCOME` string | [Export and Utility Commands](#3.3) |
| `help` | prints `USAGE` string | — |

[src/llamafactory/launcher.py:136-177]()

**Sub-command to code entity mapping:**

```mermaid
flowchart LR
    launch["launcher.py :: launch()"]

    train_cmd["train"]
    chat_cmd["chat"]
    api_cmd["api"]
    export_cmd["export"]
    webchat_cmd["webchat"]
    webui_cmd["webui"]
    env_cmd["env"]
    ver_cmd["version"]

    run_exp["train/tuner.py :: run_exp()"]
    torchrun["subprocess: torchrun"]
    run_chat["chat/chat_model.py :: run_chat()"]
    run_api["api/app.py :: run_api()"]
    export_model["train/tuner.py :: export_model()"]
    run_web_demo["webui/interface.py :: run_web_demo()"]
    run_web_ui["webui/interface.py :: run_web_ui()"]
    print_env["extras/env.py :: print_env()"]

    launch --> train_cmd
    launch --> chat_cmd
    launch --> api_cmd
    launch --> export_cmd
    launch --> webchat_cmd
    launch --> webui_cmd
    launch --> env_cmd
    launch --> ver_cmd

    train_cmd -->|"multi-GPU or FORCE_TORCHRUN"| torchrun
    train_cmd -->|"single-GPU, no FORCE_TORCHRUN"| run_exp
    chat_cmd --> run_chat
    api_cmd --> run_api
    export_cmd --> export_model
    webchat_cmd --> run_web_demo
    webui_cmd --> run_web_ui
    env_cmd --> print_env
```

Sources: [src/llamafactory/launcher.py:56-179]()

---

## Passing Configuration

Arguments can be passed to any command in several ways, primarily via YAML files or CLI overrides [examples/README.md:18-30]().

| Method | Syntax | Notes |
|---|---|---|
| YAML file | `llamafactory-cli train config.yaml` | Recommended for reproducibility |
| CLI flags | `llamafactory-cli train --model_name_or_path path` | Standard `--key value` pairs |
| Inline overrides | `llamafactory-cli train config.yaml learning_rate=1e-5` | Overrides appended after YAML path |

For a full description of argument groups and YAML schema, see [Configuration System](#4) and [YAML Configuration Files](#4.2).

Sources: [examples/README.md:18-34](), [src/llamafactory/launcher.py:107]()

---

## Distributed Training Dispatch (train)

The `train` command has special dispatch logic to decide between direct execution and `torchrun`. `launch()` triggers distributed mode if multiple devices are detected and specialized backends like Ray or KTransformers are not in use [src/llamafactory/launcher.py:60-62]().

**Environment variables controlling distributed topology:**

| Variable | Default | Description |
|---|---|---|
| `FORCE_TORCHRUN` | unset | Force torchrun even on a single GPU [src/llamafactory/launcher.py:61]() |
| `NNODES` | `1` | Total number of nodes [src/llamafactory/launcher.py:64]() |
| `NODE_RANK` | `0` | Rank of the current node [src/llamafactory/launcher.py:65]() |
| `NPROC_PER_NODE` | device count | Processes per node [src/llamafactory/launcher.py:66]() |
| `MASTER_ADDR` | `127.0.0.1` | Address of the master node [src/llamafactory/launcher.py:67]() |
| `MASTER_PORT` | auto-detected | Port for rendezvous [src/llamafactory/launcher.py:68]() |
| `RDZV_ID` | unset | Enables elastic/fault-tolerant mode [src/llamafactory/launcher.py:75]() |
| `MIN_NNODES` | unset | Minimum nodes for elastic launch [src/llamafactory/launcher.py:76]() |
| `MAX_NNODES` | unset | Maximum nodes for elastic launch [src/llamafactory/launcher.py:77]() |
| `MAX_RESTARTS` | `0` | Maximum fault-tolerant restarts [src/llamafactory/launcher.py:74]() |

**Torchrun dispatch decision:**

```mermaid
flowchart TD
    A["llamafactory-cli train ..."]
    B{"FORCE_TORCHRUN=1\nOR\ndevice_count > 1\nAND not USE_RAY\nAND not use_kt"}
    C{"RDZV_ID set?"}
    D["torchrun elastic mode\n(--rdzv-backend c10d)"]
    E["torchrun standard mode\n(--nnodes --node_rank)"]
    F["Direct: train/tuner.py :: run_exp()"]

    A --> B
    B -- "yes" --> C
    C -- "yes" --> D
    C -- "no" --> E
    B -- "no" --> F
```

Sources: [src/llamafactory/launcher.py:60-134]()

---

## Other Runtime Environment Variables

Beyond distribution topology, several other environment variables affect CLI behavior:

| Variable | Effect |
|---|---|
| `USE_V1` | Route `main()` to the v1 launcher [src/llamafactory/cli.py:19]() |
| `DISABLE_VERSION_CHECK` | Skip dependency version validation [src/llamafactory/extras/misc.py:78]() |
| `USE_MODELSCOPE_HUB` | Use ModelScope as the model hub [src/llamafactory/__init__.py:24]() |
| `USE_OPENMIND_HUB` | Use OpenMind as the model hub [src/llamafactory/__init__.py:25]() |
| `RECORD_VRAM` | Enable VRAM usage recording [src/llamafactory/__init__.py:21]() |
| `OPTIM_TORCH` | Optimize DDP memory and NCCL streams [src/llamafactory/launcher.py:80-83]() |

Sources: [src/llamafactory/__init__.py:20-26](), [src/llamafactory/launcher.py:80-83](), [src/llamafactory/extras/misc.py:78-80]()

---

## Inference Backend Selection

For `chat` and `api` commands, the backend is selected via the `infer_backend` flag (defaulting to Hugging Face). The `ChatModel` class dispatches to the appropriate engine [src/llamafactory/chat/chat_model.py:50-75]().

| Backend | Engine Class | Requirements |
|---|---|---|
| `huggingface` | `HuggingfaceEngine` | Standard installation |
| `vllm` | `VllmEngine` | `pip install vllm` |
| `sglang` | `SGLangEngine` | `pip install sglang[all]` |

Sources: [src/llamafactory/chat/chat_model.py:50-75](), [src/llamafactory/extras/constants.py:24]()

---

