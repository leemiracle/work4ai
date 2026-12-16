<!-- source: DeepWiki mcp.deepwiki.com · repo Hannibal046/Awesome-LLM · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [paper_list/Retrieval_Augmented_Generation.md](paper_list/Retrieval_Augmented_Generation.md)
- [resources/creepy_llm.jpeg](resources/creepy_llm.jpeg)

</details>



The Awesome-LLM repository is a comprehensive collection of resources related to Large Language Models (LLMs). It serves as a centralized hub for researchers, developers, and enthusiasts to discover and access a wide range of LLM-related materials, including research papers, model implementations, training frameworks, evaluation tools, and practical applications. For more specific information about contributing to the repository, see [Contributing Guidelines](#1.2).

Sources: [README.md:1-7]()

## Repository Scope and Purpose

Awesome-LLM aims to track the rapidly evolving landscape of Large Language Models, with particular emphasis on:

1. **Research Papers** - Both milestone papers that have defined the field and specialized papers exploring specific aspects of LLMs
2. **Available Models** - Open-source LLMs and information about proprietary models
3. **Development Resources** - Tools for training, evaluating, and deploying LLMs
4. **Applications and Use Cases** - Examples of how LLMs are being applied across different domains
5. **Educational Resources** - Tutorials, courses, and books for learning about LLMs

The repository serves both as a reference for staying current with state-of-the-art developments and as a practical resource for working with LLMs.

Sources: [README.md:5-31]()

## The LLM Ecosystem

Awesome-LLM covers the entire LLM ecosystem, spanning from foundational research to practical applications. The diagram below illustrates the key components of this ecosystem and their relationships:

### LLM Ecosystem Components

```mermaid
flowchart TD
    A["LLM Ecosystem"] --> B["Research"]
    A --> C["Models"]
    A --> D["Development Tools"]
    A --> E["Applications"]
    A --> F["Education"]

    B --> B1["Milestone Papers"]
    B --> B2["Specialized Papers"]
    B --> B3["Evaluation Benchmarks"]

    C --> C1["Open Source LLMs"]
    C --> C2["Commercial LLMs"]
    C --> C3["Model Leaderboards"]

    D --> D1["Training Frameworks"]
    D --> D2["Inference Tools"]
    D --> D3["Evaluation Methods"]
    D --> D4["Data Resources"]

    E --> E1["Frameworks & Libraries"]
    E --> E2["Domain Applications"]
    E --> E3["Agent Systems"]

    F --> F1["Tutorials"]
    F --> F2["Courses"]
    F --> F3["Books"]
    F --> F4["Thought Leadership"]
```

Sources: [README.md:18-31](), [README.md:149-183](), [README.md:188-370](), [README.md:409-435](), [README.md:438-464](), [README.md:468-536](), [README.md:539-556]()

## LLM Development Pipeline

The repository follows the natural progression of the LLM development cycle, from foundational research to deployment and applications. The diagram below illustrates this pipeline:

```mermaid
graph LR
    A["Data Collection & Preparation"] --> B["Model Development"]
    B --> C["Training & Fine-tuning"]
    C --> D["Evaluation & Benchmarking"]
    D --> E["Inference & Deployment"]
    E --> F["Applications & Use Cases"]

    subgraph "Repository Sections"
        A1["LLM Data<br>Section"]
        B1["Model Papers<br>Section"]
        C1["Training Frameworks<br>Section"]
        D1["Evaluation Tools<br>Section"]
        E1["Inference Solutions<br>Section"]
        F1["Applications<br>Section"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1
    E -.-> E1
    F -.-> F1
```

Sources: [README.md:33-104](), [README.md:383-393](), [README.md:409-435](), [README.md:438-464](), [README.md:468-536]()

## Repository Organization

The Awesome-LLM repository is organized into several major sections, each focusing on a specific aspect of LLMs:

### Main Sections

| Section | Description | Key Components |
|---------|-------------|----------------|
| Milestone Papers | Foundational research papers that have significantly advanced the field | Transformer architecture, GPT models, scaling laws, instruction tuning |
| Other Papers | Specialized papers organized by topic | Hallucination, alignment, reasoning, prompt engineering, etc. |
| LLM Leaderboard | Benchmarks for evaluating and comparing LLM performance | Chatbot Arena, LiveBench, AlpacaEval, etc. |
| Open LLM | Open-source LLM implementations | Models from Meta, Mistral, Google, Microsoft, Alibaba, etc. |
| LLM Data | Resources for LLM training and fine-tuning | Data preparation tools, datasets |
| LLM Evaluation | Frameworks for assessing LLM capabilities | Evaluation harnesses, benchmarks |
| LLM Training | Frameworks for training LLMs | DeepSpeed, Megatron-LM, NeMo, etc. |
| LLM Inference | Tools for efficient LLM inference and deployment | vLLM, llama.cpp, TensorRT-LLM, etc. |
| LLM Applications | Frameworks and tools for building applications with LLMs | LangChain, LlamaIndex, dspy, etc. |
| Educational Resources | Learning resources for LLMs | Tutorials, courses, books |

Sources: [README.md:18-31]()

### Repository File Structure

```mermaid
graph TD
    A["Awesome-LLM Repository"] --> B["README.md"]
    A --> C["paper_list/"]
    A --> D["resources/"]

    B --> B1["Main Content Sections"]
    B1 --> B2["Milestone Papers"]
    B1 --> B3["LLM Leaderboard"]
    B1 --> B4["Open LLM"]
    B1 --> B5["LLM Data"]
    B1 --> B6["LLM Training Frameworks"]
    B1 --> B7["LLM Inference"]
    B1 --> B8["LLM Applications"]
    B1 --> B9["Additional Resources"]

    C --> C1["Specialized Paper Lists"]
    C1 --> C2["Retrieval_Augmented_Generation.md"]
    C1 --> C3["Other Paper Categories"]

    D --> D1["Support Files"]
    D1 --> D2["Images"]
    D1 --> D3["Other Resources"]
```

Sources: [README.md:1-7](), [README.md:18-31](), [paper_list/Retrieval_Augmented_Generation.md:1-7]()

## Key Components in the LLM Landscape

### Milestone Models Timeline

Below is a chronological overview of the significant LLM developments tracked by the repository:

```mermaid
timeline
    title "Major LLM Evolution Timeline"
    section 2017-2019
        2017 : "Transformer Architecture"
        2018 : "BERT & GPT-1"
        2019 : "GPT-2 & T5"
    section 2020-2021
        2020 : "GPT-3"
        2021 : "Codex & FLAN"
        2021 : "GLaM & Gopher"
    section 2022
        2022Q1 : "InstructGPT & Chain-of-Thought"
        2022Q2 : "PaLM & Chinchilla"
        2022Q3-Q4 : "BLOOM & FLAN-T5/PaLM"
    section 2023
        2023Q1 : "LLaMA & GPT-4"
        2023Q2 : "PaLM 2 & Claude"
        2023Q3-Q4 : "LLaMA 2 & Mistral"
    section 2024
        2024Q1 : "Claude 3 & Gemini"
        2024Q2 : "GPT-4o & LLaMA 3"
        2024Q3-Q4 : "DeepSeek-V3 & Qwen2.5"
```

Sources: [README.md:33-104]()

### Open LLM Ecosystem

The repository tracks a diverse ecosystem of open-source LLMs from various organizations:

```mermaid
graph TD
    A["Open LLM Models"] --> B["Foundation Models"]
    A --> C["Domain-Specific Models"]
    A --> D["Multimodal Models"]

    B --> B1["Meta<br>LLaMA Series"]
    B --> B2["Mistral AI<br>Mistral & Mixtral"]
    B --> B3["Google<br>Gemma Series"]
    B --> B4["Alibaba<br>Qwen Series"]
    B --> B5["DeepSeek<br>DeepSeek Series"]
    B --> B6["Microsoft<br>Phi Series"]
    B --> B7["Other Providers"]

    C --> C1["Coding Models"]
    C --> C2["Math Models"]
    C --> C3["Scientific Models"]

    C1 --> C1a["StarCoder"]
    C1 --> C1b["DeepSeek-Coder"]
    C1 --> C1c["CodeLLaMA"]

    D --> D1["Vision-Language"]
    D --> D2["Audio-Language"]
    D --> D3["Multimodal"]

    D1 --> D1a["LLaVA"]
    D1 --> D1b["Qwen-VL"]
```

Sources: [README.md:188-370]()

## Resources and Tools

The repository provides various tools and resources for different stages of LLM development:

### Training and Inference Stack

| Layer | Training Tools | Inference Tools |
|-------|----------------|-----------------|
| High-Level Frameworks | Meta Lingua, Litgpt | SGLang, vLLM |
| Optimization | DeepSpeed, ZeRO | TensorRT-LLM, FasterTransformer |
| Model Parallelism | Megatron-LM, torchtitan | exllama, llama.cpp |
| Hardware Acceleration | CUDA optimization, Tensor Cores | Quantization, KV caching |
| Deployment | - | ollama, TGI, FastChat |

Sources: [README.md:409-435](), [README.md:438-464]()

### LLM Application Development 

The repository includes resources for building applications with LLMs:

```mermaid
graph TD
    A["LLM Application Development"] --> B["Basic Frameworks"]
    A --> C["Specialized Tools"]
    A --> D["Monitoring & Evaluation"]

    B --> B1["LangChain"]
    B --> B2["LlamaIndex"]
    B --> B3["dspy"]

    C --> C1["RAG Tools"]
    C --> C2["Agent Frameworks"]
    C --> C3["Domain-Specific"]

    D --> D1["Evaluation Tools"]
    D --> D2["Observability"]
    D --> D3["Benchmarking"]

    C1 --> C1a["Embeddings"]
    C1 --> C1b["Vector Databases"]
    C1 --> C1c["Retrieval Pipelines"]

    C2 --> C2a["AutoGPT"]
    C2 --> C2b["LangGraph"]
    C2 --> C2c["CrewAI"]
```

Sources: [README.md:468-536]()

## Educational Resources

The repository includes various educational resources for learning about LLMs:

| Resource Type | Examples | Topics Covered |
|---------------|----------|----------------|
| Video Tutorials | Andrej Karpathy Series, Umar Jamil Series | LLM fundamentals, implementation details |
| Courses | Stanford CS324, UWaterloo CS886 | Theory, applications, technical deep dives |
| Hands-on Tutorials | "Let's build GPT from scratch", minbpe | Implementation, tokenization |
| Books | "Generative AI with LangChain", "Build a Large Language Model" | Practical applications, model building |
| Reference Implementations | femtoGPT, "GPT in 60 Lines of NumPy" | Minimal implementations for learning |

Sources: [README.md:539-556](), [README.md:559-564]()

## Next Steps

For more detailed information on specific aspects of the LLM ecosystem, please refer to the following pages:

- [Repository Structure](#1.1): Detailed guide to navigating the repository
- [LLM Models](#2): Overview of different Large Language Models
- [LLM Techniques](#3): Detailed explanation of LLM techniques
- [LLM Development](#4): Information about the LLM development pipeline
- [LLM Applications](#5): Guide to building applications with LLMs

Sources: [README.md:18-31]()

---

