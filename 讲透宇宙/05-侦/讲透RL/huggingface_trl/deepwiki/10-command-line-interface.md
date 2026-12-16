<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 10 Command Line Interface · fetched 2026-11-13 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/clis.md](docs/source/clis.md)
- [trl/cli/__init__.py](trl/cli/__init__.py)
- [trl/cli/accelerate_config.py](trl/cli/accelerate_config.py)
- [trl/cli/accelerate_launcher.py](trl/cli/accelerate_launcher.py)
- [trl/cli/commands/__init__.py](trl/cli/commands/__init__.py)
- [trl/cli/commands/base.py](trl/cli/commands/base.py)
- [trl/cli/commands/env.py](trl/cli/commands/env.py)
- [trl/cli/commands/training.py](trl/cli/commands/training.py)
- [trl/cli/commands/vllm_serve.py](trl/cli/commands/vllm_serve.py)
- [trl/cli/main.py](trl/cli/main.py)

</details>



The TRL Command Line Interface (CLI) provides a streamlined entry point for fine-tuning large language models using supervised learning, preference optimization, and reinforcement learning techniques without requiring custom python driver scripts [docs/source/clis.md:1-3](). The CLI abstracts model loading, data collation, distributed infrastructure configuration via Hugging Face Accelerate, and hyperparameter parsing through YAML configuration files [docs/source/clis.md:1-3, 91-92, 190-192]().

For detailed breakdowns of per-algorithm arguments, configuration merging, and script internals, see [CLI Training Commands](#10.1). For details on agent integration and discoverable training capabilities, see [Agent Skills System](#10.2).

## CLI Command Registry and Architecture

The CLI entrypoint is managed by `trl/cli/main.py`, which initializes the root parser and delegates execution to individual `Command` implementations defined in `trl/cli/commands/` [trl/cli/main.py:22-47](). Subcommands include training routines (`sft`, `dpo`, `grpo`, `kto`, `rloo`, `reward`, `distillation`), utility wrappers (`env`, `vllm-serve`), and accelerate-backed launchers [docs/source/clis.md:5-22](), [trl/cli/commands/__init__.py:21-33]().

```mermaid
graph TB
    subgraph "CLI Entrypoint"
        Main["trl/cli/main.py::main()"]
    end

    subgraph "Command Registry trl/cli/commands/"
        BaseCmd["Command (trl/cli/commands/base.py)"]
        TrainCmd["TrainingCommand\n(trl/cli/commands/training.py)"]
        EnvCmd["EnvCommand\n(trl/cli/commands/env.py)"]
        VllmCmd["VllmServeCommand\n(trl/cli/commands/vllm_serve.py)"]
    end

    subgraph "Execution Layer"
        Launcher["trl/cli/accelerate_launcher.py\nlaunch_training_script()"]
        Scripts["trl/scripts/*.py"]
    end

    Main --> BaseCmd
    BaseCmd --> TrainCmd
    BaseCmd --> EnvCmd
    BaseCmd --> VllmCmd
    TrainCmd --> Launcher
    Launcher --> Scripts
```

| Command | Backing Script / Module | Associated Trainer / Action | Purpose |
|---------|-------------------------|-----------------------------|---------|
| `trl sft` | `trl/scripts/sft.py` | `SFTTrainer` | Supervised fine-tuning on text or conversational data [docs/source/clis.md:17]() |
| `trl dpo` | `trl/scripts/dpo.py` | `DPOTrainer` | Direct Preference Optimization with preference pairs [docs/source/clis.md:12]() |
| `trl grpo` | `trl/scripts/grpo.py` | `GRPOTrainer` | Group Relative Policy Optimization for online RL [docs/source/clis.md:13]() |
| `trl kto` | `trl/scripts/kto.py` | `KTOTrainer` | Kahneman-Tversky Optimization with unpaired preferences [docs/source/clis.md:14]() |
| `trl rloo` | `trl/scripts/rloo.py` | `RLOOTrainer` | REINFORCE Leave-One-Out online RL [docs/source/clis.md:16]() |
| `trl reward` | `trl/scripts/reward.py` | `RewardTrainer` | Train outcome-supervised reward models [docs/source/clis.md:15]() |
| `trl distillation` | `trl/scripts/distillation.py` | `DistillationTrainer` | On-policy knowledge distillation [docs/source/clis.md:11]() |
| `trl vllm-serve` | `trl/scripts/vllm_serve.py` | — | Start a vLLM server for generation acceleration [docs/source/clis.md:22]() |
| `trl env` | `trl/scripts/env.py` | — | Print environment and dependency info for bug reports [docs/source/clis.md:21]() |

Sources: [trl/cli/main.py:22-47](), [trl/cli/commands/__init__.py:21-33](), [docs/source/clis.md:5-22]()

## Accelerate and Launch Configuration

Training commands automatically wrap execution inside Hugging Face Accelerate using `TrainingCommand.run()` and `launch_training_script()` [trl/cli/commands/training.py:51-72](), [trl/cli/accelerate_launcher.py:22-47](). This allows users to pass standard Accelerate arguments (such as `--num_processes`, `--mixed_precision`, or multi-node parameters) directly to the `trl` invocation [docs/source/clis.md:190-194]().

Additionally, TRL supports resolving pre-defined accelerate configurations or custom YAML paths via the `--accelerate_config` flag [trl/accelerate_config.py:19-47]().

```bash
trl sft \
  --model_name_or_path Qwen/Qwen2.5-0.5B \
  --dataset_name stanfordnlp/imdb \
  --num_processes 4 \
  --accelerate_config multi_gpu
```

Sources: [trl/cli/commands/training.py:51-72](), [trl/cli/accelerate_launcher.py:22-47](), [trl/accelerate_config.py:19-47](), [docs/source/clis.md:190-204]()

## Argument Parsing and Configuration System

TRL training scripts rely on `TrlParser` to parse arguments across multiple sources: command-line flags, YAML configuration files passed via `--config`, and environment variables [docs/source/clis.md:89-106](). Arguments are structured into typed dataclass bundles representing script options, model configurations, and trainer hyperparameters [docs/source/clis.md:89-106]().

```mermaid
graph LR
    subgraph "Input Sources"
        CLI["Command Line Arguments"]
        YAML["YAML Config (--config)"]
    end

    subgraph "Parsing Engine"
        Parser["TrlParser\nparse_args_and_config()"]
    end

    subgraph "Dataclass Bundles"
        ScriptArgs["ScriptArguments\n(dataset, formatting)"]
        TrainerConfig["TrainingArguments / *Config\n(learning_rate, batch_size)"]
        ModelConfig["ModelConfig\n(model_name_or_path, dtype)"]
        DatasetMix["DatasetMixtureConfig\n(mixture lists, streaming)"]
    end

    CLI --> Parser
    YAML --> Parser
    Parser --> ScriptArgs
    Parser --> TrainerConfig
    Parser --> ModelConfig
    Parser --> DatasetMix
```

Sources: [trl/cli/commands/training.py:51-64](), [docs/source/clis.md:89-106]()

## Related Child Documentation

- For deep dives into specific subcommand parameters, script implementation under `trl/scripts/`, dataset mixture configs, and YAML schemas, see [CLI Training Commands](#10.1).
- For details on how AI agents discover and invoke CLI tools via `.agents/` and `SKILL.md`, see [Agent Skills System](#10.2).

Sources: [docs/source/clis.md:1-22]()

---

