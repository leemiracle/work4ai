<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · page 5 Fine-Tuning Guide · fetched 2026-11-26 -->

# Fine-Tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/vision-capabilities/lfm25_vl_image_understanding.ipynb](examples/vision-capabilities/lfm25_vl_image_understanding.ipynb)
- [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb](finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb)
- [finetuning/notebooks/cpt_translation_with_unsloth.ipynb](finetuning/notebooks/cpt_translation_with_unsloth.ipynb)
- [finetuning/notebooks/dpo_with_trl.ipynb](finetuning/notebooks/dpo_with_trl.ipynb)
- [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb](finetuning/notebooks/grpo_for_verifiable_tasks.ipynb)
- [finetuning/notebooks/grpo_with_unsloth.ipynb](finetuning/notebooks/grpo_with_unsloth.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model.ipynb](finetuning/notebooks/sft_for_vision_language_model.ipynb)
- [finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb](finetuning/notebooks/sft_for_vision_language_model_with_trl.ipynb)
- [finetuning/notebooks/sft_with_trl.ipynb](finetuning/notebooks/sft_with_trl.ipynb)
- [finetuning/notebooks/sft_with_unsloth.ipynb](finetuning/notebooks/sft_with_unsloth.ipynb)

</details>



## Purpose and Scope

This document provides a high-level guide to customizing Liquid Foundation Models (LFMs) through various training methodologies, including supervised fine-tuning, reinforcement learning, preference optimization, and continued pre-training. The `cookbook` repository provides a robust suite of tools, scripts, and Jupyter notebooks for adapting these models to specific domains, styles, or reasoning tasks [finetuning/notebooks/sft_with_trl.ipynb:24-33]().

