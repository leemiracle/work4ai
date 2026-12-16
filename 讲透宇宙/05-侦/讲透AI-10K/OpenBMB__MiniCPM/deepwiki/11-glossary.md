<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [assets/minicpm4/bitcpm4-benchmark.png](assets/minicpm4/bitcpm4-benchmark.png)
- [assets/minicpm4/minicpm4.1_speed.png](assets/minicpm4/minicpm4.1_speed.png)
- [assets/wechat.jpg](assets/wechat.jpg)
- [demo/minicpm4/MCP/README.md](demo/minicpm4/MCP/README.md)
- [demo/minicpm4/MCP/README_en.md](demo/minicpm4/MCP/README_en.md)
- [demo/minicpm4/MCP/assets/logo.png](demo/minicpm4/MCP/assets/logo.png)
- [demo/minicpm4/MCP/available_tool_example.json](demo/minicpm4/MCP/available_tool_example.json)
- [demo/minicpm4/MCP/eval_scripts.py](demo/minicpm4/MCP/eval_scripts.py)
- [demo/minicpm4/MCP/generate_example.py](demo/minicpm4/MCP/generate_example.py)
- [demo/minicpm4/MCP/requirements.txt](demo/minicpm4/MCP/requirements.txt)
- [docs/InfLLM-V2-paper.pdf](docs/InfLLM-V2-paper.pdf)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/lora_finetune.ipynb](finetune/lora_finetune.ipynb)
- [finetune/lora_finetune.sh](finetune/lora_finetune.sh)
- [quantize/awq_quantize.py](quantize/awq_quantize.py)
- [quantize/gptq_quantize.py](quantize/gptq_quantize.py)
- [quantize/quantize_eval.py](quantize/quantize_eval.py)
- [quantize/quantize_eval.sh](quantize/quantize_eval.sh)
- [skills/minicpm5-deploy-mlx/SKILL.md](skills/minicpm5-deploy-mlx/SKILL.md)
- [skills/minicpm5-deploy-sglang/SKILL.md](skills/minicpm5-deploy-sglang/SKILL.md)
- [skills/minicpm5-deploy-vllm/SKILL.md](skills/minicpm5-deploy-vllm/SKILL.md)

</details>



This page provides definitions and technical context for the specific terminology, architectural concepts, and codebase entities used within the MiniCPM project. It is intended to assist onboarding engineers in navigating the repository and understanding the underlying methodologies.

## Core Model Architecture Terms

| Term | Definition | Code References |
| :--- | :--- | :--- |
| **Hybrid Reasoning** | A dual-mode capability allowing the model to switch between a fast "assistant" mode and a deliberate "thinking" mode using the `enable_thinking` flag. | [README.md:31-31](), [README-cn.md:32-32]() |
| **SALA** | Sparse Attention and Linear Attention. A hybrid architecture combining 25% InfLLM-V2 sparse attention with 75% Lightning Attention for million-token context. | [README.md:39-39](), [README-cn.md:40-40]() |
| **InfLLM-V2** | A native sparse attention architecture used in MiniCPM4.1 and SALA to handle long contexts efficiently. | [README.md:46-46](), [README-cn.md:47-47]() |
| **MoE** | Mixture of Experts. An architecture used in MiniCPM-MoE-8x2B where only a subset of parameters is active per token. | [README.md:49-49](), [README-cn.md:50-50]() |
| **UltraData** | A tiered training pipeline used for MiniCPM5-1B to ensure high-quality data selection. | [README.md:15-15](), [README-cn.md:16-16]() |

**Architecture Entity Mapping**
The following diagram maps high-level architectural concepts to their primary class implementations in the codebase.

Title: Architecture to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MiniCPM3 Architecture"]
        B["MiniCPM5-1B Model"]
        C["SALA Hybrid Attention"]
    end

    subgraph "Code Entity Space"
        A --> D["MiniCPM3ForCausalLM"]
        B --> E["AutoModelForCausalLM"]
        C --> F["Lightning Attention + InfLLM-V2"]
    end
    
    D --- G["finetune/finetune.py:191-191"]
    E --- H["finetune/finetune.py:10-10"]
