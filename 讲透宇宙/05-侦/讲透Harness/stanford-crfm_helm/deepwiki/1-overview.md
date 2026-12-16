<!-- source: DeepWiki mcp.deepwiki.com · repo stanford-crfm/helm · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Holistic Evaluation of Language Models (HELM) framework, covering its core purpose, architecture, and major components. It serves as an entry point for understanding how HELM's modular system enables comprehensive evaluation of language models across multiple domains and modalities.

For detailed system architecture information, see [System Architecture](#2). For practical usage instructions, see [User Guide](#3). For extending HELM with new models or scenarios, see [Developer Guide](#5).

## What is HELM?

HELM is an open-source Python framework developed by Stanford's Center for Research on Foundation Models (CRFM) for holistic, reproducible, and transparent evaluation of foundation models. The framework provides a unified interface for evaluating large language models (LLMs) and multimodal models across diverse tasks, metrics, and model providers.

### Core Capabilities

HELM standardizes the evaluation process through several key components:

- **Unified Model Interface**: Access to models from multiple providers (OpenAI, Anthropic, Google, HuggingFace, etc.) through a consistent API
- **Standardized Benchmarks**: Datasets and evaluation scenarios in a common format
- **Comprehensive Metrics**: Beyond accuracy, including efficiency, bias, toxicity, and safety measurements  
- **Web Interface**: Interactive exploration of prompts, responses, and results
- **Leaderboards**: Public comparison of model performance across benchmarks

Sources: [README.md:26-32]()

## HELM Ecosystem Architecture

The HELM framework consists of a core evaluation system with multiple domain-specific extensions:

```mermaid
graph TB
    subgraph "Core HELM Framework"
        CORE["helm-core<br/>Base Infrastructure"]
        CLI["helm-run<br/>helm-summarize<br/>helm-server"]
        CONFIG["model_deployments.yaml<br/>model_metadata.yaml<br/>tokenizer_configs.yaml"]
    end
    
    subgraph "Domain Extensions"
        VHELM["VHELM<br/>Vision-Language Models"]
        HEIM["HEIM<br/>Text-to-Image Models"] 
        MEDHELM["MedHELM<br/>Medical Domain"]
        AUDIO["Audio HELM<br/>Audio-Language Models"]
        TORR["ToRR<br/>Table Reasoning"]
    end
    
    subgraph "Model Providers"
        OPENAI["OpenAIClient"]
        ANTHROPIC["AnthropicClient"] 
        GOOGLE["VertexAIClient"]
        HF["HuggingFaceClient"]
        TOGETHER["TogetherClient"]
    end
    
    subgraph "Output Systems"
        RESULTS["Results Database<br/>SQLite/MongoDB"]
        FRONTEND["React Frontend<br/>helm-frontend/"]
        LEADERBOARDS["Public Leaderboards<br/>crfm.stanford.edu"]
    end
    
    CORE --> CLI
    CORE --> CONFIG
    CORE --> VHELM
    CORE --> HEIM
    CORE --> MEDHELM
    CORE --> AUDIO
    CORE --> TORR
    
    CONFIG --> OPENAI
    CONFIG --> ANTHROPIC
    CONFIG --> GOOGLE
    CONFIG --> HF
    CONFIG --> TOGETHER
    
    CLI --> RESULTS
    RESULTS --> FRONTEND
    FRONTEND --> LEADERBOARDS
```

Sources: [README.md:26-32](), [README.md:69-87]()

## Core Execution Pipeline

HELM's evaluation process follows a three-stage pipeline implemented through command-line tools:

```mermaid
sequenceDiagram
    participant User
    participant helmrun as "helm-run"
    participant RunSpecFactory
    participant Runner
    participant ModelClients as "Model Clients"
    participant helmsummarize as "helm-summarize"
    participant helmserver as "helm-server"
    participant Browser
    
    User->>helmrun: "helm-run --run-entries mmlu:model=openai/gpt2 --suite my-suite"
    helmrun->>RunSpecFactory: "construct_run_specs()"
    RunSpecFactory-->>helmrun: "List[RunSpec]"
    helmrun->>Runner: "run_benchmarking()"
    Runner->>ModelClients: "execute_requests()"
    ModelClients-->>Runner: "RequestResults"
    Runner-->>helmrun: "Benchmark complete"
    
    User->>helmsummarize: "helm-summarize --suite my-suite"
    helmsummarize->>helmsummarize: "Aggregate results, compute metrics"
    helmsummarize-->>User: "Summary JSON files generated"
    
    User->>helmserver: "helm-server --suite my-suite"
    helmserver->>Browser: "Serve frontend at localhost:8000"
    Browser-->>User: "Interactive leaderboard"
```

### Pipeline Stages

1. **`helm-run`**: Executes benchmark scenarios against specified models, generating raw evaluation results
2. **`helm-summarize`**: Processes results to compute aggregate metrics and generate summary tables  
3. **`helm-server`**: Launches a web server to display results through an interactive interface

Sources: [README.md:52-58]()

## Key System Components

### Configuration Management

HELM uses YAML configuration files to manage model deployments, metadata, and tokenizer settings:

- **`model_deployments.yaml`**: Defines model endpoints and API configurations
- **`model_metadata.yaml`**: Stores model properties and capabilities  
- **`tokenizer_configs.yaml`**: Configures tokenization settings per model

### Scenario and Metrics System

The framework defines evaluation tasks through:

- **Scenarios**: Task definitions that generate test instances
- **Adapters**: Specifications for how models interact with tasks
- **Metrics**: Evaluation logic for computing performance measures

For detailed information on creating scenarios and metrics, see [Creating New Scenarios](#5.2).

### Model Integration

HELM supports multiple model providers through a unified client interface:

| Provider | Client Class | Configuration |
|----------|-------------|---------------|
| OpenAI | `OpenAIClient` | API key authentication |
| Anthropic | `AnthropicClient` | API key authentication |  
| Google | `VertexAIClient` | Service account credentials |
| HuggingFace | `HuggingFaceClient` | Hub authentication |
| Together | `TogetherClient` | API key authentication |

For adding new model providers, see [Adding New Models](#5.1).

Sources: [README.md:29]()

## Domain-Specific Extensions

HELM has been extended to support evaluation across multiple specialized domains:

### Vision-Language Models (VHELM)
Evaluates models that process both text and images, including visual question answering and image captioning tasks.

### Text-to-Image Models (HEIM)  
Benchmarks text-to-image generation models on aspects like image quality, prompt alignment, and safety.

### Medical Domain (MedHELM)
Specialized benchmarks for evaluating language models on medical and healthcare tasks.

### Audio-Language Models
Evaluation scenarios for models that process audio and speech inputs alongside text.

### Table Reasoning (ToRR)
Benchmarks for evaluating reasoning capabilities over structured tabular data.

Sources: [README.md:79-87]()

## Public Leaderboards

HELM maintains several official leaderboards showcasing model performance:

- **[HELM Capabilities](https://crfm.stanford.edu/helm/capabilities/latest/)**: Core language model capabilities
- **[HELM Safety](https://crfm.stanford.edu/helm/safety/latest/)**: Safety and bias evaluation
- **[VHELM](https://crfm.stanford.edu/helm/vhelm/latest/)**: Vision-language model performance

For reproducing leaderboard results, see [Reproducing Leaderboards](#3.4).

Sources: [README.md:69-73]()

## Getting Started

To begin using HELM:

1. **Installation**: Install from PyPI with `pip install crfm-helm`
2. **Basic Usage**: Follow the [Quick Start](#3.1) guide to run your first benchmark
3. **Configuration**: Set up model credentials and deployment configurations
4. **Results**: Use the web interface to explore evaluation results

For comprehensive setup instructions, see [Installation and Setup](#3.1). For command-line usage details, see [Command Line Interface](#3.2).

Sources: [README.md:42-61]()

---