This is a **PARENT** page. For detailed implementation guides, source code, and step-by-step walkthroughs, please refer to the following child pages:
*   [Fine-Tuning Techniques](#5.1) — Detailed explanation of SFT, GRPO reinforcement learning, DPO preference alignment, and CPT approaches.
*   [Notebook Workflows](#5.2) — Guide to using Google Colab notebooks for text, vision, and audio model fine-tuning.
*   [Development Tooling](#5.3) — Documentation on notebook cleaning, pre-commit hooks, and development workflows.
*   [Optimization Techniques](#5.4) — Deep dive into LoRA, QLoRA, quantization, Flash Attention, Liger kernels, and Unsloth.
*   [Advanced Fine-Tuning Examples](#5.5) — Specialized workflows for browser control, satellite imagery, wildfire prevention, manufacturing QA, encoder classification, and audio models using Modal.

---

## Fine-Tuning Methodologies and Techniques

The cookbook supports multiple training paradigms targeting the LFM2 and LFM2.5 model families. For detailed dataset requirements, hyperparameter configurations, and use cases, see [Fine-Tuning Techniques](#5.1).

### 1. Supervised Fine-Tuning (SFT)
SFT adapts a model to follow instructions or domain-specific formatting using paired input-output demonstrations [finetuning/notebooks/sft_with_trl.ipynb:24-38](). 
*   **Key Libraries:** Hugging Face `trl` (`SFTTrainer`) [finetuning/notebooks/sft_with_trl.ipynb:32-38](), `transformers` [finetuning/notebooks/sft_with_trl.ipynb:122-122](), and `unsloth` [finetuning/notebooks/sft_with_unsloth.ipynb:16-17]().
*   **Modalities:** Supported for text (`LFM2.5-1.2B-Instruct`) [finetuning/notebooks/sft_with_trl.ipynb:33-33](), vision (`LFM2.5-VL-1.6B`) [finetuning/notebooks/sft_for_vision_language_model.ipynb:11-18](), and audio models.

### 2. Reinforcement Learning (GRPO)
Group Relative Policy Optimization (GRPO) trains models on verifiable tasks (such as mathematical reasoning or code generation) without requiring a separate reward critic model [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:17-25]().
*   **Key Libraries:** `trl.GRPOTrainer`, `vllm`, and `unsloth` [finetuning/notebooks/grpo_with_unsloth.ipynb:16-24]().

### 3. Preference Alignment (DPO)
Direct Preference Optimization (DPO) aligns model responses directly with human preferences using chosen vs. rejected pairs [finetuning/notebooks/dpo_with_trl.ipynb:158-162]().

### 4. Continued Pre-training (CPT)
CPT trains base models on large raw text corpora (e.g., Tiny Stories or domain-specific language data) to inject foundational domain knowledge prior to instruction tuning [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb:16-18](), [finetuning/notebooks/cpt_translation_with_unsloth.ipynb:16-18]().

Title: Training Logic to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Domain Adaptation SFT"]
        Reasoning["Verifiable Reasoning GRPO"]
        Knowledge["Raw Knowledge CPT"]
    end

    subgraph "Code Entity Space (finetuning/)"
        SFT_NB["sft_with_unsloth.ipynb"]
        GRPO_NB["grpo_with_unsloth.ipynb"]
        CPT_NB["cpt_text_completion_with_unsloth.ipynb"]
        
        subgraph "Core Classes and Functions"
            SFTT["trl.SFTTrainer"]
            GRPOT["trl.GRPOTrainer"]
            AutoModel["transformers.AutoModelForCausalLM"]
            PEFT["peft.get_peft_model"]
        end
    end

    Task --> SFT_NB
    Reasoning --> GRPO_NB
    Knowledge --> CPT_NB

    SFT_NB --> SFTT
    GRPO_NB --> GRPOT
    CPT_NB --> AutoModel
    
    SFTT --> PEFT
    GRPOT --> PEFT
```
Sources: [finetuning/notebooks/sft_with_trl.ipynb:32-39](), [finetuning/notebooks/grpo_with_unsloth.ipynb:15-25](), [finetuning/notebooks/sft_with_trl.ipynb:171-198]()

---

## Notebook Workflows

The repository includes ready-to-run Google Colab notebooks covering text, vision, and audio fine-tuning workflows [finetuning/notebooks/sft_for_vision_language_model.ipynb:9-11](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:9-13](), [finetuning/notebooks/dpo_with_trl.ipynb:22-22](). 

For step-by-step guides on executing these notebooks, managing dependencies, and handling hardware constraints, see [Notebook Workflows](#5.2).

Title: Notebook Workflow Execution Pipeline
```mermaid
graph LR
    subgraph "Execution Environments"
        Colab["Google Colab T4/L4 GPU"]
        Modal["Modal Serverless H100/A100"]
    end

    subgraph "Notebook Assets"
        SFTNotebook["sft_with_trl.ipynb"]
        GRPONotebook["grpo_with_unsloth.ipynb"]
        DPONotebook["dpo_with_trl.ipynb"]
        VLNotebook["sft_for_vision_language_model.ipynb"]
    end

    Colab --> SFTNotebook
    Colab --> GRPONotebook
    Colab --> DPONotebook
    Colab --> VLNotebook
    Modal --> GRPONotebook
```
Sources: [finetuning/notebooks/sft_for_vision_language_model.ipynb:9-15](), [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:9-15](), [finetuning/notebooks/dpo_with_trl.ipynb:22-25]()

---

## Development Tooling

Maintaining cleanliness and reproducibility across fine-tuning code assets is supported by repository tooling. This includes notebook output cleaning scripts, pre-commit hooks, and environment configuration checks.

For complete documentation on setting up local hooks and CI checks, see [Development Tooling](#5.3).

---

## Optimization Techniques

Fine-tuning efficiency is maximized on consumer and edge hardware through parameter-efficient adaptation and memory reduction techniques. 

| Optimization | Target Class / Tool | Role in Training |
| :--- | :--- | :--- |
| **LoRA / QLoRA** | `peft.get_peft_model` [finetuning/notebooks/sft_for_vision_language_model.ipynb:165-165]() | Trains low-rank adaptation matrices to minimize memory overhead [finetuning/notebooks/dpo_with_trl.ipynb:160-163]() |
| **Unsloth** | `unsloth.FastVisionModel` / `FastLanguageModel` [finetuning/notebooks/sft_for_vision_language_model.ipynb:120-120]() | Provides 2x faster memory-optimized training patches for LFM architectures [finetuning/notebooks/sft_for_vision_language_model.ipynb:93-96]() |
| **Quantization** | `bitsandbytes` [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:112-113]() | Enables 4-bit and 8-bit loading for large model fine-tuning on limited VRAM |
| **Kernels** | `liger-kernel`, `Flash Attention` [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:113-113], [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:139-140]() | Speeds up attention and cross-entropy computations |

For detailed breakdowns of these optimization primitives, see [Optimization Techniques](#5.4).

---

## Advanced Fine-Tuning Examples

Specialized domains require customized training pipelines extending beyond standard instruction tuning. The cookbook provides production-grade examples leveraging Modal for serverless GPU execution.

For detailed documentation on browser control reinforcement learning, satellite imagery, wildfire prevention, manufacturing QA, encoder classification, and audio function calling, see [Advanced Fine-Tuning Examples](#5.5).

Title: Advanced Fine-Tuning Artifact Flow
```mermaid
graph TD
    subgraph "Specialized Domains"
        Browser["Browser Control (GRPO)"]
        Satellite["Satellite / Wildfire VLM"]
        Audio["Audio Function Calling"]
        Encoder["Document Classification"]
    end

    subgraph "Cloud Compute & Export"
        Modal["Modal Serverless GPU"]
        GGUF["GGUF / LEAP Export"]
    end

    Browser --> Modal
    Satellite --> Modal
    Audio --> Modal
    Encoder --> Modal

    Modal --> GGUF
```
Sources: [finetuning/notebooks/grpo_for_verifiable_tasks.ipynb:17-32](), [finetuning/notebooks/sft_for_vision_language_model.ipynb:11-20]()

---