```
Sources: [README.md:31-50](), [finetune/finetune.py:10-191]()

## Training & Fine-tuning Terminology

*   **OPD (On-Policy Distillation):** A methodology used in MiniCPM5 training to align model outputs with higher-performing teachers during reinforcement learning [README.md:63-63]().
*   **SFT (Supervised Fine-Tuning):** The process of training the model on labeled conversation data. Implemented via the `SupervisedDataset` class which handles ChatML templates [finetune/finetune.py:49-53]().
*   **LoRA (Low-Rank Adaptation):** A parameter-efficient fine-tuning method. In this codebase, target modules vary by architecture: `q_proj`/`v_proj` for standard models, and `q_a_proj`/`kv_a_proj_with_mqa` for MiniCPM3 [finetune/finetune.py:186-193]().
*   **QLoRA:** A 4-bit quantized version of LoRA utilizing `BitsAndBytesConfig` with `nf4` quantization type and double quantization [finetune/finetune.py:157-170]().

**Data Flow in Fine-tuning**
The `SupervisedDataset` class processes raw JSON messages into tensors ready for the `Trainer`.

Title: SFT Data Processing Flow
```mermaid
graph LR
    subgraph "Data Preprocessing"
        J["JSON Entry"] --> K["preprocessing()"]
        K --> L["apply_chat_template()"]
        L --> M["Loss Masking (ignore_index)"]
        M --> N["input_ids / label_ids"]
    end
    
    K --- O["finetune/finetune.py:78-78"]
    M --- P["finetune/finetune.py:65-65"]
    L --- Q["finetune/finetune.py:86-86"]
```
Sources: [finetune/finetune.py:49-132]()

## Quantization Concepts

*   **AWQ (Activation-aware Weight Quantization):** Uses the `AutoAWQForCausalLM` class to perform 4-bit quantization based on activation distributions. It requires a calibration step using datasets like WikiText [quantize/awq_quantize.py:2-9]().
*   **GPTQ:** A quantization method implemented via a custom `AutoGPTQ` branch. It utilizes `BaseQuantizeConfig` and supports `desc_act` for improved accuracy [quantize/gptq_quantize.py:21-117]().
*   **Perplexity (PPL):** A metric used to evaluate the quality of quantized models. Calculated in `evaluate_perplexity` by measuring the cross-entropy loss over a test set like WikiText-2 [quantize/quantize_eval.py:50-85]().
*   **BitCPM:** A specialized ternary quantization variant for MiniCPM4 models [README.md:70-70]().

Sources: [quantize/awq_quantize.py:2-9](), [quantize/gptq_quantize.py:21-184](), [quantize/quantize_eval.py:50-85]()

## Deployment & Serving Terms

*   **RadixAttention:** A prefix caching mechanism used in the SGLang backend to accelerate high-concurrency serving [skills/minicpm5-deploy-sglang/SKILL.md:3-8]().
*   **Engine API:** SGLang's offline inference interface for batched evaluation [skills/minicpm5-deploy-sglang/SKILL.md:103-108]().
*   **Speculative Decoding:** An acceleration technique (e.g., EAGLE3) that uses a smaller draft model to predict tokens, which are then verified by the main model [README.md:40-41]().

Sources: [skills/minicpm5-deploy-sglang/SKILL.md:3-108](), [README.md:40-41]()

## Agent & Tool-Use Protocols

| Concept | Description | Code Pointer |
| :--- | :--- | :--- |
| **MCP (Model Context Protocol)** | A protocol allowing the model to interact with external servers (Airbnb, Github, etc.) for real-world tasks. | [demo/minicpm4/MCP/README_en.md:22-22]() |
| **Thought Trace** | A structured generation segment wrapped in `<|thought_start|>` and `<|thought_end|>` where the model reasons before calling a tool. | [demo/minicpm4/MCP/README_en.md:65-65]() |
| **Tool Call Format** | MiniCPM4-MCP uses a Python-style syntax wrapped in `<|tool_call_start|>` and `<|tool_call_end|>` tags. | [demo/minicpm4/MCP/README_en.md:158-166]() |
| **Agent Skill** | A packaged cookbook and workflow to help developers reproduce specific deployment or fine-tuning tasks. | [README.md:33-33]() |

Sources: [README.md:33-33](), [demo/minicpm4/MCP/README_en.md:22-166]()