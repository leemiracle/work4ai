<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-cookbook · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive introduction to the Llama Cookbook repository, which serves as the official guide for building applications with Meta's Llama family of models. The repository contains examples, tutorials, and utilities for inference, fine-tuning, and end-to-end use cases for both text and multi-modal Llama models.

For specific details on fine-tuning capabilities, see [Fine-tuning](#2). For information about inference options, refer to [Inference](#3). To explore complete applications, visit [End-to-End Use Cases](#4).

## Purpose and Scope

The Llama Cookbook (formerly llama-recipes) serves as a central resource for developers working with Llama models. It provides practical guidance and code examples that span the entire development lifecycle from basic model inference to sophisticated multi-modal applications and custom fine-tuning approaches.

Key objectives of this repository include:

- Demonstrating best practices for local and distributed inference
- Providing optimized fine-tuning approaches for various hardware configurations
- Showcasing end-to-end applications across diverse domains
- Supporting integration with third-party services and frameworks
- Enabling multi-modal capabilities through vision models

Sources: [README.md:1-8]()

## Repository Organization

The Llama Cookbook is organized into four main sections:

```mermaid
graph TD
    A["Llama Cookbook Repository"] --> B["getting-started/"]
    A --> C["end-to-end-use-cases/"]
    A --> D["3p-integrations/"]
    A --> E["src/"]
    
    B --> B1["inference/"]
    B --> B2["finetuning/"]
    B --> B3["responsible_ai/"]
    B --> B4["build_with_llama_4.ipynb"]
    
    C --> C1["email_agent/"]
    C --> C2["NotebookLlama/"]
    C --> C3["coding/"]
    C --> C4["multimodal/"]
    
    D --> D1["vllm/"]
    D --> D2["langchain/"]
    D --> D3["together.ai/"]
    
    E --> E1["llama_recipes/"]
    E --> E2["docs/"]
    
    style A stroke-width:2px
```

**Repository Structure Diagram**

Each section serves a specific purpose:

- **getting-started**: Core tutorials and examples for inference, fine-tuning, and RAG (Retrieval-Augmented Generation)
- **end-to-end-use-cases**: Complete application examples spanning various domains
- **3p-integrations**: Integration examples with third-party providers and frameworks
- **src**: Source code for the original llama-recipes library and documentation

Sources: [README.md:24-29]()

## Core Capabilities

The Llama Cookbook addresses three primary capabilities across the Llama model ecosystem:

### 1. Inference

The repository demonstrates various approaches to perform inference with Llama models:
- Local inference with different hardware requirements
- Multi-modal inference with Llama 3.2 Vision
- Safety guardrails with Llama Guard
- Deployment options through vLLM, TGI, and other services

### 2. Fine-tuning

Fine-tuning examples cover:
- Single-GPU fine-tuning with PEFT methods
- Multi-GPU distributed training using FSDP
- Dataset preparation and evaluation techniques
- Quantization strategies for efficient deployment

### 3. End-to-End Applications

Complete examples demonstrate real-world applications:
- Email agent
- NotebookLlama for code assistance
- Text-to-SQL generation
- Multi-modal RAG systems
- GitHub issue triage automation

Sources: [README.md:5-20]()

## System Architecture

The following diagram illustrates the high-level architecture of the components and how they interact within the Llama Cookbook ecosystem:

```mermaid
graph TD
    subgraph "Model Ecosystem"
        A["LlamaModels"] --> A1["Text Models"]
        A --> A2["Vision Models"]
        A --> A3["Safety Models"]
        
        A1 --> A11["Llama 3"]
        A1 --> A12["Llama 3.1"]
        A1 --> A13["Llama 4 Scout"]
        
        A2 --> A21["Llama 3.2 Vision"]
        
        A3 --> A31["Llama Guard"]
    end
    
    subgraph "Core Operations"
        B["Inference"] 
        C["Fine-tuning"]
        D["RAG"]
        
        B1["LocalInference"]
        B2["DistributedInference"]
        
        C1["SingleGPUTraining"]
        C2["FSDPTraining"]
        C3["PEFTMethods"]
        
        B --> B1
        B --> B2
        
        C --> C1
        C --> C2
        C --> C3
    end
    
    subgraph "Applications"
        E["EmailAgent"]
        F["TextToSQL"]
        G["NotebookLlama"]
        H["MultiModalRAG"]
        I["GithubTriage"]
    end
    
    A --"Model Access"--> B
    A --"Training"--> C
    B --"Powers"--> E
    B --"Powers"--> F
    B --"Powers"--> G
    B --"Powers"--> H
    B --"Powers"--> I
    C --"Enhances"--> B
    D --"Augments"--> B
```

**System Architecture Diagram**

The diagram shows how the Llama model ecosystem connects to core operations (inference, fine-tuning, and RAG), which in turn power various example applications. This represents the primary workflow supported by the repository: starting with models, applying operations, and building applications.

Sources: [README.md:5-20](), [README.md:37-38]()

## Model Family Support

The Llama Cookbook supports the entire family of Llama models, with specific features and examples for each variant:

| Model | Key Features | Example Locations |
|-------|--------------|-------------------|
| Llama 3 | Text generation, chat | getting-started/inference/ |
| Llama 3.1 | Enhanced text capabilities | getting-started/inference/ |
| Llama 4 Scout | Mixture of Experts (MoE) architecture | getting-started/build_with_llama_4.ipynb |
| Llama 3.2 Vision | Multi-modal capabilities | getting-started/inference/local_inference/ |
| Llama Guard | Safety evaluations | getting-started/responsible_ai/llama_guard/ |

The repository includes guidance for implementation details like prompt templates, which follow consistent patterns with special additions for multi-modal inputs (e.g., the `<|image|>` token for Llama 3.2 Vision).

Sources: [README.md:10-13](), [README.md:37-38](), [README.md:55-62]()

## Integration with Development Workflow

The following diagram illustrates how the Llama Cookbook integrates with a typical ML development workflow:

```mermaid
graph LR
    A["Developer"] --> B["Cookbook Setup"]
    B --> C["Model Selection"]
    
    C --> D["Inference Path"]
    C --> E["Fine-tuning Path"]
    C --> F["End-to-End Path"]
    
    D --> D1["LocalInference"]
    D --> D2["3P Integration"]
    
    E --> E1["Dataset Preparation"]
    E1 --> E2["Training Configuration"]
    E2 --> E3["Fine-tuning Execution"]
    E3 --> E4["Model Evaluation"]
    
    F --> F1["RAG Implementation"]
    F --> F2["Agent Building"]
    F --> F3["Application Deployment"]
    
    D --"Serves"--> G["Production Model"]
    E4 --"Creates"--> G
    F3 --"Builds"--> H["Complete Application"]
```

**Development Workflow Diagram**

This diagram shows the typical usage patterns for developers engaging with the Llama Cookbook, from initial setup through to production deployment of models or complete applications.

Sources: [README.md:9-20]()

## Recent Changes and Updates

The Llama Cookbook is actively maintained and has undergone recent changes:

- Renamed from llama-recipes to llama-cookbook
- Repository refactoring (with archive-main branch preserving the previous structure)
- Addition of Llama 4 Scout examples
- Expansion of multi-modal capabilities with Llama 3.2 Vision examples

The repository continues to evolve with the latest techniques and model releases from Meta's Llama family.

Sources: [README.md:22](), [README.md:34-35](), [README.md:43-44]()

## Next Steps

To start working with the Llama Cookbook:

1. Explore the [Getting Started](#1.2) guide for basic setup instructions
2. Learn about the [Repository Structure](#1.1) for easier navigation
3. Choose a specific capability to focus on:
   - [Fine-tuning](#2) for model customization
   - [Inference](#3) for deploying models
   - [End-to-End Use Cases](#4) for complete applications
   - [PEFT Methods and Optimization](#6) for advanced fine-tuning techniques

Sources: [README.md:9-20]()

---

