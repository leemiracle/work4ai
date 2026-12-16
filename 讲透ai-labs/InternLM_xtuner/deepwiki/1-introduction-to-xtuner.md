<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/xtuner · page 1 Introduction to XTuner · fetched 2026-11-19 -->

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

