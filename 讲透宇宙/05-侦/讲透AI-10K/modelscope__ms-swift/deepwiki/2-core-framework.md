<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · page 2 Core Framework · fetched 2026-11-19 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swift/cli/main.py](swift/cli/main.py)
- [swift/utils/__init__.py](swift/utils/__init__.py)
- [swift/utils/torch_utils.py](swift/utils/torch_utils.py)
- [swift/utils/utils.py](swift/utils/utils.py)
- [tests/utils/test_cli_config_args.py](tests/utils/test_cli_config_args.py)

</details>



This page provides an introductory overview of the four core modules that underpin every execution path in ms-swift: the **CLI dispatcher** (`swift/cli/main.py`), the **Python API surface** (`swift/`), the **argument dataclasses** (`swift/arguments/`), and the **utility helpers** (`swift/utils/`). 

As a parent page, this document summarizes how these core components interact at a high level. For comprehensive technical details, consult the respective child pages:
- For CLI commands, `ROUTE_MAPPING`, torchrun integration, and YAML configuration loading, see [Command Line Interface](#2.1).
- For public Python API entry points, model/template loaders, datasets, and execution scripts, see [Python API](#2.2).
- For argument class references and YAML inheritance, see [Arguments and Configuration](#2.3).
- For shared utility functions, logging, and device management, see [Utilities and Device Management](#2.4).

Sources: [swift/cli/main.py:14-106](), [swift/utils/__init__.py:1-104]()

---

## Core Modules Overview

The ms-swift core framework bridges user intents (expressed via CLI commands, Python scripts, or YAML configurations) to underlying training, inference, and evaluation backends.

| Module Group | Primary Code Entities | Role | Child Page |
|---|---|---|---|
| CLI Dispatcher | `cli_main`, `ROUTE_MAPPING`, `parse_yaml_args`, `get_torchrun_args` [swift/cli/main.py:14-83]() | Routes commands, parses YAML configs, sets up torchrun [swift/cli/main.py:86-103]() | [Command Line Interface](#2.1) |
| Python API | `get_model_processor`, `get_template`, `load_dataset`, `Seq2SeqTrainer` | Programmatic entry points for model processing and training [swift/utils/__init__.py:6-43]() | [Python API](#2.2) |
| Argument Dataclasses | `HfArgumentParser`, `parse_args`, `parse_args_from_dict` [swift/utils/utils.py:182-198]() | Type-safely converts string arguments or dicts into dataclasses | [Arguments and Configuration](#2.3) |
| Utilities & Device Management | `seed_everything`, `get_device`, `set_device`, `synchronize`, `safe_ddp_context` [swift/utils/torch_utils.py:65-117]() | Hardware abstraction, multi-rank synchronization, environment setup [swift/utils/__init__.py:25-30]() | [Utilities and Device Management](#2.4) |

**Diagram: Natural-to-Code Entity Mapping for Core Framework**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLICommand["CLI Command Execution\n(swift sft config.yaml)"]
        PythonScript["Python Script API\n(get_model_processor, Seq2SeqTrainer)"]
        DeviceMgmt["Device & DDP Synchronization\n(CUDA/NPU, Distributed Barriers)"]
    end

    subgraph "CodeEntitySpace"
        cli_main["cli_main()\nswift/cli/main.py:86"]
        ROUTE_MAPPING["ROUTE_MAPPING\nswift/cli/main.py:14"]
        parse_yaml_args["parse_yaml_args()\nswift/cli/main.py:38"]
        parse_args["parse_args()\nswift/utils/utils.py:182"]
        get_device["get_device()\nswift/utils/torch_utils.py:123"]
        safe_ddp_context["safe_ddp_context()\nswift/utils/torch_utils.py:95"]
    end

    CLICommand -->|"dispatches"| cli_main
    cli_main --> ROUTE_MAPPING
    cli_main --> parse_yaml_args
    parse_yaml_args --> parse_args
    PythonScript --> parse_args
    DeviceMgmt --> get_device
    DeviceMgmt --> safe_ddp_context
```

Sources: [swift/cli/main.py:14-83](), [swift/cli/main.py:86-103](), [swift/utils/utils.py:182-198](), [swift/utils/torch_utils.py:65-123]()

---

## 2.1 Command Line Interface

The command-line interface acts as the primary user-facing entry point for ms-swift. It relies on `cli_main()` defined in `swift/cli/main.py` [swift/cli/main.py:86](), which uses the `ROUTE_MAPPING` dispatch table to route commands like `sft`, `pt`, `infer`, `deploy`, and `rlhf` to their respective module handlers [swift/cli/main.py:14-27]().

It also integrates natively with `torch.distributed.run` via `use_torchrun()` and `get_torchrun_args()` when cluster environment variables such as `NPROC_PER_NODE` or `NNODES` are present [swift/cli/main.py:30-83](). YAML or JSON configuration files passed as arguments are expanded in-place via `parse_yaml_args()` [swift/cli/main.py:38-72]().

For detailed documentation on all CLI commands, routing logic, and configuration files, see [Command Line Interface](#2.1).

Sources: [swift/cli/main.py:14-106]()

---

## 2.2 Python API

The Python API provides programmatic access to ms-swift core functionalities for use in custom training scripts, evaluation pipelines, and Jupyter notebooks. It exposes core functions for loading processors, building message templates, loading and preprocessing datasets, and managing sequence-to-sequence training loops [swift/utils/__init__.py:6-36]().

For details on public function signatures, inference engines (`TransformersEngine`), request configs (`InferRequest`), and typical end-to-end script patterns, see [Python API](#2.2).

Sources: [swift/utils/__init__.py:6-36]()

---

## 2.3 Arguments and Configuration

ms-swift structures configuration using Python dataclasses managed via Hugging Face's `HfArgumentParser` wrapper [swift/utils/utils.py:182-198](). Functions like `parse_args()` and `parse_args_from_dict()` parse raw command-line arguments or dictionary structures into strongly-typed dataclasses [swift/utils/utils.py:182-198](). 

The argument hierarchy covers models, datasets, templates, generation, quantization, training, tuners, and RLHF. For full reference documentation on each argument class, YAML config syntax, and inheritance rules, see [Arguments and Configuration](#2.3).

Sources: [swift/utils/utils.py:182-198]()

---

## 2.4 Utilities and Device Management

The `swift/utils` module collection supplies critical infrastructure helpers spanning hardware device detection, random seed setting, subprocess execution, logging, tensorboard utilities, and distributed process group initialization [swift/utils/__init__.py:1-43]().

Key utilities include `seed_everything()` [swift/utils/utils.py:123](), `parse_args()` [swift/utils/utils.py:182](), `get_device()` [swift/utils/torch_utils.py:123](), `synchronize()` [swift/utils/torch_utils.py:65](), and `safe_ddp_context()` [swift/utils/torch_utils.py:95](). For complete documentation on all utility modules and helper functions, see [Utilities and Device Management](#2.4).

**Diagram: Utility and Device Control Flow**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DeviceInit["Initialize Device & Seed\n(seed_everything, set_device)"]
        MultiRankSync["Distributed Rank Synchronization\n(safe_ddp_context, synchronize)"]
        ArgParsing["Parse CLI or Dict Arguments\n(parse_args, parse_args_from_dict)"]
    end

    subgraph "CodeEntitySpace"
        seed_everything["seed_everything()\nswift/utils/utils.py:123"]
        set_device["set_device()\nswift/utils/torch_utils.py:169"]
        synchronize["synchronize()\nswift/utils/torch_utils.py:65"]
        safe_ddp_context["safe_ddp_context()\nswift/utils/torch_utils.py:95"]
        parse_args["parse_args()\nswift/utils/utils.py:182"]
        parse_args_from_dict["parse_args_from_dict()\nswift/utils/utils.py:194"]
    end

    DeviceInit --> seed_everything
    DeviceInit --> set_device
    MultiRankSync --> synchronize
    MultiRankSync --> safe_ddp_context
    ArgParsing --> parse_args
    ArgParsing --> parse_args_from_dict
```

Sources: [swift/utils/utils.py:123-198](), [swift/utils/torch_utils.py:65-169]()

---

