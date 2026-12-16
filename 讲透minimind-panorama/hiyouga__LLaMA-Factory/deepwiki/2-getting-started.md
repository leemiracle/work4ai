<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LLaMA-Factory · page 2 Getting Started · fetched 2026-11-26 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [pyproject.toml](pyproject.toml)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [tests/data/test_collator.py](tests/data/test_collator.py)
- [tests/version.txt](tests/version.txt)

</details>



This page is a landing page for new users of LLaMA Factory. It covers the minimum you need to know to install the framework, run your first fine-tuning job, and understand how configuration flows through the system. Detailed treatment of each topic is in the child pages: installation options are in [Installation](#2.1), a full walkthrough with annotated YAML is in [Quick Start Guide](#2.2), and the argument system is documented in [Configuration Overview](#2.3). For a conceptual map of the subsystems, see [System Architecture](#1.1).

---

## What You Can Do with LLaMA Factory

LLaMA Factory provides a single CLI tool — `llamafactory-cli` — that drives every major workflow:

| Workflow | Command | Entry Point |
|---|---|---|
| Fine-tuning (SFT, DPO, PPO, KTO, RM, PT) | `llamafactory-cli train` | `src/llamafactory/train/tuner.py` |
| Interactive chat with a model | `llamafactory-cli chat` | `src/llamafactory/chat/chat_model.py` |
| OpenAI-compatible HTTP API | `llamafactory-cli api` | `src/llamafactory/api/app.py` |
| Merge / export adapters | `llamafactory-cli export` | `src/llamafactory/train/tuner.py` |
| Gradio Web UI (LlamaBoard) | `llamafactory-cli webui` | `src/llamafactory/webui/engine.py` |
| Print environment info | `llamafactory-cli env` | `src/llamafactory/extras/env.py` |

All commands accept configuration through YAML files, JSON files, or CLI flags. The `src/llamafactory/hparams/parser.py` module is responsible for reading and validating all arguments before any command runs.

Sources: [pyproject.toml:78-80](), [src/llamafactory/extras/env.py:25-103]()

---

## Prerequisites

### Software

| Package | Minimum | Recommended |
|---|---|---|
| Python | 3.11 | 3.12 |
| PyTorch | 2.4.0 | 2.6.0 |
| torchvision | 0.19.0 | 0.21.0 |
| transformers | 4.45.0 | 4.49.0 |
| datasets | 2.16.0 | 3.2.0 |
| accelerate | 1.3.0 | 1.11.0 |
| peft | 0.14.0 | 0.18.1 |
| trl | 0.18.0 | 0.24.0 |

Optional packages unlock specific features:

| Package | Feature |
|---|---|
| `flash-attn >= 2.5.6` | FlashAttention-2 (`AttentionFunction.FA2`) |
| `bitsandbytes >= 0.39.0` | QLoRA quantization |
| `deepspeed >= 0.10.0` | Multi-GPU DeepSpeed training |
| `vllm >= 0.4.3` | Fast inference (`EngineName.VLLM`) |
| `sglang >= 0.4.5` | Fast inference (`EngineName.SGLANG`) |

Sources: [pyproject.toml:38-76](), [src/llamafactory/extras/constants.py:147-159]()

### Hardware

Estimated GPU memory requirements (values are approximate):

| Method | Precision | 7B | 14B | 70B |
|---|---|---|---|---|
| Full (`bf16`/`fp16`) | 32-bit | 120 GB | 240 GB | 1200 GB |
| Full (`pure_bf16`) | 16-bit | 60 GB | 120 GB | 600 GB |
| LoRA / Freeze / GaLore | 16-bit | 16 GB | 32 GB | 160 GB |
| QLoRA | 8-bit | 10 GB | 20 GB | 80 GB |
| QLoRA | 4-bit | 6 GB | 12 GB | 48 GB |

Sources: [README.md:107-109]()

---

## Installation

There are three standard installation paths.

**From source (recommended for development):**
```bash
git clone --depth 1 https://github.com/hiyouga/LLaMA-Factory.git
cd LLaMA-Factory
pip install -e .[metrics]
```

**Using the pre-built Docker image (CUDA):**
```bash
docker run -it --rm --gpus=all --ipc=host hiyouga/llamafactory:latest
```

**Using Docker Compose (CUDA):**
```bash
cd docker/docker-cuda/
docker compose up -d
docker compose exec llamafactory bash
```

NPU and ROCm variants are also available. See [Installation](#2.1) for the full set of options, platform-specific instructions (Windows, Ascend NPU, AMD ROCm), and optional dependency groups.

Sources: [README.md:88-92](), [.github/workflows/tests.yml:67-72]()

---

## Three-Command Quick Start

The following three commands fine-tune, run inference on, and export a model using LoRA:

```bash
# 1. Fine-tune with LoRA SFT
llamafactory-cli train examples/train_lora/llama3_lora_sft.yaml

# 2. Chat interactively using the adapter
llamafactory-cli chat examples/inference/llama3_lora_sft.yaml

# 3. Merge adapter into the base model and export
llamafactory-cli export examples/merge_lora/llama3_lora_sft.yaml
```

Each command takes a YAML file as its sole argument. The YAML file contains all configuration for the run. See [Quick Start Guide](#2.2) for a full walkthrough with annotated YAML examples.

Sources: [README.md:90-91]()

---

## How a Command Flows Through the Code

The diagram below maps each CLI sub-command to the code it invokes.

**Diagram: CLI Command → Code Path**

```mermaid
flowchart TD
    CLI["llamafactory-cli\n(src/llamafactory/cli.py)"]

    CLI --> train["train"]
    CLI --> chat["chat"]
    CLI --> api["api"]
    CLI --> export["export"]
    CLI --> webui["webui"]
    CLI --> env["env"]

    train --> parser1["get_train_args()\nsrc/llamafactory/hparams/parser.py"]
    chat --> parser2["get_infer_args()\nsrc/llamafactory/hparams/parser.py"]
    api --> parser3["get_infer_args()\nsrc/llamafactory/hparams/parser.py"]
    export --> parser4["get_infer_args()\nsrc/llamafactory/hparams/parser.py"]

    parser1 --> tuner["run_exp()\nsrc/llamafactory/train/tuner.py"]
    parser2 --> chatmodel["ChatModel\nsrc/llamafactory/chat/chat_model.py"]
    parser3 --> apiapp["create_app()\nsrc/llamafactory/api/app.py"]
    parser4 --> exportfn["export_model()\nsrc/llamafactory/train/tuner.py"]

    webui --> engine["Engine\nsrc/llamafactory/webui/engine.py"]
    env --> printenv["print_env()\nsrc/llamafactory/extras/env.py"]
```

Sources: [src/llamafactory/extras/env.py:25-103](), [pyproject.toml:78-80]()

---

## Argument Parsing and Configuration

All configuration — whether read from a YAML file, JSON file, or CLI flags — is parsed in `src/llamafactory/hparams/parser.py`. The parsing logic handles the distribution of arguments into typed dataclasses.

**Diagram: Parser Functions → Argument Dataclasses**

```mermaid
flowchart LR
    get_train_args["get_train_args()"] --> MA["ModelArguments"]
    get_train_args --> DA["DataArguments"]
    get_train_args --> TA["TrainingArguments"]
    get_train_args --> FA["FinetuningArguments"]
    get_train_args --> GA["GeneratingArguments"]

    get_infer_args["get_infer_args()"] --> MA2["ModelArguments"]
    get_infer_args --> DA2["DataArguments"]
    get_infer_args --> FA2["FinetuningArguments"]
    get_infer_args --> GA2["GeneratingArguments"]

    get_eval_args["get_eval_args()"] --> MA3["ModelArguments"]
    get_eval_args --> DA3["DataArguments"]
    get_eval_args --> EA["EvaluationArguments"]
    get_eval_args --> FA3["FinetuningArguments"]
```

Sources: [tests/data/test_collator.py:37-38](), [src/llamafactory/data/processor/supervised.py:66-67]()

The main argument groups and what they control:

| Dataclass | Controls |
|---|---|
| `ModelArguments` | Model path, quantization, adapter paths, attention implementation |
| `DataArguments` | Dataset names, cutoff length, packing, template |
| `TrainingArguments` | Output dir, batch size, learning rate, DeepSpeed config |
| `FinetuningArguments` | Training stage (`sft`/`dpo`/`ppo`/etc.), LoRA rank/alpha, optimizer choice |
| `GeneratingArguments` | Inference generation parameters (temperature, top-p, max new tokens) |

For a full field-by-field reference, see [Argument Classes](#4.1). For how to write YAML configs, see [YAML Configuration Files](#4.2).

---

## Minimal YAML Configuration Example

A working LoRA SFT YAML looks like:

```yaml
model_name_or_path: meta-llama/Llama-3-8B-Instruct
template: llama3

dataset: identity,alpaca_en_demo
finetuning_type: lora
lora_target: all

output_dir: saves/llama3-8b/lora/sft
logging_steps: 10
save_steps: 500
num_train_epochs: 3.0
per_device_train_batch_size: 2
gradient_accumulation_steps: 4
learning_rate: 1.0e-4
bf16: true
```

Key fields:
- `model_name_or_path` — Model ID or local path.
- `template` — Chat template name (e.g., `llama3`, `qwen`). See [Template System](#5.3).
- `dataset` — Names registered in `data/dataset_info.json`. See [Dataset Configuration](#5.1).
- `finetuning_type` — One of `full`, `freeze`, `lora`, `oft`.
- `output_dir` — Where checkpoints and the final model are written.

Sources: [src/llamafactory/extras/constants.py:93-132](), [src/llamafactory/data/template.py:41-58]()

---

## Alternative Interfaces

Beyond the CLI, LLaMA Factory supports two additional interaction modes:

**Web UI (LlamaBoard):**
```bash
llamafactory-cli webui
```
This launches a Gradio interface. It drives training by constructing a YAML and calling the training logic. See [Web UI (LlamaBoard)](#9) for details.

**OpenAI-style HTTP API with vLLM:**
```bash
llamafactory-cli api examples/inference/llama3.yaml infer_backend=vllm
```
The API server is documented in [OpenAI-style API](#8.3).

**Model Hub Alternatives:**

If Hugging Face is inaccessible, you can redirect downloads to ModelScope or OpenMind:

```bash
export USE_MODELSCOPE_HUB=1   # use ModelScope
export USE_OPENMIND_HUB=1     # use OpenMind
```

Sources: [README.md:93-97](), [src/llamafactory/extras/constants.py:161-165]()

---

## Next Steps

| Goal | Page |
|---|---|
| Full installation options, Docker, NPU/ROCm | [Installation](#2.1) |
| End-to-end walkthrough with annotated YAML | [Quick Start Guide](#2.2) |
| All argument fields and precedence rules | [Configuration Overview](#2.3) |
| Dataset formats and `dataset_info.json` | [Dataset Configuration](#5.1) |
| LoRA, QLoRA, and adapter configuration | [Adapter System](#6.3) |
| SFT, DPO, PPO, KTO training stages | [Training Methods and Stages](#7.1) |
| Deploying with Docker | [Docker Deployment](#10.1) |

---

