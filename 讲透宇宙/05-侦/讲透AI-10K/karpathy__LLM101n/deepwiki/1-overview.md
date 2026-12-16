<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/LLM101n · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llm101n.jpg](llm101n.jpg)

</details>



This document provides an introduction to the LLM101n repository, a comprehensive course designed to teach the development of a Storyteller AI Large Language Model (LLM) from scratch. The repository offers a structured, hands-on approach to building an end-to-end LLM system capable of creating, refining, and illustrating stories.

Sources: [README.md:1-13]()

## Purpose and Scope

LLM101n follows the principle articulated by Richard Feynman: "What I cannot create, I do not understand." The course aims to build deep understanding through implementation, covering the entire development process of a modern language model system:

- Fundamental concepts of language modeling and neural networks
- Transformer architecture and attention mechanisms
- Optimization techniques for efficient training
- Inference strategies for deployment
- Model adaptation through fine-tuning
- Web application deployment
- Multimodal extensions

For detailed information about the course structure and chapter progression, see [Course Structure](#2).

Sources: [README.md:11-13]()

## Course Progression

The course follows a carefully designed progression that builds knowledge incrementally, starting with fundamental concepts and advancing to sophisticated techniques for LLM development and deployment.

```mermaid
flowchart TB
    subgraph "LLM101n Course Progression"
        direction TB
        A["Foundation Concepts"] --> B["Core LLM Architecture"]
        B --> C["Optimization Techniques"]
        C --> D["Advanced Inference"]
        D --> E["Model Adaptation"]
        E --> F["Deployment & Extensions"]
        
        A --- A1["Language Modeling (Ch.1,3)"]
        A --- A2["Backpropagation (Ch.2)"]
        
        B --- B1["Attention (Ch.4)"]
        B --- B2["Transformer (Ch.5)"]
        B --- B3["Tokenization (Ch.6)"]
        
        C --- C1["Model Optimization (Ch.7)"]
        C --- C2["Device Optimization (Ch.8)"]
        C --- C3["Precision Optimization (Ch.9)"]
        C --- C4["Distributed Optimization (Ch.10)"]
        C --- C5["Dataset Handling (Ch.11)"]
        
        D --- D1["KV-Cache (Ch.12)"]
        D --- D2["Quantization (Ch.13)"]
        
        E --- E1["Supervised Fine-tuning (Ch.14)"]
        E --- E2["Reinforcement Learning (Ch.15)"]
        
        F --- F1["Web Deployment (Ch.16)"]
        F --- F2["Multimodal Extensions (Ch.17)"]
    end
```

Sources: [README.md:15-33]()

## System Architecture

The Storyteller AI system built throughout the course comprises several interconnected components that work together to process natural language, generate stories, and present them through a web interface.

```mermaid
graph TD
    subgraph "Storyteller AI System Architecture"
        U["User"] -->|"Prompts"| W["Web Interface (Ch.16)"]
        W -->|"Requests"| A["API Layer"]
        A -->|"Process Request"| L["LLM Core"]
        
        L -->|"Tokenize Input"| T["Tokenizer (Ch.6)"]
        T -->|"Token IDs"| L
        
        L -->|"Process with"| TF["Transformer (Ch.5)"]
        TF -->|"Uses"| AT["Attention Mechanism (Ch.4)"]
        TF -->|"Optimized via"| OPT["Optimization Techniques (Ch.7-10)"]
        
        L -->|"Efficient Inference"| I["Inference Engine"]
        I -->|"KV-Cache"| KV["KV-Cache (Ch.12)"]
        I -->|"Quantization"| Q["Quantization (Ch.13)"]
        
        L -->|"Adaptation via"| F["Fine-tuning"]
        F -->|"SFT/LoRA"| SF["Supervised Fine-tuning (Ch.14)"]
        F -->|"RLHF/DPO"| RL["Reinforcement Learning (Ch.15)"]
        
        L -->|"Generate"| R["Response"]
        R -->|"Return to"| A
        A -->|"Format for"| W
        W -->|"Display to"| U
        
        W -->|"Multimodal Content"| MM["Multimodal Component (Ch.17)"]
        MM -->|"Generate Images"| VQ["VQVAE/Diffusion Models"]
    end
```

Sources: [README.md:13](), [README.md:15-33]()

## Implementation Details

The implementation follows a bottom-up approach, building complex systems from first principles using a mix of Python, C, and CUDA. This creates a deep understanding of both the theoretical foundations and practical implementation considerations of modern LLMs.

### Core Technology Stack

| Component | Technologies | Chapters |
|-----------|--------------|----------|
| Model Architecture | Transformers, Attention, LayerNorm, Residual Connections | 4, 5 |
| Tokenization | Byte Pair Encoding (BPE), minBPE | 6 |
| Optimization | AdamW, Initialization Strategies | 7 |
| Performance | CPU/GPU Optimization, Mixed Precision (fp16, bf16, fp8) | 8, 9 |
| Scaling | Distributed Data Parallel (DDP), ZeRO | 10 |
| Inference | KV-Cache, Quantization | 12, 13 |
| Adaptation | SFT, PEFT, LoRA, RLHF, PPO, DPO | 14, 15 |
| Deployment | API, Web Application | 16 |
| Extensions | VQVAE, Diffusion Transformer | 17 |

Sources: [README.md:15-33]()

## From Fundamentals to Advanced Applications

The course follows a carefully structured learning path that bridges theoretical concepts with practical implementation.

```mermaid
graph LR
    subgraph "Learning Progression"
        F["Fundamentals"] --> B["Building Blocks"]
        B --> S["System Integration"]
        S --> A["Advanced Techniques"]
        A --> D["Deployment"]
    end
    
    subgraph "Implementation Artifacts"
        F1["Bigram (Ch.1)"] 
        F2["Micrograd (Ch.2)"]
        F3["N-gram MLP (Ch.3)"]
        
        B1["Attention (Ch.4)"]
        B2["Transformer (Ch.5)"]
        B3["Tokenizer (Ch.6)"]
        
        S1["Optimized Model (Ch.7-10)"]
        S2["Data Pipeline (Ch.11)"]
        
        A1["Inference Optimizations (Ch.12-13)"]
        A2["Adaptation Methods (Ch.14-15)"]
        
        D1["Web Application (Ch.16)"]
        D2["Multimodal System (Ch.17)"]
    end
    
    F -.-> F1
    F -.-> F2
    F -.-> F3
    
    B -.-> B1
    B -.-> B2
    B -.-> B3
    
    S -.-> S1
    S -.-> S2
    
    A -.-> A1
    A -.-> A2
    
    D -.-> D1
    D -.-> D2
```

Sources: [README.md:15-33]()

## Educational Philosophy

The repository follows a "build-to-understand" approach, where each component is implemented from scratch with minimal dependencies. This methodology provides:

1. Deep understanding of core algorithms and architectures
2. Practical experience with implementation challenges
3. Insights into optimization techniques
4. Experience with the entire ML system lifecycle
5. Ability to debug and extend language models

The culmination of the course is a fully functional Storyteller AI that demonstrates the practical application of all concepts covered, capable of generating, refining, and illustrating stories through a web interface.

Sources: [README.md:11-13]()

## Target Audience

The course is designed for:
- Software engineers looking to understand LLMs at a deep level
- Machine learning practitioners wanting hands-on experience
- Students studying artificial intelligence and natural language processing
- Developers interested in building and deploying LLM applications

While the course aims to be accessible, basic understanding of programming (Python) and mathematics (linear algebra, probability) is beneficial.

Sources: [README.md:13]()

## Repository Status

As noted in the README, the course is currently under development by Eureka Labs. The repository structure follows the planned course syllabus with additional appendix topics for further exploration.

Sources: [README.md:3-5]()

---

