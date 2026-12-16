<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LLaMA-Factory · page 9 Web UI (LlamaBoard) · fetched 2026-11-26 -->

# Web UI (LlamaBoard)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/webui/chatter.py](src/llamafactory/webui/chatter.py)
- [src/llamafactory/webui/common.py](src/llamafactory/webui/common.py)
- [src/llamafactory/webui/components/chatbot.py](src/llamafactory/webui/components/chatbot.py)
- [src/llamafactory/webui/components/top.py](src/llamafactory/webui/components/top.py)
- [src/llamafactory/webui/components/train.py](src/llamafactory/webui/components/train.py)
- [src/llamafactory/webui/interface.py](src/llamafactory/webui/interface.py)
- [src/llamafactory/webui/locales.py](src/llamafactory/webui/locales.py)
- [src/llamafactory/webui/runner.py](src/llamafactory/webui/runner.py)
- [src/webui.py](src/webui.py)

</details>



LlamaBoard is the Gradio-based web interface for LLaMA Factory, launched via `llamafactory-cli webui`. It provides a graphical way to configure and launch training jobs, monitor progress in real time, and interact with trained models through a chat interface.

For the internal component wiring (`Engine`, `Manager`, `Runner`, locales), see [Web UI Architecture](#9.1). For the training workflow in detail, see [Training with Web UI](#9.2). For the chat interface, see [Chat Interface](#9.3). For the underlying CLI commands, see [CLI Reference](#3). For the training system, see [Training](#7).

---

## Overview

LlamaBoard exposes all of LLaMA Factory's training and inference capabilities without requiring command-line knowledge:

- Configure and launch training jobs across all supported stages (PT, SFT, RM, PPO, DPO, KTO) [src/llamafactory/webui/runner.py:111-113]()
- Monitor training progress with real-time logs, progress bar, and loss curves [src/llamafactory/webui/runner.py:421-461]()
- Save and load training configurations as YAML files [src/llamafactory/webui/common.py:154-168]()
- Preview the equivalent CLI command before running [src/llamafactory/webui/common.py:182-199]()
- Interact with models through a built-in chat interface [src/llamafactory/webui/chatter.py:80-200]()
- Manage checkpoints, adapters, and model paths [src/llamafactory/webui/components/top.py:33-83]()

**Launch command:**
```bash
llamafactory-cli webui
```

Sources: [src/llamafactory/webui/engine.py:1-84](), [src/llamafactory/webui/runner.py:1-506]()

---

## System Architecture

The Web UI is built on four cooperating components in the `src/llamafactory/webui/` package:

**High-level component map**

```mermaid
graph TB
    CLI["llamafactory-cli webui"]

    subgraph "webui/engine.py"
        Engine["Engine\n(orchestrator)"]
        Resume["resume()"]
        ChangeLang["change_lang()"]
        UpdateComponent["_update_component()"]
    end

    subgraph "webui/manager.py"
        Manager["Manager\n(component registry)"]
        IdMap["_id_to_elem\nelem_id -> Component"]
        ElemMap["_elem_to_id\nComponent -> elem_id"]
    end

    subgraph "webui/runner.py"
        Runner["Runner\n(process lifecycle)"]
        ParseTrainArgs["_parse_train_args()"]
        Launch["_launch()"]
        Monitor["monitor()"]
        SetAbort["set_abort()"]
    end

    subgraph "webui/chatter.py"
        Chatter["WebChatModel\n(inference interface)"]
    end

    subgraph "webui/components/"
        Top["top.py\ncreate_top()"]
        Train["train.py\ncreate_train_tab()"]
        Eval["eval.py\ncreate_eval_tab()"]
        Chat["chat.py\ncreate_chat_tab()"]
    end

    subgraph "webui/common.py"
        GenCmd["gen_cmd()"]
        SaveCmd["save_cmd()"]
        AbortProcess["abort_process()"]
        LoadConfig["load_config()"]
    end

    subgraph "webui/locales.py"
        LOCALES["LOCALES dict"]
        ALERTS["ALERTS dict"]
    end

    CLI --> Engine
    Engine --> Manager
    Engine --> Runner
    Engine --> Chatter
    Engine --> Resume
    Engine --> ChangeLang
    Engine --> UpdateComponent

    Manager --> IdMap
    Manager --> ElemMap

    Runner --> ParseTrainArgs
    Runner --> Launch
    Runner --> Monitor
    Runner --> SetAbort

    Manager --> Top
    Manager --> Train
    Manager --> Eval
    Manager --> Chat

    Runner --> AbortProcess
    Runner --> SaveCmd
    Runner --> GenCmd

    Engine --> LoadConfig
    Engine --> LOCALES
    Runner --> ALERTS
```

Sources: [src/llamafactory/webui/engine.py:28-84](), [src/llamafactory/webui/manager.py:23-71](), [src/llamafactory/webui/runner.py:54-125](), [src/llamafactory/webui/common.py:1-57]()

---

## Module Structure

| File | Class / Key Symbols | Role |
|------|---------------------|------|
| `webui/engine.py` | `Engine` | Orchestrator: initialises subsystems, manages language, restores state [src/llamafactory/webui/engine.py:28-38]() |
| `webui/manager.py` | `Manager` | Bidirectional registry mapping element IDs to Gradio components [src/llamafactory/webui/manager.py:23-28]() |
| `webui/runner.py` | `Runner` | Spawns and monitors the `llamafactory-cli train` subprocess [src/llamafactory/webui/runner.py:61-75]() |
| `webui/chatter.py` | `WebChatModel` | Wraps the inference engine for the chat tab [src/llamafactory/webui/chatter.py:80-88]() |
| `webui/common.py` | `gen_cmd`, `save_cmd`, `abort_process`, `load_config`, `save_config` | Shared utilities for config I/O, command generation, process termination [src/llamafactory/webui/common.py:1-43]() |
| `webui/locales.py` | `LOCALES`, `ALERTS` | All user-facing strings in 5 languages (en, ru, zh, ko, ja) [src/llamafactory/webui/locales.py:15-35]() |
| `webui/components/top.py` | `create_top()` | Top-section: model name, path, hub, finetuning type, template, booster [src/llamafactory/webui/components/top.py:33-82]() |
| `webui/components/train.py` | `create_train_tab()` | Training tab: all hyperparameter and optimizer widgets [src/llamafactory/webui/components/train.py:37-173]() |

Sources: [src/llamafactory/webui/engine.py:1-84](), [src/llamafactory/webui/manager.py:1-71](), [src/llamafactory/webui/runner.py:1-55](), [src/llamafactory/webui/common.py:1-43](), [src/llamafactory/webui/locales.py:1-35]()

---

## Core Components

The main classes and their responsibilities are summarised below. Full details are in [Web UI Architecture](#9.1).

**Engine, Manager, Runner, WebChatModel — responsibilities and key methods**

```mermaid
graph LR
    subgraph "engine.py :: Engine"
        EInit["__init__(demo_mode, pure_chat)"]
        EResume["resume() — restore state from user_config.yaml"]
        EChangeLang["change_lang(lang) — update all component labels"]
        EUpdateComp["_update_component(input_dict)"]
    end

    subgraph "manager.py :: Manager"
        MAdd["add_elems(tab_name, elem_dict)"]
        MGetById["get_elem_by_id(elem_id)"]
        MGetByElem["get_id_by_elem(elem)"]
        MGetBase["get_base_elems()"]
    end

    subgraph "runner.py :: Runner"
        RInit["__init__(manager, demo_mode)"]
        RPreview["preview_train() / preview_eval()"]
        RRun["run_train() / run_eval()"]
        RMonitor["monitor()"]
        RAbort["set_abort()"]
        RSaveArgs["save_args() / load_args()"]
    end

    subgraph "chatter.py :: WebChatModel"
        CLoad["load_model()"]
        CUnload["unload_model()"]
        CStream["stream()"]
    end

    EInit --> MAdd
    EInit --> RInit
    EChangeLang --> MGetById
    RRun --> MGetById
    RMonitor --> MGetById
    RSaveArgs --> MGetById
```

**Initialization modes:**

| Mode | Behaviour |
|------|-----------|
| Default | Full training + evaluation + chat |
| `demo_mode=True` | UI is interactive but no subprocess is spawned; previews still work [src/llamafactory/webui/runner.py:99-100]() |
| `pure_chat=True` | Only the chat tab is shown; model loads eagerly [src/llamafactory/webui/interface.py:74-88]() |

**Element ID convention** used by `Manager`:

- Format: `"{tab_name}.{element_name}"`
- Examples: `"top.model_name"`, `"train.dataset"`, `"train.output_box"`, `"infer.chat_box"` [src/llamafactory/webui/manager.py:23-71]()

Sources: [src/llamafactory/webui/engine.py:28-84](), [src/llamafactory/webui/manager.py:23-71](), [src/llamafactory/webui/runner.py:54-125]()

---

## Configuration Files

LlamaBoard reads and writes several YAML files to persist state:

| File | Location | Written by | Purpose |
|------|----------|-----------|---------|
| `user_config.yaml` | `llamaboard_cache/` | `save_config()` | Language, hub, last model, path overrides [src/llamafactory/webui/common.py:83-101]() |
| `{name}.yaml` | `llamaboard_config/` | `Runner.save_args()` | Saved training configuration snapshot [src/llamafactory/webui/runner.py:462-475]() |
| `training_args.yaml` | `{output_dir}/` | `save_cmd()` | YAML passed directly to `llamafactory-cli train` [src/llamafactory/webui/common.py:202-210]() |

Sources: [src/llamafactory/webui/common.py:39-101](), [src/llamafactory/webui/runner.py:462-506]()

---

## UI Tabs

**Top section** (`create_top()` in `webui/components/top.py`) is always visible and contains global settings:

| Element | Type | Purpose |
|---------|------|---------|
| `lang` | Dropdown | Language selector [src/llamafactory/webui/components/top.py:35]() |
| `model_name` | Dropdown | Selects from `SUPPORTED_MODELS` [src/llamafactory/webui/components/top.py:37]() |
| `model_path` | Textbox | Local path or HF identifier [src/llamafactory/webui/components/top.py:38]() |
| `hub_name` | Dropdown | Download source: HF / ModelScope / OpenMind [src/llamafactory/webui/components/top.py:40]() |
| `finetuning_type` | Dropdown | lora / freeze / full [src/llamafactory/webui/components/top.py:43]() |
| `checkpoint_path` | Dropdown | Adapters to load [src/llamafactory/webui/components/top.py:44]() |
| `quantization_bit` | Dropdown | Enable QLoRA (8/4 bit) [src/llamafactory/webui/components/top.py:47]() |
| `template` | Dropdown | Chat template selection [src/llamafactory/webui/components/top.py:49]() |

Sources: [src/llamafactory/webui/components/top.py:33-83](), [src/llamafactory/webui/components/train.py:37-100]()

---

## Training Execution Flow

When the user clicks "Start Training", the following happens:

**High-level subprocess flow**

```mermaid
sequenceDiagram
    participant UI as "Gradio UI"
    participant Runner as "Runner (runner.py)"
    participant FS as "Filesystem"
    participant Proc as "llamafactory-cli train (subprocess)"

    UI->>Runner: "run_train(data)"
    Runner->>Runner: "_initialize() — validate inputs"
    Runner->>Runner: "_parse_train_args() — build args dict"
    Runner->>FS: "save_cmd() → {output_dir}/training_args.yaml"
    Runner->>Proc: "Popen(['llamafactory-cli','train', yaml_path])"
    Note over Proc: "LLAMABOARD_ENABLED=1"
    loop "Every 2 s"
        Runner->>FS: "get_trainer_info() — read trainer_log.jsonl"
        Runner->>UI: "yield output_box, progress_bar, loss_viewer"
    end
    Proc-->>Runner: "returncode"
    Runner->>Runner: "_finalize() — torch_gc(), reset state"
```

The subprocess communicates back through `trainer_log.jsonl` which `Runner.monitor()` polls every two seconds [src/llamafactory/webui/runner.py:421-461](). `abort_process()` [src/llamafactory/webui/common.py:46-57]() ensures distributed workers are stopped recursively.

Sources: [src/llamafactory/webui/runner.py:357-461](), [src/llamafactory/webui/common.py:46-57]()

---

## Localization

LlamaBoard supports 5 languages. Strings live in `webui/locales.py`:

- `LOCALES`: Component labels and tooltips [src/llamafactory/webui/locales.py:15-32]().
- `ALERTS`: Status and error messages [src/llamafactory/webui/locales.py:21-35]().

Language switching is handled by `Engine.change_lang(lang)` [src/llamafactory/webui/engine.py:77-84](), which updates all registered components via the `Manager`.

Sources: [src/llamafactory/webui/locales.py:15-35](), [src/llamafactory/webui/engine.py:77-84]()

---

## Integration with the Training System

The Web UI bridges to the CLI via `Runner._parse_train_args()` [src/llamafactory/webui/runner.py:133-290](), which converts Gradio component values into a dict of CLI argument names. This is then serialised to YAML via `save_cmd()` [src/llamafactory/webui/common.py:202-210]().

**Data flow from UI to training**

```mermaid
graph LR
    UIWidgets["Gradio components"]
    ParseArgs["Runner._parse_train_args()"]
    ArgsDict["args: dict"]
    SaveCmd["save_cmd(args)"]
    YAMLFile["training_args.yaml"]
    Popen["subprocess.Popen"]
    RunExp["run_exp()"]

    UIWidgets --> ParseArgs
    ParseArgs --> ArgsDict
    ArgsDict --> SaveCmd
    SaveCmd --> YAMLFile
    YAMLFile --> Popen
    Popen --> RunExp
```

Sources: [src/llamafactory/webui/runner.py:133-290](), [src/llamafactory/webui/common.py:182-210]()

---

## Command Preview

"Preview Command" calls `Runner.preview_train()` [src/llamafactory/webui/runner.py:392-396](), which uses `gen_cmd()` [src/llamafactory/webui/common.py:182-199]() to format the CLI invocation. `gen_cmd()` handles JSON serialisation for dict arguments and space-separation for lists [src/llamafactory/webui/common.py:186-191]().

Sources: [src/llamafactory/webui/common.py:169-199](), [src/llamafactory/webui/runner.py:392-396]()

---

## Summary

LlamaBoard provides a complete graphical interface for LLaMA Factory through:

1. **Component Architecture**: Separation of concerns between `Engine`, `Manager`, and `Runner`.
2. **Process Isolation**: Training runs in a managed subprocess.
3. **Configuration Management**: Persistence of user preferences and training arguments.
4. **Monitoring**: Real-time polling of training logs for UI feedback.
5. **Localization**: Multi-language support with dynamic label updates.

Sources: [src/llamafactory/webui/engine.py:1-84](), [src/llamafactory/webui/runner.py:1-506](), [src/llamafactory/webui/manager.py:1-71]()

---

