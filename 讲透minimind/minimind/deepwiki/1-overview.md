<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



MiniMind is an educational LLM training framework designed to demonstrate the complete lifecycle of building decoder-only transformer models entirely from scratch [README.md:34-36](). The project enables training ultra-small language models ranging from 26M to 198M parameters using native PyTorch implementations, avoiding high-level abstractions from heavy wrapper libraries [README.md:34-38](). 

**Design Philosophy**: All core algorithms are implemented from scratch to maximize educational transparency. Training code in `trainer/` includes native implementations of pretraining, SFT, LoRA, DPO, PPO, GRPO, and Agentic RL without third-party framework wrappers [README.md:38-40](), [README.md:91-91]().

**Resource Requirements**: The standard "minimind-3" configuration (64M parameters) can be trained from scratch in approximately 2 hours on a single NVIDIA RTX 3090 GPU for a cost of ~3 RMB [README.md:34-35](), [README.md:42-42]().

**Architecture**: The current version (v3) aligns with the `Qwen3 / Qwen3-MoE` ecosystem, supporting both Dense and Mixture-of-Experts (MoE) variants [README.md:87-87](), [README.md:121-121]().

Sources: [README.md:34-42](), [README.md:85-98](), [README.md:118-131]()

## Key Features

1.  **Native PyTorch Implementation**: Core training loops for Pretrain, SFT, DPO, PPO, and GRPO are written from scratch [README.md:89-91]().
2.  **Advanced Training Paradigms**: Supports Reinforcement Learning from AI Feedback (RLAIF) via PPO, GRPO, and CISPO, as well as Agentic RL for multi-turn tool-use [README.md:122-126]().
3.  **Qwen3 Compatibility**: Model structures are compatible with mainstream inference engines like `llama.cpp`, `vLLM`, and `ollama` via format conversion [README.md:92-92](), [README.md:121-121]().
4.  **Integrated Tool-Use & Reasoning**: Native support for `<think>`, `<tool_call>`, and `<tool_response>` tags within the tokenizer and training pipeline [README.md:88-88](), [README.md:128-128]().
5.  **Distributed Infrastructure**: Supports DDP and DeepSpeed training with experiment tracking via WandB or SwanLab [README.md:93-93]().
6.  **Context Extension**: Implements YaRN algorithm for RoPE long-text extrapolation [README.md:94-94]().

Sources: [README.md:85-98](), [README.md:118-131](), [README.md:137-145]()

## System Architecture

### Training and Deployment Flow

The following diagram bridges the high-level training stages to specific code entities and data files.

Title: MiniMind Code Entity Map
```mermaid
graph TB
    subgraph "Data_And_Tokenization"
        RAW_DATA["pretrain_t2t.jsonl"]
        TOKENIZER["model/LMConfig.py:LMConfig"]
        DATASET["dataset.py:SFTDataset"]
        RAW_DATA --> DATASET
        TOKENIZER --> DATASET
    end

    subgraph "Model_Core"
        DENSE["model/model.py:Transformer"]
        MOE["model/model_moe.py:Transformer"]
        LORA["model/model_lora.py:LoRA"]
    end

    subgraph "Training_Logic"
        T_PT["trainer/train_pretrain.py"]
        T_SFT["trainer/train_full_sft.py"]
        T_RL["trainer/train_grpo.py"]
        T_LORA["trainer/train_lora.py"]
        
        DATASET --> T_PT
        DATASET --> T_SFT
        T_PT --> DENSE
        T_SFT --> MOE
        T_RL --> DENSE
        T_LORA --> LORA
    end

    subgraph "Inference_And_Serving"
        CONV["scripts/convert_model.py"]
        API["scripts/serve_openai_api.py"]
        WEB["scripts/web_demo.py"]
        
        T_SFT --> CONV
        CONV --> API
        CONV --> WEB
    end
```

Sources: [README.md:85-98](), [README.md:118-131](), [model/model.py:1-50](), [trainer/train_agent.py:1-50]()

### Training Stage Hierarchy

The project follows a tiered training strategy, progressing from raw token prediction to instruction following and complex reasoning.

Title: MiniMind Training Progression
```mermaid
graph LR
    subgraph "Stages"
        PT["trainer/train_pretrain.py"]
        SFT["trainer/train_full_sft.py"]
        DPO["trainer/train_dpo.py"]
        GRPO["trainer/train_grpo.py"]
        AGENT["trainer/train_agent.py"]
    end

    PT --> SFT
    SFT --> DPO
    SFT --> GRPO
    SFT --> AGENT
```

Sources: [README.md:89-89](), [README.md:122-126](), [trainer/train_pretrain.py:1-20](), [trainer/train_full_sft.py:1-20]()

## Model Variants (v3)

MiniMind-3 introduces updated configurations aligned with modern ecosystem standards [README.md:121-121]():

| Model | Params | Type | Architecture Details |
| :--- | :--- | :--- | :--- |
| **minimind-3** | 64M | Dense | 8 layers, 768 hidden dim, GQA [README.md:103-103]() |
| **minimind-3-moe** | 198M (A64M) | MoE | 8 layers, 4 experts, no shared expert [README.md:104-104](), [README.md:121-121]() |

All v3 models utilize a BPE + ByteLevel tokenizer with a 6,400 vocabulary size and integrated special tokens for thinking and tool calls [README.md:128-128]().

Sources: [README.md:101-111](), [README.md:118-131]()

## Child Documentation Pages

For detailed operational guides, structural deep dives, and environment setups, refer to the child pages:
- For hardware requirements and software dependencies, see [System Requirements](#1.1).
- For step-by-step setup and environment configuration, see [Installation and Setup](#1.2).
- For an explanation of directory layouts and module locations, see [Project Structure](#1.3).
- For the fastest path to training a functional model, see [Quick Start Guide](#1.4).
- For cost-quality trade-offs and training tier strategies, see [Training Strategies](#1.5).

Sources: [README.md:34-42](), [README.md:85-98]()

---

