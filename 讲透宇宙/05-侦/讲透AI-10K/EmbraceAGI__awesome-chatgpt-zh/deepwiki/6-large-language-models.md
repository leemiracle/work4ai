<!-- source: DeepWiki mcp.deepwiki.com · repo EmbraceAGI/awesome-chatgpt-zh · page 6 Large Language Models · fetched 2026-11-19 -->

# Large Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/LLMs.md](docs/LLMs.md)

</details>



This document provides a comprehensive overview of major Large Language Models (LLMs), focusing on both commercial and open-source options. It covers model architectures, capabilities, key players in the field, and specialized models for different use cases. For detailed information about Chinese LLMs specifically, see [Chinese LLM Resources](#6.1). For guidance on implementing Retrieval-Augmented Generation (RAG) with LLMs, see [RAG Implementation Guide](#5.1).

Sources: [docs/LLMs.md:1-3]()

## Introduction to Large Language Models

Large Language Models (LLMs) are neural network-based systems trained on vast amounts of text data to understand and generate human-like text. While commercial models like OpenAI's ChatGPT are closed-source, this document primarily catalogs open-source alternatives that developers can access, modify, and deploy in their own applications.

LLMs have revolutionized natural language processing by demonstrating emergent capabilities in tasks they weren't explicitly trained for, including:
- Conversational interaction
- Code generation
- Text summarization and translation
- Creative writing
- Knowledge retrieval
- Complex reasoning

Sources: [docs/LLMs.md:3-5]()

## LLM Landscape Overview

```mermaid
graph TD
    subgraph "LLM_Ecosystem"
        LLMs["Large Language Models"]
        
        LLMs --> Commercial["Commercial LLMs"]
        LLMs --> OpenSource["Open Source LLMs"]
        LLMs --> EdgeModels["Edge/Mobile Models"]
        LLMs --> Specialized["Specialized Models"]
        
        Commercial --> OpenAI["OpenAI Models"]
        Commercial --> Claude["Anthropic Claude"]
        Commercial --> Bard["Google Bard/Gemini"]
        
        OpenAI --> GPT4["GPT-4"]
        OpenAI --> GPT35["GPT-3.5"]
        
        OpenSource --> Llama["Meta Llama Models"]
        OpenSource --> Mistral["Mistral Models"]
        OpenSource --> Other_OS["Other Open Source"]
        
        Llama --> Llama2["Llama 2"]
        Llama --> Llama3["Llama 3"]
        Llama --> CodeLlama["CodeLlama"]
        
        Other_OS --> GLM["ChatGLM"]
        Other_OS --> Baichuan["Baichuan Models"]
        Other_OS --> Falcon["Falcon Models"]
        
        EdgeModels --> Gemma["Google Gemma"]
        EdgeModels --> Phi3["Microsoft Phi-3"]
        EdgeModels --> SmolLM["SmolLM"]
        EdgeModels --> Qwen25["Alibaba Qwen2.5"]
        
        Specialized --> Code["Code Models"]
        Specialized --> Math["Math-focused Models"]
        Specialized --> Chinese["Chinese LLMs"]
        Specialized --> Uncensored["Uncensored Models"]
        
        Code --> WizardCoder["WizardCoder"]
        Code --> CodeLlama
        
        Chinese --> BELLE["BELLE"]
        Chinese --> Luotuo["Luotuo"]
        Chinese --> GLM
        Chinese --> Baichuan
    end
```

Sources: [docs/LLMs.md:6-109]()

## Major Open Source LLM Families

This section covers the major open-source LLM families that are extensively documented and supported in the community.

### Meta's Llama Models

The Llama model family from Meta (formerly Facebook) represents one of the most influential open-source LLM initiatives. As of 2024, Meta has restructured its Llama repositories into a comprehensive stack:

| Repository | Purpose | Features |
|------------|---------|----------|
| [llama-models](https://github.com/meta-llama/llama-models) | Core model repository | Base models, tools, licenses |
| [PurpleLlama](https://github.com/meta-llama/PurpleLlama) | Security components | Safety and risk management |
| [llama-toolchain](https://github.com/meta-llama/llama-toolchain) | Development tools | Inference, fine-tuning, safety interfaces |
| [llama-agentic-system](https://github.com/meta-llama/llama-agentic-system) | Agent framework | Building intelligent applications |
| [llama-recipes](https://github.com/meta-llama/llama-recipes) | Community resources | Scripts and integrations |

#### Llama 3

Llama 3, released in March 2024, represents Meta's latest generation of open LLMs with significant capability improvements:

- 128K context window support
- TikToken tokenizer
- Available in 8B and 70B parameter sizes
- Improved reasoning and instruction-following abilities
- Enhanced multilingual capabilities

Sources: [docs/LLMs.md:36-44](), [docs/LLMs.md:62-63]()

#### Llama 2 and CodeLlama

Llama 2 remains widely used as a foundation for fine-tuned domain-specific models:

```mermaid
graph TD
    subgraph "Llama2_Ecosystem"
        Llama2["Llama 2 Base Models"]
        CodeLlama["CodeLlama"]
        
        Llama2 --> Size_7B["7B Parameters"]
        Llama2 --> Size_13B["13B Parameters"]
        Llama2 --> Size_70B["70B Parameters"]
        
        Llama2 --> Vanilla["Base/Pretrained"]
        Llama2 --> Chat["Chat-tuned"]
        
        CodeLlama --> CL_7B["7B Parameters"]
        CodeLlama --> CL_13B["13B Parameters"]
        CodeLlama --> CL_34B["34B Parameters"]
        
        CodeLlama --> Python["Python Specialized"]
        CodeLlama --> Instruct["Instruction-tuned"]
        
        Llama2 --> Community["Community Adaptations"]
        
        Community --> Chinese_Llama["Chinese-LLaMA-Alpaca"]
        Community --> Firefly["Firefly"]
        Community --> LLaMA_Adapter["LLaMA-Adapter"]
    end
```

CodeLlama is specifically optimized for code-related tasks, offering specialized versions for Python programming.

Sources: [docs/LLMs.md:46-56]()

### Mistral Models

Mistral AI has emerged as a significant player in the open-source LLM space with their Mistral-7B model, which offers strong performance relative to its parameter count. The Mistral models are notable for their efficient architecture and strong reasoning capabilities.

Sources: [docs/LLMs.md:11]()

### ChatGLM Models

ChatGLM is a bilingual (Chinese-English) dialogue model series developed by Tsinghua University, with the ChatGLM-6B version being particularly notable for its efficient implementation:

- 6 billion parameters
- Support for English and Chinese
- Quantization support for deployment on consumer-grade GPUs
- As low as 6GB VRAM requirement with INT4 quantization
- C++ implementation available for high-performance inference

Sources: [docs/LLMs.md:19-24]()

### Baichuan Models

Baichuan models are commercially usable open-source LLMs developed by Baichuan Intelligence:

- Available in 7B and 13B parameter sizes
- Trained on approximately 1.2 trillion tokens
- Support for both Chinese and English
- Context window of 4096 tokens
- Strong performance on Chinese and English benchmarks (C-EVAL/MMLU)

Sources: [docs/LLMs.md:30-31]()

## Edge and Mobile Models

A significant trend in LLM development is the creation of smaller, more efficient models designed to run on edge devices and mobile phones with limited computational resources.

| Model | Developer | Sizes | Key Features |
|-------|-----------|-------|-------------|
| Gemma | Google DeepMind | 2B, 7B | Based on Gemini technology, Base and Instruction-tuned versions |
| Phi-3 | Microsoft | 3.8B (mini), 7B (small) | Excellent performance for size, focus on math and reasoning |
| Qwen2.5 | Alibaba | 0.5B to 72B | Multi-scale, multi-language support |
| SmolLM | HuggingFace | 135M, 360M, 1.7B | WebGPU optimized, browser-runnable |
| Danube3 | H2O.ai | 4B | High benchmark performance for size |

These edge models emphasize efficiency and performance-per-parameter, making AI capabilities accessible on resource-constrained devices.

```mermaid
graph TD
    subgraph "Edge_Mobile_Deployment"
        EdgeLLM["Edge/Mobile LLMs"]
        
        EdgeLLM --> DeviceTypes["Target Devices"]
        EdgeLLM --> Optimization["Optimization Techniques"]
        
        DeviceTypes --> Smartphones["Smartphones"]
        DeviceTypes --> Browsers["Web Browsers"]
        DeviceTypes --> IoT["IoT Devices"]
        DeviceTypes --> Laptops["Laptops with Limited GPU"]
        
        Optimization --> Quantization["Quantization"]
        Optimization --> Pruning["Model Pruning"]
        Optimization --> KD["Knowledge Distillation"]
        Optimization --> Streaming["Token Streaming"]
        
        Models["Key Models"] --> EdgeLLM
        
        Models --> Gemma["Google Gemma"]
        Models --> Phi3["Microsoft Phi-3"]
        Models --> SmolLM["HF SmolLM"]
        Models --> Qwen["Alibaba Qwen2.5"]
        Models --> MLCLLM["MLC LLM Framework"]
    end
```

Sources: [docs/LLMs.md:58-67]()

## Specialized LLMs

### Code-Oriented Models

Several LLMs are specifically optimized for code generation and understanding:

- **CodeLlama**: Meta's code-specialized variant of Llama, available in 7B, 13B, and 34B parameter sizes with Python-specialized versions
- **WizardCoder**: Built on the WizardLM technology but specifically fine-tuned for code generation
- **StarCoder/CodeGen**: Models trained primarily on code repositories

These models generally perform better on programming tasks than general-purpose LLMs of similar size.

Sources: [docs/LLMs.md:13-51]()

### Uncensored Models

Some models are designed to be uncensored alternatives that don't implement the same content restrictions as mainstream commercial models:

- **Dolphin series**: Based on Microsoft's Orca paper, available in various base model variants including dolphin-2.5-mixtral-8x7b
- **FreedomGPT**: Locally runnable GPT with minimal restrictions, based on Alpaca Lora model

These models are intended for research and applications requiring fewer content restrictions, though users should apply their own ethical guidelines.

Sources: [docs/LLMs.md:70-74]()

## LLM Training and Fine-tuning

The awesome-chatgpt-zh repository documents several key frameworks and tools for training and fine-tuning LLMs:

| Tool | Purpose | Key Features |
|------|---------|-------------|
| [transformers](https://github.com/huggingface/transformers) | Fundamental model library | Support for PyTorch, TensorFlow, JAX |
| [peft](https://github.com/huggingface/peft) | Parameter-Efficient Fine-Tuning | LoRA, QLoRA, and other PEFT methods |
| [ChatGLM-Efficient-Tuning](https://github.com/hiyouga/ChatGLM-Efficient-Tuning) | ChatGLM fine-tuning | PEFT for ChatGLM models |
| [LLaMA-Efficient-Tuning](https://github.com/hiyouga/LLaMA-Efficient-Tuning) | Llama fine-tuning | PT+SFT+RLHF with QLoRA |
| [OpenLLM](https://github.com/bentoml/OpenLLM) | Production deployment | Fine-tune, serve, deploy, and monitor |
| [MLC LLM](https://github.com/mlc-ai/mlc-llm) | Hardware-native deployment | Native model compilation for various devices |

### Fine-Tuning Techniques

```mermaid
flowchart TD
    subgraph "LLM_Training_Finetuning"
        LLM["Base Pretrained LLM"]
        
        LLM --> FT_Types["Fine-tuning Types"]
        
        FT_Types --> Full["Full Fine-tuning"]
        FT_Types --> PEFT["Parameter-Efficient Fine-Tuning"]
        
        PEFT --> LoRA["Low-Rank Adaptation (LoRA)"]
        PEFT --> QLoRA["Quantized LoRA (QLoRA)"]
        PEFT --> Prefix["Prefix Tuning"]
        PEFT --> Prompt["Prompt Tuning"]
        
        FT_Types --> Methods["Training Methods"]
        
        Methods --> SFT["Supervised Fine-Tuning"]
        Methods --> RLHF["Reinforcement Learning from Human Feedback"]
        Methods --> DPO["Direct Preference Optimization"]
        
        LLM --> Data["Training Data"]
        
        Data --> Instructions["Instruction Datasets"]
        Data --> Conversations["Conversation Datasets"]
        Data --> Domain["Domain-Specific Data"]
        
        Instructions --> COIG["COIG (Chinese Open Instruction)"]
        Instructions --> Alpaca["Alpaca Dataset"]
    end
```

The diagram above shows the relationship between different fine-tuning methods highlighted in the repository. Parameter-Efficient Fine-Tuning (PEFT) techniques like LoRA and QLoRA are particularly emphasized as they allow tuning LLMs with limited computational resources.

Sources: [docs/LLMs.md:76-88]()

## LLM Resources and Lists

The repository provides links to several comprehensive lists and collections of LLMs:

- [awesome-totally-open-chatgpt](https://github.com/nichtdax/awesome-totally-open-chatgpt): Collection of open-source LLMs
- [Open LLMs](https://github.com/eugeneyan/open-llms): Commercially usable open models
- [Awesome-LLM](https://github.com/Hannibal046/Awesome-LLM): Papers, frameworks, and tools related to LLMs
- [awesome-decentralized-llm](https://github.com/imaurer/awesome-decentralized-llm): Models that can run locally
- [LLMs-In-China](https://github.com/wgwang/LLMs-In-China): Chinese large models

These curated lists can help users find specific LLMs for their use cases beyond what's directly documented in the repository.

Sources: [docs/LLMs.md:93-108]()

## Conclusion

The LLM landscape continues to evolve rapidly, with models becoming more capable while simultaneously becoming more efficient and accessible. The awesome-chatgpt-zh repository aims to track these developments with a particular focus on open-source models and tools that enable developers to build their own AI applications without depending on commercial APIs.

As model sizes range from a few hundred million to hundreds of billions of parameters, users can select appropriate models based on their computational resources, specific needs for capabilities, and domain requirements.

Sources: [docs/LLMs.md:3-109]()

---

