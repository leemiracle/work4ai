# Page: Introduction to XTuner

# Introduction to XTuner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/assets/images/benchmark/benchmark.png](docs/assets/images/benchmark/benchmark.png)
- [docs/assets/images/benchmark/structure.png](docs/assets/images/benchmark/structure.png)
- [docs/zh_cn/.readthedocs.yaml](docs/zh_cn/.readthedocs.yaml)
- [docs/zh_cn/api/config.rst](docs/zh_cn/api/config.rst)
- [docs/zh_cn/api/loss_ctx.rst](docs/zh_cn/api/loss_ctx.rst)
- [docs/zh_cn/api/rl_config.rst](docs/zh_cn/api/rl_config.rst)
- [docs/zh_cn/api/rl_trainer.rst](docs/zh_cn/api/rl_trainer.rst)
- [docs/zh_cn/api/trainer.rst](docs/zh_cn/api/trainer.rst)
- [docs/zh_cn/index.rst](docs/zh_cn/index.rst)
- [requirements.txt](requirements.txt)
- [requirements/deepspeed.txt](requirements/deepspeed.txt)
- [requirements/modelscope.txt](requirements/modelscope.txt)
- [requirements/runtime.txt](requirements/runtime.txt)
- [xtuner/configs/cohere/README.md](xtuner/configs/cohere/README.md)
- [xtuner/configs/cohere/cohere_104b/cohere_100b_128k_sp32.py](xtuner/configs/cohere/cohere_104b/cohere_100b_128k_sp32.py)
- [xtuner/configs/mixtral/README.md](xtuner/configs/mixtral/README.md)
- [xtuner/model/modules/dispatch/internlm3.py](xtuner/model/modules/dispatch/internlm3.py)
- [xtuner/model/modules/dispatch/triton_kernels/__init__.py](xtuner/model/modules/dispatch/triton_kernels/__init__.py)
- [xtuner/model/modules/dispatch/triton_kernels/layer_norm.py](xtuner/model/modules/dispatch/triton_kernels/layer_norm.py)
- [xtuner/utils/templates.py](xtuner/utils/templates.py)
- [xtuner/version.py](xtuner/version.py)

</details>



XTuner V1 is a next-generation LLM training engine specifically designed for ultra-large-scale Mixture-of-Experts (MoE) models and advanced model architectures [README.md:36-38](). This page provides a high-level overview of XTuner V1's core features, design philosophy, and system architecture, serving as the parent guide to the detailed child documentation.

Sources: [README.md:36-38]()

## Core Features and Design Philosophy

XTuner V1 is built around three core design principles that differentiate it from traditional training frameworks:

- **Dropless Training**: Train 200B-scale MoE models without expert parallelism, or 600B models with minimal intra-node expert parallelism, ensuring no tokens are discarded during routing [README.md:41-44]().
- **Long Sequence Support**: Memory-efficient designs enabling 200B MoE models to train on 64k sequence lengths without sequence parallelism, alongside full support for DeepSpeed Ulysses sequence parallelism [README.md:46-50]().
- **Superior Efficiency**: Supports models up to 1T parameters, achieving FSDP throughput that surpasses traditional 3D parallel schemes for MoE models above 200B scale, with optimized Ascend NPU performance [README.md:52-56]().

Sources: [README.md:41-56]()

## Architecture Overview

XTuner V1 implements a clean separation across orchestration, engine, and model tiers to maintain modularity and high performance.

Title: XTuner V1 High-Level Architecture
```mermaid
graph TB
    subgraph "Orchestration"
        Trainer["Trainer"]
        RLTrainer["RLTrainer"]
    end
    
    subgraph "Engine"
        TrainEngine["TrainEngine"]
    end
    
    subgraph "Model"
        BaseModel["BaseModel"]
    end
    
    Trainer --> TrainEngine
    RLTrainer --> TrainEngine
    TrainEngine --> BaseModel
```
Sources: [README.md:36-61]()

## Child Pages Overview

For comprehensive guidance and technical details, please refer to the child pages:

- **Getting Started and Installation**: Covers installation via pip, Docker, GroupedGEMM, AdaptiveGEMM, and `flash-attn`, GPU/NPU environment setup, and initial SFT/GRPO runs. For details, see [Getting Started and Installation](#1.1).
- **Example Configurations and Recipes**: Details the `examples/` directory (`v1/config` for RL and SFT, launchers in `v1/scripts`, demo data, and `recipe/` for trace tooling and on-policy distillation). For details, see [Example Configurations and Recipes](#1.2).
- **Documentation Site and Developer Tooling**: Explains the Sphinx documentation site (`docs/`), developer tooling (.claude skills and rules), and maintainer utilities in `.dev_scripts`. For details, see [Documentation Site and Developer Tooling](#1.3).

Sources: [README.md:36-61](), [docs/zh_cn/index.rst:31-72]()

---

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-inner.yml](.github/workflows/docker-inner.yml)
- [Dockerfile](Dockerfile)
- [docs/assets/images/benchmark/benchmark.png](docs/assets/images/benchmark/benchmark.png)
- [docs/assets/images/benchmark/structure.png](docs/assets/images/benchmark/structure.png)
- [docs/zh_cn/.readthedocs.yaml](docs/zh_cn/.readthedocs.yaml)
- [docs/zh_cn/api/config.rst](docs/zh_cn/api/config.rst)
- [docs/zh_cn/api/loss_ctx.rst](docs/zh_cn/api/loss_ctx.rst)
- [docs/zh_cn/api/rl_config.rst](docs/zh_cn/api/rl_config.rst)
- [docs/zh_cn/api/rl_trainer.rst](docs/zh_cn/api/rl_trainer.rst)
- [docs/zh_cn/api/trainer.rst](docs/zh_cn/api/trainer.rst)
- [docs/zh_cn/get_started/index.rst](docs/zh_cn/get_started/index.rst)
- [docs/zh_cn/get_started/installation.md](docs/zh_cn/get_started/installation.md)
- [docs/zh_cn/get_started/sft.md](docs/zh_cn/get_started/sft.md)
- [docs/zh_cn/index.rst](docs/zh_cn/index.rst)
- [docs/zh_cn/pretrain_sft/tutorial/chat_template.md](docs/zh_cn/pretrain_sft/tutorial/chat_template.md)
- [docs/zh_cn/pretrain_sft/tutorial/index.rst](docs/zh_cn/pretrain_sft/tutorial/index.rst)
- [image_build.sh](image_build.sh)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/modelscope.txt](requirements/modelscope.txt)
- [requirements/rl.txt](requirements/rl.txt)
- [tests/ops/test_cute_dsl_indexer_topk.py](tests/ops/test_cute_dsl_indexer_topk.py)
- [tests/resource/openai_sft.jsonl](tests/resource/openai_sft.jsonl)
- [xtuner/v1/ops/moe/cuda/group_gemm_cutlass.py](xtuner/v1/ops/moe/cuda/group_gemm_cutlass.py)
- [xtuner/v1/ops/moe/cuda/permute_unpermute.py](xtuner/v1/ops/moe/cuda/permute_unpermute.py)
- [xtuner/v1/ops/sparse_mla/cute_dsl_indexer_topk.py](xtuner/v1/ops/sparse_mla/cute_dsl_indexer_topk.py)

</details>



This page covers the complete installation and setup guide for XTuner V1, detailing environment prerequisites, package installation options (`pip`, Docker), compilation of advanced GPU kernels (`GroupedGEMM`, `AdaptiveGEMM`, `flash-attn`), device setup (GPU/NPU), and executing your first Supervised Fine-Tuning (SFT) and Reinforcement Learning (RL) runs via the command-line interface.

---

## Environment Requirements

XTuner V1 requires modern hardware accelerators and compatible software libraries:
* **Operating System**: Linux-based systems with CUDA or Ascend NPU drivers. For NVIDIA devices, driver version `>= 550.127.08` is recommended [docs/zh_cn/get_started/installation.md:7-7]().
* **Python**: Version `>= 3.10` [pyproject.toml:10-10]().
* **PyTorch**: Version `>= 2.6.0` [pyproject.toml:40-40](). Specific experimental models (e.g., `gpt-oss`) require `torch >= 2.8` [docs/zh_cn/get_started/installation.md:19-19]().

### Sources:
* [docs/zh_cn/get_started/installation.md:7-20]()
* [pyproject.toml:10-40]()

---

## Installation Guide

XTuner can be installed directly from source via `pip` or compiled within containerized environments.

### 1. Basic Installation (SFT & Pretrain)
Clone the repository and install XTuner in editable mode along with its core dependencies specified in [pyproject.toml:25-58]():
```bash
git clone https://github.com/InternLM/xtuner.git
cd xtuner
pip install -e .
```
[docs/zh_cn/get_started/installation.md:11-17]()

### 2. Specialized MoE and FP8 Kernels
To train Mixture-of-Experts (MoE) models and FP8 quantized variants, compile and install the custom CUDA backend extension packages:
* **GroupedGEMM**: Required for efficient permuted token batched GEMM computations [docs/zh_cn/get_started/installation.md:21-27]() (implemented via custom ops in [xtuner/v1/ops/moe/cuda/permute_unpermute.py:18-36]()).
* **AdaptiveGEMM**: Required alongside GroupedGEMM for **FP8 MoE** training [docs/zh_cn/get_started/installation.md:29-34]().

```bash
pip install git+https://github.com/InternLM/GroupedGEMM.gith@main
pip install git+https://github.com/InternLM/AdaptiveGEMM.git@main
```
[docs/zh_cn/get_started/installation.md:23-34]()

### 3. Reinforcement Learning (RL) Dependencies
For on-policy reinforcement learning workflows (e.g., GRPO), install the optional RL package group which pulls in Ray, FastAPI, and related verification tools [pyproject.toml:71-80]():
```bash
pip install -e '.[rl]'
```
[docs/zh_cn/get_started/installation.md:47-52]()

### Sources:
* [docs/zh_cn/get_started/installation.md:11-52]()
* [pyproject.toml:25-80]()
* [xtuner/v1/ops/moe/cuda/permute_unpermute.py:18-36]()

---

## Docker Setup and Multi-Stage Build Pipeline

For production or isolated cluster environments, XTuner provides a multi-stage `Dockerfile` [Dockerfile:1-195]() orchestrated by `image_build.sh` [image_build.sh:1-61]() to compile complex extensions (`flash-attn`, `GroupedGEMM`, `AdaptiveGEMM`, `DeepEP`, and `DeepGEMM`) without dependency conflicts.

### Natural Language to Code Entity Space: Docker Build Flow

The diagram below bridges the deployment container stages to their concrete code entities and build scripts.

```mermaid
graph TD
    subgraph "Build Script Space (image_build.sh)"
        BS1["image_build.sh"] -->|"Sets variables"| BA1["BASE_IMAGE (nvcr.io/nvidia/pytorch:25.03-py3)"]
        BS1 -->|"URL configs"| BA2["GROUP_GEMM_URL & ADAPTIVE_GEMM_URL"]
    end

    subgraph "Container Image Space (Dockerfile)"
        BA1 --> D1["FROM setup_env (Dockerfile:6)"]
        BA2 --> D2["FROM grouped_gemm (Dockerfile:91)"]
        BA2 --> D3["FROM adaptive_gemm (Dockerfile:74)"]
        
        D1 --> D4["FROM flash_attn (Dockerfile:52)"]
        D4 --> D5["FROM deep_ep (Dockerfile:125)"]
        
        D2 & D3 & D5 --> D6["FROM xtuner_dev (Dockerfile:180)"]
    end

    subgraph "Code Entity Target Space"
        D6 --> CE1["xtuner.v1.ops.moe.cuda.permute_unpermute._permute"]
        D6 --> CE2["xtuner.v1.ops.moe.cuda.group_gemm_cutlass"]
    end
```

### Sources:
* [Dockerfile:1-195]()
* [image_build.sh:1-61]()
* [xtuner/v1/ops/moe/cuda/permute_unpermute.py:18-36]()

---

## Running Your First SFT and GRPO Training Jobs via CLI

XTuner V1 provides unified command-line interfaces under `xtuner/v1/train/cli/` to launch distributed training jobs.

### Supervised Fine-Tuning (SFT) Execution
Verify your installation by running a small-scale Qwen3 fine-tuning task using `torchrun` and `xtuner/v1/train/cli/sft.py`:

```bash
torchrun xtuner/v1/train/cli/sft.py \
    --model-cfg examples/v1/config/sft_qwen3_tiny.py \
    --chat_template qwen3 \
    --dataset tests/resource/openai_sft.jsonl
```
[docs/zh_cn/get_started/installation.md:67-72]()

### Training Workflow and Code Interaction

The execution sequence from CLI invocation to the underlying training loop and attention dispatcher is illustrated below.

```mermaid
sequenceDiagram
    participant User as CLI (sft.py)
    participant Engine as Trainer / TrainEngine
    participant Data as SequenceContext
    participant Ops as FlashAttention Dispatcher

    User->>Engine: torchrun sft.py --model-cfg sft_qwen3_tiny.py
    Engine->>Data: Load jsonl dataset & tokenize into SequenceContext
    Data-->>Engine: Batched tensor inputs & attention metadata
    Engine->>Ops: Dispatch forward pass (e.g. varlen attention)
    Ops-->>Engine: Return loss and gradients
    Engine-->>User: Log step metrics (tgs, loss, max_memory)
```

### Sources:
* [docs/zh_cn/get_started/installation.md:67-92]()
* [docs/zh_cn/get_started/sft.md:64-94]()

---

## Summary of Device Support and Optimizations

| Component | NVIDIA GPU (CUDA) | Ascend NPU |
| :--- | :--- | :--- |
| **Flash Attention** | `gpu_flash_varlen_attn_v3` / `flash-attn-3` | `npu_flash_varlen_attn` |
| **MoE Permutation** | `PermuteMoE_topK` ([xtuner/v1/ops/moe/cuda/permute_unpermute.py:92]()) | Custom NPU Kernels |
| **FP8 Training** | Supported via `AdaptiveGEMM` & `DeepGEMM` | Experimental |

### Sources:
* [docs/zh_cn/get_started/installation.md:36-52]()
* [xtuner/v1/ops/moe/cuda/permute_unpermute.py:92-145]()

---

# Page: Example Configurations and Recipes

# Example Configurations and Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autotest/config/rl_qwen3_30B_gsm8k_grpo.py](autotest/config/rl_qwen3_30B_gsm8k_grpo.py)
- [examples/demo_data/multi_turn_1/README.md](examples/demo_data/multi_turn_1/README.md)
- [examples/demo_data/multi_turn_1/config.py](examples/demo_data/multi_turn_1/config.py)
- [examples/demo_data/multi_turn_2/README.md](examples/demo_data/multi_turn_2/README.md)
- [examples/demo_data/multi_turn_2/config.py](examples/demo_data/multi_turn_2/config.py)
- [examples/demo_data/pretrain/README.md](examples/demo_data/pretrain/README.md)
- [examples/demo_data/pretrain/config.py](examples/demo_data/pretrain/config.py)
- [examples/demo_data/single_turn/README.md](examples/demo_data/single_turn/README.md)
- [examples/demo_data/single_turn/config.py](examples/demo_data/single_turn/config.py)
- [examples/v1/config/rl_dapo_math.py](examples/v1/config/rl_dapo_math.py)
- [examples/v1/config/rl_dapo_math_async.py](examples/v1/config/rl_dapo_math_async.py)
- [examples/v1/config/rl_dapo_math_async_filter.py](examples/v1/config/rl_dapo_math_async_filter.py)
- [examples/v1/config/rl_grpo_geo3k_judge.py](examples/v1/config/rl_grpo_geo3k_judge.py)
- [examples/v1/config/rl_grpo_gsm8k_async.py](examples/v1/config/rl_grpo_gsm8k_async.py)
- [examples/v1/config/rl_grpo_gsm8k_judge.py](examples/v1/config/rl_grpo_gsm8k_judge.py)
- [examples/v1/config/rl_grpo_gsm8k_with_tool.py](examples/v1/config/rl_grpo_gsm8k_with_tool.py)
- [examples/v1/config/rl_multi_task_gsm8k_dapo_math.py](examples/v1/config/rl_multi_task_gsm8k_dapo_math.py)
- [examples/v1/config/rl_qwen3_30B_grpo_npu.py](examples/v1/config/rl_qwen3_30B_grpo_npu.py)
- [examples/v1/config/rl_qwen3p5_vl_35B_grpo_mixdata.py](examples/v1/config/rl_qwen3p5_vl_35B_grpo_mixdata.py)
- [examples/v1/config/sft_glm53.py](examples/v1/config/sft_glm53.py)
- [examples/v1/config/sft_glm53_vl.py](examples/v1/config/sft_glm53_vl.py)
- [examples/v1/scripts/run_rl.sh](examples/v1/scripts/run_rl.sh)
- [examples/v1/scripts/run_rl_deterministic.sh](examples/v1/scripts/run_rl_deterministic.sh)
- [examples/v1/scripts/run_rl_submit.sh](examples/v1/scripts/run_rl_submit.sh)
- [examples/v1/scripts/run_rl_submit_npu.sh](examples/v1/scripts/run_rl_submit_npu.sh)
- [examples/v1/scripts/sft_glm53_tiny.sh](examples/v1/scripts/sft_glm53_tiny.sh)
- [examples/v1/scripts/sft_glm53_vl_tiny.sh](examples/v1/scripts/sft_glm53_vl_tiny.sh)
- [recipe/verl_agent/__init__.py](recipe/verl_agent/__init__.py)
- [recipe/verl_agent/common/__init__.py](recipe/verl_agent/common/__init__.py)
- [recipe/verl_agent/common/agent_loop_verl_tool.py](recipe/verl_agent/common/agent_loop_verl_tool.py)
- [recipe/verl_agent/gsm8k_tool_example/gsm8k_tool_grpo_config.py](recipe/verl_agent/gsm8k_tool_example/gsm8k_tool_grpo_config.py)
- [recipe/verl_agent/gsm8k_tool_example/tool_config/gsm8k_tool_config.yaml](recipe/verl_agent/gsm8k_tool_example/tool_config/gsm8k_tool_config.yaml)
- [recipe/verl_agent/sandbox_example/__init__.py](recipe/verl_agent/sandbox_example/__init__.py)
- [recipe/verl_agent/sandbox_example/sandbox.py](recipe/verl_agent/sandbox_example/sandbox.py)
- [recipe/verl_agent/sandbox_example/sandbox_grpo_config.py](recipe/verl_agent/sandbox_example/sandbox_grpo_config.py)
- [recipe/verl_agent/sandbox_example/test_verl_tool_agent_loop.py](recipe/verl_agent/sandbox_example/test_verl_tool_agent_loop.py)
- [tests/model/test_glm53_checkpoint_parity.py](tests/model/test_glm53_checkpoint_parity.py)
- [tests/model/test_glm53_compose.py](tests/model/test_glm53_compose.py)
- [tests/model/test_glm53_mtp_local_future_embeddings.py](tests/model/test_glm53_mtp_local_future_embeddings.py)
- [tests/model/test_glm53_projection_precision.py](tests/model/test_glm53_projection_precision.py)
- [tests/model/test_glm53_shared_mtp_depth.py](tests/model/test_glm53_shared_mtp_depth.py)
- [tests/model/test_glm53_text_moe.py](tests/model/test_glm53_text_moe.py)
- [tests/model/test_logits_metrics.py](tests/model/test_logits_metrics.py)
- [tests/rl/test_rl_colocate_trainer_integration.py](tests/rl/test_rl_colocate_trainer_integration.py)
- [xtuner/configs/internlm/internlm2_7b/internlm2_7b_qlora_json_e3.py](xtuner/configs/internlm/internlm2_7b/internlm2_7b_qlora_json_e3.py)
- [xtuner/configs/internlm/internlm_7b/internlm_7b_qlora_json_e3.py](xtuner/configs/internlm/internlm_7b/internlm_7b_qlora_json_e3.py)
- [xtuner/v1/train/cli/rl.py](xtuner/v1/train/cli/rl.py)
- [xtuner/v1/utils/track_rl_mem.py](xtuner/v1/utils/track_rl_mem.py)

</details>



This page documents the `examples/` and `recipe/` directories in the XTuner V1 codebase. These directories provide a comprehensive set of templates for Supervised Fine-Tuning (SFT), Reinforcement Learning (RL), and advanced tool-augmented agent training.

## 1. Examples Directory Structure

The `examples/` directory is organized into configuration templates, execution scripts, and sample data to facilitate rapid deployment of training jobs.

### 1.1 RL and SFT Configurations (`v1/config/`)

XTuner V1 uses Pydantic-based configuration files. The examples cover a wide range of RL algorithms and model architectures, including text and multimodal SFT configs like GLM-5.3:

| Configuration Type | Example File | Key Features |
|:---|:---|:---|
| **GRPO** | `rl_grpo_gsm8k_judge.py` | Group Relative Policy Optimization with GSM8K rule-based reward [examples/v1/config/rl_grpo_gsm8k_judge.py:1-27](). |
| **DAPO** | `rl_dapo_math.py` | Direct Alignment Policy Optimization for mathematical reasoning [examples/v1/config/rl_dapo_math.py:1-19](). |
| **Multi-Task** | `rl_multi_task_gsm8k_dapo_math.py` | Joint training on multiple RL tasks using `AgentLoopManagerConfig`. |
| **Async RL** | `rl_grpo_gsm8k_async.py` | RL with `AsyncReplayBufferConfig` and `AsyncProduceStrategyConfig` [examples/v1/config/rl_grpo_gsm8k_async.py:19-22](). |
| **Multimodal RL** | `rl_qwen3p5_vl_35B_grpo_mixdata.py` | GRPO for Vision-Language Models using `RLQwen3VLTokenizeFnConfig` [examples/v1/config/rl_qwen3p5_vl_35B_grpo_mixdata.py:9-21](). |
| **Tool-Augmented** | `rl_grpo_gsm8k_with_tool.py` | RL training with `GSM8KToolAgentLoopConfig` for multi-turn tool interaction [examples/v1/config/rl_grpo_gsm8k_with_tool.py:25-156](). |
| **SFT (Text)** | `sft_glm53.py` | GLM-5.3-Flash text Supervised Fine-Tuning supporting FSDP, EP, and Float8 tile-wise quantization [examples/v1/config/sft_glm53.py:1-145](). |
| **SFT (Multimodal)** | `sft_glm53_vl.py` | GLM-5.3-Flash VL SFT supporting image/video inputs via `Glm53BaseConfig` and `glm53_vl_sft_collator` [examples/v1/config/sft_glm53_vl.py:1-160](). |

**Sources:** `examples/v1/config/rl_grpo_gsm8k_judge.py`, `examples/v1/config/rl_dapo_math.py`, `examples/v1/config/rl_qwen3p5_vl_35B_grpo_mixdata.py`, `examples/v1/config/rl_grpo_gsm8k_async.py`, `examples/v1/config/sft_glm53.py`, `examples/v1/config/sft_glm53_vl.py`.

### 1.2 Launch Scripts (`v1/scripts/`)

Execution is managed via shell scripts that handle Ray cluster initialization, environment variable propagation, and hardware-specific optimizations.

*   **`run_rl.sh`**: Standard script for launching RL jobs. It manages `ray stop` and `ray start` commands, configures inference backends (`sglang`, `lmdeploy`, `vllm`), and sets up the `PYTHONPATH` [examples/v1/scripts/run_rl.sh:1-72]().
*   **`run_rl_submit.sh`**: Uses `ray job submit` to dispatch jobs to a remote or local Ray head node, ensuring a consistent `runtime_env` across the cluster [examples/v1/scripts/run_rl_submit.sh:123-163]().
*   **Hardware Support**: Includes specialized scripts for NPU clusters (`run_rl_submit_npu.sh`) and deterministic execution modes (`run_rl_deterministic.sh`).

**Sources:** `examples/v1/scripts/run_rl.sh`, `examples/v1/scripts/run_rl_submit.sh`.

---

## 2. Reinforcement Learning Configuration Logic

RL configurations in XTuner V1 bridge the gap between high-level algorithm definitions and low-level resource management.

### Data Flow: Config to Trainer

The following diagram illustrates how a configuration file is processed by the CLI to instantiate the training system.

**Title: Configuration Initialization Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space_(Config_File)"
        CFG["rl_grpo_gsm8k_judge.py"]
    end

    subgraph "Code_Entity_Space_(Pydantic_&_CLI)"
        CLI["xtuner/v1/train/cli/rl.py"]
        PCFG["xtuner.v1.utils.Config"]
        RLTC["RLColocateTrainerConfig"]
        TRAINER["RLColocateTrainer"]
    end

    CFG -- "CLI Argument" --> CLI
    CLI -- "Config.fromfile()" --> PCFG
    PCFG -- "trainer.build()" --> RLTC
    RLTC -- "fit()" --> TRAINER
    
    TRAINER --> REPLAY["SyncReplayBuffer"]
    TRAINER --> ROLLOUT["RolloutConfig"]
    TRAINER --> WORKER["WorkerConfig"]
    TRAINER --> ALM["AgentLoopManager"]
```
**Sources:** [xtuner/v1/train/cli/rl.py:57-63](), [examples/v1/config/rl_grpo_gsm8k_judge.py:199-210]().

### Key Components in Configs
1.  **Resources**: `AcceleratorResourcesConfig` defines GPU/NPU counts, CPUs per worker, and memory limits [examples/v1/config/rl_grpo_gsm8k_judge.py:51-56]().
2.  **Rollout**: `RolloutConfig` specifies the inference backend and tensor/expert parallelism (`tensor_parallel_size`, `expert_parallel_size`) [examples/v1/config/rl_grpo_gsm8k_judge.py:59-69]().
3.  **Loss**: `GRPOLossConfig` configures the mathematical objective, including `cliprange`, `kl_loss_coef`, and `chunk_size` for memory efficiency [examples/v1/config/rl_grpo_gsm8k_judge.py:86-101]().
4.  **Strategy**: `SyncProduceStrategyConfig` vs `AsyncProduceStrategyConfig` determines if the system waits for all rollouts before training or uses a streaming buffer [examples/v1/config/rl_dapo_math_async.py:142-147]().
5.  **Filtering**: Configurations like `rl_dapo_math_async_filter.py` implement `is_valid_sample_fn` to skip samples where all rewards in a group are identical [examples/v1/config/rl_dapo_math_async_filter.py:143-161]().

---

## 3. Recipes and Tooling

The `recipe/` directory contains advanced integrations and observability tools that extend the core training capabilities.

### 3.1 Trace Tooling (`recipe/trace/`)

XTuner implements an OpenTelemetry-based tracing system to debug RL rollout performance and latency bottlenecks.

*   **Implementation**: Instrumented via `TraceConfig` in the trainer configuration [examples/v1/config/rl_grpo_gsm8k_judge.py:188-196]().
*   **Visualization**:
    *   **Jaeger**: Used for raw span inspection and cross-process causality via `xtuner_viewer_jaeger_query_url` [examples/v1/config/rl_grpo_gsm8k_judge.py:194]().
    *   **XTuner Viewer**: A custom dashboard aggregating traces by training step and reward metadata.
*   **Setup**: The `setup_trace.sh` script automates the deployment of OTel collectors and Jaeger backends.

**Sources:** `examples/v1/config/rl_grpo_gsm8k_judge.py`, `recipe/trace/setup_trace.sh`.

### 3.2 Agent and Sandbox Integration (`recipe/verl_agent/`)

This recipe integrates XTuner with external agent frameworks and provides sandboxed execution environments for tool-use RL.

*   **`GSM8KToolAgentLoopConfig`**: Specifically designed for RL training where the reward is derived from executing a calculator or python script [examples/v1/config/rl_grpo_gsm8k_with_tool.py:152-156]().
*   **Tool Schema**: Defines JSON-based function descriptions (e.g., `calc_gsm8k_reward`) passed to the `RLTextTokenizeFnConfig` [examples/v1/config/rl_grpo_gsm8k_with_tool.py:113-133]().
*   **Multi-turn Support**: The `max_turns` parameter in `GSM8KToolAgentLoopConfig` allows for iterative reasoning and tool execution steps [examples/v1/config/rl_grpo_gsm8k_with_tool.py:153]().

---

## 4. Operational Utilities

### 4.1 RL Memory Monitoring

To prevent OOM in complex Ray clusters, XTuner provides a specialized memory monitor launched as a daemon thread in the RL CLI [xtuner/v1/train/cli/rl.py:48-55]().

**Title: RL Memory Monitoring Architecture**
```mermaid
graph LR
    subgraph "Monitor_Process"
        MON["monitor_actor_memory"]
    end
    
    subgraph "Ray_Cluster_State"
        LA["list_actors()"]
        NVML["pynvml_(Local_GPU)"]
        PROC["psutil_(CPU/RSS)"]
    end

    MON -- "Queries" --> LA
    MON -- "Collects" --> NVML
    MON -- "Collects" --> PROC
    MON -- "Writes" --> TB["TensorboardWriter"]
```
**Sources:** [xtuner/v1/utils/track_rl_mem.py:28-151](), [xtuner/v1/train/cli/rl.py:21-35]().

The monitor tracks:
*   **GPU Memory**: Per-process attribution using NVML to map memory back to specific rollout or training actors [xtuner/v1/utils/track_rl_mem.py:142-151]().
*   **Actor Distribution**: Maps Ray actors to specific physical nodes to identify resource imbalances [xtuner/v1/utils/track_rl_mem.py:59-124]().
*   **Namespace PID (Ngid)**: Correctly maps PIDs inside containers to the host system for accurate tracking [xtuner/v1/utils/track_rl_mem.py:196-210]().

**Sources:** `xtuner/v1/utils/track_rl_mem.py`, `xtuner/v1/train/cli/rl.py`.

---

# Page: Documentation Site and Developer Tooling

# Documentation Site and Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/CLAUDE.md](.claude/CLAUDE.md)
- [.claude/rules/rl_review.md](.claude/rules/rl_review.md)
- [.claude/skills/sphinx-debug/SKILL.md](.claude/skills/sphinx-debug/SKILL.md)
- [.claude/skills/xtuner-sync-supported-models/SKILL.md](.claude/skills/xtuner-sync-supported-models/SKILL.md)
- [.claude/skills/xtuner-sync-supported-models/scripts/scan_model_configs.py](.claude/skills/xtuner-sync-supported-models/scripts/scan_model_configs.py)
- [.codex/AGENTS.md](.codex/AGENTS.md)
- [.dev_scripts/dcp_to_hf.py](.dev_scripts/dcp_to_hf.py)
- [.github/edit-issue-labels.sh](.github/edit-issue-labels.sh)
- [.github/gh.sh](.github/gh.sh)
- [.github/scripts/prepare-claude-review-inputs.sh](.github/scripts/prepare-claude-review-inputs.sh)
- [.github/workflows/claude-general.yml](.github/workflows/claude-general.yml)
- [.github/workflows/claude-issue-label.yaml](.github/workflows/claude-issue-label.yaml)
- [docs/en/.readthedocs.yaml](docs/en/.readthedocs.yaml)
- [docs/en/Makefile](docs/en/Makefile)
- [docs/en/_templates/autosummary/class.rst](docs/en/_templates/autosummary/class.rst)
- [docs/en/api/rl_config.rst](docs/en/api/rl_config.rst)
- [docs/en/conf.py](docs/en/conf.py)
- [docs/en/get_started/grpo.md](docs/en/get_started/grpo.md)
- [docs/en/make.bat](docs/en/make.bat)
- [docs/en/pretrain_sft/advanced_tutorial/model.md](docs/en/pretrain_sft/advanced_tutorial/model.md)
- [docs/sphinx_patch/mock_obj.py](docs/sphinx_patch/mock_obj.py)
- [docs/zh_cn/_templates/autosummary/class.rst](docs/zh_cn/_templates/autosummary/class.rst)
- [docs/zh_cn/conf.py](docs/zh_cn/conf.py)
- [docs/zh_cn/pretrain_sft/advanced_tutorial/model.md](docs/zh_cn/pretrain_sft/advanced_tutorial/model.md)
- [docs/zh_cn/pretrain_sft/advanced_tutorial/profile.md](docs/zh_cn/pretrain_sft/advanced_tutorial/profile.md)
- [docs/zh_cn/pretrain_sft/tutorial/resume.md](docs/zh_cn/pretrain_sft/tutorial/resume.md)
- [docs/zh_cn/rl/advanced_tutorial/dataset.md](docs/zh_cn/rl/advanced_tutorial/dataset.md)

</details>



This page details the documentation infrastructure, developer tooling, and maintainer utility scripts used across the XTuner V1 codebase. It covers the Sphinx-based multi-language documentation site, the AI-assisted review pipelines and programming standards defined under `.claude/` and GitHub Actions, and core developer scripts like distributed checkpoint conversion utilities (`.dev_scripts/dcp_to_hf.py`).

---

## 1. Documentation Site Architecture and Sphinx Build System

The XTuner documentation site is powered by Sphinx and configured for multi-language support (`zh_cn` and `en`). Because building API references requires inspecting deep learning modules that rely on heavy hardware bindings (PyTorch, DeepSpeed, Ray, Flash-Attention), the documentation build system implements robust mocking strategies to allow clean doc generation without requiring full GPU environments on every build node.

### Configuration and Mocking

Both English and Chinese documentation builds share core configuration patterns defined in `docs/en/conf.py` and `docs/zh_cn/conf.py` [docs/zh_cn/conf.py:1-146]. These files configure extensions such as `sphinx.ext.autodoc`, `myst_parser` for Markdown support, and `sphinx_book_theme`. 

To prevent import errors during Sphinx autodoc introspection, `autodoc_mock_imports` mocks external libraries like `torch`, `deepspeed`, `ray`, and `transformers` [docs/zh_cn/conf.py:95-130]. Furthermore, custom patching utilities in `docs/sphinx_patch/mock_obj.py` override standard Sphinx mock objects to support advanced type hints (such as Python 3.10 union syntax `X | Y`) and handle special attributes like `__version__` and `ray.method` decorators gracefully [docs/sphinx_patch/mock_obj.py:74-132].

```mermaid
graph TD
    A["SphinxBuild"] --> B["docs/zh_cn/conf.py"]
    A --> C["docs/en/conf.py"]
    B --> D["docs/sphinx_patch/mock_obj.py"]
    C --> D
    D --> E["_MockType and _MockObject"]
    E --> F["Autodoc Introspection without GPU/CUDA Runtime"]

    subgraph "Sources"
        style A fill:none,stroke:none
    end
```
*Figure 1.1: Sphinx documentation build flow utilizing mock object patches for isolated environment builds.*

Sources: `docs/zh_cn/conf.py`, `docs/en/conf.py`, `docs/sphinx_patch/mock_obj.py`

---

## 2. AI-Assisted Developer Tooling and Claude Rules

XTuner integrates structured AI coding standards, PR review workflows, and automated issue triage via Claude Code integrations. These policies enforce strict adherence to codebase design patterns, numerical stability checks, and distributed training constraints.

### Programming Standards and Rules

Development standards are codified in `.claude/CLAUDE.md` [.claude/CLAUDE.md:1-137], establishing Python >= 3.10 requirements, Google-style docstrings, strict type annotations, and Ruff/mypy linting standards. Domain-specific evaluation guidelines for reinforcement learning under `xtuner/v1/rl` are maintained in `.claude/rules/rl_review.md` [.claude/rules/rl_review.md:1-136], which mandates rigorous checks for `ProduceBatchResult` impact, Ray actor concurrency group separation, and routed-experts object reference ownership.

### Review Automation Pipeline

GitHub Actions workflows execute automated reviews when triggered by maintainer comments (`@claude review`) [.github/workflows/claude-general.yml:1-117]. The pipeline prepares isolated review bundles using `.github/scripts/prepare-claude-review-inputs.sh` [.github/scripts/prepare-claude-review-inputs.sh:1-175], capturing PR metadata, git diffs, changed files, and discussion indices into a localized read-only state before invoking the analysis action.

```mermaid
graph TD
    A["GitHubEvent:issue_comment"] --> B["claude-general.yml"]
    B --> C[".github/scripts/prepare-claude-review-inputs.sh"]
    C --> D["pr.json"]
    C --> E["pr.diff"]
    C --> F["discussion-index.tsv"]
    D --> G["Claude Code Action Analysis"]
    E --> G
    F --> G
    G --> H[".claude/rules/rl_review.md"]
    H --> I["ProduceBatchResult and RoutedExperts Validation"]

    subgraph "Sources"
        style A fill:none,stroke:none
    end
```
*Figure 1.2: Workflow data flow from GitHub webhook triggers through review input preparation to domain-specific rule validation.*

Sources: `.github/workflows/claude-general.yml`, `.github/scripts/prepare-claude-review-inputs.sh`, `.claude/CLAUDE.md`, `.claude/rules/rl_review.md`

---

## 3. Maintainer Utilities and Model Conversion Scripts

The `.dev_scripts/` directory houses command-line utilities used by maintainers for model checkpoint management, weight conversion, and performance profiling.

### Distributed Checkpoint to HuggingFace Conversion (`dcp_to_hf.py`)

A primary maintainer utility is `.dev_scripts/dcp_to_hf.py` [.dev_scripts/dcp_to_hf.py:1-134], which converts PyTorch Distributed Checkpoint (DCP) directories into standard HuggingFace (HF) model weights. 

The script uses `cyclopts` to parse CLI arguments such as checkpoint paths and target data types (`bf16` or `fp8`) [.dev_scripts/dcp_to_hf.py:38-67]. It reads the pickled `trainer_config.bin` from the checkpoint directory to reconstruct the model configuration (`TrainerConfig`, `MoEConfig`) [.dev_scripts/dcp_to_hf.py:81-90], initializes a meta-device model instance via `model_cfg.build()` [.dev_scripts/dcp_to_hf.py:93-94], applies FSDP sharding rules (`model.fully_shard(fsdp_cfg)`) [.dev_scripts/dcp_to_hf.py:96], loads the distributed weights using PyTorch's `dcp.load()` and `get_model_state_dict()` [.dev_scripts/dcp_to_hf.py:112-122], and finally serializes the output into HuggingFace format using `model.save_hf(hf_path)` [.dev_scripts/dcp_to_hf.py:124-127].

```mermaid
graph TD
    A["CLI: dcp_to_hf.py"] --> B["TrainerConfig: trainer_config.bin"]
    B --> C["MoEConfig / TransformerConfig"]
    C --> D["model_cfg.build() on Meta Device"]
    D --> E["BaseModel.fully_shard(fsdp_cfg)"]
    E --> F["dcp.load() State Dict"]
    F --> G["set_model_state_dict()"]
    G --> H["BaseModel.save_hf(hf_path)"]

    subgraph "Sources"
        style A fill:none,stroke:none
    end
```
*Figure 1.3: Control and data flow mapping natural language CLI invocation to internal model building, FSDP sharding, and HuggingFace weight export.*

Sources: `.dev_scripts/dcp_to_hf.py`

---

# Page: Core V1 Architecture

# Core V1 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/scripts/test_sft_trainer.py](ci/scripts/test_sft_trainer.py)
- [tests/engine/test_dense_train_engine.py](tests/engine/test_dense_train_engine.py)
- [tests/engine/test_moe_train_engine.py](tests/engine/test_moe_train_engine.py)
- [tests/engine/test_moe_train_engine_float8.py](tests/engine/test_moe_train_engine_float8.py)
- [tests/model/test_moe.py](tests/model/test_moe.py)
- [tests/train/test_trainer.py](tests/train/test_trainer.py)
- [xtuner/v1/config/__init__.py](xtuner/v1/config/__init__.py)
- [xtuner/v1/engine/__init__.py](xtuner/v1/engine/__init__.py)
- [xtuner/v1/engine/train_engine.py](xtuner/v1/engine/train_engine.py)
- [xtuner/v1/loss/base_loss_ctx.py](xtuner/v1/loss/base_loss_ctx.py)
- [xtuner/v1/loss/ce_loss.py](xtuner/v1/loss/ce_loss.py)
- [xtuner/v1/model/base.py](xtuner/v1/model/base.py)
- [xtuner/v1/model/dense/dense.py](xtuner/v1/model/dense/dense.py)
- [xtuner/v1/model/moe/moe.py](xtuner/v1/model/moe/moe.py)
- [xtuner/v1/train/arguments/arguments.py](xtuner/v1/train/arguments/arguments.py)
- [xtuner/v1/train/trainer.py](xtuner/v1/train/trainer.py)

</details>



The XTuner V1 architecture is a high-performance training framework designed for large-scale language model fine-tuning. It features a clean separation between high-level orchestration, execution mechanics, and model abstractions, specifically optimized for distributed training using PyTorch FSDP, Mixture-of-Experts (MoE) architectures, and advanced sequence-parallel pipelines.

## System Design Principles

The architecture follows a three-tier system to decouple configuration, execution, and modeling:
1.  **Orchestration Layer (`Trainer`)**: Manages the high-level training lifecycle, experiment tracking, checkpointing (including asynchronous checkpointing), and data iteration.
2.  **Engine Layer (`TrainEngine`)**: Encapsulates the training step logic, micro-batch scheduling, gradient accumulation, optimizer coordination, and distributed weight sharding.
3.  **Model Layer (`BaseModel`)**: Provides a unified interface for diverse architectures (Dense, MoE, Multimodal, and specialized sparse MLA families) and handles internal module building and FSDP sharding.

```mermaid
graph TB
    subgraph "Orchestration Layer [xtuner/v1/train/]"
        Trainer["[Trainer]"]
        TrainerConfig["[TrainerConfig]"]
        ExpInfo["[ExpInfo] / [XTunerMeta]"]
    end
    
    subgraph "Engine Layer [xtuner/v1/engine/]"
        TrainEngine["[TrainEngine]"]
        ModelItem["[ModelItem]"]
        TrainStepInfo["[TrainStepInfo]"]
    end
    
    subgraph "Model Layer [xtuner/v1/model/]"
        BaseModel["[BaseModel]"]
        Dense["[Dense]"]
        MoE["[MoE]"]
        TransformerConfig["[TransformerConfig]"]
    end
    
    subgraph "Data & Loss [xtuner/v1/data_proto/]"
        SequenceContext["[SequenceContext]"]
        CELossContext["[CELossContext]"]
    end
    
    TrainerConfig --> Trainer
    Trainer --> TrainEngine
    TrainEngine --> BaseModel
    
    Trainer -- "Iterates" --> ModelItem
    ModelItem -- "Contains" --> SequenceContext
    ModelItem -- "Contains" --> CELossContext
    
    TrainEngine -- "Returns" --> TrainStepInfo
    BaseModel -- "Inherited by" --> Dense
    BaseModel -- "Inherited by" --> MoE
```

**Training System Code Entity Mapping**

Sources: [xtuner/v1/train/trainer.py:32-46](), [xtuner/v1/engine/train_engine.py:141-152](), [xtuner/v1/model/base.py:181-183](), [xtuner/v1/model/base.py:48-48]()

---

## 2.1. Training Infrastructure

The training infrastructure manages the execution loop, stepping logic, and robust checkpoint management. The `Trainer` orchestrates overall training epochs, validation intervals, and checkpoint saving strategies (such as Distributed Checkpoint (DCP) with asynchronous saving daemons), while `TrainEngine` executes the low-level model forward/backward passes, gradient clipping, and optimizer steps.

For full details on the training loop, checkpointing workflows, parameter groups, and configuration building via `TrainerConfig`, see [Training Infrastructure](#2.1).

Sources: [xtuner/v1/train/trainer.py:32-80](), [xtuner/v1/engine/train_engine.py:142-260]()

---

## 2.2. Model Architecture and Components

XTuner V1 provides a modular model subsystem anchored by the `BaseModel` abstraction [xtuner/v1/model/base.py:181-183](). It supports both Dense and Mixture-of-Experts (MoE) decoder stacks [xtuner/v1/model/dense/dense.py:129-161](), [xtuner/v1/model/moe/moe.py:157-186](), advanced attention mechanisms including Multi-Head Attention (MHA) and Multi-Latent Attention (MLA), Multi-Token Prediction (MTP) blocks, and GatedDeltaNet layers [xtuner/v1/model/base.py:47-48](). Config classes leverage Pydantic validation to map user specs directly to executable modules.

For details on layer implementations, router configurations, and config-to-instance building, see [Model Architecture and Components](#2.2).

Sources: [xtuner/v1/model/base.py:133-185](), [xtuner/v1/model/dense/dense.py:56-125](), [xtuner/v1/model/moe/moe.py:120-186]()

---

## 2.3. Data Processing Pipeline

Data handling in V1 bridges raw multi-source datasets to optimized batched training data through parallel tokenization, caching mechanisms, advanced packing strategies (such as hard, soft, and hybrid packing), and collators. The unified `SequenceContext` protocol encapsulates token IDs, position IDs, and attention metadata (e.g., cumulative sequence lengths) to ensure seamless compatibility across all model architectures.

For details on dataset loading, tokenization caching, and collation protocols, see [Data Processing Pipeline](#2.3).

Sources: [xtuner/v1/train/trainer.py:441-450](), [xtuner/v1/data_proto/sequence_context.py]()

---

## 2.4. Distributed Training and Parallelism

To train ultra-large models efficiently, XTuner V1 integrates robust distributed training paradigms. This includes PyTorch Fully Sharded Data Parallel (FSDP) and Hybrid Sharded Data Parallel (HSDP), DeepSpeed ZeRO integrations, Sequence Parallelism via Ulysses [tests/engine/test_moe_train_engine.py:97-98](), Expert Parallelism (EP) with device meshes [xtuner/v1/model/moe/moe.py:166-168](), specialized MoE dispatchers (DeepEP, all2all), and distributed tensor (`DTensor`) utility layers.

For details on device mesh topologies, parallel execution plans, and FP8 quantization integration, see [Distributed Training and Parallelism](#2.4).

Sources: [xtuner/v1/model/moe/moe.py:14-21](), [tests/engine/test_moe_train_engine.py:96-99]()

---

## 2.5. GLM-5 Models and Sparse MLA

XTuner V1 incorporates advanced architectural family support for GLM-5.2 and GLM-5.3 models, featuring Dynamic Sparse Attention (DSA) sparse multi-latent attention, indexer chunking, and specialized sparse MLA operator backends (including tilelang, flash_mla, cudnn, and pytorch implementations), alongside Multi-Head Conditioning (MHC) decoder layers and corresponding unit tests.

For details on sparse MLA operator backends, indexer strategies, and GLM-5 model configurations, see [GLM-5 Models and Sparse MLA](#2.5).

Sources: [xtuner/v1/train/arguments/arguments.py:51]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/scripts/test_sft_trainer.py](ci/scripts/test_sft_trainer.py)
- [docs/design/load_spec_refactor.md](docs/design/load_spec_refactor.md)
- [tests/engine/test_dense_train_engine.py](tests/engine/test_dense_train_engine.py)
- [tests/engine/test_moe_train_engine.py](tests/engine/test_moe_train_engine.py)
- [tests/engine/test_moe_train_engine_float8.py](tests/engine/test_moe_train_engine_float8.py)
- [tests/model/test_moe.py](tests/model/test_moe.py)
- [tests/model/test_qwen3_vl_async_hf.py](tests/model/test_qwen3_vl_async_hf.py)
- [tests/patch/test_dcp_interleaved_planner.py](tests/patch/test_dcp_interleaved_planner.py)
- [tests/rl/test_qwen35_vl_moe_async_train_2step.py](tests/rl/test_qwen35_vl_moe_async_train_2step.py)
- [tests/rl/test_weight_iterator.py](tests/rl/test_weight_iterator.py)
- [tests/train/test_trainer.py](tests/train/test_trainer.py)
- [tests/utils/test_async_save_monitor.py](tests/utils/test_async_save_monitor.py)
- [tests/utils/test_interleaved_shard.py](tests/utils/test_interleaved_shard.py)
- [tests/utils/test_load_spec.py](tests/utils/test_load_spec.py)
- [xtuner/_testing/patch_hf.py](xtuner/_testing/patch_hf.py)
- [xtuner/v1/config/__init__.py](xtuner/v1/config/__init__.py)
- [xtuner/v1/engine/train_engine.py](xtuner/v1/engine/train_engine.py)
- [xtuner/v1/float8/float8_handler.py](xtuner/v1/float8/float8_handler.py)
- [xtuner/v1/loss/base_loss_ctx.py](xtuner/v1/loss/base_loss_ctx.py)
- [xtuner/v1/loss/ce_loss.py](xtuner/v1/loss/ce_loss.py)
- [xtuner/v1/model/base.py](xtuner/v1/model/base.py)
- [xtuner/v1/model/dense/dense.py](xtuner/v1/model/dense/dense.py)
- [xtuner/v1/model/moe/moe.py](xtuner/v1/model/moe/moe.py)
- [xtuner/v1/module/rms_norm/rms_norm.py](xtuner/v1/module/rms_norm/rms_norm.py)
- [xtuner/v1/patch/dcp_interleaved_planner.py](xtuner/v1/patch/dcp_interleaved_planner.py)
- [xtuner/v1/patch/xtuner_storage.py](xtuner/v1/patch/xtuner_storage.py)
- [xtuner/v1/rl/rollout/rollout_topology.py](xtuner/v1/rl/rollout/rollout_topology.py)
- [xtuner/v1/rl/weight_update/weight_iterator.py](xtuner/v1/rl/weight_update/weight_iterator.py)
- [xtuner/v1/train/arguments/arguments.py](xtuner/v1/train/arguments/arguments.py)
- [xtuner/v1/train/trainer.py](xtuner/v1/train/trainer.py)
- [xtuner/v1/utils/async_save_monitor.py](xtuner/v1/utils/async_save_monitor.py)
- [xtuner/v1/utils/init_weight.py](xtuner/v1/utils/init_weight.py)
- [xtuner/v1/utils/interleaved_shard.py](xtuner/v1/utils/interleaved_shard.py)
- [xtuner/v1/utils/load_spec.py](xtuner/v1/utils/load_spec.py)
- [xtuner/v1/utils/process.py](xtuner/v1/utils/process.py)

</details>



This page provides a detailed examination of XTuner's training infrastructure, focusing on the `Trainer` and `TrainEngine` classes [xtuner/v1/train/trainer.py:215-252](), [xtuner/v1/engine/train_engine.py:141-161](). It covers training loop execution, distributed checkpointing (DCP and asynchronous saving), optimizer setup, gradient clipping, and the mapping between `TrainerConfig`/`TrainingArguments` and runtime execution via `build_engine()` and `fit()`.

For model architectures, see [2.2](). For distributed training strategies and parallelism, see [2.4]().

## Architecture Overview

The training infrastructure adopts a clean separation of concerns between orchestration and execution across three primary tiers: configuration (`TrainerConfig`, `TrainingArguments`), orchestration (`Trainer`), and execution (`TrainEngine`).

### Training Infrastructure Class Hierarchy (Code Entity Space)

```mermaid
graph TB
    subgraph "Configuration Layer"
        TrainingArguments["TrainingArguments"]
        TrainerConfig["TrainerConfig"]
        XTunerBaseModelConfig["XTunerBaseModelConfig"]
        OptimConfig["OptimConfig"]
        FSDPConfig["FSDPConfig"]
    end
    
    subgraph "Orchestration Layer"
        Trainer["Trainer"]
        BuildEngine["Trainer.build_engine"]
        Fit["Trainer.fit"]
        Resume["Trainer._resume"]
    end
    
    subgraph "Execution Layer"
        TrainEngine["TrainEngine"]
        BuildModel["TrainEngine.build_model"]
        BuildOptim["TrainEngine.build_optimizer"]
        TrainStep["TrainEngine.train_step"]
        ClipGrad["TrainEngine.clip_grad_norm"]
        StepOptim["TrainEngine.step_optimizer"]
        SaveDCP["TrainEngine.save_dcp"]
        LoadDCP["TrainEngine.load_dcp"]
    end
    
    subgraph "Model Layer"
        BaseModel["BaseModel"]
        FullyShard["BaseModel.fully_shard"]
    end
    
    TrainingArguments --> TrainerConfig
    TrainerConfig --> Trainer
    XTunerBaseModelConfig --> TrainerConfig
    OptimConfig --> TrainerConfig
    FSDPConfig --> TrainerConfig
    
    Trainer --> BuildEngine
    BuildEngine --> TrainEngine
    TrainEngine --> BuildModel
    TrainEngine --> BuildOptim
    BuildModel --> BaseModel
    BaseModel --> FullyShard
    
    Trainer --> Fit
    Fit --> TrainStep
    TrainStep --> ClipGrad
    TrainStep --> StepOptim
    Trainer --> Resume
    Resume --> LoadDCP
```

Sources: [xtuner/v1/train/trainer.py:215-252](), [xtuner/v1/engine/train_engine.py:141-185](), [xtuner/v1/train/arguments/arguments.py:38-147]()

## Trainer: Orchestration Layer

The `Trainer` class [xtuner/v1/train/trainer.py:215-252]() orchestrates the complete training lifecycle, managing epochs, steps, metadata tracking (`ExpInfo`, `XTunerMeta`) [xtuner/v1/train/trainer.py:121-176](), data iterators, and checkpoint intervals.

### Trainer Responsibilities and Methods

| Component | Purpose | Key Methods / Attributes | File Reference |
|-----------|---------|--------------------------|----------------|
| Initialization | Configure run directories, state, and seed | `__init__()`, `_init_xtuner_meta()` | [xtuner/v1/train/trainer.py:215-300]() |
| Engine Setup | Instantiate `TrainEngine` and schedulers | `build_engine()`, `build_lr_scheduler()` | [xtuner/v1/train/trainer.py:719-806]() |
| Data Pipeline | Initialize distributed dataset loaders | `_data_iter()` | [xtuner/v1/train/trainer.py:954-966]() |
| Training Loop | Drive the iterative batch training flow | `fit()` | [xtuner/v1/train/trainer.py:503-600]() |
| Checkpointing | Handle DCP state saving and async daemons | `_maybe_save()`, `_maybe_save_hf()`, `_resume()` | [xtuner/v1/train/trainer.py:808-903](), [xtuner/v1/train/trainer.py:1454-1554]() |

Sources: [xtuner/v1/train/trainer.py:215-300](), [xtuner/v1/train/trainer.py:503-600](), [xtuner/v1/train/trainer.py:719-903]()

### Training Loop Execution Flow (Code Entity Space)

```mermaid
sequenceDiagram
    participant Trainer as "Trainer.fit()"
    participant Loader as "Trainer._data_iter()"
    participant Engine as "TrainEngine.train_step()"
    participant Model as "BaseModel.forward"
    participant Clip as "TrainEngine.clip_grad_norm"
    participant Optim as "TrainEngine.step_optimizer"
    participant Save as "Trainer._maybe_save()"
    
    Trainer->>Loader: "iter(self._dataloader)"
    loop "while cur_step < total_step"
        Loader->>Trainer: "data_batch"
        Trainer->>Trainer: "Build SequenceContext & loss_ctx"
        Trainer->>Engine: "train_step(engine_input)"
        Engine->>Model: "forward(seq_ctx, loss_ctx)"
        Model-->>Engine: "ModelOutputs (loss, logits, extra_info)"
        Engine->>Engine: "loss.backward()"
        Engine-->>Trainer: "TrainStepInfo"
        Trainer->>Clip: "clip_grad_norm(do_clip, dtype)"
        Clip-->>Trainer: "grad_norm"
        Trainer->>Optim: "step_optimizer(grad_norm)"
        Trainer->>Trainer: "_lr_scheduler.step()"
        Trainer->>Save: "_maybe_save_hf()"
        Trainer->>Save: "_maybe_save(is_snapshot)"
    end
```

Sources: [xtuner/v1/train/trainer.py:503-600](), [xtuner/v1/engine/train_engine.py:199-352]()

## TrainEngine: Execution Layer

The `TrainEngine` class [xtuner/v1/engine/train_engine.py:141-161]() encapsulates lower-level PyTorch operations, device placement, distributed FSDP wrapping, loss reduction, and gradient updates.

### TrainEngine Component Architecture

```mermaid
graph TB
    subgraph "TrainEngine Initialization"
        Init["TrainEngine.__init__"]
        ModelCfg["model_cfg: XTunerBaseModelConfig"]
        OptimCfg["optim_cfg: OptimConfig"]
        FSDPCfg["fsdp_cfg: FSDPConfig"]
    end
    
    subgraph "Execution Subroutines"
        BuildModel["TrainEngine.build_model"]
        BuildOptim["TrainEngine.build_optimizer"]
        TrainStep["TrainEngine.train_step"]
        ClipGrad["TrainEngine.clip_grad_norm"]
        StepOptim["TrainEngine.step_optimizer"]
        SaveDCP["TrainEngine.save_dcp"]
        AsyncSave["TrainEngine.async_save_dcp"]
        LoadDCP["TrainEngine.load_dcp"]
    end
    
    Init --> ModelCfg
    Init --> OptimCfg
    Init --> FSDPCfg
    Init --> BuildModel
    Init --> BuildOptim
    
    BuildModel --> TrainStep
    BuildOptim --> TrainStep
    TrainStep --> ClipGrad
    ClipGrad --> StepOptim
    TrainStep --> SaveDCP
    TrainStep --> AsyncSave
    Init --> LoadDCP
```

Sources: [xtuner/v1/engine/train_engine.py:141-185](), [xtuner/v1/engine/train_engine.py:199-352](), [xtuner/v1/engine/train_engine.py:417-474]()

### Model Building and FSDP Sharding

In `TrainEngine.build_model()` [xtuner/v1/engine/train_engine.py:172-180](), models are initialized on the `meta` device to bypass host memory allocation limits before being wrapped and sharded via Fully Sharded Data Parallel (`model.fully_shard(self.fsdp_cfg)`).

Sources: [xtuner/v1/engine/train_engine.py:172-180]()

## Checkpointing: Distributed Checkpoint (DCP) and Async Save

XTuner uses PyTorch's Distributed Checkpoint (DCP) system, integrated within `TrainEngine` [xtuner/v1/engine/train_engine.py:417-474]() and patched for async capabilities [xtuner/v1/train/trainer.py:51-56]().

### Checkpoint Components and Storage

- **Model State**: FSDP-sharded parameters and buffers using specialized save/load planners (`InterleavedShardSavePlanner`, `InterleavedShardLoadPlanner`) [xtuner/v1/patch/dcp_interleaved_planner.py]().
- **Optimizer States**: Sharded optimizer tensors.
- **Async Saving**: `async_save_dcp()` [xtuner/v1/train/trainer.py:102-106](), backed by daemon workers and monitors (`AsyncSaveMonitor`) [xtuner/v1/train/trainer.py:72](), enables non-blocking background checkpoint dumps.

Sources: [xtuner/v1/train/trainer.py:51-72](), [xtuner/v1/engine/train_engine.py:417-474](), [xtuner/v1/patch/dcp_interleaved_planner.py]()

## Optimizer Setup and Gradient Clipping

### Optimizer Setup

`TrainEngine.build_optimizer()` [xtuner/v1/engine/train_engine.py:182-183]() receives an `OptimConfig` (such as `AdamWConfig` or `MuonConfig`) [xtuner/v1/train/arguments/arguments.py:127-133]() and binds it to trainable parameters (`requires_grad=True`).

### Gradient Clipping

`TrainEngine.clip_grad_norm()` [xtuner/v1/engine/train_engine.py:333-352]() performs gradient reduction across data/expert parallel groups and calculates the global gradient norm using `cal_grad_norm()` [xtuner/v1/engine/train_engine.py:53]() in high precision (`torch.float32`), before executing scaling or clipping.

Sources: [xtuner/v1/engine/train_engine.py:182-183](), [xtuner/v1/engine/train_engine.py:333-352](), [xtuner/v1/train/arguments/arguments.py:127-133]()

## Configuration Integration: TrainingArguments and TrainerConfig

The CLI entrypoint parses arguments into `TrainingArguments` [xtuner/v1/train/arguments/arguments.py:38-147](), which maps user-provided flags (optimizer type, learning rate schedule, model choice, loss config) into a fully structured `TrainerConfig` via `to_trainer_config()` [xtuner/v1/train/arguments/arguments.py:124-147]().

Sources: [xtuner/v1/train/arguments/arguments.py:38-147]()

---
Sources: [xtuner/v1/train/trainer.py:215-252](), [xtuner/v1/engine/train_engine.py:141-185](), [xtuner/v1/train/arguments/arguments.py:38-147]()

---

# Page: Model Architecture and Components

# Model Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unit_test.yaml](.github/workflows/unit_test.yaml)
- [ci/scripts/CI_ENV.sh](ci/scripts/CI_ENV.sh)
- [tests/loss/test_mtp_e2e_tv_loss.py](tests/loss/test_mtp_e2e_tv_loss.py)
- [tests/loss/test_mtp_empty_shards.py](tests/loss/test_mtp_empty_shards.py)
- [tests/model/test_build_model.py](tests/model/test_build_model.py)
- [tests/model/test_glm53_decoder_layer.py](tests/model/test_glm53_decoder_layer.py)
- [tests/model/test_glm53_mhc.py](tests/model/test_glm53_mhc.py)
- [tests/model/test_model_config.py](tests/model/test_model_config.py)
- [tests/model/test_mtp_local_future_embeddings.py](tests/model/test_mtp_local_future_embeddings.py)
- [tests/module/test_rope.py](tests/module/test_rope.py)
- [tests/ops/test_hc_post.py](tests/ops/test_hc_post.py)
- [xtuner/v1/loss/__init__.py](xtuner/v1/loss/__init__.py)
- [xtuner/v1/loss/moe_loss.py](xtuner/v1/loss/moe_loss.py)
- [xtuner/v1/loss/mtp_loss.py](xtuner/v1/loss/mtp_loss.py)
- [xtuner/v1/loss/rl_loss.py](xtuner/v1/loss/rl_loss.py)
- [xtuner/v1/model/__init__.py](xtuner/v1/model/__init__.py)
- [xtuner/v1/model/dense/qwen2.py](xtuner/v1/model/dense/qwen2.py)
- [xtuner/v1/model/dense/qwen3.py](xtuner/v1/model/dense/qwen3.py)
- [xtuner/v1/model/moe/deepseek_v3.py](xtuner/v1/model/moe/deepseek_v3.py)
- [xtuner/v1/model/moe/glm53/decoder_layer.py](xtuner/v1/model/moe/glm53/decoder_layer.py)
- [xtuner/v1/model/moe/qwen3.py](xtuner/v1/model/moe/qwen3.py)
- [xtuner/v1/module/__init__.py](xtuner/v1/module/__init__.py)
- [xtuner/v1/module/attention/__init__.py](xtuner/v1/module/attention/__init__.py)
- [xtuner/v1/module/attention/gated_deltanet.py](xtuner/v1/module/attention/gated_deltanet.py)
- [xtuner/v1/module/attention/mha.py](xtuner/v1/module/attention/mha.py)
- [xtuner/v1/module/attention/mla.py](xtuner/v1/module/attention/mla.py)
- [xtuner/v1/module/decoder_layer/dense_decoder_layer.py](xtuner/v1/module/decoder_layer/dense_decoder_layer.py)
- [xtuner/v1/module/decoder_layer/mhc.py](xtuner/v1/module/decoder_layer/mhc.py)
- [xtuner/v1/module/decoder_layer/moe_decoder_layer.py](xtuner/v1/module/decoder_layer/moe_decoder_layer.py)
- [xtuner/v1/module/grouped_linear/__init__.py](xtuner/v1/module/grouped_linear/__init__.py)
- [xtuner/v1/module/grouped_linear/moe_group_linear.py](xtuner/v1/module/grouped_linear/moe_group_linear.py)
- [xtuner/v1/module/lm_head/lm_head.py](xtuner/v1/module/lm_head/lm_head.py)
- [xtuner/v1/module/mtp/config.py](xtuner/v1/module/mtp/config.py)
- [xtuner/v1/module/mtp/mtp_block.py](xtuner/v1/module/mtp/mtp_block.py)
- [xtuner/v1/module/mtp/mtp_layer.py](xtuner/v1/module/mtp/mtp_layer.py)
- [xtuner/v1/module/mtp/utils.py](xtuner/v1/module/mtp/utils.py)
- [xtuner/v1/module/rope/rope.py](xtuner/v1/module/rope/rope.py)
- [xtuner/v1/module/router/__init__.py](xtuner/v1/module/router/__init__.py)
- [xtuner/v1/module/router/greedy.py](xtuner/v1/module/router/greedy.py)
- [xtuner/v1/module/router/noaux_router.py](xtuner/v1/module/router/noaux_router.py)
- [xtuner/v1/module/router/protocol.py](xtuner/v1/module/router/protocol.py)
- [xtuner/v1/ops/gated_deltanet/__init__.py](xtuner/v1/ops/gated_deltanet/__init__.py)
- [xtuner/v1/ops/hc_post.py](xtuner/v1/ops/hc_post.py)
- [xtuner/v1/profiler/prober.py](xtuner/v1/profiler/prober.py)
- [xtuner/v1/profiler/prober_utils.py](xtuner/v1/profiler/prober_utils.py)

</details>



## Purpose and Scope

This document details XTuner's model building blocks, composition patterns, and config-to-instance building infrastructure. It covers the `BaseModel` abstraction, Dense versus Mixture-of-Experts (MoE) model families, attention modules (`MultiHeadAttention`, `MultiLatentAttention`, `GatedDeltaNet`), decoder layers (`DenseDecoderLayer`, `MoEDecoderLayer`), multilayer perceptrons (`DenseMLP`, `MoEMLP`), MoE routing implementations (`NoAuxRouter`, `GreedyRouter`), and Multi-Token Prediction (MTP) blocks.

## Model Architecture Overview

XTuner models are structured in a hierarchical, three-tier framework that completely decouples declarative configuration from concrete runtime execution:

1.  **Configuration Layer**: Pydantic-based configuration objects (e.g., `TransformerConfig`, `MoEConfig`, `MHAConfig`, `MLAConfig`, `GatedDeltaNetConfig`, `NoAuxRouterConfig`, `GreedyRouterConfig`) that define architectural hyperparameters and provide `.build()` methods to instantiate runtime modules.
2.  **Model Layer**: Subclasses of `BaseModel` (such as `Dense`, `MoE`, and multi-modal composition wrappers) that orchestrate stacks of decoder layers, handle HuggingFace weight conversions via `to_hf_key_list()`, manage FSDP sharding, and coordinate `torch.compile` integrations.
3.  **Component Layer**: Reusable runtime primitives such as attention heads, linear projections, MLP blocks, routers, and dispatchers.

The mapping from configuration classes to concrete Python code entities is illustrated below.

Diagram: Configuration-to-Instance Building Flow
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ConfigLayer["Configuration Layer<br/>(Pydantic Configs)"]
        ModelLayer["Model Layer<br/>(BaseModel Subclasses)"]
        CompLayer["Component Layer<br/>(nn.Module Primitives)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TransformerConfig["xtuner.v1.model.TransformerConfig<br/>xtuner.v1.model.moe.MoEConfig"]
        Dense["xtuner.v1.model.dense.dense.Dense"]
        MoE["xtuner.v1.model.moe.moe.MoE"]
        DenseDecoderLayer["xtuner.v1.module.decoder_layer.DenseDecoderLayer"]
        MoEDecoderLayer["xtuner.v1.module.decoder_layer.MoEDecoderLayer"]
        MHA["xtuner.v1.module.attention.MultiHeadAttention"]
        MLA["xtuner.v1.module.attention.MultiLatentAttention"]
        GDN["xtuner.v1.module.attention.GatedDeltaNet"]
        NoAuxRouter["xtuner.v1.module.router.NoAuxRouter"]
        GreedyRouter["xtuner.v1.module.router.GreedyRouter"]
    end

    ConfigLayer --> TransformerConfig
    ConfigLayer --> MoEConfig
    ModelLayer --> Dense
    ModelLayer --> MoE
    CompLayer --> MHA
    CompLayer --> MLA
    CompLayer --> GDN

    TransformerConfig -->|".build()"| Dense
    MoEConfig -->|".build()"| MoE
    Dense --> DenseDecoderLayer
    MoE --> MoEDecoderLayer
    DenseDecoderLayer --> MHA
    DenseDecoderLayer --> MLA
    DenseDecoderLayer --> GDN
```
Sources: `xtuner/v1/model/base.py:131-184`(), `xtuner/v1/model/dense/dense.py:56-123`(), `xtuner/v1/model/moe/moe.py:135-175`(), `xtuner/v1/module/attention/mha.py:31-72`(), `xtuner/v1/module/decoder_layer/dense_decoder_layer.py:38-74`(), `xtuner/v1/module/decoder_layer/moe_decoder_layer.py:203-240`()

---

## BaseModel Abstraction

`BaseModel` serves as the abstract base class for all language and multimodal models in XTuner `[xtuner/v1/model/base.py:131-184]()`. It defines a uniform interface for weight loading, checkpoint serialization, distributed sharding, weight initialization, and compilation dispatch.

### Core Responsibilities and Methods

| Method | Role | Implementation Details |
| :--- | :--- | :--- |
| `from_hf(hf_path)` | Class method to load pretrained HuggingFace checkpoints. | Dispatches to subclass-specific parsers (`AutoConfig`, `to_hf_key_list`) `[xtuner/v1/model/base.py:328-356]()`. |
| `save_hf(hf_dir)` | Serializes the model back to HuggingFace safetensors/config format. | Gathers weights and remaps internal keys `[xtuner/v1/model/base.py:357-366]()`. |
| `fully_shard(fsdp_cfg)` | Applies PyTorch FSDP2 / HSDP distributed parameter sharding. | Wraps decoder layers and embedding tables into sharded modules `[xtuner/v1/model/base.py:383-404]()`. |
| `init_weights()` | Initializes model parameters according to configuration specifications. | Recursively traverses submodules to apply custom initializers `[xtuner/v1/model/base.py:304-327]()`. |
| `to_hf_key_list(key)` | Maps internal XTuner parameter names to HuggingFace weight keys. | Handles fused query-key-value or grouped-linear weight splits `[xtuner/v1/model/base.py:406-410]()`. |
| `_maybe_enable_compile` | Orchestrates `torch.compile` on submodules. | Conditionally compiles layers based on `TorchCompileOption` `[xtuner/v1/model/base.py:261-303]()`. |

Sources: `xtuner/v1/model/base.py:131-410`()

---

## Dense vs MoE Architectures

XTuner provides two primary transformer model architectures inheriting from `BaseModel`:

1.  **`Dense`**: Standard transformer architecture containing embedding layers, stacks of `DenseDecoderLayer`, final `RMSNorm`, and an `LMHead` `[xtuner/v1/model/dense/dense.py:56-123]()`. Concrete examples include Qwen3 Dense models (`Qwen3Dense`, `Qwen3DenseConfig`) `[xtuner/v1/model/dense/qwen3.py:16-40]()`.
2.  **`MoE`**: Mixture-of-Experts architecture that replaces standard MLPs with routed expert blocks and optional shared experts `[xtuner/v1/model/moe/moe.py:135-175]()`. Concrete examples include DeepSeek-V3, Qwen3 MoE, and GLM-5 MoE configurations `[xtuner/v1/model/__init__.py:25-30]()`.

---

## Attention Modules

XTuner implements three primary attention families, each configurable via dedicated Pydantic configuration classes and unified execution outputs (`AttnOutputs`).

### Multi-Head Attention (MHA)
`MultiHeadAttention` implements standard Multi-Head Attention and Grouped-Query Attention (GQA) `[xtuner/v1/module/attention/mha.py:112-192]()`. It supports:
- FlashAttention (`flash_attn_varlen_func`), FlexAttention, and eager execution backends `[xtuner/v1/module/attention/mha.py:46-53]()`.
- Key-value head repetition via `repeat_kv` `[xtuner/v1/module/attention/mha.py:13]()`.
- Ulysses sequence parallelism through `ulysses_all_to_all` `[xtuner/v1/module/attention/mha.py:19]()`.

### Multi-Latent Attention (MLA)
`MultiLatentAttention` (utilized in architectures like DeepSeek-V3) compresses key-value states into lower-dimensional latent vectors (`kv_lora_rank`) to drastically reduce KV cache memory consumption during generation, while employing decoupled rotary position embeddings (`qk_rope_head_dim`) `[xtuner/v1/module/attention/mla.py:28-60, 174-200]()`.

### GatedDeltaNet (Linear Attention)
`GatedDeltaNet` implements linear attention mechanisms with a gated delta rule `[xtuner/v1/module/attention/gated_deltanet.py:98-187]()`. It leverages custom Triton kernels such as `chunk_gated_delta_rule` and `causal_conv1d` for high-throughput recurrent sequence processing `[xtuner/v1/module/attention/gated_deltanet.py:176-177]()`.

Sources: `xtuner/v1/module/attention/mha.py:31-192`(), `xtuner/v1/module/attention/mla.py:28-80`(), `xtuner/v1/module/attention/gated_deltanet.py:98-187`()

---

## Decoder Layers

Decoder layers encapsulate self-attention and feed-forward transformations, supporting micro-batch grouping for pipeline and FSDP execution efficiency.

### DenseDecoderLayer
`DenseDecoderLayer` executes input layernorm, self-attention, residual connection, post-attention layernorm, and `DenseMLP` `[xtuner/v1/module/decoder_layer/dense_decoder_layer.py:59-174]()`.

### MoEDecoderLayer
`MoEDecoderLayer` routes token representations through `MoEGate` and `MoEBlock` (routed experts) combined with optional shared experts (`MoEMLP`) `[xtuner/v1/module/decoder_layer/moe_decoder_layer.py:65-201]()`.

The forward data flow through a decoder layer and its subcomponents is illustrated below.

Diagram: Decoder Layer Forward Execution Dataflow
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        InputHS["Input Hidden States"]
        InputSeqCtx["Sequence Context (SequenceContext)"]
        InputPos["Position Embeddings (cos, sin)"]
        AttentionStep["Self-Attention / Linear Attention"]
        MLPStep["MLP / MoE Expert Routing"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        LayerForward["DenseDecoderLayer.forward()<br/>MoEDecoderLayer.forward()"]
        RMSInput["RMSNorm (input_layernorm)"]
        AttnModule["MultiHeadAttention | MultiLatentAttention | GatedDeltaNet"]
        RMSPost["RMSNorm (post_attention_layernorm)"]
        MLPModule["DenseMLP | MoEMLP | MoEBlock + MoEGate"]
    end

    InputHS --> LayerForward
    InputSeqCtx --> LayerForward
    InputPos --> LayerForward

    LayerForward --> RMSInput
    RMSInput --> AttnModule
    AttnModule --> AttentionStep
    AttentionStep --> RMSPost
    RMSPost --> MLPModule
    MLPModule --> MLPStep
```
Sources: `xtuner/v1/module/decoder_layer/dense_decoder_layer.py:98-174`(), `xtuner/v1/module/decoder_layer/moe_decoder_layer.py:65-201`()

---

## MLP and MoE Routers

### Multilayer Perceptrons
- **`DenseMLP`**: Standard SwiGLU feed-forward network consisting of `gate_proj`, `up_proj`, `down_proj`, and a gated activation function `[xtuner/v1/module/decoder_layer/dense_decoder_layer.py:38-57]()`.
- **`MoEMLP`**: Represents shared expert MLPs in MoE architectures that process all tokens unconditionally `[xtuner/v1/module/decoder_layer/moe_decoder_layer.py:116-138]()`.
- **`MoEBlock`**: Executes routed experts using `build_grouped_linear` (fusing projections like `fused_w1w3` and `fused_w2`) `[xtuner/v1/module/decoder_layer/moe_decoder_layer.py:38-44]`().

### MoE Routers
- **`NoAuxRouter` & `NoAuxGroupedRouter`**: Implement auxiliary-loss-free load balancing using score correction bias and routed expert selection `[xtuner/v1/module/router/noaux_router.py:50-181]()`.
- **`GreedyRouter`**: Implements standard top-k softmax routing with normalization `[xtuner/v1/module/router/greedy.py]()`.

Sources: `xtuner/v1/module/decoder_layer/dense_decoder_layer.py:38-57`(), `xtuner/v1/module/decoder_layer/moe_decoder_layer.py:116-138`(), `xtuner/v1/module/router/noaux_router.py:50-181`()

---

## Multi-Token Prediction (MTP) Blocks

XTuner supports Multi-Token Prediction (MTP) via `MTPBlock` and `MTPLayer` components controlled through `MTPConfig` `[xtuner/v1/module/mtp/mtp_block.py:10-50]()`. MTP blocks project future token representations simultaneously alongside the primary decoder stream, enabling auxiliary prediction heads that improve training efficiency and generation speed.

Sources: `xtuner/v1/module/mtp/mtp_block.py:10-50`()

---

Sources:
- `xtuner/v1/model/base.py:131-410`()
- `xtuner/v1/model/dense/dense.py:56-123`()
- `xtuner/v1/model/dense/qwen3.py:16-40`()
- `xtuner/v1/model/moe/moe.py:135-175`()
- `xtuner/v1/module/attention/mha.py:31-192`()
- `xtuner/v1/module/attention/mla.py:28-200`()
- `xtuner/v1/module/attention/gated_deltanet.py:98-187`()
- `xtuner/v1/module/decoder_layer/dense_decoder_layer.py:38-174`()
- `xtuner/v1/module/decoder_layer/moe_decoder_layer.py:38-201`()
- `xtuner/v1/module/router/noaux_router.py:50-181`()
- `xtuner/v1/module/mtp/mtp_block.py:10-50`()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/datasets/test_dataloader.py](tests/datasets/test_dataloader.py)
- [tests/datasets/test_dataset.py](tests/datasets/test_dataset.py)
- [tests/datasets/test_glm53_vl_collator.py](tests/datasets/test_glm53_vl_collator.py)
- [tests/datasets/test_glm53_vl_tokenize_fn.py](tests/datasets/test_glm53_vl_tokenize_fn.py)
- [tests/datasets/test_jsonl_dataset.py](tests/datasets/test_jsonl_dataset.py)
- [tests/datasets/test_preset_dataloader.py](tests/datasets/test_preset_dataloader.py)
- [tests/datasets/test_preset_sampler.py](tests/datasets/test_preset_sampler.py)
- [xtuner/v1/data_proto/__init__.py](xtuner/v1/data_proto/__init__.py)
- [xtuner/v1/data_proto/sequence_context.py](xtuner/v1/data_proto/sequence_context.py)
- [xtuner/v1/data_proto/utils.py](xtuner/v1/data_proto/utils.py)
- [xtuner/v1/datasets/__init__.py](xtuner/v1/datasets/__init__.py)
- [xtuner/v1/datasets/build.py](xtuner/v1/datasets/build.py)
- [xtuner/v1/datasets/collator.py](xtuner/v1/datasets/collator.py)
- [xtuner/v1/datasets/config.py](xtuner/v1/datasets/config.py)
- [xtuner/v1/datasets/data_item.py](xtuner/v1/datasets/data_item.py)
- [xtuner/v1/datasets/dataloader.py](xtuner/v1/datasets/dataloader.py)
- [xtuner/v1/datasets/ftdp.py](xtuner/v1/datasets/ftdp.py)
- [xtuner/v1/datasets/jsonl.py](xtuner/v1/datasets/jsonl.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py](xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py)
- [xtuner/v1/datasets/packing.py](xtuner/v1/datasets/packing.py)
- [xtuner/v1/datasets/preset_sampler.py](xtuner/v1/datasets/preset_sampler.py)
- [xtuner/v1/datasets/sampler.py](xtuner/v1/datasets/sampler.py)
- [xtuner/v1/datasets/utils.py](xtuner/v1/datasets/utils.py)
- [xtuner/v1/utils/dist_utils.py](xtuner/v1/utils/dist_utils.py)

</details>



## Purpose and Scope

This document details XTuner's comprehensive data processing pipeline, mapping raw JSONL and multimodal sources to batched training inputs. The pipeline encompasses distributed parallel dataset loading with shared memory, multi-level tokenization caching, advanced packing strategies (hard, soft, hybrid, and preset), distributed sampling, and collation into `SequenceContext`, the unified data protocol for training engines and models.

## Pipeline Architecture Overview

The data pipeline transforms raw disk data across five distinct stages to maximize GPU utilization and memory efficiency:

```mermaid
graph LR
    A["RawJSONL/VLMFiles"] --> B["Stage1Loading<br/>JsonlDataset / VLMJsonlDataset"]
    B --> C["Stage2Tokenization<br/>CachableTokenizeFunction"]
    C --> D["Stage3Packing<br/>HardPackDataset / ExpandSoftPackDataset"]
    D --> E["Stage4Sampling<br/>ParallelSampler / LengthGroupedSampler"]
    E --> F["Stage5Collation<br/>sft_llm_collator / SequenceContext"]
    F --> G["CodeEntitySpace<br/>TrainEngine / BaseModel"]
```

**Sources:** [xtuner/v1/datasets/__init__.py:1-34](), [xtuner/v1/datasets/build.py:1-7]()

## Stage 1: Dataset Loading

XTuner implements distributed parallel I/O with shared memory and memory-mapping optimizations to avoid redundant disk reads across processes on the same compute node.

### JsonlDataset and VLMJsonlDataset

- **Shared Memory Loading**: `JsonlDataset` uses `SharedMemory` to manage raw data bytes efficiently across local workers [xtuner/v1/datasets/jsonl.py:166-184]().
- **Streaming Parallel Open**: Large JSONL files are read in parallel chunks using `_streaming_parallel_open_inplace` via a `ThreadPoolExecutor` [xtuner/v1/datasets/jsonl.py:132-152]().
- **Memory-Mapped Arrays**: `ndarray_to_mmap` saves processed NumPy arrays to RAM-backed temporary directories (`/dev/shm`) and shares them across ranks using read-only memory mapping (`np.load(..., mmap_mode="r")`) [xtuner/v1/datasets/utils.py:47-98]().
- **Multimodal Loading**: `VLMJsonlDataset` handles image and video inputs alongside text, supporting local storage and object storage (OSS/S3) through loaders like `Qwen3VLOSSLoader` [xtuner/v1/datasets/vlm_jsonl.py:1-32](), [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_utils.py:1-50]().

**Sources:** [xtuner/v1/datasets/jsonl.py:132-184](), [xtuner/v1/datasets/utils.py:47-98](), [xtuner/v1/datasets/vlm_jsonl.py:1-32]()

## Stage 2: Tokenization and Caching

Tokenization converts conversational or raw text into token IDs while tracking metadata like visual token counts and computational cost weights.

### CachableTokenizeFunction and Dual-Path Execution

- **CachableTokenizeFunction**: Abstract base class enforcing a strict interface for tokenization functions, requiring a unique `hash()` method to validate cache integrity [xtuner/v1/datasets/utils.py:136-161]().
- **Dual-Path Caching (Cache/Runtime)**: Advanced MLLM tokenizers (e.g., `Glm53VLTokenizeFunction`) support dual-path execution (`state = "cache"` or `"runtime"`). In the cache phase, geometry-only predictions bypass full image/video decoding while sharing the exact Hugging Face processor token expansion logic (`replace_image_token`, `replace_video_token`) [xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py:1-21]().
- **Proxy Attention FLOPs**: The `@with_proxy_attention_flops` decorator computes expected self-attention computational costs based on text length and `num_img_tokens` to optimize packing and load balancing [xtuner/v1/datasets/utils.py:105-133]().
- **Cache Metadata**: Caching status is tracked using file hashes and tokenizer hashes stored in `.xpuyu-cache-meta.json` [xtuner/v1/datasets/jsonl.py:42-46](), [xtuner/v1/datasets/utils.py:169-190]().

**Sources:** [xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py:1-151](), [xtuner/v1/datasets/utils.py:105-190]()

## Stage 3: Packing Strategies

Packing groups multiple variable-length samples into fixed-length sequence bounds (`pack_max_length`) to reduce padding overhead.

| Strategy | Implementation Class | Description | Splitting Behavior |
| :--- | :--- | :--- | :--- |
| **Hard Packing** | `HardPackDataset` | Strictly slices samples across boundaries to fill exact lengths. Optimized for pre-training. | Yes |
| **Soft Packing** | `ExpandSoftPackDataset` | Opportunistically packs whole samples using buffer constraints without splitting individual samples. Optimized for SFT. | No |
| **Hybrid Packing** | `MLLMPretrainHybridPackDataset` | Combines hard-packed text-only streams with soft-packed multimodal samples. | Mixed |
| **Preset Packing** | `PresetPackDataset` | Utilizes pre-computed static schedule mappings for complex or ultra-long training sequences. | Fixed |

**Sources:** [xtuner/v1/datasets/packing.py:340-655](), [xtuner/v1/datasets/preset_pack.py:1-100]()

## Stage 4: Sampling

Samplers determine indices yielded to the dataloader across distributed process groups.

- **ParallelSampler**: Handles distributed dataset iteration with optional epoch-based deterministic shuffling and dataset round-up support (`round_up=True` or `False`) [xtuner/v1/datasets/sampler.py:28-121]().
- **LengthGroupedSampler**: Groups samples of similar lengths into megabatches, sorting and shufffling to minimize intra-batch padding overhead [xtuner/v1/datasets/sampler.py:179-305]().
- **PresetSampler**: Coordinates with `PresetPackDataset` to preserve deterministic schedule orders [xtuner/v1/datasets/preset_sampler.py:1-50]().

**Sources:** [xtuner/v1/datasets/sampler.py:28-305](), [xtuner/v1/datasets/preset_sampler.py:1-50]()

## Stage 5: Collation and SequenceContext

The collation phase aggregates batched dataset items into tensors and populates `SequenceContext`, the core protocol consumed by the model engine.

### Collator Functions
- **sft_llm_collator**: Concatenates input IDs, shifts targets into `shifted_labels`, constructs cumulative length tensors (`cu_seq_lens`), and appends padding tokens if `pack_to_max_length=True` [xtuner/v1/datasets/collator.py:33-132]().
- **Multimodal Collators**: `intern_s1_vl_sft_collator`, `qwen3_vl_sft_collator`, and `glm53_vl_sft_collator` process visual attributes including `pixel_values`, `image_grid_thw`, `pixel_values_videos`, `video_grid_thw`, and `mm_token_type_ids` [xtuner/v1/datasets/collator.py:135-293]().

### SequenceContext Protocol
`SequenceContext` acts as the unified data carrier for Flash Attention, Sequence Parallelism, and multimodal modules without relying on heavy PyTorch dataclass wrappers [xtuner/v1/data_proto/sequence_context.py:12-41](). It stores sequence metadata, cumulative lengths (`cu_seq_lens_q`, `cu_seq_lens_k`), 2D positional embeddings, and multimodal feature tensors.

```mermaid
classDiagram
    class SequenceContext {
        +input_ids: torch.LongTensor
        +cu_seq_lens_q: torch.IntTensor
        +cu_seq_lens_k: torch.IntTensor
        +max_length_q: torch.Tensor
        +max_length_k: torch.Tensor
        +position_ids: torch.LongTensor
        +pixel_values: torch.FloatTensor
        +image_grid_thw: torch.Tensor
        +pixel_values_videos: torch.FloatTensor
        +video_grid_thw: torch.Tensor
        +mm_token_type_ids: torch.LongTensor
        +sequence_parallel_mesh: DeviceMesh
        +sp_rank: int
        +shard_start: int
        +shard_size: int
    }
```

**Sources:** [xtuner/v1/data_proto/sequence_context.py:12-159](), [xtuner/v1/datasets/collator.py:33-132]()

## Natural Language Space to Code Entity Space

The following diagrams map conceptual pipeline operations to concrete code entities within the repository.

### Data Flow Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawConversations<br/>(JSONL)"]
        B["MultimodalFiles<br/>(Images/Videos)"]
    end

    subgraph "CodeEntitySpace"
        C["JsonlDataset<br/>(xtuner/v1/datasets/jsonl.py)"]
        D["Glm53VLTokenizeFunction<br/>(xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py)"]
        E["ExpandSoftPackDataset<br/>(xtuner/v1/datasets/packing.py)"]
        F["SequenceContext<br/>(xtuner/v1/data_proto/sequence_context.py)"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
```
**Sources:** [xtuner/v1/datasets/jsonl.py:1-60](), [xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py:127-151](), [xtuner/v1/datasets/packing.py:231-338](), [xtuner/v1/data_proto/sequence_context.py:16-41]()

### Collation and Batching Architecture
```mermaid
graph LR
    subgraph "BatchingLogic"
        A["DistributedSampling"]
        B["SequenceCollation"]
        C["ProtocolDelivery"]
    end

    subgraph "CodeEntities"
        D["ParallelSampler<br/>(xtuner/v1/datasets/sampler.py)"]
        E["sft_llm_collator<br/>(xtuner/v1/datasets/collator.py)"]
        F["SequenceContext<br/>(xtuner/v1/data_proto/sequence_context.py)"]
    end

    A --- D
    B --- E
    C --- F
```
**Sources:** [xtuner/v1/datasets/sampler.py:28-121](), [xtuner/v1/datasets/collator.py:108-132](), [xtuner/v1/data_proto/sequence_context.py:16-41]()

---

# Page: Distributed Training and Parallelism

# Distributed Training and Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dev_scripts/mypy_entrypoint.sh](.dev_scripts/mypy_entrypoint.sh)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ci/scripts/check_metric.py](ci/scripts/check_metric.py)
- [ci/scripts/run.py](ci/scripts/run.py)
- [ci/workflow/lint.yaml](ci/workflow/lint.yaml)
- [ci/workflow/sft.yaml](ci/workflow/sft.yaml)
- [ci/workflow/unit_test.yaml](ci/workflow/unit_test.yaml)
- [examples/v1/config/agentic_rl_qwen3p5vl_mtp_ep_code.py](examples/v1/config/agentic_rl_qwen3p5vl_mtp_ep_code.py)
- [examples/v1/config/reasoning_rl_qwen3p5vl_mtp_ep.py](examples/v1/config/reasoning_rl_qwen3p5vl_mtp_ep.py)
- [setup.cfg](setup.cfg)
- [tests/model/test_glm53_25b_crop.py](tests/model/test_glm53_25b_crop.py)
- [tests/module/dispatcher/test_deepep.py](tests/module/dispatcher/test_deepep.py)
- [tests/module/dispatcher/test_noep.py](tests/module/dispatcher/test_noep.py)
- [tests/module/dispatcher/test_torch_all2all.py](tests/module/dispatcher/test_torch_all2all.py)
- [tests/ops/test_deepep_op.py](tests/ops/test_deepep_op.py)
- [tests/utils/test_dtensor.py](tests/utils/test_dtensor.py)
- [xtuner/engine/hooks/throughput_hook.py](xtuner/engine/hooks/throughput_hook.py)
- [xtuner/parallel/sequence/__init__.py](xtuner/parallel/sequence/__init__.py)
- [xtuner/parallel/sequence/attention.py](xtuner/parallel/sequence/attention.py)
- [xtuner/parallel/sequence/data_collate.py](xtuner/parallel/sequence/data_collate.py)
- [xtuner/parallel/sequence/reduce_loss.py](xtuner/parallel/sequence/reduce_loss.py)
- [xtuner/parallel/sequence/setup_distributed.py](xtuner/parallel/sequence/setup_distributed.py)
- [xtuner/tools/model_converters/make_glm53_25b_hf.py](xtuner/tools/model_converters/make_glm53_25b_hf.py)
- [xtuner/tools/process_untokenized_datasets_legacy.py](xtuner/tools/process_untokenized_datasets_legacy.py)
- [xtuner/v1/config/fsdp.py](xtuner/v1/config/fsdp.py)
- [xtuner/v1/module/dispatcher/__init__.py](xtuner/v1/module/dispatcher/__init__.py)
- [xtuner/v1/module/dispatcher/agrs.py](xtuner/v1/module/dispatcher/agrs.py)
- [xtuner/v1/module/dispatcher/base.py](xtuner/v1/module/dispatcher/base.py)
- [xtuner/v1/module/dispatcher/deepep.py](xtuner/v1/module/dispatcher/deepep.py)
- [xtuner/v1/module/dispatcher/torch_all2all.py](xtuner/v1/module/dispatcher/torch_all2all.py)
- [xtuner/v1/module/rms_norm/__init__.py](xtuner/v1/module/rms_norm/__init__.py)
- [xtuner/v1/module/rms_norm/layer_norm.py](xtuner/v1/module/rms_norm/layer_norm.py)
- [xtuner/v1/ops/comm/deepep_op.py](xtuner/v1/ops/comm/deepep_op.py)
- [xtuner/v1/utils/debug.py](xtuner/v1/utils/debug.py)
- [xtuner/v1/utils/dtensor.py](xtuner/v1/utils/dtensor.py)
- [xtuner/v1/utils/fsdp.py](xtuner/v1/utils/fsdp.py)
- [xtuner/v1/utils/nccl_process_group.py](xtuner/v1/utils/nccl_process_group.py)

</details>



This document covers XTuner's distributed training infrastructure and multi-dimensional parallelism strategies. It details how XTuner coordinates training across multiple devices using Fully Sharded Data Parallel (FSDP) and Hybrid Sharding Data Parallel (HSDP), device meshes, sequence parallelism (Ulysses), expert parallelism, MoE dispatchers (DeepEP, PyTorch all-to-all), and DTensor utilities.

## Device Mesh Architecture and FSDP/HSDP

XTuner organizes cluster devices into multi-dimensional grids to orchestrate orthogonal parallelism strategies. Management of these dimensions is centralized through `FSDPConfig`, which configures tensor parallelism, expert parallelism, sequence parallelism, and hierarchical sharding [xtuner/v1/config/fsdp.py:9-47]().

### Parallel Dimensions

- `tp_size`: Tensor parallel size for model weight sharding within local layers [xtuner/v1/config/fsdp.py:15]().
- `ep_size`: Expert parallel size for MoE expert distribution across ranks [xtuner/v1/config/fsdp.py:16]().
- `hsdp_sharding_size`: Sharding size for Hybrid Sharding Data Parallel (HSDP), enabling intra-node sharding and inter-node replication [xtuner/v1/config/fsdp.py:41-47]().
- `cpu_offload`: Enables CPU offloading for parameters/gradients; note that this is version-sensitive under PyTorch autograd stream assertions [xtuner/v1/config/fsdp.py:21-30]().

When `hsdp_sharding_size` is active, `model_post_init` validates that `ep_size` remains 1 [xtuner/v1/config/fsdp.py:45-48]().

### Diagram: Device Mesh & Sharding Coordination

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    N1["Configurable Parallelism Dimensions"]
    N2["Hybrid Sharding Data Parallel"]
    end

    subgraph CodeSpace["Code Entity Space"]
    C1["FSDPConfig<br/>xtuner.v1.config.fsdp.FSDPConfig"]
    C2["hsdp_sharding_size<br/>xtuner.v1.config.fsdp.FSDPConfig.hsdp_sharding_size"]
    C3["model_post_init<br/>xtuner.v1.config.fsdp.FSDPConfig.model_post_init"]
    C4["materialize_full<br/>xtuner.v1.utils.dtensor.materialize_full"]
    end

    N1 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
```

Sources: [xtuner/v1/config/fsdp.py:9-48](), [xtuner/v1/utils/dtensor.py:14-46]()

---

## DTensor Utilities and Tensor Interoperability

Because standard kernels, Triton implementations, and specialized math routines cannot directly consume distributed tensor classes (`DTensor`), XTuner provides utilities in `xtuner.v1.utils.dtensor` to unwrap, group, and inspect distributed tensors [xtuner/v1/utils/dtensor.py:14-153]().

### Key Functions

- `materialize_full(param, *, name="")`: Unwraps a parameter into a whole plain `torch.Tensor` for operations incompatible with `DTensor`. Rejects `Shard` placements to prevent silent data misalignment, while allowing `Replicate` parameters [xtuner/v1/utils/dtensor.py:14-46]().
- `group_tensors_by_device_mesh_and_placements(tensors)`: Groups a list of `DTensor` objects by their `(device_mesh, placements)` tuple [xtuner/v1/utils/dtensor.py:48-68]().
- `cal_total_norm(tensors, norm_type=2.0, foreach=None, dtype=torch.float32)`: Computes the total L2 norm across sharded mesh dimensions using `torch._foreach_norm` or vector norms with manual distributed `all_reduce` over sharded axes [xtuner/v1/utils/dtensor.py:71-127]().
- `is_evenly_distributed(dtensor)`: Checks if a `DTensor`'s global dimensions are evenly divisible across its sharded device mesh axes [xtuner/v1/utils/dtensor.py:129-153]().

Sources: [xtuner/v1/utils/dtensor.py:14-153]()

---

## Sequence Parallelism (Ulysses)

XTuner implements Ulysses-style sequence parallelism to handle long contexts by splitting tokens across a dedicated sequence parallel process group.

### Distributed Group Initialization

The sequence parallel setup functions in `xtuner.parallel.sequence.setup_distributed` partition the world size into sequence parallel and data parallel groups [xtuner/parallel/sequence/setup_distributed.py:17-56]().

- `init_sequence_parallel(sequence_parallel_size)`: Asserts divisibility of `world_size` by `sequence_parallel_size` and constructs `_SEQUENCE_PARALLEL_GROUP` and `_DATA_PARALLEL_GROUP` [xtuner/parallel/sequence/setup_distributed.py:17-55]().
- `init_inner_sequence_parallel(inner_sequence_parallel_size)`: Builds inner groups when the sequence parallel size does not cleanly divide the attention head count [xtuner/parallel/sequence/setup_distributed.py:57-82]().

```mermaid
flowchart TD
    Start["init_sequence_parallel(sp_size)"] --> CheckDiv["world_size % sp_size == 0"]
    CheckDiv --> Loop["Iterate num_sequence_parallel_groups"]
    Loop --> CreateSP["dist.new_group(ranks)"]
    CreateSP --> StoreSP["Assign _SEQUENCE_PARALLEL_GROUP"]
    StoreSP --> CreateDP["Build orthogonal _DATA_PARALLEL_GROUP"]
```

Sources: [xtuner/parallel/sequence/setup_distributed.py:17-56]()

---

## Expert Parallelism and MoE Dispatchers

Mixture of Experts (MoE) models distribute routed tokens across expert parallel ranks using specialized dispatchers. XTuner supports both high-performance NVLink/RDMA communication via DeepEP and standard communication via PyTorch All-to-All.

### DeepEP Dispatcher

DeepEP utilizes customized GPU buffers and autograd functions for efficient token dispatching and combining [xtuner/v1/ops/comm/deepep_op.py:28-200](), [xtuner/v1/module/dispatcher/deepep.py:81-205]().

- `get_deepep_buffer(group, hidden_bytes)`: Allocates or retrieves a shared NVLink/RDMA `Buffer` instance based on dispatch and combine configuration size hints [xtuner/v1/ops/comm/deepep_op.py:28-58]().
- `get_low_latency_buffer(...)`: Manages lower-latency ring/RDMA buffers for decoding workloads with bounded dispatch token counts [xtuner/v1/ops/comm/deepep_op.py:61-117]().
- `DeepEPDispatch`: A `torch.autograd.Function` handling asynchronous forward dispatch and backward communication synchronization via `dispatch_forward` and `dispatch_backward` [xtuner/v1/module/dispatcher/deepep.py:81-166]().

### Torch All-to-All Dispatcher

The standard PyTorch implementation `xtuner.v1.module.dispatcher.torch_all2all` follows these phases:
1. Permute hidden states along the expert dimension [xtuner/v1/module/dispatcher/torch_all2all.py:34]().
2. Communicate routing histogram sizes via `dist.all_to_all_single` to determine `input_splits` and `output_splits` [xtuner/v1/module/dispatcher/torch_all2all.py:85-115]().
3. Execute `_AsyncDispatch` to perform asynchronous communication across the process group [xtuner/v1/module/dispatcher/torch_all2all.py:118-154]().

### Diagram: MoE Dispatch Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    N1["MoE Token Routing & Dispatch"]
    N2["Low-Latency Buffer Allocation"]
    end

    subgraph CodeSpace["Code Entity Space"]
    C1["DeepEPDispatch<br/>xtuner.v1.module.dispatcher.deepep.DeepEPDispatch"]
    C2["dispatch_forward<br/>xtuner.v1.ops.comm.deepep_op.dispatch_forward"]
    C3["_AsyncDispatch<br/>xtuner.v1.module.dispatcher.torch_all2all._AsyncDispatch"]
    C4["_dispatch<br/>xtuner.v1.module.dispatcher.torch_all2all._dispatch"]
    end

    N1 --> C1
    C1 --> C2
    N2 --> C3
    C3 --> C4
```

Sources: [xtuner/v1/ops/comm/deepep_op.py:28-177](), [xtuner/v1/module/dispatcher/deepep.py:81-166](), [xtuner/v1/module/dispatcher/torch_all2all.py:80-154]()

---

## Communication Primitives Summary

| Parallel Strategy / Primitive | Module / Class Path | Core Role |
| :--- | :--- | :--- |
| **FSDP / HSDP Config** | `xtuner.v1.config.fsdp.FSDPConfig` | Parameter sharding, hybrid replication, offloading [xtuner/v1/config/fsdp.py:9-47]() |
| **DTensor Materialization** | `xtuner.v1.utils.dtensor.materialize_full` | Unwrapping DTensors to plain tensors for non-distributed kernels [xtuner/v1/utils/dtensor.py:14-46]() |
| **Sequence Parallelism** | `xtuner.parallel.sequence.setup_distributed` | Group setup for Ulysses sequence and data parallelism [xtuner/parallel/sequence/setup_distributed.py:17-56]() |
| **DeepEP Dispatch** | `xtuner.v1.module.dispatcher.deepep.DeepEPDispatch` | High-throughput NVLink/RDMA token routing for MoE [xtuner/v1/module/dispatcher/deepep.py:81-166]() |
| **Torch All-to-All Dispatch** | `xtuner.v1.module.dispatcher.torch_all2all._AsyncDispatch` | PyTorch native asynchronous all-to-all communication [xtuner/v1/module/dispatcher/torch_all2all.py:118-154]() |

Sources: [xtuner/v1/config/fsdp.py:9-47](), [xtuner/v1/utils/dtensor.py:14-46](), [xtuner/parallel/sequence/setup_distributed.py:17-56](), [xtuner/v1/module/dispatcher/deepep.py:81-166](), [xtuner/v1/module/dispatcher/torch_all2all.py:118-154]()

---

# Page: GLM-5 Models and Sparse MLA

# GLM-5 Models and Sparse MLA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/v1/config/sft_glm53.py](examples/v1/config/sft_glm53.py)
- [examples/v1/config/sft_glm53_vl.py](examples/v1/config/sft_glm53_vl.py)
- [examples/v1/config/sft_glm5p2.py](examples/v1/config/sft_glm5p2.py)
- [examples/v1/scripts/sft_glm53_tiny.sh](examples/v1/scripts/sft_glm53_tiny.sh)
- [examples/v1/scripts/sft_glm53_vl_tiny.sh](examples/v1/scripts/sft_glm53_vl_tiny.sh)
- [tests/model/test_glm52_indexer_chunk.py](tests/model/test_glm52_indexer_chunk.py)
- [tests/model/test_glm53_checkpoint_parity.py](tests/model/test_glm53_checkpoint_parity.py)
- [tests/model/test_glm53_compose.py](tests/model/test_glm53_compose.py)
- [tests/model/test_glm53_mtp_local_future_embeddings.py](tests/model/test_glm53_mtp_local_future_embeddings.py)
- [tests/model/test_glm53_projection_precision.py](tests/model/test_glm53_projection_precision.py)
- [tests/model/test_glm53_shared_mtp_depth.py](tests/model/test_glm53_shared_mtp_depth.py)
- [tests/model/test_glm53_text_moe.py](tests/model/test_glm53_text_moe.py)
- [tests/model/test_logits_metrics.py](tests/model/test_logits_metrics.py)
- [tests/module/attention/test_dsa_mla.py](tests/module/attention/test_dsa_mla.py)
- [tests/ops/test_deep_select_dsa_topk.py](tests/ops/test_deep_select_dsa_topk.py)
- [tests/ops/test_flash_mla_sparse.py](tests/ops/test_flash_mla_sparse.py)
- [tests/ops/test_tilelang_dsa_topk_chunk.py](tests/ops/test_tilelang_dsa_topk_chunk.py)
- [xtuner/v1/model/compose/glm53/__init__.py](xtuner/v1/model/compose/glm53/__init__.py)
- [xtuner/v1/model/compose/glm53/glm53_config.py](xtuner/v1/model/compose/glm53/glm53_config.py)
- [xtuner/v1/model/moe/glm52/dsa_mla.py](xtuner/v1/model/moe/glm52/dsa_mla.py)
- [xtuner/v1/model/moe/glm52/indexer_chunk.py](xtuner/v1/model/moe/glm52/indexer_chunk.py)
- [xtuner/v1/model/moe/glm53/__init__.py](xtuner/v1/model/moe/glm53/__init__.py)
- [xtuner/v1/ops/sparse_mla/__init__.py](xtuner/v1/ops/sparse_mla/__init__.py)
- [xtuner/v1/ops/sparse_mla/cudnn_dsa.py](xtuner/v1/ops/sparse_mla/cudnn_dsa.py)
- [xtuner/v1/ops/sparse_mla/flash_mla.py](xtuner/v1/ops/sparse_mla/flash_mla.py)
- [xtuner/v1/ops/sparse_mla/lmdeploy_fp8_index.py](xtuner/v1/ops/sparse_mla/lmdeploy_fp8_index.py)
- [xtuner/v1/ops/sparse_mla/protocol.py](xtuner/v1/ops/sparse_mla/protocol.py)
- [xtuner/v1/ops/sparse_mla/pytorch.py](xtuner/v1/ops/sparse_mla/pytorch.py)
- [xtuner/v1/ops/sparse_mla/tilelang.py](xtuner/v1/ops/sparse_mla/tilelang.py)

</details>



This page provides full technical documentation for the GLM-5 model family (`GLM-5.2` and `GLM-5.3-Flash`) within XTuner V1. It details DeepSeek Sparse Attention (DSA) mechanisms, indexer chunking strategies, multi-backend Sparse Multi-Latent Attention (Sparse MLA) integration (`tilelang`, `flash_mla`, `cudnn`, `pytorch`), decoder layers, mixture-of-experts (MoE) routing, multi-modal compose configs, and corresponding test suites.

---

## 1. GLM-5 Model Family Architecture

The GLM-5 architecture series introduces high-efficiency sparse attention mechanisms and Mixture-of-Experts (MoE) structures tailored for extreme-scale training and long-sequence inference. XTuner V1 divides model definitions into text-only MoE backbones (`Glm53TextMoEConfig`) and multimodal compose configurations (`Glm53BaseConfig`) which integrate vision encoders and multi-modal projectors [xtuner/v1/model/compose/glm53/glm53_config.py:79-104]().

### Model Family Overview

| Model Version | Attention Mechanism | Indexer Backbone | Supported Backends | Multimodal Support |
| :--- | :--- | :--- | :--- | :--- |
| **GLM-5.2** | DSA Multi-Latent Attention | `DSAIndexer` | `torch`, `tilelang`, `deep_gemm_fp8`, `cute_dsl` | Text-focused / SFT recipes |
| **GLM-5.3-Flash** | NoPE DSA / KPool MLA | `KPoolIndexer` | `flash_mla_cudnn`, `tilelang`, `torch` | Native VIO/VL (`Glm53BaseConfig`) |

```mermaid
graph TD
    sub5[""Natural Language Space: GLM-5 Compose & Configs""] --> code5[""Code Entity Space: Model Classes""]
    
    sub5 -- "GLM-5.3 VLM Checkpoint" --> code5
    code5 -->|Builds| A[""Glm53BaseConfig (xtuner/v1/model/compose/glm53/glm53_config.py:79)""]
    A -->|Delegates Text| B[""Glm53TextMoEConfig (xtuner/v1/model/moe/glm53/glm53.py:3)""]
    A -->|Delegates Vision| C[""Glm53VisionConfig (xtuner/v1/model/compose/glm53/glm53_config.py:28)""]
    A -->|Delegates Projector| D[""Glm53ProjectorConfig (xtuner/v1/model/compose/glm53/glm53_config.py:58)""]
    A -->|Instantiates| E[""Glm53ForConditionalGeneration (xtuner/v1/model/compose/glm53/modeling_glm53.py:3)""]
```

Sources:
- `xtuner/v1/model/compose/glm53/glm53_config.py:28-156`
- `xtuner/v1/model/moe/glm53/__init__.py:1-15`

---

## 2. DeepSeek Sparse Attention (DSA) and Indexer Chunking

DeepSeek Sparse Attention (DSA) optimizes Multi-Latent Attention by sparsifying KV cache lookup through dynamic token indexing. 

### DSA Indexer Implementation

The `DSAIndexer` computes top-$k$ key indices for local query chunks by projecting hidden representations, applying rotary position embeddings (RoPE), and evaluating routing weights [xtuner/v1/model/moe/glm52/dsa_mla.py:78-160]().

```mermaid
graph TD
    sub2[""Natural Language Space: DSA Indexing Pipeline""] --> code2[""Code Entity Space: DSAIndexer Operations""]
    
    code2 -->|Input Tensors| F[""hidden_states & q_resid (xtuner/v1/model/moe/glm52/dsa_mla.py:110)""]
    F --> G[""wq_b & wk projections (xtuner/v1/model/moe/glm52/dsa_mla.py:101)""]
    G --> H[""mla_apply_rotary_pos_emb (xtuner/v1/model/moe/glm52/dsa_mla.py:153)""]
    H --> I[""weights_proj (xtuner/v1/model/moe/glm52/dsa_mla.py:106)""]
    I --> J[""DSATopKIndicesProtocol (xtuner/v1/ops/sparse_mla/protocol.py:45)""]
    J --> K[""dsa_topk_indices (xtuner/v1/ops/sparse_mla/__init__.py:88)""]
```

### Indexer Backends and Chunking Strategies
Indexers support multiple execution engines defined by `DSAIndexerBackend` and `KPoolIndexerBackend` [xtuner/v1/ops/sparse_mla/protocol.py:12-17](). Query chunking (`topk_query_chunk_size`) limits transient query-KV logit tensor footprints during large sequence processing [xtuner/v1/model/moe/glm52/dsa_mla.py:71-76]().

- `torch`: Tensorized fallback supporting autograd and fullgraph compilation [xtuner/v1/ops/sparse_mla/pytorch.py:50-75]().
- `tilelang`: High-performance custom Triton/TileLang kernels [xtuner/v1/ops/sparse_mla/tilelang.py:149-181]().
- `deep_gemm_fp8`: FP8 MQA scoring matching LMDeploy contracts [xtuner/v1/ops/sparse_mla/lmdeploy_fp8_index.py]().
- `cute_dsl`: NVIDIA Cutlass DSL integration (`nvidia-cutlass-dsl==4.5.2`) [xtuner/v1/ops/sparse_mla/__init__.py:70-74]().
- `tilelang_deepselect`: Radix-select based selection via DeepSelect [xtuner/v1/ops/sparse_mla/__init__.py:62-65]().

Sources:
- `xtuner/v1/model/moe/glm52/dsa_mla.py:50-160`
- `xtuner/v1/ops/sparse_mla/protocol.py:9-103`
- `xtuner/v1/ops/sparse_mla/__init__.py:55-86`

---

## 3. Sparse Multi-Latent Attention (Sparse MLA) Op Backends

Sparse MLA evaluates attention over selected sparse index subsets rather than full history windows. XTuner V1 defines a unified protocol (`SparseMLAProtocol`) dispatched across multiple compiled backends [xtuner/v1/ops/sparse_mla/protocol.py:34-42]().

### Backend Dispatch Table

| Backend Name | Dispatch Function | Requirements / Constraints |
| :--- | :--- | :--- |
| `torch` | `torch_sparse_mla` [xtuner/v1/ops/sparse_mla/__init__.py:23-24]() | Reference PyTorch implementation, supports compilation |
| `tilelang` | `tilelang_sparse_mla` [xtuner/v1/ops/sparse_mla/tilelang.py:17]() | CUDA, `bfloat16`, topk divisible by 64, dimensions `(576, 512)` or `(512, 512)` |
| `cudnn_dsa` | `cudnn_dsa_sparse_mla` [xtuner/v1/ops/sparse_mla/__init__.py:29-32]() | Sm_90+ (Hopper), FlashMLA forward with cuDNN backward |
| `flash_mla` | `flash_mla_sparse_mla` [xtuner/v1/ops/sparse_mla/__init__.py:33-36]() | FlashMLA optimized sparse attention kernels |
| `flash_mla_cudnn`| `flash_mla_cudnn_sparse_mla` [xtuner/v1/ops/sparse_mla/__init__.py:37-40]() | Combined FlashMLA forward and cuDNN backward |

The core Sparse MLA output structure returns raw un-projected attention outputs and logsumexp values [xtuner/v1/ops/sparse_mla/protocol.py:20-32]():
```python
class SparseMLAOutputs(NamedTuple):
    raw_output: torch.Tensor
    softmax_lse: torch.Tensor
```[xtuner/v1/ops/sparse_mla/protocol.py:20-32]()

Sources:
- `xtuner/v1/ops/sparse_mla/__init__.py:22-53`
- `xtuner/v1/ops/sparse_mla/protocol.py:20-43`
- `xtuner/v1/ops/sparse_mla/tilelang.py:17-60`

---

## 4. Decoder Layers and Multi-Head Cross-Attention / MoE Integration

GLM-5 decoder layers combine sparse attention blocks with Mixture-of-Experts (MoE) feed-forward networks. 

### Layer Structures
- **GLM-5.2 Dense/MoE Layers**: Incorporates `DSAMLAConfig` attention modules and standard SwiGLU FFN or MoE routers [tests/module/attention/test_dsa_mla.py:33-34]().
- **GLM-5.3-Flash Layers**: Utilizes `Glm53DenseDecoderLayer` and `Glm53MoEDecoderLayer` built around `NoPEDSAMLAConfig` and `KPoolIndexer` [xtuner/v1/model/moe/glm53/__init__.py:1-5]().

Sources:
- `xtuner/v1/model/moe/glm52/decoder_layer.py`
- `xtuner/v1/model/moe/glm53/__init__.py:1-15`

---

## 5. Configuration Recipes and Testing

XTuner provides complete configuration templates for supervised fine-tuning (SFT) of GLM-5 models, alongside extensive regression tests.

### Configuration Examples
- **GLM-5.2 SFT Config**: `examples/v1/config/sft_glm5p2.py` sets up AdamW/Muon optimizers, FSDP, dynamic chunk loss modes (`CELossConfig`), and indexer top-$k$ query chunking [examples/v1/config/sft_glm5p2.py:46-83]().
- **GLM-5.3-Flash SFT Config**: `examples/v1/config/sft_glm53.py` configures text-only MoE training with `flash_mla_cudnn` attention backends [examples/v1/config/sft_glm53.py:44-61]().
- **GLM-5.3-Flash VL SFT Config**: `examples/v1/config/sft_glm53_vl.py` builds multimodal training loops using `Glm53BaseConfig`, `VLMJsonlDataset`, and `glm53_vl_sft_collator` [examples/v1/config/sft_glm53_vl.py:60-111]().

### Test Suites
Verification of numerical parity, backward gradients, and sequence parallel consistency is centralized in `tests/module/attention/test_dsa_mla.py` [tests/module/attention/test_dsa_mla.py:1-20]():
- `TestTorchSparseMLA`: Validates PyTorch fallback padding, `int32` indices, and gradient backpropagation [tests/module/attention/test_dsa_mla.py:3-4]().
- `TestDSAAttention`: Verifies causal boundary masking, indexer freezing contracts, checkpoint isolation, and unabsorbed MLA output parity [tests/module/attention/test_dsa_mla.py:5-11]().
- `TestAcceleratedSparseMLA`: Checks numerical tolerances between TileLang, cuDNN DSA, and PyTorch backends [tests/module/attention/test_dsa_mla.py:12-15]().
- `TestDSASequenceParallel`: Tests sequence parallel sharding across query ranks [tests/module/attention/test_dsa_mla.py:16-19]().

Sources:
- `examples/v1/config/sft_glm5p2.py:40-157`
- `examples/v1/config/sft_glm53.py:37-61`
- `examples/v1/config/sft_glm53_vl.py:47-111`
- `tests/module/attention/test_dsa_mla.py:1-20`

---

# Page: Training Workflows

# Training Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/rl/test_rl_colocate_trainer.py](tests/rl/test_rl_colocate_trainer.py)
- [tests/rl/test_rl_disaggregated_trainer.py](tests/rl/test_rl_disaggregated_trainer.py)
- [tests/rl/test_rl_trainer_checkpoint.py](tests/rl/test_rl_trainer_checkpoint.py)
- [xtuner/v1/rl/rollout/controller.py](xtuner/v1/rl/rollout/controller.py)
- [xtuner/v1/rl/rollout/lmdeploy.py](xtuner/v1/rl/rollout/lmdeploy.py)
- [xtuner/v1/rl/rollout/sglang.py](xtuner/v1/rl/rollout/sglang.py)
- [xtuner/v1/rl/rollout/utils.py](xtuner/v1/rl/rollout/utils.py)
- [xtuner/v1/rl/rollout/vllm.py](xtuner/v1/rl/rollout/vllm.py)
- [xtuner/v1/rl/rollout/worker.py](xtuner/v1/rl/rollout/worker.py)
- [xtuner/v1/train/cli/sft.py](xtuner/v1/train/cli/sft.py)
- [xtuner/v1/train/rl_trainer.py](xtuner/v1/train/rl_trainer.py)

</details>



Training Workflows in XTuner encompass the different training paradigms and execution patterns supported by the framework. XTuner V1 provides two primary training workflows: Supervised Fine-tuning (SFT) and Reinforcement Learning (RL). This document explains the architecture, components, and execution flow of these training workflows, including their configuration, orchestration, and distributed execution strategies.

## Overview

XTuner V1 supports two distinct training workflows, each optimized for different training paradigms and computational requirements. The framework provides unified configuration interfaces while maintaining specialized execution paths for optimal performance.

### XTuner V1 Training Workflow Architecture

```mermaid
flowchart TD
    subgraph "Configuration_Layer"
        TrainerConfig["TrainerConfig"]
        RLTrainerConfig["BaseRLTrainerConfig"]
        ModelConfig["Model Configs<br/>(TransformerConfig, MoEConfig)"]
        DataConfig["Dataset Configs<br/>(DatasetConfig, DataloaderConfig)"]
        LossConfig["Loss Configs<br/>(CELossConfig, BaseLossConfig)"]
    end
    
    subgraph "SFT_Workflow"
        Trainer["Trainer"]
        TrainEngine["TrainEngine"]
        FSDPTraining["FSDP Distributed Training"]
        DataLoader["Dataloader"]
        
        TrainerConfig --> Trainer
        Trainer --> TrainEngine
        TrainEngine --> FSDPTraining
        DataLoader --> Trainer
    end
    
    subgraph "RL_Workflow"
        RLTrainer["RLTrainer"]
        RayCluster["Ray Cluster"]
        RolloutWorkers["Rollout Workers<br/>(LMDeployWorker, vLLMWorker)"]
        TrainingWorkers["Training Workers<br/>(WorkerConfig)"]
        AgentLoopManager["AgentLoopManager"]
        ReplayBuffer["ReplayBuffer"]
        
        RLTrainerConfig --> RLTrainer
        RLTrainer --> RayCluster
        RayCluster --> RolloutWorkers
        RayCluster --> TrainingWorkers
        RayCluster --> AgentLoopManager
        AgentLoopManager --> ReplayBuffer
    end
    
    ModelConfig --> TrainerConfig
    ModelConfig --> RLTrainerConfig
    DataConfig --> TrainerConfig
    DataConfig --> RLTrainerConfig
    LossConfig --> TrainerConfig
    LossConfig --> RLTrainerConfig
```

Sources:
- [xtuner/v1/train/trainer.py:306-382]()
- [xtuner/v1/train/rl_trainer.py:186-258]()
- [xtuner/v1/engine/train_engine.py:141-168]()
- [xtuner/v1/rl/rollout/worker.py:88-142]()

## Training Execution Flow

XTuner V1 provides two distinct execution flows depending on the training paradigm. The `Trainer` class handles supervised fine-tuning with FSDP, while the `RLTrainer` class (and its disaggregated variant `RLDisaggregatedTrainer`) orchestrates distributed reinforcement learning with Ray.

### SFT Training Execution Flow

The SFT workflow utilizes `TrainEngine` to encapsulate the model, optimizer, and scheduler. The training loop is managed by `Trainer.fit()`, which handles gradient accumulation, micro-batching, and checkpointing.

```mermaid
sequenceDiagram
    participant Trainer as "Trainer"
    participant Engine as "TrainEngine"
    participant Model as "BaseModel (Dense/MoE)"
    participant FSDP as "torch.distributed.fsdp"
    
    Trainer->>Engine: build_model()
    Engine->>Model: model_cfg.build()
    Model->>FSDP: fully_shard(fsdp_cfg)
    
    loop Training Steps
        Trainer->>Engine: train_step(data_batches)
        Engine->>Model: _maybe_precompute_float8_dynamic_scale_for_fsdp()
        loop Micro-batches
            Engine->>Model: forward(seq_ctx, loss_ctx)
            Model->>Engine: ModelOutputs (loss, logits)
            Engine->>Engine: backward()
        end
        Engine->>Engine: step_optimizer()
        Engine->>Trainer: TrainStepInfo
    end
```

Sources:
- [xtuner/v1/train/trainer.py:803-880]()
- [xtuner/v1/engine/train_engine.py:199-235]()

### RL Training Execution Flow

The RL workflow uses a multi-phase loop (generate, train, sync) orchestrated by `RLTrainer`. It leverages Ray actors to separate inference (Rollout) from training, often using disaggregated resources where rollout and training happen on different nodes.

```mermaid
sequenceDiagram
    participant RLTrainer as "RLTrainer"
    participant ALM as "AgentLoopManager"
    participant Rollout as "RolloutController"
    participant Training as "TrainingController"
    
    loop Training Epochs
        RLTrainer->>ALM: produce_batch() (Experience Generation)
        ALM->>Rollout: generate(rollout_state)
        Rollout->>ALM: RolloutState (with responses)
        ALM->>RLTrainer: ProduceBatchResult
        
        RLTrainer->>Training: fit(data_groups)
        Training->>Training: Compute RL Loss (e.g. GRPO/DAPO)
        
        RLTrainer->>Training: update_weights()
        Training->>Rollout: Synchronize Weights (NCCL/Socket)
    end
```

Sources:
- [xtuner/v1/train/rl_trainer.py:278-340]()
- [xtuner/v1/rl/agent_loop_manager/manager.py:100-145]()

## Model and Engine Architecture

XTuner V1 uses a `TrainEngine` approach that separates model management from training orchestration. Models are configured through dedicated config classes and managed by the engine.

### V1 Model Configuration Architecture

```mermaid
classDiagram
    class XTunerBaseModelConfig {
        +build()
        +hf_save_cfg: HFSaveCfg
        +compile_cfg
    }
    
    class TransformerConfig {
        +vocab_size
        +hidden_size
        +num_hidden_layers
    }
    
    class MoEConfig {
        +n_routed_experts
        +ep_size
        +router: GreedyRouterConfig | NoAuxRouterConfig
    }
    
    class TrainEngine {
        +model: BaseModel
        +optimizer: Optimizer
        +train_step(data_batches)
    }
    
    XTunerBaseModelConfig <|-- TransformerConfig
    TransformerConfig <|-- MoEConfig
    XTunerBaseModelConfig --> TrainEngine : model_cfg
```

Sources:
- [xtuner/v1/model/base.py:133-183]()
- [xtuner/v1/model/moe/moe.py:140-174]()
- [xtuner/v1/engine/train_engine.py:141-181]()

## Supervised Fine-tuning Workflow

The SFT workflow centers around the `Trainer` class. For details, see [Supervised Fine-Tuning Workflow](#3.1).

- **Loss Computation**: Uses `CELossConfig` for Cross Entropy loss with support for different reduction modes and chunking [xtuner/v1/loss/ce_loss.py:14-40]().
- **Gradient Accumulation**: Managed within `TrainEngine.train_step` based on `intra_layer_micro_batch` [xtuner/v1/engine/train_engine.py:195-210]().
- **Checkpointing**: Supports DCP (Distributed Checkpoint) for sharded saving via `save_dcp` and HF format for compatibility [xtuner/v1/engine/train_engine.py:99-106](), [xtuner/v1/train/trainer.py:120-131]().
- **Optimizers**: Supports advanced optimizers like `AdamW`, `Muon`, and `SwapAdamW` for memory efficiency.

Sources:
- [xtuner/v1/train/trainer.py:803-880]()
- [xtuner/v1/engine/train_engine.py:199-235]()

## Reinforcement Learning with Ray

The RL workflow uses `RLTrainer` or `RLDisaggregatedTrainer` to manage a distributed system of Ray actors. For details, see [Reinforcement Learning with Ray](#3.2).

- **Orchestration**: `RLTrainer` coordinates `RolloutController` for inference and `TrainingController` for policy updates [xtuner/v1/train/rl_trainer.py:278-310]().
- **Agent Loop**: `AgentLoopManager` handles the production of batches, managing the `ReplayBuffer` and interaction with the rollout system.
- **Rollout**: `RolloutWorker` (supporting `lmdeploy`, `vllm`, or `sglang` backends) runs inference servers to generate model responses [xtuner/v1/rl/rollout/worker.py:68-85]().
- **Weight Synchronization**: `TrainingController` binds to rollout targets to update weights via NCCL or other transport types.

Sources:
- [xtuner/v1/train/rl_trainer.py:186-258]()
- [xtuner/v1/rl/rollout/worker.py:88-142]()
- [xtuner/v1/rl/rollout/controller.py:30-67]()

## Configuration System and Setup

XTuner uses a Pydantic-based configuration system for strict validation and type safety. For details, see [Configuration System and Setup](#3.3).

- **Validation**: All config classes (e.g., `TrainerConfig`, `BaseRLTrainerConfig`) inherit from Pydantic's `BaseModel` [xtuner/v1/train/trainer.py:306-307]().
- **CLI Integration**: Uses `TrainingArguments` for CLI parsing and supports merging config options via `--cfg-options`.
- **HF Integration**: Models can be initialized from HuggingFace via `from_hf` and saved back using `save_hf` [xtuner/v1/model/base.py:155-180]().

Sources:
- [xtuner/v1/train/trainer.py:306-382]()
- [xtuner/v1/model/base.py:133-151]()

---

# Page: Supervised Fine-Tuning Workflow

# Supervised Fine-Tuning Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/scripts/test_sft_trainer.py](ci/scripts/test_sft_trainer.py)
- [docs/zh_cn/pretrain_sft/advanced_tutorial/loss.md](docs/zh_cn/pretrain_sft/advanced_tutorial/loss.md)
- [docs/zh_cn/pretrain_sft/tutorial/config.md](docs/zh_cn/pretrain_sft/tutorial/config.md)
- [docs/zh_cn/pretrain_sft/tutorial/llm_trainer.md](docs/zh_cn/pretrain_sft/tutorial/llm_trainer.md)
- [docs/zh_cn/pretrain_sft/tutorial/mllm_trainer.md](docs/zh_cn/pretrain_sft/tutorial/mllm_trainer.md)
- [tests/engine/test_dense_train_engine.py](tests/engine/test_dense_train_engine.py)
- [tests/engine/test_moe_train_engine.py](tests/engine/test_moe_train_engine.py)
- [tests/engine/test_moe_train_engine_float8.py](tests/engine/test_moe_train_engine_float8.py)
- [tests/loss/test_chunk_loss.py](tests/loss/test_chunk_loss.py)
- [tests/model/test_moe.py](tests/model/test_moe.py)
- [tests/resource/mllm_sft_video_example_data.jsonl](tests/resource/mllm_sft_video_example_data.jsonl)
- [tests/train/test_trainer.py](tests/train/test_trainer.py)
- [xtuner/v1/config/__init__.py](xtuner/v1/config/__init__.py)
- [xtuner/v1/engine/train_engine.py](xtuner/v1/engine/train_engine.py)
- [xtuner/v1/loss/base_loss_ctx.py](xtuner/v1/loss/base_loss_ctx.py)
- [xtuner/v1/loss/ce_loss.py](xtuner/v1/loss/ce_loss.py)
- [xtuner/v1/loss/chunk_loss.py](xtuner/v1/loss/chunk_loss.py)
- [xtuner/v1/model/base.py](xtuner/v1/model/base.py)
- [xtuner/v1/model/dense/dense.py](xtuner/v1/model/dense/dense.py)
- [xtuner/v1/model/moe/moe.py](xtuner/v1/model/moe/moe.py)
- [xtuner/v1/train/arguments/arguments.py](xtuner/v1/train/arguments/arguments.py)
- [xtuner/v1/train/cli/sft.py](xtuner/v1/train/cli/sft.py)
- [xtuner/v1/train/trainer.py](xtuner/v1/train/trainer.py)

</details>



## Purpose and Scope

This page describes the supervised fine-tuning (SFT) training workflow in XTuner V1, detailing the complete training loop from data loading through loss computation (`CELossConfig` [xtuner/v1/loss/ce_loss.py:22-37](), `CELossKwargs` [xtuner/v1/loss/ce_loss.py:78-88](), and `LMHeadLossContext` [xtuner/v1/loss/ce_loss.py:98-108]()), gradient accumulation, optimization (`AdamWConfig`, `MuonConfig` [xtuner/v1/train/arguments/arguments.py:11-12]()), checkpoint saving, and HuggingFace Trainer integration via `TrainingArguments` [xtuner/v1/train/arguments/arguments.py:38-111](). This covers standard SFT scenarios for both dense models (`Dense` [xtuner/v1/model/dense/dense.py:56]()) and Mixture of Experts models (`MoE` [xtuner/v1/model/moe/moe.py]()).

For reinforcement learning workflows using Ray-based distributed inference, see section 3.2. For underlying model architectures, see section 2.2. For data processing pipelines, see section 2.3.

Sources: `xtuner/v1/train/trainer.py` [xtuner/v1/train/trainer.py:1-2204](), `xtuner/v1/engine/train_engine.py` [xtuner/v1/engine/train_engine.py:1-623](), `xtuner/v1/loss/ce_loss.py` [xtuner/v1/loss/ce_loss.py:1-293]()

---

## Training Loop Architecture

The supervised fine-tuning workflow centers around two primary abstractions: `Trainer` (`xtuner/v1/train/trainer.py`) for orchestration and `TrainEngine` (`xtuner/v1/engine/train_engine.py`) for execution. The training loop manages epoch iteration, batch preparation, forward and backward passes, gradient clipping, optimizer steps, and checkpoint persistence.

### High-Level Training Flow (Code Entity Space)

```mermaid
graph TB
    subgraph "Orchestration Layer"
        TrainerConfig["TrainerConfig<br/>xtuner/v1/train/trainer.py"]
        Trainer["Trainer.fit()<br/>xtuner/v1/train/trainer.py"]
        DataIter["_data_iter()<br/>xtuner/v1/train/trainer.py"]
    end

    subgraph "Execution Layer"
        TrainEngine["TrainEngine.train_step()<br/>xtuner/v1/engine/train_engine.py"]
        BaseModel["BaseModel.forward()<br/>xtuner/v1/model/base.py"]
        DenseModel["Dense.forward()<br/>xtuner/v1/model/dense/dense.py"]
        MoEModel["MoE.forward()<br/>xtuner/v1/model/moe/moe.py"]
        Optimizer["torch.optim.Optimizer<br/>step_optimizer()"]
    end

    TrainerConfig --> Trainer
    Trainer --> DataIter
    DataIter -->|"ModelItem(seq_ctx, loss_ctx)"| TrainEngine
    TrainEngine --> BaseModel
    BaseModel --> DenseModel
    BaseModel --> MoEModel
    TrainEngine --> Optimizer
```

Sources: `xtuner/v1/train/trainer.py` [xtuner/v1/train/trainer.py:1-2204](), `xtuner/v1/engine/train_engine.py` [xtuner/v1/engine/train_engine.py:142-200](), `xtuner/v1/model/base.py` [xtuner/v1/model/base.py:1-188]()

---

## Core Training Components

### Trainer Class

The `Trainer` class serves as the top-level orchestration coordinator in `xtuner/v1/train/trainer.py`. It reads experiment metadata (`XTunerMeta`), initializes checkpoint state via `ExpInfo`, builds the training engine, manages learning rate schedules, and triggers periodic checkpoint saves.

### TrainEngine Class

The `TrainEngine` class defined in `xtuner/v1/engine/train_engine.py` manages the underlying model instance, optimizer, and training step execution:

```mermaid
graph LR
    subgraph "xtuner/v1/engine/train_engine.py"
        TE["TrainEngine"]
        Model["model: BaseModel<br/>fully_shard(fsdp_cfg)"]
        Optim["optimizer: torch.optim.Optimizer"]
        Step["train_step(data_batches: list[ModelItem])"]
    end

    subgraph "xtuner/v1/loss/ce_loss.py"
        LossCtx["CELossContext"]
    end

    TE --> Model
    TE --> Optim
    TE --> Step
    Step --> LossCtx
```

Sources: `xtuner/v1/engine/train_engine.py` [xtuner/v1/engine/train_engine.py:142-185](), `xtuner/v1/train/trainer.py` [xtuner/v1/train/trainer.py:1-2204]()

---

## Training Step Execution

The core execution of a training iteration is handled inside `TrainEngine.train_step()` [xtuner/v1/engine/train_engine.py:200](), which processes micro-batches under gradient accumulation rules.

### Sequence of Operations

1. **Batch Preparation**: Dataloaders yield sequences which are wrapped into `SequenceContext` instances (`xtuner/v1/data_proto/sequence_context.py`) [xtuner/v1/train/trainer.py:1]().
2. **Loss Context Building**: Loss configurations (`CELossConfig`) construct a `CELossContext` containing shifted labels and weights [xtuner/v1/loss/ce_loss.py:50-76]().
3. **Forward Pass**: The model (`Dense` [xtuner/v1/model/dense/dense.py:56]() or `MoE` [xtuner/v1/model/moe/moe.py]()) evaluates the input tokens and returns `ModelOutputs` containing the computed loss [xtuner/v1/model/dense/dense.py:77-124]().
4. **Backward Pass**: Gradients are accumulated across micro-batches governed by `grad_accumulation_steps()` [xtuner/v1/engine/train_engine.py:196-198]().
5. **Gradient Clipping and Optimization**: `clip_grad_norm()` computes total norms [xtuner/v1/engine/train_engine.py:327](), and `step_optimizer()` executes parameter updates [xtuner/v1/engine/train_engine.py:350]().

Sources: `xtuner/v1/engine/train_engine.py` [xtuner/v1/engine/train_engine.py:182-362](), `xtuner/v1/loss/ce_loss.py` [xtuner/v1/loss/ce_loss.py:50-76]()

---

## Loss Computation and Reductions

XTuner implements cross-entropy loss via `CELossConfig`, `CELossKwargs`, and `LMHeadLossContext` in `xtuner/v1/loss/ce_loss.py` [xtuner/v1/loss/ce_loss.py:22-108]().

### Loss Pipeline and Context Mapping (Code Entity Space)

```mermaid
graph TB
    subgraph "xtuner/v1/loss/ce_loss.py"
        Config["CELossConfig<br/>mode: 'eager' | 'chunk' | 'liger'<br/>loss_reduction: 'token' | 'sample' | 'square'"]
        Kwargs["CELossKwargs<br/>shifted_labels: torch.Tensor<br/>loss_weight: torch.Tensor"]
        Context["LMHeadLossContext<br/>build_batches()"]
    end

    subgraph "xtuner/v1/loss/chunk_loss.py"
        Chunk["ChunkLoss<br/>Segment-based forward/backward"]
    end

    subgraph "xtuner/v1/model/dense/dense.py"
        Dense["Dense.forward()<br/>Computes loss via LMHead"]
    end

    Config -->|"build()"| Kwargs
    Kwargs --> Context
    Context --> Chunk
    Context --> Dense
```

### Reduction Strategies

The `loss_reduction` attribute in `CELossConfig` [xtuner/v1/loss/ce_loss.py:36]() supports three modes:
- **`token`**: Averages loss uniformly across all valid (non-ignored) tokens (`loss_weight = torch.ones_like(shifted_labels)`) [xtuner/v1/loss/ce_loss.py:136-137]().
- **`sample`**: Weights individual tokens inversely to the number of valid tokens in their respective sample (`1.0 / num_grad_tokens`) [xtuner/v1/loss/ce_loss.py:155]().
- **`square`**: Weights samples by the inverse square root of valid token counts (`1.0 / torch.sqrt(num_grad_tokens.float())`) [xtuner/v1/loss/ce_loss.py:157]().

Sources: `xtuner/v1/loss/ce_loss.py` [xtuner/v1/loss/ce_loss.py:22-168](), `xtuner/v1/loss/chunk_loss.py` [xtuner/v1/loss/chunk_loss.py:1-58]()

---

## Advanced Optimizers

Training configurations can select between standard optimizers and specialized alternatives via `TrainingArguments` [xtuner/v1/train/arguments/arguments.py:38-111]().

- **`AdamW`**: Configured via `AdamWConfig` [xtuner/v1/train/arguments/arguments.py:129]() with configurable learning rate (`lr`), weight decay, and foreach acceleration flags.
- **`Muon`**: Configured via `MuonConfig` [xtuner/v1/train/arguments/arguments.py:131]() to implement Newton-Schulz iteration updates for 2D tensor parameters, keeping `AdamW` for 1D biases and embeddings.

Sources: `xtuner/v1/train/arguments/arguments.py` [xtuner/v1/train/arguments/arguments.py:128-133](), `xtuner/v1/config/optim.py` [xtuner/v1/config/optim.py:1-160]()

---

## Checkpoint Management

XTuner handles state persistence through distributed checkpointing (DCP) and HuggingFace safetensors export.

- **Distributed Checkpoints**: Managed by `TrainEngine` using PyTorch DCP routines (`save_dcp` / `load_dcp`) [tests/train/test_trainer.py:97-100]() alongside asynchronous daemon support [xtuner/v1/train/trainer.py:52-56]().
- **HuggingFace Saving**: Activated periodically through `trainer.py` [tests/train/test_trainer.py:140-186]() to serialize model weights into standard HuggingFace format using `save_hf()` [tests/train/test_trainer.py:74-84]().

Sources: `xtuner/v1/train/trainer.py` [xtuner/v1/train/trainer.py:1-2204](), `xtuner/v1/engine/train_engine.py` [xtuner/v1/engine/train_engine.py:389-475](), `tests/train/test_trainer.py` [tests/train/test_trainer.py:74-111]()

---

## HuggingFace Trainer Integration

`TrainingArguments` parses command-line parameters and translates configuration options into concrete runtime configurations (`to_trainer_config()`) [xtuner/v1/train/arguments/arguments.py:124](). It wires model configurations, loss functions (`CELossConfig`) [xtuner/v1/train/arguments/arguments.py:84](), dataloaders [xtuner/v1/train/arguments/arguments.py:67](), and optimizer selections into the unified trainer framework.

Sources: `xtuner/v1/train/arguments/arguments.py` [xtuner/v1/train/arguments/arguments.py:38-147]()

---

# Page: Reinforcement Learning with Ray

# Reinforcement Learning with Ray

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/xtuner-custom-judger/SKILL.md](.claude/skills/xtuner-custom-judger/SKILL.md)
- [docs/en/rl/advanced_tutorial/loss.md](docs/en/rl/advanced_tutorial/loss.md)
- [docs/en/rl/tutorial/rl_grpo_trainer.md](docs/en/rl/tutorial/rl_grpo_trainer.md)
- [docs/zh_cn/get_started/grpo.md](docs/zh_cn/get_started/grpo.md)
- [docs/zh_cn/rl/advanced_tutorial/agent_loop.md](docs/zh_cn/rl/advanced_tutorial/agent_loop.md)
- [docs/zh_cn/rl/advanced_tutorial/judger.md](docs/zh_cn/rl/advanced_tutorial/judger.md)
- [docs/zh_cn/rl/tutorial/rl_grpo_trainer.md](docs/zh_cn/rl/tutorial/rl_grpo_trainer.md)
- [tests/model/test_ep_load_metrics.py](tests/model/test_ep_load_metrics.py)
- [tests/model/test_fsdp_checkpoint.py](tests/model/test_fsdp_checkpoint.py)
- [tests/model/test_glm52_mtp_checkpoint_repro.py](tests/model/test_glm52_mtp_checkpoint_repro.py)
- [tests/model/test_recompute.py](tests/model/test_recompute.py)
- [tests/rl/conftest.py](tests/rl/conftest.py)
- [tests/rl/test_judger.py](tests/rl/test_judger.py)
- [tests/rl/test_multi_task_agent_loop_manager.py](tests/rl/test_multi_task_agent_loop_manager.py)
- [tests/rl/test_prepare_train_data.py](tests/rl/test_prepare_train_data.py)
- [tests/rl/test_producer.py](tests/rl/test_producer.py)
- [tests/rl/test_replay_buffer.py](tests/rl/test_replay_buffer.py)
- [tests/rl/test_rl_colocate_trainer.py](tests/rl/test_rl_colocate_trainer.py)
- [tests/rl/test_rl_disaggregated_trainer.py](tests/rl/test_rl_disaggregated_trainer.py)
- [tests/rl/test_rl_trainer_checkpoint.py](tests/rl/test_rl_trainer_checkpoint.py)
- [tests/rl/test_rollout_logic.py](tests/rl/test_rollout_logic.py)
- [tests/rl/test_single_turn_agent_loop.py](tests/rl/test_single_turn_agent_loop.py)
- [tests/rl/test_update_weight_colocate.py](tests/rl/test_update_weight_colocate.py)
- [tests/rl/test_update_weight_disaggregated.py](tests/rl/test_update_weight_disaggregated.py)
- [tests/utils/test_activation_offload.py](tests/utils/test_activation_offload.py)
- [xtuner/v1/data_proto/rl_data.py](xtuner/v1/data_proto/rl_data.py)
- [xtuner/v1/datasets/rl_tokenize_fn/__init__.py](xtuner/v1/datasets/rl_tokenize_fn/__init__.py)
- [xtuner/v1/datasets/rl_tokenize_fn/qwen3_vl_tokenize_fn.py](xtuner/v1/datasets/rl_tokenize_fn/qwen3_vl_tokenize_fn.py)
- [xtuner/v1/datasets/rl_tokenize_fn/text_tokenize_fn.py](xtuner/v1/datasets/rl_tokenize_fn/text_tokenize_fn.py)
- [xtuner/v1/model/compose/base.py](xtuner/v1/model/compose/base.py)
- [xtuner/v1/model/utils/__init__.py](xtuner/v1/model/utils/__init__.py)
- [xtuner/v1/model/utils/checkpointing.py](xtuner/v1/model/utils/checkpointing.py)
- [xtuner/v1/model/utils/misc.py](xtuner/v1/model/utils/misc.py)
- [xtuner/v1/rl/agent_loop_manager/agent_loop_manager.py](xtuner/v1/rl/agent_loop_manager/agent_loop_manager.py)
- [xtuner/v1/rl/agent_loop_manager/disagg_agent_loop_manager.py](xtuner/v1/rl/agent_loop_manager/disagg_agent_loop_manager.py)
- [xtuner/v1/rl/agent_loop_manager/produce_utils.py](xtuner/v1/rl/agent_loop_manager/produce_utils.py)
- [xtuner/v1/rl/agent_loop_manager/producer.py](xtuner/v1/rl/agent_loop_manager/producer.py)
- [xtuner/v1/rl/judger/__init__.py](xtuner/v1/rl/judger/__init__.py)
- [xtuner/v1/rl/judger/composed.py](xtuner/v1/rl/judger/composed.py)
- [xtuner/v1/rl/judger/factory.py](xtuner/v1/rl/judger/factory.py)
- [xtuner/v1/rl/judger/native.py](xtuner/v1/rl/judger/native.py)
- [xtuner/v1/rl/loss/__init__.py](xtuner/v1/rl/loss/__init__.py)
- [xtuner/v1/rl/loss/base_loss.py](xtuner/v1/rl/loss/base_loss.py)
- [xtuner/v1/rl/loss/grpo_loss.py](xtuner/v1/rl/loss/grpo_loss.py)
- [xtuner/v1/rl/loss/oreal_loss.py](xtuner/v1/rl/loss/oreal_loss.py)
- [xtuner/v1/rl/replay_buffer.py](xtuner/v1/rl/replay_buffer.py)
- [xtuner/v1/rl/rollout/controller.py](xtuner/v1/rl/rollout/controller.py)
- [xtuner/v1/rl/rollout/health_manager.py](xtuner/v1/rl/rollout/health_manager.py)
- [xtuner/v1/rl/rollout/lmdeploy.py](xtuner/v1/rl/rollout/lmdeploy.py)
- [xtuner/v1/rl/rollout/proxy_manager.py](xtuner/v1/rl/rollout/proxy_manager.py)
- [xtuner/v1/rl/rollout/sglang.py](xtuner/v1/rl/rollout/sglang.py)
- [xtuner/v1/rl/rollout/utils.py](xtuner/v1/rl/rollout/utils.py)
- [xtuner/v1/rl/rollout/vllm.py](xtuner/v1/rl/rollout/vllm.py)
- [xtuner/v1/rl/rollout/worker.py](xtuner/v1/rl/rollout/worker.py)
- [xtuner/v1/rl/rollout/worker_registry.py](xtuner/v1/rl/rollout/worker_registry.py)
- [xtuner/v1/rl/trainer/controller.py](xtuner/v1/rl/trainer/controller.py)
- [xtuner/v1/rl/trainer/worker.py](xtuner/v1/rl/trainer/worker.py)
- [xtuner/v1/rl/utils/__init__.py](xtuner/v1/rl/utils/__init__.py)
- [xtuner/v1/rl/utils/async_utils.py](xtuner/v1/rl/utils/async_utils.py)
- [xtuner/v1/rl/utils/asyncio_diagnostics.py](xtuner/v1/rl/utils/asyncio_diagnostics.py)
- [xtuner/v1/rl/utils/ray_utils.py](xtuner/v1/rl/utils/ray_utils.py)
- [xtuner/v1/rl/weight_update/__init__.py](xtuner/v1/rl/weight_update/__init__.py)
- [xtuner/v1/rl/weight_update/data.py](xtuner/v1/rl/weight_update/data.py)
- [xtuner/v1/rl/weight_update/transport.py](xtuner/v1/rl/weight_update/transport.py)
- [xtuner/v1/rl/weight_update/update_weighter.py](xtuner/v1/rl/weight_update/update_weighter.py)
- [xtuner/v1/train/rl_trainer.py](xtuner/v1/train/rl_trainer.py)
- [xtuner/v1/utils/activation_offload.py](xtuner/v1/utils/activation_offload.py)

</details>



This page outlines XTuner's distributed reinforcement learning system built on Ray. The framework supports high-throughput training with advanced policy optimization algorithms such as GRPO (Group Relative Policy Optimization) and DAPO. For supervised fine-tuning workflows, see [Supervised Fine-Tuning Workflow](#3.1).

## System Architecture

XTuner's RL system implements a distributed orchestration architecture using Ray. It supports two primary execution modes: **Colocated** (where rollout engines and training workers share the same accelerator cluster) and **Disaggregated** (where rollout and training run on dedicated, isolated resource pools connected via Ray and NCCL/IPC) [xtuner/v1/train/rl_trainer.py:228-420]().

### High-Level Architecture

```mermaid
graph TB
    subgraph "Orchestration"
        RLTrainer["RLTrainer<br/>xtuner.v1.train.rl_trainer.RLTrainer"]
        AgentLoopManager["AgentLoopManager<br/>xtuner.v1.rl.agent_loop_manager.AgentLoopManager"]
    end
    
    subgraph "Experience Generation (Rollout)"
        RolloutController["RolloutController<br/>xtuner.v1.rl.rollout.controller.RolloutController"]
        RolloutWorker["RolloutWorker<br/>xtuner.v1.rl.rollout.worker.RolloutWorker"]
        LMDeployWorker["LMDeployWorker<br/>xtuner.v1.rl.rollout.lmdeploy.LMDeployWorker"]
    end
    
    subgraph "Storage & Processing"
        ReplayBuffer["ReplayBuffer<br/>xtuner.v1.rl.replay_buffer.AsyncReplayBuffer"]
        Judger["Judger<br/>xtuner.v1.rl.judger.native.NativeJudger"]
    end
    
    subgraph "Policy Training"
        TrainingController["TrainingController<br/>xtuner.v1.rl.trainer.controller.TrainingController"]
        TrainingWorker["TrainingWorker<br/>xtuner.v1.rl.trainer.worker.WorkerConfig"]
    end
    
    RLTrainer --> AgentLoopManager
    AgentLoopManager --> RolloutController
    RolloutController --> RolloutWorker
    RolloutWorker --> LMDeployWorker
    
    AgentLoopManager --> ReplayBuffer
    AgentLoopManager --> Judger
    
    RLTrainer --> TrainingController
    TrainingController --> TrainingWorker
    
    ReplayBuffer --> TrainingController
    TrainingWorker -- "Update Weights" --> RolloutController
```

Sources: [xtuner/v1/train/rl_trainer.py:25-50](), [xtuner/v1/rl/rollout/controller.py:30-67](), [xtuner/v1/rl/trainer/worker.py:123-145]()

### Natural Language Space to Code Entity Space

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **RL Orchestrator** | `RLTrainer`, `RLColocateTrainer`, `RLDisaggregatedTrainer` | [xtuner/v1/train/rl_trainer.py:182-420]() |
| **Experience Manager** | `AgentLoopManager`, `DisaggAgentLoopManager` | [xtuner/v1/rl/agent_loop_manager/agent_loop_manager.py:1-50]() |
| **Distributed Inference Controller** | `RolloutController` | [xtuner/v1/rl/rollout/controller.py:30-67]() |
| **Rollout Backends** | `LMDeployWorker`, `vLLMWorker`, `SGLangWorker` | [xtuner/v1/rl/rollout/worker.py:68-85]() |
| **Reward Engine** | `NativeJudger`, `ComposedJudger` | [xtuner/v1/rl/judger/__init__.py:1-20]() |
| **Data Flow Protocol** | `RolloutState` | [xtuner/v1/data_proto/rl_data.py:112-174]() |
| **Advantage Estimators** | `GRPOAdvantageConfig`, `BaseAdvantageConfig` | [xtuner/v1/rl/advantage.py:25-30]() |
| **Weight Synchronization** | `WeightUpdater`, `RolloutWeightUpdateTarget` | [xtuner/v1/rl/weight_update/data.py:1-20]() |

Sources: [xtuner/v1/train/rl_trainer.py:182-420](), [xtuner/v1/rl/rollout/controller.py:30-67](), [xtuner/v1/data_proto/rl_data.py:112-174]()

## Core Components

### RLTrainer & Controllers
The `RLTrainer` coordinates training iterations. The framework provides `RLColocateTrainer` for shared accelerator setups and `RLDisaggregatedTrainer` for separated setups [xtuner/v1/train/rl_trainer.py:228-420](). Training execution and worker management on the policy side are handled by `TrainingController` and `WorkerConfig` [xtuner/v1/rl/trainer/worker.py:123-145]().

Sources: [xtuner/v1/train/rl_trainer.py:228-420](), [xtuner/v1/rl/trainer/worker.py:123-145]()

### RolloutController & Backends
The `RolloutController` manages experience generation traffic and worker health [xtuner/v1/rl/rollout/controller.py:30-67](). Through `get_rollout_worker_base_cls`, it instantiates backend-specific rollout workers including **LMDeploy**, **vLLM**, and **SGLang** [xtuner/v1/rl/rollout/worker.py:68-85](). Multi-turn sessions are pinned via `SessionRouter` to maximize KV-cache reuse [xtuner/v1/rl/rollout/controller.py:57-58]().

Sources: [xtuner/v1/rl/rollout/controller.py:30-67](), [xtuner/v1/rl/rollout/worker.py:68-85]()

### ReplayBuffer & DataFlow
Generated trajectories are wrapped as `RolloutState` instances and managed within the `ReplayBuffer` (supporting both `SyncReplayBuffer` and `AsyncReplayBuffer`) [xtuner/v1/data_proto/rl_data.py:112-174](), [xtuner/v1/rl/replay_buffer.py:1-50](). Staleness checking tracks model version discrepancies via `seq_staleness` to drop expired rollout samples [xtuner/v1/data_proto/rl_data.py:148-148]().

Sources: [xtuner/v1/data_proto/rl_data.py:112-174](), [xtuner/v1/rl/replay_buffer.py:1-50]()

### JudgerController & Advantage Estimators
The `Judger` module computes reward signals for rollouts, supporting native rule-based evaluators and composed setups [xtuner/v1/rl/judger/__init__.py:1-20](). Advantage estimators such as `GRPOAdvantageConfig` then transform these rewards into policy advantages for gradient computation [xtuner/v1/rl/advantage.py:25-30]().

Sources: [xtuner/v1/rl/judger/__init__.py:1-20](), [xtuner/v1/rl/advantage.py:25-30]()

### Weight Synchronization
Once a training step finishes, the `WeightUpdater` mechanism synchronizes updated model weights from `TrainingWorker` instances to `RolloutWorker` inference engines using high-performance NCCL or IPC transport channels [xtuner/v1/rl/trainer/worker.py:57-57]().

Sources: [xtuner/v1/rl/trainer/worker.py:57-57](), [xtuner/v1/rl/weight_update/transport.py:1-30]()

## Multi-Phase Training Loop

The reinforcement learning pipeline cycles through generation, scoring, training, and synchronization:

```mermaid
graph LR
    Produce["Produce Batch<br/>(AgentLoopManager)"] --> Train["Train Step<br/>(TrainingController)"]
    Train --> Sync["Sync Weights<br/>(WeightUpdater)"]
    Sync --> Eval["Evaluate<br/>(Evaluator)"]
    Eval --> Produce
```

1.  **Produce**: `AgentLoopManager` populates the replay buffer via `RolloutController.generate` and evaluates samples with the judger [xtuner/v1/rl/agent_loop_manager/producer.py:111-122]().
2.  **Train**: `TrainingController` executes optimization steps across `TrainingWorker` nodes using FSDP [xtuner/v1/rl/trainer/worker.py:123-145]().
3.  **Sync**: `WeightUpdater` transports the latest weights to rollout workers [xtuner/v1/rl/trainer/worker.py:57-57]().
4.  **Evaluate**: Periodic validation checks run via the `Evaluator` component [xtuner/v1/rl/evaluator.py:1-25]().

Sources: [xtuner/v1/train/rl_trainer.py:441-500](), [xtuner/v1/rl/agent_loop_manager/producer.py:111-122]()

## Detailed Sub-Topics

For comprehensive technical details, consult the following child pages:
- [Agent Loops and Sandbox Execution](#3.2.1) — AgentLoop hierarchy (`SingleTurn`, `AgentInSandbox`, `AgentInLocalhost`, `GSM8KTool`), `RolloutTraceStore` prefix caching, `SessionServer` proxy, `SandboxPool`, Hook system, and `verl_agent` recipes.
- [RL Observability: Tracing and Metrics](#3.2.2) — OpenTelemetry tracing system, Jaeger integration, `xtuner-trace` recipe, RL metrics (reward, staleness, production progress), `track_rl_mem`, and efficiency guides.
- [On-Policy Distillation](#3.2.3) — `recipe/on_policy_distillation`: teacher server management, train/rollout teacher configurations, OPD/MOPD losses, and related test suites.

Sources: [xtuner/v1/train/rl_trainer.py:25-60]()

---

# Page: Agent Loops and Sandbox Execution

# Agent Loops and Sandbox Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dev_scripts/visualize/tokenize_fn.py](.dev_scripts/visualize/tokenize_fn.py)
- [.dev_scripts/visualize/tokenize_fn_file.py](.dev_scripts/visualize/tokenize_fn_file.py)
- [recipe/verl_agent/__init__.py](recipe/verl_agent/__init__.py)
- [recipe/verl_agent/common/__init__.py](recipe/verl_agent/common/__init__.py)
- [recipe/verl_agent/common/agent_loop_verl_tool.py](recipe/verl_agent/common/agent_loop_verl_tool.py)
- [recipe/verl_agent/gsm8k_tool_example/gsm8k_tool_grpo_config.py](recipe/verl_agent/gsm8k_tool_example/gsm8k_tool_grpo_config.py)
- [recipe/verl_agent/gsm8k_tool_example/tool_config/gsm8k_tool_config.yaml](recipe/verl_agent/gsm8k_tool_example/tool_config/gsm8k_tool_config.yaml)
- [recipe/verl_agent/sandbox_example/__init__.py](recipe/verl_agent/sandbox_example/__init__.py)
- [recipe/verl_agent/sandbox_example/sandbox.py](recipe/verl_agent/sandbox_example/sandbox.py)
- [recipe/verl_agent/sandbox_example/sandbox_grpo_config.py](recipe/verl_agent/sandbox_example/sandbox_grpo_config.py)
- [recipe/verl_agent/sandbox_example/test_verl_tool_agent_loop.py](recipe/verl_agent/sandbox_example/test_verl_tool_agent_loop.py)
- [tests/rl/test_sandbox_pool.py](tests/rl/test_sandbox_pool.py)
- [tests/rl/test_session_server_endpoints.py](tests/rl/test_session_server_endpoints.py)
- [tests/rl/test_session_server_trace.py](tests/rl/test_session_server_trace.py)
- [tests/rl/test_trajectory_logging.py](tests/rl/test_trajectory_logging.py)
- [xtuner/v1/datasets/_hardcode_patch.py](xtuner/v1/datasets/_hardcode_patch.py)
- [xtuner/v1/rl/agent_loop/__init__.py](xtuner/v1/rl/agent_loop/__init__.py)
- [xtuner/v1/rl/agent_loop/agent_loop.py](xtuner/v1/rl/agent_loop/agent_loop.py)
- [xtuner/v1/rl/agent_loop/gsm8k_with_tool.py](xtuner/v1/rl/agent_loop/gsm8k_with_tool.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/__init__.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/__init__.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/agent_in_localhost_loop.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/agent_in_localhost_loop.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/compose.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/compose.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/judger.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/judger.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/local_run.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/local_run.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/runner.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/runner.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/schemas.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/schemas.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/stage.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/stage.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/__init__.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/__init__.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/hooks.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/hooks.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/judger.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/judger.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/runner.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/runner.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/schemas.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/schemas.py)
- [xtuner/v1/rl/agent_loop/single_turn_agent_loop.py](xtuner/v1/rl/agent_loop/single_turn_agent_loop.py)
- [xtuner/v1/rl/evaluator.py](xtuner/v1/rl/evaluator.py)
- [xtuner/v1/rl/rollout/chat_template.py](xtuner/v1/rl/rollout/chat_template.py)
- [xtuner/v1/rl/rollout/session_server.py](xtuner/v1/rl/rollout/session_server.py)
- [xtuner/v1/rl/rollout/trace_store.py](xtuner/v1/rl/rollout/trace_store.py)
- [xtuner/v1/rl/utils/misc.py](xtuner/v1/rl/utils/misc.py)

</details>



Purpose and scope: This document details the Agent Loop hierarchy, sandbox execution architecture, prefix caching mechanisms (`RolloutTraceStore`), the `SessionServer` proxy, the hook system, and the `verl_agent` recipe in XTuner V1.

## AgentLoop Abstraction Hierarchy

The `AgentLoop` base class defines the interface for generating rollout samples. It manages tokenizers, processors, and optional judgers for reward computation [xtuner/v1/rl/agent_loop/agent_loop.py:62-130]().

### SingleTurnAgentLoop
Designed for standard RL tasks like math or general QA where the model provides a single response to a prompt. It calls the `RolloutController` to generate tokens and optionally invokes a `Judger` for immediate reward calculation [xtuner/v1/rl/agent_loop/single_turn_agent_loop.py:9-89]().

### AgentInSandboxLoop
A specialized loop for tool-using agents. It executes a sandbox pipeline defined in `RolloutState.extra_fields`. This loop facilitates complex multi-turn interactions where the agent may call tools, receive environment feedback, and continue generating until a termination condition is met [xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py:1-23](). It uses an `AgentRolloutItem` to track the state of the sandbox execution [xtuner/v1/rl/agent_loop/sandbox_agent_loop/schemas.py:162-205]().

### AgentInLocalhostLoop
Similar to the sandbox loop but optimized for execution on the local host rather than an isolated container or remote sandbox. It is typically used for debugging or lightweight tool tasks that do not require strict security isolation [xtuner/v1/rl/agent_loop/localhost_agent_loop/agent_in_localhost_loop.py:88-135]().

### GSM8KToolAgentLoop
A domain-specific implementation (`GSM8KToolAgentLoop`) that integrates tools directly into the rollout loop to solve mathematical reasoning tasks through iterative refinement [xtuner/v1/rl/agent_loop/gsm8k_with_tool.py]().

### Data Flow and Code Association
The following diagram bridges the natural language space of prompt-response rollouts to specific code entities across the agent loop hierarchy.

**Rollout Execution Path**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["TaskPromptAndResponse"] --> |"triggers"| PS["ProduceStrategy"]
    end

    subgraph "Agent Loop Space"
        PS --> |"invokes"| AL["AgentLoop.generate_group"]
        AL --> |"loops over samples"| GS["AgentLoop.generate_sample"]
    end

    subgraph "Code Entity Space"
        GS --> |"SingleTurn"| ST["SingleTurnAgentLoop.generate_sample"]
        GS --> |"RemoteSandbox"| ASL["AgentInSandboxLoop"]
        GS --> |"Localhost"| ALL["AgentInLocalhostLoop"]
        ST --> RC["RolloutController.generate"]
        ASL --> SB["SandboxStage"]
        SB --> ER["EntryRecord"]
    end

    PS[xtuner/v1/rl/agent_loop/agent_loop.py:62]
    AL[xtuner/v1/rl/agent_loop/agent_loop.py:125]
    GS[xtuner/v1/rl/agent_loop/agent_loop.py:165]
    ST[xtuner/v1/rl/agent_loop/single_turn_agent_loop.py:49]
    ASL[xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py:1]
    ALL[xtuner/v1/rl/agent_loop/localhost_agent_loop/agent_in_localhost_loop.py:114]
    RC[xtuner/v1/rl/rollout/controller.py]
    SB[xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py:36]
    ER[xtuner/v1/rl/agent_loop/sandbox_agent_loop/schemas.py:106]
```
Sources: [xtuner/v1/rl/agent_loop/agent_loop.py:62-130](), [xtuner/v1/rl/agent_loop/single_turn_agent_loop.py:49-89](), [xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py:1-23](), [xtuner/v1/rl/agent_loop/localhost_agent_loop/agent_in_localhost_loop.py:88-135]()

---

## Sandbox Execution Environment and Hook System

For tool-using agents, XTuner provides a robust sandbox execution framework to safely run model-generated code or tool calls.

### SandboxPool and Lifecycle
The system manages a pool of sandbox environments via `SandboxPool`. A `SandboxStage` represents a sequence of execution phases: `pre-hooks` → `entries` → `post-hooks` [xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py:1-17]().

### Hook System
Hooks inherit from the `Hook` base class, defining a uniform signature `async def __call__(client, item, record) -> None` [xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py:59-72](). Key hooks include:
*   **UploadHook / UploadChosenAgent / UploadAgentConfigSource**: Transfers necessary configuration files and agent code into the sandbox [xtuner/v1/rl/agent_loop/sandbox_agent_loop/hooks.py]()
*   **ExecHook**: Triggers specific shell commands or agent daemon processes within the sandbox [xtuner/v1/rl/agent_loop/sandbox_agent_loop/hooks.py]()
*   **DownloadHook / ReadFileHook**: Retrieves output artifacts and diagnostic files from the sandbox back to the host [xtuner/v1/rl/agent_loop/sandbox_agent_loop/hooks.py]()

### SessionServer Proxy
The `SessionServer` acts as an OpenAI-compatible / Anthropic-compatible reverse proxy [xtuner/v1/rl/rollout/session_server.py:1-43](). It intercepts generation requests from the agent, manages `session_id` routing, parses tool arguments (`_normalize_tool_call_arguments`) [xtuner/v1/rl/rollout/session_server.py:123-138](), and interfaces with the `RolloutTraceStore` to record tokenized segments and implement prefix caching [xtuner/v1/rl/rollout/session_server.py:80-92]().

**Sandbox Execution Architecture**
```mermaid
sequenceDiagram
    participant AL as AgentInSandboxLoop
    participant SS as SessionServer
    participant TS as RolloutTraceStore
    participant SB as SandboxPool

    AL->>SS: Chat Completion Request (session_id)
    SS->>TS: search(prompt_text)
    TS-->>SS: Longest Prefix Match (TreeNode)
    SS->>AL: Partial Generation / Tool Call
    AL->>SB: Execute Tool via ExecHook
    SB-->>AL: Tool Output via DownloadHook
    AL->>SS: Continue with Observation
```
Sources: [xtuner/v1/rl/rollout/session_server.py:1-43](), [xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py:1-72](), [xtuner/v1/rl/rollout/trace_store.py:135-189]()

---

## Prefix Caching and RolloutTraceStore

To optimize multi-turn tool-use rollouts, XTuner implements a `RolloutTraceStore` backed by a `Trie` prefix tree [xtuner/v1/rl/rollout/trace_store.py:135-138]().

*   **Mechanism**: When an agent performs multiple turns, the prompt prefix is cached in `TreeNode` objects [xtuner/v1/rl/rollout/trace_store.py:119-133](). Subsequent turns query the Trie to match existing prefixes, reducing redundant tokenization and generation overhead.
*   **TokenizedSegment**: Stores segments containing `text`, `token_ids`, `labels`, `logprobs`, and `expert_key` (for MoE routing) [xtuner/v1/rl/rollout/trace_store.py:98-116]().
*   **Memory Management**: The `_free_ray_refs` utility recursively cleans up Ray `ObjectRef` references trapped inside objects to prevent memory leaks during distributed training [xtuner/v1/rl/rollout/trace_store.py:17-43]().

Sources: [xtuner/v1/rl/rollout/trace_store.py:17-138]()

---

## Verl Agent Recipe Integration

The `verl_agent` recipe integrates complex agentic workflows into XTuner's RL training pipeline using `AgentInSandboxLoop` and related configurations [recipe/verl_agent/common/agent_loop_verl_tool.py]().

*   **Integration Point**: Wraps tool-use environments with `AgentInSandboxLoopConfig`, enabling CPU resource management and custom pipeline overrides [xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py:1-23]().
*   **Reward Extraction**: Uses `_extract_reward_payload` to parse and aggregate rewards from judger metadata within each `AgentRolloutItem` [xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py:172-182]().

**Key Classes and Components Summary**

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Agent Loop Base** | `AgentLoop` | Abstract base class for rollout loops [xtuner/v1/rl/agent_loop/agent_loop.py:62](). |
| **Sandbox Stage** | `SandboxStage` | Manages pre-hooks, entries, and post-hooks [xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py:1](). |
| **State Container** | `RolloutState` / `AgentRolloutItem` | Tracks tokens, status, and execution metadata [xtuner/v1/data_proto/rl_data.py:13](), [xtuner/v1/rl/agent_loop/sandbox_agent_loop/schemas.py:162](). |
| **Trace Storage** | `Trie` / `RolloutTraceStore` | Implements prefix tree caching for multi-turn conversations [xtuner/v1/rl/rollout/trace_store.py:135](). |
| **Proxy Server** | `SessionServer` | Intercepts agent API requests and routes session data [xtuner/v1/rl/rollout/session_server.py:1](). |

Sources: [xtuner/v1/rl/agent_loop/agent_loop.py:62-130](), [xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py:1-72](), [xtuner/v1/rl/rollout/trace_store.py:135-189](), [xtuner/v1/rl/rollout/session_server.py:1-43]()

---

# Page: RL Observability: Tracing and Metrics

# RL Observability: Tracing and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/xtuner-trace/SKILL.md](.claude/skills/xtuner-trace/SKILL.md)
- [.claude/skills/xtuner-trace/references/blackbox-agent-trace.md](.claude/skills/xtuner-trace/references/blackbox-agent-trace.md)
- [.claude/skills/xtuner-trace/references/trace-patterns.md](.claude/skills/xtuner-trace/references/trace-patterns.md)
- [autotest/config/rl_qwen3_30B_gsm8k_grpo.py](autotest/config/rl_qwen3_30B_gsm8k_grpo.py)
- [docs/en/rl/advanced_tutorial/efficiency.md](docs/en/rl/advanced_tutorial/efficiency.md)
- [docs/zh_cn/rl/advanced_tutorial/efficiency.md](docs/zh_cn/rl/advanced_tutorial/efficiency.md)
- [examples/v1/config/rl_qwen3_30B_grpo_npu.py](examples/v1/config/rl_qwen3_30B_grpo_npu.py)
- [examples/v1/config/rl_qwen3p5_vl_35B_grpo_mixdata.py](examples/v1/config/rl_qwen3p5_vl_35B_grpo_mixdata.py)
- [examples/v1/scripts/run_rl.sh](examples/v1/scripts/run_rl.sh)
- [examples/v1/scripts/run_rl_deterministic.sh](examples/v1/scripts/run_rl_deterministic.sh)
- [examples/v1/scripts/run_rl_submit.sh](examples/v1/scripts/run_rl_submit.sh)
- [examples/v1/scripts/run_rl_submit_npu.sh](examples/v1/scripts/run_rl_submit_npu.sh)
- [recipe/trace/README.md](recipe/trace/README.md)
- [recipe/trace/jaeger/jaeger-memory.yaml](recipe/trace/jaeger/jaeger-memory.yaml)
- [recipe/trace/scripts/install_otel_tools.sh](recipe/trace/scripts/install_otel_tools.sh)
- [recipe/trace/scripts/restart_jaeger_memory.sh](recipe/trace/scripts/restart_jaeger_memory.sh)
- [recipe/trace/setup_trace.sh](recipe/trace/setup_trace.sh)
- [recipe/trace/viewer/payload.py](recipe/trace/viewer/payload.py)
- [recipe/trace/viewer/render.py](recipe/trace/viewer/render.py)
- [recipe/trace/viewer/server.py](recipe/trace/viewer/server.py)
- [tests/rl/test_rollout_config_dist_port_base_patch.py](tests/rl/test_rollout_config_dist_port_base_patch.py)
- [xtuner/v1/rl/rollout/constants.py](xtuner/v1/rl/rollout/constants.py)
- [xtuner/v1/train/cli/rl.py](xtuner/v1/train/cli/rl.py)
- [xtuner/v1/utils/rl_test_utils.py](xtuner/v1/utils/rl_test_utils.py)
- [xtuner/v1/utils/track_rl_mem.py](xtuner/v1/utils/track_rl_mem.py)

</details>



Reinforcement Learning (RL) training involves complex, distributed interactions between multiple components: trainers, rollout controllers, inference engines, and external environments or sandboxes. XTuner provides a robust observability stack based on **OpenTelemetry (OTel)** to trace these cross-process call chains, a specialized memory monitoring utility to track resource consumption across Ray actors, and configuration guides for rollout efficiency.

## 1. Trace System Architecture

The tracing system is designed to provide visibility into the rollout-generate-train cycle without leaking business logic into the core telemetry infrastructure. It supports local inspection via a JSONL-based viewer and distributed visualization via **Jaeger**.

### 1.1 Core Components and API
The trace system is organized into a layered architecture:
*   **Public Facade**: The primary interface for instrumentation, re-exported from `xtuner.v1.rl.trace` [`xtuner/v1/rl/trace/__init__.py:1-17`]().
*   **Basic API**: Defines standard OTel-wrapped functions like `trace_span`, `trace_function`, and `trace_event` [`xtuner/v1/rl/trace/api.py:1-57`]().
*   **Runtime/Config**: Managed via `TraceConfig` and `configure_trace` to handle SDK initialization [`xtuner/v1/rl/trace/runtime.py:1-66`]().
*   **Rollout Starter**: A preset that automatically instruments rollout boundaries when `enable_rollout_trace=True` is set in `TraceConfig` [`xtuner/v1/rl/trace/rollout_api.py:1-85`]().

### 1.2 Implementation and Data Flow
The following diagram illustrates how trace context propagates from the RL Trainer through Ray remote calls to the inference backend, mapping natural language concepts to code entities.

**Diagram: Trace Context Propagation Flow**
```mermaid
sequenceDiagram
    participant T as ["RLTrainer(RLColocateTrainer)"]
    participant RC as ["RolloutController(RayActor)"]
    participant RW as ["RolloutWorker(RayActor)"]
    participant S as ["SessionServer/Inference"]

    Note over T: "configure_trace(TraceConfig)"
    T->>T: "trace_span('trainer.step')"
    T->>RC: "Ray Remote Call (with carrier)"
    Note over RC: "inject_trace_context(carrier)"
    RC->>RC: "trace_span('rollout.generate', parent_carrier=carrier)"
    RC->>RW: "generate_request"
    RW->>S: "HTTP Request (OTel Headers)"
    Note over S: "trace_span('session_server.request')"
    S-->>RW: "Tokens"
    RW-->>RC: "RolloutState"
    RC-->>T: "ReplayBuffer Data"
```
Sources: [`.claude/skills/xtuner-trace/SKILL.md:48-90`](), [`xtuner/v1/rl/trace/api.py:1-57`](), [`xtuner/v1/rl/trace/runtime.py:1-66`]()

---

## 2. Tracing Infrastructure Detail

### 2.1 TraceConfig and Runtime
The `TraceConfig` class governs the behavior of the OTel SDK. It allows users to toggle local file logging (`traces.jsonl`) and Jaeger exports.
*   `enabled`: Master toggle for tracing.
*   `xtuner_viewer_enabled`: Enables the local interactive viewer [`recipe/trace/viewer/server.py:1-50`]().
*   `enable_rollout_trace`: Automatically adds spans for rollout control boundaries via `xtuner/v1/rl/trace/rollout_api.py` [`xtuner/v1/rl/trace/rollout_api.py:70-85`]().

### 2.2 Key Functions
| Function | Description | File Pointer |
| :--- | :--- | :--- |
| `trace_span` | Context manager for manual span instrumentation. | [`xtuner/v1/rl/trace/api.py:53`]() |
| `trace_event` | Records a point-in-time event within an active span. | [`xtuner/v1/rl/trace/api.py:55`]() |
| `set_trace_attributes` | Adds metadata (e.g., reward, status) to the current span. | [`xtuner/v1/rl/trace/api.py:56`](). |
| `inject_trace_context` | Extracts the current OTel context into a carrier for cross-process propagation. | [`xtuner/v1/rl/trace/api.py:57`]() |

Sources: [`.claude/skills/xtuner-trace/SKILL.md:48-68`](), [`xtuner/v1/rl/trace/api.py:1-60`](), [`xtuner/v1/rl/trace/runtime.py:1-66`]()

---

## 3. Visualization and Tooling

XTuner provides two primary ways to inspect traces:

1.  **Jaeger Integration**: Best for inspecting raw spans, service boundaries, and cross-process causality. It is used for deep debugging of backend/client calls [`recipe/trace/jaeger/jaeger-memory.yaml:1-20`]().
2.  **xtuner-trace Recipe (Local Viewer)**: A rollout-oriented viewer that reads `traces.jsonl`. It aggregates data by `rollout_id` or `session_id`, allowing users to compare sample durations, rewards, and tool-call sequences [`recipe/trace/viewer/render.py:1-100`]().

**Local Setup**:
Tracing is enabled via environment variables in launch scripts [`recipe/trace/setup_trace.sh:1-30`](). When `XTUNER_TRACE_ENABLED=1`, the setup script configures the OTel environment.

Sources: [`.claude/skills/xtuner-trace/SKILL.md:23-31`](), [`recipe/trace/setup_trace.sh:1-30`](), [`recipe/trace/viewer/server.py:1-50`]()

---

## 4. RL Memory Monitoring: `track_rl_mem`

RL training is memory-intensive due to the simultaneous presence of training models, rollout models, and replay buffers. XTuner includes `xtuner/v1/utils/track_rl_mem.py` to monitor this across the Ray cluster [`xtuner/v1/utils/track_rl_mem.py:1-478`]().

### 4.1 Implementation Logic
The memory monitoring workflow is integrated into the CLI entry point [`xtuner/v1/train/cli/rl.py`]():
1.  **Thread Initialization**: When `XTUNER_RL_MEM_DIR` is present in the environment, `main()` spawns a daemon thread running `rl_monitor_actor_memory()` [`xtuner/v1/train/cli/rl.py:48-56`]().
2.  **Actor Discovery**: Uses `ray.util.state.list_actors` to identify all active Ray actors and their process IDs [`xtuner/v1/utils/track_rl_mem.py:8-9`]().
3.  **GPU Memory Attribution**: Uses `pynvml` via `_collect_local_gpu_memory_by_pid_gb()` to map GPU memory usage to specific PIDs, supporting multiple NVML API versions (v2/v3) [`xtuner/v1/utils/track_rl_mem.py:127-189`]().
4.  **Logging**: Records memory metrics to Tensorboard via `TensorboardWriter` [`xtuner/v1/utils/track_rl_mem.py:11`]().

### 4.2 Code Entity Mapping
**Diagram: Memory Monitor Architecture**
```mermaid
graph TD
    subgraph "RayCluster"
        A["RayActor(RolloutWorker)"] -- "PID" --> B["psutilAndNVML"]
        C["RayActor(RLTrainer)"] -- "PID" --> B
    end

    subgraph "xtuner.v1.utils.track_rl_mem"
        B --> D["monitor_actor_memory"]
        D --> E["_collect_local_gpu_memory_by_pid_gb"]
        E --> F["pynvml.nvmlDeviceGetComputeRunningProcesses"]
        D --> G["_build_actor_distribution_records"]
    end

    G --> H["TensorboardWriter"]
    D --> I["traces.jsonl"]
```
Sources: [`xtuner/v1/train/cli/rl.py:21-56`](), [`xtuner/v1/utils/track_rl_mem.py:8-189`]()

---

## 5. RL-Specific Metrics and Rollout Efficiency

XTuner tracks critical RL performance indicators and concurrency configurations to ensure training stability and hardware utilization.

### 5.1 Produce Progress and Staleness
In disaggregated training scenarios, the `DisaggProduceProgress` class tracks absolute progress shared between producers and consumers [`xtuner/v1/rl/agent_loop_manager/disagg_producer.py:37-52`]().
*   **Staleness**: Calculated using `calculate_seq_staleness` to determine how many policy updates have occurred since a sample was generated [`xtuner/v1/rl/agent_loop_manager/disagg_producer.py:10`]().
*   **Progress Metrics**: Tracks `produced_samples`, `produced_tokens`, `failed_samples`, and `filtered_samples` [`xtuner/v1/rl/agent_loop_manager/disagg_producer.py:48-51`]().

### 5.2 Rollout Concurrency Tuning
To optimize rollout efficiency, several configuration parameters govern runtime concurrency and batching [`docs/en/rl/advanced_tutorial/efficiency.md:1-55`]():
1.  **`RolloutConfig.rollout_max_batch_size_per_instance`**: Controls the maximum batch size handled by a single inference instance. If unspecified, preset values based on `context_length` are applied (e.g., 1024 for $\le$ 4K, 512 for $\le$ 8K, 128 for longer contexts) [`docs/en/rl/advanced_tutorial/efficiency.md:7-29`]().
2.  **`DataflowConfig.max_concurrent`**: Controls the maximum concurrent tasks in Dataflow. A recommended starting formula is $\frac{\text{rollout\_max\_batch\_size\_per\_instance} \times \text{num\_workers}}{\text{prompt\_repeat\_k}}$ [`docs/en/rl/advanced_tutorial/efficiency.md:17-30`]().
3.  **`RolloutConfig.allow_over_concurrency_ratio`**: Deprecated compatibility option. Setting it emits a warning, as Ray actor concurrency and HTTP client limits are now managed internally [`docs/en/rl/advanced_tutorial/efficiency.md:13-15`](), [`tests/rl/test_rollout_config_dist_port_base_patch.py:30-47`]().

Sources: [`xtuner/v1/rl/agent_loop_manager/disagg_producer.py:37-52`](), [`docs/en/rl/advanced_tutorial/efficiency.md:1-55`](), [`tests/rl/test_rollout_config_dist_port_base_patch.py:30-47`]()

---

# Page: On-Policy Distillation

# On-Policy Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/rl/advanced_tutorial/index.rst](docs/en/rl/advanced_tutorial/index.rst)
- [docs/en/rl/advanced_tutorial/on_policy_distillation.md](docs/en/rl/advanced_tutorial/on_policy_distillation.md)
- [docs/en/rl/advanced_tutorial/rl_trainer.md](docs/en/rl/advanced_tutorial/rl_trainer.md)
- [docs/zh_cn/rl/advanced_tutorial/index.rst](docs/zh_cn/rl/advanced_tutorial/index.rst)
- [docs/zh_cn/rl/advanced_tutorial/loss.md](docs/zh_cn/rl/advanced_tutorial/loss.md)
- [docs/zh_cn/rl/advanced_tutorial/on_policy_distillation.md](docs/zh_cn/rl/advanced_tutorial/on_policy_distillation.md)
- [docs/zh_cn/rl/advanced_tutorial/rl_trainer.md](docs/zh_cn/rl/advanced_tutorial/rl_trainer.md)
- [recipe/on_policy_distillation/build_teacher_server_commands.py](recipe/on_policy_distillation/build_teacher_server_commands.py)
- [recipe/on_policy_distillation/config/rl_dapo_math_mopd.py](recipe/on_policy_distillation/config/rl_dapo_math_mopd.py)
- [recipe/on_policy_distillation/config/rl_dapo_math_mopd_async.py](recipe/on_policy_distillation/config/rl_dapo_math_mopd_async.py)
- [recipe/on_policy_distillation/config/rl_dapo_math_opd.py](recipe/on_policy_distillation/config/rl_dapo_math_opd.py)
- [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py](recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py)
- [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_topk_mopd_train_teacher.py](recipe/on_policy_distillation/config/rl_qwen3_vl_2b_topk_mopd_train_teacher.py)
- [tests/rl/test_opd_two_step_accuracy.py](tests/rl/test_opd_two_step_accuracy.py)
- [xtuner/v1/model/compose/qwen3_vl/__init__.py](xtuner/v1/model/compose/qwen3_vl/__init__.py)
- [xtuner/v1/model/dense/qwen3vl_text.py](xtuner/v1/model/dense/qwen3vl_text.py)
- [xtuner/v1/rl/distillation/train_teacher_manager.py](xtuner/v1/rl/distillation/train_teacher_manager.py)

</details>



This page documents the On-Policy Distillation (OPD) and Multi-Policy On-Policy Distillation (MOPD) subsystems within XTuner [docs/zh_cn/rl/advanced_tutorial/on_policy_distillation.md](). It covers teacher server orchestration, train-side and rollout-side teacher configurations, distillation loss formulations (`DistillationLossConfig`), and automated regression accuracy tests [tests/rl/test_opd_two_step_accuracy.py:1-40]().

---

## 1. Overview of On-Policy Distillation Architecture

On-Policy Distillation aligns a student policy with one or more frozen teacher models using rollout trajectories generated on the fly. XTuner supports two distinct teacher integration paradigms:
1. **Train-Side Teachers (Top-K / Forward KL)**: Frozen FSDP teacher instances managed directly inside each `TrainingWorker` process via `TrainTeacherManager` [xtuner/v1/rl/distillation/train_teacher_manager.py:65-71]().
2. **Rollout-Side Teachers (Sampled-Token / MOPD)**: External HTTP teacher servers (e.g., powered by LMDeploy) managed via `RolloutTeacherConfig` and `RolloutTeacherLaunchConfig` [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:59-64]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["StudentRollout"] -->|GeneratesTrajectories| B["JudgerAndReplayBuffer"]
        C["TeacherServerManager"] -->|HTTP/LMDeploy| D["RolloutTeachers"]
    end

    subgraph "CodeEntitySpace"
        E["TrainTeacherManager"] -->|BuildsFrozenModel| F["FrozenModel"]
        G["DistillationLossConfig"] -->|ComputesLoss| H["DistillationLossContext"]
        I["RLColocateTrainer"] -->|ExecutesFit| J["WorkerConfig"]
    end

    B -->|ProvidesBatch| G
    E -->|ProvidesLogProbs| G
    D -->|ProvidesSampledTargets| B
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `xtuner/v1/rl/distillation/train_teacher_manager.py:65-101`, `tests/rl/test_opd_two_step_accuracy.py:30-40`

---

## 2. Teacher Server Management and Rollout Teachers

For sampled-token MOPD workflows, teacher models are deployed as isolated HTTP inference servers (such as LMDeploy backends) outside the main Ray training cluster or on designated helper GPUs [tests/rl/test_opd_two_step_accuracy.py:30-35]().

### Configuration Classes
- `RolloutTeacherConfig`: Defines the model path, tensor parallelism, and endpoint configurations for rollout-phase teachers [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:59-64]().
- `RolloutTeacherLaunchConfig`: Controls server lifecycle scripts, port assignments, and replica counts [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:59-64]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        RTLC["RolloutTeacherLaunchConfig"] -->|Launches| TTS["build_teacher_server_commands.py"]
        RTC["RolloutTeacherConfig"] -->|ConfiguresEndpoint| LMDeploy["LMDeployServer"]
        LMDeploy -->|OutputsSampledTokens| ReplayBuf["SyncReplayBufferConfig"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:59-64`, `tests/rl/test_opd_two_step_accuracy.py:30-35`

---

## 3. Train-Side Teachers and `TrainTeacherManager`

When teachers are queried during the training forward pass rather than during rollout, `TrainTeacherManager` handles deterministic scheduling, memory offloading, and log-probability calculation inside the `TrainingWorker` [xtuner/v1/rl/distillation/train_teacher_manager.py:65-88]().

### Implementation Details
- **Initialization**: `TrainTeacherManager` constructs all frozen teachers before the student actor is built, immediately offloading them to CPU memory to prevent out-of-memory errors on the accelerator [xtuner/v1/rl/distillation/train_teacher_manager.py:85-95]().
- **Lifecycle Management**: The `compute_teacher_outputs()` method iterates over loss contexts, invokes `compute_logprobs()` (supporting both sampled tokens and top-$k$ target distributions), and guarantees CPU offloading via a `try...finally` block [xtuner/v1/rl/distillation/train_teacher_manager.py:133-172]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        TTM["TrainTeacherManager"] -->|Builds| FM["FrozenModel"]
        TTM -->|ComputesLogProbs| CLP["compute_logprobs"]
        CLP -->|TopKTargets| TKT["_compute_topk_targets"]
        CLP -->|SampledLogProbs| SLP["_compute_sampled_logprobs"]
        TTM -->|Cleanup| OFC["offload_all_to_cpu"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `xtuner/v1/rl/distillation/train_teacher_manager.py:65-178`

---

## 4. OPD and MOPD Losses (`DistillationLossConfig`)

Distillation losses combine policy gradient objectives with divergence penalties against teacher outputs. They are configured via `DistillationLossConfig` [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:59-64]().

### Key Parameters
- `loss_mode`: Specifies the divergence metric (e.g., `"k1"` for forward KL on sampled tokens, or `forward_kl_topk` for top-$k$ distribution matching) [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:31-34]().
- `use_policy_gradient`: Boolean flag enabling standard advantage-weighted policy gradients alongside distillation terms [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:31-34]().
- `distillation_loss_weight`: Weight scaling factor for the distillation loss component [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:31-34]().

Sources: `recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:59-64`, `recipe/on_policy_distillation/config/rl_qwen3_vl_2b_topk_mopd_train_teacher.py:52-55`

---

## 5. Testing and Accuracy Verification

Accuracy regression for OPD and MOPD is enforced through two-step integration tests that compare training metrics against pre-recorded golden baselines [tests/rl/test_opd_two_step_accuracy.py:1-40]().

### Test Suites
- `TestOpdTopKTrainTeacherTwoStep`: Launches an in-process 2-step `RLColocateTrainer.fit()` run using train-side FSDP teachers and validates against `TOPK_GOLDEN` metrics [tests/rl/test_opd_two_step_accuracy.py:36-39, 115-129]().
- `TestOpdMopdRolloutTeacherTwoStep`: Boots external rollout teacher servers and validates sampled-token MOPD runs against `MOPD_GOLDEN` baselines [tests/rl/test_opd_two_step_accuracy.py:30-40, 131-142]().

Sources: `tests/rl/test_opd_two_step_accuracy.py:1-142`

---

# Page: Configuration System and Setup

# Configuration System and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dev_scripts/mypy_entrypoint.sh](.dev_scripts/mypy_entrypoint.sh)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ci/config/qwen3_5_dense4B.py](ci/config/qwen3_5_dense4B.py)
- [ci/scripts/check_metric.py](ci/scripts/check_metric.py)
- [ci/scripts/run.py](ci/scripts/run.py)
- [ci/scripts/test_sft_trainer.py](ci/scripts/test_sft_trainer.py)
- [ci/workflow/lint.yaml](ci/workflow/lint.yaml)
- [ci/workflow/sft.yaml](ci/workflow/sft.yaml)
- [ci/workflow/unit_test.yaml](ci/workflow/unit_test.yaml)
- [docs/design/model/qwen3_5_dense_4b.md](docs/design/model/qwen3_5_dense_4b.md)
- [examples/v1/config/agentic_rl_qwen3p5vl_mtp_ep_code.py](examples/v1/config/agentic_rl_qwen3p5vl_mtp_ep_code.py)
- [examples/v1/config/reasoning_rl_qwen3p5vl_mtp_ep.py](examples/v1/config/reasoning_rl_qwen3p5vl_mtp_ep.py)
- [setup.cfg](setup.cfg)
- [tests/engine/test_dense_train_engine.py](tests/engine/test_dense_train_engine.py)
- [tests/engine/test_moe_train_engine.py](tests/engine/test_moe_train_engine.py)
- [tests/engine/test_moe_train_engine_float8.py](tests/engine/test_moe_train_engine_float8.py)
- [tests/model/test_moe.py](tests/model/test_moe.py)
- [tests/train/test_trainer.py](tests/train/test_trainer.py)
- [xtuner/configs/deepspeed/deepspeed_zero2.json](xtuner/configs/deepspeed/deepspeed_zero2.json)
- [xtuner/configs/deepspeed/deepspeed_zero2_offload.json](xtuner/configs/deepspeed/deepspeed_zero2_offload.json)
- [xtuner/configs/deepspeed/deepspeed_zero3.json](xtuner/configs/deepspeed/deepspeed_zero3.json)
- [xtuner/configs/deepspeed/deepspeed_zero3_offload.json](xtuner/configs/deepspeed/deepspeed_zero3_offload.json)
- [xtuner/entry_point.py](xtuner/entry_point.py)
- [xtuner/tools/check_custom_dataset.py](xtuner/tools/check_custom_dataset.py)
- [xtuner/tools/copy_cfg.py](xtuner/tools/copy_cfg.py)
- [xtuner/tools/list_cfg.py](xtuner/tools/list_cfg.py)
- [xtuner/tools/log_dataset.py](xtuner/tools/log_dataset.py)
- [xtuner/tools/model_converters/split_qwen3_5_moe_fused_experts.py](xtuner/tools/model_converters/split_qwen3_5_moe_fused_experts.py)
- [xtuner/tools/process_untokenized_datasets_legacy.py](xtuner/tools/process_untokenized_datasets_legacy.py)
- [xtuner/tools/test.py](xtuner/tools/test.py)
- [xtuner/tools/train.py](xtuner/tools/train.py)
- [xtuner/v1/config/__init__.py](xtuner/v1/config/__init__.py)
- [xtuner/v1/config/fsdp.py](xtuner/v1/config/fsdp.py)
- [xtuner/v1/engine/train_engine.py](xtuner/v1/engine/train_engine.py)
- [xtuner/v1/loss/base_loss_ctx.py](xtuner/v1/loss/base_loss_ctx.py)
- [xtuner/v1/loss/ce_loss.py](xtuner/v1/loss/ce_loss.py)
- [xtuner/v1/model/base.py](xtuner/v1/model/base.py)
- [xtuner/v1/model/compose/qwen3_5/__init__.py](xtuner/v1/model/compose/qwen3_5/__init__.py)
- [xtuner/v1/model/compose/qwen3_5/qwen3_5_config.py](xtuner/v1/model/compose/qwen3_5/qwen3_5_config.py)
- [xtuner/v1/model/dense/dense.py](xtuner/v1/model/dense/dense.py)
- [xtuner/v1/model/dense/qwen3_5_text.py](xtuner/v1/model/dense/qwen3_5_text.py)
- [xtuner/v1/model/moe/moe.py](xtuner/v1/model/moe/moe.py)
- [xtuner/v1/model/moe/qwen3_5_text_split.py](xtuner/v1/model/moe/qwen3_5_text_split.py)
- [xtuner/v1/train/arguments/arguments.py](xtuner/v1/train/arguments/arguments.py)
- [xtuner/v1/train/trainer.py](xtuner/v1/train/trainer.py)
- [xtuner/v1/utils/fsdp.py](xtuner/v1/utils/fsdp.py)
- [xtuner/v1/utils/nccl_process_group.py](xtuner/v1/utils/nccl_process_group.py)

</details>



## Purpose and Scope

This document describes XTuner's configuration system, which manages the setup of training runs, model architectures, datasets, and optimization parameters. XTuner supports two configuration frameworks: a strict Pydantic-based system for the V1 API (optimized for large-scale MoE models, FSDP, and programmatic orchestration) and an MMEngine-based dictionary configuration system for legacy compatibility and traditional fine-tuning scripts. This page covers configuration classes, file formats, CLI parsing via `cyclopts`, `--cfg-options` merging, and the mapping from configuration models to runtime execution objects.

For details on training loop execution, see [2.1]() Training Infrastructure. For dataset setup, see [4.1]() Dataset Loading and Tokenization.

---

## Configuration Architecture Overview

XTuner bridges high-level user specifications (CLI arguments or Python configuration files) down to concrete PyTorch runtime objects (models, optimizers, and engine components). 

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserCLI[""UserCLICommand""]
        PythonConfig[""PythonConfigurationFiles""]
    end

    subgraph "CodeEntitySpace"
        TrainingArgs[""xtuner/v1/train/arguments/arguments.py:TrainingArguments""]
        MMConfig[""mmengine.config:Config.fromfile""]
        TrainerConfig[""xtuner/v1/train/trainer.py:TrainerConfig""]
        TrainEngine[""xtuner/v1/engine/train_engine.py:TrainEngine""]
        TransformerConfig[""xtuner/v1/model/base.py:XTunerBaseModelConfig""]
    end

    UserCLI --> TrainingArgs
    PythonConfig --> MMConfig
    TrainingArgs --> TrainerConfig
    TrainerConfig --> TrainEngine
    TrainerConfig --> TransformerConfig
```

Sources: [xtuner/v1/train/arguments/arguments.py:38-111](), [xtuner/tools/train.py:141-186]()

---

## Pydantic Configuration Classes

The V1 framework implements configuration validation and typing using Pydantic `BaseModel` subclasses. These configurations define strict schemas with type checking, custom field validators, and serialization utilities.

```mermaid
graph TB
    subgraph "ConfigurationHierarchy"
        PydanticBase[""pydantic.BaseModel""]
        TrainerConfig[""xtuner/v1/train/trainer.py:TrainerConfig""]
        TransformerConfig[""xtuner/v1/model/base.py:XTunerBaseModelConfig""]
        MoEConfig[""xtuner/v1/model/moe/moe.py:MoEConfig""]
        OptimConfig[""xtuner/v1/config/optim.py:AdamWConfig""]
        FSDPConfig[""xtuner/v1/config/fsdp.py:FSDPConfig""]
    end

    PydanticBase --> TrainerConfig
    PydanticBase --> TransformerConfig
    PydanticBase --> OptimConfig
    PydanticBase --> FSDPConfig
    TransformerConfig --> MoEConfig
    TrainerConfig --> TransformerConfig
    TrainerConfig --> OptimConfig
    TrainerConfig --> FSDPConfig
```

Sources: [xtuner/v1/train/trainer.py:336-412](), [xtuner/v1/model/base.py:133-150](), [xtuner/v1/model/moe/moe.py:157-186](), [xtuner/v1/config/fsdp.py:9-48]()

### Key Configuration Classes

- **`TrainerConfig`**: Orchestrates global training state, holding references to model configs, dataloaders, optimizers, schedulers, loss functions, and FSDP policies [xtuner/v1/train/trainer.py:336-412]().
- **`XTunerBaseModelConfig`**: The base class for transformer architectures [xtuner/v1/model/base.py:133-150](), defining save configurations (`HFSaveCfg`) [xtuner/v1/model/base.py:111-131](), float8 configurations (`Float8Config`) [xtuner/v1/model/base.py:136](), and compilation rules (`TorchCompileOption`) [xtuner/v1/model/base.py:137-146]().
- **`MoEConfig`**: Extends transformer configs for Mixture-of-Experts models, configuring routed/shared experts, expert parallelism (`ep_size`), dispatchers (`deepep`, `all2all`), and balancing loss coefficients [xtuner/v1/model/moe/moe.py:157-186]().

Sources: [xtuner/v1/train/trainer.py:336-412](), [xtuner/v1/model/base.py:133-150](), [xtuner/v1/model/moe/moe.py:157-186]()

---

## CLI Configuration and Parsing

The V1 training entrypoints parse command-line arguments into structured Pydantic models using the `cyclopts` library. `TrainingArguments` groups parameters logically (model, dataset, optimizer, lr-scheduler, loss, training, checkpoint, and FSDP-parallel groups).

```mermaid
graph TB
    subgraph "CLIArgumentGroups"
        ModelGroup[""ModelGroup: load_from, model_cfg, chat_template""]
        DatasetGroup[""DatasetGroup: dataset, dataloader_cfg, max_length""]
        OptimizerGroup[""OptimizerGroup: lr, optim""]
        ParallelGroup[""ParallelGroup: fsdp_config, float8_config""]
    end

    subgraph "ConversionTarget"
        TrainerConfig[""xtuner/v1/train/trainer.py:TrainerConfig""]
    end

    ModelGroup --> TrainingArguments[""xtuner/v1/train/arguments/arguments.py:TrainingArguments""]
    DatasetGroup --> TrainingArguments
    OptimizerGroup --> TrainingArguments
    ParallelGroup --> TrainingArguments
    TrainingArguments -->|"to_trainer_config()"| TrainerConfig
```

Sources: [xtuner/v1/train/arguments/arguments.py:26-147]()

### Argument Processing
The `TrainingArguments.to_trainer_config()` method translates CLI flags into internal config objects (such as `AdamWConfig`, `MuonConfig`, `LRConfig`, and `CELossConfig`), handling mutual exclusivity checks (e.g., ensuring `total_step` and `epoch_num` are not both set) [xtuner/v1/train/arguments/arguments.py:124-147]().

Sources: [xtuner/v1/train/arguments/arguments.py:124-147]()

---

## Configuration File Structure and `--cfg-options` Merging

For legacy and MMEngine-based execution workflows (`xtuner train`), configurations are structured as Python files (`.py`) containing dictionaries or variable assignments.

### Data Flow for Config Merging

```mermaid
graph TB
    ConfigFile[""PythonConfigFile (.py)""] -->|"Config.fromfile()"| LoadedCfg[""mmengine.config.Config""]
    CLIArgs[""args.cfg_options""] -->|"merge_from_dict()"| LoadedCfg
    LoadedCfg -->|"register_function()"| Registry[""xtuner.registry.MAP_FUNC""]
    Registry --> CheckCfg[""check_cfg(cfg, args)""]
```

Sources: [xtuner/tools/train.py:144-162]()

- **File Loading**: `Config.fromfile(args.config)` parses python configuration scripts [xtuner/tools/train.py:152]().
- **Runtime Overrides**: `--cfg-options` uses `mmengine.config.DictAction` to parse inline key-value pairs (including nested structures and lists like `key="[a,b]"`) and merges them into the config dictionary via `cfg.merge_from_dict()` [xtuner/tools/train.py:52-61](), [xtuner/tools/train.py:155-156]().
- **Function Registration**: Python callables inside configuration dictionaries are automatically registered to `MAP_FUNC` so they can be serialized and referenced by string identifiers [xtuner/tools/train.py:73-86](), [xtuner/tools/train.py:158-160]().

Sources: [xtuner/tools/train.py:52-61](), [xtuner/tools/train.py:144-162]()

---

## Configuration-to-Runtime Mapping

XTuner relies on a strict factory pattern where configuration classes implement a `.build()` method to instantiate corresponding execution-ready modules.

```mermaid
graph TB
    subgraph "ConfigurationClasses"
        TrainerCfg[""xtuner/v1/train/trainer.py:TrainerConfig""]
        OptimCfg[""xtuner/v1/config/optim.py:AdamWConfig / MuonConfig""]
        ModelCfg[""xtuner/v1/model/moe/moe.py:MoEConfig""]
    end

    subgraph "RuntimeEntities"
        Engine[""xtuner/v1/engine/train_engine.py:TrainEngine""]
        Optimizer[""torch.optim.Optimizer""]
        BaseModel[""xtuner/v1/model/moe/moe.py:MoE""]
    end

    TrainerCfg -->|"build_engine()"| Engine
    OptimCfg -->|"optim_cfg.build(model)"| Optimizer
    ModelCfg -->|"model_cfg.build()"| BaseModel
```

Sources: [xtuner/v1/train/trainer.py](), [xtuner/v1/model/moe/moe.py:187-191](), [xtuner/v1/engine/train_engine.py:157-184]()

- **Model Instantiation**: Model configuration classes call `.build()` inside a `meta` device context (`torch.device("meta")`), followed by FSDP parameter sharding via `TrainEngine.build_model()` [xtuner/v1/engine/train_engine.py:173-181]().
- **Optimizer Partitioning**: Optimizer configs like `MuonConfig` inspect model parameter dimensions during `.build()` to route 2D weight matrices to specialized optimizers while leaving embeddings and norms to AdamW [xtuner/v1/config/optim.py:82-158]().

Sources: [xtuner/v1/engine/train_engine.py:173-181](), [xtuner/v1/config/optim.py:82-158]()

---

## Legacy Configs and DeepSpeed ZeRO Integration

Legacy MMEngine workflows integrate with DeepSpeed through JSON configuration files.

- **ZeRO-2 Setup**: `deepspeed_zero2.json` enables optimizer and gradient state partitioning without tensor sharding [xtuner/configs/deepspeed/deepspeed_zero2.json]().
- **ZeRO-3 Setup**: `deepspeed_zero3.json` and `deepspeed_zero3_offload.json` provide full parameter partitioning across data-parallel ranks, with optional CPU offloading for weights and optimizer states [xtuner/configs/deepspeed/deepspeed_zero3.json](), [xtuner/configs/deepspeed/deepspeed_zero3_offload.json]().
- **CLI Integration**: When `--deepspeed` is specified alongside `--launcher`, the training entrypoint injects the JSON configuration into transformers `TrainingArguments` [xtuner/tools/train.py:37-41](), [xtuner/tools/train.py:164-186]().

Sources: [xtuner/tools/train.py:37-41](), [xtuner/tools/train.py:164-186](), [xtuner/configs/deepspeed/deepspeed_zero3.json:1-19]()

---

# Page: Data Systems

# Data Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/datasets/test_glm53_vl_collator.py](tests/datasets/test_glm53_vl_collator.py)
- [tests/datasets/test_glm53_vl_tokenize_fn.py](tests/datasets/test_glm53_vl_tokenize_fn.py)
- [tests/datasets/test_jsonl_dataset.py](tests/datasets/test_jsonl_dataset.py)
- [xtuner/v1/data_proto/sequence_context.py](xtuner/v1/data_proto/sequence_context.py)
- [xtuner/v1/datasets/__init__.py](xtuner/v1/datasets/__init__.py)
- [xtuner/v1/datasets/collator.py](xtuner/v1/datasets/collator.py)
- [xtuner/v1/datasets/config.py](xtuner/v1/datasets/config.py)
- [xtuner/v1/datasets/data_item.py](xtuner/v1/datasets/data_item.py)
- [xtuner/v1/datasets/ftdp.py](xtuner/v1/datasets/ftdp.py)
- [xtuner/v1/datasets/jsonl.py](xtuner/v1/datasets/jsonl.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py](xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py)
- [xtuner/v1/datasets/utils.py](xtuner/v1/datasets/utils.py)
- [xtuner/v1/utils/dist_utils.py](xtuner/v1/utils/dist_utils.py)

</details>



XTuner's data system transforms raw data sources into optimized training batches through a multi-stage pipeline. The system handles both text-only and multimodal datasets, incorporating optimizations for distributed training via memory-mapped shared files (`SharedMemory`), parallel tokenization, and high GPU utilization through sophisticated packing strategies.

For a detailed breakdown of dataset loading, tokenization pipelines, and cache meta files, see [Dataset Loading and Tokenization](#4.1). For details on packing algorithms, custom samplers, and collation protocols, see [Packing, Sampling, and Collation](#4.2).

## Data Pipeline Architecture

The data pipeline consists of progressive stages that take raw JSONL entries or multimodal records, serialize and cache tokenizations, pack variable-length instances into fixed-length blocks, sample across datasets, and collate them into the unified `SequenceContext` protocol.

**Data Pipeline Flow and Code Mapping**

```mermaid
flowchart LR
    subgraph Loading["Loading Stage"]
        direction TB
        JsonlDataset["xtuner/v1/datasets/jsonl.py:JsonlDataset"]
        VLMJsonlDataset["xtuner/v1/datasets/vlm_jsonl.py:VLMJsonlDataset"]
    end
    
    subgraph Tokenization["Tokenization Stage"]
        direction TB
        CachableTokenizeFunction["xtuner/v1/datasets/utils.py:CachableTokenizeFunction"]
        FTDPTokenizeFunction["xtuner/v1/datasets/ftdp.py:FtdpTokenizeFunction"]
    end
    
    subgraph Packing["Packing Stage"]
        direction TB
        HardPackDataset["xtuner/v1/datasets/packing.py:HardPackDataset"]
        ExpandSoftPackDataset["xtuner/v1/datasets/packing.py:ExpandSoftPackDataset"]
        MLLMPretrainHybridPackDataset["xtuner/v1/datasets/packing.py:MLLMPretrainHybridPackDataset"]
    end
    
    subgraph Collation["Collation & Protocol"]
        direction TB
        Collator["xtuner/v1/datasets/collator.py:sft_llm_collator"]
        SequenceContext["xtuner/v1/data_proto/sequence_context.py:SequenceContext"]
    end
    
    JsonlDataset --> CachableTokenizeFunction
    VLMJsonlDataset --> CachableTokenizeFunction
    CachableTokenizeFunction --> HardPackDataset
    CachableTokenizeFunction --> ExpandSoftPackDataset
    CachableTokenizeFunction --> MLLMPretrainHybridPackDataset
    HardPackDataset --> Collator
    ExpandSoftPackDataset --> Collator
    MLLMPretrainHybridPackDataset --> Collator
    Collator --> SequenceContext
```

Sources: [xtuner/v1/datasets/jsonl.py:59-81](), [xtuner/v1/datasets/packing.py:37-220](), [xtuner/v1/datasets/collator.py:108-132](), [xtuner/v1/datasets/utils.py:136-161]()

## Key Concepts

### SequenceContext Protocol

`SequenceContext` acts as the unified data protocol carrying sequence tensors, cumulative lengths, position IDs, and multimodal attributes (`pixel_values`, `image_grid_thw`, `mm_token_type_ids`) for model forward passes. To avoid extra overhead and avoid triggering `dataclasses.replace` hooks in PyTorch distributed components, `SequenceContext` is implemented as a standard Python class rather than a `@dataclass` [xtuner/v1/data_proto/sequence_context.py:12-16]().

For deeper information on how collators construct `SequenceContext` and manage cumulative sequence lengths, see [Packing, Sampling, and Collation](#4.2).

Sources: [xtuner/v1/data_proto/sequence_context.py:16-59]()

### Caching System

The caching system avoids redundant tokenization overhead by storing preprocessed sample lengths, labels, and attention FLOP metrics in memory-mapped `.npy` files governed by `.xpuyu-cache-meta.json` [xtuner/v1/datasets/jsonl.py:42-62](). Cache keys incorporate both file hashes (`calculate_xxhash`) and tokenizer hashes (`tokenizer_xxhash`) to guarantee freshness when configurations change [xtuner/v1/datasets/config.py:113-114]().

For detailed mechanics on cache meta files, distributed index generation, and `CachableTokenizeFunction`, see [Dataset Loading and Tokenization](#4.1).

Sources: [xtuner/v1/datasets/jsonl.py:42-78](), [xtuner/v1/datasets/utils.py:136-197]()

### Packing Strategies

Packing groups multiple individual samples into fixed-length sequence blocks to minimize compute waste from padding. XTuner supports multiple packing algorithms including `HardPackDataset` for prefix-boundary pretraining, `ExpandSoftPackDataset` for SFT sequence combinations, and `MLLMPretrainHybridPackDataset` for multimodal pretraining workloads [xtuner/v1/datasets/config.py:30-31]().

For comprehensive details on packing strategies, sampling samplers (`LengthGroupedSampler`, `ParallelSampler`), and proxy attention FLOPs balancing, see [Packing, Sampling, and Collation](#4.2).

Sources: [xtuner/v1/datasets/config.py:30-34](), [xtuner/v1/datasets/packing.py:30-220]()

## Distributed Loading and Processing

To scale across multi-node clusters without redundant disk reads, dataset initialization leverages `SharedMemory` where local rank 0 streams raw file chunks into shared memory segments while remaining ranks open them via mmap [xtuner/v1/datasets/jsonl.py:166-183](). Parallel tokenization workers utilize CPU affinity settings to isolate tokenization overhead [xtuner/v1/datasets/jsonl.py:154-164]().

**Distributed Loading and Tokenization Architecture**

```mermaid
flowchart LR
    subgraph NodeMaster["Local Rank 0 Node"]
        direction TB
        SharedMemoryCreate["xtuner/v1/utils/shm.py:SharedMemory.create"]
        StreamOpen["xtuner/v1/datasets/jsonl.py:_streaming_parallel_open_inplace"]
    end
    
    subgraph WorkerWorkers["Tokenization Workers"]
        direction TB
        TokenizeWorker["xtuner/v1/datasets/jsonl.py:tokenize_worker"]
        Affinity["os.sched_setaffinity"]
    end
    
    SharedMemoryCreate --> StreamOpen
    StreamOpen --> TokenizeWorker
    TokenizeWorker --> Affinity
```

Sources: [xtuner/v1/datasets/jsonl.py:132-183]()

## Multimodal Data Support

Multimodal datasets (`VLMJsonlDataset`) and specialized tokenization functions (`Qwen3VLTokenizeFunction`, `InternS1VLTokenizeFunction`, `Glm53VLTokenizeFunction`) parse rich inputs containing images and videos [xtuner/v1/datasets/__init__.py:13-20](). These structures flow through multimodal collators (`qwen3_vl_sft_collator`, `glm53_vl_sft_collator`) to populate vision tensors alongside text input IDs [xtuner/v1/datasets/collator.py:24-27]().

For details on vision encoders, grid configurations (`image_grid_thw`), and multimodal SequenceContext fields, see [Dataset Loading and Tokenization](#4.1) and [Packing, Sampling, and Collation](#4.2).

Sources: [xtuner/v1/datasets/__init__.py:13-34](), [xtuner/v1/datasets/collator.py:24-28]()

---

## Child Pages

- [Dataset Loading and Tokenization](#4.1) — Detailed coverage of `JsonlDataset`, `VLMJsonlDataset`, shared-memory distributed loading, parallel tokenization, chat templates, and cache meta files.
- [Packing, Sampling, and Collation](#4.2) — In-depth guide on packing datasets, parallel/length-grouped samplers, collators producing `SequenceContext`, CSR representation, and attention FLOP balancing.

---

# Page: Dataset Loading and Tokenization

# Dataset Loading and Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/add-chat-template/SKILL.md](.claude/skills/add-chat-template/SKILL.md)
- [.claude/skills/add-chat-template/agents/openai.yaml](.claude/skills/add-chat-template/agents/openai.yaml)
- [.claude/skills/add-chat-template/scripts/audit_hf_chat_template.py](.claude/skills/add-chat-template/scripts/audit_hf_chat_template.py)
- [.dev_scripts/test_pydantic.py](.dev_scripts/test_pydantic.py)
- [tests/chat_template/test_chat_template.py](tests/chat_template/test_chat_template.py)
- [tests/datasets/test_glm52_chat.py](tests/datasets/test_glm52_chat.py)
- [tests/datasets/test_glm52_openai_tokenize_fn.py](tests/datasets/test_glm52_openai_tokenize_fn.py)
- [tests/datasets/test_glm53_chat.py](tests/datasets/test_glm53_chat.py)
- [tests/datasets/test_intern_vl_tokenize_fn.py](tests/datasets/test_intern_vl_tokenize_fn.py)
- [tests/loss/test_aux_loss.py](tests/loss/test_aux_loss.py)
- [tests/resource/mllm_pretrain_image_example_data.jsonl](tests/resource/mllm_pretrain_image_example_data.jsonl)
- [tests/resource/mllm_sft_multi_image_example_data2.jsonl](tests/resource/mllm_sft_multi_image_example_data2.jsonl)
- [tests/resource/pretrain_example_data.jsonl](tests/resource/pretrain_example_data.jsonl)
- [xtuner/v1/data_proto/messages/__init__.py](xtuner/v1/data_proto/messages/__init__.py)
- [xtuner/v1/data_proto/messages/base.py](xtuner/v1/data_proto/messages/base.py)
- [xtuner/v1/data_proto/messages/chat.py](xtuner/v1/data_proto/messages/chat.py)
- [xtuner/v1/data_proto/messages/glm52_chat.py](xtuner/v1/data_proto/messages/glm52_chat.py)
- [xtuner/v1/data_proto/messages/glm53_chat.py](xtuner/v1/data_proto/messages/glm53_chat.py)
- [xtuner/v1/data_proto/templates/__init__.py](xtuner/v1/data_proto/templates/__init__.py)
- [xtuner/v1/data_proto/templates/chat.py](xtuner/v1/data_proto/templates/chat.py)
- [xtuner/v1/data_proto/templates/hybrid.py](xtuner/v1/data_proto/templates/hybrid.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py](xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_tokenize_fn.py](xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_tokenize_fn.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_utils.py](xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_utils.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_tokenize_fn.py](xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_tokenize_fn.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_utils.py](xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_utils.py)
- [xtuner/v1/datasets/pt_tokenize_fn/__init__.py](xtuner/v1/datasets/pt_tokenize_fn/__init__.py)
- [xtuner/v1/datasets/pt_tokenize_fn/text.py](xtuner/v1/datasets/pt_tokenize_fn/text.py)
- [xtuner/v1/datasets/sft_tokenize_fn/__init__.py](xtuner/v1/datasets/sft_tokenize_fn/__init__.py)
- [xtuner/v1/datasets/sft_tokenize_fn/openai.py](xtuner/v1/datasets/sft_tokenize_fn/openai.py)
- [xtuner/v1/datasets/vlm_jsonl.py](xtuner/v1/datasets/vlm_jsonl.py)

</details>



This page documents the dataset loading and tokenization subsystem in XTuner V1. It focuses on the `JsonlDataset` and `VLMJsonlDataset` classes, distributed file loading using shared memory, parallel tokenization workers, the `CachableTokenizeFunction` interface, `OpenaiTokenizeFunction` / `FtdpTokenizeFunction` implementations, chat templates, and cache meta files.

## Overview

The loading and tokenization layer handles reading JSONL files from disk, distributing them across processes using shared memory, and tokenizing samples in parallel with caching support. The architecture separates data loading from tokenization to enable efficient preprocessing and caching.

**High-Level Data Flow:**

```mermaid
flowchart TB
    subgraph "Input"
        JSONL["JSONL Files"]
    end
    
    subgraph "Loading Layer"
        Init["JsonlDataset.__init__"]
        SharedMem["SharedMemory\n(distributed file loading)"]
        CountOffsets["count_offsets\n(line boundaries)"]
    end
    
    subgraph "Tokenization Layer"
        TokenizeFn["CachableTokenizeFunction\n(OpenaiTokenizeFunction)"]
        Workers["parallel_execute\n(tokenize_worker processes)"]
        Cache["Cache System\n(.xpuyu-cache-meta.json)"]
    end
    
    subgraph "Output"
        GetItem["__getitem__\n(returns DataItem)"]
    end
    
    JSONL --> Init
    Init --> SharedMem
    SharedMem --> CountOffsets
    CountOffsets --> TokenizeFn
    TokenizeFn --> Workers
    Workers --> Cache
    Cache --> GetItem
```

Sources: [xtuner/v1/datasets/jsonl.py:180-609](), [xtuner/v1/datasets/jsonl.py:153-183]()

## JsonlDataset Class

The `JsonlDataset` class loads JSONL files where each line is a JSON object representing one training sample.

**Constructor Signature:**

```python
JsonlDataset(
    anno_path: str,                              # Path to JSONL file
    sample_ratio: float = 1.0,                   # Sampling ratio
    tokenize_fn: CachableTokenizeFunction | None = None,
    name: str = "default",
    cache_dir: str | Path | None = None,         # Cache directory
    max_length: int | None = None,
    cache_tag: str | None = None,                # Optional cache tag
    enable_sequential_sampler: bool = False,
    enable_mmap_shared: bool = False,            # Shared memory for large meta arrays
)
```

**Key Features:**

- **Distributed Loading**: Files are loaded into shared memory once per node rather than once per process.
- **Offset-based Access**: Pre-computes byte offsets for each line to enable random access without loading the entire file into RAM.
- **Tokenization Caching**: Supports hash-based caching to avoid re-tokenizing samples.
- **Sample Filtering**: Automatically filters damaged samples (`num_tokens=0`) and samples exceeding `max_length`.
- **MMap Support**: Large metadata arrays can be memory-mapped and shared across local ranks.

Sources: [xtuner/v1/datasets/jsonl.py:180-609](), [xtuner/v1/datasets/jsonl.py:80-101](), [xtuner/v1/datasets/jsonl.py:65-77]()

## Distributed Loading with SharedMemory

To avoid redundant file I/O when training with multiple processes per node, `JsonlDataset` uses shared memory to load the file once per node and share it across all local processes.

**Distributed Loading Architecture:**

```mermaid
flowchart TB
    subgraph "Node_0"
        Rank0["Rank 0 (Local Master)"]
        Rank1["Rank 1"]
        Rank2["Rank 2"]
        Rank3["Rank 3"]
        SHM0["SharedMemory\n(shm_name_0)"]
    end
    
    subgraph "Node_1"
        Rank4["Rank 4 (Local Master)"]
        Rank5["Rank 5"]
        Rank6["Rank 6"]
        Rank7["Rank 7"]
        SHM1["SharedMemory\n(shm_name_1)"]
    end
    
    File["JSONL File"]
    
    File -->|"parallel read\n(_streaming_parallel_open_inplace)"| Rank0
    File -->|"parallel read"| Rank4
    
    Rank0 --> SHM0
    Rank1 --> SHM0
    Rank2 --> SHM0
    Rank3 --> SHM0
    
    Rank4 --> SHM1
    Rank5 --> SHM1
    Rank6 --> SHM1
    Rank7 --> SHM1
```

**Implementation Details:**

The `_init_shared_memory` method coordinates distributed loading:
1. **Local Master Creation**: Rank 0 on each node creates a `SharedMemory` object.
2. **Parallel File Reading**: Uses `_streaming_parallel_open_inplace` with thread pools to read file chunks in parallel.
3. **Name Broadcasting**: The local master broadcasts its shared memory name to other ranks on the same node using process groups.
4. **Worker Attachment**: Other ranks on the node attach to the existing shared memory by name.

Sources: [xtuner/v1/datasets/jsonl.py:387-423](), [xtuner/v1/datasets/jsonl.py:131-149]()

## Parallel Tokenization Workers

For large datasets, tokenization is parallelized using a custom multiprocessing implementation to avoid frequent serialization overheads.

**Tokenization Worker Architecture:**

```mermaid
flowchart TB
    subgraph "Main_Process"
        QueueIn["data_queue\n(chunks of indices)"]
        QueueOut["out_queue\n(tokenized results)"]
    end
    
    subgraph "Worker_Process"
        Worker["tokenize_worker"]
        SHM["SharedMemory.attach"]
        TknFn["tokenize_fun"]
    end
    
    QueueIn -->|"get chunk"| Worker
    Worker -->|"read bytes"| SHM
    Worker -->|"execute"| TknFn
    TknFn -->|"put results"| QueueOut
```

**Implementation:**

The `parallel_execute` function spawns `tokenize_worker` processes. Workers are pinned to specific CPUs via affinity bindings to improve cache locality. Data is read from shared memory as bytes and passed to the tokenization function.

Sources: [xtuner/v1/datasets/jsonl.py:213-259](), [xtuner/v1/datasets/jsonl.py:153-183]()

## CachableTokenizeFunction Interface

The `CachableTokenizeFunction` abstract base class defines the interface for tokenization functions that support caching.

**Key Methods:**

- `__call__(item, **kwargs)`: Tokenizes a single sample. Returns a `DataItem` or `CacheItem`.
- `hash()`: Returns a unique string identifying the tokenizer and its configuration.
- `set_state(state)`: Switches between `"cache"` (returning token counts) and `"runtime"` (returning full tokenized data).
- `proxy_attention_flops(...)`: Computes a heuristic for computational cost, used for load balancing in packing.

Sources: [xtuner/v1/datasets/utils.py:136-160]()

## OpenaiTokenizeFunction and Chat Templates

The `OpenaiTokenizeFunction` class defined in `xtuner/v1/datasets/sft_tokenize_fn/openai.py` is a primary implementation for processing chat datasets across various model architectures [xtuner/v1/datasets/sft_tokenize_fn/openai.py:21-100](). It dispatches conversation message parsing based on the selected chat template name.

**Entity Mapping: Natural Language Space to Code Entity Space**

```mermaid
flowchart LR
    NL1["Natural Language Conversation\n(\"qwen3.5-vl\" format)"] --> CE1["Qwen35ChatMessages\n(xtuner/v1/data_proto/messages/qwen35_chat.py)"]
    NL2["Natural Language Conversation\n(\"glm5.2\" format)"] --> CE2["Glm52ChatMessages\n(xtuner/v1/data_proto/messages/glm52_chat.py)"]
    NL3["Natural Language Conversation\n(\"glm5.3\" format)"] --> CE3["Glm53ChatMessages\n(xtuner/v1/data_proto/messages/glm53_chat.py)"]
    
    CE1 --> RunTkn["OpenaiTokenizeFunction.__call__\n(xtuner/v1/datasets/sft_tokenize_fn/openai.py)"]
    CE2 --> RunTkn
    CE3 --> RunTkn
```

Sources: [xtuner/v1/datasets/sft_tokenize_fn/openai.py:21-78](), [xtuner/v1/data_proto/messages/__init__.py:1-9]()

**Chat Template Registry (`CHAT_TEMPLATE_MAP`):**

Supported templates include `glm5.2`, `glm5.3`, `qwen3.5-vl`, `intern-s1`, `internvl-3.5`, `qwen3-vl`, `llama3`, `qwen3`, `gpt-oss`, and `deepseek-v3` [xtuner/v1/data_proto/templates/__init__.py:10-120](). Each template configures tokens such as system/user/assistant delimiters, stop words, and multimodal markers.

**Multimodal Media Parsing:**

For multimodal datasets, `collect_image_video_paths_and_extra` parses image and video paths, dimensions (`image_wh`), frame counts, and timestamps from message structures [xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py:32-104]().

Sources: [xtuner/v1/datasets/sft_tokenize_fn/openai.py:21-118](), [xtuner/v1/data_proto/templates/__init__.py:10-120](), [xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py:32-104]()

## Caching System

XTuner implements a caching system to speed up dataset initialization and avoid redundant tokenization:

1. **Offsets Cache**: Stores `offsets.npy` which contains the byte position of every line in the JSONL file.
2. **Token Counts Cache**: Stores `num_tokens.npy` which contains sequence lengths for every sample.
3. **Cache Meta Files**: Tracked via `.xpuyu-cache-meta.json` files alongside cache data.

**Cache Invalidation:**
The system uses `tokenizer_xxhash` to generate a hash of the tokenizer files and configuration. If the tokenizer or the `tokenize_fn` source code changes, the hash changes, triggering a re-tokenization.

Sources: [xtuner/v1/datasets/jsonl.py:42](), [xtuner/v1/datasets/jsonl.py:208-330](), [xtuner/v1/datasets/utils.py:180-189]()

## VLMJsonlDataset Class

The `VLMJsonlDataset` class extends standard loading for Vision-Language Models by adding `media_root` resolution and specialized MLLM tokenize functions.

**Implementation Details:**
- Inherits core loading logic from `JsonlDataset`.
- Computes proxy attention flops via `@with_proxy_attention_flops` to account for high computational costs of image/video tokens during packing.
- Stores multimodal tensors like `pixel_values` and `image_grid_thw` in `SequenceContext`.

Sources: [xtuner/v1/datasets/vlm_jsonl.py:16-52](), [xtuner/v1/datasets/utils.py:105-133](), [xtuner/v1/data_proto/sequence_context.py:84-91]()

## SequenceContext and Data Flow

The `SequenceContext` class encapsulates token IDs, cumulative sequence lengths for variable-length attention, and multimodal tensors [xtuner/v1/data_proto/sequence_context.py:58-156]().

| Field | Description | Source |
| :--- | :--- | :--- |
| `input_ids` | Token indices for the language model | [xtuner/v1/data_proto/sequence_context.py:72]() |
| `cu_seq_lens_q` | Cumulative sequence lengths for query (Varlen Attn) | [xtuner/v1/data_proto/sequence_context.py:73]() |
| `pixel_values` | Visual features for MLLM models | [xtuner/v1/data_proto/sequence_context.py:89]() |
| `image_grid_thw` | Grid dimensions for Qwen2/3-VL visual patches | [xtuner/v1/data_proto/sequence_context.py:85]() |

**Data Flow from JSONL to SequenceContext:**

```mermaid
flowchart LR
    Raw["JSONL Line\n(dict)"]
    DataItem["DataItem\n(input_ids, labels)"]
    Collator["Collator\n(sft_llm_collator)"]
    SeqCtx["SequenceContext\n(packed tensors)"]

    Raw -->|"TokenizeFunction"| DataItem
    DataItem -->|"Packing Strategy"| DataItem
    DataItem --> Collator
    Collator --> SeqCtx
```

Sources: [xtuner/v1/data_proto/sequence_context.py:58-156](), [xtuner/v1/datasets/collator.py:97-105]()

---

# Page: Packing, Sampling, and Collation

# Packing, Sampling, and Collation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/datasets_architecture.md](.claude/rules/datasets_architecture.md)
- [.dev_scripts/gen_data_pack_schedule.py](.dev_scripts/gen_data_pack_schedule.py)
- [docs/assets/images/flowchart/dataflow.png](docs/assets/images/flowchart/dataflow.png)
- [docs/assets/images/flowchart/group-by-length.png](docs/assets/images/flowchart/group-by-length.png)
- [docs/assets/images/flowchart/group.png](docs/assets/images/flowchart/group.png)
- [docs/assets/images/flowchart/jsonl-cache.png](docs/assets/images/flowchart/jsonl-cache.png)
- [docs/assets/images/flowchart/pack.png](docs/assets/images/flowchart/pack.png)
- [docs/assets/images/flowchart/tutorial_dataflow.png](docs/assets/images/flowchart/tutorial_dataflow.png)
- [docs/design/custom_pack_sampler.md](docs/design/custom_pack_sampler.md)
- [docs/pygments_extension/python_lexers.py](docs/pygments_extension/python_lexers.py)
- [docs/sphinx_patch/__init__.py](docs/sphinx_patch/__init__.py)
- [docs/zh_cn/pretrain_sft/advanced_tutorial/data_flow.md](docs/zh_cn/pretrain_sft/advanced_tutorial/data_flow.md)
- [docs/zh_cn/pretrain_sft/advanced_tutorial/index.rst](docs/zh_cn/pretrain_sft/advanced_tutorial/index.rst)
- [docs/zh_cn/pretrain_sft/tutorial/dataset.md](docs/zh_cn/pretrain_sft/tutorial/dataset.md)
- [tests/datasets/test_dataloader.py](tests/datasets/test_dataloader.py)
- [tests/datasets/test_dataset.py](tests/datasets/test_dataset.py)
- [tests/datasets/test_pack_config_from_pack_infos.py](tests/datasets/test_pack_config_from_pack_infos.py)
- [tests/datasets/test_preset_dataloader.py](tests/datasets/test_preset_dataloader.py)
- [tests/datasets/test_preset_pack_dataset.py](tests/datasets/test_preset_pack_dataset.py)
- [tests/datasets/test_preset_sampler.py](tests/datasets/test_preset_sampler.py)
- [xtuner/v1/datasets/build.py](xtuner/v1/datasets/build.py)
- [xtuner/v1/datasets/dataloader.py](xtuner/v1/datasets/dataloader.py)
- [xtuner/v1/datasets/packing.py](xtuner/v1/datasets/packing.py)
- [xtuner/v1/datasets/preset_pack.py](xtuner/v1/datasets/preset_pack.py)
- [xtuner/v1/datasets/preset_sampler.py](xtuner/v1/datasets/preset_sampler.py)
- [xtuner/v1/datasets/sampler.py](xtuner/v1/datasets/sampler.py)

</details>



This page documents the final stages of XTuner's data pipeline: packing, sampling, and collation. These components transform tokenized datasets into training-ready batches optimized for GPU utilization. For information about dataset loading and tokenization that precedes these stages, see [docs/zh_cn/pretrain_sft/tutorial/dataset.md:1-142](). For information about the unified data protocol (`SequenceContext`) produced by collators, see [docs/design/custom_pack_sampler.md:1-217]().

## Purpose and Scope

The packing, sampling, and collation subsystem addresses three critical challenges in efficient training:

1.  **Packing**: Combines multiple short sequences into fixed-length batches (`pack_max_length`) to minimize padding waste and maximize token throughput.
2.  **Sampling**: Controls the order and distribution of samples across distributed workers, ensuring deterministic shuffling, length-aware batching (`LengthGroupedSampler`), or preset deterministic consumption (`PresetSampler`).
3.  **Collation**: Converts packed samples into `SequenceContext` objects containing all metadata (attention masks via CSR `cu_seq_lens`, vision tensors, position IDs, shifted labels) needed for training.

These stages operate between tokenized datasets (like `JsonlDataset` [.claude/rules/datasets_architecture.md:35-44]()) and the `TrainEngine`, maximizing GPU utilization while maintaining correctness in distributed training scenarios.

---

## Pipeline Overview

The following diagram illustrates how data flows from raw tokenized items through packing and sampling to the final collated output.

### Data Flow: From Tokenized Samples to SequenceContext

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        direction TB
        "JsonlDataset" --> "DataItem"
        "VLMJsonlDataset" --> "BaseMLLMDataItem"
    end

    subgraph "CodeEntitySpace"
        direction TB
        subgraph "PackingStrategies"
            "HardPackDataset"
            "_LegacySoftPackDataset"
            "MLLMPretrainHybridPackDataset"
            "PresetPackDataset"
        end

        subgraph "SamplingStrategies"
            "ParallelSampler"
            "LengthGroupedSampler"
            "PresetSampler"
        end

        subgraph "Collators"
            "sft_llm_collator"
            "intern_s1_vl_sft_collator"
            "qwen3_vl_sft_collator"
        end
    end

    subgraph "TrainingSpace"
        "SequenceContext"
        "shifted_labels"
    end

    "DataItem" --> "HardPackDataset"
    "BaseMLLMDataItem" --> "_LegacySoftPackDataset"
    "HardPackDataset" --> "ParallelSampler"
    "_LegacySoftPackDataset" --> "LengthGroupedSampler"
    "ParallelSampler" --> "sft_llm_collator"
    "LengthGroupedSampler" --> "intern_s1_vl_sft_collator"
    "sft_llm_collator" --> "SequenceContext"
    "intern_s1_vl_sft_collator" --> "shifted_labels"
```

Sources: [.claude/rules/datasets_architecture.md:64-88](), [xtuner/v1/datasets/packing.py:37-123](), [xtuner/v1/datasets/sampler.py:28-185]()

---

## Packing Strategies

Packing combines multiple short sequences into fixed-length batches to reduce padding overhead. XTuner implements several strategies, each optimized for different use cases.

### Hard Packing (`HardPackDataset`)

`HardPackDataset` packs sequences to exactly `pack_max_length` tokens, potentially splitting individual samples across multiple packed batches [tests/datasets/test_dataset.py:49-78]().

**Key Characteristics**:
*   **Zero Padding**: Sequences are packed back-to-back until the limit is reached.
*   **Sample Splitting**: A single long sample may start in one pack and finish in the next.
*   **Deterministic Construction**: Computed deterministically from a given seed [.claude/rules/datasets_architecture.md:64-69]().

### Soft Packing (`_LegacySoftPackDataset` and Soft Splitters)

`_LegacySoftPackDataset` and associated soft splitters pack sequences opportunistically without splitting samples, allowing some padding at pack boundaries to maintain sample integrity [xtuner/v1/datasets/packing.py:72-123]().

**Key Characteristics**:
*   **Preservation**: Samples remain intact; no sample is split across batches.
*   **Efficiency**: Uses an extraction buffer and `closest_sum_indices` to search for samples that best fit the remaining space in a pack [xtuner/v1/datasets/packing.py:150-163]().
*   **Load Balancing**: Supports `proxy_attn_flops` load balancing, which estimates Flash Attention computational complexity by summing squared block counts [xtuner/v1/datasets/packing.py:189-207]().

### Hybrid Packing (`MLLMPretrainHybridPackDataset`)

Designed for multimodal pretraining, this strategy applies different packing rules based on the dataset type [xtuner/v1/datasets/sampler.py:16-18]().
*   **Text Datasets**: Typically use hard packing for maximum density.
*   **VLM Datasets**: Use soft packing to ensure image-text pairs are not split, preserving vision-language alignment.

### Preset Packing (`PresetPackDataset` & Offline Recipes)

`PresetPackDataset` supports "Offline Data Recipes" by loading pre-computed packing configurations from `.npy` directories and JSON manifests (`boundaries.npy`, `samples.npy`, `paths.json`) [docs/design/custom_pack_sampler.md:62-82](). This allows strict control over training sequence orders and supports complex data mixture ratios that can be resumed precisely [.claude/rules/datasets_architecture.md:70-74]().

Sources: [xtuner/v1/datasets/packing.py:37-123](), [tests/datasets/test_dataset.py:49-78](), [docs/design/custom_pack_sampler.md:62-92](), [.claude/rules/datasets_architecture.md:64-75]()

---

## Sampling Strategies

Samplers control the order and distribution of samples across distributed workers.

### ParallelSampler

The default sampler for distributed training. It ensures each rank receives a unique subset of the dataset [xtuner/v1/datasets/sampler.py:28-65]().
*   **Round-Up / Round-Down**: Supports rounding up via extra sample replication or non-distributed matching [xtuner/v1/datasets/sampler.py:37-46]().
*   **Deterministic**: Uses a seeded torch generator based on `seed + epoch` for reproducibility across ranks [xtuner/v1/datasets/sampler.py:98-101]().
*   **State Management**: Implements `get_state_dict` and `load_state_dict` tracking `epoch`, `step`, and batch configurations [xtuner/v1/datasets/sampler.py:134-160]().

### LengthGroupedSampler

Minimizes padding by grouping sequences of similar lengths into the same batch [xtuner/v1/datasets/sampler.py:179-305]().
*   **Mega-Batches**: Shuffles indices and creates large mega-batches (`GROUP_BATCH_FACTOR`) [xtuner/v1/datasets/sampler.py:166-176]().
*   **Sorting**: Sorts sequences within each mega-batch by length in descending order [xtuner/v1/datasets/sampler.py:170]().
*   **Grouping**: Forms mini-batches from these sorted sequences to ensure GPUs process similar workloads, reducing execution time variance across devices.

### PresetSampler

Consumes packs in a fixed user-defined order loaded from `.npy` files via memory-mapping (`mmap_mode='r'`) [xtuner/v1/datasets/preset_sampler.py:1-43]().
*   **Memory Efficiency**: Multiple worker processes on a node share the virtual memory mapping, avoiding duplicate RAM consumption [xtuner/v1/datasets/preset_sampler.py:31-35]().
*   **Alignment**: Truncates the global order to the largest multiple of `global_batch_size * world_size` (round-down), then slices per rank as `effective[rank::world_size]` [xtuner/v1/datasets/preset_sampler.py:139-164]().

Sources: [xtuner/v1/datasets/sampler.py:28-185](), [xtuner/v1/datasets/preset_sampler.py:1-179]()

---

## Collation and SequenceContext

Collators are the final step in the pipeline. They take a list of samples or packs and produce a unified `SequenceContext` data protocol instance.

### The Collation Process

```mermaid
sequenceDiagram
    participant "JsonlDataset" as D
    participant "sft_llm_collator" as C
    participant "SequenceContext" as SC
    
    D->>C: "List[DataItem] (Packed Samples)"
    Note over C: "Concatenate input_ids & labels"
    C->>C: "Shift labels for causal LM [1:]"
    C->>C: "Compute cu_seq_lens (CSR format)"
    C->>SC: "__init__ SequenceContext"
    Note over SC: "Attributes: input_ids, cu_seq_lens_q, num_padding"
```

### Key Collator Features & CSR Representation

*   **CSR Representation**: Variable-length sequences within packed batches are tracked using Compressed Sparse Row (CSR) cumulative boundary arrays (`cu_seq_lens_q` and `cu_seq_lens_k`), allowing Flash Attention kernels to process packed sequences without padding tokens.
*   **Multimodal Integration**: Multimodal collators (such as `intern_s1_vl_sft_collator` and `qwen3_vl_sft_collator`) bundle text token ids with vision tensors (`pixel_values`), spatial grid dimensions (`image_grid_thw`), and multi-modal rotary position embeddings (MRoPE).
*   **SequenceContext Data Protocol**: Serves as the immutable protocol container passed directly into model forward methods.

Sources: [tests/datasets/test_dataloader.py:42-60](), [.claude/rules/datasets_architecture.md:8-22]()

---

# Page: Multimodal Model Support

# Multimodal Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xtuner/v1/engine/config.py](xtuner/v1/engine/config.py)
- [xtuner/v1/model/compose/intern_s1/intern_s1_config.py](xtuner/v1/model/compose/intern_s1/intern_s1_config.py)
- [xtuner/v1/model/compose/internvl/__init__.py](xtuner/v1/model/compose/internvl/__init__.py)
- [xtuner/v1/model/compose/internvl/internvl_config.py](xtuner/v1/model/compose/internvl/internvl_config.py)
- [xtuner/v1/model/compose/internvl/modeling_internvl.py](xtuner/v1/model/compose/internvl/modeling_internvl.py)
- [xtuner/v1/model/compose/internvl/modeling_projector.py](xtuner/v1/model/compose/internvl/modeling_projector.py)
- [xtuner/v1/model/compose/internvl/modeling_vision.py](xtuner/v1/model/compose/internvl/modeling_vision.py)
- [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py](xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py)
- [xtuner/v1/ops/others.py](xtuner/v1/ops/others.py)

</details>



XTuner V1 provides robust, high-performance support for Multimodal Large Language Models (MLLMs). It accommodates advanced architectures such as **InternS1**, **Qwen3-VL**, **Qwen3.5-VL**, **InternVL**, and **GLM-5.3-VL**. These models seamlessly integrate high-resolution vision encoders with powerful dense or Mixture-of-Experts (MoE) language backbones via specialized projection layers and unified training pipelines.

For deep technical details on model construction, see [Vision-Language Model Architecture](#5.1). For specifics on data preparation, tokenization, and execution, see [Multimodal Training and Inference](#5.2).

## Multimodal Architecture Overview

The multimodal support in XTuner isolates vision and language components while binding them through the `BaseComposeConfig` and model building abstractions [xtuner/v1/engine/config.py:11-15](). A typical model consists of a **Vision Tower** (e.g., `InternS1VisionConfig`, `Qwen3VLVisionConfig`, `InternVLVisionConfig`), a **Multimodal Projector**, and a **Language Model**.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        IMG["ImageVideoInput"]
        TXT["TextPromptInput"]
    end

    subgraph "CodeEntitySpace"
        VE["InternS1VisionModel / Qwen3VLVisionModel<br/>xtuner/v1/model/compose/"]
        PROJ["InternS1MultiModalProjector / Qwen3VLProjector<br/>xtuner/v1/model/compose/"]
        LLM["Qwen3MoE / Qwen3VLForConditionalGeneration<br/>xtuner/v1/model/compose/"]
    end

    IMG --> VE
    VE -->|VisualFeatures| PROJ
    PROJ -->|VisualEmbeddings| LLM
    TXT -->|Tokenization| LLM
    LLM -->|NextTokenPrediction| OUT["ResponseOutput"]

    style VE stroke-dasharray: 5 5
    style LLM stroke-dasharray: 5 5
```

Sources: [xtuner/v1/model/compose/intern_s1/intern_s1_config.py:23-87](), [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:25-82](), [xtuner/v1/model/compose/internvl/internvl_config.py:21-83]()

### Supported Model Families
*   **InternS1**: Configured via `InternS1BaseConfig` [xtuner/v1/model/compose/intern_s1/intern_s1_config.py:89-114]() with pixel-shuffle downsampling and dynamic patching.
*   **Qwen3-VL**: Configured via `Qwen3VLBaseConfig` [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:84-121](), featuring DeepStack visual indices and 3D rotary positional embeddings (MRoPE).
*   **Qwen3.5-VL**: Extends Qwen3 with advanced DeepStack visual indexing and split-expert MoE integration.
*   **InternVL**: Implemented through `InternVLBaseConfig` [xtuner/v1/model/compose/internvl/internvl_config.py:85-120]() and `InternVLForConditionalGeneration` [xtuner/v1/model/compose/internvl/modeling_internvl.py:16-29](), bridging vision towers with HuggingFace key-mapping compatibility.
*   **GLM-5.3-VL**: Incorporates specialized vision components alongside sparse multi-latent attention language backbones.

For details, see [Vision-Language Model Architecture](#5.1).

## Multimodal Data Protocol and Flow

XTuner coordinates multimodal training inputs using unified sequence representations. Image tensors, grid dimensions, and mask flags flow through specialized tokenizers and collation functions before reaching model forward methods.

```mermaid
graph LR
    subgraph "DataProcessing"
        DS["DatasetLoad"] --> TOK["MLLMTokenizeFunction"]
    end

    subgraph "SequenceConstruction"
        TOK --> COL["MultimodalCollator"]
        COL --> SC["SequenceContext"]
    end

    subgraph "ExecutionSpace"
        SC --> FWD["Qwen3VLForConditionalGeneration.forward"]
        FWD --> VIS["ExtractVisualFeatures"]
        FWD --> EMB["EmbedTokensAndMerge"]
    end

    style SC stroke-dasharray: 5 5
```

Sources: [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:84-106](), [xtuner/v1/model/compose/internvl/modeling_internvl.py:16-29]()

For details, see [Multimodal Training and Inference](#5.2).

## Training and Inference Pipeline

The multimodal training pipeline integrates image/video preprocessing, frozen or trainable vision encoder hooks, projector mapping, and hybrid packing for pretraining or fine-tuning workflows.

1.  **Configuration & Initialization**: Model parameters and freeze flags (`freeze_vision`, `freeze_projector`, `freeze_language`) are configured using Pydantic schemas [xtuner/v1/model/compose/intern_s1/intern_s1_config.py:105-107]().
2.  **Preprocessing & Tokenization**: Inputs are parsed into pixel values, grid dimensions, and text token ids via custom dataset handlers.
3.  **Forward Pass & Feature Fusion**: Visual tokens are extracted, projected, and interleaved into the language embedding stream according to positional masks.
4.  **Inference**: Supports streaming generation, multimodal chat prompts, and adapter loading via the command-line interface.

For details on data pipelines, hybrid packing, and chat inference, see [Multimodal Training and Inference](#5.2).

## Child Pages
- [Vision-Language Model Architecture](#5.1): Detailed breakdown of `InternS1`, `Qwen3-VL`, `Qwen3.5-VL`, `InternVL`, and `GLM-5.3-VL` vision towers, projectors, feature merging, and MRoPE.
- [Multimodal Training and Inference](#5.2): Guide to image/video preprocessing, MLLM tokenization, `prepare_inputs_labels_for_multimodal`, hybrid packing, and chat inference.

Sources: [xtuner/v1/model/compose/intern_s1/intern_s1_config.py:23-114](), [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:25-121](), [xtuner/v1/model/compose/internvl/internvl_config.py:21-120]()

---

# Page: Vision-Language Model Architecture

# Vision-Language Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autotest/config/qwen3_5_ep2_mtp4_vl.py](autotest/config/qwen3_5_ep2_mtp4_vl.py)
- [tests/model/test_ep_load_metrics.py](tests/model/test_ep_load_metrics.py)
- [tests/model/test_fsdp_checkpoint.py](tests/model/test_fsdp_checkpoint.py)
- [tests/model/test_glm52_mtp_checkpoint_repro.py](tests/model/test_glm52_mtp_checkpoint_repro.py)
- [tests/model/test_glm53_vision.py](tests/model/test_glm53_vision.py)
- [tests/model/test_moe_ignored_grad_sync.py](tests/model/test_moe_ignored_grad_sync.py)
- [tests/model/test_recompute.py](tests/model/test_recompute.py)
- [tests/optim/test_muon.py](tests/optim/test_muon.py)
- [tests/optim/test_muon_conv_layout.py](tests/optim/test_muon_conv_layout.py)
- [tests/rl/conftest.py](tests/rl/conftest.py)
- [tests/rl/test_prepare_train_data.py](tests/rl/test_prepare_train_data.py)
- [tests/rl/test_single_turn_agent_loop.py](tests/rl/test_single_turn_agent_loop.py)
- [tests/utils/test_activation_offload.py](tests/utils/test_activation_offload.py)
- [xtuner/v1/config/optim.py](xtuner/v1/config/optim.py)
- [xtuner/v1/engine/config.py](xtuner/v1/engine/config.py)
- [xtuner/v1/model/compose/base.py](xtuner/v1/model/compose/base.py)
- [xtuner/v1/model/compose/glm53/modeling_projector.py](xtuner/v1/model/compose/glm53/modeling_projector.py)
- [xtuner/v1/model/compose/glm53/modeling_vision.py](xtuner/v1/model/compose/glm53/modeling_vision.py)
- [xtuner/v1/model/compose/glm53/vision_utils.py](xtuner/v1/model/compose/glm53/vision_utils.py)
- [xtuner/v1/model/compose/intern_s1/intern_s1_config.py](xtuner/v1/model/compose/intern_s1/intern_s1_config.py)
- [xtuner/v1/model/compose/intern_s1/modeling_intern_s1.py](xtuner/v1/model/compose/intern_s1/modeling_intern_s1.py)
- [xtuner/v1/model/compose/intern_s1/modeling_projector.py](xtuner/v1/model/compose/intern_s1/modeling_projector.py)
- [xtuner/v1/model/compose/intern_s1/modeling_vision.py](xtuner/v1/model/compose/intern_s1/modeling_vision.py)
- [xtuner/v1/model/compose/internvl/__init__.py](xtuner/v1/model/compose/internvl/__init__.py)
- [xtuner/v1/model/compose/internvl/internvl_config.py](xtuner/v1/model/compose/internvl/internvl_config.py)
- [xtuner/v1/model/compose/internvl/modeling_internvl.py](xtuner/v1/model/compose/internvl/modeling_internvl.py)
- [xtuner/v1/model/compose/internvl/modeling_projector.py](xtuner/v1/model/compose/internvl/modeling_projector.py)
- [xtuner/v1/model/compose/internvl/modeling_vision.py](xtuner/v1/model/compose/internvl/modeling_vision.py)
- [xtuner/v1/model/compose/qwen3_vl/modeling_projector.py](xtuner/v1/model/compose/qwen3_vl/modeling_projector.py)
- [xtuner/v1/model/compose/qwen3_vl/modeling_qwen3_vl.py](xtuner/v1/model/compose/qwen3_vl/modeling_qwen3_vl.py)
- [xtuner/v1/model/compose/qwen3_vl/modeling_vision.py](xtuner/v1/model/compose/qwen3_vl/modeling_vision.py)
- [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py](xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py)
- [xtuner/v1/model/utils/__init__.py](xtuner/v1/model/utils/__init__.py)
- [xtuner/v1/model/utils/checkpointing.py](xtuner/v1/model/utils/checkpointing.py)
- [xtuner/v1/ops/others.py](xtuner/v1/ops/others.py)
- [xtuner/v1/optim/muon.py](xtuner/v1/optim/muon.py)
- [xtuner/v1/rl/trainer/controller.py](xtuner/v1/rl/trainer/controller.py)
- [xtuner/v1/rl/trainer/worker.py](xtuner/v1/rl/trainer/worker.py)
- [xtuner/v1/utils/activation_offload.py](xtuner/v1/utils/activation_offload.py)

</details>



## Purpose and Scope

This document details the architecture of vision-language models (VLMs) in XTuner, including the structure of vision encoders, multimodal projectors, feature merging, DeepStack visual indexes, `BaseComposeModel` integration, multimodal `SequenceContext` fields, and MRoPE (Multimodal Rotary Position Embedding). It covers the primary VLM families supported: **InternS1**, **InternVL**, **Qwen3VL**, and **Qwen3.5-VL**.

The architecture follows a modular composition design:
1. **Vision Encoder (`vision_config` / `vision_tower`)**: Processes raw image or video pixels into visual token embeddings [xtuner/v1/model/compose/base.py:47](), [xtuner/v1/model/compose/base.py:77]().
2. **Multimodal Projector (`projector_config` / `multi_modal_projector`)**: Maps visual features to the language model's hidden dimension and downsamples spatial tokens [xtuner/v1/model/compose/base.py:48](), [xtuner/v1/model/compose/base.py:78]().
3. **Language Model (`text_config` / `language_model`)**: Processes text tokens and integrated visual embeddings, supporting both Dense and MoE backbones (e.g., Qwen3MoE) [xtuner/v1/model/compose/base.py:49](), [xtuner/v1/model/compose/base.py:79]().

Sources: [xtuner/v1/model/compose/base.py:17-25](), [xtuner/v1/model/compose/base.py:42-53](), [xtuner/v1/model/compose/base.py:72-80](), [xtuner/v1/model/compose/intern_s1/intern_s1_config.py:89-113](), [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:84-106](), [xtuner/v1/model/compose/internvl/internvl_config.py:85-108]()

---

## High-Level VLM Architecture

The following diagram bridges natural language concepts to the precise code entities in XTuner's codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RawData["RawInputData<br/>(pixel_values, image_grid_thw, input_ids)"]
    end
    
    subgraph "CodeEntitySpace"
        SeqCtx["SequenceContext<br/>(xtuner/v1/data_proto/sequence_context.py)"]
        BaseCompModel["BaseComposeModel<br/>(xtuner/v1/model/compose/base.py)"]
        InternS1VM["InternS1VisionModel<br/>(modeling_vision.py)"]
        Qwen3VM["Qwen3VLVisionModel<br/>(modeling_vision.py)"]
        InternVLVM["InternVLVisionModel<br/>(modeling_vision.py)"]
        S1Proj["InternS1MultiModalProjector<br/>(modeling_projector.py)"]
        Q3Proj["Qwen3VLProjector<br/>(modeling_projector.py)"]
        LLModel["language_model<br/>(Qwen3MoE / Qwen3Dense)"]
    end
    
    RawData --> SeqCtx
    SeqCtx --> BaseCompModel
    BaseCompModel --> InternS1VM
    BaseCompModel --> Qwen3VM
    BaseCompModel --> InternVLVM
    
    InternS1VM --> S1Proj
    Qwen3VM --> Q3Proj
    InternVLVM --> S1Proj
    
    S1Proj --> LLModel
    Q3Proj --> LLModel
```

**Figure: Bridging VLM Concepts to Code Entities**

Sources: [xtuner/v1/model/compose/base.py:31-41](), [xtuner/v1/model/compose/base.py:72-80](), [xtuner/v1/model/compose/intern_s1/modeling_intern_s1.py:50-120](), [xtuner/v1/model/compose/qwen3_vl/modeling_qwen3_vl.py:31-77](), [xtuner/v1/model/compose/internvl/modeling_internvl.py:29]()

---

## Multimodal SequenceContext Fields and MRoPE

The `SequenceContext` class acts as the unified data protocol across data loaders, trainers, and multimodal models [xtuner/v1/data_proto/sequence_context.py](). For vision-language models, `SequenceContext` holds specialized fields required for spatial/temporal handling and positional embeddings.

### Core Multimodal Attributes

| Attribute | Type | Description | Code Pointer |
|-----------|------|-------------|--------------|
| `pixel_values` | `torch.FloatTensor` | Input image/video pixels normalized for the vision tower. | [xtuner/v1/model/compose/intern_s1/modeling_intern_s1.py:127]() |
| `image_grid_thw` | `torch.Tensor` | Temporal, height, and width grid dimensions for Qwen3VL dynamic resolution. | [xtuner/v1/model/compose/qwen3_vl/modeling_qwen3_vl.py:57-60]() |
| `image_flags` | `torch.Tensor` | Flags indicating presence and usage of specific image patches. | [xtuner/v1/model/compose/internvl/internvl_config.py:97]() |
| `deepstack_visual_embeds` | `list[torch.Tensor]` | Multi-layer intermediate visual features for DeepStack fusion. | [xtuner/v1/model/compose/qwen3_vl/modeling_qwen3_vl.py:81-83]() |
| `position_ids` | `torch.LongTensor` | Indices for RoPE; Qwen3VL utilizes MRoPE (Multimodal RoPE) with section splits. | [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:129-133]() |

Sources: [xtuner/v1/model/compose/qwen3_vl/modeling_qwen3_vl.py:57-83](), [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:129-133](), [xtuner/v1/model/compose/intern_s1/modeling_intern_s1.py:126-128]()

---

## InternS1 and InternVL Vision Architecture

### InternS1VisionModel and InternS1VisionAttention
The InternS1 vision tower uses `InternS1VisionModel` composed of `InternS1VisionLayer` blocks [xtuner/v1/model/compose/intern_s1/modeling_vision.py:153-167]().

**Key Features:**
- **Layer-Scale**: Uses learnable parameter vectors (`lambda_1`) to scale layer outputs for training stability [xtuner/v1/model/compose/intern_s1/modeling_vision.py:167]().
- **QK Norm**: Optional `RMSNorm` applied to query and key states prior to attention computation [xtuner/v1/model/compose/intern_s1/modeling_vision.py:86-88]().
- **Stochastic Depth**: Integrates `DropPath` for regularization [xtuner/v1/model/compose/intern_s1/modeling_vision.py:14-17]().

### Feature Merging via Pixel Shuffle
InternS1 and InternVL reduce visual token counts before passing features to the language model by applying a `pixel_shuffle` downsampling operation [xtuner/v1/model/compose/intern_s1/modeling_intern_s1.py:38-47](). This reshapes spatial grids into channels and scales down spatial resolution by `downsample_ratio` [xtuner/v1/model/compose/intern_s1/modeling_intern_s1.py:57](), [xtuner/v1/model/compose/intern_s1/modeling_intern_s1.py:116]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        RawImage["RawImagePixels"] --> PixelsTensor["pixel_values tensor"]
    end
    
    subgraph "CodeEntitySpace"
        ViT["InternS1VisionModel"] --> VitEmbeds["vit_embeds"]
        VitEmbeds --> Shuffle["pixel_shuffle<br/>(scale_factor=0.5)"]
        Shuffle --> Proj["InternS1MultiModalProjector"]
        Proj --> MergedEmbeds["Language Model Embeddings"]
    end
    
    PixelsTensor --> ViT
```

**Figure: InternS1 Feature Merging Data Flow**

Sources: [xtuner/v1/model/compose/intern_s1/modeling_intern_s1.py:38-47](), [xtuner/v1/model/compose/intern_s1/modeling_intern_s1.py:103-119](), [xtuner/v1/model/compose/internvl/modeling_projector.py:10-22]()

---

## Qwen3VL and Qwen3.5-VL Vision Architecture & DeepStack Visual Indexes

### Qwen3VLVisionModel
Qwen3VL introduces native video support and hierarchical deep feature extraction [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:38-40]().

**Architectural Components:**
1. **Qwen3VLVisionPatchEmbed**: Uses `nn.Conv3d` with `temporal_patch_size` and `patch_size` to process image and video tensors [xtuner/v1/model/compose/qwen3_vl/modeling_vision.py:60-78]().
2. **Qwen3VLVisionRotaryEmbedding**: Computes 2D/3D rotary positional embeddings [xtuner/v1/model/compose/qwen3_vl/modeling_vision.py:80-97]().
3. **DeepStack Visual Indexes**: Configured via `deepstack_visual_indexes` (e.g., `[8, 16, 24]`), which extract intermediate hidden states from specific ViT layers to provide multi-scale visual guidance to the projector and language model [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:40]().

### Qwen3VL Projector
The `Qwen3VLProjector` processes both main visual embeddings and `deepstack_visual_embeds` through dedicated patch mergers [xtuner/v1/model/compose/qwen3_vl/modeling_qwen3_vl.py:57-77]().

Sources: [xtuner/v1/model/compose/qwen3_vl/modeling_vision.py:47-97](), [xtuner/v1/model/compose/qwen3_vl/modeling_qwen3_vl.py:57-77](), [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:30-46]()

---

## BaseComposeModel Integration

Multimodal models inherit from `BaseComposeModel`, which coordinates building, weight loading, and checkpoint saving across sub-modules [xtuner/v1/model/compose/base.py:72-83]().

### Fully Sharded Data Parallel (FSDP) and Prefetching
`BaseComposeModel.fully_shard` applies FSDP to `vision_tower`, `multi_modal_projector`, and `language_model` using a unified device mesh [xtuner/v1/model/compose/base.py:107-130](). To hide communication overhead during backward and forward passes, forward prefetching hooks are registered between the vision tower layers, projector, and language model [xtuner/v1/model/compose/base.py:131-140]().

```python
# Example prefetching hook setup in BaseComposeModel
self.language_model.embed_tokens.set_modules_to_forward_prefetch([self.vision_tower.blocks[0]])
self.vision_tower.blocks[-1].set_modules_to_forward_prefetch([self.multi_modal_projector])
self.multi_modal_projector.set_modules_to_forward_prefetch([self.language_model])
```

Sources: [xtuner/v1/model/compose/base.py:107-143](), [xtuner/v1/model/compose/intern_s1/modeling_intern_s1.py:63-101]()

### Freezing Strategy
Fine-tuning configurations can selectively freeze sub-modules using boolean flags [xtuner/v1/model/compose/base.py:51-53]():

| Parameter | Role | Code Reference |
|-----------|------|----------------|
| `freeze_vision` | Freezes vision encoder weights (`requires_grad_(False)`). | [xtuner/v1/model/compose/base.py:84-89]() |
| `freeze_projector` | Freezes multimodal projector weights. | [xtuner/v1/model/compose/base.py:90-94]() |
| `freeze_language` | Freezes language model backbone weights. | [xtuner/v1/model/compose/base.py:95-99]() |
| `only_llm_forward` | Skips vision/projector forward passes entirely (pure text mode). | [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:100-101]() |

Sources: [xtuner/v1/model/compose/base.py:84-100](), [xtuner/v1/model/compose/qwen3_vl/modeling_qwen3_vl.py:35-41]()

---

## Configuration Hierarchy

The configuration system uses Pydantic to validate architecture parameters across all multimodal families [xtuner/v1/model/compose/base.py:42-53]().

```mermaid
classDiagram
    class BaseComposeConfig {
        +XTunerBaseModelConfig vision_config
        +XTunerBaseModelConfig projector_config
        +XTunerBaseModelConfig text_config
        +bool freeze_vision
        +bool freeze_projector
    }
    
    class InternS1BaseConfig {
        +int vision_feature_layer
        +float downsample_ratio
        +int image_token_id
    }
    
    class Qwen3VLBaseConfig {
        +int image_token_id
        +int video_token_id
        +bool only_llm_forward
    }

    class InternVLBaseConfig {
        +int vision_feature_layer
        +bool dynamic_image_size
        +int image_token_id
    }
    
    BaseComposeConfig <|-- InternS1BaseConfig
    BaseComposeConfig <|-- Qwen3VLBaseConfig
    BaseComposeConfig <|-- InternVLBaseConfig
    InternS1BaseConfig <|-- InternS1Config
    Qwen3VLBaseConfig <|-- Qwen3VLMoE30BA3Config
    InternVLBaseConfig <|-- InternVL3P5Dense8BConfig
```

Sources: [xtuner/v1/model/compose/base.py:42-53](), [xtuner/v1/model/compose/intern_s1/intern_s1_config.py:89-109](), [xtuner/v1/model/compose/qwen3_vl/qwen3_vl_config.py:84-102](), [xtuner/v1/model/compose/internvl/internvl_config.py:85-108]()

---

# Page: Multimodal Training and Inference

# Multimodal Training and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/config/qwen3_moe_30BA3.py](ci/config/qwen3_moe_30BA3.py)
- [ci/scripts/test_sft_dense_trainer.py](ci/scripts/test_sft_dense_trainer.py)
- [ci/scripts/test_sft_trainer_235B.py](ci/scripts/test_sft_trainer_235B.py)
- [ci/scripts/test_sft_trainer_intralayer.py](ci/scripts/test_sft_trainer_intralayer.py)
- [ci/scripts/test_vlm_sft_trainer.py](ci/scripts/test_vlm_sft_trainer.py)
- [tests/datasets/test_intern_vl_tokenize_fn.py](tests/datasets/test_intern_vl_tokenize_fn.py)
- [tests/resource/mllm_sft_multi_image_example_data2.jsonl](tests/resource/mllm_sft_multi_image_example_data2.jsonl)
- [xtuner/configs/llava/README.md](xtuner/configs/llava/README.md)
- [xtuner/configs/llava/README_zh-CN.md](xtuner/configs/llava/README_zh-CN.md)
- [xtuner/configs/llava/internlm2_chat_20b_clip_vit_large_p14_336/finetune/llava_internlm2_chat_20b_clip_vit_large_p14_336_e1_gpu8_finetune.py](xtuner/configs/llava/internlm2_chat_20b_clip_vit_large_p14_336/finetune/llava_internlm2_chat_20b_clip_vit_large_p14_336_e1_gpu8_finetune.py)
- [xtuner/configs/llava/internlm2_chat_7b_clip_vit_large_p14_336/finetune/llava_internlm2_chat_7b_clip_vit_large_p14_336_e1_gpu8_finetune.py](xtuner/configs/llava/internlm2_chat_7b_clip_vit_large_p14_336/finetune/llava_internlm2_chat_7b_clip_vit_large_p14_336_e1_gpu8_finetune.py)
- [xtuner/configs/llava/official/llava_v15_13b/llava_v15_13b_finetune.py](xtuner/configs/llava/official/llava_v15_13b/llava_v15_13b_finetune.py)
- [xtuner/configs/llava/official/llava_v15_13b/llava_v15_13b_pretrain.py](xtuner/configs/llava/official/llava_v15_13b/llava_v15_13b_pretrain.py)
- [xtuner/configs/llava/official/llava_v15_7b/llava_v15_7b_finetune.py](xtuner/configs/llava/official/llava_v15_7b/llava_v15_7b_finetune.py)
- [xtuner/configs/llava/official/llava_v15_7b/llava_v15_7b_pretrain.py](xtuner/configs/llava/official/llava_v15_7b/llava_v15_7b_pretrain.py)
- [xtuner/v1/data_proto/messages/__init__.py](xtuner/v1/data_proto/messages/__init__.py)
- [xtuner/v1/data_proto/templates/__init__.py](xtuner/v1/data_proto/templates/__init__.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py](xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_tokenize_fn.py](xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_tokenize_fn.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_utils.py](xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_utils.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_tokenize_fn.py](xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_tokenize_fn.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_utils.py](xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_utils.py)
- [xtuner/v1/datasets/sft_tokenize_fn/openai.py](xtuner/v1/datasets/sft_tokenize_fn/openai.py)
- [xtuner/v1/datasets/vlm_jsonl.py](xtuner/v1/datasets/vlm_jsonl.py)

</details>



This document covers the technical implementation of multimodal data preprocessing, specialized tokenization functions, VLM training configurations, and inference workflows in XTuner V1. It details the mechanics of image and video decoding, path collection, template token replacement, dataset iteration via `VLMJsonlDataset`, and hybrid training pipelines.

---

## 1. Multimodal Tokenization Architecture and Data Flow

XTuner V1 structures multimodal tokenization around a base abstract class `BaseMLLMTokenizeFunction` [xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py:30]() which specialized model processors inherit from, such as `InternS1VLTokenizeFunction` [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_tokenize_fn.py:71]() and Qwen3-VL processing classes. These functions accept raw message dicts or lists, parse media references, and generate structured data items (`InternS1DataItem`, `QwenVL3DataItem`, etc.) [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_tokenize_fn.py:71](), [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_tokenize_fn.py:25]().

The dataset loading layer uses `VLMJsonlDataset` which extends `JsonlDataset` to handle `media_root` directories and fallback exception handling for corrupted or missing records [xtuner/v1/datasets/vlm_jsonl.py:12-23]().

Title: Multimodal Tokenization and Dataset Flow Entity Mapping
```mermaid
flowchart TD
    subgraph "Dataset Layer"
        dataset["VLMJsonlDataset"] -->|reads line & media_root| raw["raw_data dict"]
    end

    subgraph "Tokenization Functions"
        raw --> base["BaseMLLMTokenizeFunction"]
        base --> intern["InternS1VLTokenizeFunction"]
        base --> qwen["Qwen3VLTokenizeFunction"]
    end

    subgraph "Data Proto Entities"
        intern --> item1["InternS1DataItem"]
        qwen --> item2["QwenVL3DataItem"]
    end

    dataset -. "uses" .-> dataset_class["xtuner.v1.datasets.vlm_jsonl.VLMJsonlDataset"]
    intern -. "defined in" .-> intern_class["xtuner.v1.datasets.mllm_tokenize_fn.intern_s1_vl_tokenize_fn.InternS1VLTokenizeFunction"]
    qwen -. "defined in" .-> qwen_class["xtuner.v1.datasets.mllm_tokenize_fn.qwen3_vl_tokenize_fn.Qwen3VLTokenizeFunction"]
```

Sources:
- [xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py:30-30]()
- [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_tokenize_fn.py:71-71]()
- [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_tokenize_fn.py:25-25]()
- [xtuner/v1/datasets/vlm_jsonl.py:12-23]()

---

## 2. Image and Video Preprocessing Mechanics

Media preprocessing handles extraction, geometric validation, and dimension calculation before features are passed into visual encoders.

### Path Collection and Geometry Validation
The function `collect_image_video_paths_and_extra` parses chat messages to extract image URLs, video URLs, explicit dimensions (`image_wh`), and extra video metadata like `origin_video_length`, `origin_fps`, and frame timestamps [xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py:32-104](). It enforces strict data contracts: missing sizes or mismatched dimensions throw a `RuntimeError` which is captured upstream by `BaseMLLMTokenizeFunction` to discard damaged samples safely without crashing dataloader worker processes [xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py:32-35]().

### Smart Resizing and Temporal Sampling
For Qwen3-VL models, `smart_get_thw` computes grid dimensions (`grid_t`, `grid_h`, `grid_w`) via `smart_resize` [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_tokenize_fn.py:48-60](). Videos undergo validation and boundary adjustments in `video_smart_resize` [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_tokenize_fn.py:63-93](), and frame extraction is governed by `sample_frames` and timestamp alignment helpers [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_tokenize_fn.py:96-135](). Similarly, InternS1 uses dynamic patching routines (`dynamic_preprocess`, `dynamic_num_patch`) to handle varying aspect ratios [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_tokenize_fn.py:30]().

Sources:
- [xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py:32-104]()
- [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_tokenize_fn.py:30-30]()
- [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_tokenize_fn.py:48-93]()
- [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_tokenize_fn.py:96-135]()

---

## 3. Multimodal Chat Templates and Token Replacement

Tokenization functions substitute media placeholders with expanded token sequences defined in `HybridChatTemplate` instances stored in `CHAT_TEMPLATE_MAP` [xtuner/v1/data_proto/templates/__init__.py:10-120]().

### Token Substitution Logic
- **Images**: `replace_image_token` replaces occurrences of `<IMG_CONTEXT>` (or `IMAGE_TOKEN_ALIAS`) with configured image start/end tokens enclosing a count-matched sequence of context tokens (`image_context_token * num_image_token`) [xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py:107-137]().
- **Videos**: `replace_video_token` handles frame-level token insertion, mapping video contexts to specialized temporal descriptors (e.g., `Frame-1: ...`) [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_tokenize_fn.py:37-68](), [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_tokenize_fn.py:138-173]().

Title: Multimodal Template Token Replacement Flow
```mermaid
flowchart TD
    subgraph "Template Mapping"
        map["CHAT_TEMPLATE_MAP"] --> templ["HybridChatTemplate"]
    end

    subgraph "Replacement Execution"
        templ --> rep_img["replace_image_token()"]
        templ --> rep_vid["replace_video_token()"]
        rep_img --> alias["IMAGE_TOKEN_ALIAS replacement"]
        rep_vid --> temporal["Frame-level sequence generation"]
    end

    subgraph "Code Entities"
        cls_map["xtuner.v1.data_proto.templates.CHAT_TEMPLATE_MAP"]
        cls_tmpl["xtuner.v1.data_proto.templates.HybridChatTemplate"]
    end

    map -.-> cls_map
    templ -.-> cls_tmpl
```

Sources:
- [xtuner/v1/data_proto/templates/__init__.py:10-120]()
- [xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py:107-137]()
- [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_tokenize_fn.py:37-68]()
- [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_tokenize_fn.py:138-173]()

---

## 4. Multimodal Training Pipelines and Hybrid Packing

Multimodal supervised fine-tuning (SFT) combines vision tower feature extraction with language model loss computations. 

### Training Harness and Configuration
The training loop utilizes the `Trainer` class configured with VLM-specific components, such as `InternS1MiniConfig` and `InternS1VLTokenizeFnConfig` [ci/scripts/test_vlm_sft_trainer.py:10-20](). Datasets are loaded from annotation metadata JSON files (`INTERNS1_DATA_META`) containing paths, media roots, and sample ratios [ci/scripts/test_vlm_sft_trainer.py:280-297]().

### Loss Calculation and Weights
During pretraining and fine-tuning, balancing weights like `llm_pack_weight` and `visual_pack_weight` control the contribution of text versus visual token sequences [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_tokenize_fn.py:86-87](). Cross-entropy loss reductions are logged alongside token metrics and gradient norms to ensure numerical stability across sequence parallel ranks [ci/scripts/test_vlm_sft_trainer.py:41-233]().

Sources:
- [ci/scripts/test_vlm_sft_trainer.py:10-233]()
- [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_tokenize_fn.py:71-93]()

---

## 5. Chat Inference and Input Preparation Pipeline

Interactive multimodal chat inference requires coordinating media loading, projector forwarding, and embedding concatenation.

### Inference Data Flow
1. **Media Identification**: User inputs are scanned for image or video references using path collection utilities [xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py:32-104]().
2. **Decoding**: Images are loaded via PIL loaders (`pil_loader`) and converted to RGB tensors [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_utils.py:24-29](), [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_utils.py:24-27]().
3. **Feature Projection**: Visual features extracted by the vision backbone are mapped through multimodal projectors into the LLM embedding space.
4. **Embedding Merger**: The inference runtime aligns visual token indices with text embeddings to form the unified input batch for autoregressive generation.

Sources:
- [xtuner/v1/datasets/mllm_tokenize_fn/base_mllm_tokenize_fn.py:32-104]()
- [xtuner/v1/datasets/mllm_tokenize_fn/qwen3_vl_utils.py:24-29]()
- [xtuner/v1/datasets/mllm_tokenize_fn/intern_s1_vl_utils.py:24-27]()

---

# Page: Command-Line Interface and Tools

# Command-Line Interface and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xtuner/configs/deepspeed/deepspeed_zero2.json](xtuner/configs/deepspeed/deepspeed_zero2.json)
- [xtuner/configs/deepspeed/deepspeed_zero2_offload.json](xtuner/configs/deepspeed/deepspeed_zero2_offload.json)
- [xtuner/configs/deepspeed/deepspeed_zero3.json](xtuner/configs/deepspeed/deepspeed_zero3.json)
- [xtuner/configs/deepspeed/deepspeed_zero3_offload.json](xtuner/configs/deepspeed/deepspeed_zero3_offload.json)
- [xtuner/entry_point.py](xtuner/entry_point.py)
- [xtuner/tools/check_custom_dataset.py](xtuner/tools/check_custom_dataset.py)
- [xtuner/tools/copy_cfg.py](xtuner/tools/copy_cfg.py)
- [xtuner/tools/list_cfg.py](xtuner/tools/list_cfg.py)
- [xtuner/tools/log_dataset.py](xtuner/tools/log_dataset.py)
- [xtuner/tools/test.py](xtuner/tools/test.py)
- [xtuner/tools/train.py](xtuner/tools/train.py)

</details>



XTuner provides a unified command-line interface via `xtuner.entry_point` for model training, testing, dataset verification, interactive chatting, and checkpoint conversions [xtuner/entry_point.py:1-25](). It acts as the primary dispatcher for both legacy MMEngine-based runners and modern training workflows.

For detailed documentation on specific sub-topics, see:
- [Training and Evaluation Commands](#6.1)
- [Interactive Chat Interface](#6.2)
- [Model Conversion and Management](#6.3)

---

## CLI Architecture and Dispatcher

The command-line tool parses user inputs of the format `xtuner MODE MODE_ARGS ARGS`, routing execution through `xtuner/entry_point.py` to dedicated tool modules [xtuner/entry_point.py:27-35](). 

```mermaid
graph TD
    CLI["CLI Command Space<br/>xtuner MODE ARGS"] --> Dispatcher["Dispatcher Router<br/>xtuner/entry_point.py"]
    
    Dispatcher -->|"list-cfg"| ListCfg["list_cfg()<br/>xtuner/tools/list_cfg.py"]
    Dispatcher -->|"copy-cfg"| CopyCfg["copy_cfg()<br/>xtuner/tools/copy_cfg.py"]
    Dispatcher -->|"train"| Train["train()<br/>xtuner/tools/train.py"]
    Dispatcher -->|"test"| Test["test()<br/>xtuner/tools/test.py"]
    Dispatcher -->|"log-dataset"| LogDataset["log_dataset()<br/>xtuner/tools/log_dataset.py"]
    Dispatcher -->|"check-custom-dataset"| CheckDataset["check_custom_dataset()<br/>xtuner/tools/check_custom_dataset.py"]
    Dispatcher -->|"convert pth_to_hf"| PthToHf["pth_to_hf()<br/>xtuner/tools/model_converters/pth_to_hf.py"]
    Dispatcher -->|"convert merge"| Merge["merge()<br/>xtuner/tools/model_converters/merge.py"]
    Dispatcher -->|"convert split"| Split["split()<br/>xtuner/tools/model_converters/split.py"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Association between CLI command strings (Natural Language Space) and execution targets (Code Entity Space).*

**Sources:** [xtuner/entry_point.py:13-25](), [xtuner/entry_point.py:138-213]()

---

## Training and Evaluation Commands

The `train` and `test` commands parse configurations using MMEngine's `Config.fromfile()`, set up model resources, validate hardware constraints via `check_cfg()`, and launch runners [xtuner/tools/train.py:141-162](), [xtuner/tools/test.py:74-100]().

```mermaid
graph TD
    UserTrain["User Command<br/>xtuner train CONFIG"] --> ParseArgs["parse_args()<br/>xtuner/tools/train.py:32-70"]
    ParseArgs --> LoadConfig["Config.fromfile()<br/>xtuner/tools/train.py:152"]
    LoadConfig --> CheckCfg["check_cfg()<br/>xtuner/tools/train.py:88-139"]
    CheckCfg --> InitRunner["Runner Building & Execution<br/>xtuner/tools/train.py:141-188"]
    
    UserTest["User Command<br/>xtuner test CONFIG"] --> ParseTestArgs["parse_args()<br/>xtuner/tools/test.py:16-45"]
    ParseTestArgs --> LoadTestConfig["Config.fromfile()<br/>xtuner/tools/test.py:74"]
    LoadTestConfig --> RunTest["RUNNERS.build() & runner.test()<br/>xtuner/tools/test.py:94-107"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution pipeline mapping from user training/testing commands to internal validation and runner instantiation.*

For details on configuration overrides, torchrun launching, and dataset logging, see [Training and Evaluation Commands](#6.1).

**Sources:** [xtuner/tools/train.py:32-188](), [xtuner/tools/test.py:16-111]()

---

## Dataset Management and Configuration Utilities

XTuner offers dedicated helper tools to inspect configs and datasets prior to distributed execution:
- **`list-cfg`**: Lists available config files with optional fuzzy matching patterns via `xtuner/tools/list_cfg.py` [xtuner/tools/list_cfg.py:8-26]().
- **`copy-cfg`**: Copies a predefined config into a local user workspace directory via `xtuner/tools/copy_cfg.py` [xtuner/tools/copy_cfg.py:12-30]().
- **`log-dataset`**: Instantiates a dataset and tokenizer to inspect decoded text, input IDs, and labels via `xtuner/tools/log_dataset.py` [xtuner/tools/log_dataset.py:23-52]().
- **`check-custom-dataset`**: Validates custom JSON structures, standard conversation formats, and packing behaviors via `xtuner/tools/check_custom_dataset.py` [xtuner/tools/check_custom_dataset.py:23-162]().

**Sources:** [xtuner/tools/list_cfg.py:1-30](), [xtuner/tools/copy_cfg.py:1-34](), [xtuner/tools/log_dataset.py:1-55](), [xtuner/tools/check_custom_dataset.py:1-166]()

---

## Interactive Chat Interface

The `xtuner chat` command provides real-time model inference support. It handles adapter loading, multimodal image-text inputs, streaming outputs via `TextStreamer`, and agentic execution plugins.

For details, see [Interactive Chat Interface](#6.2).

---

## Model Conversion and Management

Utilities under `xtuner/tools/model_converters/` manage checkpoints across formats:
- **`pth_to_hf`**: Translates MMEngine `.pth` state dicts to HuggingFace compatible structures [xtuner/entry_point.py:186-189]().
- **`merge`**: Collapses PEFT adapters into base model weights [xtuner/entry_point.py:192-195]().
- **`split`**: Shards oversized model files [xtuner/entry_point.py:198-201]().

For details, see [Model Conversion and Management](#6.3).

---

# Page: Training and Evaluation Commands

# Training and Evaluation Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xtuner/configs/deepspeed/deepspeed_zero2.json](xtuner/configs/deepspeed/deepspeed_zero2.json)
- [xtuner/configs/deepspeed/deepspeed_zero2_offload.json](xtuner/configs/deepspeed/deepspeed_zero2_offload.json)
- [xtuner/configs/deepspeed/deepspeed_zero3.json](xtuner/configs/deepspeed/deepspeed_zero3.json)
- [xtuner/configs/deepspeed/deepspeed_zero3_offload.json](xtuner/configs/deepspeed/deepspeed_zero3_offload.json)
- [xtuner/configs/internlm/internlm2_20b/internlm2_20b_full_finetune_custom_dataset_e1.py](xtuner/configs/internlm/internlm2_20b/internlm2_20b_full_finetune_custom_dataset_e1.py)
- [xtuner/configs/internlm/internlm2_7b/internlm2_7b_full_finetune_custom_dataset_e1.py](xtuner/configs/internlm/internlm2_7b/internlm2_7b_full_finetune_custom_dataset_e1.py)
- [xtuner/configs/internlm/internlm2_7b/internlm2_7b_w_tokenized_dataset.py](xtuner/configs/internlm/internlm2_7b/internlm2_7b_w_tokenized_dataset.py)
- [xtuner/configs/internlm/internlm2_7b/internlm2_7b_w_untokenized_dataset.py](xtuner/configs/internlm/internlm2_7b/internlm2_7b_w_untokenized_dataset.py)
- [xtuner/configs/internlm/internlm2_chat_20b/internlm2_chat_20b_full_finetune_custom_dataset_e1.py](xtuner/configs/internlm/internlm2_chat_20b/internlm2_chat_20b_full_finetune_custom_dataset_e1.py)
- [xtuner/configs/internlm/internlm2_chat_7b/internlm2_chat_7b_full_finetune_custom_dataset_e1.py](xtuner/configs/internlm/internlm2_chat_7b/internlm2_chat_7b_full_finetune_custom_dataset_e1.py)
- [xtuner/configs/internlm/internlm_7b/internlm_7b_full_intern_repo_dataset_template.py](xtuner/configs/internlm/internlm_7b/internlm_7b_full_intern_repo_dataset_template.py)
- [xtuner/configs/mistral/mistral_7b_full_finetune_custom_dataset_e1.py](xtuner/configs/mistral/mistral_7b_full_finetune_custom_dataset_e1.py)
- [xtuner/configs/mistral/mistral_7b_w_tokenized_dataset.py](xtuner/configs/mistral/mistral_7b_w_tokenized_dataset.py)
- [xtuner/configs/mistral/mistral_7b_w_untokenized_dataset.py](xtuner/configs/mistral/mistral_7b_w_untokenized_dataset.py)
- [xtuner/dataset/samplers/__init__.py](xtuner/dataset/samplers/__init__.py)
- [xtuner/dataset/samplers/intern_repo.py](xtuner/dataset/samplers/intern_repo.py)
- [xtuner/entry_point.py](xtuner/entry_point.py)
- [xtuner/tools/check_custom_dataset.py](xtuner/tools/check_custom_dataset.py)
- [xtuner/tools/copy_cfg.py](xtuner/tools/copy_cfg.py)
- [xtuner/tools/list_cfg.py](xtuner/tools/list_cfg.py)
- [xtuner/tools/log_dataset.py](xtuner/tools/log_dataset.py)
- [xtuner/tools/test.py](xtuner/tools/test.py)
- [xtuner/tools/train.py](xtuner/tools/train.py)
- [xtuner/v1/train/cli/sft.py](xtuner/v1/train/cli/sft.py)

</details>



## Purpose and Scope

This page documents the command-line interface (CLI) for training and evaluating models in XTuner. It covers the core commands for initiating training (`xtuner train`), running evaluation (`xtuner test`), and managing configurations and datasets (`xtuner list-cfg`, `xtuner copy-cfg`, `xtuner log-dataset`, `xtuner check-custom-dataset`). It also contrasts the legacy MMEngine-based training pipeline with the modern XTuner V1 CLI (`sft.py`, `rl.py`), detailing argument parsing, torchrun integration, and deepspeed setup.

For information on underlying training infrastructures, see [Training Infrastructure](#2.1). For configuration system internals, see [Configuration System and Setup](#3.3).

---

## Command Entry Point Architecture

XTuner utilizes a centralized command-line dispatcher located in `xtuner/entry_point.py` that maps top-level execution modes to underlying implementation tools.

### CLI Dispatcher Flow & Code Entity Mapping

The diagram below bridges natural language user inputs to exact functions and files in the codebase responsible for routing commands.

```mermaid
flowchart TD
    UserInput[""User CLI: xtuner train config.py""] --> Dispatcher[""xtuner/entry_point.py: MODES""]
    Dispatcher --> ModeCheck{"Mode Selector"}
    
    ModeCheck -->|"train"| TrainEntry[""xtuner/entry_point.py: train()""]
    ModeCheck -->|"test"| TestEntry[""xtuner/entry_point.py: test()""]
    ModeCheck -->|"list-cfg"| ListEntry[""xtuner/entry_point.py: list_cfg()""]
    ModeCheck -->|"log-dataset"| LogEntry[""xtuner/entry_point.py: log_dataset()""]
    
    TrainEntry --> TrainScript[""xtuner/tools/train.py: main()""]
    TestEntry --> TestScript[""xtuner/tools/test.py: main()""]
    ListScript[""xtuner/tools/list_cfg.py: main()""] <-.-> ListEntry
    LogScript[""xtuner/tools/log_dataset.py: main()""] <-.-> LogEntry
```
Sources: [xtuner/entry_point.py:13-25](), [xtuner/entry_point.py:162-172]()

---

## Training Command (`xtuner train`) & Argument Parsing

The `xtuner train` command acts as the standard entry point for MMEngine-based configurations.

### Argument Parsing and Validation

The parsing logic is implemented in `xtuner/tools/train.py:parse_args()` [xtuner/tools/train.py:32-70](), which accepts configuration files, work directories, DeepSpeed configs, and `--cfg-options` overrides. 

Before execution, `check_cfg()` validates structural constraints such as varlen attention batch sizes and sequence parallel requirements [xtuner/tools/train.py:88-140]():

```mermaid
flowchart TD
    Parse[""xtuner/tools/train.py: parse_args()""] --> Load[""Config.fromfile()""]
    Load --> Merge[""cfg.merge_from_dict(args.cfg_options)""]
    Merge --> RegFn[""xtuner/tools/train.py: register_function()""]
    RegFn --> Check[""xtuner/tools/train.py: check_cfg()""]
    
    Check --> VarlenVal{"use_varlen_attn == True?"}
    VarlenVal -->|Yes| BatchAssert["Assert batch_size == 1<br/>train.py:89-93"]
    VarlenVal -->|No| SPCheck
    
    Check --> SPCheck{"sequence_parallel_size > 1?"}
    SPCheck -->|Yes| FlashCheck["Assert SUPPORT_FLASH2 & DeepSpeed<br/>train.py:106-138"]
    SPCheck -->|No| InitRun
    
    BatchAssert --> InitRun[""Initialize Runner or Trainer""]
    FlashCheck --> InitRun
```
Sources: [xtuner/tools/train.py:32-140](), [xtuner/tools/train.py:160-162]()

---

## V1 CLI (`sft.py`, `rl.py`) vs Legacy MMEngine Training

XTuner supports two distinct execution paradigms: the legacy MMEngine runner (`xtuner train`) and the modern XTuner V1 modular framework (`xtuner/v1/train/cli/sft.py`).

### Execution Paradigm Comparison

| Feature | Legacy MMEngine Training (`xtuner train`) | XTuner V1 SFT (`xtuner/v1/train/cli/sft.py`) |
| :--- | :--- | :--- |
| **Configuration** | Python config files with nested dictionaries | Pydantic-backed `TrainingArguments` or custom `Config` [xtuner/v1/train/cli/sft.py:20-37]() |
| **Engine Core** | MMEngine `Runner`, `TrainLoop`, `EpochBasedTrainLoop` | `xtuner.v1.train.trainer.Trainer` and `TrainEngine` |
| **Launching** | `xtuner train $CONFIG` or `torchrun` | Cyclopts CLI app (`sft.py`) or script-based launchers |
| **Distributed Backend** | PyTorch DDP / DeepSpeed plugin | Native PyTorch FSDP / DeepSpeed / DTensor |

### V1 SFT Command Flow

The modern V1 SFT command (`xtuner/v1/train/cli/sft.py`) parses arguments using Cyclopts [xtuner/v1/train/cli/sft.py:14-26](), constructs the trainer configuration, and delegates directly to `Trainer.fit()` [xtuner/v1/train/cli/sft.py:38-39]().

```mermaid
flowchart TD
    V1Start[""xtuner/v1/train/cli/sft.py: main()""] --> ArgCheck{"Arguments provided?"}
    ArgCheck -->|Yes| ArgParse[""TrainingArguments.to_trainer_config()""]
    ArgCheck -->|No| FileParse[""Config.fromfile(config)['trainer']""]
    
    ArgParse --> BuildTrainer[""Trainer.from_config(trainer_cfg)""]
    FileParse --> BuildTrainer
    
    BuildTrainer --> Fit[""trainer.fit()""]
    Fit --> Cleanup[""dist.destroy_process_group()""]
```
Sources: [xtuner/v1/train/cli/sft.py:19-43]()

---

## Distributed Launch and DeepSpeed Integration

When running multi-GPU workflows, `xtuner train` or `xtuner dist_train` handles distributed environment setup via `torchrun`.

### DeepSpeed Configuration

When passing `--deepspeed <json>`, XTuner loads JSON stage profiles (e.g., `deepspeed_zero3.json`) [xtuner/configs/deepspeed/deepspeed_zero3.json:1-19]() and merges them into the MMEngine `optim_wrapper`.

```mermaid
flowchart LR
    DSJson[""xtuner/configs/deepspeed/deepspeed_zero3.json""] --> LoadJSON[""Load DeepSpeed Config JSON""]
    LoadJSON --> Strategy[""DeepSpeedStrategy Setup""]
    Strategy --> Wrap[""Model & Optimizer ZeRO Wrapping""]
```
Sources: [xtuner/configs/deepspeed/deepspeed_zero3.json:1-19](), [xtuner/configs/deepspeed/deepspeed_zero2.json:1-18]()

---

## Evaluation Command (`xtuner test`)

The `xtuner test` command runs evaluation tasks utilizing MMEngine's testing infrastructure [xtuner/tools/test.py:107]().

### Evaluation Flow

```mermaid
flowchart TD
    TestMain[""xtuner/tools/test.py: main()""] --> Parse[""xtuner/tools/test.py: parse_args()""]
    Parse --> CfgLoad[""Config.fromfile(args.config)""]
    CfgLoad --> BuildRunner[""Runner.from_cfg(cfg)""]
    BuildRunner --> LoadCkpt[""xtuner/model/utils.guess_load_checkpoint()""]
    LoadCkpt --> RunTest[""runner.test()""]
```
Sources: [xtuner/tools/test.py:16-111]()

---

## Configuration and Dataset Management Tools

XTuner provides dedicated CLI utility tools for dataset inspection and configuration management.

### Utility Commands Summary

| Command | Tool Module | Core Function |
| :--- | :--- | :--- |
| `xtuner list-cfg` | `xtuner/tools/list_cfg.py` | Lists built-in configuration names with optional fuzzy pattern matching [xtuner/tools/list_cfg.py:7-26](). |
| `xtuner copy-cfg` | `xtuner/tools/copy_cfg.py` | Copies predefined configs to a target user directory. |
| `xtuner log-dataset` | `xtuner/tools/log_dataset.py` | Decodes and dumps tokens, input ids, and masked labels for verification [xtuner/tools/log_dataset.py:9-52](). |
| `xtuner check-custom-dataset`| `xtuner/tools/check_custom_dataset.py` | Validates custom JSONL dataset structures against chat templates. |

Sources: [xtuner/tools/list_cfg.py:7-30](), [xtuner/tools/log_dataset.py:9-55]()

---

# Page: Interactive Chat Interface

# Interactive Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xtuner/configs/internlm/internlm_20b/internlm_20b_qlora_msagent_react_e3_gpu8.py](xtuner/configs/internlm/internlm_20b/internlm_20b_qlora_msagent_react_e3_gpu8.py)
- [xtuner/configs/internlm/internlm_7b/internlm_7b_qlora_msagent_react_e3_gpu8.py](xtuner/configs/internlm/internlm_7b/internlm_7b_qlora_msagent_react_e3_gpu8.py)
- [xtuner/configs/llama/llama2_7b/llama2_7b_qlora_msagent_react_e3_gpu8.py](xtuner/configs/llama/llama2_7b/llama2_7b_qlora_msagent_react_e3_gpu8.py)
- [xtuner/dataset/__init__.py](xtuner/dataset/__init__.py)
- [xtuner/dataset/huggingface.py](xtuner/dataset/huggingface.py)
- [xtuner/dataset/intern_repo.py](xtuner/dataset/intern_repo.py)
- [xtuner/dataset/json_dataset.py](xtuner/dataset/json_dataset.py)
- [xtuner/dataset/llava.py](xtuner/dataset/llava.py)
- [xtuner/dataset/map_fns/dataset_map_fns/msagent_map_fn.py](xtuner/dataset/map_fns/dataset_map_fns/msagent_map_fn.py)
- [xtuner/dataset/map_fns/template_map_fn.py](xtuner/dataset/map_fns/template_map_fn.py)
- [xtuner/dataset/modelscope.py](xtuner/dataset/modelscope.py)
- [xtuner/dataset/utils.py](xtuner/dataset/utils.py)
- [xtuner/engine/_strategy/deepspeed.py](xtuner/engine/_strategy/deepspeed.py)
- [xtuner/engine/hooks/evaluate_chat_hook.py](xtuner/engine/hooks/evaluate_chat_hook.py)
- [xtuner/registry.py](xtuner/registry.py)
- [xtuner/tools/chat.py](xtuner/tools/chat.py)
- [xtuner/tools/mmbench.py](xtuner/tools/mmbench.py)
- [xtuner/tools/model_converters/merge.py](xtuner/tools/model_converters/merge.py)
- [xtuner/tools/model_converters/split.py](xtuner/tools/model_converters/split.py)
- [xtuner/tools/process_untokenized_datasets.py](xtuner/tools/process_untokenized_datasets.py)
- [xtuner/tools/process_untokenized_llava_data.py](xtuner/tools/process_untokenized_llava_data.py)
- [xtuner/tools/utils.py](xtuner/tools/utils.py)

</details>



The Interactive Chat Interface provides command-line tools for real-time conversation with trained language models, including both text-only and multimodal (vision-language) models. This system enables users to interact with models through a conversational interface, supporting features like streaming output, conversation history, plugin integration, and various model configurations.

For information about training evaluation during model development, see [Training and Evaluation Commands](#6.1). For model format conversion and management utilities, see [Model Conversion and Management](#6.3).

## Architecture Overview

The chat interface is built around a modular architecture that supports multiple model types, adapters, and interaction modes:

**Chat System Component Association**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLIUser["User CLI Input"]
        TextSpace["Text Conversation"]
        VLMSpace["Multimodal Vision Interaction"]
        AgentSpace["Agent Plugin Execution"]
    end

    subgraph "CodeEntitySpace"
        MainEntry["xtuner/tools/chat.py:main()"]
        ArgsParser["xtuner/tools/chat.py:parse_args()"]
        InputHandler["xtuner/tools/chat.py:get_input()"]
        ModelLoader["xtuner/tools/chat.py:AutoModelForCausalLM"]
        EvalHook["xtuner/engine/hooks/evaluate_chat_hook.py:EvaluateChatHook"]
        Streamer["transformers.Generation.streamers.TextStreamer"]
    end

    CLIUser --> MainEntry
    MainEntry --> ArgsParser
    MainEntry --> InputHandler
    InputHandler --> ModelLoader
    ModelLoader --> Streamer
    MainEntry --> EvalHook

    TextSpace --> MainEntry
    VLMSpace --> MainEntry
    AgentSpace --> MainEntry
```
Sources: [xtuner/tools/chat.py:1-539](), [xtuner/engine/hooks/evaluate_chat_hook.py:23-283]()

## Core Components

### Main Chat Application

The primary entry point is the `main()` function in `xtuner/tools/chat.py`, which orchestrates the entire chat session:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `parse_args()` | Command-line argument parsing | Model paths, adapters, generation parameters [xtuner/tools/chat.py:49-144]() |
| Model loading logic | Initialize language models | Quantization, device mapping, `trust_remote_code` [xtuner/tools/chat.py:170-333]() |
| `get_input()` | User interaction | History management (`RESET`), session termination (`EXIT`) [xtuner/tools/chat.py:147-164]() |
| Conversation loop | Handle user interactions | History management, streaming, plugin integration [xtuner/tools/chat.py:377-539]() |

Sources: [xtuner/tools/chat.py:49-144](), [xtuner/tools/chat.py:166-539]()

### Model Loading Pipeline

The loading pipeline handles base models, PEFT adapters, and multimodal components like visual encoders and projectors.

**Model Loading Logic and Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ModelRequest["Load Pretrained Model & Adapter"]
        QuantRequest["BitsAndBytes Quantization"]
    end

    subgraph "CodeEntitySpace"
        Args["xtuner/tools/chat.py:parse_args()"]
        BitsConfig["transformers.BitsAndBytesConfig"]
        AutoModel["transformers.AutoModelForCausalLM.from_pretrained()"]
        PeftLoad["peft.PeftModel.from_pretrained()"]
        VisEnc["transformers.CLIPVisionModel.from_pretrained()"]
        ImgProc["transformers.CLIPImageProcessor.from_pretrained()"]
    end

    ModelRequest --> Args
    QuantRequest --> BitsConfig
    Args --> BitsConfig
    BitsConfig --> AutoModel
    AutoModel --> PeftLoad
    Args --> VisEnc
    Args --> ImgProc
```
Sources: [xtuner/tools/chat.py:171-192](), [xtuner/tools/chat.py:264-278](), [xtuner/tools/chat.py:279-333](), [xtuner/tools/chat.py:193-242]()

## Chat Modes and Capabilities

### Text-only Chat Mode

The standard text chat mode processes user input through prompt templates and generates responses. It supports `PROMPT_TEMPLATE` for formatting the conversation rounds [xtuner/tools/chat.py:68-72]().

Sources: [xtuner/tools/chat.py:379-440](), [xtuner/tools/chat.py:482-495]()

### Multimodal Chat Mode

For vision-language models, the system processes both text and images. Images are padded to square using `expand2square` [xtuner/dataset/utils.py:115-117]() and processed through a visual encoder before being projected into the LLM's embedding space.

**Multimodal Data Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserImage["Raw Image File"]
        UserText["Prompt with Image Token"]
    end

    subgraph "CodeEntitySpace"
        ImageInput["xtuner/dataset/utils.load_image()"]
        ImageExpand["xtuner/dataset/utils.expand2square()"]
        ImagePreprocess["CLIPImageProcessor.preprocess()"]
        VisualEncoding["CLIPVisionModel"]
        MultimodalPrep["xtuner.model.utils.prepare_inputs_labels_for_multimodal()"]
        Generation["model.generate()"]
    end

    UserImage --> ImageInput
    ImageInput --> ImageExpand
    ImageExpand --> ImagePreprocess
    ImagePreprocess --> VisualEncoding
    UserText --> MultimodalPrep
    VisualEncoding --> MultimodalPrep
    MultimodalPrep --> Generation
```
Sources: [xtuner/tools/chat.py:337-350](), [xtuner/tools/chat.py:390-391](), [xtuner/tools/chat.py:496-526](), [xtuner/dataset/utils.py:17-18](), [xtuner/model/utils.py:23-24]()

### Plugin and Agent Integration

The system supports plugin-based extensions and agent frameworks like Lagent:

| Mode | Implementation | Key Features |
|------|----------------|--------------|
| Plugin Mode | `Calculate`, `Solve`, `Search` | Math solving and Google Search integration [xtuner/tools/chat.py:442-481]() |
| Lagent Mode | `lagent.agents.ReAct` | Action execution and reasoning protocols [xtuner/tools/chat.py:193-242]() |

Sources: [xtuner/tools/chat.py:193-242](), [xtuner/tools/chat.py:442-481]()

## Input and Output Processing

### User Input Handling

The `get_input()` function manages user interaction with special command support. It uses a sentinel value (empty string from double enter) to end multi-line input [xtuner/tools/chat.py:149-160]().

*   `EXIT`: Terminate chat session [xtuner/tools/chat.py:154]().
*   `RESET`: Clear conversation history [xtuner/tools/chat.py:155]().
*   `Double enter`: Submit input [xtuner/tools/chat.py:154]().

Sources: [xtuner/tools/chat.py:147-164]()

### Generation Configuration

The system configures generation parameters through `GenerationConfig`:

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `max_new_tokens` | Response length limit | 2048 [xtuner/tools/chat.py:107-109]() |
| `temperature` | Sampling randomness | 0.1 [xtuner/tools/chat.py:111-115]() |
| `top_p` | Nucleus sampling threshold | 0.75 [xtuner/tools/chat.py:125-130]() |
| `top_k` | Top-k sampling limit | 40 [xtuner/tools/chat.py:117-122]() |
| `repetition_penalty` | Repetition reduction | 1.0 [xtuner/tools/chat.py:132-136]() |

Sources: [xtuner/tools/chat.py:364-375]()

## Evaluation Integration

### EvaluateChatHook for Training

The `EvaluateChatHook` provides chat-based evaluation during model training, supporting both language and multimodal evaluation. It uses `StopWordStoppingCriteria` to terminate generation when specific tokens are produced [xtuner/engine/hooks/evaluate_chat_hook.py:18-20]().

**Evaluation Hook Workflow**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        EvalPrompt["Evaluation Prompt Execution"]
        EvalLogger["Log Sample Output"]
    end

    subgraph "CodeEntitySpace"
        Hook["xtuner/engine/hooks/evaluate_chat_hook.py:EvaluateChatHook"]
        LangEval["EvaluateChatHook._eval_language()"]
        ImageEval["EvaluateChatHook._eval_images()"]
        StopCriteria["xtuner/utils/StopWordStoppingCriteria"]
        FileOutput["EvaluateChatHook._save_eval_output()"]
    end

    EvalPrompt --> Hook
    Hook --> LangEval
    Hook --> ImageEval
    LangEval --> StopCriteria
    ImageEval --> StopCriteria
    LangEval --> EvalLogger
    ImageEval --> FileOutput
```
Sources: [xtuner/engine/hooks/evaluate_chat_hook.py:23-283]()

## Utility Functions and Helpers

### Supporting Utilities

The chat system relies on several utility functions for model management and stopping criteria:

| Function | File | Purpose |
|----------|------|---------|
| `get_stop_criteria()` | `xtuner/tools/utils.py` | Configure `StoppingCriteriaList` based on tokens [xtuner/tools/utils.py:147-154]() |
| `get_base_model()` | `xtuner/tools/utils.py` | Extract base LLM from wrappers or `PeftModel` [xtuner/tools/utils.py:14-19]() |
| `prepare_inputs_labels_for_multimodal()` | `xtuner/model/utils.py` | Prepares multimodal inputs for the LLM [xtuner/model/utils.py:23-24]() |
| `remove_prefix()` | `xtuner/tools/chat.py` | Cleans state dict keys for weight loading [xtuner/tools/chat.py:38-46]() |

Sources: [xtuner/tools/utils.py:14-19](), [xtuner/tools/utils.py:147-154](), [xtuner/tools/chat.py:38-46]()

---

# Page: Model Conversion and Management

# Model Conversion and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dev_scripts/dcp_to_hf.py](.dev_scripts/dcp_to_hf.py)
- [ci/config/qwen3_5_dense4B.py](ci/config/qwen3_5_dense4B.py)
- [docs/design/model/qwen3_5_dense_4b.md](docs/design/model/qwen3_5_dense_4b.md)
- [xtuner/configs/reward_model/polar/POLAR_1_8B_full_varlenattn_custom_dataset.py](xtuner/configs/reward_model/polar/POLAR_1_8B_full_varlenattn_custom_dataset.py)
- [xtuner/configs/reward_model/polar/POLAR_7B_full_varlenattn_custom_dataset.py](xtuner/configs/reward_model/polar/POLAR_7B_full_varlenattn_custom_dataset.py)
- [xtuner/dataset/preference_dataset.py](xtuner/dataset/preference_dataset.py)
- [xtuner/model/reward.py](xtuner/model/reward.py)
- [xtuner/model/utils.py](xtuner/model/utils.py)
- [xtuner/tools/model_converters/modeling_internlm2_reward/modeling_internlm2.py](xtuner/tools/model_converters/modeling_internlm2_reward/modeling_internlm2.py)
- [xtuner/tools/model_converters/pth_to_hf.py](xtuner/tools/model_converters/pth_to_hf.py)
- [xtuner/tools/model_converters/split_qwen3_5_moe_fused_experts.py](xtuner/tools/model_converters/split_qwen3_5_moe_fused_experts.py)
- [xtuner/utils/__init__.py](xtuner/utils/__init__.py)
- [xtuner/utils/rm_utils.py](xtuner/utils/rm_utils.py)
- [xtuner/utils/zero_to_any_dtype.py](xtuner/utils/zero_to_any_dtype.py)
- [xtuner/v1/model/compose/qwen3_5/__init__.py](xtuner/v1/model/compose/qwen3_5/__init__.py)
- [xtuner/v1/model/compose/qwen3_5/qwen3_5_config.py](xtuner/v1/model/compose/qwen3_5/qwen3_5_config.py)
- [xtuner/v1/model/dense/qwen3_5_text.py](xtuner/v1/model/dense/qwen3_5_text.py)
- [xtuner/v1/model/moe/qwen3_5_text_split.py](xtuner/v1/model/moe/qwen3_5_text_split.py)

</details>



This document covers XTuner's tools and utilities for converting between model formats, managing model checkpoints, and deploying trained models for inference. The system provides comprehensive support for converting PTH and DCP checkpoints to HuggingFace format, merging adapters, model sharding, and specialized MoE expert management.

## Model Format Conversion Pipeline

XTuner provides a complete pipeline for converting models between different formats and preparing them for deployment. The conversion system handles various model types including dense models, MoE models, and multimodal models via specific entrypoints and dev scripts.

```mermaid
graph TB
    subgraph "InputFormats"
        PTH["PTH Checkpoint<br/>(.pth files)"]
        DCP["DCP Checkpoint<br/>(Distributed Checkpoint)"]
        PEFT["PEFT Adapter<br/>(adapter weights)"]
    end
    
    subgraph "ConversionTools"
        PTH2HF["pth_to_hf.py<br/>Main conversion tool"]
        DCP2HF["dcp_to_hf.py<br/>Distributed converter"]
        Merge["merge.py<br/>Adapter merging"]
        Split["split.py<br/>Model sharding"]
        MoESplit["split_qwen3_5_moe_fused_experts.py"]
    end
    
    subgraph "OutputFormats"
        HF["HuggingFace Model<br/>(config.json + weights)"]
        Merged["Merged Model<br/>(base + adapter)"]
        Sharded["Sharded Model<br/>(minimal chunks)"]
    end
    
    subgraph "DeploymentAndEval"
        Chat["chat.py<br/>Interactive interface"]
        MMBench["mmbench.py<br/>Evaluation tool"]
    end
    
    PTH --> PTH2HF
    DCP --> DCP2HF
    PEFT --> Merge
    
    PTH2HF --> HF
    DCP2HF --> HF
    Merge --> Merged
    Split --> Sharded
    MoESplit --> HF
    
    HF --> Chat
    Merged --> MMBench
```

Sources: [xtuner/tools/model_converters/pth_to_hf.py:20-61](), [.dev_scripts/dcp_to_hf.py:27-36]()

## PTH to HuggingFace Conversion

The `pth_to_hf.py` tool converts XTuner's PTH checkpoints to HuggingFace format, enabling deployment and sharing of trained models.

### Core Conversion Process

| Component | Purpose | Key Code Entity |
|-----------|---------|-------------|
| Checkpoint Loading | Load PTH or DeepSpeed checkpoints | `guess_load_checkpoint` [xtuner/model/utils.py:121]() |
| Model Building | Instantiate model from config | `BUILDER.build` [xtuner/tools/model_converters/pth_to_hf.py:105]() |
| Weight Mapping | Load weights into architecture | `set_module_tensor_to_device` [xtuner/tools/model_converters/pth_to_hf.py:126]() |
| Format Conversion | Export to HF-compatible files | `model.to_hf` [xtuner/tools/model_converters/pth_to_hf.py:138]() |

```mermaid
graph TD
    Config["Config File<br/>(training config)"] --> Builder["BUILDER.build()<br/>xtuner.registry.BUILDER"]
    PTHFile["PTH Checkpoint<br/>(model weights)"] --> Loader["guess_load_checkpoint()<br/>xtuner.model.utils"]
    
    Builder --> Model["XTuner Model Instance"]
    Loader --> StateDict["State Dictionary"]
    
    StateDict --> SetTensor["set_module_tensor_to_device()<br/>accelerate.utils"]
    SetTensor --> Model
    
    Model --> ToHF["model.to_hf()<br/>BaseModel.to_hf"]
    ToHF --> HFModel["HuggingFace Model Files"]
    
    subgraph "ConversionArgs"
        FP32["--fp32"]
        SafeSer["--safe-serialization"]
        MaxShard["--max-shard-size"]
    end
    
    FP32 --> ToHF
    SafeSer --> ToHF
    MaxShard --> ToHF
```

Sources: [xtuner/tools/model_converters/pth_to_hf.py:65-147](), [xtuner/model/utils.py:121-123]()

## Distributed Checkpoint (DCP) Conversion

For models trained using PyTorch FSDP, XTuner provides the `.dev_scripts/dcp_to_hf.py` script to convert sharded distributed checkpoints into standard HuggingFace format. This tool is critical for large MoE and Float8 models.

### DCP Conversion Mechanics
- **State Management**: Uses `get_model_state_dict` and `set_model_state_dict` with `cpu_offload=True` to handle massive memory footprints [.dev_scripts/dcp_to_hf.py:112-113]().
- **MoE Handling**: Adjusts expert parallelism size (`ep_size`) in both `model_cfg` and `fsdp_cfg` to match training layouts [.dev_scripts/dcp_to_hf.py:88-90]().
- **Float8 Support**: Supports exporting weights directly into `torch.float8_e4m3fn` format via `--dtype fp8` [.dev_scripts/dcp_to_hf.py:35]().

Sources: [.dev_scripts/dcp_to_hf.py:27-128]()

## Qwen3.5 MoE Expert Management and Splitting

Official Qwen3.5 MoE models store experts with fused weight formats (`fused_w1w3` and `fused_w2`). XTuner implements a dedicated split architecture (`Qwen3_5_VLTextMoESplit`) and conversion script (`split_qwen3_5_moe_fused_experts.py`) to map these efficiently during training and exporting.

### Split Expert Mapping
The `Qwen3_5_VLTextMoESplit` class defines key mappings for converting between fused and per-expert structures:
- **Fused W1W3**: Maps `fused_w1w3.weight` to individual `gate_proj.weight` and `up_proj.weight` tensors across all routed experts [xtuner/v1/model/moe/qwen3_5_text_split.py:56-63]().
- **Fused W2**: Maps `fused_w2.weight` to individual `down_proj.weight` tensors [xtuner/v1/model/moe/qwen3_5_text_split.py:65-69]().
- **MTP Blocks**: Handles Multi-Token Prediction layers, translating `enorm`, `hnorm`, and `eh_proj` into HF-compatible `pre_fc_norm_embedding`, `pre_fc_norm_hidden`, and `fc` structures [xtuner/v1/model/moe/qwen3_5_text_split.py:38-48]().

```mermaid
graph TD
    Fused["Official Fused Weights<br/>fused_w1w3 / fused_w2"] --> SplitScript["split_qwen3_5_moe_fused_experts.py"]
    SplitScript --> Unpack["_split_gate_up_proj() / _split_down_proj()"]
    Unpack --> SplitTensors["Per-Expert Tensors<br/>gate_proj.weight / up_proj.weight / down_proj.weight"]
    SplitTensors --> Model["Qwen3_5_VLTextMoESplit<br/>xtuner.v1.model.moe.qwen3_5_text_split"]
    Model --> ToHFKey["to_hf_key_list()"]
    ToHFKey --> HFExport["HuggingFace Output"]
```

Sources: [xtuner/tools/model_converters/split_qwen3_5_moe_fused_experts.py:24-179](), [xtuner/v1/model/moe/qwen3_5_text_split.py:21-112]()

## Adapter Management and Merging

The `merge.py` tool handles PEFT (Parameter-Efficient Fine-Tuning) adapters, merging LoRA weights back into base models for deployment.

### Adapter Merging Workflow

```mermaid
graph TB
    BaseModel["Base Model Path<br/>args.model_name_or_path"] --> LoadBase["AutoModelForCausalLM<br/>transformers"]
    Adapter["Adapter Path<br/>args.adapter_name_or_path"] --> LoadAdapter["PeftModel.from_pretrained()<br/>peft"]
    
    LoadBase --> Model["Base Model Object"]
    LoadAdapter --> PeftModel["PeftModel Object"]
    Model --> PeftModel
    
    PeftModel --> Merge["merge_and_unload()<br/>peft.PeftModel"]
    Merge --> MergedModel["Merged Weights"]
    
    MergedModel --> Save["save_pretrained()<br/>transformers"]
    Save --> Output["Merged HF Model"]
```

Sources: [xtuner/model/utils.py:92-135]()

### Key Management Utilities
- **`LoadWoInit`**: Context manager disabling default parameter initialization to accelerate weight loading [xtuner/model/utils.py:61-90]().
- **`get_peft_model_state_dict`**: Extracts adapter-specific parameters from state dictionaries while respecting bias configurations (`none`, `all`, `lora_only`) [xtuner/model/utils.py:92-135]().
- **`find_all_linear_names`**: Scans modules to identify candidate linear layers for LoRA targeting [xtuner/model/utils.py:47-58]().

Sources: [xtuner/model/utils.py:47-135]()

## Model Evaluation with MMBench

XTuner includes `mmbench.py` for evaluating vision-language models on the MMBench benchmark suite, supporting multi-GPU inference and distributed result collection.

### Evaluation Data Flow

```mermaid
graph LR
    Dataset["MMBenchDataset<br/>xtuner.tools.mmbench"] --> DataLoader["torch.utils.data.DataLoader"]
    DataLoader --> Model["Model.generate()<br/>transformers/xtuner"]
    
    Model --> Prediction["Raw Predictions"]
    Prediction --> Collect["collect_results()<br/>mmengine.dist"]
    
    Collect --> Eval["eval_result()<br/>MMBenchDataset.eval_result"]
    Eval --> Report["Accuracy Report<br/>(Category/L2-Category)"]
```

Sources: [xtuner/dataset/preference_dataset.py:111-153]()

## Interactive Chat Interface

The `chat.py` utility provides an interactive command-line interface for testing trained models.

### Chat System Features
- **Adapter Support**: Loads LoRA adapters dynamically via `PeftModel.from_pretrained`.
- **Multimodal Input**: Processes visual inputs for Vision-Language Models using image processors and `prepare_inputs_labels_for_multimodal` [xtuner/model/utils.py:139-184]().
- **Streaming**: Integrates `TextStreamer` for real-time response generation.

Sources: [xtuner/model/utils.py:139-184]()

---

# Page: Optimization and Performance

# Optimization and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/checkpoint-engine.md](docs/design/checkpoint-engine.md)
- [tests/utils/test_internal_metrics.py](tests/utils/test_internal_metrics.py)
- [xtuner/v1/float8/float8_ops.py](xtuner/v1/float8/float8_ops.py)
- [xtuner/v1/ops/__init__.py](xtuner/v1/ops/__init__.py)
- [xtuner/v1/ops/attn_imp.py](xtuner/v1/ops/attn_imp.py)
- [xtuner/v1/ops/comm/__init__.py](xtuner/v1/ops/comm/__init__.py)
- [xtuner/v1/ops/comm/sequence_parallel.py](xtuner/v1/ops/comm/sequence_parallel.py)
- [xtuner/v1/profiler/__init__.py](xtuner/v1/profiler/__init__.py)
- [xtuner/v1/profiler/cuda_profile.py](xtuner/v1/profiler/cuda_profile.py)
- [xtuner/v1/profiler/npu_profile.py](xtuner/v1/profiler/npu_profile.py)
- [xtuner/v1/utils/__init__.py](xtuner/v1/utils/__init__.py)
- [xtuner/v1/utils/internal_metrics.py](xtuner/v1/utils/internal_metrics.py)
- [xtuner/v1/utils/loader.py](xtuner/v1/utils/loader.py)
- [xtuner/v1/utils/misc.py](xtuner/v1/utils/misc.py)

</details>



XTuner is engineered for high-performance training of Large Language Models (LLMs) and Vision-Language Models (VLMs). This page provides a high-level overview of the optimization strategies employed to achieve superior training efficiency, including the legacy module dispatch system, advanced attention implementations, Float8 training and custom ops, runtime patches, profiling, and telemetry metrics.

## Optimization Strategy Overview

XTuner's performance architecture combines memory-efficient precision, custom communication and attention kernels, and runtime profiling hooks.

```mermaid
graph TD
    subgraph "Natural Language / Design Space"
        A["Module Dispatch Strategy"]
        B["Attention & Communication"]
        C["Precision & Quantization"]
        D["Profiling & Telemetry"]
    end

    subgraph "Code Entity Space"
        A --> A1["dispatch_modules()"]
        A1 --> A2["ATTN_DISPATCH_MAPPING"]
        
        B --> B1["flash_attn_varlen_func"]
        B --> B2["ulysses_all_to_all"]
        
        C --> C1["TileWiseFloat8GroupedLinear"]
        C --> C2["ScalingGranularity.TILEWISE"]
        
        D --> D1["TimeProfiler"]
        D --> D2["MemoryProfiler"]
        D --> D3["InternalMetricsRecorder"]
    end

    A1 -.->|"injects"| B1
    C1 -.->|"quantizes"| C2
    D1 -.->|"captures"| D3
```
Sources: [xtuner/v1/ops/__init__.py:1-12](), [xtuner/v1/ops/attn_imp.py:22-29](), [xtuner/v1/utils/internal_metrics.py:80-92](), [xtuner/v1/profiler/cuda_profile.py:33-90]()

## Module Dispatch System

The legacy module dispatch system dynamically replaces standard model components in HuggingFace `transformers` architectures with optimized versions during model initialization without altering original model codebases.

*   **Mappings and Replacements**: Uses `ATTN_DISPATCH_MAPPING`, `VARLEN_ATTN_DISPATCH_MAPPING`, `RMS_DISPATCH_MAPPING`, and `ROTE_DISPATCH_MAPPING` to dynamically inject optimized forward methods and custom kernels.
*   **Per-Model Optimizations**: Tailored integration hooks for Llama, Qwen2, InternLM2, and InternLM3 families.

For details, see [Module Dispatch System](#7.1).

Sources: [xtuner/v1/utils/__init__.py:1-28]()

## Attention Implementations and Optimizations

XTuner provides multiple attention backends, context management tools, and sequence-level parallelism primitives.

*   **Attention Backends**: Supports flash, flex, and eager attention implementations (`attn_impl_mapping`, `get_attn_impl_fn`), along with variable-length attention (`flash_attn_varlen_func`) and GatedDeltaNet.
*   **Sequence Parallelism**: Implements Ulysses all-to-all communication primitives (`ulysses_all_to_all`, `all_to_all_single_autograd`) and sequence sharding utilities (`split_for_sequence_parallel`, `gather_for_sequence_parallel`).
*   **Positional Encodings**: Supports various RoPE variants including yarn, FoPE, and MRoPE.

For details, see [Attention Implementations and Optimizations](#7.2).

Sources: [xtuner/v1/ops/__init__.py:1-22](), [xtuner/v1/ops/attn_imp.py:1-52](), [xtuner/v1/ops/comm/sequence_parallel.py:1-39]()

## Float8 Training and Advanced Optimizers

To drastically lower memory footprints and boost training throughput, XTuner integrates FP8 training workflows and high-performance optimizers.

```mermaid
graph LR
    subgraph "Precision Scaling"
        F8["Float8Tensor"]
        SG["ScalingGranularity.TILEWISE"]
        SB["ScalingGranularity.BLOCKWISE"]
    end

    subgraph "Operations"
        TW["TileWiseFloat8GroupedLinear"]
        FH["Float8Handler"]
    end

    FH --> F8
    F8 --> SG
    F8 --> SB
    TW --> F8
```
Sources: [xtuner/v1/float8/float8_ops.py:6-12](), [tests/utils/test_internal_metrics.py:18-19]()

*   **Float8 System**: Features `TileWiseFloat8Linear`, `TileWiseFloat8GroupedLinear`, and `Float8Handler` supporting `TILEWISE`, `BLOCKWISE`, and `TENSORWISE` scaling granularities with FSDP integration.
*   **Advanced Optimizers**: Includes specialized configurations for Muon and `SwapAdamW` alongside gradient norm utilities.

For details, see [Float8 Training and Advanced Optimizers](#7.3).

Sources: [xtuner/v1/float8/float8_ops.py:1-168](), [tests/utils/test_internal_metrics.py:18-19]()

## Runtime Patches, Profiling, and Metrics

XTuner offers robust developer tools for performance analysis, telemetry recording, and runtime stability enforcement.

*   **Profiling and Diagnostics**: Built-in CUDA and NPU profilers (`TimeProfiler`, `MemoryProfiler`, `profiling_time`, `profiling_memory`) for tracking execution time and CUDA memory snapshots.
*   **Telemetry and Metrics**: `InternalMetricsRecorder` monitors weight RMS norms, attention logits stats, router logits, and load balancing metrics during training loops.
*   **Deterministic Execution**: Environment flags and utilities (`set_deterministic`, `XTUNER_DETERMINISTIC`) enforce deterministic algorithm behavior across distributed ranks.

```mermaid
graph TD
    subgraph "Profiling & Telemetry"
        TP["TimeProfiler"]
        MP["MemoryProfiler"]
        IMR["InternalMetricsRecorder"]
    end

    subgraph "Execution Control"
        SD["set_deterministic()"]
        XD["XTUNER_DETERMINISTIC"]
    end

    TP -->|"dumps trace"| JSON["Chrome Trace JSON"]
    MP -->|"dumps snapshot"| PICKLE["Memory Snapshot Pickle"]
    IMR -->|"records"| METRICS["weight_rms / router_logits"]
    XD --> SD
```
Sources: [xtuner/v1/utils/misc.py:27-60](), [xtuner/v1/utils/internal_metrics.py:80-136](), [xtuner/v1/profiler/cuda_profile.py:33-118]()

For details, see [Runtime Patches, Profiling, and Metrics](#7.4).

Sources: [xtuner/v1/utils/misc.py:27-60](), [xtuner/v1/utils/internal_metrics.py:80-136](), [xtuner/v1/profiler/cuda_profile.py:33-145]()

---

# Page: Module Dispatch System

# Module Dispatch System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [requirements/deepspeed.txt](requirements/deepspeed.txt)
- [requirements/runtime.txt](requirements/runtime.txt)
- [xtuner/configs/cohere/README.md](xtuner/configs/cohere/README.md)
- [xtuner/configs/cohere/cohere_104b/cohere_100b_128k_sp32.py](xtuner/configs/cohere/cohere_104b/cohere_100b_128k_sp32.py)
- [xtuner/configs/mixtral/README.md](xtuner/configs/mixtral/README.md)
- [xtuner/dataset/collate_fns/__init__.py](xtuner/dataset/collate_fns/__init__.py)
- [xtuner/dataset/collate_fns/default_collate_fn.py](xtuner/dataset/collate_fns/default_collate_fn.py)
- [xtuner/engine/hooks/varlen_attn_args_to_messagehub_hook.py](xtuner/engine/hooks/varlen_attn_args_to_messagehub_hook.py)
- [xtuner/model/dpo.py](xtuner/model/dpo.py)
- [xtuner/model/llava.py](xtuner/model/llava.py)
- [xtuner/model/modules/dispatch/__init__.py](xtuner/model/modules/dispatch/__init__.py)
- [xtuner/model/modules/dispatch/attention.py](xtuner/model/modules/dispatch/attention.py)
- [xtuner/model/modules/dispatch/cohere.py](xtuner/model/modules/dispatch/cohere.py)
- [xtuner/model/modules/dispatch/deepseek_v2.py](xtuner/model/modules/dispatch/deepseek_v2.py)
- [xtuner/model/modules/dispatch/internlm.py](xtuner/model/modules/dispatch/internlm.py)
- [xtuner/model/modules/dispatch/internlm2.py](xtuner/model/modules/dispatch/internlm2.py)
- [xtuner/model/modules/dispatch/internlm3.py](xtuner/model/modules/dispatch/internlm3.py)
- [xtuner/model/modules/dispatch/llama.py](xtuner/model/modules/dispatch/llama.py)
- [xtuner/model/modules/dispatch/mistral.py](xtuner/model/modules/dispatch/mistral.py)
- [xtuner/model/modules/dispatch/phi3.py](xtuner/model/modules/dispatch/phi3.py)
- [xtuner/model/modules/dispatch/qwen2.py](xtuner/model/modules/dispatch/qwen2.py)
- [xtuner/model/modules/dispatch/triton_kernels/__init__.py](xtuner/model/modules/dispatch/triton_kernels/__init__.py)
- [xtuner/model/modules/dispatch/triton_kernels/layer_norm.py](xtuner/model/modules/dispatch/triton_kernels/layer_norm.py)
- [xtuner/model/modules/dispatch/triton_kernels/rms_norm.py](xtuner/model/modules/dispatch/triton_kernels/rms_norm.py)
- [xtuner/model/modules/dispatch/triton_kernels/rotary.py](xtuner/model/modules/dispatch/triton_kernels/rotary.py)
- [xtuner/model/orpo.py](xtuner/model/orpo.py)
- [xtuner/model/sft.py](xtuner/model/sft.py)
- [xtuner/model/transformers_models/mixtral/modeling_mixtral.py](xtuner/model/transformers_models/mixtral/modeling_mixtral.py)
- [xtuner/parallel/sequence/comm.py](xtuner/parallel/sequence/comm.py)
- [xtuner/tools/eval_refcoco.py](xtuner/tools/eval_refcoco.py)
- [xtuner/utils/templates.py](xtuner/utils/templates.py)

</details>



The Module Dispatch System serves as XTuner's core mechanism for dynamically intercepting, replacing, and optimizing forward methods and sub-modules within pre-trained HuggingFace models without altering their upstream codebase definitions. This architecture enables the transparent injection of Flash Attention 2, Triton-accelerated normalization kernels, optimized rotary position embedding (RoPE) caches, and DeepSpeed Ulysses sequence parallelism primitives into standard transformer architectures.

## Dispatch System Overview

The dispatch process is orchestrated by `dispatch_modules`, which inspects a given model instance and systematically applies runtime substitutions via specialized dispatch dictionaries and helper routines [xtuner/model/modules/dispatch/__init__.py:184](), [xtuner/model/sft.py:146](). 

### Dispatch System Architecture and Code Entities

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Model Dispatch Entry Point"]
        B["Attention Optimization"]
        C["Normalization Acceleration"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D["xtuner::model::modules::dispatch::dispatch_modules"] --> E["xtuner::model::modules::dispatch::dispatch_attn_forward"]
        D --> F["xtuner::model::modules::dispatch::dispatch_varlen_attn_forward"]
        D --> G["xtuner::model::modules::dispatch::dispatch_rmsnorm_forward"]
        D --> H["xtuner::model::modules::dispatch::replace_rote"]
        
        E --> I["ATTN_DISPATCH_MAPPING"]
        F --> J["VARLEN_ATTN_DISPATCH_MAPPING"]
        G --> K["RMS_DISPATCH_MAPPING"]
        H --> L["ROTE_DISPATCH_MAPPING"]
    end

    A --> D
    B --> E
    C --> G
```
Sources: `xtuner/model/modules/dispatch/__init__.py:55-168()`, `xtuner/model/modules/dispatch/__init__.py:184()`

The dispatcher evaluates environment variables and hardware capabilities before routing layers:
- `SUPPORT_FLASH2`: Validates Flash Attention 2 package availability [xtuner/model/modules/dispatch/__init__.py:16]()
- `USE_TRITON_KERNEL`: Toggles Triton kernel paths (`SUPPORT_TRITON`) [xtuner/model/modules/dispatch/__init__.py:19-25]()
- Architecture Class Detection: Iterates through named modules and matches class names against mapping keys [xtuner/model/modules/dispatch/__init__.py:55-168]()

Sources: `xtuner/model/modules/dispatch/__init__.py:1-291()`, `xtuner/model/sft.py:146()`

## Version Compatibility and Requirements

The module dispatch framework enforces strict minimum versions of `transformers` via `LOWEST_TRANSFORMERS_VERSION` to prevent silent numerical divergence, shape mismatches during sequence parallelism, or distributed deadlocks (such as NCCL timeouts in Mixtral) [xtuner/model/modules/dispatch/__init__.py:39-53]().

| Model Architecture | Minimum Transformers Version | Reason |
|-------------------|------------------------------|--------|
| `InternLM3ForCausalLM` | 4.48 | Latest attention and cross-attention variants [xtuner/model/modules/dispatch/__init__.py:40]() |
| `LlamaForCausalLM` | 4.48 | Flash Attention integration and RoPE updates [xtuner/model/modules/dispatch/__init__.py:43]() |
| `MistralForCausalLM` | 4.48 | Native flash attention kwarg unpacking [xtuner/model/modules/dispatch/__init__.py:45]() |
| `MixtralForCausalLM` | 4.48 | Prevents distributed NCCL timeouts during MoE routing [xtuner/model/modules/dispatch/__init__.py:46-48]() |
| `Qwen2ForCausalLM` | 4.48 | Sliding window and flash attention compatibility [xtuner/model/modules/dispatch/__init__.py:50]() |
| `InternLM2ForCausalLM` | 4.36 | `wqkv` fused projection layout support [xtuner/model/modules/dispatch/__init__.py:41]() |
| `Phi3ForCausalLM` | 4.39 | Custom sliding window and varlen integration [xtuner/model/modules/dispatch/__init__.py:44]() |
| `DeepseekV2ForCausalLM` | 4.40 | Multi-latent attention (MLA) and varlen support [xtuner/model/modules/dispatch/__init__.py:52]() |

Sources: `xtuner/model/modules/dispatch/__init__.py:39-53()`, `xtuner/model/modules/dispatch/__init__.py:270-282()`

## Attention Forward Dispatch

Attention dispatch replaces HuggingFace's standard forward functions with custom implementations supporting Flash Attention 2, sequence parallelism, and variable-length packing.

### Standard and Variable-Length Mappings

`ATTN_DISPATCH_MAPPING` and `VARLEN_ATTN_DISPATCH_MAPPING` bind specific transformer attention blocks to deferred `LazyObject` targets [xtuner/model/modules/dispatch/__init__.py:55-129](). For instance, `LlamaAttention` points to `xtuner.model.modules.dispatch.llama:llama_attn_forward` [xtuner/model/modules/dispatch/__init__.py:65](), while `InternLM2FlashAttention2` routes to `xtuner.model.modules.dispatch.internlm2:internlm2_attn_forward` [xtuner/model/modules/dispatch/__init__.py:59]() or `internlm2_varlen_attn_forward` [xtuner/model/modules/dispatch/__init__.py:96]().

### Varlen Data Flow and MessageHub Integration

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Packed Sequence Metadata Collection"]
        B["Varlen Attention Computation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C["xtuner::engine::hooks::VarlenAttnArgsToMessageHubHook"] --> D["mmengine::MessageHub"]
        D --> E["xtuner::model::modules::dispatch::llama::llama_attn_forward"]
        E --> F["transformers::modeling_utils::ALL_ATTENTION_FUNCTIONS"]
    end

    A --> C
    B --> E
```
Sources: `xtuner/model/modules/dispatch/llama.py:92-126()`, `xtuner/engine/hooks/varlen_attn_args_to_messagehub_hook.py`

When training with packed sequences (`use_varlen_attn=True`), sequence boundaries and cumulative lengths (`cu_seqlens`) are populated into a `MessageHub` instance named `varlen_attn_args` [xtuner/model/modules/dispatch/llama.py:92](). Dispatched forward functions query this hub to dynamically inject `cu_seq_lens_q`, `cu_seq_lens_k`, `max_length_q`, and `max_length_k` into attention kwargs [xtuner/model/modules/dispatch/llama.py:107-110]().

Sources: `xtuner/model/modules/dispatch/__init__.py:55-129()`, `xtuner/model/modules/dispatch/internlm2.py:178-305()`, `xtuner/model/modules/dispatch/llama.py:92-135()`

## RMSNorm Dispatch and Triton Kernels

The `RMS_DISPATCH_MAPPING` dictionary targets normalization layers such as `LlamaRMSNorm`, `Qwen2RMSNorm`, and `InternLM3RMSNorm`, redirecting them to Triton-accelerated implementations [xtuner/model/modules/dispatch/__init__.py:131-162]().

### Normalization Dispatch Flow

When `USE_TRITON_KERNEL` is enabled and Triton is available, execution flows through specialized kernel launchers in `xtuner/model/modules/dispatch/triton_kernels/rms_norm.py` and `layer_norm.py`. If environment overrides enforce HuggingFace behavior, the system gracefully falls back to native implementations.

Sources: `xtuner/model/modules/dispatch/__init__.py:131-162()`, `xtuner/model/modules/dispatch/triton_kernels/rms_norm.py:1-125()`

## Rotary Embedding Replacement

The `replace_rote` function performs structural module replacement rather than simple method patching [xtuner/model/modules/dispatch/__init__.py:164-168](). It identifies instances of standard rotary embeddings (such as `InternLMRotaryEmbedding`) and swaps them with optimized versions capable of managing pre-computed cosine/sine tables and dynamic scaling factors across extended context windows [xtuner/model/modules/dispatch/internlm.py:21-59]().

Sources: `xtuner/model/modules/dispatch/__init__.py:164-168()`, `xtuner/model/modules/dispatch/__init__.py:241-266()`

## Sequence Parallelism Integration

All dispatched attention forward routines seamlessly integrate with DeepSpeed Ulysses sequence parallelism [xtuner/model/modules/dispatch/llama.py:59](). When `get_sequence_parallel_world_size() > 1` during training:
1. `pre_process_for_sequence_parallel_attn` splits query, key, and value tensors across the sequence parallel communication group [xtuner/model/modules/dispatch/llama.py:69]().
2. The attention mechanism evaluates local sequence shards.
3. `post_process_for_sequence_parallel_attn` gathers and reassembles the distributed outputs along the sequence dimension [xtuner/model/modules/dispatch/llama.py:131]().

Sources: `xtuner/model/modules/dispatch/llama.py:59-75()`, `xtuner/model/modules/dispatch/qwen2.py:59-75()`, `xtuner/model/modules/dispatch/internlm2.py:141-168()`

---

# Page: Attention Implementations and Optimizations

# Attention Implementations and Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/images/float8/fp8_autograd.png](docs/assets/images/float8/fp8_autograd.png)
- [docs/assets/images/float8/fp8_granularity.png](docs/assets/images/float8/fp8_granularity.png)
- [docs/assets/images/float8/fp8_overall.png](docs/assets/images/float8/fp8_overall.png)
- [docs/zh_cn/pretrain_sft/advanced_tutorial/float8.md](docs/zh_cn/pretrain_sft/advanced_tutorial/float8.md)
- [tests/ops/test_rms_norm.py](tests/ops/test_rms_norm.py)
- [tests/utils/test_internal_metrics.py](tests/utils/test_internal_metrics.py)
- [xtuner/v1/float8/float8_ops.py](xtuner/v1/float8/float8_ops.py)
- [xtuner/v1/ops/__init__.py](xtuner/v1/ops/__init__.py)
- [xtuner/v1/ops/attn_imp.py](xtuner/v1/ops/attn_imp.py)
- [xtuner/v1/ops/comm/__init__.py](xtuner/v1/ops/comm/__init__.py)
- [xtuner/v1/ops/comm/sequence_parallel.py](xtuner/v1/ops/comm/sequence_parallel.py)
- [xtuner/v1/ops/flash_attn/__init__.py](xtuner/v1/ops/flash_attn/__init__.py)
- [xtuner/v1/ops/flash_attn/gpu.py](xtuner/v1/ops/flash_attn/gpu.py)
- [xtuner/v1/ops/flash_attn/npu.py](xtuner/v1/ops/flash_attn/npu.py)
- [xtuner/v1/ops/gated_deltanet/causal_conv1d.py](xtuner/v1/ops/gated_deltanet/causal_conv1d.py)
- [xtuner/v1/ops/gated_deltanet/chunk_gated_delta_rule.py](xtuner/v1/ops/gated_deltanet/chunk_gated_delta_rule.py)
- [xtuner/v1/ops/gated_deltanet/gen_seq_idx.py](xtuner/v1/ops/gated_deltanet/gen_seq_idx.py)
- [xtuner/v1/ops/gated_deltanet/rms_norm_gated.py](xtuner/v1/ops/gated_deltanet/rms_norm_gated.py)
- [xtuner/v1/ops/moe/__init__.py](xtuner/v1/ops/moe/__init__.py)
- [xtuner/v1/ops/moe/cuda/__init__.py](xtuner/v1/ops/moe/cuda/__init__.py)
- [xtuner/v1/ops/rms_norm/__init__.py](xtuner/v1/ops/rms_norm/__init__.py)
- [xtuner/v1/ops/rms_norm/gpu.py](xtuner/v1/ops/rms_norm/gpu.py)
- [xtuner/v1/ops/rotary_emb.py](xtuner/v1/ops/rotary_emb.py)
- [xtuner/v1/ops/tensor_parallel/__init__.py](xtuner/v1/ops/tensor_parallel/__init__.py)
- [xtuner/v1/utils/__init__.py](xtuner/v1/utils/__init__.py)
- [xtuner/v1/utils/grad_norm.py](xtuner/v1/utils/grad_norm.py)
- [xtuner/v1/utils/internal_metrics.py](xtuner/v1/utils/internal_metrics.py)
- [xtuner/v1/utils/loader.py](xtuner/v1/utils/loader.py)
- [xtuner/v1/utils/misc.py](xtuner/v1/utils/misc.py)

</details>



This document describes XTuner's attention module implementations and optimization strategies. It covers the various attention backends (`flash_attention`, `flex_attention`, `eager_attention`), linear attention via `GatedDeltaNet`, KV cache management and paged attention, Ulysses sequence parallelism (`ulysses_all_to_all`), variable-length attention (`varlen`), RoPE variants (`yarn`, `FoPE`, `MRoPE`), and bitwise parity enforcement via `XTUNER_HF_IMPL`.

For information about how these attention implementations are dispatched and integrated into HuggingFace models, see [Module Dispatch System](#7.1).

---

## Attention Implementation Selection and Backends

XTuner supports multiple attention backends selected via the attention configuration. The underlying operators are dynamically resolved depending on the active hardware device (`cuda`, `npu`, or `cpu`) and environment flags like `XTUNER_USE_FA3` [xtuner/v1/ops/flash_attn/__init__.py:20]().

| Backend | Implementation Entrypoint | Description |
|---------|---------------------------|-------------|
| `flash_attention` | `xtuner/v1/ops/flash_attn/__init__.py` | Resolves to FlashAttention-2 or FlashAttention-3 (`FlashAttnVarlenFuncV3`) depending on environment variables [xtuner/v1/ops/flash_attn/__init__.py:20-38]() |
| `flex_attention` | `xtuner/v1/ops/attn_imp.py` | Compiles PyTorch `flex_attention` using `torch.compile` with custom block masks [xtuner/v1/ops/attn_imp.py:39-44]() |
| `eager_attention` | `xtuner/v1/ops/attn_imp.py` | Standard PyTorch matrix multiplication fallback with explicit causal/window masks [xtuner/v1/ops/attn_imp.py:144-182]() |

```mermaid
graph TD
    A["AttentionConfig"] --> B{"Device Type?"}
    B -->|cuda| C{"XTUNER_USE_FA3 == '1'?"}
    C -->|Yes| D["gpu_flash_varlen_attn_v3<br/>[xtuner/v1/ops/flash_attn/gpu.py]"]
    C -->|No| E["flash_attn_varlen_func_v2<br/>[xtuner/v1/ops/flash_attn/gpu.py]"]
    B -->|npu| F["npu_flash_varlen_attn<br/>[xtuner/v1/ops/flash_attn/npu.py]"]
    B -->|cpu| G["cpu_flash_varlen_attn<br/>[xtuner/v1/ops/flash_attn/protocol.py]"]
```

Sources: [xtuner/v1/ops/flash_attn/__init__.py:1-45](), [xtuner/v1/ops/attn_imp.py:39-75]()

---

## Bridge: Natural Language Space to Code Entity Space (Attention Routing)

The following diagram bridges conceptual attention tasks to their specific Python code entities across XTuner's operator registry.

```mermaid
graph TD
    subgraph "Conceptual Space"
        L1["Packed Sequence Varlen Training"]
        L2["Sequence Parallelism All-to-All"]
        L3["Flex Attention Compilation"]
    end

    subgraph "Code Entity Space"
        C1["flash_attn_varlen_func<br/>[xtuner/v1/ops/flash_attn/__init__.py]"]
        C2["ulysses_all_to_all<br/>[xtuner/v1/ops/comm/all_to_all.py]"]
        C3["compile_friendly_flex_attention<br/>[xtuner/v1/ops/attn_imp.py]"]
    end

    L1 --> C1
    L2 --> C2
    L3 --> C3
```

Sources: [xtuner/v1/ops/flash_attn/__init__.py:1-45](), [xtuner/v1/ops/comm/__init__.py:1-10](), [xtuner/v1/ops/attn_imp.py:58-75]()

---

## Variable-Length (Varlen) Attention and Ulysses All-to-All

To support packed sequences (Dropless Training), XTuner relies on variable-length attention operators that accept cumulative sequence lengths (`cu_seqlens_q`, `cu_seqlens_k`). 

### Sequence Parallelism via Ulysses
When sequence parallelism is enabled, `ulysses_all_to_all` redistributes sequence tokens across attention heads before the attention computation and restores them afterward [xtuner/v1/ops/comm/__init__.py:1-10](). Document boundaries in packed sequences are derived via `_get_document_ids_from_seq_lens` [xtuner/v1/ops/attn_imp.py:77-87](), allowing block-diagonal causal masking for packed inputs without cross-document contamination [xtuner/v1/ops/attn_imp.py:123-142]().

```mermaid
graph LR
    Input["Packed Tensor [Batch, SeqLen, Hidden]"] --> Split["ulysses_all_to_all<br/>[xtuner/v1/ops/comm/all_to_all.py]"]
    Split --> Varlen["flash_attn_varlen_func<br/>[xtuner/v1/ops/flash_attn/__init__.py]"]
    Varlen --> AllToAll["ulysses_all_to_all (Restore)"]
    AllToAll --> Output["Output Tensor"]
```

Sources: [xtuner/v1/ops/comm/__init__.py:1-10](), [xtuner/v1/ops/attn_imp.py:77-142](), [xtuner/v1/ops/flash_attn/__init__.py:1-45]()

---

## Linear Attention and GatedDeltaNet

`GatedDeltaNet` implements linear attention mechanisms combined with gating and causal convolutions [xtuner/v1/module/attention/gated_deltanet.py:107](). 

Key computational routines:
- **Causal Convolution**: Processes local temporal context via `causal_conv1d_fn`.
- **Chunked Gated Delta Rule**: Executes linear recurrence updates via `chunk_gated_delta_rule`.
- **Fused Gated Normalization**: Normalizes states using `FusedRMSNormGated` [xtuner/v1/module/attention/gated_deltanet.py:164]().

Sources: [xtuner/v1/module/attention/gated_deltanet.py:107-187]()

---

## RoPE Variants and Optimizations

XTuner supports multiple Rotary Position Embedding (RoPE) mechanisms and scaling rules, routing inputs through specialized device-optimized operations:
- **MRoPE**: Multimodal RoPE handling multi-dimensional spatial/temporal position coordinates for vision-language models.
- **YaRN**: Extended context scaling via `RopeScalingConfig` parameters.
- **FoPE**: Fixed-one position embeddings.

The `get_apply_rotary_emb` factory returns the appropriate application function (`apply_rotary_pos_emb_cuda`, `apply_rotary_pos_emb_sep_cuda`, or NPU equivalents) [xtuner/v1/ops/rotary_emb.py:170-191]().

Sources: [xtuner/v1/ops/rotary_emb.py:1-191]()

---

## KV Caching, Paged Attention, and Decoding

For efficient inference and rollout generation, XTuner utilizes a Paged KV Cache structure:
- `fill_paged_kv_cache`: Populates paged physical memory blocks during the prefilling phase [xtuner/v1/module/attention/kv_cache.py:25]().
- `paged_attention_decoding`: Executes block-table-aware decoding steps via custom attention kernels [xtuner/v1/module/attention/mha.py:75-97]().

Sources: [xtuner/v1/module/attention/kv_cache.py:25](), [xtuner/v1/module/attention/mha.py:75-97]()

---

## Bitwise Parity with XTUNER_HF_IMPL

To guarantee exact bitwise parity with HuggingFace reference models during validation or specific checkpoint export workflows, setting `XTUNER_HF_IMPL=true` forces native PyTorch execution paths (e.g., `native_rms_norm`) instead of custom Triton or fused kernels [xtuner/v1/ops/rms_norm/__init__.py:45-46]().

Sources: [xtuner/v1/ops/rms_norm/__init__.py:40-55]()

---

## Attention Metrics and Monitoring

The `InternalMetricsRecorder` monitors numerical stability during training by capturing attention logits and Log-Sum-Exp statistics [xtuner/v1/utils/internal_metrics.py:80-136]() :
- `attn_max_lse`: Tracks maximum log-sum-exp values across attention modules [xtuner/v1/utils/internal_metrics.py:88]().
- `attn_max_logits`: Records peak raw attention scores when running eager attention [xtuner/v1/utils/internal_metrics.py:89]().

Sources: [xtuner/v1/utils/internal_metrics.py:80-136]()

---

# Page: Float8 Training and Advanced Optimizers

# Float8 Training and Advanced Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autotest/config/qwen3_5_ep2_mtp4_vl.py](autotest/config/qwen3_5_ep2_mtp4_vl.py)
- [docs/en/api/loss_ctx.rst](docs/en/api/loss_ctx.rst)
- [tests/model/test_glm53_vision.py](tests/model/test_glm53_vision.py)
- [tests/model/test_moe_ignored_grad_sync.py](tests/model/test_moe_ignored_grad_sync.py)
- [tests/optim/test_muon.py](tests/optim/test_muon.py)
- [tests/optim/test_muon_conv_layout.py](tests/optim/test_muon_conv_layout.py)
- [xtuner/v1/config/optim.py](xtuner/v1/config/optim.py)
- [xtuner/v1/float8/float8_gmm_tile_wise.py](xtuner/v1/float8/float8_gmm_tile_wise.py)
- [xtuner/v1/float8/float8_linear_tensor_wise.py](xtuner/v1/float8/float8_linear_tensor_wise.py)
- [xtuner/v1/float8/float8_linear_tile_wise.py](xtuner/v1/float8/float8_linear_tile_wise.py)
- [xtuner/v1/float8/float8_utils.py](xtuner/v1/float8/float8_utils.py)
- [xtuner/v1/float8/fsdp_utils.py](xtuner/v1/float8/fsdp_utils.py)
- [xtuner/v1/float8/triton_kernels/__init__.py](xtuner/v1/float8/triton_kernels/__init__.py)
- [xtuner/v1/float8/triton_kernels/per_block_quant_gemm.py](xtuner/v1/float8/triton_kernels/per_block_quant_gemm.py)
- [xtuner/v1/float8/triton_kernels/trans_quant_per_block.py](xtuner/v1/float8/triton_kernels/trans_quant_per_block.py)
- [xtuner/v1/model/compose/glm53/modeling_projector.py](xtuner/v1/model/compose/glm53/modeling_projector.py)
- [xtuner/v1/model/compose/glm53/modeling_vision.py](xtuner/v1/model/compose/glm53/modeling_vision.py)
- [xtuner/v1/model/compose/glm53/vision_utils.py](xtuner/v1/model/compose/glm53/vision_utils.py)
- [xtuner/v1/ops/moe/cuda/triton_kernels/__init__.py](xtuner/v1/ops/moe/cuda/triton_kernels/__init__.py)
- [xtuner/v1/ops/moe/cuda/triton_kernels/k_grouped_gemm_TMA.py](xtuner/v1/ops/moe/cuda/triton_kernels/k_grouped_gemm_TMA.py)
- [xtuner/v1/ops/moe/cuda/triton_kernels/k_grouped_gemm_TMA_triton3_4.py](xtuner/v1/ops/moe/cuda/triton_kernels/k_grouped_gemm_TMA_triton3_4.py)
- [xtuner/v1/ops/moe/cuda/triton_kernels/m_grouped_gemm_TMA.py](xtuner/v1/ops/moe/cuda/triton_kernels/m_grouped_gemm_TMA.py)
- [xtuner/v1/ops/moe/cuda/triton_kernels/m_grouped_gemm_TMA_triton3_4.py](xtuner/v1/ops/moe/cuda/triton_kernels/m_grouped_gemm_TMA_triton3_4.py)
- [xtuner/v1/optim/__init__.py](xtuner/v1/optim/__init__.py)
- [xtuner/v1/optim/muon.py](xtuner/v1/optim/muon.py)
- [xtuner/v1/optim/newton_schulz_triton.py](xtuner/v1/optim/newton_schulz_triton.py)
- [xtuner/v1/optim/swap_adamw.py](xtuner/v1/optim/swap_adamw.py)
- [xtuner/v1/utils/compile.py](xtuner/v1/utils/compile.py)

</details>



This page documents the high-performance training infrastructure in XTuner V1, focusing on the Float8 (FP8) quantization system, block-wise quantization kernels, and advanced optimization algorithms including Muon and SwapAdamW. These components reduce memory overhead and maximize training throughput for large-scale models.

## Float8 Training System

XTuner V1 implements a comprehensive Float8 training system supporting standard linear layers and grouped linear layers (common in MoE architectures). The system integrates with PyTorch FSDP and provides block-wise/tile-wise quantization granularity.

### Core Components and Data Flow

The Float8 system relies on specialized linear modules that perform dynamic quantization during forward and backward passes:

*   **`TileWiseFloat8Linear`**: Implements linear layers using block-wise (tile-wise) quantization, typically with 128x128 blocks [xtuner/v1/float8/float8_linear_tile_wise.py:1-120]().
*   **`TileWiseFloat8GroupedLinear`**: Specializes in MoE expert layers, leveraging Triton-based grouped GEMM kernels for high operational intensity [xtuner/v1/float8/float8_gmm_tile_wise.py:87-111]().
*   **`Float8Handler`**: Orchestrates model conversion to FP8, manages FSDP padding requirements, and configures communication device meshes for scale reduction [xtuner/v1/float8/float8_handler.py:1-60]().

### Scaling Granularity

XTuner defines scaling granularities in `ScalingGranularity` [xtuner/v1/float8/float8_tensor.py:12-16]():

| Granularity | Description | Code Entity |
| :--- | :--- | :--- |
| **TENSORWISE** | A single scale factor is computed across the entire tensor. | `ScalingGranularity.TENSORWISE` |
| **TILEWISE** | Scales are calculated per 128x128 block, providing higher numerical fidelity. | `ScalingGranularity.TILEWISE` |
| **BLOCKWISE** | Specialized granularity for weights stored within `Float8Tensor`. | `ScalingGranularity.BLOCKWISE` |

### System Architecture Diagram

The relationship between configuration classes, management handlers, and FP8 modules is illustrated below:

**Float8 Entity Mapping**
```mermaid
graph TD
    subgraph "Configuration Space"
        F8Cfg["Float8Config"]
        SG["ScalingGranularity"]
    end

    subgraph "Management Layer"
        F8H["Float8Handler"]
    end

    subgraph "Module Implementation"
        TWL["TileWiseFloat8Linear"]
        TWGL["TileWiseFloat8GroupedLinear"]
        TWSL["TensorWiseFloat8Linear"]
    end

    F8Cfg -->|defines| SG
    F8Cfg -->|initializes| F8H
    F8H -->|patches| TWL
    F8H -->|patches| TWGL
    F8H -->|patches| TWSL
```
Sources: [xtuner/v1/float8/float8_tensor.py:12-16](), [xtuner/v1/float8/float8_handler.py:1-80](), [xtuner/v1/float8/float8_gmm_tile_wise.py:42-111]()

### FSDP Integration for FP8

Standard FSDP sharding may misalign with the 128-byte block boundaries required by FP8 kernels. `Float8Handler` includes padding mechanisms (`pad_for_fsdp`) to ensure sharded parameters remain compatible with block-wise quantization [xtuner/v1/float8/float8_handler.py:100-140]().

Key FSDP utilities:
*   **`_build_reduce_mesh_devided_64`**: Manages sharding cases where 128-element blocks are split across FSDP ranks into 64-unit segments [xtuner/v1/float8/float8_handler.py:140-180]().
*   **`precompute_tilewise_float8_scale_for_fsdp`**: Pre-calculates scale factors for sharded weights before computation [xtuner/v1/float8/fsdp_utils.py:123-140]().
*   **`WeightWithDynamicTilewiseFloat8CastTensor`**: Wrapper tensor managing dynamic FP8 casting for FSDP-sharded parameters [xtuner/v1/float8/fsdp_utils.py:28-75]().

### Triton Quantization and GEMM Kernels

High-performance Triton kernels accelerate quantization and execution:
*   **`per_tile_quant`**: Quantizes activation tensors into FP8 using 128x128 tiles [xtuner/v1/float8/float8_gmm_tile_wise.py:87-111]().
*   **`trans_per_block_quant_expand_128x`**: Transposes and quantizes MoE expert weights for grouped GEMM layout [xtuner/v1/float8/float8_gmm_tile_wise.py:100-105]().
*   **`m_grouped_gemm_bKmajor_kernel`**: Executes block-scaled grouped GEMM operations for MoE layers [xtuner/v1/ops/moe/cuda/triton_kernels/m_grouped_gemm_TMA_triton3_4.py:53-80]().

Sources:
- Float8 Handler: [xtuner/v1/float8/float8_handler.py:1-180]()
- FSDP Utilities: [xtuner/v1/float8/fsdp_utils.py:28-140]()
- GMM Tile-wise Operations: [xtuner/v1/float8/float8_gmm_tile_wise.py:42-155]()

---

## Advanced Optimizers

XTuner V1 supports advanced optimization algorithms to accelerate convergence and reduce optimizer memory footprints.

### Muon Optimizer

The **Muon** optimizer implements Newton-Schulz iterations for weight orthogonalization, targeting internal Transformer layers while retaining AdamW for embeddings and output heads [xtuner/v1/optim/muon.py:1-40]().

*   **Newton-Schulz Iteration**: Muon executes `zeropower_via_newtonschulz5` to orthogonalize weight updates, improving feature decorrelation [xtuner/v1/optim/muon.py:320-350](). Triton-accelerated Newton-Schulz kernels are provided via `newton_schulz_triton` [xtuner/v1/optim/newton_schulz_triton.py:1-60]().
*   **MoE Integration**: `MuonConfig` automatically isolates regular parameters from MoE expert parameters (e.g., `fused_w1w3`), applying specialized communication groups [xtuner/v1/config/optim.py:70-118]().
*   **Parameter Grouping**: Excludes 1D tensors, normalization parameters, `embed_tokens`, and `lm_head` from Muon, routing them to AdamW [xtuner/v1/config/optim.py:107-151]().
*   **Communication Strategies**: Supports distributed execution via strategies like `all_to_all`, `agrs`, and `subgroup_allgather` [tests/optim/test_muon.py:7-10]().

### SwapAdamW (Optimizer Offloading)

`SwapAdamW` offloads momentum and variance states to host CPU memory to save GPU VRAM [xtuner/v1/config/optim.py:56-64]().

*   **Mechanism**: Optimizer states are transferred from host to device during the optimization step, updated in place, and swapped back to host memory.
*   **Configuration**: Enabled by setting `swap_optimizer=True` in `AdamWConfig` [xtuner/v1/config/optim.py:35-35]().

### Optimizer and Gradient Utilities

**Optimizer Execution Mapping**
```mermaid
graph TD
    subgraph "Configuration Classes"
        AWC["AdamWConfig"]
        MC["MuonConfig"]
    end

    subgraph "Optimizer Classes"
        SAW["SwapAdamW"]
        M["Muon"]
        TAdamW["torch.optim.AdamW"]
    end

    subgraph "Utilities & Kernels"
        AU["adamw_update"]
        NS["zeropower_via_newtonschulz5"]
        DT["cal_total_norm"]
    end

    AWC -->|swap_optimizer=True| SAW
    AWC -->|default| TAdamW
    MC --> M
    SAW --> AU
    M --> NS
    M --> DT
    SAW --> DT
```
Sources: [xtuner/v1/config/optim.py:30-118](), [xtuner/v1/optim/muon.py:158-198]()

### Gradient Management

Gradient handling and clipping are managed through `OptimConfig` [xtuner/v1/config/optim.py:17-27]():
*   **`max_grad_norm`**: Defines the threshold for gradient clipping [xtuner/v1/config/optim.py:20-20]().
*   **`skip_grad_norm_threshold`**: Bypasses optimizer steps if the calculated gradient norm exceeds this threshold, avoiding numerical instability [xtuner/v1/config/optim.py:21-23]().
*   **`cal_total_norm`**: Computes global L2 gradient norms across sharded DTensor process groups [xtuner/v1/utils/dtensor.py:37-92]().

Sources:
- Muon Implementation: [xtuner/v1/optim/muon.py:1-198]()
- Optimizer Configurations: [xtuner/v1/config/optim.py:17-151]()
- Triton Newton-Schulz: [xtuner/v1/optim/newton_schulz_triton.py:1-167]()

---

# Page: Runtime Patches, Profiling, and Metrics

# Runtime Patches, Profiling, and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/checkpoint-engine.md](docs/design/checkpoint-engine.md)
- [tests/model/test_ep_load_metrics.py](tests/model/test_ep_load_metrics.py)
- [tests/model/test_fsdp_checkpoint.py](tests/model/test_fsdp_checkpoint.py)
- [tests/model/test_glm52_mtp_checkpoint_repro.py](tests/model/test_glm52_mtp_checkpoint_repro.py)
- [tests/model/test_recompute.py](tests/model/test_recompute.py)
- [tests/profiler/qwen35_text_compile_determ.py](tests/profiler/qwen35_text_compile_determ.py)
- [tests/profiler/qwen35_vl_determ.py](tests/profiler/qwen35_vl_determ.py)
- [tests/profiler/test_prober.py](tests/profiler/test_prober.py)
- [tests/rl/conftest.py](tests/rl/conftest.py)
- [tests/rl/test_prepare_train_data.py](tests/rl/test_prepare_train_data.py)
- [tests/rl/test_single_turn_agent_loop.py](tests/rl/test_single_turn_agent_loop.py)
- [tests/utils/test_activation_offload.py](tests/utils/test_activation_offload.py)
- [tests/utils/test_compile.py](tests/utils/test_compile.py)
- [tests/utils/test_dcp_async_port.py](tests/utils/test_dcp_async_port.py)
- [tests/utils/test_internal_metrics.py](tests/utils/test_internal_metrics.py)
- [xtuner/__init__.py](xtuner/__init__.py)
- [xtuner/_testing/utils.py](xtuner/_testing/utils.py)
- [xtuner/utils/fileio.py](xtuner/utils/fileio.py)
- [xtuner/v1/__init__.py](xtuner/v1/__init__.py)
- [xtuner/v1/float8/float8_ops.py](xtuner/v1/float8/float8_ops.py)
- [xtuner/v1/model/compose/base.py](xtuner/v1/model/compose/base.py)
- [xtuner/v1/model/utils/__init__.py](xtuner/v1/model/utils/__init__.py)
- [xtuner/v1/model/utils/checkpointing.py](xtuner/v1/model/utils/checkpointing.py)
- [xtuner/v1/ops/__init__.py](xtuner/v1/ops/__init__.py)
- [xtuner/v1/ops/attn_imp.py](xtuner/v1/ops/attn_imp.py)
- [xtuner/v1/ops/comm/__init__.py](xtuner/v1/ops/comm/__init__.py)
- [xtuner/v1/ops/comm/sequence_parallel.py](xtuner/v1/ops/comm/sequence_parallel.py)
- [xtuner/v1/patch/__init__.py](xtuner/v1/patch/__init__.py)
- [xtuner/v1/patch/dcp_async_port.py](xtuner/v1/patch/dcp_async_port.py)
- [xtuner/v1/patch/torch_dcp_planner.py](xtuner/v1/patch/torch_dcp_planner.py)
- [xtuner/v1/patch/torch_planner.py](xtuner/v1/patch/torch_planner.py)
- [xtuner/v1/patch/torch_shape_env_simplify_pt28.py](xtuner/v1/patch/torch_shape_env_simplify_pt28.py)
- [xtuner/v1/patch/xtuner_cache_planner.py](xtuner/v1/patch/xtuner_cache_planner.py)
- [xtuner/v1/profiler/__init__.py](xtuner/v1/profiler/__init__.py)
- [xtuner/v1/profiler/cuda_profile.py](xtuner/v1/profiler/cuda_profile.py)
- [xtuner/v1/profiler/npu_profile.py](xtuner/v1/profiler/npu_profile.py)
- [xtuner/v1/rl/trainer/controller.py](xtuner/v1/rl/trainer/controller.py)
- [xtuner/v1/rl/trainer/worker.py](xtuner/v1/rl/trainer/worker.py)
- [xtuner/v1/utils/__init__.py](xtuner/v1/utils/__init__.py)
- [xtuner/v1/utils/activation_offload.py](xtuner/v1/utils/activation_offload.py)
- [xtuner/v1/utils/internal_metrics.py](xtuner/v1/utils/internal_metrics.py)
- [xtuner/v1/utils/loader.py](xtuner/v1/utils/loader.py)
- [xtuner/v1/utils/misc.py](xtuner/v1/utils/misc.py)

</details>



## Purpose and Scope
This page documents the auxiliary runtime infrastructure in XTuner V1 (`xtuner/v1`), covering specialized runtime patches for PyTorch Distributed Checkpoint (DCP) and inductor shape-envs, performance profiling and debugging probers, internal telemetry via `InternalMetricsRecorder`, memory optimization strategies (activation offloading and recompute), and reproducibility control via strict deterministic execution modes.

---

## 1. Runtime Patches (`xtuner/v1/patch`)
The `xtuner/v1/patch` package addresses upstream compatibility issues, deep integration constraints with PyTorch DCP (Distributed Checkpoint), and JIT compiler stability across PyTorch versions.

### Distributed Checkpoint (DCP) Planners and Async Ports
- **`torch_dcp_planner.py` & `torch_planner.py`**: Provide customized state dict planners and coordination strategies for PyTorch DCP, ensuring correct sharding plan generation when loading and saving FSDP2/DTensor model weights across irregular device meshes.
- **`xtuner_cache_planner.py`**: Manages caching and state dict mapping optimization for checkpoint serialization.
- **`dcp_async_port.py`**: Implements asynchronous checkpoint serialization workflows (`[tests/utils/test_dcp_async_port.py]()`), enabling background saving of distributed checkpoints without blocking the training loop execution thread.

### Torch Shape-Env Simplification
- **`torch_shape_env_simplify_pt28.py`**: Intercepts PyTorch 2.8+ and `torch._dynamo` shape-env constraints. It simplifies symbolic shape expressions during compilation to prevent cache explosion and compilation stalls when handling variable sequence lengths or dynamic packing configurations in large language models.

```mermaid
graph TD
    subgraph "XTuner V1 Patch Layer"
        A["torch_dcp_planner.py"] -->|Customizes Sharding| B["PyTorch DCP Engine"]
        C["xtuner_cache_planner.py"] -->|Optimizes State Dict| B
        D["dcp_async_port.py"] -->|Offloads I/O| E["Async Checkpoint Storage"]
        F["torch_shape_env_simplify_pt28.py"] -->|Simplifies Expressions| G["torch._dynamo Shape-Env"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Runtime Patch Architecture (`xtuner/v1/patch/`) [xtuner/v1/patch/torch_dcp_planner.py]() [xtuner/v1/patch/torch_shape_env_simplify_pt28.py]() [xtuner/v1/patch/dcp_async_port.py]()*

Sources:
- `xtuner/v1/patch/torch_dcp_planner.py`
- `xtuner/v1/patch/torch_shape_env_simplify_pt28.py`
- `xtuner/v1/patch/dcp_async_port.py`
- `xtuner/v1/patch/xtuner_cache_planner.py`
- `xtuner/v1/patch/torch_planner.py`

---

## 2. Profiling, Probing, and Telemetry (`InternalMetricsRecorder`)

### Profiling and Prober
The profiler module (`xtuner/v1/profiler/`) supplies low-level CUDA and NPU profiling utilities (`cuda_profile.py`, `npu_profile.py`) that hook into execution streams to capture performance bottlenecks, kernel durations, and memory allocation high-water marks during training steps.

### Internal Metrics Telemetry
The `InternalMetricsRecorder` class (`xtuner/v1/utils/internal_metrics.py`) collects deep internal diagnostic telemetry from model layers at configurable intervals without breaking the autograd graph:

- **Weight Statistics**: Monitors weight Root Mean Square (`weight_rms`), minimum, and maximum values across layers (`[xtuner/v1/utils/internal_metrics.py:139-180]()`).
- **Attention Diagnostics**: Captures maximum Log-Sum-Exp (`attn_max_lse`) or raw attention logits (`attn_max_logits`) from attention modules (`MultiHeadAttention`, `MultiLatentAttention`).
- **Mixture of Experts (MoE) Telemetry**: Tracks router logits maximum/mean (`router_logits_max`, `router_logits_mean`), token drop ratios (`drop_ratio`), and expert load-balancing constraint violations (`maxvio`).

```mermaid
graph TD
    subgraph "Model Layers"
        H1["DenseDecoderLayer / MoEDecoderLayer"]
        H2["MultiHeadAttention / MultiLatentAttention"]
        H3["MoE Router"]
    end

    subgraph "Telemetry Pipeline"
        R["InternalMetricsRecorder"] -->|calculate_module_weight_rms| H1
        R -->|monitor_attn_logits_stats| H2
        R -->|monitor_moe_router_logits_stats| H3
        R -->|Aggregates Dict| M["InternalMetrics TypedDict"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Internal Metrics Telemetry Dataflow (`xtuner/v1/utils/internal_metrics.py`) [xtuner/v1/utils/internal_metrics.py:80-136]()*

Sources:
- `xtuner/v1/utils/internal_metrics.py`
- `xtuner/v1/profiler/cuda_profile.py`
- `xtuner/v1/profiler/npu_profile.py`

---

## 3. Activation Offloading and Recompute

### Activation Offloading (`xtuner/v1/utils/activation_offload.py`)
To fit ultra-long sequence contexts or massive model states within limited accelerator memory, XTuner provides asynchronous activation offloading:
- **`SwapTensor`**: Manages individual activation tensors or storage slices (`[xtuner/v1/utils/activation_offload.py:64-167]()`). It coordinates device-to-host (`launch_d2h`) copies into pinned CPU memory buffers and host-to-device (`launch_h2d`, `prefetch_launch_h2d`) restoration.
- **Stream Overlap**: Offload and prefetch operations execute on dedicated CUDA/NPU streams, overlapping memory transfer overhead with compute execution.

### Activation Checkpointing and Recompute (`xtuner/v1/model/utils/checkpointing.py`)
- **`apply_activation_checkpointing`**: Wraps PyTorch modules in reentrant activation checkpointing combined with FSDP wrapping (`[xtuner/v1/model/utils/checkpointing.py:75-103]()`). It utilizes PyTree flattening to support structured positional/keyword inputs and nested model outputs.
- **`reuse_during_recompute`**: Caches no-grad subsidiary call outputs during the initial forward pass and replays them during backward recomputation to avoid redundant duplicate evaluations (`[xtuner/v1/model/utils/checkpointing.py:51-73]()`).

```mermaid
graph TD
    subgraph "Forward Pass"
        F1["Module Forward"] -->|Saves Non-Grad Outputs| F2["_ActivationCheckpointFrame"]
        F1 -->|Offloads Selected Tensors| F3["SwapTensor (CPU Pinned Memory)"]
    end

    subgraph "Backward Recompute"
        B1["Recompute Triggered"] -->|Restores Tensors via H2D Stream| F3
        B1 -->|Replays Cached Outputs| F2
        B1 -->|Computes Gradients| B2["Backward Graph"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Activation Offloading & Recompute Lifecycle [xtuner/v1/utils/activation_offload.py:84-158]() [xtuner/v1/model/utils/checkpointing.py:33-72]()*

Sources:
- `xtuner/v1/utils/activation_offload.py`
- `xtuner/v1/model/utils/checkpointing.py`

---

## 4. Deterministic Mode and Reproducibility
When `XTUNER_DETERMINISTIC=true` is set, XTuner invokes `set_deterministic()` (`[xtuner/v1/utils/misc.py:30-59]().`) to guarantee bitwise reproducibility across training runs:

1. **Environment Variables**: Sets `CUBLAS_WORKSPACE_CONFIG=":16:8"`, `TORCHINDUCTOR_DYNAMIC_SCALE_RBLOCK="0"`, and `TORCHINDUCTOR_COMPILE_THREADS="1"`.
2. **Inductor Configuration**: Disables dynamic reduction block scaling in `torch._inductor.config` to enforce consistent floating-point summation orders.
3. **PyTorch Determinism**: Enables `torch.use_deterministic_algorithms(True, warn_only=True)`.
4. **Triton Heuristics Patch**: Monkey-patches `triton_heuristics._reduction_configs` to restrict reduction config candidates to a single deterministic option.

Sources:
- `xtuner/v1/utils/misc.py`

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/v1/config/sft_qwen3p5.py](examples/v1/config/sft_qwen3p5.py)
- [examples/v1/scripts/run_sft.sh](examples/v1/scripts/run_sft.sh)
- [tests/conftest.py](tests/conftest.py)
- [tests/datasets/test_openai_tokenize_fn.py](tests/datasets/test_openai_tokenize_fn.py)
- [tests/datasets/test_openai_tokenize_fn_empty.py](tests/datasets/test_openai_tokenize_fn_empty.py)
- [tests/datasets/test_qwen35_vl_tokenize_fn.py](tests/datasets/test_qwen35_vl_tokenize_fn.py)
- [tests/datasets/test_qwen3_vl_tokenize_fn.py](tests/datasets/test_qwen3_vl_tokenize_fn.py)
- [tests/loss/test_ce_loss.py](tests/loss/test_ce_loss.py)
- [tests/model/test_qwen3_5.py](tests/model/test_qwen3_5.py)
- [tests/model/test_qwen3_5_dense.py](tests/model/test_qwen3_5_dense.py)
- [tests/model/test_qwen3_tile_embedding.py](tests/model/test_qwen3_tile_embedding.py)
- [xtuner/_testing/patch_rollout_config.py](xtuner/_testing/patch_rollout_config.py)
- [xtuner/_testing/testcase.py](xtuner/_testing/testcase.py)
- [xtuner/v1/data_proto/messages/qwen35_chat.py](xtuner/v1/data_proto/messages/qwen35_chat.py)
- [xtuner/v1/loss/utils.py](xtuner/v1/loss/utils.py)
- [xtuner/v1/utils/test_utils.py](xtuner/v1/utils/test_utils.py)

</details>



This document provides a high-level overview of XTuner's testing infrastructure, test organization, and developer workflows. It covers testing strategies for Mixture-of-Experts (MoE) models, distributed training under FSDP, Float8 quantization, and checkpoint resume validation. 

For deep technical details on test suites and execution, see [Unit and Integration Tests](#8.1). For details on automated CI/CD pipelines and regression autotests, see [CI/CD and Autotest Framework](#8.2). For background on training architectures, refer to [Training Infrastructure](#2.1) and [Distributed Training and Parallelism](#2.4).

## Test Organization

XTuner's test suite is organized into modular directories under `tests/` that map directly to core system components:

| Test Category | Location | Purpose |
|--------------|----------|---------|
| **Engine Tests** | `tests/engine/` | Validate `TrainEngine` orchestration under MoE, Float8, and FSDP configurations. |
| **Model Tests** | `tests/model/` | Verify model architectures and distributed parity (e.g., `test_qwen3_5.py`, `test_qwen3_tile_embedding.py`). |
| **Trainer Tests** | `tests/train/` | Check `Trainer` loop coordination, checkpointing, and resume logic. |
| **RL Tests** | `tests/rl/` | Test reinforcement learning workflows, async rollout strategies, and replay buffers. |
| **Autotest Suite** | `autotest/` | Regression validation executed via `clusterx` against tracker baselines. |
| **Operator Tests** | `tests/ops/` | Validate specialized hardware kernels such as `k_grouped_gemm_fp8`. |

For details on local test execution and specific subdirectories, see [Unit and Integration Tests](#8.1).

Title: XTuner Test Suite Mapping to Code Entities
```mermaid
graph TB
    subgraph "Test Suite Directory Space"
        EngineDir["tests/engine/"]
        ModelDir["tests/model/"]
        TrainerDir["tests/train/"]
        RLDir["tests/rl/"]
        OpsDir["tests/ops/"]
    end

    subgraph "Code Entity Space"
        TrainEngine["TrainEngine<br/>(xtuner/v1/engine/train_engine.py)"]
        BaseModel["BaseModel<br/>(xtuner/v1/model/base.py)"]
        Trainer["Trainer<br/>(xtuner/v1/train/trainer.py)"]
        RLColocateTrainer["RLColocateTrainer<br/>(xtuner/v1/train/rl_trainer.py)"]
        GroupedGEMMOps["k_grouped_gemm_fp8<br/>(xtuner/v1/ops/)"]
    end

    EngineDir --> TrainEngine
    ModelDir --> BaseModel
    TrainerDir --> Trainer
    RLDir --> RLColocateTrainer
    OpsDir --> GroupedGEMMOps
```

Sources: [tests/ops/test_k_grouped_gemm_fp8.py:1-10](), [xtuner/v1/engine/train_engine.py:1-15](), [xtuner/v1/model/base.py:1-12]()

## Testing Infrastructure and Base Classes

XTuner provides dedicated base test classes and lightweight mocks to support deterministic distributed execution and fast unit testing without heavy hardware overhead.

* **`DeterministicDDPTestCase`**: Defined in `xtuner._testing`, this base class handles multi-process group initialization, full determinism seeding, and signal-based stack trace dumping for distributed model parity tests [xtuner/_testing/testcase.py:18-42]().
* **`DistributedTestBase`**: Utilized for standard distributed integration tests across multiple ranks [tests/model/test_qwen3_tile_embedding.py:6-34]().
* **`FakeEngine`**: A lightweight mock used in trainer unit tests to simulate `train_step()`, `save_hf()`, and `save_dcp()` without instantiating full model weights.
* **Shared Memory Utilities**: `SharedMemory` wrappers ensure safe cross-process data synchronization during parallel dataset loading tests [xtuner/v1/utils/misc.py:66-80]().

Title: Testing Base Classes and Execution Flow
```mermaid
graph TD
    subgraph "Testing Infrastructure Space"
        DetCase["DeterministicDDPTestCase<br/>(xtuner._testing.testcase)"]
        DistBase["DistributedTestBase<br/>(torch.testing)"]
        FakeEng["FakeEngine<br/>(tests/train/test_trainer.py)"]
    end

    subgraph "Runtime Execution"
        InitPG["create_pg(device)<br/>(xtuner/_testing/testcase.py)"]
        RunFunc["run_func(test_name)<br/>(xtuner/_testing/testcase.py)"]
        TrainStep["train_step()<br/>(xtuner/v1/engine/train_engine.py)"]
    end

    DetCase --> InitPG
    InitPG --> RunFunc
    DistBase --> RunFunc
    FakeEng --> TrainStep
```

Sources: [xtuner/_testing/testcase.py:18-43](), [tests/model/test_qwen3_tile_embedding.py:34-55]()

## Key Test Scenarios

### MoE and Parallelism Verification
Mixture-of-Experts and tensor/expert parallelism configurations are verified under stringent test suites:
* **Expert Parallelism (EP)**: Validates correct routing and all-to-all communications across varying `ep_size` and `tp_size` topologies [autotest/config-npu.yaml:56-71]().
* **Bitwise Parity**: Ensures numerical alignment with HuggingFace baselines using `XTUNER_DETERMINISTIC=true` and custom Triton reduction heuristics [tests/model/test_qwen3_5_dense.py:30-40](), [xtuner/v1/utils/misc.py:30-58]().

### Reinforcement Learning (RL) Tests
RL pipelines are validated for stability across distributed controller-worker architectures:
* **Inference Backend Integration**: Tests `lmdeploy` and `vllm` rollout engines within the `RLColocateTrainer` loop [autotest/config.yaml:30-35]().
* **Metric Bounds**: Asserts that policy rewards and generation metrics remain within established statistical thresholds [autotest/config.yaml:55-58]().

### Memory Profiling and Checkpoint Resume
* **Gradient Leak Detection**: The `detect_memory_upward_gradient` utility monitors memory consumption blocks to flag persistent upward drift during long-running training loops [autotest/utils/check_metric.py:181-200]().
* **Auto-Resume Logic**: Validates that trainers correctly discover the latest experiment directory and parse metadata files (e.g., `.xtuner_rl_colocate_trainer`) via `update_meta.py` to seamlessly continue training [autotest/utils/update_meta.py:9-29]().

For further details on CI/CD execution pipelines and automated test regression reporting, see [CI/CD and Autotest Framework](#8.2).

Sources: [autotest/config.yaml:30-58](), [autotest/utils/update_meta.py:9-29](), [tests/model/test_qwen3_5_dense.py:30-40]()

---

# Page: Unit and Integration Tests

# Unit and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/check-hf-config-save/SKILL.md](.claude/skills/check-hf-config-save/SKILL.md)
- [.claude/skills/check-hf-config-save/agents/openai.yaml](.claude/skills/check-hf-config-save/agents/openai.yaml)
- [ci/config/qwen3_moe_30BA3.py](ci/config/qwen3_moe_30BA3.py)
- [ci/scripts/test_sft_dense_trainer.py](ci/scripts/test_sft_dense_trainer.py)
- [ci/scripts/test_sft_trainer_235B.py](ci/scripts/test_sft_trainer_235B.py)
- [ci/scripts/test_sft_trainer_intralayer.py](ci/scripts/test_sft_trainer_intralayer.py)
- [ci/scripts/test_vlm_sft_trainer.py](ci/scripts/test_vlm_sft_trainer.py)
- [examples/v1/config/sft_qwen3p5.py](examples/v1/config/sft_qwen3p5.py)
- [examples/v1/scripts/run_sft.sh](examples/v1/scripts/run_sft.sh)
- [tests/conftest.py](tests/conftest.py)
- [tests/datasets/test_openai_tokenize_fn.py](tests/datasets/test_openai_tokenize_fn.py)
- [tests/datasets/test_openai_tokenize_fn_empty.py](tests/datasets/test_openai_tokenize_fn_empty.py)
- [tests/datasets/test_qwen35_vl_tokenize_fn.py](tests/datasets/test_qwen35_vl_tokenize_fn.py)
- [tests/datasets/test_qwen3_vl_tokenize_fn.py](tests/datasets/test_qwen3_vl_tokenize_fn.py)
- [tests/engine/test_glm52_moe_train_engine.py](tests/engine/test_glm52_moe_train_engine.py)
- [tests/loss/test_ce_loss.py](tests/loss/test_ce_loss.py)
- [tests/model/test_glm52_moe.py](tests/model/test_glm52_moe.py)
- [tests/model/test_gpt_oss_moe.py](tests/model/test_gpt_oss_moe.py)
- [tests/model/test_intern_s1.py](tests/model/test_intern_s1.py)
- [tests/model/test_qwen3_5.py](tests/model/test_qwen3_5.py)
- [tests/model/test_qwen3_5_dense.py](tests/model/test_qwen3_5_dense.py)
- [tests/model/test_qwen3_dense.py](tests/model/test_qwen3_dense.py)
- [tests/model/test_qwen3_moe.py](tests/model/test_qwen3_moe.py)
- [tests/model/test_qwen3_tile_embedding.py](tests/model/test_qwen3_tile_embedding.py)
- [tests/model/test_qwen3_vl.py](tests/model/test_qwen3_vl.py)
- [tests/module/test_dense_decoder_layer.py](tests/module/test_dense_decoder_layer.py)
- [tests/utils/test_hf_config.py](tests/utils/test_hf_config.py)
- [xtuner/_testing/__init__.py](xtuner/_testing/__init__.py)
- [xtuner/_testing/hf_config.py](xtuner/_testing/hf_config.py)
- [xtuner/_testing/patch_rollout_config.py](xtuner/_testing/patch_rollout_config.py)
- [xtuner/_testing/testcase.py](xtuner/_testing/testcase.py)
- [xtuner/v1/data_proto/messages/qwen35_chat.py](xtuner/v1/data_proto/messages/qwen35_chat.py)
- [xtuner/v1/loss/utils.py](xtuner/v1/loss/utils.py)
- [xtuner/v1/model/moe/gpt_oss.py](xtuner/v1/model/moe/gpt_oss.py)
- [xtuner/v1/model/moe/qwen3_5_text.py](xtuner/v1/model/moe/qwen3_5_text.py)
- [xtuner/v1/model/moe/qwen3vl_text.py](xtuner/v1/model/moe/qwen3vl_text.py)
- [xtuner/v1/utils/test_utils.py](xtuner/v1/utils/test_utils.py)

</details>



The XTuner test suite is designed to ensure the correctness of model architectures, data processing pipelines, and distributed training mechanics. The tests are primarily located in the `tests/` directory and leverage `pytest` along with custom testing utilities to validate outputs against reference implementations (e.g., HuggingFace Transformers).

## Test Infrastructure and Utilities

XTuner provides specialized testing classes to handle the complexities of distributed training and model patching.

*   **DeterministicDDPTestCase**: A base class used for tests requiring Distributed Data Parallel (DDP) or FSDP. It ensures reproducible behavior during distributed execution by enabling full determinism [xtuner/_testing/testcase.py:18-27](). It provides the `_check_loss_curve` utility to validate loss convergence against reference tensors using cosine similarity and relative error checks [xtuner/_testing/testcase.py:79-99]().
*   **Patching Utilities**: The suite includes functions like `patch_hf_rms_norm` and `patch_hf_rope` to replace HuggingFace (HF) components with XTuner's optimized versions (like Triton-based kernels) within HF model instances. This isolates architectural differences from numerical precision issues during parity tests [tests/model/test_qwen3_moe.py:62-62]().
*   **Materialization Helpers**: For large models, `materialize_submodule` allows loading specific layers from a checkpoint onto the GPU while keeping the rest of the model on the `meta` device, enabling bitwise parity checks without full model instantiation [xtuner/_testing/testcase.py:165-172]().
*   **patch_rollout_config.py**: A utility used in RL tests to mock or adjust rollout configurations for Ray-based testing [xtuner/_testing/patch_rollout_config.py:1-10]().

### Data Flow: Model Validation
The following diagram illustrates how XTuner validates its model implementations against HuggingFace references.

**Model Accuracy Validation Flow**
```mermaid
graph TD
    subgraph "HuggingFace_Reference_Space"
        HF_M["AutoModelForCausalLM.from_pretrained"]
        HF_P["patch_hf_rms_norm"]
        HF_O["HF_Forward_Pass"]
    end

    subgraph "XTuner_Entity_Space"
        XT_C["get_model_config_from_hf"]
        XT_M["XTunerBaseModelConfig.build"]
        XT_L["BaseModel.from_hf"]
        XT_O["BaseModel.forward"]
    end

    HF_M --> HF_P
    HF_P --> HF_O
    XT_C --> XT_M
    XT_M --> XT_L
    XT_L --> XT_O
    
    HF_O -- "expected_loss" --> CMP["DeterministicDDPTestCase._check_loss_curve"]
    XT_O -- "loss" --> CMP
```
Sources: [tests/model/test_qwen3_moe.py:53-114](), [xtuner/_testing/testcase.py:79-99]()

---

## Model Tests

Model tests validate forward pass accuracy, loss computation, and weight loading for various architectures.

### MoE Models (Qwen3, GPT-OSS)
Tests for Mixture-of-Experts (MoE) models verify the integration of routers and dispatchers.
*   **test_qwen3_moe_run**: Validates the `Qwen3MoE` forward pass against HF. It tests different dispatchers (`all2all`, `deepep`) and loss modes (`eager`, `chunk`) [tests/model/test_qwen3_moe.py:38-50]().
*   **test_fsdp_accuracy**: Ensures that when a model is sharded using `fully_shard()`, the loss remains consistent with the non-sharded reference [tests/model/test_qwen3_moe.py:129-180]().
*   **test_gpt_oss_run**: Validates the `GptOss` architecture, including its expert routing logic and FSDP integration [tests/model/test_gpt_oss_moe.py:45-96]().

### Multimodal Models (InternS1, Qwen3-VL, Qwen3.5)
Multimodal tests verify the processing of images and videos alongside text using the `SequenceContext` protocol.
*   **test_qwen3_vl**: Validates vision-language processing, including MRoPE and visual token handling for both image and video inputs [tests/model/test_qwen3_vl.py:32-82]().
*   **test_qwen3_5_vl**: Specifically tests the Qwen3.5-VL MoE architecture, ensuring correct handling of `pixel_values`, `image_grid_thw`, and `position_ids` [tests/model/test_qwen3_5.py:72-120]().
*   **test_vision_tower_bitwise_parity**: A specialized test for Qwen3.5-VL that compares the XTuner vision tower (patch embed + blocks + merger) against HF bitwise, using `XTUNER_HF_IMPL` to force eager execution [tests/model/test_qwen3_5_dense.py:116-125]().
*   **test_tie_embedding**: Ensures that `embed_tokens` and `lm_head` weights remain tied after optimizer steps in models like Qwen3-Dense [tests/model/test_qwen3_tile_embedding.py:42-95]().

Sources: [tests/model/test_qwen3_moe.py:33-180](), [tests/model/test_qwen3_5.py:35-120](), [tests/model/test_qwen3_5_dense.py:30-135](), [tests/model/test_qwen3_vl.py:27-116]()

---

## Engine and Training Tests

These tests focus on the `TrainEngine` and `Trainer` mechanics, including Float8 (FP8) training and Sequence Parallelism.

### Dense and MoE Engine Tests
*   **test_dense_engine_train**: Validates the `TrainEngine` for dense models, checking loss curves and weight updates [tests/model/test_qwen3_tile_embedding.py:51-92]().
*   **test_vlm_sft_trainer**: A high-level integration test that runs a trainer with `InternS1MiniConfig` across multiple sequence parallelism (SP) sizes and validates metrics like `reduced_llm_loss`, `grad_norm`, and `exp_tgs` against historical baselines [ci/scripts/test_vlm_sft_trainer.py:273-305]().

### Float8 Training
*   **Float8 Accuracy**: Tests validate FP8 training using `ScalingGranularity` (TILEWISE vs TENSORWISE). These ensure numeric drift is within acceptable bounds by comparing XTuner's FP8 engine output against reference bfloat16 tensors.

### Dataset and Tokenization Tests
*   **test_qwen3vl_tool_template**: Validates that the `Qwen3VLTokenizeFn` correctly applies chat templates for tool-calling scenarios, matching HF's `apply_chat_template` output [tests/datasets/test_qwen3_vl_tokenize_fn.py:23-91]().
*   **test_qwen3_vl_sft_multi_image**: Ensures that multimodal data (images and videos) are correctly tokenized into `input_ids`, `pixel_values`, and `image_grid_thw` [tests/datasets/test_qwen3_vl_tokenize_fn.py:135-150]().

Sources: [ci/scripts/test_vlm_sft_trainer.py:269-375](), [tests/datasets/test_qwen3_vl_tokenize_fn.py:14-142](), [tests/model/test_qwen3_tile_embedding.py:34-102]()

---

## Ray-based RL Tests

The RL test suite validates the interaction between the `RLTrainer` and Ray actors.

**RL Training Entity Mapping**
```mermaid
graph LR
    subgraph "Ray_Runtime"
        RT["RLTrainer.fit"]
        RC["RolloutController.generate"]
        DF["DataFlow.process"]
        RB["ReplayBuffer.append"]
    end

    subgraph "Data_Protocol"
        SC["SequenceContext"]
        LC["BaseLossContext"]
    end

    RT --> RC
    RC --> SC
    SC --> DF
    DF --> RB
    RB --> LC
    LC --> RT
```

*   **RL Integration**: Validates the end-to-end RL loop, including rollout generation via `RolloutController`, reward computation via judgers, and policy updates using estimators like GRPO or DAPO.

Sources: [xtuner/_testing/patch_rollout_config.py:1-10]()

---

## Running Tests Locally

Tests can be executed using `pytest`. Many require environment variables pointing to local model weights or dataset paths.

### Execution Commands
```bash
# Run Qwen3 MoE parity tests
export QWEN3_MOE_PATH="/path/to/qwen3-moe"
pytest tests/model/test_qwen3_moe.py

# Run Qwen3.5 VL tokenization tests
export QWEN3_VL_MOE_PATH="/path/to/qwen3.5-vl-moe"
pytest tests/datasets/test_qwen3_vl_tokenize_fn.py
```

### Validation Logic
1.  **Engine Setup**: A `TrainEngine` is built using `ModelConfig`, `OptimConfig`, and `FSDPConfig` [tests/model/test_qwen3_tile_embedding.py:51-53]().
2.  **Data Preparation**: `SequenceContext` is initialized from input IDs and multimodal tensors [tests/model/test_qwen3_tile_embedding.py:77-80]().
3.  **Step Execution**: `engine.train_step` computes loss, followed by gradient clipping and optimizer updates [tests/model/test_qwen3_tile_embedding.py:88-91]().
4.  **Parity Check**: Results are compared against reference tensors using `assert_verbose_allclose` or `_check_loss_curve` [xtuner/v1/utils/test_utils.py:14-27](), [xtuner/_testing/testcase.py:79-85]().

Sources: [tests/model/test_qwen3_tile_embedding.py:34-102](), [xtuner/_testing/testcase.py:79-99]()

---

# Page: CI/CD and Autotest Framework

# CI/CD and Autotest Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/CLAUDE.md](.claude/CLAUDE.md)
- [.codex/AGENTS.md](.codex/AGENTS.md)
- [.github/edit-issue-labels.sh](.github/edit-issue-labels.sh)
- [.github/gh.sh](.github/gh.sh)
- [.github/scripts/prepare-claude-review-inputs.sh](.github/scripts/prepare-claude-review-inputs.sh)
- [.github/workflows/claude-general.yml](.github/workflows/claude-general.yml)
- [.github/workflows/claude-issue-label.yaml](.github/workflows/claude-issue-label.yaml)
- [.github/workflows/docker-inner.yml](.github/workflows/docker-inner.yml)
- [.github/workflows/ete_test_gpu.yaml](.github/workflows/ete_test_gpu.yaml)
- [.github/workflows/ete_test_npu.yaml](.github/workflows/ete_test_npu.yaml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/unit_test.yaml](.github/workflows/unit_test.yaml)
- [.github/workflows/weekly_ete_test.yaml](.github/workflows/weekly_ete_test.yaml)
- [Dockerfile](Dockerfile)
- [autotest/cluster/clusterx.py](autotest/cluster/clusterx.py)
- [autotest/config-npu.yaml](autotest/config-npu.yaml)
- [autotest/config.yaml](autotest/config.yaml)
- [autotest/config/glm5p2_30B.py](autotest/config/glm5p2_30B.py)
- [autotest/config/glm5p2_30B_ep2_resume.py](autotest/config/glm5p2_30B_ep2_resume.py)
- [autotest/config/glm5p2_30B_ep8_sp2_tp2.py](autotest/config/glm5p2_30B_ep8_sp2_tp2.py)
- [autotest/config/glm5p2_30B_mtp_fp8.py](autotest/config/glm5p2_30B_mtp_fp8.py)
- [autotest/config/glm5p2_30B_sp2.py](autotest/config/glm5p2_30B_sp2.py)
- [autotest/config/gptoss.py](autotest/config/gptoss.py)
- [autotest/config/npu_rl_qwen3_30B_grpo_vllm.py](autotest/config/npu_rl_qwen3_30B_grpo_vllm.py)
- [autotest/config/qwen3_5_35B_sft_vl.py](autotest/config/qwen3_5_35B_sft_vl.py)
- [autotest/config/qwen3_5_fp8.py](autotest/config/qwen3_5_fp8.py)
- [autotest/config/qwen3_5_moe_30BA3_sp4.py](autotest/config/qwen3_5_moe_30BA3_sp4.py)
- [autotest/config/qwen3_5_moe_30BA3_tp2.py](autotest/config/qwen3_5_moe_30BA3_tp2.py)
- [autotest/config/qwen3_5_recompute.py](autotest/config/qwen3_5_recompute.py)
- [autotest/config/qwen3_sft_cache.py](autotest/config/qwen3_sft_cache.py)
- [autotest/config/qwen3_vl_8B_dense.py](autotest/config/qwen3_vl_8B_dense.py)
- [autotest/config/rl_glm5p2_fp8_mtp4_resume.py](autotest/config/rl_glm5p2_fp8_mtp4_resume.py)
- [autotest/config/rl_interns2_preview_dapo.py](autotest/config/rl_interns2_preview_dapo.py)
- [autotest/config/rl_interns2_preview_vl_dapo.py](autotest/config/rl_interns2_preview_vl_dapo.py)
- [autotest/config/rl_interns2_preview_vl_dapo_ep2_resume.py](autotest/config/rl_interns2_preview_vl_dapo_ep2_resume.py)
- [autotest/config/rl_interns2_preview_vl_grpo.py](autotest/config/rl_interns2_preview_vl_grpo.py)
- [autotest/config/rl_qwen3_gsm8k_grpo.py](autotest/config/rl_qwen3_gsm8k_grpo.py)
- [autotest/config/rl_qwen3_vl_geometry3k_grpo.py](autotest/config/rl_qwen3_vl_geometry3k_grpo.py)
- [autotest/config/rl_qwen3p5_35B_dapo.py](autotest/config/rl_qwen3p5_35B_dapo.py)
- [autotest/config/rl_qwen3p5_35B_grpo_sp4.py](autotest/config/rl_qwen3p5_35B_grpo_sp4.py)
- [autotest/config/rl_qwen3p5_vl_35B_dapo.py](autotest/config/rl_qwen3p5_vl_35B_dapo.py)
- [autotest/config/rl_qwen3p5_vl_35B_dapo_ep2_resume.py](autotest/config/rl_qwen3p5_vl_35B_dapo_ep2_resume.py)
- [autotest/config/rl_qwen3p5_vl_35B_grpo.py](autotest/config/rl_qwen3p5_vl_35B_grpo.py)
- [autotest/config/rl_qwen3p5_vl_35B_mtp_ep.py](autotest/config/rl_qwen3p5_vl_35B_mtp_ep.py)
- [autotest/module/train.py](autotest/module/train.py)
- [autotest/test_all.py](autotest/test_all.py)
- [autotest/utils/check_metric.py](autotest/utils/check_metric.py)
- [autotest/utils/ci_run_rl.sh](autotest/utils/ci_run_rl.sh)
- [autotest/utils/common_utils.py](autotest/utils/common_utils.py)
- [autotest/utils/metric_report.py](autotest/utils/metric_report.py)
- [autotest/utils/update_meta.py](autotest/utils/update_meta.py)
- [ci/scripts/CI_ENV.sh](ci/scripts/CI_ENV.sh)
- [image_build.sh](image_build.sh)
- [pyproject.toml](pyproject.toml)
- [tests/autotest/test_common_utils.py](tests/autotest/test_common_utils.py)
- [tests/model/test_model_config.py](tests/model/test_model_config.py)
- [tests/module/test_rope.py](tests/module/test_rope.py)
- [tests/ops/test_cute_dsl_indexer_topk.py](tests/ops/test_cute_dsl_indexer_topk.py)
- [xtuner/v1/model/__init__.py](xtuner/v1/model/__init__.py)
- [xtuner/v1/model/dense/qwen2.py](xtuner/v1/model/dense/qwen2.py)
- [xtuner/v1/model/dense/qwen3.py](xtuner/v1/model/dense/qwen3.py)
- [xtuner/v1/model/moe/deepseek_v3.py](xtuner/v1/model/moe/deepseek_v3.py)
- [xtuner/v1/model/moe/qwen3.py](xtuner/v1/model/moe/qwen3.py)
- [xtuner/v1/module/rope/rope.py](xtuner/v1/module/rope/rope.py)
- [xtuner/v1/ops/sparse_mla/cute_dsl_indexer_topk.py](xtuner/v1/ops/sparse_mla/cute_dsl_indexer_topk.py)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) infrastructure and the Autotest regression system used in XTuner. The system ensures code quality through automated linting, unit testing, and large-scale regression testing on GPU and NPU clusters, including metric validation against established baselines, memory leak detection, resume testing, and AI-assisted code review.

## System Overview

The XTuner CI/CD pipeline is primarily hosted on GitHub Actions, with job execution distributed across local runners, remote GPU clusters, and NPU (Huawei Ascend) clusters.

### CI/CD Pipeline Architecture

The pipeline is divided into four main tiers:
1.  **Code Quality & Unit Tests**: Fast-running checks triggered on every Pull Request (PR) to verify core logic and style.
2.  **End-to-End (E2E) Autotest**: Complex training and inference regression tests executed on clusters via `clusterx`.
3.  **Hardware-Specific Validation**: Dedicated workflows for GPU (`ete_test_gpu.yaml`) and NPU (`ete_test_npu.yaml`).
4.  **AI-Assisted Review**: Automated code analysis using Claude AI.

### Data Flow Diagram: CI/CD Execution

```mermaid
graph TD
    "GitHub_Event"["GitHub Event (Push/PR/Schedule)"] --> "Unit_Test_Workflow"[".github/workflows/unit_test.yaml"]
    "GitHub_Event" --> "E2E_GPU_Workflow"["ete_test_gpu.yaml"]
    "GitHub_Event" --> "E2E_NPU_Workflow"["ete_test_npu.yaml"]
    "GitHub_Event" --> "Claude_Review_Workflow"[".github/workflows/claude-general.yml"]

    subgraph "Quality Gate"
        "Unit_Test_Workflow" --> "Detect_Changes"["detect_changes"]
        "Detect_Changes" --> "Lint_Job"["lint (Ruff/pre-commit)"]
        "Lint_Job" --> "Pytest_Unit"["pytest tests/"]
    end

    subgraph "Cluster Execution"
        "E2E_GPU_Workflow" --> "ClusterX_Submit"["clusterx submission target"]
        "ClusterX_Submit" --> "GPU_Cluster"["GPU Cluster (Slurm/H-Cluster)"]
        "GPU_Cluster" --> "SFT_RL_Logic"["Train.get_cmd()"]
        "SFT_RL_Logic" --> "Output_Metrics"["tracker.jsonl"]
    end

    subgraph "Validation"
        "Output_Metrics" --> "Train_Validate"["Train.validate()"]
        "Train_Validate" --> "Check_Metric"["check_metric.py"]
        "Check_Metric" --> "Baseline_Compare"["Compare vs Baseline tracker.jsonl"]
    end
```
Sources: [.github/workflows/unit_test.yaml:1-103](), [autotest/module/train.py:13-121](), [autotest/utils/check_metric.py:82-111]()

---

## GitHub Actions Workflows

### 1. Unit Testing and Linting
The `unit_test` workflow handles static analysis and core logic verification.
-   **Change Detection**: The `detect_changes` job determines if only RL-related files (`tests/rl/*`, `xtuner/v1/rl/*`) were modified to optimize the test scope [.github/workflows/unit_test.yaml:24-57]().
-   **Linting**: Uses `pre-commit` to run style checks (Ruff) across the codebase [.github/workflows/unit_test.yaml:58-80]().
-   **Unit Tests**: Executes `ci/scripts/xtuner_unittest.py` within a Docker container image on a cluster runner [.github/workflows/unit_test.yaml:81-103]().

### 2. End-to-End (E2E) Workflows
XTuner maintains separate workflows for different hardware backends:
-   **GPU E2E**: `ete_test_gpu.yaml` triggers regressions on NVIDIA clusters using the configuration in `autotest/config.yaml` [autotest/config.yaml:1-72]().
-   **NPU E2E**: `ete_test_npu.yaml` handles Huawei Ascend testing using `autotest/config-npu.yaml`, including environment variables like `TORCH_NPU_USE_HCCL=1` [autotest/config-npu.yaml:1-55]().
-   **Docker Build**: `docker-inner.yml` manages internal image construction using `Dockerfile` and `image_build.sh`, configuring dependencies like Flash Attention, DeepEP, and DeepGEMM [Dockerfile:1-195](), [image_build.sh:1-61]().

### 3. Claude AI Integration
XTuner utilizes Claude AI for automated PR reviews and issue management.
-   **PR Review**: Triggered by `@claude review`. It uses a specialized analysis phase (up to 34 turns) to inspect diffs and discussion context before summarizing findings [.github/workflows/claude-general.yml:1-117]().
-   **Tooling**: Claude has access to repository inspection tools like `jq`, `rg`, and `git show` to establish evidence [.github/workflows/claude-general.yml:65-104]().
-   **Issue Labeling**: `claude-issue-label.yaml` automates the categorization of new issues.

Sources: [.github/workflows/unit_test.yaml:1-103](), [.github/workflows/claude-general.yml:1-117](), [autotest/config-npu.yaml:1-55](), [Dockerfile:1-195](), [image_build.sh:1-61]()

---

## Autotest Framework Implementation

The autotest framework submits jobs to remote clusters, monitors status, and validates training metrics against baseline snapshots.

### Training Logic Abstraction (`Train` class)
The `Train` class in `autotest/module/train.py` manages the lifecycle of a training test case.

-   **Command Generation**: `get_cmd()` constructs `torchrun` launch commands for SFT or `ci_run_rl.sh` wrappers for RL tasks [autotest/module/train.py:13-94]().
-   **Patching & Debugging**: Includes logic for PyTorch version-specific CUDNN patches and `CI_E2E_DEBUG` for post-failure inspection [autotest/module/train.py:39-50]().
-   **Resume Testing**: Supports multi-phase testing (first run -> resume). It uses `update_meta.py` in the `pre_action` to modify checkpoint metadata [autotest/module/train.py:123-136](), [autotest/config-npu.yaml:85-87]().
-   **Tracker Resolution**: `resolve_tracker_path()` handles locating the correct `tracker.jsonl` or `tracker-resume.jsonl` even for multi-step or resumed experiments [autotest/module/train.py:106-121]().

### Metric Validation (`check_metric.py`)
Validation logic compares the current run's metrics against baseline versions stored in `base_baseline_path` [autotest/config.yaml:3]().

| Metric Type | Validation Strategy | Implementation Reference |
| :--- | :--- | :--- |
| **SFT Metrics** | Stepwise relative or absolute checks; supports opt-in percentile aggregation (e.g., `aggregate: 80`) for noisy metrics like `grad_norm` or `loss/reduced_mtp_loss`. | [autotest/utils/check_metric.py:63-80]() |
| **RL Metrics** | Filters for `response/rewards/mean` step summary markers to validate RL-specific summary lines. | [autotest/utils/check_metric.py:96-110]() |
| **Finite Loss Check** | Enforces that core loss metrics (`loss/local_loss`, `loss/reduced_llm_loss`, `loss/reduced_mtp_loss`) contain no `NaN` or `Inf` values. | [autotest/utils/check_metric.py:55-60]() |
| **Resume Step Alignment** | Aligns tracker line counts between `phase=first` and `phase=resume` runs to prevent baseline drift misalignment. | [autotest/utils/check_metric.py:113-171]() |

Sources: [autotest/module/train.py:13-136](), [autotest/utils/check_metric.py:1-171]()

---

## Regression Testing and Baselines

Test cases are defined in YAML configurations, mapping model types to specific resources and validation criteria.

### Case Definition Example: GLM-5.2 SFT Recompute
This case verifies SFT for GLM-5.2 30B models with specific gradient and loss thresholds and cluster resources.
```yaml
glm5-2-sft-30B-recompute:
    - type: sft
      parameters:
          config: autotest/config/glm5p2_30B_recompute.py
      assert_info:
          base_metric: glm5-2-sft-30B-recompute/tracker.jsonl
          check_metrics:
              grad_norm:
                  threshold: 0.35
                  aggregate: 80
              loss/local_loss: 0.008
              loss/reduced_mtp_loss: 0.005
              loss/reduced_llm_loss: 0.008
```
Sources: [autotest/config.yaml:40-71]()

### Resume and Phase Testing
The framework supports sequential execution phases to test checkpoint continuity. For example, `qwen3-ep8` in the NPU configuration runs a `first` phase followed by a `resume` phase, utilizing `update_meta.py` to point the resume run to the previous output [autotest/config-npu.yaml:56-108](). Similarly, GPU RL configurations execute multi-phase runs with `glm5-2-rl-lmdeploy-fp8-mtp4-resume` [autotest/config.yaml:122-156]().

Sources: [autotest/config-npu.yaml:56-108](), [autotest/config.yaml:122-156]()

---

## Environment Configuration

The `ci/scripts/CI_ENV.sh` script defines the standard environment for CI jobs, ensuring consistent paths to shared models and datasets.

```mermaid
classDiagram
    class CI_Environment {
        +QWEN3_MOE_PATH
        +INTERNS1_DENSE_PATH
        +ALPACA_PATH
        +XTUNER_DETERMINISTIC
        +PYTORCH_CUDA_ALLOC_CONF
        +proxy_off()
        +pip_install_xtuner()
    }
```
Sources: [ci/scripts/CI_ENV.sh:1-53]()

| Variable | Description | Source Reference |
| :--- | :--- | :--- |
| `QWEN3_MOE_PATH` | Path to Qwen3-30B-A3B MoE model. | [ci/scripts/CI_ENV.sh:24]() |
| `XTUNER_DETERMINISTIC` | Set to `true` to ensure bitwise parity for metric validation. | [ci/scripts/CI_ENV.sh:34]() |
| `XTUNER_USE_LMDEPLOY` | Enables LMDeploy as the default inference backend for RL tests. | [ci/scripts/CI_ENV.sh:36]() |
| `TRITON_CACHE_DIR` | Redirected to `/tmp/.triton` to avoid permission issues on shared filesystems. | [ci/scripts/CI_ENV.sh:39]() |

Sources: [ci/scripts/CI_ENV.sh:1-53]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/scripts/test_sft_trainer.py](ci/scripts/test_sft_trainer.py)
- [tests/datasets/test_glm53_vl_collator.py](tests/datasets/test_glm53_vl_collator.py)
- [tests/datasets/test_glm53_vl_tokenize_fn.py](tests/datasets/test_glm53_vl_tokenize_fn.py)
- [tests/datasets/test_jsonl_dataset.py](tests/datasets/test_jsonl_dataset.py)
- [tests/engine/test_dense_train_engine.py](tests/engine/test_dense_train_engine.py)
- [tests/engine/test_moe_train_engine.py](tests/engine/test_moe_train_engine.py)
- [tests/engine/test_moe_train_engine_float8.py](tests/engine/test_moe_train_engine_float8.py)
- [tests/model/test_moe.py](tests/model/test_moe.py)
- [tests/rl/test_rl_colocate_trainer.py](tests/rl/test_rl_colocate_trainer.py)
- [tests/rl/test_rl_disaggregated_trainer.py](tests/rl/test_rl_disaggregated_trainer.py)
- [tests/rl/test_rl_trainer_checkpoint.py](tests/rl/test_rl_trainer_checkpoint.py)
- [tests/train/test_trainer.py](tests/train/test_trainer.py)
- [xtuner/v1/config/__init__.py](xtuner/v1/config/__init__.py)
- [xtuner/v1/data_proto/sequence_context.py](xtuner/v1/data_proto/sequence_context.py)
- [xtuner/v1/datasets/__init__.py](xtuner/v1/datasets/__init__.py)
- [xtuner/v1/datasets/collator.py](xtuner/v1/datasets/collator.py)
- [xtuner/v1/datasets/config.py](xtuner/v1/datasets/config.py)
- [xtuner/v1/datasets/data_item.py](xtuner/v1/datasets/data_item.py)
- [xtuner/v1/datasets/ftdp.py](xtuner/v1/datasets/ftdp.py)
- [xtuner/v1/datasets/jsonl.py](xtuner/v1/datasets/jsonl.py)
- [xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py](xtuner/v1/datasets/mllm_tokenize_fn/glm53_vl_tokenize_fn.py)
- [xtuner/v1/datasets/utils.py](xtuner/v1/datasets/utils.py)
- [xtuner/v1/engine/train_engine.py](xtuner/v1/engine/train_engine.py)
- [xtuner/v1/loss/base_loss_ctx.py](xtuner/v1/loss/base_loss_ctx.py)
- [xtuner/v1/loss/ce_loss.py](xtuner/v1/loss/ce_loss.py)
- [xtuner/v1/model/base.py](xtuner/v1/model/base.py)
- [xtuner/v1/model/dense/dense.py](xtuner/v1/model/dense/dense.py)
- [xtuner/v1/model/moe/moe.py](xtuner/v1/model/moe/moe.py)
- [xtuner/v1/module/__init__.py](xtuner/v1/module/__init__.py)
- [xtuner/v1/module/attention/__init__.py](xtuner/v1/module/attention/__init__.py)
- [xtuner/v1/module/attention/mha.py](xtuner/v1/module/attention/mha.py)
- [xtuner/v1/module/attention/mla.py](xtuner/v1/module/attention/mla.py)
- [xtuner/v1/module/decoder_layer/dense_decoder_layer.py](xtuner/v1/module/decoder_layer/dense_decoder_layer.py)
- [xtuner/v1/module/decoder_layer/moe_decoder_layer.py](xtuner/v1/module/decoder_layer/moe_decoder_layer.py)
- [xtuner/v1/module/grouped_linear/__init__.py](xtuner/v1/module/grouped_linear/__init__.py)
- [xtuner/v1/module/grouped_linear/moe_group_linear.py](xtuner/v1/module/grouped_linear/moe_group_linear.py)
- [xtuner/v1/rl/rollout/controller.py](xtuner/v1/rl/rollout/controller.py)
- [xtuner/v1/rl/rollout/lmdeploy.py](xtuner/v1/rl/rollout/lmdeploy.py)
- [xtuner/v1/rl/rollout/sglang.py](xtuner/v1/rl/rollout/sglang.py)
- [xtuner/v1/rl/rollout/utils.py](xtuner/v1/rl/rollout/utils.py)
- [xtuner/v1/rl/rollout/vllm.py](xtuner/v1/rl/rollout/vllm.py)
- [xtuner/v1/rl/rollout/worker.py](xtuner/v1/rl/rollout/worker.py)
- [xtuner/v1/train/arguments/arguments.py](xtuner/v1/train/arguments/arguments.py)
- [xtuner/v1/train/rl_trainer.py](xtuner/v1/train/rl_trainer.py)
- [xtuner/v1/train/trainer.py](xtuner/v1/train/trainer.py)
- [xtuner/v1/utils/dist_utils.py](xtuner/v1/utils/dist_utils.py)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the XTuner V1 repository, providing precise code pointers for technical navigation.

## Core Training Entities

### TrainEngine
The `TrainEngine` is the execution core that encapsulates the model, optimizer, and learning rate scheduler [xtuner/v1/engine/train_engine.py:142-146](). It manages low-level training mechanics including gradient accumulation, mixed-precision scaling, and distributed communication via PyTorch Fully Sharded Data Parallel (FSDP).
*   **Key Function:** `train_step(data_batches)` orchestrates the micro-batch iteration loop, forward/backward passes, and gradient synchronization [xtuner/v1/engine/train_engine.py:199-254]().
*   **Initialization:** Constructed using `XTunerBaseModelConfig`, `OptimConfig`, and `FSDPConfig` [xtuner/v1/engine/train_engine.py:147-156]().

Sources: [xtuner/v1/engine/train_engine.py:142-254]()

### Trainer
The high-level orchestrator managing the global training lifecycle across epochs and steps. It handles dataset setup, checkpoint serialization (via Distributed Checkpoint - DCP), evaluation hooks, and experiment history persistence.
*   **Metadata Management:** Uses `XTunerMeta` and `ExpInfo` to track experiment states, checkpoint lists, and token consumption metrics [xtuner/v1/train/trainer.py:121-186]().
*   **Execution Loop:** Implements `fit()` to drive the main training epochs and validation cycles [xtuner/v1/train/trainer.py:734-850]().

Sources: [xtuner/v1/train/trainer.py:121-186](), [xtuner/v1/train/trainer.py:734-850]()

### SequenceContext
A unified data protocol container that passes tokenized text, attention parameters, position IDs, and multimodal tensors (e.g., visual embeddings, grid shapes) through model layers. It is designed to minimize auxiliary PyTorch overhead and seamlessly support Flash Attention and Sequence Parallelism.
*   **Attributes:** Holds `input_ids`, `cu_seq_lens_q`, `cu_seq_lens_k`, `max_length_q`, `max_length_k`, and modality-specific fields like `pixel_values` [xtuner/v1/data_proto/sequence_context.py:16-55]().
*   **Sequence Parallelism Metadata:** Stores private attributes (`_shard_start`, `_shard_size`) for sequence parallel shard reconstruction [xtuner/v1/data_proto/sequence_context.py:60-65]().

Sources: [xtuner/v1/data_proto/sequence_context.py:16-65]()

### ModelItem
The standard unit of data output by the dataset collator and consumed directly by the `TrainEngine` during a training step [xtuner/v1/engine/train_engine.py:38-38]().

Sources: [xtuner/v1/engine/train_engine.py:38-38]()

## Architectural Concepts

### Dropless Training
A training strategy for Mixture-of-Experts (MoE) architectures where no tokens are dropped or discarded during the token-to-expert routing phase. XTuner V1 ensures full token processing to preserve training stability and accuracy at scale.
*   **Configuration:** Governed by `MoEConfig` and implemented inside `MoE` and `MoEBlock` components [xtuner/v1/model/moe/moe.py:75-80](), [xtuner/v1/model/moe/moe.py:157-192]().
*   **Dispatchers:** Relies on high-performance dispatchers like `deepep`, `all2all`, and `agrs` for efficient cross-device token routing [xtuner/v1/model/moe/moe.py:168-168]().

Sources: [xtuner/v1/model/moe/moe.py:75-80](), [xtuner/v1/model/moe/moe.py:157-192]()

### Module Dispatch System
A dynamic patching and compilation mechanism that replaces standard HuggingFace or PyTorch module forward paths with optimized XTuner implementations utilizing specialized Triton kernels, Flash Attention, or fused operations.
*   **Compilation Configuration:** Models declare compile option dictionaries such as `DENSE_COMPILE_CFG` or `MOE_NON_EP_COMPILE_CFG` to enforce graph optimizations via `torch.compile` [xtuner/v1/model/dense/dense.py:50-53](), [xtuner/v1/model/moe/moe.py:100-114]().

Sources: [xtuner/v1/model/dense/dense.py:50-53](), [xtuner/v1/model/moe/moe.py:100-114]()

### Sequence Parallelism (Ulysses)
A parallelism strategy that shards intermediate activation tensors along the sequence length dimension across a designated process group (`sequence_parallel_mesh`). It integrates directly with `SequenceContext` and attention layers to scale context lengths beyond single-device memory limits [xtuner/v1/data_proto/sequence_context.py:36-36]().

Sources: [xtuner/v1/data_proto/sequence_context.py:36-36]()

## Reinforcement Learning (RL) Jargon

### RolloutWorker
A Ray-based actor managing an underlying inference backend instance (such as LMDeploy, vLLM, or SGLang) to generate policy rollout samples during RL training loops.
*   **Backend Resolution:** Instantiated dynamically via `get_rollout_worker_base_cls` [xtuner/v1/rl/rollout/worker.py:68-86]().
*   **Configuration:** Controlled via `RolloutConfig`, defining tensor parallelism, batch sizes, and weight sync parameters [xtuner/v1/rl/rollout/worker.py:88-152]().

Sources: [xtuner/v1/rl/rollout/worker.py:68-152]()

### RolloutState
The primary data protocol structure representing an individual rollout trajectory state from prompt generation through execution, scoring, and buffer ingestion [xtuner/v1/data_proto/rl_data.py:22-25]().

Sources: [xtuner/v1/data_proto/rl_data.py:22-25]()

### RolloutControllerProxy
A Ray actor proxy interface coordinating weight updates, synchronization signals, and request routing between the training workers and rollout workers.

Sources: [xtuner/v1/rl/rollout/worker.py:44-44]()

## Code Entity Relationships

### Training Step Execution Flow
The following diagram bridges natural training concepts to their concrete code entities within the execution pipeline.

Title: "Training Step Execution Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Training Loop"]
        B["Optimization Step"]
        C["Batch Processing"]
    end

    subgraph "Code Entity Space"
        Trainer["Trainer.fit()"]
        Engine["TrainEngine.train_step()"]
        Model["BaseModel.forward()"]
        SeqCtx["SequenceContext"]
        
        Trainer -->|"calls"| Engine
        Engine -->|"executes micro-batches"| Model
        Model -->|"consumes"| SeqCtx
    end

    A --- Trainer
    B --- Engine
    C --- SeqCtx
```
Sources: [xtuner/v1/train/trainer.py:734-850](), [xtuner/v1/engine/train_engine.py:199-254](), [xtuner/v1/model/base.py:133-185]()

### RL System Architecture
This diagram maps abstract reinforcement learning roles to the Ray actor hierarchy in XTuner.

Title: "RL Component Mapping"
```mermaid
graph LR
    subgraph "RL Concept"
        Policy["Policy Model"]
        Env["Environment Rollout"]
        Reward["Reward Judger"]
    end

    subgraph "XTuner Ray Implementation"
        Worker["TrainingController"]
        Rollout["RolloutWorker"]
        Session["SessionServerActor"]
        RLT["RLTrainer"]

        RLT -->|"orchestrates"| Worker
        RLT -->|"dispatches"| Rollout
        Rollout -->|"proxies via"| Session
    end

    Policy --- Worker
    Env --- Rollout
    Reward --- Session
```
Sources: [xtuner/v1/train/rl_trainer.py:48-49](), [xtuner/v1/rl/rollout/worker.py:47-47](), [xtuner/v1/rl/rollout/worker.py:68-86]()

## Data Processing Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **SharedMemory** | Utilized for zero-copy inter-process data sharing and parallel dataset loading across local ranks. | `SharedMemory` [xtuner/v1/datasets/jsonl.py:166-183]() |
| **CachableTokenizeFunction** | Callable wrapper implementing disk-cached tokenization blocks to accelerate dataset preparation. | `CachableTokenizeFunction` [xtuner/v1/datasets/utils.py]() |
| **InternalMetricsRecorder** | Telemetry recorder tracking run health, memory footprints, and gradient norms. | `InternalMetricsRecorder` [xtuner/v1/train/trainer.py:78-79]() |
| **XTunerMeta** | Persistent metadata container recording experiment history, directories, and checkpoints. | `XTunerMeta` [xtuner/v1/train/trainer.py:156-186]() |

Sources: [xtuner/v1/datasets/jsonl.py:166-183](), [xtuner/v1/train/trainer.py:78-79](), [xtuner/v1/train/trainer.py:156-186]()