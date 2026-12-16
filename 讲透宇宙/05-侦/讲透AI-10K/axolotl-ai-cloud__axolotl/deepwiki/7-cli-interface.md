<!-- source: DeepWiki mcp.deepwiki.com · repo axolotl-ai-cloud/axolotl · page 7 CLI Interface · fetched 2026-11-19 -->

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.qmd](docs/cli.qmd)
- [examples/cloud/baseten.yaml](examples/cloud/baseten.yaml)
- [examples/cloud/modal.yaml](examples/cloud/modal.yaml)
- [src/axolotl/cli/__init__.py](src/axolotl/cli/__init__.py)
- [src/axolotl/cli/args.py](src/axolotl/cli/args.py)
- [src/axolotl/cli/cloud/__init__.py](src/axolotl/cli/cloud/__init__.py)
- [src/axolotl/cli/cloud/base.py](src/axolotl/cli/cloud/base.py)
- [src/axolotl/cli/cloud/baseten/__init__.py](src/axolotl/cli/cloud/baseten/__init__.py)
- [src/axolotl/cli/cloud/modal_.py](src/axolotl/cli/cloud/modal_.py)
- [src/axolotl/cli/config.py](src/axolotl/cli/config.py)
- [src/axolotl/cli/inference.py](src/axolotl/cli/inference.py)
- [src/axolotl/cli/main.py](src/axolotl/cli/main.py)
- [src/axolotl/cli/preprocess.py](src/axolotl/cli/preprocess.py)
- [src/axolotl/cli/train.py](src/axolotl/cli/train.py)
- [src/axolotl/integrations/base.py](src/axolotl/integrations/base.py)
- [src/axolotl/integrations/lm_eval/README.md](src/axolotl/integrations/lm_eval/README.md)
- [src/axolotl/integrations/lm_eval/__init__.py](src/axolotl/integrations/lm_eval/__init__.py)
- [src/axolotl/integrations/lm_eval/args.py](src/axolotl/integrations/lm_eval/args.py)
- [src/axolotl/integrations/lm_eval/cli.py](src/axolotl/integrations/lm_eval/cli.py)
- [src/axolotl/utils/__init__.py](src/axolotl/utils/__init__.py)
- [tests/cli/test_cli_config_path.py](tests/cli/test_cli_config_path.py)

</details>



This page provides an overview of Axolotl's command-line interface (CLI), which serves as the primary entry point for configuring, training, fine-tuning, preprocessing datasets, evaluating, and serving large language models. The CLI abstracts complex distributed execution routines and configuration pipelines into clean, modular commands.

For detailed documentation on specific command groups, refer to the following child pages:
- [Train Command](#7.1) — Covers `axolotl train`, `do_train`, launcher configurations (`accelerate`, `torchrun`, `python`), hyperparameter sweeps, and cloud deployments via `--cloud`.
- [Preprocess Command](#7.2) — Covers `axolotl preprocess`, dataset tokenization, caching behavior, and `--debug` flags for inspecting tokenized samples.
- [Merge LoRA Command](#7.3) — Covers `axolotl merge-lora` for merging LoRA and QLoRA adapters back into base model weights.
- [Inference & Evaluation Commands](#7.4) — Covers interactive terminal inference, Gradio web UIs, `axolotl evaluate`, and `axolotl lm-eval` harnesses.
- [Checkpoint Merge & Export Commands](#7.5) — Covers `axolotl merge-sharded-fsdp-weights` for consolidating distributed checkpoints, plus model export utilities.
- [vLLM Serve & Quantize Commands](#7.6) — Covers `axolotl vllm-serve` for GRPO/EBFT inference servers and `axolotl quantize` for post-training quantization.

Sources: [src/axolotl/cli/main.py:41-65]()

## CLI Architecture Overview

The Axolotl CLI is built using the `click` library and structured around a plugin-aware command group (`PluginCommandGroup`) defined in `src/axolotl/cli/main.py` [src/axolotl/cli/main.py:57-58](). When invoked, it initializes runtime environment variables (such as `TOKENIZERS_PARALLELISM` and PyTorch CUDA allocator configurations) before dispatching execution to specialized subcommand modules [src/axolotl/cli/__init__.py:3-11](), [src/axolotl/cli/main.py:62-65]().

**CLI Command Mapping to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User CLI Command"]
    end

    subgraph "Code Entity Space"
        Main["src/axolotl/cli/main.py:cli()"]
        TrainCmd["src/axolotl/cli/main.py:train()"]
        PreCmd["src/axolotl/cli/main.py:preprocess()"]
        DoTrain["src/axolotl/cli/train.py:do_train()"]
        DoPre["src/axolotl/cli/preprocess.py:do_preprocess()"]
        LoadCfg["src/axolotl/cli/config.py:load_cfg()"]
        TrainerArgs["src/axolotl/cli/args.py:TrainerCliArgs"]
    end

    User -->|"axolotl train"| Main
    User -->|"axolotl preprocess"| Main
    Main --> TrainCmd
    Main --> PreCmd
    TrainCmd --> LoadCfg
    TrainCmd --> TrainerArgs
    TrainCmd --> DoTrain
    PreCmd --> DoPre
```
Sources: [src/axolotl/cli/main.py:57-137](), [src/axolotl/cli/train.py:37-140](), [src/axolotl/cli/config.py:101-107]()

## Summary of Command Groups

Axolotl organizes its core workflows into distinct command groups, each mapped to specific backend modules and data structures:

| Command Group | Implementation Module | Primary Responsibilities |
|---------------|-----------------------|--------------------------|
| `train` | `axolotl.cli.train` | Orchestrates training pipelines, hyperparameter sweeps, and multi-node/multi-GPU launching [src/axolotl/cli/main.py:95-137]() |
| `preprocess` | `axolotl.cli.preprocess` | Tokenizes datasets and writes preprocessed files to `dataset_prepared_path` [src/axolotl/cli/main.py:67-93]() |
| `merge-lora` | `axolotl.cli.merge_lora` | Folds PEFT adapter weights into base model checkpoints [src/axolotl/cli/main.py:230-244]() |
| `inference` / `evaluate` | `axolotl.cli.inference`, `axolotl.cli.evaluate` | Provides interactive generation loops, Gradio web UIs, and evaluation metric logging [src/axolotl/cli/main.py:162-213]() |
| `vllm-serve` / `quantize` | `axolotl.cli.main` | Launches vLLM generation servers and handles model quantization [src/axolotl/cli/main.py:255-296]() |

For comprehensive command usage, options, and advanced workflows, see the dedicated child pages linked above.

Sources: [src/axolotl/cli/main.py:67-296](), [src/axolotl/cli/train.py:37-140]()

## Configuration Loading and Overrides

All CLI commands accept a path to a YAML configuration file (or a remote HTTPS URL) [src/axolotl/cli/main.py:43-55](), [src/axolotl/cli/config.py:96-107](). Configuration files are loaded and normalized via `load_cfg`, which resolves device settings, data types, and plugin extensions [src/axolotl/cli/config.py:101-107]().

The CLI also supports inline overrides for any configuration field. String arguments passed from the command line are automatically coerced to their appropriate Python types (boolean, integer, float, or `None`) via `_coerce_value` [src/axolotl/cli/config.py:35-88](). For multi-GPU commands, execution parameters intended for launchers like `torchrun` or `accelerate` can be passed cleanly after a double-dash (`--`) separator [src/axolotl/cli/main.py:135-136]().

Sources: [src/axolotl/cli/config.py:35-107](), [src/axolotl/cli/main.py:135-136]()

---

